"""Linux worker distribution and supervision checks, using independent connections."""
from contextlib import ExitStack
from http.client import HTTPConnection
import os
from pathlib import Path
import signal
import socket
import subprocess
import time

site = Path("examples/site")
for count in ("0", "-1", "257", "2a"):
    assert subprocess.run(["./workers.sh", count, str(site)]).returncode == 2


def sockets(pid):
    return {os.readlink(fd) for fd in Path(f"/proc/{pid}/fd").iterdir()
            if fd.is_socket()}


def exercise(count, direct, sendfile):
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        host, port = probe.getsockname()
    env = dict(os.environ, BLOOD_WEB_PUBLIC="0", PORT=str(port),
               BLOOD_WEB_DIRECT=str(direct), BLOOD_WEB_SENDFILE=str(sendfile))
    supervisor = subprocess.Popen(["./workers.sh", str(count), str(site)], env=env)
    try:
        proc = Path(f"/proc/{supervisor.pid}/task/{supervisor.pid}/children")
        for _ in range(200):
            assert supervisor.poll() is None
            pids = [int(pid) for pid in proc.read_text().split()]
            if len(pids) == count and all(sockets(pid) for pid in pids):
                break
            time.sleep(.025)
        else:
            raise AssertionError("workers did not listen")
        before = [sockets(pid) for pid in pids]
        with ExitStack() as stack:
            for _ in range(32):
                client = HTTPConnection(host, port, timeout=3)
                stack.callback(client.close)
                for mime, path in [("text/html", "index.html"), ("text/markdown", "index.md")]:
                    client.request("GET", "/", headers={"Accept": mime})
                    response = client.getresponse()
                    assert response.status == 200
                    assert response.read() == (site / path).read_bytes()
            accepted = [len(sockets(pid) - old) for pid, old in zip(pids, before)]
            print(f"direct={direct}, sendfile={sendfile}, connections per worker: {accepted}")
            assert min(accepted) > 0 and sum(accepted) == 32
        if direct:
            os.kill(pids[0], signal.SIGKILL)
            assert supervisor.wait(timeout=5) == 1
        else:
            supervisor.terminate()
            assert supervisor.wait(timeout=5) == 0
        assert not any(Path(f"/proc/{pid}").exists() for pid in pids)
    finally:
        if supervisor.poll() is None:
            supervisor.terminate()
            supervisor.wait(timeout=5)


exercise(1, 0, 0)
exercise(2, 0, 0)
exercise(2, 1, 0)
exercise(2, 0, 1)
