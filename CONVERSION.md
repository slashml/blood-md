# Generate Markdown from an HTML site

Generate the files once during your build. Only the static output and Blood Web are needed at runtime. Use Python 3.10+ and an installed server. From this checkout, replace `./dist` with your built site.

```sh
python3 -m venv .venv
.venv/bin/pip install -r tools/agent-docs/requirements.txt
.venv/bin/python tools/agent-docs/serve.py ./dist --output ./public-docs
blood-web serve ./public-docs
```

Use a new output path outside the source folder. For a temporary preview, omit `--output ./public-docs` and optionally add `--server ./blood-web`. Open `/llms.txt` for the page list or `/llms-full.txt` for the combined text. For example, a static `guide.html` produces `/guide.md`, also available from `/guide` with `Accept: text/markdown`.

The launcher prefers the main content of UTF-8 HTML, skips 404 pages, dotfiles and symlinks, and preserves existing Markdown and discovery files. It indexes **all public Markdown**, including unlinked pages other than 404.md. Use only files intended for publication. It does not execute client JavaScript. Review conversion quality for complex layouts. Allow disk and server memory for the expanded site. Rebuild and restart to refresh it. The original folder stays unchanged.

For repeat crawls, add [`--crawl`](tools/agent-docs/CRAWL.md) to generate a 65-byte revision file and a manifest of Markdown files. Agents can skip unchanged pages.
