<a href="https://blood.docsalot.dev/">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/blood-dark.png">
  <img alt="Blood Web" src="assets/blood-light.png" width="264">
</picture>
</a>

# Blood Web

**Blood Web** is an open-source web server for documentation sites, written in [Blood](https://github.com/anomalyco/blood). It can serve HTML to readers and Markdown to AI agents at the same URL.

[Read the docs](https://blood.docsalot.dev/) · [Examples](examples/) · [Deploy](#deploy) · [Download binaries](https://github.com/slashml/blood-web/releases/tag/v0.2.0) · [Benchmarks](#performance)

[![Blood Web video preview showing mobile Largest Contentful Paint for Mintlify, Blume, Astro and Blood Web](assets/launch-preview.jpg)](https://github.com/slashml/blood-web/releases/download/v0.2.0/Blood-Web-Comparison.mp4)

[Watch the 55-second demo (MP4, 17 MB)](https://github.com/slashml/blood-web/releases/download/v0.2.0/Blood-Web-Comparison.mp4) · [Mobile benchmark results and methodology](bench/mobile/#optimized-reader)

## Quick start

You’ll need Git, curl, tar and a supported system (Linux x64 or ARM64 with glibc, or Apple Silicon on macOS 15+). For other setups, see the [Docker instructions](deploy/README.md#docker-or-a-container-host).

```sh
git clone https://github.com/slashml/blood-web.git my-site
cd my-site
sh install.sh
export PATH="$HOME/.local/bin:$PATH"
blood-web serve examples/site
```

Open [the sample site](http://127.0.0.1:8080/) and follow the link to [Shortcuts](http://127.0.0.1:8080/shortcuts). Ask for the same guide as Markdown in another terminal.

```sh
curl -H 'Accept: text/markdown' http://127.0.0.1:8080/shortcuts
```

The [installer](install.sh) checks the download and installs to `~/.local/bin`. The Mac build is ad hoc signed and unnotarized. If Gatekeeper blocks it, [run with Docker](deploy/README.md#docker-or-a-container-host).

To keep a previous install, run `BLOOD_WEB_INSTALL_DIR="$PWD/bin" sh install.sh` and use `./bin/blood-web`.

## Serve your docs

Stop the sample with Ctrl+C. If your generator already built a public directory called `dist`, skip the copy. To try this in a fresh clone, create `dist` from the sample.

```sh
cp -R examples/site ./dist
```

Run the server from the repository root. These examples use separate ports so you can switch sites immediately.

```sh
PORT=8081 blood-web serve ./dist
```

Open [the built site](http://127.0.0.1:8081/).

| File in dist | URL |
| --- | --- |
| `index.html` | `/` |
| `guide/index.html` | `/guide` or `/guide/` |
| `guide/install.html` | `/guide/install` or `/guide/install.html` |
| `guide/install.md` | `/guide/install.md` or `/guide/install` with `Accept: text/markdown` |
| `assets/site.css` | `/assets/site.css` |
| `llms.txt` | `/llms.txt` |
| `404.html` | Any missing path, with status 404 |

Bring your own HTML, Markdown and index files. Blood Web discovers routes on startup and precompresses eligible files with gzip. **Serve only public files that fit in memory.** Dotfiles and symlinks are skipped. Restart after edits.

To try [the full docs site](docs/README.md), stop the previous server and run these commands with Python 3.10+ installed.

```sh
./docs/prepare.sh
PORT=8082 blood-web serve docs/dist
```

Open [Getting started](http://127.0.0.1:8082/getting-started). For a single page or a personalized template, see [the other examples](examples/).

## Generate Markdown from an HTML site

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

### Search Markdown by section

Build the server from this checkout and add `--search` to the generator. The input directory must have an unused `/agent` namespace. The following example uses the sample docs and a fresh output directory.

```sh
.venv/bin/python tools/agent-docs/serve.py docs/public --search --output ./indexed-docs
./blood-web serve ./indexed-docs
```

In another terminal, try `curl 'http://127.0.0.1:8080/agent/search?q=gzip+compression'`. Each JSON result has a heading (`title`), a full Markdown page (`source`) and a shorter Markdown URL (`section`). Follow the section URL to read just that passage. Resolve relative links against the source URL. Section URLs change when the text changes. Existing Markdown and discovery files are preserved. Only a newly generated `llms.txt` advertises the endpoint automatically.

The generator splits at headings outside code fences, lists and quotes. A section ends at the next heading of any level. Pages without headings remain whole. The server loads a keyword index at startup. No Python process or model is required for requests. Budget extra space and memory for the section copies and index.

Search accepts one `q` parameter with 1–8 whitespace-separated keywords and a 512-byte query string limit. Use words or filenames such as `llms-full.txt`. All terms must match. The first term determines ordering, with heading matches first, then higher frequency. The index keeps up to 128 sections per term and ignores terms longer than 64 characters. This can omit matches for common words. The response contains at most three hits or an empty array. Invalid query shapes return HTTP 400.

To compare response tokens on the example site, install `tiktoken==0.12.0` in the benchmark environment and run `.venv/bin/python tools/agent-docs/benchmark.py http://127.0.0.1:8080`. The six fixed queries count the search JSON and first section against fetching the corresponding full Markdown page for each task. This measures response bodies only and assumes the client knows the search endpoint. It excludes headers, model prompts, retries and caching.

## Deploy

[**DocsAlot Cloud**](deploy/README.md#docsalot-cloud) hosts our docs. [Request native Blood Web hosting](mailto:faizank@docsalot.dev?subject=Blood%20Web%20hosting) with your public repo and preferred domain. For self-service docs publishing, start with the [DocsAlot MDX example](examples/docs/).

Prefer your own cloud? Run the server on [Cloudflare Containers](deploy/README.md#cloudflare-containers), [Docker or Cloud Run](deploy/README.md#docker-or-a-container-host). [Vercel](deploy/README.md#vercel) can publish static HTML or forward requests to a running Blood Web server.

### Linux workers

Build the server from this checkout, then run the included supervisor with Bash 5.1 or newer. This example starts two independent processes on the default loopback interface.

```sh
PORT=8080 ./workers.sh 2 examples/site
```

Linux distributes new TCP connections among workers using `SO_REUSEPORT`. Requests on one keep-alive connection stay on one worker. The ordinary `blood-web serve` command and a count of one retain the exclusive listener. The same wrapper works with `BLOOD_WEB_DIRECT=1` or `BLOOD_WEB_SENDFILE=1`.

Start with one worker per available core and measure under your own traffic. Each process loads and compresses its own snapshot. Budget memory per worker, use a fixed public directory and restart the group after edits. Bind a distinct address or port for every site. Reuse-port groups under the same user can otherwise serve different sites on the same port.

Send SIGTERM to the wrapper to stop the group. A worker exit stops the other processes and the wrapper exits with status 1 so your service manager can restart it. Shutdown closes active connections. For an external process manager, set `BLOOD_WEB_REUSEPORT=1` on each Linux folder server to enable the shared port without the wrapper.

## Performance

On the same Ubuntu runner, Blood Web served the 991-byte `llms.txt` at **2.51× Nginx’s throughput and 2.25× Caddy’s**. Nginx led on the larger HTML page.

| Median requests per second | Blood Web | Nginx 1.24 | Caddy 2.6 |
| --- | ---: | ---: | ---: |
| [Docs homepage](https://github.com/slashml/blood-web/blob/f55378750797bf817894d27a3b6a6b5e71502467/docs/public/index.html) · 95,442 bytes | 26,375 | **28,632** | 25,080 |
| [llms.txt](https://github.com/slashml/blood-web/blob/f55378750797bf817894d27a3b6a6b5e71502467/docs/public/llms.txt) · 991 bytes | **114,974** | 45,802 | 51,150 |

We verified identical response bodies and rotated server order across three 3-second trials after 1-second warmups. One wrk thread used eight loopback connections over HTTP/1.1 without compression or TLS. Blood Web preloads files in memory. These numbers measure local throughput, not browser load time or CDN latency.

[Raw trials and machine details](bench/folder/results.txt) · [Benchmark script](bench/folder/run.sh) · [CI run](https://github.com/slashml/blood-web/actions/runs/52029360290)

<details>
<summary>Earlier single-page and custom docs server experiments</summary>

These measurements predate folder serving and describe the earlier prototypes.

In a local test with identical responses, our docs server handled **2.73× as many requests per second** as Node HTTP for the 922-byte `llms.txt`. Node led on the 85 KB HTML page, serving 20,715 requests/s to Blood Web’s 19,557.

![Throughput for the same llms.txt file on Blood Web and Node HTTP](assets/benchmarks/blood-llms-benchmark.svg)

[Docs benchmark and raw data](docs/README.md#real-docs-benchmark) · [Compare Node, Fastify, Express and Next.js](https://blood.docsalot.dev/benchmarks) · [Reproduce the tests](bench/)

</details>

### Mobile page loads

[Compare Blood Web on Cloud Run with GitHub Pages](bench/mobile/#blood-web-on-cloud-run-vs-github-pages). Both recorded 0.8 s median mobile LCP.

[Try the optimized reader](https://slashml.github.io/blood-web/optimized/introduction/) · [Reproduce the comparison](bench/mobile/#optimized-reader). Splitting the six guides into separate pages and extracting shared assets reduced median mobile first paint from 1.1 s to 0.8 s in three GitHub Pages runs per build.

[Compare static builds on the same CDN](bench/mobile/#same-cdn). Blood Web, Astro Starlight and Blume each scored 100 on mobile. See the individual paint times and layout shift measurements across three runs.

[Compare the Blood Web guides on four deployments](bench/mobile/) with three mobile runs each, raw PageSpeed reports and rebuild instructions. Recalculate the medians offline with `python3 bench/mobile/benchmark.py`.

<details>
<summary>Earlier comparison of different documentation sites</summary>

Two US mobile Lighthouse runs on December 26, 2026 scored our docs **87/100** with a **1.3 s** Largest Contentful Paint. Each site served different content on its own infrastructure. These results compare individual pages.

![Mobile page loads for Blood Web, Mintlify, Astro Starlight, Blume and GitBook](assets/benchmarks/mobile-performance.svg)

[Starlight and Blume report](https://lighthouse-metrics.com/lighthouse/compare/9115f108-3b29-4896-ac8d-de4e1a050580) · [Screenshot](assets/benchmarks/starlight-blume.jpg) · [GitBook and Mintlify report](https://lighthouse-metrics.com/lighthouse/compare/a28e906d-8e56-4b06-8b72-5e8d7d0d40eb) · [Screenshot](assets/benchmarks/gitbook-mintlify.jpg)

</details>

## Direct folder writes

```sh
BLOOD_WEB_DIRECT=1 ./blood-web serve ./dist
```

This opt-in mode sends headers first, then writes uncompressed files of 48 KiB or more directly from immutable startup data. Smaller files and gzip responses use buffers. Restart after changing files. Direct mode takes precedence over `BLOOD_WEB_SENDFILE`. Leave both unset for the default buffered server.

In the [paired Linux loopback tests](https://github.com/slashml/blood-web/issues/20#issuecomment-8137118800), direct mode beat Nginx on median requests per second for all 15 fixtures on two runners per fixture. Large responses had higher tail latency. At 4 MiB, p99 reached 63–65 ms versus 11–13 ms for Nginx. Test your workload before enabling this mode.

Run `python3 test-direct.py` after building. To reproduce the measurements use the Folder benchmark workflow with `sweep=headers` and run once with each value of `large`.

### Precompressed Brotli in direct mode

Build the server from source. During the site build, generate a sibling with the additional `.br` extension for each file you want to compress. This example uses the Brotli CLI.

```sh
brotli -f -o ./dist/index.html.br ./dist/index.html
BLOOD_WEB_DIRECT=1 BLOOD_WEB_BROTLI=1 ./blood-web serve ./dist
```

Request the original URL with `curl -I -H "Accept-Encoding: gzip, br" http://127.0.0.1:8080/`. The server keeps the original content type and reports `Content-Encoding: br` and the encoded byte count. For Markdown requests it looks for `index.md.br` alongside `index.md`. Even small Brotli bodies use direct writes. The existing buffered gzip fallback stays available for eligible files.

With both flags enabled, the server compares quality values in the Accept-Encoding field and prefers Brotli on ties. If no requested encoding is available it serves identity unless excluded, in which case it responds with HTTP 406. The server reads nonempty sidecars at startup and trusts their contents. Regenerate them whenever the source changes and restart the server. Allow memory for all representations. As with other files in the public directory, explicit `.br` URLs remain accessible.

## Experimental Linux sendfile

Build this branch from source, then run the following command.

```sh
BLOOD_WEB_SENDFILE=1 ./blood-web serve ./dist
```

At startup, Blood Web copies uncompressed files of 64 KiB or larger into one anonymous Linux memory file. A GET for these bytes uses `sendfile`. Smaller responses and precompressed gzip variants stay in memory buffers. HEAD returns headers only. Restart to pick up edits, just as in the default mode.

Look for `Linux sendfile snapshot` in the startup log. If the kernel cannot create the memory file, the server uses the default buffered path. A failure while filling the snapshot stops startup. Allow memory for the site, gzip variants and the temporary copy of the file being transferred at startup.

The build applies `sendfile.patch` to the pinned Blood checkout in the temporary build directory. To exercise partial transfers on Linux, run `strace -f -e trace=sendfile python3 test-sendfile.py` after building. To use the default path, leave `BLOOD_WEB_SENDFILE` unset.

## Build from source

On Ubuntu 24.04 x86-64, run these commands from a fresh clone.

```sh
sudo apt-get update
sudo apt-get install -y git curl clang-18 build-essential ca-certificates python3
./install-linux.sh .blood
export PATH="$PWD/.blood:$PATH"
./build.sh
./test.sh
./blood-web serve examples/site
```

[HTTP and caching](https://blood.docsalot.dev/http-reference) · [MIT license](LICENSE) · [Powered by DocsAlot](https://docsalot.dev/)
