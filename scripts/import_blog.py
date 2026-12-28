#!/usr/bin/env python3
"""Bring the Olive Oil Girl blog posts into the site as stories.

Each post becomes _stories/<name>.md: my words as written, with the
pictures saved under assets/photos/stories/<name>/ (resized, no EXIF). A
story that already exists is left alone unless --replace is given, so a
story can be edited by hand afterwards.

Usage: scripts/import_blog.py [--replace] [--feed FILE]
"""

import argparse
import html
import io
import json
import re
import sys
import urllib.request
from html.parser import HTMLParser

from PIL import Image

from common import PHOTOS, ROOT, save_for_web

FEED = "https://olive-oil-girl.blogspot.com/feeds/posts/default?alt=json&max-results=500"
STORIES = ROOT / "_stories"
AGENT = {"User-Agent": "Mozilla/5.0 (blog import)"}

BLOCKS = {"p", "div", "h2", "h3", "h4", "ul", "ol", "li", "blockquote"}
HEADINGS = {"h2": "## ", "h3": "### ", "h4": "#### "}


def fetch(url: str) -> bytes:
    with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=60) as reply:
        return reply.read()


def full_size(src: str) -> str:
    """Blogger serves any size; ask for the big one."""
    src = re.sub(r"=[wsh]\d+(-[a-z0-9]+)*$", "=s1600", src)
    src = re.sub(r"/(s\d+|w\d+-h\d+)(-[a-z0-9]+)*/(?=[^/]+$)", "/s1600/", src)
    if "/img/a/" in src and "=" not in src.rsplit("/", 1)[-1]:
        src += "=s1600"
    return src


def clean(text: str) -> str:
    """Keep Markdown and Liquid from reading meaning into ordinary text."""
    text = text.replace("\xa0", " ")
    text = re.sub(r"([*`|\[\]])", r"\\\1", text)
    return text.replace("{", "&#123;").replace("}", "&#125;")


class Post(HTMLParser):
    """Turns one post's HTML into Markdown paragraphs and a list of pictures."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []          # finished blocks
        self.line = []         # the paragraph being written
        self.prefix = ""       # "## ", "- ", "> "
        self.quote = 0
        self.lists = []
        self.link = None       # [href, text so far]
        self.images = []       # source URLs, in order

    def flush(self):
        text = "".join(self.line)
        self.line = []
        text = re.sub(r"[ \t]+", " ", text)
        parts = [p.strip() for p in re.split(r"\n\s*\n", text)]
        for part in parts:
            part = re.sub(r" ?\n ?", "  \n", part).strip()
            if not part:
                continue
            lead = self.prefix or ("> " if self.quote else "")
            self.prefix = ""
            self.out.append(lead + part.replace("\n", "\n" + ("> " if self.quote else "")))

    def write(self, text):
        (self.link[1] if self.link else self.line).append(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in BLOCKS:
            self.flush()
            if tag in HEADINGS:
                self.prefix = HEADINGS[tag]
            elif tag in ("ul", "ol"):
                self.lists.append([tag, 0])
            elif tag == "li" and self.lists:
                self.lists[-1][1] += 1
                self.prefix = "- " if self.lists[-1][0] == "ul" else f"{self.lists[-1][1]}. "
            elif tag == "blockquote":
                self.quote += 1
        elif tag == "br":
            self.write("\n")
        elif tag in ("i", "em"):
            self.write("*")
        elif tag in ("b", "strong"):
            self.write("**")
        elif tag == "a" and a.get("href"):
            self.link = [a["href"], []]
        elif tag == "img" and a.get("src"):
            self.flush()
            self.images.append(a["src"])
            self.out.append(f"@@photo {len(self.images)}@@")
        elif tag == "iframe" and a.get("src"):
            self.flush()
            video = re.search(r"youtube\.com/embed/([\w-]+)", a["src"])
            if video:
                self.out.append(f"[Watch the video on YouTube](https://www.youtube.com/watch?v={video.group(1)})")

    def handle_endtag(self, tag):
        if tag in BLOCKS:
            self.flush()
            if tag in ("ul", "ol") and self.lists:
                self.lists.pop()
            elif tag == "blockquote":
                self.quote = max(0, self.quote - 1)
        elif tag in ("i", "em"):
            self.write("*")
        elif tag in ("b", "strong"):
            self.write("**")
        elif tag == "a" and self.link:
            href, text = self.link
            self.link = None
            text = "".join(text).strip()
            if text:  # a link around nothing but a picture is just the picture
                self.write(f"[{text}]({href})")

    def handle_data(self, data):
        self.write(clean(data))


def tidy(blocks):
    """Drop empty emphasis left behind by the editor, e.g. '**  **'."""
    done = []
    for block in blocks:
        block = re.sub(r"\*\*\s*\*\*|(?<!\*)\*\s*\*(?!\*)", "", block).strip()
        if block and block not in ("-", ">"):
            done.append(block)
    return done


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--replace", action="store_true")
    parser.add_argument("--feed", help="a saved copy of the feed, instead of fetching it")
    args = parser.parse_args()

    raw = open(args.feed, "rb").read() if args.feed else fetch(FEED)
    entries = json.loads(raw)["feed"].get("entry", [])
    STORIES.mkdir(exist_ok=True)

    for entry in sorted(entries, key=lambda e: e["published"]["$t"]):
        url = next(l["href"] for l in entry["link"] if l["rel"] == "alternate")
        name = url.rsplit("/", 1)[1].removesuffix(".html")
        page = STORIES / f"{name}.md"
        if page.exists() and not args.replace:
            print(f"kept      {page.relative_to(ROOT)}")
            continue

        post = Post()
        post.feed(entry["content"]["$t"])
        post.flush()
        blocks = tidy(post.out)

        photos = {}
        for number, src in enumerate(post.images, 1):
            target = PHOTOS / "stories" / name / f"{number:02d}.jpg"
            try:
                save_for_web(Image.open(io.BytesIO(fetch(full_size(src)))), target)
                photos[number] = target.name
            except Exception as error:  # a picture that has gone missing upstream
                print(f"  picture {number} could not be fetched: {error}", file=sys.stderr)

        body = []
        for block in blocks:
            match = re.fullmatch(r"@@photo (\d+)@@", block)
            if not match:
                body.append(block)
            elif int(match.group(1)) in photos:
                body.append('{% include story-photo.html file="' + photos[int(match.group(1))] + '" %}')

        title = html.unescape(entry["title"]["$t"]).strip()
        tags = [c["term"] for c in entry.get("category", [])]
        front = [
            "---",
            "title: " + json.dumps(title, ensure_ascii=False),
            "date: " + entry["published"]["$t"][:10],
            "original_url: " + json.dumps(url),
            "tags: " + json.dumps(tags, ensure_ascii=False),
            "cover: " + json.dumps(photos.get(1, "")),
            "---",
            "",
        ]
        page.write_text("\n".join(front) + "\n\n".join(body) + "\n")
        print(f"wrote     {page.relative_to(ROOT)}  ({len(photos)} pictures)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
