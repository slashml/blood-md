"""Build bounded posting lists and section files without modifying authored pages."""
from collections import Counter, defaultdict
import hashlib
import json
import re

from markdown_it import MarkdownIt


def sections(parser, body, fallback):
    tokens = parser.parse(body)
    lines = body.splitlines(keepends=True)
    cuts = [(0, fallback)]
    for i, token in enumerate(tokens):
        if token.type == "heading_open" and token.level == 0:
            cuts.append((token.map[0], tokens[i + 1].content or fallback))
    cuts.append((len(lines), ""))
    for (start, heading), (end, _) in zip(cuts, cuts[1:]):
        text = "".join(lines[start:end])
        if text.strip():
            yield heading, text


def words(text):
    value = text.lower()
    # Support both "llms-full.txt" and its individual words.
    return re.findall(r"\w+", value) + re.findall(r"\w+(?:[.-]\w+)+", value)


def build_search(root, pages):
    folder = root / "agent"
    if folder.exists() or (root / "agent.html").exists():
        raise ValueError("--search requires an unused /agent namespace")
    (folder / "s").mkdir(parents=True)
    parser = MarkdownIt("commonmark")
    postings = defaultdict(list)
    with (folder / "search").open("x", encoding="utf-8") as index:
        index.write("blood-search-v1\n")
        number = 0
        for url, title, body in pages:
            for heading, text in sections(parser, body, title):
                number += 1
                digest = hashlib.sha256(text.encode()).hexdigest()[:20]
                section = f"/agent/s/{digest}.md"
                (root / section[1:]).write_text(text, encoding="utf-8")
                record = dict(title=heading[:90], source=url, section=section)
                index.write(f"d:{number}\t" + json.dumps(record, separators=(",", ":")) + "\n")
                headings = set(words(heading))
                for word, freq in Counter(words(text)).items():
                    if len(word) <= 64:
                        postings[word].append((word not in headings, -freq, number))
        for word in sorted(postings):
            hits = sorted(postings[word])[:128]
            ids = " ".join(str(hit[2]) for hit in hits)
            index.write(f"w:{word}\t {ids} \n")
