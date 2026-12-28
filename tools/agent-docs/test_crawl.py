from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from crawl import MANIFEST, REVISION, read_inventory, changes


def test(root):
    site = root / "site"
    site.mkdir()
    tool = Path(__file__).with_name("serve.py")

    def build(name):
        out = root / name
        subprocess.run([sys.executable, str(tool), str(site), "--crawl", "--output", str(out)],
                       check=True, capture_output=True)
        digest = sha256((out / MANIFEST).read_bytes()).hexdigest()
        assert (out / REVISION).read_text() == digest + "\n"
        return out

    assert read_inventory(build("empty") / MANIFEST) == {}
    (site / "index.html").write_text("<main>Welcome</main>")
    (site / "first.md").write_bytes(b"hello\r\n")
    (site / "gone.md").write_text("obsolete")
    (site / ".private.md").write_text("secret")
    (site / "404.md").write_text("error")
    (site / "link.md").symlink_to(site / ".private.md")
    old = build("old")
    again = build("again")
    for name in [MANIFEST, REVISION]:
        assert (old / name).read_bytes() == (again / name).read_bytes()
    pages = read_inventory(old / MANIFEST)
    assert set(pages) == {"/index.md", "/first.md", "/gone.md"}
    assert pages["/first.md"] == sha256(b"hello\r\n").hexdigest()
    assert changes(pages, pages) == dict(added=[], changed=[], deleted=[])

    (site / "index.html").write_text("<main>Updated</main>")
    (site / "first.md").rename(site / "café #1.md")
    (site / "gone.md").unlink()
    new = build("new")
    assert (old / REVISION).read_bytes() != (new / REVISION).read_bytes()
    output = subprocess.check_output([sys.executable, str(tool.with_name("crawl.py")),
                                      str(old / MANIFEST), str(new / MANIFEST)])
    assert json.loads(output) == dict(added=["/caf%C3%A9%20%231.md"], changed=["/index.md"],
                                     deleted=["/first.md", "/gone.md"])
    for name in (MANIFEST, REVISION):
        (site / name).write_text("mine")
        try:
            build("collision")
        except subprocess.CalledProcessError as exc:
            assert b"would overwrite" in exc.stderr
        else:
            raise AssertionError(name)
        assert (site / name).read_text() == "mine" and not (root / "collision").exists()
        (site / name).unlink()


with tempfile.TemporaryDirectory() as tmp:
    test(Path(tmp))
