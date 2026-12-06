"""Image loading and preprocessing.

Every image is normalised to an RGB JPEG with a bounded longest side. This keeps
request payloads small (faster + cheaper on the free tier), fixes phone-camera
EXIF rotation, and gives every provider the same input.
"""

from __future__ import annotations

import base64
import hashlib
import io
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO

from PIL import Image, ImageDraw, ImageFont, ImageOps

ImageSource = str | Path | bytes | bytearray | Image.Image | BinaryIO


@dataclass(frozen=True)
class ImageInput:
    data: bytes
    mime_type: str = "image/jpeg"

    @property
    def b64(self) -> str:
        return base64.b64encode(self.data).decode("ascii")

    @property
    def digest(self) -> str:
        return hashlib.sha256(self.data).hexdigest()[:16]


def load_image(source: ImageSource | ImageInput, max_side: int = 1600) -> ImageInput:
    """Load an image from a path, bytes, PIL image or file-like object."""
    if isinstance(source, ImageInput):
        return source
    if isinstance(source, Image.Image):
        img = source
    elif isinstance(source, (bytes, bytearray)):
        img = Image.open(io.BytesIO(source))
    elif isinstance(source, (str, Path)):
        img = Image.open(Path(source))
    else:
        img = Image.open(source)

    img = ImageOps.exif_transpose(img)
    if img.mode != "RGB":
        img = img.convert("RGB")
    img.thumbnail((max_side, max_side))

    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=90)
    return ImageInput(data=buf.getvalue(), mime_type="image/jpeg")


_PALETTE = ["#FF595E", "#FFCA3A", "#8AC926", "#1982C4", "#6A4C93", "#FF924C", "#52A675", "#C5CA30"]


def _label_color(label: str) -> str:
    return _PALETTE[sum(map(ord, label.lower())) % len(_PALETTE)]


def to_pixel_box(box_2d: list[int], width: int, height: int) -> tuple[int, int, int, int] | None:
    """Convert a Gemini-style [ymin, xmin, ymax, xmax] box (0-1000) to pixel (x0, y0, x1, y1).

    Returns None for malformed boxes. Swapped or out-of-range coordinates are repaired.
    """
    if len(box_2d) != 4:
        return None
    ymin, xmin, ymax, xmax = (min(max(int(v), 0), 1000) for v in box_2d)
    ymin, ymax = sorted((ymin, ymax))
    xmin, xmax = sorted((xmin, xmax))
    if ymin == ymax or xmin == xmax:
        return None
    return (
        round(xmin / 1000 * width),
        round(ymin / 1000 * height),
        round(xmax / 1000 * width),
        round(ymax / 1000 * height),
    )


def draw_boxes(image: ImageInput, boxes: list[tuple[str, list[int]]]) -> bytes:
    """Draw labelled boxes on the image and return PNG bytes."""
    img = Image.open(io.BytesIO(image.data)).convert("RGB")
    draw = ImageDraw.Draw(img)
    width, height = img.size
    line = max(2, round(max(width, height) / 400))
    try:
        font = ImageFont.load_default(size=max(12, round(max(width, height) / 60)))
    except TypeError:  # Pillow < 10.1
        font = ImageFont.load_default()

    for label, box_2d in boxes:
        px = to_pixel_box(box_2d, width, height)
        if px is None:
            continue
        color = _label_color(label)
        draw.rectangle(px, outline=color, width=line)
        tx0, ty0, tx1, ty1 = draw.textbbox((px[0], px[1]), label, font=font)
        text_h = ty1 - ty0
        top = px[1] - text_h - 4 if px[1] - text_h - 4 >= 0 else px[1]
        draw.rectangle((px[0], top, px[0] + (tx1 - tx0) + 6, top + text_h + 4), fill=color)
        draw.text((px[0] + 3, top + 2 - (ty0 - px[1])), label, fill="black", font=font)

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()
