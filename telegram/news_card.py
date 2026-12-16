from pathlib import Path
from textwrap import wrap

from PIL import Image, ImageDraw, ImageFont

from database import Article
from processing.news_models import BilingualNews


WIDTH = 1080
HEIGHT = 1350

BACKGROUND = "#080808"
WHITE = "#F4F4F4"
MUTED = "#9A9A9A"
RED = "#F04444"
CARD_COLORS = {
    "PHYSICAL_AI": "#F04444",
    "ROBOTICS": "#F04444",
    "COMPUTER_VISION": "#3B82F6",
    "EDGE_AI": "#22A06B",
    "LLM": "#A855F7",
    "VLM": "#A855F7",
    "DEEP_LEARNING": "#A855F7",
    "RESEARCH": "#3B82F6",
}


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"
        if bold
        else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]

    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)

    return ImageFont.load_default()


def _wrap_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    max_width: int,
) -> list[str]:
    words = text.split()
    lines = []
    current = ""

    for word in words:
        candidate = f"{current} {word}".strip()

        if draw.textbbox((0, 0), candidate, font=font)[2] <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word

    if current:
        lines.append(current)

    return lines


def _draw_wrapped(
    draw: ImageDraw.ImageDraw,
    text: str,
    xy: tuple[int, int],
    font: ImageFont.FreeTypeFont,
    fill: str,
    max_width: int,
    line_spacing: int = 12,
) -> int:
    x, y = xy
    lines = _wrap_text(draw, text, font, max_width)

    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        bbox = draw.textbbox((x, y), line, font=font)
        y = bbox[3] + line_spacing

    return y


def create_news_card(
    article: Article,
    news: BilingualNews,
    language: str,
    output_path: str,
) -> str:
    """
    Create a dark infographic card for English or Uzbek news.
    Returns the generated image path.
    """

    language = language.lower()

    if language not in {"en", "uz"}:
        raise ValueError("language must be 'en' or 'uz'")

    title = news.title_en if language == "en" else news.title_uz
    label = "AI NEWS" if language == "en" else "AI YANGILIKLARI"

    category = news.categories[0] if news.categories else "AI"
    category_color = CARD_COLORS.get(category.upper(), RED)

    image = Image.new("RGB", (WIDTH, HEIGHT), BACKGROUND)
    draw = ImageDraw.Draw(image)

    margin = 72
    content_width = WIDTH - margin * 2

    # Header
    draw.text(
        (margin, 55),
        label,
        font=_font(30, bold=True),
        fill=WHITE,
    )
    draw.text(
        (margin, 105),
        category.replace("_", " ").upper(),
        font=_font(20, bold=True),
        fill=category_color,
    )
    draw.line(
        (margin, 150, WIDTH - margin, 150),
        fill="#333333",
        width=2,
    )

    # Headline
    y = _draw_wrapped(
        draw,
        title,
        (margin, 205),
        _font(54, bold=True),
        WHITE,
        content_width,
        line_spacing=16,
    )

    # Key facts section
    y += 45
    draw.text(
        (margin, y),
        "KEY FACTS" if language == "en" else "ASOSIY FAKTLAR",
        font=_font(23, bold=True),
        fill=category_color,
    )
    y += 65

    facts = news.key_facts[:4]

    for fact in facts:
        draw.rounded_rectangle(
            (margin, y + 8, margin + 14, y + 22),
            radius=3,
            fill=category_color,
        )

        y = _draw_wrapped(
            draw,
            fact,
            (margin + 35, y),
            _font(29),
            WHITE,
            content_width - 35,
            line_spacing=10,
        )
        y += 24

    # Footer
    footer_y = HEIGHT - 130
    draw.line(
        (margin, footer_y, WIDTH - margin, footer_y),
        fill="#333333",
        width=2,
    )
    draw.text(
        (margin, footer_y + 30),
        article.source[:70],
        font=_font(20),
        fill=MUTED,
    )
    draw.text(
        (margin, footer_y + 65),
        "AINewsbot",
        font=_font(18, bold=True),
        fill=category_color,
    )

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    image.save(output, format="PNG", optimize=True)

    return str(output)