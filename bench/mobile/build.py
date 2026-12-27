"""Prepare the six MDX guides for Mintlify, Blume and Astro Starlight."""
from reader import package, optimized
import argparse
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parents[1] / "docs/content"
WORK = ROOT / "work"


def starlight(text):
    # Rewrite only links in prose. Shell examples have their own local URLs.
    parts = text.split("```")
    for i in range(0, len(parts), 2):
        parts[i] = re.sub(r'(\]\(|href=")/(?=[a-z])', r'\1/blood-web/astro/', parts[i])
    text = "```".join(parts)
    if "<CardGroup" in text:
        text = text.replace('\n---\n', '\n---\n\nimport {CardGrid, LinkCard} from "@astrojs/starlight/components"\n', 1)
        text = text.replace('CardGroup cols={2}', 'CardGrid').replace('</CardGroup>', '</CardGrid>')
        text = re.sub(r'<Card title="(.*?)" icon=".*?" href="(.*?)">(.*?)</Card>',
                      r'<LinkCard title="\1" href="\2" description="\3" />', text)
    return text


def prepare(app):
    project = WORK / app
    if project.exists():
        shutil.rmtree(project)
    shutil.copytree(ROOT / app, project)
    pages = project / {"astro": "src/content/docs", "blume": "docs", "mintlify": "."}[app]
    pages.mkdir(parents=True, exist_ok=True)
    assets = project if app == "mintlify" else project / "public"
    shutil.copytree(SOURCE / "brand", assets / "brand")
    if app == "astro":
        (project / "src/assets").mkdir()
        shutil.copy(SOURCE / "brand/drop.png", project / "src/assets")
    if app == "blume":
        (project / "meta.ts").rename(pages / "meta.ts")
    for page in SOURCE.glob("*.mdx"):
        text = page.read_text()
        link = "[the original site](https://blood.docsalot.dev/)"
        text = text.replace("This site runs", link.replace("the original", "The original") + " runs")
        text = text.replace("hosts this site", "hosts " + link)
        (pages / page.name).write_text(starlight(text) if app == "astro" else text)
    return project


def build(app):
    project = prepare(app)
    if app == "mintlify":
        return
    subprocess.run(["npm", "ci", "--no-fund", "--no-audit"], cwd=project, check=True)
    subprocess.run(["npm", "run", "build"], cwd=project, check=True)
    output = WORK / "pages" / app
    if output.exists():
        shutil.rmtree(output)
    shutil.copytree(project / "dist", output)
    for page in SOURCE.glob("*.mdx"):
        if not (output / page.stem / "index.html").is_file():
            raise RuntimeError(f"Missing {app} output for {page.stem}")
    for html in output.rglob("*.html"):
        html.write_text(html.read_text().replace("<head>", '<head><meta name="robots" content="noindex">', 1))
    (output / "index.html").write_text('<!doctype html><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0;url=./introduction/"><title>Blood Web</title><a href="./introduction/">Blood Web</a>')
    (output.parent / ".nojekyll").touch()
    (output.parent / "index.html").write_text('<!doctype html><title>Blood Web</title><a href="optimized/introduction/">Blood Web optimized</a> <a href="blood/introduction/">Blood Web</a> <a href="astro/introduction/">Starlight</a> <a href="blume/introduction/">Blume</a>')


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", choices=["mintlify", "blume", "astro", "all"], default="all", nargs="?")
    args = parser.parse_args()
    for name in (["mintlify", "blume", "astro"] if args.site == "all" else [args.site]):
        build(name)
    if args.site == "all":
        package(WORK / "pages")
        package(WORK / "pages", "control", True)
        optimized(WORK / "pages")
