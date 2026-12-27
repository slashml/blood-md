# HTTP and caching

Map URLs to files, request Markdown, and check response headers.

## Command line

```text
blood-web serve DIR
blood-web [FILE] [--template]
```

Run `blood-web serve public` to expose files under `public/`. For a single page, pass the file path directly. With no arguments, Blood Web reads `index.html` in the working directory. Use `blood-web --help` for the available commands.

The default address is `127.0.0.1:8080`. Set `PORT` to a number from 1 through 65535. Set `BLOOD_WEB_PUBLIC=1` only when the server should listen on all interfaces.

## Directory routes

These examples use `public/` as the document root. Exact filenames take priority over clean HTML paths, then directory aliases. Put only files intended for public access in that directory. Dotfiles and symbolic links are excluded.

| File | GET paths |
| --- | --- |
| `index.html` | `/` and `/index.html` |
| `install.html` | `/install` and `/install.html` |
| `guide/index.html` | `/guide`, `/guide/` and `/guide/index.html` |
| `install.md` | `/install.md` |
| `llms.txt` | `/llms.txt` |
| `assets/site.css` | `/assets/site.css` |
| `assets/site.js` | `/assets/site.js` |
| `images/logo.png` | `/images/logo.png` |

Use root-relative paths such as `/assets/site.css` so assets load from both `/guide` and `/guide/`. The server reserves `/health` for a plain text `ok` response. Missing routes return HTTP 404. Add `404.html` at the document root to supply a custom error page.

## Markdown negotiation

For the following commands, start the [standalone guide](https://blood.docsalot.dev/getting-started.md) on port 8083. Store `install.html` and `install.md` side by side. By default, `/install` returns HTML. An exact `Accept: text/markdown` header selects the Markdown sibling. Clients that send a list of media types can fetch the explicit `.md` URL instead.

```bash
curl -i http://127.0.0.1:8083/install
curl -i -H 'Accept: text/markdown' http://127.0.0.1:8083/install
curl -i http://127.0.0.1:8083/install.md
```

When placing a cache in front of Blood Web, keep HTML and Markdown responses separate. Test the same path with each header after warming the cache.

## Gzip compression

Blood Web prepares gzip at startup for text, JSON, SVG and XML files of at least 1 KiB when compression saves space. The raw file stays available to clients that request identity encoding.

Clients that accept gzip can receive the compressed representation. With the sample site running on port 8080, run this command and look for `Content-Encoding: gzip`.

```bash
curl -sS -D - -o /dev/null -H 'Accept-Encoding: gzip' http://127.0.0.1:8080/
```

## Single-file routes

In single-file mode, `/` and `/index.html` serve the chosen page. With [template mode](https://blood.docsalot.dev/templates.md), the default name is **World** and `/hello/Ada` inserts **Ada**. The `/health` check works in both modes.

## Caching

Restart the process after replacing content. Successful directory responses and single-file root and index responses send `Cache-Control: public, max-age=60`. Personalized greetings send `Cache-Control: no-store`. Inspect the headers with the welcome template running on port 9090.

```bash
curl -sS -D - -o /dev/null http://127.0.0.1:9090/
curl -sS -D - -o /dev/null http://127.0.0.1:9090/hello/Ada
```

The [performance tests](https://blood.docsalot.dev/benchmarks.md) send every request to the origin, including requests for prebuilt HTML.
