"""Calculate mobile medians offline or collect new PageSpeed Insights runs."""
import argparse
import csv
import json
import math
import os
from datetime import datetime
from pathlib import Path
from statistics import median
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
FIELDS = 'site round performance fcp_s lcp_s tbt_ms cls speed_index_s url report lighthouse date_est'.split()
AUDITS = ['first-contentful-paint', 'largest-contentful-paint', 'total-blocking-time',
          'cumulative-layout-shift', 'speed-index']


def summarize(path):
    groups = {}
    versions = set()
    with path.open(newline='') as f:
        for row in csv.DictReader(f):
            site = row['site']
            runs = groups.setdefault(site, {})
            n = int(row['round'])
            if n in runs or n not in (1, 2, 3):
                raise ValueError(f'Invalid or repeated round for {site}')
            values = [float(row[k]) for k in FIELDS[2:8]]
            if not all(math.isfinite(v) and v >= 0 for v in values) or values[0] > 100:
                raise ValueError(f'Invalid values for {site}')
            versions.add(row['lighthouse'])
            runs[n] = (row['url'], values)
    if not groups or len(versions) != 1:
        raise ValueError('Expected results from one Lighthouse version')
    lines = ['| Site | Performance | FCP (s) | LCP (s) | TBT (ms) | CLS | Speed Index (s) |',
             '|---|---:|---:|---:|---:|---:|---:|']
    for site, runs in groups.items():
        if len(runs) != 3 or len({u for u, _ in runs.values()}) != 1:
            raise ValueError(f'Expected three runs of the same page for {site}')
        columns = zip(*(v for _, v in runs.values()))
        lines.append('| ' + site + ' | ' + ' | '.join(f'{median(v):g}' for v in columns) + ' |')
    return '\n'.join(lines)


def measure(url):
    params = {'url': url, 'strategy': 'mobile', 'category': 'performance'}
    if os.getenv('PSI_API_KEY'):
        params['key'] = os.environ['PSI_API_KEY']
    endpoint = 'https://www.googleapis.com/pagespeedonline/v5/runPagespeed?'
    try:
        with urlopen(endpoint + urlencode(params), timeout=180) as response:
            result = json.load(response)['lighthouseResult']
    except HTTPError as err:
        raise SystemExit(f'PageSpeed returned HTTP {err.code}. Check API key and quota.') from None
    if result.get('runtimeError') or result['configSettings']['formFactor'] != 'mobile':
        raise ValueError(f'Failed mobile audit for {url}')
    if result['finalDisplayedUrl'].rstrip('/') != url.rstrip('/'):
        raise ValueError(f'Unexpected redirect from {url}')
    audits = result['audits']
    if audits['http-status-code']['score'] != 1:
        raise ValueError(f'HTTP error during audit of {url}')
    values = [round(100 * result['categories']['performance']['score'])]
    for key, divisor in zip(AUDITS, [1000, 1000, 1, 1, 1000]):
        values.append(round(audits[key]['numericValue'] / divisor, 4))
    return result, values


def collect(config, output):
    sites = list(json.loads(config.read_text()).items())
    if not sites:
        raise ValueError('No targets')
    for name, url in sites:
        if not url.startswith('https://'):
            raise ValueError('Use public HTTPS URLs')
        with urlopen(Request(url, headers={'Accept': 'text/html'}), timeout=30) as r:
            body = r.read()
            markers = (b'Blood Web serves your built HTML', b'Give readers HTML and agents Markdown')
            if r.status != 200 or not any(marker in body for marker in markers):
                raise ValueError(f'Check introduction content at {url}')
    output.mkdir(parents=True, exist_ok=False)
    path = output / 'results.csv'
    with path.open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(FIELDS)
        for i in range(3):
            for j, (name, url) in enumerate(sites[i:] + sites[:i]):
                print(f'Round {i+1}: {name}', flush=True)
                result, values = measure(url)
                report = f'{i+1}-{j+1}.json'
                (output / report).write_text(json.dumps(result))
                date = datetime.fromisoformat(result['fetchTime'].replace('Z', '+00:00'))
                writer.writerow([name, i+1, *values, url, report, result['lighthouseVersion'],
                                 date.astimezone(ZoneInfo('America/Toronto')).date()])
                f.flush()
    return path


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--run', type=Path, help='New directory for three fresh rounds')
    mode.add_argument('--csv', type=Path, default=ROOT/'results.csv', help='Read an existing CSV')
    parser.add_argument('--urls', type=Path, default=ROOT/'urls.json', help='Site map for --run')
    args = parser.parse_args()
    print(summarize(collect(args.urls, args.run) if args.run else args.csv))
