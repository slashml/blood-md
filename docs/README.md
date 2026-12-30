<a href="https://blood.docsalot.dev/">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../assets/blood-dark.png">
  <img alt="Blood Web" src="../assets/blood-light.png" width="264">
</picture>
</a>

# Blood Web documentation

[Open the hosted docs](https://blood.docsalot.dev/) · [Markdown index](https://blood.docsalot.dev/llms.txt) · [Watch the 55-second demo (MP4, 17 MB)](https://github.com/slashml/blood-web/releases/download/v0.2.0/Blood-Web-Comparison.mp4) · [Benchmark results](https://blood.docsalot.dev/benchmarks)

These six guides run on the same `blood-web serve` command you can use for your own site. [DocsAlot](https://docsalot.dev/) compiles the MDX and hosts [blood.docsalot.dev](https://blood.docsalot.dev/) with Blood Web. Use the [MDX starter](../examples/docs/) to write new guides.

## Run the Blood server

Install the CLI with `npm install -g @docsalot/blood-web`. For the hosted build, install `blake3==1.0.8` in a Python virtual environment and run `BLOOD_DOCS_IMMUTABLE=1 ./docs/prepare.sh`. This gives the font, stylesheet, script and search index verified filenames for year-long caching. Local previews can use the default build without extra packages.

Install Python 3.10+ and [Blood Web v0.3.0 or newer](../README.md#quick-start). From the repository root, package the [checked-in files](public/) and point Blood Web at the output.

```sh
./docs/prepare.sh
PORT=8082 blood-web serve docs/dist
```

Open [Getting started](http://127.0.0.1:8082/getting-started). In another terminal, try the Markdown page and run the route checks from the repository root.

```sh
curl -fsS -H 'Accept: text/markdown' http://127.0.0.1:8082/getting-started
(cd docs && ./check.sh http://127.0.0.1:8082)
```

The [packaging script](prepare.sh) uses Python 3.10+ to split the compiled reader into separate HTML guides, pair them with Markdown, and extract the shared font, script, search index and styles. [Compare the live deployments](../bench/mobile/#blood-web-on-cloud-run-vs-github-pages). Treat `docs/dist` as generated output. After changing a snapshot, run the script again and restart the server. For a source build, use `PORT=8082 ./blood-web serve docs/dist` instead.

## Preview with the DocsAlot CLI

Install [Node.js](https://nodejs.org/) and the [DocsAlot CLI](https://docs.docsalot.dev/cli/index). From the repository root, run these commands.

```sh
npm install -g docsalot-cli
docsalot --version
docsalot docs preview --dir docs/content --host 127.0.0.1 --port 41329
```

Open [the local preview](http://127.0.0.1:41329/). Edit [getting-started.mdx](content/getting-started.mdx) to change the guide or [layout.json](content/layout.json) to change navigation, colors, and logos. Stop the preview with Ctrl+C. You can preview the guides without installing Blood.

**Experimental templates.** The standard CLI previews the MDX and layout. The hosted site uses a custom [template](template/) with a separate introduction, illustrations and local search. New templates and Blood hosting may require a special DocsAlot SDK or access from DocsAlot. To see this exact design locally, [serve the checked-in snapshot](#run-the-blood-server) without any SDK.

## Publish your own project

Install the agent integration with `docsalot skills install` and sign in with `docsalot auth login`. Ask your coding agent to work in your own project.

> Use the DocsAlot CLI to create a new site for this project. Write the guides, preview them locally, and show me the site name and URL. After I approve, push only the authoring directory and publish that version.

For this repository the authoring directory is [content/](content/). Keep the server, tests and generated files out of the CLI upload. Publishing a standard DocsAlot site does not automatically enable the experimental Blood runtime.

## How we served our own docs

We started with a 977-byte HTML page. Blood served 183,233 requests per second in that test. Then we tried serving the documentation for the server itself.

The first surprise came before we could run a benchmark. The compiler required a newer macOS release than our laptop had. We moved the experiment to a Linux shell and turned the DocsAlot guides into one file with a font, highlighted examples, search, and navigation. By the time we added the diagrams and footer, the page weighed 85,308 bytes.

That changed the result. Node served slightly more copies of the full site per second. Blood had its largest advantage when a client asked for just one guide or the list of available documents. So we gave readers and tools a choice.

## Read the docs

- [Browser](https://blood.docsalot.dev/) — six HTML pages with shared assets. Search loads its index on demand.
- [Markdown](https://blood.docsalot.dev/getting-started.md) — add `.md` to a page URL or send exactly `Accept: text/markdown`. The root returns the introduction for that header.
- [llms.txt](https://blood.docsalot.dev/llms.txt) — the list of Markdown pages with short descriptions.
- [llms-full.txt](https://blood.docsalot.dev/llms-full.txt) — all six pages in one request.
- [Sitemap](https://blood.docsalot.dev/sitemap.xml) and [robots.txt](https://blood.docsalot.dev/robots.txt) — crawler discovery.

## Regenerate the snapshot

The [public directory](public/) holds the compiled site. From `docs/`, run `python3 export.py` to regenerate Markdown, both agent indexes, robots.txt and the sitemap. For the HTML build, maintainers with the experimental renderer can set `DOCSALOT_MDX_BUILD` to the absolute directory containing `getMdxSource.cjs` and `render.cjs`, then run `node template/build.cjs`. The [template](template/build.cjs) defines the hosted introduction. Review the generated files before packaging. Run `./prepare.sh` from `docs/` to generate the individual routes in `dist/`.

## Real docs benchmark

For a current comparison against nginx and Caddy, run the [folder benchmark](../bench/folder/) with a local source build.

The table below records the original December 2026 experiment on the dedicated prototype server. The guides and server have since changed. These numbers describe that prototype only.

| Response | Bytes | Blood req/s | Node req/s | Blood p99 | Node p99 |
| --- | ---: | ---: | ---: | ---: | ---: |
| HTML bundle | 85,308 | 19,557 | 20,715 | 0.860 ms | 0.970 ms |
| Getting started Markdown | 1,744 | 80,038 | 29,703 | 0.239 ms | 0.697 ms |
| llms.txt | 922 | 77,405 | 28,396 | 0.313 ms | 0.720 ms |

One four-CPU Google Cloud Shell machine ran Blood 0.0.23 in release mode, [Node HTTP](https://github.com/slashml/blood-web/blob/54c51f9/docs/baseline.cjs) 26.15.0 and wrk. Both servers kept prebuilt responses in memory. Before timing, the script compared every response body with the same file on disk. Each column reports the median of three trials, with a one-second warm-up before each three-second run, one thread and eight persistent connections. The order reversed for the second round.

These short loopback tests exclude the CDN, TLS, browser loading and compilation. The Node baseline only implements the three measured paths. The results vary across runs, especially for llms.txt. They do not establish a general language speedup or predict production capacity.

[Original raw trials](https://github.com/slashml/blood-web/blob/54c51f9/docs/trials.txt) · [Original benchmark script](https://github.com/slashml/blood-web/blob/54c51f9/docs/bench.sh)
