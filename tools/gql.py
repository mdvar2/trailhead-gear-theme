"""Keeps real Shopify ids out of the repo while the GraphiQL runs use them.

The committed variables in graphql/variables/ hold placeholders, such as
"gid://shopify/Product/<trek-pack-45-l>" or "<calling-app-namespace>". Real
ids live only in graphql/local/, which git ignores.

  python tools/gql.py ids RESPONSE.json [...]
      Reads GraphiQL responses saved as JSON and records every product's id by
      its handle, and every size chart entry's id as size-chart-<handle>, in
      graphql/local/ids.json. Any other placeholder (the calling app's
      namespace) can be added to that file by hand.

  python tools/gql.py fill
      Writes graphql/local/variables/<name>.json for each committed variables
      file, with the placeholders filled. Those are what you paste into
      GraphiQL. Lists any placeholder it couldn't fill.

  python tools/gql.py redact RESPONSE.json OUT.json
      Copies a response for the evidence, with every id written back as its
      placeholder (or <redacted> when unknown) and cursors hidden.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VARIABLES = ROOT / "graphql" / "variables"
LOCAL = ROOT / "graphql" / "local"
IDS = LOCAL / "ids.json"

GID = re.compile(r"gid://shopify/(\w+)/(\d+)")
PLACEHOLDER = re.compile(r"<([a-z0-9-]+)>")


def load_ids():
    return json.loads(IDS.read_text(encoding="utf-8")) if IDS.exists() else {}


def walk(node):
    if isinstance(node, dict):
        yield node
        for value in node.values():
            yield from walk(value)
    elif isinstance(node, list):
        for value in node:
            yield from walk(value)


def collect_ids(paths):
    ids = load_ids()
    found = 0
    for path in paths:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        for node in walk(data):
            gid, handle = node.get("id"), node.get("handle")
            if not (isinstance(gid, str) and isinstance(handle, str)):
                continue
            if gid.startswith("gid://shopify/Product/"):
                key = handle
            elif gid.startswith("gid://shopify/Metaobject/"):
                key = f"size-chart-{handle}"
            else:
                continue
            ids[key] = gid
            found += 1
    LOCAL.mkdir(parents=True, exist_ok=True)
    IDS.write_text(json.dumps(ids, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"{found} ids read; {len(ids)} in {IDS.relative_to(ROOT)}")


def fill():
    ids = load_ids()
    out_dir = LOCAL / "variables"
    out_dir.mkdir(parents=True, exist_ok=True)
    missing = set()

    def replace_gid_placeholder(match):
        key = match.group(1)
        if key in ids:
            return ids[key]
        missing.add(key)
        return match.group(0)

    for path in sorted(VARIABLES.glob("*.json")):
        text = path.read_text(encoding="utf-8")
        # A whole "gid://shopify/Type/<key>" becomes the real gid; any other
        # "<key>" becomes its value from ids.json.
        text = re.sub(r"gid://shopify/\w+/<([a-z0-9-]+)>", replace_gid_placeholder, text)
        text = PLACEHOLDER.sub(replace_gid_placeholder, text)
        json.loads(text)  # still valid JSON
        (out_dir / path.name).write_text(text, encoding="utf-8")
    print(f"filled into {out_dir.relative_to(ROOT)}")
    if missing:
        print("not filled (add them to graphql/local/ids.json):", ", ".join(sorted(missing)))
        sys.exit(1)


def redact(src, dst):
    by_gid = {gid: key for key, gid in load_ids().items()}
    text = Path(src).read_text(encoding="utf-8")

    def hide(match):
        key = by_gid.get(match.group(0))
        if key and match.group(1) == "Metaobject":
            key = key.removeprefix("size-chart-")
            return f"gid://shopify/Metaobject/<size-chart-{key}>"
        return f"gid://shopify/{match.group(1)}/<{key or 'redacted'}>"

    text = GID.sub(hide, text)
    text = re.sub(r"app--\d+", "<calling-app-namespace>", text)
    data = json.loads(text)
    for node in walk(data):
        for field in ("endCursor", "startCursor", "cursor"):
            if isinstance(node.get(field), str):
                node[field] = "<cursor>"
    Path(dst).parent.mkdir(parents=True, exist_ok=True)
    Path(dst).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    left = GID.findall(Path(dst).read_text(encoding="utf-8"))
    print(f"wrote {dst}" + (f"; {len(left)} real ids left!" if left else "; no real ids"))


if __name__ == "__main__":
    command, *args = sys.argv[1:] or ["help"]
    if command == "ids" and args:
        collect_ids(args)
    elif command == "fill":
        fill()
    elif command == "redact" and len(args) == 2:
        redact(*args)
    else:
        print(__doc__)
