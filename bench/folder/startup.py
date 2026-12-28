"""Measure process launch through first health response, then resident memory on Linux."""
import os
from pathlib import Path
import socket
from statistics import median
import subprocess
import time
import http.client

samples = {'/tmp/input': [], '/tmp/generated': []}
for i in range(20):
    for root in list(samples)[::1 if i % 2 else -1]:
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        env = dict(os.environ, PORT=str(port), BLOOD_WEB_DIRECT='1', BLOOD_WEB_PUBLIC='0')
        start = time.perf_counter()
        proc = subprocess.Popen(['./blood-web', 'serve', root], env=env)
        try:
            while True:
                assert proc.poll() is None and time.perf_counter()-start < 5
                try:
                    client = http.client.HTTPConnection('127.0.0.1', port, timeout=2)
                    client.request('GET', '/health')
                    assert client.getresponse().read() == b'ok'
                    break
                except ConnectionRefusedError:
                    time.sleep(.0002)
            ms = (time.perf_counter()-start)*1000
            rss = int(Path(f'/proc/{proc.pid}/smaps_rollup').read_text().split('Rss:')[1].split()[0])
            samples[root].append((ms, rss))
            client.close()
        finally:
            proc.terminate()
            proc.wait(timeout=3)
for root, records in samples.items():
    print('Startup', root, 'ms and KiB median', *map(median,zip(*records)))
