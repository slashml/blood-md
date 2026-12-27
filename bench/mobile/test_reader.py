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
