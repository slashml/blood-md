from pathlib import Path
import os
import socket
import subprocess
import tempfile
import sys
import time
from urllib.request import Request, urlopen

from serve import prepare


def test(root):
    source = root / "site"
    source.mkdir()
    page = source / "guide one.html"
    page.write_text("""<title>Read</title><nav>junk</nav><main><h1>Install</h1>
    <script>junk</script><pre><code>echo hello</code></pre>
    <a href="/ref">reference</a><table><tr><th>Name</th></tr><tr><td>Blood</td></tr></table></main>""")
    (source / "index.html").write_text("<main>Welcome</main>")
    (source / "index.md").write_bytes(b"# Authored\r\n")
    (source / ".hidden.md").write_text("junk")
    (source / "404.html").write_text("junk")
    (source / "link.md").symlink_to(source / ".hidden.md")
    nested = source / "manual"
    nested.mkdir()
    (nested / "index.html").write_text("""
        <body><header>junk</header><aside>junk</aside>
        <article><header><h1>Setup</h1></header><p>First step</p>
        <aside>Important note</aside></article>
        <article><h2>Next</h2><p>Second step</p></article></body>""")
    (source / "aria.html").write_text("""
        <title>Usage</title><div>junk</div><div role="main">
        <span hidden>junk</span><p>Run it</p></div>""")
    (source / "plain.html").write_text("<body><header><h1>Start</h1></header>Text</body>")
    out = root / "out"
    build = [sys.executable, str(Path(__file__).with_name("serve.py")), str(source), "--crawl", "--output"]
    subprocess.run([*build, str(out)], check=True)
    for unsafe in (source / "generated", out):
        assert subprocess.run([*build, str(unsafe)], capture_output=True).returncode == 2
    body = (out / "guide one.md").read_text()
    for part in ["# Install", "echo hello", "```", "[reference](/ref)", "| Blood |"]:
        assert part in body, body
    assert not page.with_suffix(".md").exists()
    assert (out / "index.md").read_bytes() == b"# Authored\r\n"
    assert not (out / "link.md").exists()
    assert not (out / ".hidden.md").exists()
    full = (out / "llms-full.txt").read_text()
    assert "junk" not in full, full
    for part in ["# Setup", "First step", "Important note", "Second step", "# Usage",
                 "Run it", "# Start", "# Authored", "Source: /manual/index.md"]:
        assert part in full, full
    assert "[Setup](/manual/index.md)" in (out / "llms.txt").read_text()
    assert "[Install](/guide%20one.md)" in (out / "llms.txt").read_text()
    for name in ["llms.txt", "llms-full.txt"]:
        (source / name).write_text("custom")
    other = root / "other"
    other.mkdir()
    prepare(source, other)
    assert not (other / "llms-manifest.json").exists()
    for name in ["llms.txt", "llms-full.txt"]:
        assert (other / name).read_text() == "custom"

    if not Path("./blood-web").is_file():
        print("Snapshot passed. Skipping HTTP without ./blood-web")
        return
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    for name in ["llms.txt", "llms-full.txt"]:
        (source / name).unlink()
    server = subprocess.Popen([sys.executable, str(Path(__file__).with_name("serve.py")),
                               "--crawl", "--server", "./blood-web", str(source)],
                              env=dict(os.environ, PORT=str(port), BLOOD_WEB_PUBLIC="0"))
    try:
        base = f"http://127.0.0.1:{port}/"
        for _ in range(100):
            assert server.poll() is None
            try:
                with socket.create_connection(("127.0.0.1", port), timeout=1):
                    break
            except ConnectionRefusedError:
                time.sleep(.05)
        for url, accept, filename in [
            ("guide%20one", "text/html", page.name),
            ("guide%20one", "text/markdown", "guide one.md"),
            ("guide%20one.md", "*/*", "guide one.md"),
            ("manual/", "text/markdown", "manual/index.md"),
            ("manual/index.md", "*/*", "manual/index.md"),
            ("llms-manifest.json", "*/*", "llms-manifest.json"),
            ("llms-revision.txt", "*/*", "llms-revision.txt"),
            ("llms.txt", "*/*", "llms.txt"),
            ("llms-full.txt", "*/*", "llms-full.txt"),
        ]:
            with urlopen(Request(base + url, headers={"Accept": accept}), timeout=3) as response:
                assert response.read() == (out / filename).read_bytes()
    finally:
        server.terminate()
        server.wait(timeout=5)


with tempfile.TemporaryDirectory() as tmp:
    test(Path(tmp))
