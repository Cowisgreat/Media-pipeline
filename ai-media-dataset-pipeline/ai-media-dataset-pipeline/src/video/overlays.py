"""Text and graphic overlay generation for video compositions.

Provides utilities for creating overlay assets (text cards, lower thirds,
watermarks) that can be composited into video via MLT or Pillow.
"""

from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont


def create_text_card(
    text: str,
    width: int = 1920,
    height: int = 1080,
    font_size: int = 72,
    text_color: str = "#FFFFFF",
    bg_color: str = "#000000",
    output_path: str | Path | None = None,
) -> Image.Image:
    """Create a simple text card image.

    Args:
        text: Text to display.
        width: Image width.
        height: Image height.
        font_size: Font size in pixels.
        text_color: Text color hex.
        bg_color: Background color hex.
        output_path: Optional path to save the image.

    Returns:
        PIL Image object.
    """
    img = Image.new("RGB", (width, height), bg_color)
    draw = ImageDraw.Draw(img)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", font_size)
    except (OSError, IOError):
        font = ImageFont.load_default()

    # Center text
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    x = (width - text_width) // 2
    y = (height - text_height) // 2
    draw.text((x, y), text, fill=text_color, font=font)

    if output_path:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(str(output_path))

    return img


def create_lower_third(
    title: str,
    subtitle: str = "",
    width: int = 1920,
    height: int = 1080,
    bar_height: int = 120,
    bar_color: str = "#1a1a2e",
    text_color: str = "#FFFFFF",
    output_path: str | Path | None = None,
) -> Image.Image:
    """Create a lower-third overlay (transparent background with text bar)."""
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Draw bar
    bar_y = height - bar_height - 80
    draw.rectangle(
        [(50, bar_y), (width - 50, bar_y + bar_height)],
        fill=bar_color + "CC",
    )

    try:
        font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 36)
        font_sub = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24)
    except (OSError, IOError):
        font_title = ImageFont.load_default()
        font_sub = font_title

    draw.text((80, bar_y + 15), title, fill=text_color, font=font_title)
    if subtitle:
        draw.text((80, bar_y + 60), subtitle, fill="#CCCCCC", font=font_sub)

    if output_path:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(str(output_path))

    return img


def create_watermark(
    text: str = "AI TRAINING DATA",
    width: int = 1920,
    height: int = 1080,
    opacity: int = 40,
    output_path: str | Path | None = None,
) -> Image.Image:
    """Create a diagonal watermark overlay."""
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 48)
    except (OSError, IOError):
        font = ImageFont.load_default()

    color = (255, 255, 255, opacity)

    # Tile watermark text diagonally
    for y in range(-height, height * 2, 150):
        for x in range(-width, width * 2, 500):
            draw.text((x + y // 2, y), text, fill=color, font=font)

    if output_path:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(str(output_path))

    return img
