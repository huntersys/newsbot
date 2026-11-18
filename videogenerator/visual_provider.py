from urllib.parse import urlparse

# from future_import annotations

import logging
import re
from pathlib import Path
from typing import Optional

import requests
import json
from PIL import Image, ImageDraw, ImageFont, ImageOps
from pydantic import BaseModel, Field

from videogenerator.models import Scene, VisualType
from videogenerator.chart_generator import ChartGenerator
from videogenerator.diagram_generator import DiagramGenerator
logger = logging.getLogger(__name__)

COMMONS_API = "https://commons.wikimedia.org/w/api.php"


class VisualAsset(BaseModel):
    scene_id: str
    visual_type: VisualType
    file_path: Optional[str] = None
    prompt: str
    source_url: Optional[str] = None
    license: Optional[str] = None
    attribution: Optional[str] = None
    generated: bool = False
    metadata: dict = Field(default_factory=dict)


class VisualProvider:

    def __init__(
        self,
        output_dir: str = "output/visuals",
        timeout: int = 20,
    ):
        self.output_dir = Path(output_dir) if output_dir else Path("output/visuals")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.timeout = timeout

        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "AINewsBot/1.0 (AI news video project)"
        })

        # Prevent duplicate images within one video job.
        self.used_images: set[str] = set()
        self.chart_generator = ChartGenerator()
        self.diagram_generator = DiagramGenerator()

    
    def provide(self, scene: Scene) -> VisualAsset:

        scene_dir = self.output_dir / scene.scene_id
        scene_dir.mkdir(parents=True, exist_ok=True)

        spec = scene.visual_spec

        # Backward compatibility with older Scene objects.
        prompt = (
            spec.visual_prompt
            if spec and spec.visual_prompt
            else scene.visual_prompt or scene.narration
        )

        title = (
            spec.title
            if spec and spec.title
            else None
        )

        source_ids = list(spec.source_ids) if spec else []

        # --------------------------------------------------
        # IMAGE: Wikimedia Commons
        # --------------------------------------------------
        if scene.visual_type == VisualType.IMAGE:
            return self._create_real_image(
                scene,
                scene_dir,
                prompt,
            )

        # --------------------------------------------------
        # CHART: Source-backed numerical data
        # --------------------------------------------------
        if scene.visual_type == VisualType.CHART:

            chart_path = scene_dir / "chart.png"

            verified_data = []

            if spec:
                verified_data = [
                    point
                    for point in spec.data
                    if point.source_id
                    and point.source_id in source_ids
                ]

            # Convert structured data into the format
            # currently supported by ChartGenerator.
            if verified_data:
                chart_prompt = "Chart data: " + ", ".join(
                    f"{point.label}: {point.value}"
                    for point in verified_data
                )
            else:
                chart_prompt = (
                    "No verified numerical data available."
                )

            self.chart_generator.generate(
                prompt=chart_prompt,
                output_path=chart_path,
                title=title or "AI NEWS DATA VISUALIZATION",
            )

            return VisualAsset(
                scene_id=scene.scene_id,
                visual_type=VisualType.CHART,
                file_path=str(chart_path),
                prompt=prompt,
                generated=True,
                metadata={
                    "provider": "AINewsBot ChartGenerator",
                    "placeholder": not bool(verified_data),
                    "data_extracted": bool(verified_data),
                    "data_points": [
                        {
                            "label": point.label,
                            "value": point.value,
                            "source_id": point.source_id,
                        }
                        for point in verified_data
                    ],
                    "source_ids": source_ids,
                    "data_sources": (
                        spec.data_sources if spec else []
                    ),
                },
            )

        # --------------------------------------------------
        # DIAGRAM: Explicit architecture components
        # --------------------------------------------------
        if scene.visual_type == VisualType.DIAGRAM:

            diagram_path = scene_dir / "diagram.png"

            components = (
                spec.components
                if spec
                else []
            )

            if len(components) >= 2:
                diagram_prompt = (
                    "Components: " + ", ".join(components)
                )
            else:
                diagram_prompt = prompt

            self.diagram_generator.generate(
                prompt=diagram_prompt,
                output_path=diagram_path,
                title=title or "AI SYSTEM WORKFLOW",
            )

            return VisualAsset(
                scene_id=scene.scene_id,
                visual_type=VisualType.DIAGRAM,
                file_path=str(diagram_path),
                prompt=prompt,
                generated=True,
                metadata={
                    "provider": "AINewsBot DiagramGenerator",
                    "placeholder": len(components) < 2,
                    "node_count": len(components),
                    "nodes": components,
                    "source_ids": source_ids,
                },
            )

        # --------------------------------------------------
        # MOTION GRAPHIC: Temporary fallback
        # --------------------------------------------------
        if scene.visual_type == VisualType.MOTION_GRAPHIC:
            return self._create_placeholder(
                scene,
                scene_dir,
                prompt,
                "MOTION GRAPHIC",
            )

        # --------------------------------------------------
        # AI VIDEO: Provider not connected yet
        # --------------------------------------------------
        if scene.visual_type == VisualType.AI_VIDEO:
            return VisualAsset(
                scene_id=scene.scene_id,
                visual_type=scene.visual_type,
                prompt=prompt,
                generated=False,
                metadata={
                    "provider_configured": False,
                },
            )

        raise ValueError(
            f"Unsupported visual type: {scene.visual_type}"
        )


    def provide_all(
        self,
        scenes: list[Scene],
    ) -> list[VisualAsset]:

        assets = []

        for scene in scenes:
            assets.append(self.provide(scene))

        return assets

    def _create_real_image(
        self,
        scene: Scene,
        scene_dir: Path,
        prompt: str,
    ) -> VisualAsset:

        image_path = scene_dir / "image.jpg"
        result = self._search_commons(prompt)

        if result:
            try:
                self._download_image(
                    result["download_url"],
                    image_path,
                )

                # Mark image as used only after successful download.
                self.used_images.add(result["image_key"])

                metadata = {
                    "provider": "Wikimedia Commons",
                    "placeholder": False,
                    "image_title": result.get("image_title"),
                    "license": result.get("license"),
                    "license_url": result.get("license_url"),
                    "attribution": result.get("attribution"),
                    "source_url": result.get("page_url"),
                }

                # Save attribution information separately.
                metadata_path = scene_dir / "attribution.json"

                metadata_path.write_text(
                    json.dumps(
                        metadata,
                        ensure_ascii=False,
                        indent=4,
                    ),
                    encoding="utf-8",
                )

                return VisualAsset(
                    scene_id=scene.scene_id,
                    visual_type=VisualType.IMAGE,
                    file_path=str(image_path),
                    prompt=prompt,
                    source_url=result.get("page_url"),
                    license=result.get("license"),
                    attribution=result.get("attribution"),
                    generated=False,
                    metadata=metadata,
                )

            except Exception:
                logger.exception(
                    "Image processing failed: %s",
                    scene.scene_id,
                )

        logger.warning(
            "No unused Commons image found. Using placeholder."
        )

        return self._create_placeholder(
            scene,
            scene_dir,
            prompt,
            "IMAGE",
        )


    def _search_commons(self, prompt: str) -> Optional[dict]:

        stop_words = {
            "the", "and", "with", "from", "that",
            "this", "into", "for", "are", "was",
            "showing", "show", "image", "picture",
            "realistic", "modern",
        }

        keywords = [
            word.strip(".,!?;:()[]{}\"'")
            for word in prompt.lower().split()
            if word not in stop_words and len(word) > 1
        ]

        if not keywords:
            return None

        search_queries = [
            " ".join(keywords[:4]),
            " ".join(keywords[:2]),
        ]

        allowed_mime_types = {
            "image/jpeg",
            "image/png",
            "image/webp",
        }

        for search_query in dict.fromkeys(search_queries):

            params = {
                "action": "query",
                "format": "json",
                "formatversion": 2,
                "generator": "search",
                "gsrsearch": search_query,
                "gsrnamespace": 6,
                "gsrlimit": 20,
                "prop": "info|imageinfo",
                "inprop": "url",
                "iiprop": "url|mime|extmetadata",
                "iiurlwidth": 1920,
            }

            try:
                response = self.session.get(
                    COMMONS_API,
                    params=params,
                    timeout=self.timeout,
                )

                response.raise_for_status()
                data = response.json()

                pages = data.get(
                    "query", {}
                ).get("pages", [])

                if isinstance(pages, dict):
                    pages = list(pages.values())

                for page in pages:

                    image_info_list = page.get(
                        "imageinfo", []
                    )

                    if not image_info_list:
                        continue

                    image_info = image_info_list[0]

                    # Accept only supported image MIME types.
                    mime_type = image_info.get("mime")

                    if mime_type not in allowed_mime_types:
                        continue

                    download_url = (
                        image_info.get("thumburl")
                        or image_info.get("url")
                    )

                    if not download_url:
                        continue

                    image_key = page.get("title") or download_url

                    if image_key in self.used_images:
                        continue

                    metadata = image_info.get(
                        "extmetadata", {}
                    )

                    license_name = self._metadata_value(
                        metadata,
                        "LicenseShortName",
                    )

                    if not license_name:
                        continue

                    attribution = (
                        self._metadata_value(
                            metadata,
                            "Attribution",
                        )
                        or self._metadata_value(
                            metadata,
                            "Artist",
                        )
                    )

                    return {
                        "image_key": image_key,
                        "image_title": page.get("title"),
                        "download_url": download_url,
                        "page_url": page.get("fullurl"),
                        "license": license_name,
                        "license_url": self._metadata_value(
                            metadata,
                            "LicenseUrl",
                        ),
                        "attribution": attribution,
                        "mime": mime_type,
                }
            except requests.RequestException:
                logger.exception(
                    "Commons request failed: %s",
                    search_query,
                )

            except (ValueError, KeyError, TypeError):
                logger.exception(
                    "Invalid Commons response: %s",
                    search_query,
                )

        return None




    
    @staticmethod
    def _metadata_value(
        metadata: dict,
        key: str,
    ) -> Optional[str]:

        value = metadata.get(key, {}).get("value")

        if not value:
            return None

        # Remove HTML tags from Commons metadata.
        clean_value = re.sub(
            r"<[^>]+>",
            "",
            str(value),
        )

        return clean_value.strip()[:500]

    def _download_image(
        self,
        url: str,
        output_path: Path,
    ) -> None:

        response = self.session.get(
            url,
            timeout=self.timeout,
        )
        response.raise_for_status()

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        temp_path = output_path.with_suffix(".tmp")

        try:
            temp_path.write_bytes(response.content)

            with Image.open(temp_path) as image:
                image = ImageOps.exif_transpose(image)
                image = image.convert("RGB")

                if image.width < 400 or image.height < 300:
                    raise ValueError(
                        "Downloaded image resolution is too small."
                    )

                image.save(
                    output_path,
                    format="JPEG",
                    quality=92,
                )

        finally:
            temp_path.unlink(missing_ok=True)

    def _create_placeholder(
        self,
        scene: Scene,
        scene_dir: Path,
        prompt: str,
        label: str,
    ) -> VisualAsset:

        path = scene_dir / f"{label.lower().replace(' ', '_')}.png"

        self._draw_placeholder(
            path,
            label,
            prompt,
        )

        return VisualAsset(
            scene_id=scene.scene_id,
            visual_type=scene.visual_type,
            file_path=str(path),
            prompt=prompt,
            generated=True,
            metadata={
                "placeholder": True,
            },
        )

    @staticmethod
    def _draw_placeholder(
        path: Path,
        label: str,
        prompt: str,
    ) -> None:

        image = Image.new(
            "RGB",
            (1920, 1080),
            (15, 23, 42),
        )

        draw = ImageDraw.Draw(image)

        try:
            title_font = ImageFont.truetype(
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                64,
            )
            body_font = ImageFont.truetype(
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                34,
            )
        except OSError:
            title_font = ImageFont.load_default()
            body_font = ImageFont.load_default()

        draw.text(
            (100, 100),
            label,
            fill=(56, 189, 248),
            font=title_font,
        )

        text = re.sub(r"\s+", " ", prompt).strip()[:180]

        draw.multiline_text(
            (100, 250),
            text,
            fill=(255, 255, 255),
            font=body_font,
            spacing=18,
        )

        draw.rectangle(
            (80, 80, 1840, 1000),
            outline=(56, 189, 248),
            width=4,
        )

        image.save(path)

    @staticmethod
    def _safe_name(value: str) -> str:
        return re.sub(
            r"[^a-zA-Z0-9_-]",
            "_",
            value,
        ) or "scene"
