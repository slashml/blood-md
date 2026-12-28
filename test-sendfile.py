"""Linux integration checks. Run under strace -f to confirm the kernel path."""
import gzip
import http.client
import os
from pathlib import Path
import socket
import subprocess
import tempfile
import time

with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    large = bytes(range(256)) * 32768
    edge = b"x" * 65536
    small = b"z" * 65535
    for name, data in [("big.bin", large), ("index.html", edge), ("small.bin", small)]:
        (root / name).write_bytes(data)
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        address = probe.getsockname()
    env = dict(os.environ, PORT=str(address[1]), BLOOD_WEB_SENDFILE="1", BLOOD_WEB_PUBLIC="0")
    server = subprocess.Popen(["./blood-web", "serve", directory], env=env)
    try:
        for _ in range(200):
            assert server.poll() is None
            try:
                sock = socket.create_connection(address, timeout=10)
                break
            except ConnectionRefusedError:
                time.sleep(.05)
        else:
            raise TimeoutError("server startup")
        (root / "big.bin").write_bytes(b"replaced")
        (root / "index.html").unlink()
        with sock:
            sock.sendall(b"GET /big.bin HTTP/1.1\r\nHost: localhost\r\n\r\n"
                         b"GET / HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n")
            time.sleep(.15)
            other = http.client.HTTPConnection(*address, timeout=5)
            for method, path, expected, encoding in [
                ("HEAD", "/big.bin", large, "identity"),
                ("GET", "/small.bin", small, "identity"),
                ("GET", "/", edge, "gzip"),
                ("GET", "/", edge, "identity"),
            ]:
                other.request(method, path, headers={"Accept-Encoding": encoding})
                res = other.getresponse()
                assert res.status == 200
                body = res.read()
                if method == "HEAD":
                    assert body == b"" and int(res.getheader("Content-Length")) == len(expected)
                else:
                    assert (gzip.decompress(body) if encoding == "gzip" else body) == expected
            other.close()
            with sock.makefile("rb") as stream:
                for expected in (large, edge):
                    assert stream.readline().startswith(b"HTTP/1.1 200 ")
                    headers = http.client.parse_headers(stream)
                    assert int(headers["Content-Length"]) == len(expected)
                    assert stream.read(len(expected)) == expected
                assert stream.read(1) == b""
        for _ in range(16):
            with socket.create_connection(address, timeout=5) as aborted:
                aborted.sendall(b"GET /big.bin HTTP/1.1\r\nHost: localhost\r\n\r\n")
                assert aborted.recv(1) == b"H"
        check = http.client.HTTPConnection(*address, timeout=5)
        check.request("GET", "/")
        assert check.getresponse().read() == edge
        check.close()
        print("Repeated partial downloads followed by a complete GET passed.")
        print("Snapshot, threshold, slow reader, pipeline and concurrent requests passed.")
    finally:
        server.terminate()
        server.wait(timeout=5)
