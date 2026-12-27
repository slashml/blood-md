---
name: blood-web
description: "Read the Blood Web docs instead of answering from memory. Serve a documentation site from one directory. Use when a task involves Blood Web: how it works, how to set it up or configure it, or its API."
---

# Blood Web

Serve a documentation site from one directory.

This skill points you at the Blood Web docs, at https://slashml.github.io/blood-web/blume. When a task involves Blood Web, read the relevant page before relying on what you remember: the docs are the source of truth, and they change.

## Reading the docs

- Any page as Markdown: add `.md` to its URL (the home page is https://slashml.github.io/blood-web/blume/index.md). Every page link below already points at the Markdown.
- [llms.txt](https://slashml.github.io/blood-web/blume/llms.txt): every page with a one-line summary.
- [llms-full.txt](https://slashml.github.io/blood-web/blume/llms-full.txt): every page in one file, for when you need all of it.
- [JSON API](https://slashml.github.io/blood-web/blume/api/docs/pages.json): the page index, with each page as JSON and Markdown.

## Pages

- [Blood Web](https://slashml.github.io/blood-web/blume/introduction.md): Serve a documentation site from one directory.
- [Getting started](https://slashml.github.io/blood-web/blume/getting-started.md): Run the sample docs, then serve your own public directory.
- [Template mode](https://slashml.github.io/blood-web/blume/templates.md): Use one name slot to personalize a page for each request.
- [Deploy your site](https://slashml.github.io/blood-web/blume/self-hosting.md): Publish with DocsAlot Cloud or run Blood Web on your own infrastructure.
- [HTTP and caching](https://slashml.github.io/blood-web/blume/http-reference.md): Map URLs to files, request Markdown, and check response headers.
- [Benchmarks](https://slashml.github.io/blood-web/blume/benchmarks.md): Measure documentation files separately from single-page templates.
