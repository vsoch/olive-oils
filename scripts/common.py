"""Shared helpers for the photo scripts."""

from datetime import datetime
from pathlib import Path

from PIL import Image, ImageOps

try:  # iPhone photos are usually HEIC
    import pillow_heif

    pillow_heif.register_heif_opener()
except ImportError:  # JPEG and PNG still work without it
    pass

ROOT = Path(__file__).resolve().parent.parent
INBOX = ROOT / "inbox"
ORIGINALS = ROOT / "originals"
PHOTOS = ROOT / "assets" / "photos"
OILS = ROOT / "_oils"

IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".heic", ".heif", ".webp", ".tif", ".tiff"}

EXIF_IFD = 0x8769
GPS_IFD = 0x8825
DATETIME_ORIGINAL = 36867
DATETIME = 306


def is_image(path: Path) -> bool:
    return path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES


def open_upright(path: Path) -> Image.Image:
    """Open a photo and turn it the way the camera was held."""
    return ImageOps.exif_transpose(Image.open(path))


def taken_at(path: Path):
    """When the photo was taken, from its EXIF data, or None."""
    with Image.open(path) as image:
        exif = image.getexif()
    for value in (exif.get_ifd(EXIF_IFD).get(DATETIME_ORIGINAL), exif.get(DATETIME)):
        if not value:
            continue
        try:
            return datetime.strptime(str(value).strip("\x00 "), "%Y:%m:%d %H:%M:%S")
        except ValueError:
            continue
    return None


def has_location(path: Path) -> bool:
    """Whether the photo records where it was taken."""
    with Image.open(path) as image:
        return bool(image.getexif().get_ifd(GPS_IFD))


def location(path: Path):
    """Roughly where the photo was taken, as (latitude, longitude), or None.

    Rounded to two decimal places, about a kilometre: enough to tell which
    city, and only ever written to the git-ignored inbox index.
    """
    with Image.open(path) as image:
        gps = image.getexif().get_ifd(GPS_IFD)
    try:
        def degrees(value, ref):
            d, m, s = (float(x) for x in value)
            sign = -1 if ref in ("S", "W") else 1
            return round(sign * (d + m / 60 + s / 3600), 2)
        return degrees(gps[2], gps[1]), degrees(gps[4], gps[3])
    except (KeyError, TypeError, ValueError, ZeroDivisionError):
        return None


def save_for_web(image: Image.Image, dest: Path, long_edge: int = 1600) -> None:
    """Write a resized JPEG that carries no EXIF data at all."""
    image = image.convert("RGB")
    image.thumbnail((long_edge, long_edge), Image.LANCZOS)
    clean = Image.new("RGB", image.size)
    clean.paste(image)  # a fresh image: nothing of the original's metadata comes along
    dest.parent.mkdir(parents=True, exist_ok=True)
    clean.save(dest, "JPEG", quality=85, optimize=True, progressive=True)
