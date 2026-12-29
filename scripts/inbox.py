#!/usr/bin/env python3
"""Empty inbox/ into originals/ and index what is waiting to be matched.

inbox/ is only a place to drop things. This script

  1. unpacks every zip in inbox/ and moves the zip to inbox/archive/
     (it has been fully unpacked and can be deleted);
  2. moves every photo to originals/unsorted/<date taken>/, under the name
     the camera gave it. A photo that is already somewhere in originals/,
     byte for byte, is a duplicate and is dropped;
  3. indexes originals/unsorted/ into .work/:

       manifest.tsv     number, file, date taken, size, rough location
       sheet-NN.jpg     contact sheets, each photo labelled with its number
       preview/NNN.jpg  a mid-sized copy of each photo, for reading labels

Photos are numbered in the order they were taken, so the front and back of
one bottle usually sit next to each other. The numbers are only good until
the next run: file photos by path (scripts/add_photo.py), which moves them
out of unsorted/ and into originals/<oil>/.

Usage: scripts/inbox.py
"""

import hashlib
import shutil
import sys
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from common import IMAGE_SUFFIXES, INBOX, ORIGINALS, ROOT, is_image, location, open_upright, taken_at

ARCHIVE = INBOX / "archive"
UNPACKING = INBOX / ".unpacking"
UNSORTED = ORIGINALS / "unsorted"
WORK = ROOT / ".work"
THUMB = 320
COLUMNS, ROWS = 5, 4
LABEL = 26


def digest(path: Path) -> str:
    h = hashlib.sha1()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def unpack_zips() -> None:
    for archive in sorted(INBOX.glob("*.zip")):
        target = UNPACKING / archive.stem
        skipped = 0
        with zipfile.ZipFile(archive) as z:
            for member in z.infolist():
                name = Path(member.filename)
                if member.is_dir():
                    continue
                # Photos only, and only by file name: nothing in the archive
                # chooses where it lands.
                if name.suffix.lower() not in IMAGE_SUFFIXES:
                    skipped += 1
                    continue
                dest = target / name.name
                dest.parent.mkdir(parents=True, exist_ok=True)
                with z.open(member) as src, open(dest, "wb") as out:
                    shutil.copyfileobj(src, out)
        ARCHIVE.mkdir(exist_ok=True)
        shutil.move(str(archive), ARCHIVE / archive.name)
        note = f" ({skipped} files that are not photos were left in the zip)" if skipped else ""
        print(f"unpacked {archive.name}{note}")


def empty_inbox() -> None:
    """Move every photo in inbox/ to originals/unsorted/<date>/."""
    waiting = [p for p in INBOX.rglob("*") if is_image(p) and ARCHIVE not in p.parents]
    if not waiting:
        return
    known = {digest(p) for p in ORIGINALS.rglob("*") if is_image(p)}
    moved = duplicates = 0
    for path in sorted(waiting):
        h = digest(path)
        if h in known:
            path.unlink()
            duplicates += 1
            continue
        when = taken_at(path)
        folder = UNSORTED / (f"{when:%Y-%m-%d}" if when else "undated")
        folder.mkdir(parents=True, exist_ok=True)
        dest = folder / path.name
        n = 2
        while dest.exists():  # same camera name, different photo
            dest = folder / f"{path.stem}-{n}{path.suffix}"
            n += 1
        shutil.move(str(path), dest)
        known.add(h)
        moved += 1
    # Folders the photos came in are empty now.
    for folder in sorted((p for p in INBOX.rglob("*") if p.is_dir() and p != ARCHIVE), reverse=True):
        if not any(folder.iterdir()):
            folder.rmdir()
    print(f"{moved} photos moved to originals/unsorted/, {duplicates} duplicates dropped")


def index_unsorted() -> int:
    photos = [p for p in UNSORTED.rglob("*") if is_image(p)] if UNSORTED.exists() else []
    # Only what an earlier run of this script made; anything else here stays.
    shutil.rmtree(WORK / "preview", ignore_errors=True)
    for old in WORK.glob("sheet-[0-9][0-9].jpg"):
        old.unlink()
    if not photos:
        print("Nothing is waiting in originals/unsorted/.")
        return 0
    dated = [(taken_at(p), p) for p in photos]
    dated.sort(key=lambda item: (item[0] is None, item[0] or 0, str(item[1])))
    (WORK / "preview").mkdir(parents=True)

    font = ImageFont.load_default(size=18)
    per_sheet = COLUMNS * ROWS
    rows = ["number\tfile\ttaken\twidth\theight\tlatitude\tlongitude"]
    sheet = None

    for index, (when, path) in enumerate(dated, start=1):
        image = open_upright(path).convert("RGB")
        width, height = image.size

        preview = image.copy()
        preview.thumbnail((1400, 1400), Image.LANCZOS)
        preview.save(WORK / "preview" / f"{index:03d}.jpg", "JPEG", quality=85)

        slot = (index - 1) % per_sheet
        if slot == 0:
            sheet = Image.new("RGB", (COLUMNS * THUMB, ROWS * (THUMB + LABEL)), "white")
        thumb = image.copy()
        thumb.thumbnail((THUMB - 8, THUMB - 8), Image.LANCZOS)
        x = (slot % COLUMNS) * THUMB
        y = (slot // COLUMNS) * (THUMB + LABEL)
        sheet.paste(thumb, (x + (THUMB - thumb.width) // 2, y + LABEL + (THUMB - thumb.height) // 2))
        label = f"{index:03d}  {when:%Y-%m-%d}" if when else f"{index:03d}  no date"
        ImageDraw.Draw(sheet).text((x + 6, y + 3), label, fill="black", font=font)
        if slot == per_sheet - 1 or index == len(dated):
            sheet.save(WORK / f"sheet-{(index - 1) // per_sheet + 1:02d}.jpg", "JPEG", quality=85)

        rows.append("\t".join([
            f"{index:03d}",
            str(path.relative_to(ROOT)),
            f"{when:%Y-%m-%d %H:%M:%S}" if when else "",
            str(width),
            str(height),
            *(str(x) for x in (location(path) or ("", ""))),
        ]))

    (WORK / "manifest.tsv").write_text("\n".join(rows) + "\n")
    undated = sum(1 for when, _ in dated if when is None)
    print(f"{len(dated)} photos waiting to be matched, {undated} without a date.")
    print("See .work/manifest.tsv and the .work/sheet-NN.jpg files.")
    return len(dated)


def main() -> int:
    unpack_zips()
    empty_inbox()
    index_unsorted()
    return 0


if __name__ == "__main__":
    sys.exit(main())
