"""Exercise direct writes across both cutoffs, including backpressure and disconnects."""
import http.client
import os
from pathlib import Path
import socket
import subprocess
import tempfile
import time

with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    sizes = [49151, 49152, 49153, 100837, 196607, 196608, 196609,
             262143, 262144, 262145, 524289]
    data = {n: os.urandom(n) for n in sizes}
    for n, body in data.items():
        (root / f"{n}.bin").write_bytes(body)
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        address = probe.getsockname()
    env = dict(os.environ, PORT=str(address[1]), BLOOD_WEB_DIRECT="1",
               BLOOD_WEB_PUBLIC="0", BLOOD_WEB_SENDFILE="0")
    server = subprocess.Popen(["./blood-web", "serve", directory], env=env)
    try:
        for _ in range(200):
            assert server.poll() is None
            try:
                sock = socket.create_connection(address, timeout=15)
                break
            except ConnectionRefusedError:
                time.sleep(.05)
        else:
            raise TimeoutError("server startup")
        for path in root.iterdir():
            path.unlink()
        sequence = [524289, 49151] + [196607, 100837, 49152] * 26 + sizes
        requests = [f"GET /{n}.bin HTTP/1.1\r\nHost: localhost\r\n" for n in sequence]
        requests[-1] += "Connection: close\r\n"
        with sock:
            sock.sendall("".join(s + "\r\n" for s in requests).encode())
            time.sleep(.2)
            for _ in range(8):
                with socket.create_connection(address, timeout=5) as aborted:
                    aborted.sendall((requests[0] + "\r\n").encode())
                    assert aborted.recv(1) == b"H"
            check = http.client.HTTPConnection(*address, timeout=5)
            for n in sizes:
                for method in ("HEAD", "GET"):
                    check.request(method, f"/{n}.bin")
                    res = check.getresponse()
                    assert res.status == 200 and int(res.getheader("Content-Length")) == n
                    assert res.read() == (data[n] if method == "GET" else b"")
            check.close()
            with sock.makefile("rb") as stream:
                for n in sequence:
                    assert stream.readline().startswith(b"HTTP/1.1 200 ")
                    headers = http.client.parse_headers(stream)
                    assert int(headers["Content-Length"]) == n
                    assert stream.read(n) == data[n]
                assert stream.read(1) == b""
        print("Direct writes passed slice boundaries, interrupted reads and mixed pipeline.")
    finally:
        server.terminate()
        server.wait(timeout=5)
