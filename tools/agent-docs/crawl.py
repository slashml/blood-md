"""Create an immutable Markdown inventory or compare two downloaded inventories."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from urllib.parse import quote

MANIFEST = "llms-manifest.json"
REVISION = "llms-revision.txt"


def write_inventory(root):
    """Run only on the private staging copy, before publishing it."""
    for name in (MANIFEST, REVISION):
        if (root / name).exists():
            raise ValueError(f"--crawl would overwrite {name}")
    pages = {}
    for path in sorted(root.rglob("*.md")):
        relative = path.relative_to(root)
        if path.name == "404.md" or not path.is_file():
            continue
        if any(part.startswith(".") for part in relative.parts) or path.is_symlink():
            continue
        data = path.read_bytes()
        pages["/" + quote(relative.as_posix())] = sha256(data).hexdigest()
    data = (json.dumps({"version": 1, "pages": pages}, sort_keys=True,
                       separators=(",", ":")) + "\n").encode()
    (root / MANIFEST).write_bytes(data)
    (root / REVISION).write_bytes(sha256(data).hexdigest().encode() + b"\n")


def read_inventory(path):
    doc = json.loads(path.read_bytes())
    if doc.get("version") != 1 or not isinstance(doc.get("pages"), dict):
        raise ValueError(f"Unsupported Markdown inventory in {path}")
    return doc["pages"]


def changes(before, after):
    return {
        "added": sorted(after.keys() - before.keys()),
        "changed": sorted(k for k in before.keys() & after.keys() if before[k] != after[k]),
        "deleted": sorted(before.keys() - after.keys()),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Compare two saved Markdown inventories.")
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    args = parser.parse_args()
    print(json.dumps(changes(read_inventory(args.before), read_inventory(args.after)), indent=2))
