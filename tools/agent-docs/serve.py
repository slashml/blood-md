"""Serve a temporary public snapshot with Markdown and agent discovery files."""
import argparse
from pathlib import Path
import signal
import shutil
import subprocess
import tempfile
from urllib.parse import quote

from bs4 import BeautifulSoup
from markdownify import markdownify


def copy_public(source, target):
    for path in sorted(source.iterdir()):
        if path.name.startswith(".") or path.is_symlink():
            continue
        dest = target / path.name
        if path.is_dir():
            dest.mkdir()
            copy_public(path, dest)
        elif path.is_file():
            with path.open("rb") as src, dest.open("xb") as dst:
                shutil.copyfileobj(src, dst)


def convert(path):
    soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
    title = soup.title.get_text(" ", strip=True) if soup.title else ""
    for node in soup.select(
        'head,script,style,noscript,template,nav,footer,[hidden],[aria-hidden="true"],'
        '[role="navigation"],[role="banner"],[role="contentinfo"]'
    ):
        node.decompose()
    content = soup.select_one('main, [role="main"]') or soup.body or soup
    for node in content.select('aside, [role="complementary"]'):
        if not node.find_parent(["main", "article"]) and not node.find_parent(role="main"):
            node.decompose()
    if content is soup.body or content is soup:
        for node in content.find_all("header", recursive=False):
            if not node.find("h1"):
                node.decompose()
    body = markdownify(str(content), heading_style="ATX", table_infer_header=True).strip()
    if not body:
        return ""
    if title and not content.find("h1"):
        body = f"# {title}\n\n{body}"
    return body + "\n"


def prepare(source, target, search=False):
    if not source.is_dir() or source == target or source in target.parents:
        raise ValueError("Choose a public folder that does not contain the temporary directory")
    copy_public(source, target)
    for page in sorted(target.rglob("*.html")):
        dest = page.with_suffix(".md")
        if not page.is_file() or page.suffix != ".html" or page.name == "404.html" or dest.exists():
            continue
        body = convert(page)
        if body:
            dest.write_text(body, encoding="utf-8")

    links, full, pages = [], [], []
    for path in sorted(target.rglob("*.md")):
        if not path.is_file() or path.name == "404.md":
            continue
        original = path.read_text(encoding="utf-8")
        body = original.strip()
        if not body:
            continue
        url = "/" + quote(path.relative_to(target).as_posix())
        title = next((line[2:].strip() for line in body.splitlines() if line.startswith("# ")), url)
        if search:
            pages.append((url, title, original))
        title = title.replace("\\", "\\\\").replace("[", "\\[").replace("]", "\\]")
        links.append(f"- [{title}]({url})")
        full.append(f"Source: {url}\n\n{body}")
    if search:
        from sections import build_search
        build_search(target, pages)
    if links:
        if search:
            links.append("\n## Search\n\n[Search sections](/agent/search?q=install) with q set to 1–8 space-separated words.")
        for name, text in [("llms.txt", "# Documentation\n\n## Pages\n\n" + "\n".join(links)),
                           ("llms-full.txt", "\n\n---\n\n".join(full))]:
            if not (target / name).exists():
                (target / name).write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--crawl", action="store_true", help="Publish a Markdown manifest and revision")
    parser.add_argument("--search", action="store_true", help="Build section search under /agent/")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--server", default="blood-web")
    modes.add_argument("--output", type=Path, help="Build a new folder and exit without serving")
    args = parser.parse_args()
    if args.output:
        source = args.directory.resolve()
        target = args.output.resolve()
        if target.exists() or args.output.is_symlink() or source in target.parents:
            parser.error("Output must be a new directory outside the source")
        with tempfile.TemporaryDirectory(dir=target.parent) as stage:
            prepared = Path(stage) / "site"
            prepared.mkdir()
            prepare(source, prepared, args.search)
            if args.crawl:
                from crawl import write_inventory
                write_inventory(prepared)
            prepared.rename(target)
        raise SystemExit(0)
    with tempfile.TemporaryDirectory(prefix="blood-docs-") as tmp:
        root = Path(tmp).resolve()
        prepare(args.directory.resolve(), root, args.search)
        if args.crawl:
            from crawl import write_inventory
            write_inventory(root)
        with subprocess.Popen([args.server, "serve", str(root)]) as server:
            def stop(signum, frame):
                server.terminate()

            signal.signal(signal.SIGTERM, stop)
            signal.signal(signal.SIGINT, stop)
            raise SystemExit(server.wait())
