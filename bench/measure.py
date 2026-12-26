"""Run from run.sh. Compare full bodies before timing with wrk."""
import hashlib
import re
import statistics
import subprocess
import time
import urllib.request
from pathlib import Path

servers = ['Blood', 'Express', 'Fastify', 'Node', 'Next']
fixture = Path('fixture.html').read_bytes()
expected = fixture.replace(b'{{name}}', b'World')
print('PAYLOAD', len(expected), hashlib.sha256(expected).hexdigest(), flush=True)
cases = []
for i, server in enumerate(servers):
    base = f'http://127.0.0.1:{8100+i}'
    for path, name in [('/', 'World'), ('/hello/World', 'World'), ('/hello/Ada', 'Ada')]:
        for retry in range(50):
            try:
                response = urllib.request.urlopen(base+path, timeout=5)
                break
            except urllib.error.HTTPError:
                raise
            except urllib.error.URLError:
                if retry == 49:
                    raise
                time.sleep(.2)
        with response:
            body = response.read()
            if response.status != 200 or body != fixture.replace(b'{{name}}', name.encode()):
                raise RuntimeError((server, path, len(body), body[:80]))
            if response.headers.get_content_type() != 'text/html':
                raise RuntimeError(response.headers)
            print('VERIFIED', server, path, response.headers.get('Cache-Control'),
                  response.headers.get('x-nextjs-cache'), flush=True)
        if name == 'World':
            cases.append((server, 'cached' if path == '/' else 'dynamic', base+path))

def run(url, seconds):
    out = subprocess.check_output(['wrk', '-t1', '-c8', f'-d{seconds}s', '--latency', url], text=True)
    if 'Socket errors' in out or 'Non-2xx' in out:
        raise RuntimeError(out)
    rate = float(re.search(r'Requests/sec:\s+([\d.]+)', out)[1])
    p = re.search(r'99%\s+([\d.]+)(us|ms|s)', out)
    return rate, round(float(p[1])*dict(us=.001, ms=1, s=1000)[p[2]], 4)

results = {}
for trial in range(3):
    for server, mode, url in cases[trial*3:]+cases[:trial*3]:
        run(url, 1)
        sample = run(url, 3)
        print('TRIAL', trial+1, server, mode, *sample, flush=True)
        results.setdefault((server, mode), []).append(sample)
for key, samples in results.items():
    print('MEDIAN', *key, *map(statistics.median, zip(*samples)))
