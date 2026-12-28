# Incremental Markdown crawling

Build a public folder using the [generator setup](../../README.md#generate-markdown-from-an-html-site) and add `--crawl`.

```sh
.venv/bin/python tools/agent-docs/serve.py docs/public --crawl --output ./crawl-site
blood-web serve ./crawl-site
```

The generator writes two static files. No per-request hashing, client state or database is needed. Existing copies of either filename in the source cause the build to stop.

1. Fetch `/llms-revision.txt`. It contains the SHA-256 of the manifest bytes as lowercase hex followed by a newline. If the revision matches the last **completed** crawl, stop.
2. Otherwise fetch `/llms-manifest.json`. Verify its digest against the revision. If they differ, retry after cached responses expire. Hash decompressed bytes throughout.
3. Read `version` (currently 1) and `pages`, a map from URL-encoded paths to the SHA-256 of their Markdown bytes. On the first crawl, fetch every listed page. On later crawls, compare with the last saved manifest. Fetch only new or changed pages and drop deleted paths. A rename produces a deletion and an addition.
4. Confirm each downloaded digest and check the revision again before saving the updated snapshot. On mismatch or a failed download, keep the previous state and retry.

To compare two saved manifests locally, run the following command with Python 3.

```sh
python3 tools/agent-docs/crawl.py previous.json current.json
```

The result lists `added`, `changed` and `deleted` paths. The inventory covers public Markdown, including unlinked files and generated HTML counterparts. It excludes 404.md, hidden files and symlinks. It does not cover images, HTML-only changes that leave Markdown unchanged, or discovery text files. Keep private content outside the public directory.
