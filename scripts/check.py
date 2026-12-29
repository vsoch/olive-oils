#!/usr/bin/env python3
"""Check a built copy of the site: every internal link and picture exists.

Usage: bundle exec jekyll build -d /tmp/olive-build-check && scripts/check.py [FOLDER]
"""

import html
import json
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import unquote

site = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/olive-build-check")
base = re.search(r'^baseurl:\s*"?([^"\s]*)', (Path(__file__).parent.parent / "_config.yml").read_text(), re.M)[1]
bad, used, links, outside = set(), set(), 0, set()
for page in site.rglob("*.html"):
    text = page.read_text()
    name = str(page.relative_to(site))
    if "{{" in text or "{%" in text:
        print("unprocessed Liquid in", name)
    for url in re.findall(r'(?:href|src)="([^"]+)"', text):
        url = html.unescape(url)
        if not url.startswith("/") or url.startswith("//"):
            continue
        links += 1
        if not url.startswith(base + "/"):
            outside.add((name, url))
            continue
        target = site / unquote(url[len(base):].split("#")[0].split("?")[0]).lstrip("/")
        used.add(str(target))
        if not (target.is_file() or (target / "index.html").is_file()):
            bad.add((name, url))
print(links, "links,", len(bad), "broken,", len(outside), "without", base)
for item in sorted(bad | outside)[:20]:
    print("  ", *item)
print(Counter(x["kind"] for x in json.loads((site / "search.json").read_text())))
unused = [p.relative_to(site) for p in (site / "assets/photos").rglob("*.jpg") if str(p) not in used]
print(len(unused), "photos no page uses", *unused[:10])
sys.exit(1 if bad or outside else 0)
