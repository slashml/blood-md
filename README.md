# blood-md

A small, self-hosted documentation server written in [Blood](https://github.com/anomalyco/blood). It renders one Markdown file at startup and serves HTML and the original Markdown from memory. Each request skips disk reads and Markdown parsing.

Open a page in your browser or give a tool the same URL with `Accept: text/markdown`. Both formats come from the same snapshot. No database, JavaScript runtime or client-side rendering required.

## Quick start

On Ubuntu 24.04 x86-64, install the build tools if needed.

```sh
sudo apt-get update
sudo apt-get install -y git curl clang-18 build-essential ca-certificates
```

Clone the repository and build the server. The installer verifies the Linux x86-64 compiler archive against a pinned SHA-256 digest and extracts it into a new local directory. If [Blood 0.0.23](https://github.com/anomalyco/blood/releases/tag/v0.0.23) is already on your PATH, skip the installer and PATH lines. The upstream Apple Silicon compiler requires macOS 15 or newer.

```sh
git clone https://github.com/slashml/blood-md.git
cd blood-md
./install-linux.sh .blood
export PATH="$PWD/.blood:$PATH"
./build.sh
./blood-md README.md
```

Open [the preview](http://127.0.0.1:8080/) and select **Raw Markdown** to get the original text. Press Ctrl+C to stop. The build fetches a pinned Blood source revision for its libraries in a temporary directory. You can copy the resulting executable to another directory on the same system.

## Serve your own file

```sh
./blood-md "my notes.md"
```

With no arguments, blood-md reads README.md from the current directory. To make the root URL return Markdown by default, pass the file followed by `--raw`. Use a different port if the previous socket is still busy.

```sh
PORT=9090 ./blood-md README.md --raw
```

| GET | Response |
| --- | --- |
| `/` | HTML by default, Markdown with `--raw` or the exact header `Accept: text/markdown` |
| `/index.html` | HTML in either mode |
| `/index.md` | Original UTF-8 Markdown in either mode |
| `/health` | Plain text `ok` |

Try these in another terminal with the default port.

```sh
curl -fsS -H 'Accept: text/markdown' http://127.0.0.1:8080/
curl -fsS http://127.0.0.1:8080/index.md
```

The root response varies by Accept. Use an explicit path for clients that send lists or quality weights. Browsers may download Markdown.

## Run on your own server

Build on the Linux host, then run `PORT=9090 ./blood-md /path/to/guide.md` there. To read it privately from your laptop, keep that process running and open a tunnel in a local terminal. Replace `user@host` with your SSH destination.

```sh
ssh -N -L 9090:127.0.0.1:9090 user@host
```

Open [the forwarded page](http://127.0.0.1:9090/). Stop the tunnel with Ctrl+C.

## Scope

The server reads one UTF-8 file and renders it once at startup. Restart to pick up edits. Routes never select files from disk. Sibling documents and local images are outside the served paths. Remote image references may still load in the browser.

This experimental local preview binds to 127.0.0.1. Use trusted documents. Anyone who can reach the server can retrieve the full source. There is no authentication or TLS. Avoid exposing it to the public internet.

## Development

Run `./test.sh` after building. The smoke test needs curl, grep and cmp. It uses temporary files and two loopback ports. If you change the handler, rebuild before testing.

The server is in `main.blood`. The build copies `workspace.txt` to the temporary workspace as `workspace.blood` and checks the dependency commit before compiling.

## License

MIT. See LICENSE.
