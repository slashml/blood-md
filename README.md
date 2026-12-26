<a href="https://blood.docsalot.dev/">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/blood-dark.png">
  <img alt="Blood HTML" src="assets/blood-light.png" width="264">
</picture>
</a>

# Blood Web

Blood Web (`blood-web`) is an experimental HTTP server written in [Blood](https://github.com/anomalyco/blood). Give it one HTML file. It reads the file at startup and serves it from memory. The only runtime requirements are the executable and your page.

[Documentation](https://blood.docsalot.dev/) · [Quick start](#quick-start) · [Deploy](#deploy) · [Template mode](#template-mode) · [Self-hosting](#self-hosting) · [HTTP and caching](#http-and-caching) · [Benchmarks](#performance)

## Deploy

| Target | What runs | Start here |
| --- | --- | --- |
| Cloudflare Containers | Native Blood server behind a Worker | [Deploy on Cloudflare](deploy/README.md#cloudflare-containers) |
| Docker or Cloud Run | Native Blood server with static or template mode | [Run the container](deploy/README.md#docker-or-a-container-host) |
| Vercel | Static HTML, or forward requests to your own Blood server | [Static deploy](https://vercel.com/new/clone?repository-url=https%3A%2F%2Fgithub.com%2Fslashml%2Fblood-web) · [Connect a live origin](deploy/README.md#use-vercel-with-a-live-blood-origin) |

Replace `index.html` with your page before deploying your fork. The container includes the compiler only during the build. The local executable retains the name `blood-html`.

## Quick start

On **Ubuntu 24.04 x86-64**, install the build tools.

```sh
sudo apt-get update
sudo apt-get install -y git curl clang-18 build-essential ca-certificates
```

Clone the repository, build the release executable and run the smoke tests.

```sh
git clone https://github.com/slashml/blood-web.git
cd blood-web
./install-linux.sh .blood
export PATH="$PWD/.blood:$PATH"
./build.sh
./test.sh
```

The [installer](install-linux.sh) verifies the SHA-256 digest of the [Blood 0.0.23](https://github.com/anomalyco/blood/releases/tag/v0.0.23) archive. If that version is already on your PATH, skip the installer and export commands. The [build script](build.sh) fetches the matching libraries at a pinned revision.

When you see `Both modes passed.`, start the [sample page](index.html).

```sh
./blood-html index.html
```

Open [127.0.0.1:8080](http://127.0.0.1:8080/) or verify the response from a second terminal in the same directory.

```sh
curl -fsS http://127.0.0.1:8080/health
curl -fsS http://127.0.0.1:8080/ | cmp - index.html
```

The health check prints `ok`. A successful byte comparison prints nothing. Press Ctrl+C in the server terminal to stop it.

### Serve your own page

```sh
printf '%s\n' '<!doctype html><title>My page</title><h1>Hello, Blood</h1>' > my-page.html
PORT=9090 ./blood-html my-page.html
```

Visit [port 9090](http://127.0.0.1:9090/). Inline styles, scripts and images in your page. Blood HTML serves a single document and has no directory or asset routes. Restart after editing the file.

## Documentation

[DocsAlot](https://docsalot.dev/) hosts [blood.docsalot.dev](https://blood.docsalot.dev/) on its infrastructure using **Blood**. The [`docs/`](docs/) folder contains the MDX guides, Markdown exports, and Blood server that serves them. The browser downloads one HTML file and handles search and navigation locally.

To publish your own docs, install the [DocsAlot CLI](https://docs.docsalot.dev/cli/index) and its coding agent integration.

```sh
npm install -g docsalot-cli
docsalot skills install
```

Try this prompt with your coding agent.

> Use the DocsAlot CLI to create documentation for this project. Run a local preview, show me the result, then publish it to a new DocsAlot site after I approve.

DocsAlot supports experimental Blood hosting for this project. Ask DocsAlot about enabling it for your site. [Preview this repository locally](docs/README.md#preview-with-the-docsalot-cli).

For agents and command-line readers, the site also serves [llms.txt](https://blood.docsalot.dev/llms.txt), [the full guide](https://blood.docsalot.dev/llms-full.txt), and [individual Markdown pages](https://blood.docsalot.dev/getting-started.md).

```sh
curl -fsS https://blood.docsalot.dev/llms.txt
curl -fsS -H 'Accept: text/markdown' https://blood.docsalot.dev/getting-started
```

## Template mode

The [example template](hello.html) contains `<h1>Hello, {{name}}.</h1>`. Start it with the template flag.

```sh
PORT=9090 ./blood-html hello.html --template
```

Open [Hello, Ada](http://127.0.0.1:9090/hello/Ada) or change the last path segment to `Grace`. At startup the server splits the HTML at every `{{name}}` marker and prebuilds the default greeting for `World`. Each named request substitutes the same value at every marker.

Use the marker only in HTML text. Names accept 1–64 ASCII letters, digits, hyphens or underscores. An invalid name such as `bad.name` returns HTTP 400. Static mode leaves markers untouched.

## Self-hosting

By default the standalone server listens on `127.0.0.1` and has no built-in authentication or TLS. Use public content only. To preview a page privately on a remote Linux host, run this on the host.

```sh
PORT=9090 ./blood-html index.html
```

On your laptop, replace `user@host` with your SSH destination and keep this tunnel open.

```sh
ssh -N -L 9090:127.0.0.1:9090 user@host
```

Visit [the forwarded page](http://127.0.0.1:9090/). If the local port is busy, change the first `9090` in the SSH command and use that port in your browser.

## HTTP and caching

```text
blood-html [FILE] [--template]
```

The file defaults to `index.html` in the working directory. `PORT` defaults to `8080` and accepts values from 1 to 65535.

| GET path | Static mode | Template mode | Cache-Control on success |
| --- | --- | --- | --- |
| `/`, `/index.html` | Original file | Prebuilt page for World | `public, max-age=60` |
| `/hello/Ada` | 404 | Rendered for Ada | `no-store` |
| `/health` | Plain text `ok` | Plain text `ok` | Unset |

Unknown paths return 404. The request path never selects a file on disk.

**Why am I seeing an old page?** Restarting the process updates the copy in server memory. Browsers and shared caches can reuse an earlier response for up to a minute. Inspect the headers with template mode running on port 9090.

```sh
curl -sS -D - -o /dev/null http://127.0.0.1:9090/
curl -sS -D - -o /dev/null http://127.0.0.1:9090/hello/Ada
```

## Performance

### What happened when we served our own docs?

On the full 85,308-byte site, Blood served **19,557 requests/s** versus **20,715** for Node HTTP. On the 1,744-byte Getting Started Markdown file, Blood served **80,038** versus **29,703**. For the 922-byte `llms.txt` index it served **77,405** versus **28,396**.

These are medians from three short loopback trials on one Google Cloud Shell machine. We verified identical bodies before timing. [Read the story, setup and p99 latencies](docs/README.md) · [Raw trials](docs/trials.txt)

![Blood handled 2.73 times as many requests per second as Node HTTP for the same 922-byte llms.txt file](assets/benchmarks/blood-llms-benchmark.jpg)

### Mobile page loads

On December 26, 2026, Lighthouse Metrics tested our Cloud Run URL twice from the US. Blood HTML scored **87/100** in both runs, with a **1.3 s Largest Contentful Paint**. Each project served its own documentation, so differences in content, assets and hosting all affect the results.

![Mobile LCP and Lighthouse scores for Blood HTML (1.3 s, 87), Mintlify (1.3 s, 71), Astro Starlight (1.7 s, 99), Blume (2.3 s, 89) and GitBook (5.2 s, 48)](assets/benchmarks/mobile-performance.svg)

Mintlify reached LCP 19 ms earlier than Blood HTML in their comparison. Both round to 1.3 seconds.

| Comparison | Lighthouse Metrics | Original screenshot |
| --- | --- | --- |
| Blood HTML, Starlight and Blume | [Open report](https://lighthouse-metrics.com/lighthouse/compare/9115f108-3b29-4896-ac8d-de4e1a050580) | [View full size](assets/benchmarks/starlight-blume.jpg) |
| Blood HTML, GitBook and Mintlify | [Open report](https://lighthouse-metrics.com/lighthouse/compare/a28e906d-8e56-4b06-8b72-5e8d7d0d40eb) | [View full size](assets/benchmarks/gitbook-mintlify.jpg) |

### Small HTML fixture

The following comparison ran on a different host with a much smaller response. Compare servers within each test.


Blood served **183,233 requests/s** for prebuilt HTML and **181,010 requests/s** for a one-slot template in a [Linux benchmark](https://github.com/slashml/blood-web/actions/runs/52009981881). Every server returned the same 977-byte HTML document. These numbers measure origin throughput on loopback. They do not predict browser page-load time.

| Server | Cached req/s | Cached p99 (ms) | Dynamic req/s | Dynamic p99 (ms) |
| --- | ---: | ---: | ---: | ---: |
| Blood 0.0.23 | 183,233 | 0.058 | 181,010 | 0.061 |
| Node.js 22.23.5 HTTP | 45,524 | 0.340 | 43,249 | 0.422 |
| Fastify 5.12.10 | 43,517 | 0.420 | 41,272 | 0.370 |
| Express 5.3.0 | 14,956 | 2.900 | 14,462 | 2.830 |
| Next.js 16.5.3 | 2,083 | 7.080 | 1,815 | 7.710 |

On this small cached response, Blood handled **4.0×** the throughput of Node HTTP, **4.2×** Fastify, **12.25×** Express and **88×** Next.js. The small difference between Blood's two workloads suggests that substituting one short name cost little here. Larger pages and more complex rendering need separate measurements.

- **Cached** uses prebuilt HTML in memory or a Next.js static route with a verified cache hit. Every request still reaches the server.
- **Dynamic** validates a name and inserts it into HTML on every request. Next.js uses a dynamic App Router route handler. No React component tree is rendered.
- **Setup** uses a Blood release build and production Node processes, including `next build` and `next start`. One Ubuntu 24.04 GitHub runner, four logical CPUs, one wrk thread, eight connections. Each number is the median of three 3-second runs with a warm-up before each. No CDN or TLS.

[Reproduce the benchmark](bench/README.md) · [View all 30 trials](bench/results.txt) · [Tested revision](https://github.com/slashml/blood-web/tree/44ee4a7adb6fecff0f3514dadab1ffbfcb404ece)

These short trials measure origin throughput. Test with your own pages before making capacity decisions.

## Earlier Markdown version

The [original Markdown server](https://github.com/slashml/blood-web/tree/ce520918635b70f50f8e21316f9751260ca270cd) remains available with its own build instructions.

## License

MIT. See [LICENSE](LICENSE).

---

Powered by [DocsAlot](https://docsalot.dev/)
