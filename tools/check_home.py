"""Check that every stat the merchant saved on the home page is on the rendered page.

Theme Check reads templates/index.json and the block schemas, but not whether a saved value is still read: rename
a stat's setting id and the template keeps the old id, Theme Check says nothing, and the stat silently shows its
default. This script compares what the merchant saved with what a shopper gets.

Usage: python -I tools/check_home.py <home page URL or saved HTML file> [template path]
    python -I tools/check_home.py http://127.0.0.1:9292/
    python -I tools/check_home.py home.html
The connected theme's preview is behind the storefront password, so for it, save the page's HTML from a signed-in
browser and pass the file.
Exit code 0 when every saved stat value and label is rendered, 1 otherwise.
"""
import html
import json
import re
import sys
import urllib.request
from pathlib import Path


def load_template(path):
    text = Path(path).read_text(encoding="utf-8")
    text = re.sub(r"^\s*/\*.*?\*/", "", text, flags=re.S)  # Shopify's header comment
    return json.loads(text)


def saved_stats(template):
    """Every stat block in the template, with its saved settings, in page order."""
    stats = []

    def walk(blocks, order):
        for block_id in order:
            block = blocks[block_id]
            if block.get("disabled"):
                continue
            if block["type"] == "stat":
                stats.append((block_id, block.get("settings", {})))
            walk(block.get("blocks", {}), block.get("block_order", []))

    for section_id in template["order"]:
        section = template["sections"][section_id]
        if section.get("disabled"):
            continue
        walk(section.get("blocks", {}), section.get("block_order", []))
    return stats


def rendered_stats(page):
    """The text of each rendered stat's value and label, whitespace collapsed."""
    found = []
    for match in re.finditer(r'<div class="stat"[^>]*>(.*?)</div>', page, flags=re.S):
        inner = match.group(1)
        value = re.search(r'<p class="stat__value"[^>]*>(.*?)</p>', inner, flags=re.S)
        label = re.search(r'<p class="stat__label"[^>]*>(.*?)</p>', inner, flags=re.S)

        def text(m):
            return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", m.group(1))).split()) if m else ""

        found.append((text(value), text(label)))
    return found


def main():
    url = sys.argv[1]
    template_path = sys.argv[2] if len(sys.argv) > 2 else "templates/index.json"
    saved = saved_stats(load_template(template_path))
    if Path(url).is_file():
        page = Path(url).read_text(encoding="utf-8")
    else:
        with urllib.request.urlopen(url, timeout=60) as response:
            page = response.read().decode("utf-8")
    rendered = rendered_stats(page)

    print(f"{len(saved)} stats saved in {template_path}, {len(rendered)} rendered at {url}")
    failures = 0
    for (block_id, settings), shown in zip(saved, rendered + [("", "")] * len(saved)):
        value = " ".join((settings.get("value", "") + " " + settings.get("unit", "")).split())
        want = (value, " ".join(settings.get("label", "").split()))
        ok = want == shown
        failures += not ok
        print(f"  {'ok  ' if ok else 'FAIL'} {block_id}: saved {want!r}, shown {shown!r}")
    if len(rendered) != len(saved):
        failures += 1
        print("  FAIL: the number of stats differs")
    print("all saved stats are shown" if not failures else f"{failures} problem(s)")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
