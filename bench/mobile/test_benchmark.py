import csv
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from io import BytesIO

import benchmark as b


class Response(BytesIO):
    status = 200


class TestMobile(unittest.TestCase):
    def test_snapshot(self):
        for data, config in [('results.csv', 'urls.json'), ('pages-results.csv', 'pages.json'),
                             ('optimized-results.csv', 'optimized.json'),
                             ('native-results.csv', 'native.json')]:
            with self.subTest(data=data):
                table = b.summarize(b.ROOT / data)
                self.assertIn(table, (b.ROOT / 'README.md').read_text())
                with (b.ROOT / data).open() as f:
                    rows = list(csv.DictReader(f))
                urls = json.loads((b.ROOT / config).read_text())
                self.assertEqual(len(set(r['report'] for r in rows)), 3 * len(urls))
                self.assertEqual({r['site'] for r in rows}, set(urls))
                for row in rows:
                    self.assertEqual(row['url'], urls[row['site']])

    def test_collect(self):
        url = 'https://example.org/introduction'
        result = dict(configSettings={'formFactor': 'mobile'}, finalDisplayedUrl=url,
                      categories={'performance': {'score': .98}}, lighthouseVersion='13.9.0',
                      fetchTime='2026-12-27T03:00:00Z',
                      audits={'http-status-code': {'score': 1}})
        responses = [Response(b'Blood Web serves your built HTML')]
        for lcp in (2600, 1100, 900):
            for key, val in zip(b.AUDITS, [900, lcp, 50, .078, 1600]):
                result['audits'][key] = {'numericValue': val}
            responses.append(Response(json.dumps({'lighthouseResult': result}).encode()))
        with tempfile.TemporaryDirectory() as tmp, patch.object(b, 'urlopen', side_effect=responses):
            config = Path(tmp) / 'config.json'
            config.write_text(json.dumps({'Example': url}))
            csv_path = b.collect(config, Path(tmp) / 'output')
            self.assertIn('| Example | 98 | 0.9 | 1.1 | 50 | 0.078 | 1.6 |', b.summarize(csv_path))
            csv_path.write_text('\n'.join(csv_path.read_text().splitlines()[:-1]))
            with self.assertRaises(ValueError):
                b.summarize(csv_path)
