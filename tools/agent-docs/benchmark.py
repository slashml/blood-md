"""Compare response tokens for six fixed lookups on a running docs/public build."""
import json
import sys
from urllib.parse import quote_plus
from urllib.request import urlopen

TASKS = [
    ("gzip compression", "http-reference", "Gzip compression"),
    ("markdown negotiation", "http-reference", "Markdown negotiation"),
    ("build source", "getting-started", "Build from source"),
    ("private linux", "self-hosting", "Private Linux preview"),
    ("input rules", "templates", "Input rules"),
    ("mobile page", "benchmarks", "Mobile page loads"),
]


def measure(base, count):
    def fetch(path):
        with urlopen(base + path, timeout=5) as response:
            return response.read().decode()

    total = selected = 0
    for query, page, heading in TASKS:
        result = fetch("/agent/search?q=" + quote_plus(query))
        hit = json.loads(result)[0]
        assert hit["source"] == "/" + page + ".md" and hit["title"] == heading, hit
        full = fetch(hit["source"])
        part = fetch(hit["section"])
        assert part.startswith("## " + heading) and part in full
        cost = count(result) + count(part)
        print(query, count(full), cost)
        total += count(full)
        selected += cost
    print("Full pages", total, "Search + sections", selected)


if __name__ == "__main__":
    import tiktoken
    encoder = tiktoken.get_encoding("cl100k_base")
    measure(sys.argv[1].rstrip("/"), lambda text: len(encoder.encode_ordinary(text)))
