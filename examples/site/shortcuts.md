# URL shortcuts

- / serves index.html.
- /guide and /guide/ serve guide/index.html.
- /shortcuts serves shortcuts.html.
- /shortcuts.md serves Markdown directly.

Request Markdown for a page with a matching .md file.

```sh
curl -H 'Accept: text/markdown' http://127.0.0.1:8080/shortcuts
```

Return to the [overview](/index.md).
