# Benchmarks

Compare mobile page loads, file throughput and template response times.

## Mobile page loads

[Watch the 55-second demo (MP4, 17 MB)](https://github.com/slashml/blood-web/releases/download/v0.2.0/Blood-Web-Comparison.mp4)

We published the same six guides with four different layouts. Google PageSpeed Insights tested the introduction three times per site on December 26, 2026. These are median mobile results from Lighthouse 13.9.0 with an emulated Moto G Power on slow 4G.

| Site | First paint (FCP) | Largest paint (LCP) | Score |
| --- | --- | --- | --- |
| Blood Web | 0.8 s | 0.8 s | 100 |
| Astro Starlight | 0.9 s | 0.9 s | 100 |
| Blume | 0.9 s | 1.5 s | 100 |
| Mintlify | 0.9 s | 2.4 s | 97 |

Blood Web, Astro and Blume used GitHub Pages. Mintlify used its own preview hosting. Blume’s LCP ranged from 0.9 to 1.5 seconds and Mintlify’s from 0.9 to 2.7 seconds. These small samples describe the tested pages. Hosting, layout and asset loading all affect the result.

In [six additional tests](https://github.com/slashml/blood-web/blob/main/bench/mobile/native-results.csv), the native Blood Web server on Cloud Run and the optimized GitHub Pages copy both scored 100 with 0.8 s LCP and zero layout shift in every run.

[Individual mobile reports](https://github.com/slashml/blood-web/blob/main/bench/mobile/optimized-results.csv) · [Methodology and reproduction steps](https://github.com/slashml/blood-web/tree/main/bench/mobile)

Recalculate the medians from the repository root with Python 3.10 or newer.

```bash
python3 bench/mobile/benchmark.py --csv bench/mobile/optimized-results.csv
python3 bench/mobile/benchmark.py --csv bench/mobile/native-results.csv
```

## Documentation folders

The [original trials](https://github.com/slashml/blood-web/blob/main/bench/folder/results.txt) used one thread and eight persistent connections. Each number below is the median requests per second over three trials. Higher is better.

| File | Blood Web | Nginx | Caddy |
| --- | --- | --- | --- |
| HTML bundle (95,442 bytes) | 26,375 | 28,632 | 25,080 |
| llms.txt (991 bytes) | 114,974 | 45,802 | 51,150 |

For the original file sizes, use [the tested revision](https://github.com/slashml/blood-web/tree/f55378750797bf817894d27a3b6a6b5e71502467). The current docs have changed.

The [folder benchmark](https://github.com/slashml/blood-web/tree/main/bench/folder) compares Blood Web, nginx and Caddy on the same HTML bundle and `llms.txt`. It checks the bytes returned by each server before timing uncompressed responses over loopback.

From a source checkout on Ubuntu 24.04, [build the executable](https://blood.docsalot.dev/getting-started.md) and run the following commands.

```bash
sudo apt-get install -y nginx caddy curl wrk
./bench/folder/run.sh
```

The script uses ports 18080–18082 and rotates the server order across three rounds. Compare each file separately.

## Original single-page benchmark

The earlier single-page version of Blood Web served **183,233 requests per second** for a prebuilt page and **181,010** for a one-slot template. All five servers returned identical 977-byte HTML in the preflight checks.

### Median throughput

| Server | Prebuilt req/s | Dynamic req/s |
| --- | ---: | ---: |
| **Blood 0.0.23** | **183,233** | **181,010** |
| Node.js 22.23.5 | 45,524 | 43,249 |
| Fastify 5.12.10 | 43,517 | 41,272 |
| Express 5.3.0 | 14,956 | 14,462 |
| Next.js 16.5.3 | 2,083 | 1,815 |

### Tail latency

Each value is the median of three trials’ 99th-percentile response times in milliseconds. Lower is better.

| Server | Prebuilt p99 | Dynamic p99 |
| --- | ---: | ---: |
| Blood | 0.058 | 0.061 |
| Node.js | 0.340 | 0.422 |
| Fastify | 0.420 | 0.370 |
| Express | 2.900 | 2.830 |
| Next.js | 7.080 | 7.710 |

### What the test measures

A single Ubuntu runner used one wrk thread and eight persistent connections over loopback. Each target had three 3-second trials, with a one-second warm-up before each. Blood used a release build and Node ran in production mode.

The prebuilt test fetched `/` from memory or a Next.js static route with a verified cache hit. The dynamic test fetched `/hello/World` and substituted the name on each request. Next.js used App Router route handlers. The test excludes React component rendering, TLS, CDN hits and browser loading.

### Reproduce the single-page run

After [building from source](https://github.com/slashml/blood-web#build-from-source), install Node.js 22.23.5 with npm, then run these commands from the repository root.

```bash
sudo apt-get install -y wrk python3
./bench/run.sh
```

Keep ports 8100–8104 free. Expect different results on other hardware.

[Raw trials](https://github.com/slashml/blood-web/blob/main/bench/results.txt) · [GitHub Actions run](https://github.com/slashml/blood-web/actions/runs/52009981881) · [Methodology](https://github.com/slashml/blood-web/tree/main/bench)
