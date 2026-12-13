#!/usr/bin/env python3
"""Prepare photo albums for the site.

For every folder in images/photos/<album>/ that holds <album>-1.jpg, <album>-2.jpg, ...:
  * makes a small copy of each photo in images/photos/<album>/thumbs/ (800px on the long side),
  * makes a light WebP copy of each photo in images/photos/<album>/web/ (1600px on the long side),
    which album pages show on phones and sharp (retina) screens instead of the full photo,
  * records each photo's width and height in _data/albums.yml (the site uses this to
    lay out photos without jumping and to size the lightbox),
  * creates a starter _photos/<album>.md if the album has no page yet,
  * makes light WebP copies, in several widths, of the photos used in trip posts
    (the `image:` cover and {% include trip-photo.html %}), in images/sized/, listed in _data/post_images.yml.

Run it from the repository root after adding or changing photos:

    pip3 install pillow   # once
    python3 scripts/build_albums.py

`python3 scripts/build_albums.py --check` changes nothing and only reports photos that have not been
processed yet (no thumbnail, WebP copy, album data or page). The build check on pull requests runs it.

It only remakes thumbnails and WebP copies whose photo changed, so re-running it is cheap.
"""
import datetime
import re
import sys
from pathlib import Path

try:
    from PIL import Image, ImageOps
except ImportError:
    Image = ImageOps = None  # only needed to build, not for --check

ROOT = Path(__file__).resolve().parent.parent
PHOTOS = ROOT / "images" / "photos"
PAGES = ROOT / "_photos"
DATA = ROOT / "_data" / "albums.yml"
POSTS = ROOT / "_posts"
SIZED = ROOT / "images" / "sized"
POST_IMAGES = ROOT / "_data" / "post_images.yml"
POST_WIDTHS = (480, 800, 1200, 1600)
WEBP_QUALITY = 78
THUMB_LONG_EDGE = 800
THUMB_QUALITY = 80
WEB_LONG_EDGE = 1600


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


def make_web(src, dst):
    """WebP copy of an album photo, 1600px on the long side (or the photo's own size if it is smaller)."""
    if dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime:
        with Image.open(dst) as t:
            return t.size
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        im.thumbnail((WEB_LONG_EDGE, WEB_LONG_EDGE), Image.LANCZOS)
        dst.parent.mkdir(exist_ok=True)
        im.save(dst, "WEBP", quality=WEBP_QUALITY, method=6)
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


def post_image_paths():
    """Site paths (/images/...) of every image used in a trip post: covers and trip-photo includes."""
    paths = set()
    for post in sorted(POSTS.glob("*.m*d*")):
        text = post.read_text(encoding="utf-8")
        # The cover photo: `image: /images/...` or `image:` with `path: /images/...` under it.
        for m in re.finditer(r"^(?:image:|\s+path:)\s*[\"']?(/images/[^\s\"'#]+)", text, re.MULTILINE):
            paths.add(m.group(1))
        for inc in re.finditer(r"{%-?\s*include\s+trip-photo\.html(.*?)-?%}", text, re.DOTALL):
            args = dict(re.findall(r"(\w+)=\s*[\"']?([^\s\"']+)", inc.group(1)))
            if "set" in args and "n" in args:
                paths.add(f"/images/photos/{args['set']}/{args['set']}-{args['n']}.jpg")
            elif args.get("src", "").startswith("/images/"):
                paths.add(args["src"])
    return sorted(paths)


def build_post_images():
    """WebP copies of post images at POST_WIDTHS, plus the data the site needs to pick one per screen."""
    lines = [
        "# Made by scripts/build_albums.py. Do not edit by hand; re-run the script instead.",
        "# Light WebP copies of the images used in trip posts, keyed by the original image path.",
        "",
    ]
    made = set()
    for path in post_image_paths():
        src = ROOT / path.lstrip("/")
        if not src.exists():
            print(f"WARNING: a post uses {path}, which does not exist")
            continue
        with Image.open(src) as im:
            im = ImageOps.exif_transpose(im).convert("RGB")
            w, h = im.size
            widths = [x for x in POST_WIDTHS if x < w] + ([w] if w <= POST_WIDTHS[-1] else [])
            stem = Path(path).with_suffix("")
            for x in widths:
                dst = SIZED / f"{stem.relative_to('/images')}-{x}.webp"
                made.add(dst)
                if dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime:
                    continue
                dst.parent.mkdir(parents=True, exist_ok=True)
                im.resize((x, round(h * x / w)), Image.LANCZOS).save(dst, "WEBP", quality=WEBP_QUALITY, method=6)
        entry = f"w: {w}, h: {h}, webp: [{', '.join(map(str, widths))}]"
        m = re.fullmatch(r"/images/photos/([^/]+)/\1-(\d+)\.jpe?g", path)
        if m:
            thumb = src.parent / "thumbs" / src.name
            if thumb.exists():
                with Image.open(thumb) as t:
                    entry += f", jpg: /images/photos/{m.group(1)}/thumbs/{src.name}, jw: {t.size[0]}"
        lines.append(f'"{path}": {{{entry}}}')
    # Remove copies of images that no post uses any more.
    for old in SIZED.rglob("*.webp") if SIZED.exists() else []:
        if old not in made:
            old.unlink()
            print(f"Removed {old.relative_to(ROOT)} (no post uses it now)")
    POST_IMAGES.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {POST_IMAGES.relative_to(ROOT)} ({len(lines) - 3} images)")


def main():
    pages = album_pages()
    lines = ["# Made by scripts/build_albums.py. Do not edit by hand; re-run the script instead.", ""]
    problems = []
    for folder in sorted(p for p in PHOTOS.iterdir() if p.is_dir()):
        album = folder.name
        photos = album_photos(folder)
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
            lw, _ = make_web(src, folder / "web" / f"{src.stem}.webp")
            lines.append(f"    - {{n: {n}, w: {w}, h: {h}, tw: {tw}, th: {th}, lw: {lw}}}")
        if album not in pages:
            page = PAGES / f"{album}.md"
            page.write_text(starter_page(album, len(photos)), encoding="utf-8")
            print(f"Created {page.relative_to(ROOT)}: fill in title, description, year and country.")
        print(f"{album}: {len(photos)} photos")
    DATA.parent.mkdir(exist_ok=True)
    DATA.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {DATA.relative_to(ROOT)}")
    build_post_images()
    for p in problems:
        print("WARNING:", p)


def album_photos(folder):
    album = folder.name
    return sorted((n, p) for p in folder.iterdir() if p.is_file() and (n := photo_number(p, album)))


def check():
    """List what a run of this script would still have to make. Needs no Pillow and writes nothing."""
    missing = []
    pages = album_pages()
    data = DATA.read_text(encoding="utf-8") if DATA.exists() else ""
    for folder in sorted(p for p in PHOTOS.iterdir() if p.is_dir()):
        album = folder.name
        photos = album_photos(folder)
        if not photos:
            continue
        m = re.search(rf"^{re.escape(album)}:\n  count: (\d+)", data, re.MULTILINE)
        if not m or int(m.group(1)) != len(photos):
            missing.append(f"{album}: {len(photos)} photos, but _data/albums.yml does not list them all")
        if album not in pages:
            missing.append(f"{album}: no page in _photos/")
        for _, src in photos:
            for copy in (folder / "thumbs" / src.name, folder / "web" / f"{src.stem}.webp"):
                if not copy.exists():
                    missing.append(f"{copy.relative_to(ROOT)} is missing")
    posts = POST_IMAGES.read_text(encoding="utf-8") if POST_IMAGES.exists() else ""
    for path in post_image_paths():
        if f'"{path}":' not in posts:
            missing.append(f"{path} is used in a post but has no light copies in _data/post_images.yml")
    for line in missing:
        print("MISSING:", line)
    if missing:
        sys.exit(f"{len(missing)} missing. Run python3 scripts/build_albums.py and commit what it makes.")
    print("All photos are processed.")


if __name__ == "__main__":
    if "--check" in sys.argv[1:]:
        check()
    elif Image is None:
        sys.exit("Pillow is missing. Install it with: pip3 install pillow")
    else:
        main()
