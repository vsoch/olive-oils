#!/usr/bin/env python3
"""File one photo under an oil.

Moves the original to originals/<oil>/<role>.<ext> and writes the copy the
site shows to assets/photos/<oil>/<role>.jpg: turned upright, resized, and
with no EXIF data (so no date and no location is published).

Prints the date the photo was taken, which is what goes in the page's
`acquired` field when this is the first photo of the bottle.

Usage: scripts/add_photo.py PHOTO OIL ROLE [--copy] [--replace]

  PHOTO   path to the photo, usually something in originals/unsorted/
  OIL     the page's slug, e.g. sciabica-mission-2025
  ROLE    front, back, or a name for an extra shot (neck, box, tin-side)
  --copy     leave PHOTO where it is instead of moving it
  --replace  overwrite a photo already filed under this role (a reshoot)
"""

import argparse
import re
import shutil
import sys
from pathlib import Path

from common import ORIGINALS, PHOTOS, ROOT, has_location, is_image, open_upright, save_for_web, taken_at

NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("photo", type=Path)
    parser.add_argument("oil")
    parser.add_argument("role")
    parser.add_argument("--copy", action="store_true")
    parser.add_argument("--replace", action="store_true")
    args = parser.parse_args()

    if not is_image(args.photo):
        parser.error(f"{args.photo} is not a photo")
    for label, value in (("OIL", args.oil), ("ROLE", args.role)):
        if not NAME.match(value):
            parser.error(f"{label} must be lower-case letters, digits and hyphens: {value!r}")

    web = PHOTOS / args.oil / f"{args.role}.jpg"
    original_dir = ORIGINALS / args.oil
    existing = list(original_dir.glob(f"{args.role}.*")) if original_dir.exists() else []
    if (web.exists() or existing) and not args.replace:
        print(f"{args.oil} already has a {args.role} photo. Pass --replace for a reshoot.", file=sys.stderr)
        return 1

    when = taken_at(args.photo)
    located = has_location(args.photo)
    save_for_web(open_upright(args.photo), web)

    for old in existing:
        old.unlink()
    original_dir.mkdir(parents=True, exist_ok=True)
    original = original_dir / f"{args.role}{args.photo.suffix.lower()}"
    if args.copy:
        shutil.copy2(args.photo, original)
    else:
        shutil.move(str(args.photo), original)

    print(f"site copy  {web.relative_to(ROOT)}")
    print(f"original   {original.relative_to(ROOT)}")
    print(f"taken      {when:%Y-%m-%d}" if when else "taken      unknown (no date in the photo)")
    if located:
        print("note       the original records a location; the site copy does not")
    return 0


if __name__ == "__main__":
    sys.exit(main())
