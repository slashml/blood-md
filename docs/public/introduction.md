# Blood Web

Serve a documentation site from one directory.

Blood Web serves your built HTML, Markdown, stylesheets, scripts, and images from a single directory. Point it at your public build output and open the site in a browser.

```bash
blood-web serve examples/site
```

In the sample, open `/shortcuts` in a browser. An agent can request `/shortcuts.md` or send `Accept: text/markdown` to the same page when a matching Markdown file exists. Include `llms.txt` in the directory to give agents a list of guides.

This site runs on the same Blood Web executable. [DocsAlot](https://docsalot.dev/) compiles the guides, and [the packaging script](https://github.com/slashml/blood-web/blob/main/docs/prepare.sh) prepares the files for Blood Web.

[Watch the 55-second demo (MP4, 17 MB)](https://github.com/slashml/blood-web/releases/download/v0.2.0/Blood-Web-Comparison.mp4) · [Benchmark results](https://blood.docsalot.dev/benchmarks.md)

[Quick start](https://blood.docsalot.dev/getting-started.md) · [Deployment options](https://blood.docsalot.dev/self-hosting.md) · [GitHub](https://github.com/slashml/blood-web)
