"""Split the precompiled DocsAlot reader into independent HTML routes."""
import base64
import hashlib
import os
import html
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
PUBLIC = HERE.parent / 'public'


def split(dest, base='/', directories=False):
    dest.mkdir(parents=True, exist_ok=True)

    def asset(name, ext, data):
        if isinstance(data, str):
            data = data.encode()
        if os.environ.get("BLOOD_DOCS_IMMUTABLE") == "1":
            from blake3 import blake3
            filename = f'{name}.{blake3(data).hexdigest()[:12]}.{ext}'
        else:
            filename = f'{name}-{hashlib.sha256(data).hexdigest()[:12]}.{ext}'
        (dest / filename).write_bytes(data)
        return base + filename

    source = (PUBLIC / 'index.html').read_text()
    head, body = source.split('<style>', 1)
    css, body = body.split('</style>', 1)
    license = head[head.index('<!--')+4:head.index('-->')]
    (dest / 'font-license.txt').write_text(license)
    head = head.split('<!--')[0].replace('href="/', f'href="{base}')
    if directories:
        head = head.replace('<title>', '<meta name="robots" content="noindex"><title>')
        body = body.replace('This site runs the same', 'The original site runs the same')
    font = re.search(r'data:font/woff2;base64,([A-Za-z0-9+/=]+)', css)
    url = asset('rethink', 'woff2', base64.b64decode(font[1], validate=True))
    css = css.replace(font[0], url).replace('section:not(:first-child)', 'section[data-page]:not([data-page="introduction"])')
    # Keep layout rules synchronous. Defer dialog and hover decorations.
    lines = css.splitlines()
    extra = [line for line in lines if line.startswith(('dialog', '#results', '.credit', '#search:hover'))
             or (':hover' in line and '@media' not in line)]
    shared = asset('interactions', 'css', '\n'.join(extra))
    head += f'<link rel="stylesheet" href="{shared}" media="print" onload="this.media=\'all\'">'
    prefix, rest = body.split('<main>')
    content, footer = rest.split('<footer>')
    footer = footer.split('<script>')[0]
    pages = re.findall(r'<section data-page="([^"]+)" data-tab="([^"]+)"[^>]*>(.*?)</section>', content, re.S)
    assert {p[0] for p in pages} == {p.stem for p in PUBLIC.glob('*.md')}
    search = {slug: html.unescape(re.sub('<[^>]+>', ' ', text)).lower() for slug, _, text in pages}
    index = asset('search', 'json', json.dumps(search, ensure_ascii=False))
    script = asset('reader', 'js', (HERE / 'pages.js').read_text())
    icon = re.search(r'<button id="clone">(<svg.*?</svg>)', content)[1]
    routes = {slug: base + slug + ('/' if directories else '') for slug in search}
    for slug, tab, text in pages:
        intro = slug == 'introduction'
        title = 'Introduction' if intro else re.search('<h1>(.*?)</h1>', text)[1]
        styles = '\n'.join(line for line in lines if line not in extra and
                           (intro or not line.startswith(('.art', '.network', '.plot', '.rack', '.snippet', '.window', '.lines', '.toolbar', '.http', '.features', '.explore'))) and
                           (not intro or not line.startswith(('article', '.crumb', '.desc', 'table', 'th', 'section[data-page]'))))
        nav, side = prefix.split('<nav id="side">')
        def active(markup, key):
            return markup.replace(f'<a href="#{key}"', f'<a aria-current="page" href="#{key}"')
        page = head.replace('<title>Blood Web', f'<title>{title} · Blood Web')
        page += f'<style>{styles}</style>' + active(nav, tab) + '<nav id="side">' + active(side, slug)
        page += f'<main><section data-page="{slug}">{text}</section><footer>' + footer.replace('/introduction.md', f'/{slug}.md')
        page = page.replace('href="/llms.txt"', f'href="{base}llms.txt"').replace(f'href="/{slug}.md"', f'href="{base}{slug}.md"')
        for key, href in routes.items():
            page = page.replace(f'href="#{key}"', f'href="{href}" data-guide="{key}"')
        page += f'<template>{icon}</template><script defer src="{script}" data-index="{index}"></script></body></html>'
        path = dest / slug / 'index.html' if directories else dest / (slug + '.html')
        path.parent.mkdir(exist_ok=True)
        path.write_text(page)
        if intro:
            (dest / 'index.html').write_text(page)


if __name__ == '__main__':
    import sys
    split(Path(sys.argv[1]))
