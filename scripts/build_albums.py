#!/usr/bin/env python3
"""Prepare photo albums for the site.

For every folder in images/photos/<album>/ that holds <album>-1.jpg, <album>-2.jpg, ...:
  * makes a small copy of each photo in images/photos/<album>/thumbs/ (800px on the long side),
  * records each photo's width and height in _data/albums.yml (the site uses this to
    lay out photos without jumping and to size the lightbox),
  * creates a starter _photos/<album>.md if the album has no page yet.

Run it from the repository root after adding or changing photos:

    pip3 install pillow   # once
    python3 scripts/build_albums.py

It only remakes thumbnails whose photo changed, so re-running it is cheap.
"""
import datetime
import re
import sys
from pathlib import Path

try:
    from PIL import Image, ImageOps
except ImportError:
    sys.exit("Pillow is missing. Install it with: pip3 install pillow")

ROOT = Path(__file__).resolve().parent.parent
PHOTOS = ROOT / "images" / "photos"
PAGES = ROOT / "_photos"
DATA = ROOT / "_data" / "albums.yml"
THUMB_LONG_EDGE = 800
THUMB_QUALITY = 80


def photo_number(path, album):
    m = re.fullmatch(re.escape(album) + r"-(\d+)\.jpe?g", path.name, re.IGNORECASE)
    return int(m.group(1)) if m else None


def make_thumb(src, dst):
    if dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime:
        with Image.open(dst) as t:
            return t.size
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        im.thumbnail((THUMB_LONG_EDGE, THUMB_LONG_EDGE), Image.LANCZOS)
        dst.parent.mkdir(exist_ok=True)
        im.save(dst, "JPEG", quality=THUMB_QUALITY, optimize=True, progressive=True)
        return im.size


def album_pages():
    """Map album folder name -> page file, read from each page's `set:` value."""
    pages = {}
    for page in sorted(PAGES.glob("*.md")):
        m = re.search(r"^\s+set:\s*(\S+)", page.read_text(encoding="utf-8"), re.MULTILINE)
        if m:
            pages[m.group(1)] = page
    return pages


def starter_page(album, count):
    title = album.replace("-", " ").title()
    today = datetime.date.today().isoformat()
    return f"""---
layout: photo_set
title: {title} - {datetime.date.today().year}.
permalink: /photos/{album}/
description: ""
added: {today}
year: {datetime.date.today().year}
country: ""

photos:
    set: {album}
    size: {count}
    main: 1
---
"""


def main():
    pages = album_pages()
    lines = ["# Made by scripts/build_albums.py. Do not edit by hand; re-run the script instead.", ""]
    problems = []
    for folder in sorted(p for p in PHOTOS.iterdir() if p.is_dir()):
        album = folder.name
        photos = sorted(
            (n, p) for p in folder.iterdir() if p.is_file() and (n := photo_number(p, album))
        )
        if not photos:
            continue
        numbers = [n for n, _ in photos]
        if numbers != list(range(1, len(numbers) + 1)):
            problems.append(f"{album}: photos should be numbered 1..{len(numbers)} with no gaps, found {numbers}")
        lines.append(f"{album}:")
        lines.append(f"  count: {len(photos)}")
        lines.append("  photos:")
        for n, src in photos:
            with Image.open(src) as im:
                w, h = ImageOps.exif_transpose(im).size
            tw, th = make_thumb(src, folder / "thumbs" / src.name)
            lines.append(f"    - {{n: {n}, w: {w}, h: {h}, tw: {tw}, th: {th}}}")
        if album not in pages:
            page = PAGES / f"{album}.md"
            page.write_text(starter_page(album, len(photos)), encoding="utf-8")
            print(f"Created {page.relative_to(ROOT)}: fill in title, description, year and country.")
        print(f"{album}: {len(photos)} photos")
    DATA.parent.mkdir(exist_ok=True)
    DATA.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {DATA.relative_to(ROOT)}")
    for p in problems:
        print("WARNING:", p)


if __name__ == "__main__":
    main()
