
from __future__ import annotations

import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


class ChartGenerator:
    WIDTH = 1920
    HEIGHT = 1080

    BACKGROUND = (13, 20, 35)
    PANEL = (24, 35, 55)
    TEXT = (240, 245, 255)
    MUTED = (155, 170, 195)
    ACCENT = (65, 155, 255)
    GRID = (55, 70, 95)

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

        title_font = self._font(58)
        label_font = self._font(34)
        small_font = self._font(25)

        chart_title = title or "AI NEWS DATA VISUALIZATION"

        draw.text(
            (100, 75),
            chart_title[:65],
            font=title_font,
            fill=self.TEXT,
        )

        draw.line(
            (100, 165, 1820, 165),
            fill=self.GRID,
            width=3,
        )

        data = self._extract_data(prompt)

        if data:
            self._draw_bar_chart(
                draw,
                data,
                label_font,
                small_font,
            )
        else:
            self._draw_no_data_message(
                draw,
                prompt,
                label_font,
                small_font,
            )

        image.save(output_path, quality=95)

        return str(output_path)

    def _extract_data(self, prompt: str) -> list[tuple[str, float]]:
        """
        Extract explicitly supplied values.

        Supported examples:
            Robots: 25
            AI models = 40
            Edge AI: 15.5
        """

        results = []

        pattern = re.compile(
            r"([A-Za-z][A-Za-z0-9 _-]{1,35}?)"
            r"\s*[:=]\s*"
            r"(-?\d+(?:\.\d+)?)"
        )

        for match in pattern.finditer(prompt):
            label = match.group(1).strip()
            value = float(match.group(2))

            if label and value >= 0:
                results.append((label[:25], value))

        return results[:8]

    def _draw_bar_chart(
        self,
        draw: ImageDraw.ImageDraw,
        data: list[tuple[str, float]],
        label_font,
        small_font,
    ) -> None:

        chart_left = 530
        chart_right = 1650
        chart_top = 280
        chart_bottom = 850

        max_value = max(value for _, value in data)

        if max_value <= 0:
            max_value = 1

        row_height = min(
            100,
            (chart_bottom - chart_top) // len(data),
        )

        # Vertical grid lines.
        for index in range(6):
            x = chart_left + (
                (chart_right - chart_left) * index // 5
            )

            draw.line(
                (x, chart_top - 20, x, chart_bottom),
                fill=self.GRID,
                width=2,
            )

        for index, (label, value) in enumerate(data):
            y = chart_top + index * row_height

            draw.text(
                (110, y + 10),
                label,
                font=label_font,
                fill=self.TEXT,
            )

            bar_width = int(
                (value / max_value)
                * (chart_right - chart_left)
            )

            draw.rounded_rectangle(
                (
                    chart_left,
                    y,
                    chart_left + bar_width,
                    y + 48,
                ),
                radius=12,
                fill=self.ACCENT,
            )

            draw.text(
                (
                    min(chart_left + bar_width + 20, 1680),
                    y + 5,
                ),
                f"{value:g}",
                font=small_font,
                fill=self.TEXT,
            )

        draw.text(
            (110, 930),
            "Source data: values explicitly provided in the scene prompt",
            font=small_font,
            fill=self.MUTED,
        )

    def _draw_no_data_message(
        self,
        draw: ImageDraw.ImageDraw,
        prompt: str,
        label_font,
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
            "CHART DATA REQUIRED",
            font=label_font,
            fill=self.ACCENT,
        )

        draw.text(
            (250, 490),
            "No numerical dataset was found.",
            font=label_font,
            fill=self.TEXT,
        )

        draw.text(
            (250, 570),
            "Add explicit labels and values to generate a chart.",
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
    def _font(size: int):
        candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
        ]

        for font_path in candidates:
            if Path(font_path).exists():
                return ImageFont.truetype(font_path, size)

        return ImageFont.load_default()
