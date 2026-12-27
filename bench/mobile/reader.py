"""Package the Blood Web reader for a GitHub Pages project subpath."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PUBLIC = ROOT.parents[1] / 'docs/public'


sys.path.insert(0, str(PUBLIC.parent / 'template'))
from pages import split


def optimized(output):
    dest = output / 'optimized'
    split(dest, '/blood-web/optimized/', True)
    for source in [*PUBLIC.glob('*.md'), *PUBLIC.glob('llms*.txt')]:
        (dest / source.name).write_text(source.read_text().replace('https://blood.docsalot.dev/', '/blood-web/optimized/'))


def package(output, name='blood', control=False):
    base = '/blood-web/' + name + '/'
    dest = output / name
    dest.mkdir(parents=True, exist_ok=True)
    html = (PUBLIC / 'index.html').read_text()
    if control:
        # Recreate only the pre-fix typography. Keep all routing and content identical.
        html = html.replace('font-display:optional', 'font-display:swap')
        html = html.replace('.hero h1{font-size:min(42px,10.5vw)}', '')
    html = html.replace('<title>', '<meta name="robots" content="noindex"><title>', 1)
    html = html.replace('href="/', 'href="' + base)
    html = html.replace("$('#md').href='/'", "$('#md').href='" + base + "'")
    html = html.replace('location.pathname.slice(1)', "location.pathname.split('/').filter(Boolean).pop()?.replace(/^index$/, '')")
    html = html.replace('This site runs the same', 'The original site runs the same')
    (dest / 'index.html').write_text(html)
    for source in [*PUBLIC.glob('*.md'), *PUBLIC.glob('llms*.txt')]:
        text = re.sub(r'https://blood\.docsalot\.dev/', base, source.read_text())
        (dest / source.name).write_text(text)
        if source.suffix == '.md':
            directory = dest / source.stem
            directory.mkdir(exist_ok=True)
            (directory / 'index.html').write_text(html)
    (output / '.nojekyll').touch()


if __name__ == '__main__':
    package(ROOT / 'work/pages')
    package(ROOT / 'work/pages', 'control', True)
    optimized(ROOT / 'work/pages')
