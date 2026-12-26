# Reproduce the HTML benchmark

Build the release executable using the [source build instructions](../README.md#build-from-source) and leave port 8100 through 8104 available. Run from the repository root on Linux with Node 22.13+ or 24, npm, Python 3 and wrk.

```sh
sudo apt-get install -y wrk
./bench/run.sh
```

The script installs locked npm dependencies locally, copies the template, builds Next.js, starts the servers on loopback and shuts them down when finished. The manual Test workflow runs the benchmark on an Ubuntu runner.

## Workloads

- **Cached HTML** requests `/`. Blood, Node, Express and Fastify build the page once at startup. Next.js uses an App Router GET handler with `force-static` and a prebuilt response.
- **Dynamic HTML** requests `/hello/World`. Every server checks the path parameter and joins the pre-split template on every request. Next.js uses `force-dynamic`. An additional `/hello/Ada` check catches a hardcoded result.

Each timed URL must return HTTP 200, HTML and identical bytes in the preflight. The client logs content cache headers. A socket error or unexpected HTTP error count stops the benchmark. The fixture is deliberately small so request handling costs are visible.

## Method

The load generator uses `wrk -t1 -c8 -d3s --latency` after a one-second warm-up before every trial. It runs one target at a time in rotating order for three trials. The two reported values are the median requests per second and the median of the three trial p99 latencies in milliseconds. The latter is not a pooled percentile.

Blood is compiled with `--release`. The JS processes use `NODE_ENV=production`. Next.js runs `next build --webpack` and `next start`, serving HTML through route handlers. Express, Fastify and the built-in HTTP server share a Node process with separate ports. The benchmark uses one process per target without cluster scaling, and the load generator shares the host. Framework response headers can differ. No compression is requested.

The comparison covers origin HTTP throughput with persistent connections. It excludes React component rendering, hydration, asset loading, browser and CDN cache hits, TLS and internet transit. A shared runner and short trials can produce considerable variance. Repeat on your hardware with representative pages before making capacity decisions.
