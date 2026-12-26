# HTTP and caching

Look up routes, startup options, and the lifetime of a cached page.

## Command line

```text
blood-html [FILE] [--template]
```

The default input is `index.html` in the working directory. Set `PORT` to a number from 1 through 65535. The default is 8080. Use `./blood-html --help` to print the usage line.

## GET routes

| Path | Static mode | Template mode |
| --- | --- | --- |
| `/` | Original HTML | Prebuilt greeting for World |
| `/index.html` | Same as root | Same as root |
| `/hello/Ada` | 404 | Greeting for Ada |
| `/health` | Plain text `ok` | Plain text `ok` |

Unknown paths return 404. A request path never selects a file from your disk.

## Two layers of caching

**Server memory.** The process reads the file once. In template mode it also prebuilds the default page. Restart to load changes.

**HTTP cache.** Successful root and index responses send `Cache-Control: public, max-age=60`. A browser or shared cache may reuse that response for a minute after fetching it. Personalized greeting responses send `Cache-Control: no-store`.

Inspect both headers with template mode running on port 9090.

```bash
curl -sS -D - -o /dev/null http://127.0.0.1:9090/
curl -sS -D - -o /dev/null http://127.0.0.1:9090/hello/Ada
```

The [performance tests](https://blood.docsalot.dev/benchmarks.md) send every request to the origin, including requests for prebuilt HTML.
