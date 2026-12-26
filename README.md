<a href="https://blood.docsalot.dev/">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/blood-dark.png">
  <img alt="Blood Web" src="assets/blood-light.png" width="264">
</picture>
</a>

# Blood Web

Blood Web is a small, experimental web server written in [Blood](https://github.com/anomalyco/blood). Serve a landing page from memory or turn one template into a personal welcome page for each visitor.

[Docs](https://blood.docsalot.dev/) · [Examples](examples/) · [Deploy](#deploy) · [Releases](https://github.com/slashml/blood-web/releases) · [Benchmarks](#performance)

## Quick start

Run the [visitor pass example](examples/welcome.html) without a compiler.

```sh
git clone https://github.com/slashml/blood-web.git my-site
cd my-site
sh install.sh
export PATH="$HOME/.local/bin:$PATH"
blood-web examples/welcome.html --template
```

Open [Ada’s pass](http://127.0.0.1:8080/hello/Ada), then [Grace’s](http://127.0.0.1:8080/hello/Grace). Blood Web fills every `{{name}}` in the HTML from the URL. The [home page](http://127.0.0.1:8080/) uses `World`.

The [installer](install.sh) checks the download and installs to `~/.local/bin`. It supports Linux x64 and ARM64 with glibc, and Apple Silicon on macOS 15+. The Mac build is ad hoc signed and unnotarized. If Gatekeeper blocks it, [run with Docker](deploy/README.md#docker-or-a-container-host).

## What can I serve?

| Use case | How to run it |
| --- | --- |
| [Static landing page](examples/landing.html) | `blood-web examples/landing.html` |
| [Your own page](https://blood.docsalot.dev/getting-started) | Save it as `index.html` and run `blood-web`. |
| [Personalized HTML](https://blood.docsalot.dev/templates) | Run `blood-web page.html --template` and visit `/hello/Ada`. |
| [Documentation site](docs/README.md#run-the-blood-server) | Build the separate docs server for guide URLs, Markdown and `llms.txt`. |

**The v0.1.0 CLI loads one HTML file per process.** It has fixed routes and one template variable. Inline local CSS, scripts and images. It won’t serve a directory or discover routes from files. Stop with Ctrl+C and restart after edits.

Need more routes? [Our docs server](docs/main.blood) shows how to define them in Blood. It serves [six guides](https://blood.docsalot.dev/), [Markdown](https://blood.docsalot.dev/getting-started.md) and [an index for agents](https://blood.docsalot.dev/llms.txt) from a fixed set of files.

## Deploy

[**DocsAlot Cloud**](deploy/README.md#docsalot-cloud) hosts our docs. [Request native Blood Web hosting](mailto:faizank@docsalot.dev?subject=Blood%20Web%20hosting) with your public repo and preferred domain. For self-service docs publishing, start with the [DocsAlot MDX example](examples/docs/).

Prefer your own cloud? Run the server on [Cloudflare Containers](deploy/README.md#cloudflare-containers), [Docker or Cloud Run](deploy/README.md#docker-or-a-container-host). [Vercel](deploy/README.md#vercel) can publish static HTML or forward requests to a running Blood Web server.

## Performance

In a local test with identical responses, our docs server handled **2.73× as many requests per second** as Node HTTP for the 922-byte `llms.txt`. Node led on the 85 KB HTML page, serving 20,715 requests/s to Blood Web’s 19,557.

![Throughput for the same llms.txt file on Blood Web and Node HTTP](assets/benchmarks/blood-llms-benchmark.svg)

[Docs benchmark and raw data](docs/README.md#real-docs-benchmark) · [Compare Node, Fastify, Express and Next.js](https://blood.docsalot.dev/benchmarks) · [Reproduce the tests](bench/)

### Mobile page loads

Two US mobile Lighthouse runs on December 26, 2026 scored our docs **87/100** with a **1.3 s** Largest Contentful Paint. Each site served different content on its own infrastructure. These results compare individual pages.

![Mobile page loads for Blood Web, Mintlify, Astro Starlight, Blume and GitBook](assets/benchmarks/mobile-performance.svg)

[Starlight and Blume report](https://lighthouse-metrics.com/lighthouse/compare/9115f108-3b29-4896-ac8d-de4e1a050580) · [Screenshot](assets/benchmarks/starlight-blume.jpg) · [GitBook and Mintlify report](https://lighthouse-metrics.com/lighthouse/compare/a28e906d-8e56-4b06-8b72-5e8d7d0d40eb) · [Screenshot](assets/benchmarks/gitbook-mintlify.jpg)

## Build from source

On Ubuntu 24.04 x86-64, run these commands from a fresh clone.

```sh
sudo apt-get update
sudo apt-get install -y git curl clang-18 build-essential ca-certificates
./install-linux.sh .blood
export PATH="$PWD/.blood:$PATH"
./build.sh
./test.sh
./blood-web index.html
```

[HTTP and caching](https://blood.docsalot.dev/http-reference) · [MIT license](LICENSE) · [Powered by DocsAlot](https://docsalot.dev/)
