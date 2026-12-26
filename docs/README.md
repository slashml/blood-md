<a href="https://blood.docsalot.dev/">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../assets/blood-dark.png">
  <img alt="Blood Web" src="../assets/blood-light.png" width="264">
</picture>
</a>

# Blood Web documentation

[Open the hosted docs](https://blood.docsalot.dev/) · [Markdown index](https://blood.docsalot.dev/llms.txt) · [Benchmark results](#real-docs-benchmark)

This directory contains a dedicated Blood program with explicit routes for six guides, Markdown, and discovery files. The standard CLI serves a single page or template. Use the [MDX starter](../examples/docs/) for your own guides.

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

- [Browser](https://blood.docsalot.dev/) — one HTML file, six sections. Search and navigation run in the browser.
- [Markdown](https://blood.docsalot.dev/getting-started.md) — add `.md` to a page URL or send exactly `Accept: text/markdown`. The root returns the introduction for that header.
- [llms.txt](https://blood.docsalot.dev/llms.txt) — the list of Markdown pages with short descriptions.
- [llms-full.txt](https://blood.docsalot.dev/llms-full.txt) — all six pages in one request.
- [Sitemap](https://blood.docsalot.dev/sitemap.xml) and [robots.txt](https://blood.docsalot.dev/robots.txt) — crawler discovery.

The [site server](main.blood) loads a fixed set of public files at startup. It never maps arbitrary paths to disk. The original [single-file server](../main.blood) remains independent. The [public/](public/) directory holds the compiled snapshot. From `docs/`, run `python3 export.py` to regenerate Markdown, the two agent indexes, robots.txt and the sitemap. For the HTML build, maintainers with the experimental renderer can set `DOCSALOT_MDX_BUILD` to the absolute directory containing `getMdxSource.cjs` and `render.cjs`, then run `node template/build.cjs`. Review the generated files before deploying. The hosted introduction is defined in that template.

## Real docs benchmark

These measurements use the original December 2026 snapshot. The current guides have changed since that run.

| Response | Bytes | Blood req/s | Node req/s | Blood p99 | Node p99 |
| --- | ---: | ---: | ---: | ---: | ---: |
| HTML bundle | 85,308 | 19,557 | 20,715 | 0.860 ms | 0.970 ms |
| Getting started Markdown | 1,744 | 80,038 | 29,703 | 0.239 ms | 0.697 ms |
| llms.txt | 922 | 77,405 | 28,396 | 0.313 ms | 0.720 ms |

One four-CPU Google Cloud Shell machine ran Blood 0.0.23 in release mode, [Node HTTP](baseline.cjs) 26.15.0 and wrk. Both servers kept prebuilt responses in memory. Before timing, the script compared every response body with the same file on disk. Each column reports the median of three trials, with a one-second warm-up before each three-second run, one thread and eight persistent connections. The order reversed for the second round.

These short loopback tests exclude the CDN, TLS, browser loading and compilation. The Node baseline only implements the three measured paths. The results vary across runs, especially for llms.txt. They do not establish a general language speedup or predict production capacity.

[Raw trials](trials.txt) · [Benchmark script](bench.sh)

## Run the Blood server

On Ubuntu 24.04 x86-64, install the [build prerequisites](../README.md#build-from-source). From the repository root, install Blood once if needed.

```sh
./install-linux.sh .blood
export PATH="$PWD/.blood:$PATH"
cd docs
./build.sh
./blood-site
```

Open [localhost](http://127.0.0.1:8080/). Run `./check.sh http://127.0.0.1:8080` in another terminal from `docs/`. Restart after editing any files in `public/`.

To repeat the benchmark, install Node.js and `sudo apt-get install -y wrk`, then run `./bench.sh` from `docs/` with ports 8096 and 8097 free.

The container sets `CONTAINER=1` to listen on all interfaces. Cloud Run runs the executable as a non-root user. Cloud Run handles HTTPS for the dedicated hostname. Successful public files send a 60-second cache lifetime and Vary: Accept. The health endpoint is separate.
