"""Linux HTTP checks using precompressed artifacts (pip install Brotli)."""
import gzip
import http.client
import os
from pathlib import Path
import socket
import subprocess
import tempfile
import time

import brotli


def exercise(root, enabled):
    pages = {"app.6437b3ac3846.js": b"abc", "index.html": b"<p>Home</p>" * 5000, "index.md": b"# Home\n",
             "large.bin": os.urandom(1024 * 1024), "plain.txt": b"no sidecar"}
    packed = {}
    for name, data in pages.items():
        (root / name).write_bytes(data)
        if name != "plain.txt":
            packed[name] = brotli.compress(data, quality=3)
            (root / (name + ".br")).write_bytes(packed[name])
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        addr = probe.getsockname()
    env = dict(os.environ, PORT=str(addr[1]), BLOOD_WEB_PUBLIC="0",
               BLOOD_WEB_DIRECT="1", BLOOD_WEB_BROTLI=str(int(enabled)))
    server = subprocess.Popen(["./blood-web", "serve", str(root)], env=env)
    client = http.client.HTTPConnection(*addr, timeout=5)
    try:
        for _ in range(200):
            assert server.poll() is None
            try:
                client.connect()
                break
            except ConnectionRefusedError:
                time.sleep(.05)
        else:
            raise TimeoutError("server startup")
        for path in root.iterdir():
            path.unlink()

        def check(name, accept, expected, status=200):
            path = "/" if name.startswith("index.") else "/" + name
            headers = {"Accept-Encoding": accept}
            if name == "index.md":
                headers["Accept"] = "text/markdown"
            for method in ("HEAD", "GET"):
                client.request(method, path, headers=headers)
                res = client.getresponse()
                body = res.read()
                assert res.status == status, (method, accept, res.status)
                assert "Accept-Encoding" in res.getheader("Vary", "")
                if status != 200:
                    continue
                assert res.getheader("Content-Encoding") == expected, (accept, res.headers)
                if name.startswith("app."):
                    assert res.getheader("Cache-Control") == "public, max-age=31536000, immutable"
                if name.startswith("index."):
                    mime = "text/html" if name.endswith(".html") else "text/markdown"
                    assert res.getheader("Content-Type").startswith(mime)
                if expected == "br":
                    assert int(res.getheader("Content-Length")) == len(packed[name])
                if method == "HEAD":
                    assert not body
                elif expected == "br":
                    assert body == packed[name] and brotli.decompress(body) == pages[name]
                elif expected == "gzip":
                    assert gzip.decompress(body) == pages[name]
                else:
                    assert body == pages[name]

        check("app.6437b3ac3846.js", "br", "br" if enabled else None)
        check("index.html", "br", "br" if enabled else None)
        if enabled:
            check("index.html", "gzip, BR", "br")
            check("index.html", "br;q=0.5, gzip;q=0.9", "gzip")
            check("index.html", "br;q=0.25, identity;q=1", None)
            check("index.html", "br;q=0, *;q=1", "gzip")
            check("index.md", "br;q=0", None)
            check("index.md", "br;q=bogus", None)
            check("index.md", "BR;Q=0.001", "br")
            check("large.bin", "br", "br")
            check("large.bin", "identity", None)
            check("plain.txt", "br", None)
            check("plain.txt", "br, identity;q=0", None, 406)
            check("index.html", "*;q=0", None, 406)
            check("index.md", "*", "br")
    finally:
        client.close()
        server.terminate()
        server.wait(timeout=5)


with tempfile.TemporaryDirectory() as directory:
    for enabled in (False, True):
        exercise(Path(directory), enabled)
print("Passed Brotli sidecars, quality values, fallback, HEAD and snapshot reads.")
