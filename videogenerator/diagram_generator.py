
from __future__ import annotations

import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


class DiagramGenerator:
    WIDTH = 1920
    HEIGHT = 1080

    BACKGROUND = (13, 20, 35)
    PANEL = (24, 35, 55)
    TEXT = (240, 245, 255)
    MUTED = (155, 170, 195)
    ACCENT = (65, 155, 255)
    GRID = (55, 70, 95)
    NODE_FILL = (29, 48, 75)

    def __init__(self):
        pass

    def generate(
        self,
        prompt: str,
        output_path: str | Path,
        title: str | None = None,
    ) -> str:

        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        image = Image.new(
            "RGB",
            (self.WIDTH, self.HEIGHT),
            self.BACKGROUND,
        )
        draw = ImageDraw.Draw(image)

        title_font = self._font(54)
        node_font = self._font(30)
        small_font = self._font(24)

        diagram_title = title or "AI SYSTEM WORKFLOW"

        draw.text(
            (100, 75),
            diagram_title[:65],
            font=title_font,
            fill=self.TEXT,
        )

        draw.line(
            (100, 165, 1820, 165),
            fill=self.GRID,
            width=3,
        )

        nodes = self._extract_nodes(prompt)

        if 2 <= len(nodes) <= 8:
            self._draw_flow(
                draw,
                nodes,
                node_font,
                small_font,
            )
        else:
            self._draw_no_structure(
                draw,
                prompt,
                node_font,
                small_font,
            )

        image.save(output_path, format="PNG")

        return str(output_path)

    def _extract_nodes(self, prompt: str) -> list[str]:
        """
        Extract explicitly supplied workflow steps or components.

        Supported examples:

        Workflow: Research -> Data collection -> Analysis -> Publishing

        Components: Camera, Perception, Planning, Control
        """

        text = prompt.strip()

        # Prefer explicit arrow-separated workflow steps.
        arrow_parts = re.split(
            r"\s*(?:->|→|➜|⟶)\s*",
            text,
        )

        if len(arrow_parts) >= 2:
            nodes = [
                self._clean_node(part)
                for part in arrow_parts
            ]
            nodes = [node for node in nodes if node]

            if 2 <= len(nodes) <= 8:
                return nodes

        # Support explicit component or workflow lists.
        match = re.search(
            r"(?:workflow|process|components|steps|pipeline)\s*:\s*(.+)",
            text,
            flags=re.IGNORECASE | re.DOTALL,
        )

        if not match:
            return []

        content = match.group(1)

        parts = re.split(
            r"\s*(?:,|;|\||\n|\bthen\b|\bfollowed by\b)\s*",
            content,
            flags=re.IGNORECASE,
        )

        nodes = [
            self._clean_node(part)
            for part in parts
        ]

        nodes = [node for node in nodes if node]

        return nodes[:8] if 2 <= len(nodes) <= 8 else []

    @staticmethod
    def _clean_node(value: str) -> str:
        value = re.sub(
            r"^(workflow|process|components|steps|pipeline)\s*:\s*",
            "",
            value.strip(),
            flags=re.IGNORECASE,
        )

        value = value.strip(" .,:;|-")

        return value[:55]

    def _draw_flow(
        self,
        draw: ImageDraw.ImageDraw,
        nodes: list[str],
        node_font,
        small_font,
    ) -> None:

        count = len(nodes)

        node_width = min(
            300,
            (1600 - (count - 1) * 65) // count,
        )

        node_height = 190

        total_width = (
            count * node_width
            + (count - 1) * 65
        )

        start_x = (self.WIDTH - total_width) // 2
        node_y = 405

        # Draw connection arrows first.
        for index in range(count - 1):
            x1 = start_x + index * (node_width + 65)
            x1 += node_width

            x2 = x1 + 65
            center_y = node_y + node_height // 2

            draw.line(
                (x1 + 5, center_y, x2 - 12, center_y),
                fill=self.ACCENT,
                width=7,
            )

            # Arrow head.
            draw.polygon(
                [
                    (x2 - 12, center_y - 14),
                    (x2 + 3, center_y),
                    (x2 - 12, center_y + 14),
                ],
                fill=self.ACCENT,
            )

        # Draw nodes.
        for index, label in enumerate(nodes):
            x = start_x + index * (node_width + 65)

            draw.rounded_rectangle(
                (
                    x,
                    node_y,
                    x + node_width,
                    node_y + node_height,
                ),
                radius=24,
                fill=self.NODE_FILL,
                outline=self.ACCENT,
                width=4,
            )

            # Step number.
            number = f"{index + 1:02d}"

            draw.text(
                (x + 22, node_y + 18),
                number,
                font=small_font,
                fill=self.ACCENT,
            )

            wrapped = self._wrap_text(
                draw,
                label,
                node_font,
                node_width - 40,
            )

            line_height = 42
            text_height = len(wrapped) * line_height

            text_y = (
                node_y
                + 95
                - text_height // 2
            )

            for line in wrapped:
                bbox = draw.textbbox(
                    (0, 0),
                    line,
                    font=node_font,
                )

                text_width = bbox[2] - bbox[0]

                draw.text(
                    (
                        x + (node_width - text_width) // 2,
                        text_y,
                    ),
                    line,
                    font=node_font,
                    fill=self.TEXT,
                )

                text_y += line_height

        draw.text(
            (100, 850),
            "SYSTEM FLOW",
            font=small_font,
            fill=self.MUTED,
        )

        draw.text(
            (100, 895),
            f"{count} components | Direction: left to right",
            font=small_font,
            fill=self.MUTED,
        )

    def _draw_no_structure(
        self,
        draw: ImageDraw.ImageDraw,
        prompt: str,
        node_font,
        small_font,
    ) -> None:

        draw.rounded_rectangle(
            (150, 300, 1770, 790),
            radius=30,
            fill=self.PANEL,
            outline=self.GRID,
            width=3,
        )

        draw.text(
            (250, 390),
            "DIAGRAM STRUCTURE REQUIRED",
            font=node_font,
            fill=self.ACCENT,
        )

        draw.text(
            (250, 490),
            "No explicit workflow steps or components found.",
            font=node_font,
            fill=self.TEXT,
        )

        draw.text(
            (250, 570),
            "Use: Workflow: Step A -> Step B -> Step C",
            font=small_font,
            fill=self.MUTED,
        )

        preview = prompt[:110]

        draw.text(
            (250, 680),
            f"Scene: {preview}",
            font=small_font,
            fill=self.MUTED,
        )

    @staticmethod
    def _wrap_text(
        draw: ImageDraw.ImageDraw,
        text: str,
        font,
        max_width: int,
    ) -> list[str]:

        words = text.split()
        lines = []
        current = ""

        for word in words:
            candidate = (
                f"{current} {word}".strip()
            )

            bbox = draw.textbbox(
                (0, 0),
                candidate,
                font=font,
            )

            if bbox[2] - bbox[0] <= max_width:
                current = candidate
            else:
                if current:
                    lines.append(current)
                current = word

        if current:
            lines.append(current)

        return lines[:3]

    @staticmethod
    def _font(size: int):
        candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
        ]

        for font_path in candidates:
            if Path(font_path).exists():
                return ImageFont.truetype(
                    font_path,
                    size,
                )

        return ImageFont.load_default()
