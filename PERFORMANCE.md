# Blood Web performance and tuning

[Back to the quick start](README.md#quick-start)

## Linux workers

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
