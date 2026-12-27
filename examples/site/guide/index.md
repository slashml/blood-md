# Add your first page

From the repository root, create two files with the same name and different extensions.

```sh
printf '%s\n' '<h1>Releases</h1>' > examples/site/releases.html
printf '%s\n' '# Releases' > examples/site/releases.md
```

Restart Blood Web, visit /releases in a browser and request its Markdown version.

```sh
curl -H 'Accept: text/markdown' http://127.0.0.1:8080/releases
```

See [URL shortcuts](/shortcuts.md).
