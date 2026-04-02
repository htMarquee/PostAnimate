"""Image preparation utilities for poster animation.

Handles resizing and padding poster images to appropriate dimensions for the
Kling AI API while preserving the 27:40 movie poster aspect ratio.
"""

import logging
from pathlib import Path

from PIL import Image

from poster_animator.config import POSTER_WIDTH_INCHES, POSTER_HEIGHT_INCHES

logger = logging.getLogger(__name__)

# Kling AI recommended minimum dimension is 300px per side.
# We target a resolution that balances quality with upload size.
# Max recommended input: ~1920px on the long side.
TARGET_LONG_SIDE = 1920


def compute_poster_dimensions(long_side: int = TARGET_LONG_SIDE) -> tuple[int, int]:
    """Compute pixel dimensions preserving the 27:40 poster aspect ratio.

    Args:
        long_side: Maximum pixel count for the longer dimension (height).

    Returns:
        (width, height) tuple in pixels.
    """
    # Poster is taller than wide (27w x 40h), so height is the long side
    height = long_side
    width = int(round(height * POSTER_WIDTH_INCHES / POSTER_HEIGHT_INCHES))
    # Ensure even dimensions for video encoding compatibility
    width = width if width % 2 == 0 else width + 1
    height = height if height % 2 == 0 else height + 1
    return width, height


def prepare_poster_image(
    input_path: str | Path,
    output_path: str | Path | None = None,
    long_side: int = TARGET_LONG_SIDE,
    fit_mode: str = "contain",
) -> Path:
    """Resize and prepare a poster image for the Kling AI API.

    Since the Kling image-to-video API derives output aspect ratio from the
    input image, this function ensures the image matches the standard movie
    poster ratio (27:40) before submission.

    Args:
        input_path: Path to the source poster image.
        output_path: Where to save the prepared image. If None, saves next to
            the input with a '_prepared' suffix.
        long_side: Target pixel count for the longer dimension.
        fit_mode: How to handle images that don't match poster ratio:
            - "contain": Fit within poster bounds, pad with black bars.
            - "cover": Fill poster bounds, crop excess.
            - "stretch": Stretch to fit (may distort).

    Returns:
        Path to the prepared image file.
    """
    input_path = Path(input_path)
    if output_path is None:
        output_path = input_path.with_stem(f"{input_path.stem}_prepared")
    output_path = Path(output_path)

    target_w, target_h = compute_poster_dimensions(long_side)
    logger.info(
        "Preparing poster image: %s -> %dx%d (%s)",
        input_path.name, target_w, target_h, fit_mode,
    )

    img = Image.open(input_path).convert("RGB")
    src_w, src_h = img.size
    src_ratio = src_w / src_h
    target_ratio = target_w / target_h

    if fit_mode == "stretch":
        img = img.resize((target_w, target_h), Image.LANCZOS)

    elif fit_mode == "cover":
        # Scale so the image fully covers the target, then center-crop
        if src_ratio > target_ratio:
            # Source is wider: match height, crop width
            scale = target_h / src_h
        else:
            # Source is taller: match width, crop height
            scale = target_w / src_w
        new_w = int(round(src_w * scale))
        new_h = int(round(src_h * scale))
        img = img.resize((new_w, new_h), Image.LANCZOS)
        left = (new_w - target_w) // 2
        top = (new_h - target_h) // 2
        img = img.crop((left, top, left + target_w, top + target_h))

    else:  # contain
        # Scale to fit within target, pad remaining space with black
        if src_ratio > target_ratio:
            # Source is wider: match width, pad height
            scale = target_w / src_w
        else:
            # Source is taller: match height, pad width
            scale = target_h / src_h
        new_w = int(round(src_w * scale))
        new_h = int(round(src_h * scale))
        img = img.resize((new_w, new_h), Image.LANCZOS)
        canvas = Image.new("RGB", (target_w, target_h), (0, 0, 0))
        paste_x = (target_w - new_w) // 2
        paste_y = (target_h - new_h) // 2
        canvas.paste(img, (paste_x, paste_y))
        img = canvas

    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path, quality=95)
    logger.info("Prepared image saved: %s", output_path)
    return output_path
