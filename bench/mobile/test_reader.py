import tempfile
import unittest
from pathlib import Path

from reader import PUBLIC, package


class TestReader(unittest.TestCase):
    def test_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ['blood', 'control']:
                package(root, name, name == 'control')
                folder = root / name
                html = (folder / 'index.html').read_text()
                self.assertIn('font-display:' + ('swap' if name == 'control' else 'optional'), html)
                self.assertEqual('min(42px,10.5vw)' in html, name == 'blood')
                self.assertIn(f'href="/blood-web/{name}/llms.txt"', html)
                self.assertIn(f"$('#md').href='/blood-web/{name}/'", html)
                for guide in PUBLIC.glob('*.md'):
                    self.assertEqual((folder / guide.stem / 'index.html').read_text(), html)
                    self.assertTrue((folder / guide.name).is_file())

    def test_optimized(self):
        import re
        import json
        from reader import optimized
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            optimized(root)
            folder = root / 'optimized'
            index = json.loads(next(folder.glob('search-*.json')).read_text())
            self.assertEqual(set(index), {p.stem for p in PUBLIC.glob('*.md')})
            for slug in index:
                html = (folder / slug / 'index.html').read_text()
                self.assertEqual(html.count('<section '), 1)
                self.assertIn(f'data-page="{slug}"', html)
                self.assertIn(f'href="/blood-web/optimized/{slug}.md"', html)
                self.assertNotIn('base64,', html)
                self.assertEqual(html.count('aria-current="page"'), 2)
                for url in re.findall(r'(?:href|src|data-index)="(/[^"]+)"|url\((/[^)]+)\)', html):
                    path = ''.join(url)
                    self.assertTrue(path.startswith('/blood-web/optimized/'))
                    self.assertTrue((root / path.removeprefix('/blood-web/')).exists(), path)
