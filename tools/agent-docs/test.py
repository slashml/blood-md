from pathlib import Path
import json
from urllib.error import HTTPError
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
    (source / "tips.md").write_text("# Tips\n\n## Run locally\n\n~~~sh\n# hidden heading\nstart\n~~~\n\n## Stop\nend llms-full.txt\n")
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
    build = [sys.executable, str(Path(__file__).with_name("serve.py")), str(source), "--search", "--crawl", "--output"]
    subprocess.run([*build, str(out)], check=True)
    for unsafe in (source / "generated", out):
        assert subprocess.run([*build, str(unsafe)], capture_output=True).returncode == 2
    chunks = [p.read_text() for p in (out / "agent/s").glob("*.md")]
    assert any("Run locally" in c and "# hidden heading" in c and "Stop" not in c for c in chunks)
    assert "/agent/search?q=" in (out / "llms.txt").read_text()
    assert "junk" not in (out / "agent/search").read_text()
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
    assert not (other / "agent").exists()
    for name in ["llms.txt", "llms-full.txt"]:
        assert (other / name).read_text() == "custom"

    (source / "agent").mkdir()
    try:
        subprocess.run([*build, str(root / "conflict")], check=True, capture_output=True)
    except subprocess.CalledProcessError as exc:
        assert b"unused /agent namespace" in exc.stderr
        assert not (root / "conflict").exists()
    else:
        raise AssertionError("accepted conflicting /agent path")
    (source / "agent").rmdir()

    if not Path("./blood-web").is_file():
        print("Snapshot passed. Skipping HTTP without ./blood-web")
        return
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    for name in ["llms.txt", "llms-full.txt"]:
        (source / name).unlink()
    server = subprocess.Popen([sys.executable, str(Path(__file__).with_name("serve.py")),
                               "--search", "--crawl", "--server", "./blood-web", str(source)],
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
        endpoint = base + "agent/search?"
        for q in ("Run+locally", "locally%20RUN"):
            with urlopen(endpoint + "q=" + q, timeout=3) as response:
                assert response.headers.get_content_type() == "application/json"
                results = json.load(response)
            assert len(results) == 1 and results[0]["source"] == "/tips.md", results
            with urlopen(base.rstrip("/") + results[0]["section"], timeout=3) as response:
                section = response.read().decode()
                assert "Run locally" in section and "Stop" not in section
        with urlopen(endpoint + "q=llms-full.txt", timeout=3) as response:
            assert json.load(response)[0]["title"] == "Stop"
        with urlopen(endpoint + "q=nonexistent", timeout=3) as response:
            assert json.load(response) == []
        with urlopen(Request(endpoint + "q=run", method="HEAD"), timeout=3) as response:
            assert not response.read()
        for q in ("", "q=", "q=one&other=two", "q=" + "x" * 513):
            try:
                urlopen(endpoint + q, timeout=3)
            except HTTPError as exc:
                assert exc.code == 400
            else:
                raise AssertionError(q)
    finally:
        server.terminate()
        server.wait(timeout=5)


with tempfile.TemporaryDirectory() as tmp:
    test(Path(tmp))
