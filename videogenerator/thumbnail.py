
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


WIDTH = 1280
HEIGHT = 720


def get_font(size: int, bold: bool = False):
    font_paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",

        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"
        if bold
        else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]

    for path in font_paths:
        if Path(path).exists():
            return ImageFont.truetype(path, size)

    return ImageFont.load_default()


def wrap_title(text, font, draw, max_width):
    words = text.split()
    lines = []
    current = ""

    for word in words:
        candidate = f"{current} {word}".strip()
        width = draw.textbbox(
            (0, 0), candidate, font=font
        )[2]

        if width <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word

    if current:
        lines.append(current)

    return lines


def create_thumbnail(
    title: str,
    output_path: str,
    category: str = "AI NEWS",
    source: str = "",
) -> str:

    if not title.strip():
        raise ValueError("Thumbnail title cannot be empty.")

    image = Image.new(
        "RGB",
        (WIDTH, HEIGHT),
        (10, 20, 40),
    )

    draw = ImageDraw.Draw(image)

    # Background gradient
    for y in range(HEIGHT):
        ratio = y / HEIGHT

        color = (
            int(10 + ratio * 10),
            int(20 + ratio * 15),
            int(40 + ratio * 30),
        )

        draw.line(
            (0, y, WIDTH, y),
            fill=color,
        )

    # Decorative circles
    draw.ellipse(
        (850, 80, 1370, 600),
        outline=(35, 100, 150),
        width=5,
    )

    draw.ellipse(
        (950, 180, 1270, 500),
        outline=(40, 130, 180),
        width=3,
    )

    # Category label
    category_font = get_font(25, bold=True)

    draw.rounded_rectangle(
        (75, 65, 340, 115),
        radius=12,
        fill=(0, 145, 180),
    )

    draw.text(
        (95, 75),
        category.upper(),
        font=category_font,
        fill=(255, 255, 255),
    )

    # Main title
    title_font = get_font(65, bold=True)

    lines = wrap_title(
        title,
        title_font,
        draw,
        max_width=850,
    )

    if len(lines) > 4:
        lines = lines[:4]
        lines[-1] = lines[-1].rstrip(" .") + "..."

    y_position = 190

    for line in lines:
        draw.text(
            (75, y_position),
            line,
            font=title_font,
            fill=(255, 255, 255),
            stroke_width=1,
            stroke_fill=(10, 20, 40),
        )

        y_position += 82

    # Accent line
    draw.rounded_rectangle(
        (75, 570, 230, 580),
        radius=5,
        fill=(0, 190, 220),
    )

    # Footer
    footer_font = get_font(22, bold=True)

    draw.text(
        (75, 615),
        "AI NEWS EXPLAINER",
        font=footer_font,
        fill=(130, 190, 210),
    )

    if source:
        source_font = get_font(18)

        draw.text(
            (900, 620),
            source[:35],
            font=source_font,
            fill=(180, 195, 210),
        )

    output_file = Path(output_path)
    output_file.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    image.save(
        output_file,
        format="JPEG",
        quality=95,
        optimize=True,
    )

    return str(output_file.resolve())
