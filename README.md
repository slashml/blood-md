# blood-html

A small, self-hosted HTML server written in [Blood](https://github.com/anomalyco/blood). Point it at an HTML file and it serves that file from memory. Use the optional template mode to insert a name for each request.

[Quick start](#quick-start) · [Performance](#performance) · [Benchmark instructions](bench/README.md)

## Quick start

On Ubuntu 24.04 x86-64, install the build tools if needed.

```sh
sudo apt-get update
sudo apt-get install -y git curl clang-18 build-essential ca-certificates
```

```sh
git clone https://github.com/slashml/blood-md.git
cd blood-md
./install-linux.sh .blood
export PATH="$PWD/.blood:$PATH"
./build.sh
./test.sh
./blood-html index.html
```

Open [localhost on port 8080](http://127.0.0.1:8080/). Press Ctrl+C to stop. The server defaults to `index.html` in the working directory. Replace that file with your own self-contained page and restart to pick up changes.

The installer checks the Linux x86-64 compiler archive against a pinned SHA-256 digest. If [Blood 0.0.23](https://github.com/anomalyco/blood/releases/tag/v0.0.23) is already on your PATH, skip the installer and PATH lines. The build fetches the matching libraries at a fixed commit. Only the built executable and your page are needed at runtime on a compatible host.

## Template mode

```sh
PORT=9090 ./blood-html hello.html --template
```

Open [Hello, Ada](http://127.0.0.1:9090/hello/Ada). The sample uses `<h1>Hello, {{name}}.</h1>`. Use the placeholder only in HTML text. Names accept 1–64 ASCII letters, digits, hyphens or underscores. This is simple text substitution with no expression evaluation.

| GET | Static mode | Template mode | Cache policy |
| --- | --- | --- | --- |
| `/`, `/index.html` | Original file | Prebuilt with `World` | Public, 60 seconds |
| `/hello/Ada` | 404 | Rendered with `Ada` | Dynamic response uses no-store |
| `/health` | ok | ok | No explicit policy |

The server keeps one page in memory. The 60-second lifetime applies to downstream caches. Restarting reloads the origin, and an existing browser cache may still serve an older copy until it expires. Use public content only. The server does not serve directories, linked CSS, scripts or local images.

## Performance

Blood served **183,233 requests/s** for prebuilt HTML and **181,010 requests/s** for a one-slot template in a [Linux benchmark](https://github.com/slashml/blood-md/actions/runs/52009981881). Every server returned the same 977-byte HTML document. These numbers measure origin throughput on loopback. They do not predict browser page-load time.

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

[Reproduce the benchmark](bench/README.md) · [View all 30 trials](bench/results.txt) · [Tested revision](https://github.com/slashml/blood-md/tree/44ee4a7adb6fecff0f3514dadab1ffbfcb404ece)

## Self-hosting

Build on a compatible Linux host and run `PORT=9090 ./blood-html /path/to/index.html`. The listener binds to loopback. For a private preview, forward the port from your laptop with `ssh -N -L 9090:127.0.0.1:9090 user@host` and open [the forwarded page](http://127.0.0.1:9090/).

Blood is experimental. This server has no authentication or TLS. Keep it on loopback. Benchmarking production builds does not establish readiness for public traffic.

## Earlier Markdown version

The GitHub repository keeps its original name. The [original Markdown server](https://github.com/slashml/blood-md/tree/ce520918635b70f50f8e21316f9751260ca270cd) remains available with its own build instructions.

## License

MIT. See [LICENSE](LICENSE).
