#!/usr/bin/env python3
"""The to-do list: what each oil's page is still missing.

For every page in _oils/ this reports

  photos   a front or back that is missing, a photo the page names that is
           not in assets/photos/, and anything listed under `reshoot`
  facts    label facts left empty (producer, country, olives, harvest), and
           an `acquired` that is not a real date, which would break the build
  notes    no `my_notes` yet

Usage: scripts/status.py [--photos]

  --photos  only the photo list, for standing at the shelf with a camera
"""

import argparse
import datetime
import sys

import yaml

from common import OILS, PHOTOS

FACTS = ("producer", "country", "cultivars", "harvest", "acquired", "ml")


def front_matter(path) -> dict:
    text = path.read_text()
    if not text.startswith("---"):
        return {}
    return yaml.safe_load(text.split("---", 2)[1]) or {}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--photos", action="store_true")
    args = parser.parse_args()

    pages = sorted(OILS.glob("*.md"))
    if not pages:
        print("No oils yet.")
        return 0

    complete = 0
    for path in pages:
        slug = path.stem
        try:
            oil = front_matter(path)
        except (ValueError, yaml.YAMLError) as error:
            # Most often a date that does not exist, such as 2025-13-40.
            print(f"{slug}\n  - the front matter cannot be read: {error}")
            continue
        photos = oil.get("photos") or {}
        todo = []

        for role in ("front", "back"):
            name = photos.get(role)
            if not name and role == "back" and oil.get("no_back"):
                continue
            if not name:
                todo.append(f"photo: take the {role}")
            elif not (PHOTOS / slug / name).exists():
                todo.append(f"photo: {role} is named in the page but {name} is not in assets/photos/{slug}/")
        top = photos.get("top")
        if top and not (PHOTOS / slug / top).exists():
            todo.append(f"photo: top is named in the page but {top} is not in assets/photos/{slug}/")
        if not oil.get("closure_type"):
            todo.append("photo: take the top (cap, cork or spout), so it can go in the Caps and corks article")
        for extra in photos.get("extra") or []:
            name = extra.get("file") if isinstance(extra, dict) else extra
            if name and not (PHOTOS / slug / name).exists():
                todo.append(f"photo: {name} is named in the page but is not in assets/photos/{slug}/")
        for item in oil.get("reshoot") or []:
            todo.append(f"photo: reshoot {item}")

        # A date Jekyll cannot read breaks the timeline's sorting, and with it
        # the whole build.
        acquired = oil.get("acquired")
        if acquired and not isinstance(acquired, datetime.date):
            todo.append(f"facts: acquired is not a date (YYYY-MM-DD): {acquired!r}")

        if not args.photos:
            empty = [field for field in FACTS if not oil.get(field)]
            if empty:
                todo.append("facts: " + ", ".join(empty))
            if not (oil.get("my_notes") or "").strip():
                todo.append("notes: none yet")

        if not todo:
            complete += 1
            continue
        print(f"{oil.get('title') or slug}  ({slug})")
        for item in todo:
            print(f"  - {item}")

    print(f"\n{complete} of {len(pages)} oils need nothing" + (" photographed." if args.photos else "."))
    return 0


if __name__ == "__main__":
    sys.exit(main())
