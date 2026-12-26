# Serving Blood HTML’s own docs

We started with a 977-byte HTML page. Blood served 183,233 requests per second in that test. Then we tried serving the documentation for the server itself.

The first surprise came before we could run a benchmark. The compiler required a newer macOS release than our laptop had. We moved the experiment to a Linux shell and turned the DocsAlot guides into one file with a font, highlighted examples, search, and navigation. By the time we added the diagrams and footer, the page weighed 85,308 bytes.

That changed the result. Node served slightly more copies of the full site per second. Blood had its largest advantage when a client asked for just one guide or the list of available documents. So we gave readers and tools a choice.

## Read the docs

- [Browser](https://blood.docsalot.dev/) — one HTML file, six sections. Search and navigation run in the browser.
- [Markdown](https://blood.docsalot.dev/getting-started.md) — add `.md` to a page URL or send exactly `Accept: text/markdown`. The root returns the introduction for that header.
- [llms.txt](https://blood.docsalot.dev/llms.txt) — the list of Markdown pages with short descriptions.
- [llms-full.txt](https://blood.docsalot.dev/llms-full.txt) — all six pages in one request.
- [Sitemap](https://blood.docsalot.dev/sitemap.xml) and [robots.txt](https://blood.docsalot.dev/robots.txt) — crawler discovery.

The [site server](main.blood) loads a fixed set of public files at startup. It never maps arbitrary paths to disk. The original [single-file server](../main.blood) remains independent. The checked-in HTML is a compiled snapshot. The Markdown exporter takes a DocsAlot source directory with layout.json and the five project MDX files. Run `python3 export.py /path/to/draft` from this directory to regenerate the text formats.

## Real docs benchmark

| Response | Bytes | Blood req/s | Node req/s | Blood p99 | Node p99 |
| --- | ---: | ---: | ---: | ---: | ---: |
| HTML bundle | 85,308 | 19,557 | 20,715 | 0.860 ms | 0.970 ms |
| Getting started Markdown | 1,744 | 80,038 | 29,703 | 0.239 ms | 0.697 ms |
| llms.txt | 922 | 77,405 | 28,396 | 0.313 ms | 0.720 ms |

One four-CPU Google Cloud Shell machine ran Blood 0.0.23 in release mode, [Node HTTP](baseline.cjs) 26.15.0 and wrk. Both servers kept prebuilt responses in memory. Before timing, the script compared every response body with the same file on disk. Each column reports the median of three trials, with a one-second warm-up before each three-second run, one thread and eight persistent connections. The order reversed for the second round.

These short loopback tests exclude the CDN, TLS, browser loading and compilation. The Node baseline only implements the three measured paths. The results vary across runs, especially for llms.txt. They do not establish a general language speedup or predict production capacity.

[Raw trials](trials.txt) · [Benchmark script](bench.sh)

## Reproduce on Ubuntu 24.04 x86-64

Install the [build prerequisites](../README.md#quick-start) and Node.js. From the repository root, install Blood once if needed.

```sh
./install-linux.sh .blood
export PATH="$PWD/.blood:$PATH"
sudo apt-get install -y wrk
cd site
./build.sh
./bench.sh
```

Leave ports 8096 and 8097 free. To serve the site locally, run `./blood-site` from this directory and open http://127.0.0.1:8080/. Run `./check.sh http://127.0.0.1:8080` in another terminal from the same directory.

The container sets `CONTAINER=1` to listen on all interfaces. Cloud Run runs the executable as a non-root user. Cloud Run handles HTTPS for the dedicated hostname. Successful public files send a 60-second cache lifetime and Vary: Accept. The health endpoint is separate.
