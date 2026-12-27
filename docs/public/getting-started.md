# Getting started

Run the sample docs, then serve your own public directory.

## Install Blood Web

Install Git, curl and tar before you start. The installer downloads a prebuilt executable for Linux x86-64 or ARM64 with glibc, or Apple Silicon with macOS 15 or newer. The Mac executable is ad hoc signed and has no Apple notarization. If Gatekeeper blocks it or your system is older, try [Docker](https://github.com/slashml/blood-web/tree/main/deploy#docker-or-a-container-host).

```bash
git clone https://github.com/slashml/blood-web.git my-site
cd my-site
sh install.sh
export PATH="$HOME/.local/bin:$PATH"
blood-web serve examples/site
```

The installer verifies the download and writes to `~/.local/bin`. If you already have a binary there, use `BLOOD_WEB_INSTALL_DIR="$PWD/bin" sh install.sh` and run `./bin/blood-web` instead.

Open [the sample site](http://127.0.0.1:8080/) and follow [Shortcuts](http://127.0.0.1:8080/shortcuts). In a second terminal, request the same guide as Markdown. Look for the heading `# URL shortcuts`. The health check returns `ok`.

```bash
curl -fsS -H 'Accept: text/markdown' http://127.0.0.1:8080/shortcuts
curl -fsS http://127.0.0.1:8080/health
curl -fsS http://127.0.0.1:8080/llms.txt
```

Stop the server with Ctrl+C before switching examples.

## Serve your own docs

Run these commands from the repository root. If your generator already created `dist`, skip the copy. In a fresh clone, use the sample files.

```bash
cp -R examples/site ./dist
```

```bash
PORT=8081 blood-web serve ./dist
```

Open [the built site](http://127.0.0.1:8081/) or [the nested guide](http://127.0.0.1:8081/guide/). Stop the server with Ctrl+C.

## Create a guide from scratch

For a tiny standalone example, create a homepage and two versions of a guide in a new directory.

```bash
mkdir public && (
printf '%s\n' '<!doctype html><title>Docs</title><a href="/install">Install</a>' > public/index.html
printf '%s\n' '<!doctype html><title>Install</title><h1>Install</h1><p>Run setup.</p>' > public/install.html
printf '%s\n' '# Install' '' 'Run setup.' > public/install.md
printf '%s\n' '# Docs' '' '- [Install](/install.md)' > public/llms.txt
PORT=8083 blood-web serve public
)
```

Open [the install guide](http://127.0.0.1:8083/install) in a browser. In another terminal, request the Markdown version two ways. Both commands should print the same guide.

```bash
curl -fsS http://127.0.0.1:8083/install.md
curl -fsS -H 'Accept: text/markdown' http://127.0.0.1:8083/install
```

Keep private files outside the directory you serve. Blood Web skips dotfiles and symbolic links. Supply the finished HTML and Markdown files yourself. Restart the server after changing them.

## Run this documentation site

Use Python 3.10 or newer. From the repository root, package the six guides and start Blood Web. Each guide has its own HTML and Markdown file. The pages share a font, styles and JavaScript. Search loads its index when you open it.

```bash
./docs/prepare.sh
PORT=8082 blood-web serve docs/dist
```

Compare [this page](http://127.0.0.1:8082/getting-started) with [its Markdown](http://127.0.0.1:8082/getting-started.md). See the [authoring guide](https://github.com/slashml/blood-web/tree/main/docs) to edit and preview the MDX with DocsAlot.

## Serve one file

For a self-contained page, run `PORT=8084 blood-web examples/landing.html` and open [the landing page](http://127.0.0.1:8084/). To personalize the [visitor pass](https://blood.docsalot.dev/templates.md), run `PORT=9090 blood-web examples/welcome.html --template` and visit [Ada’s pass](http://127.0.0.1:9090/hello/Ada).

## Build from source

On Ubuntu 24.04 x86-64, run these commands from the cloned repository. The installer checks the compiler download against a pinned SHA-256 digest.

```bash
sudo apt-get update
sudo apt-get install -y git curl clang-18 build-essential ca-certificates python3
./install-linux.sh .blood
export PATH="$PWD/.blood:$PATH"
./build.sh
./test.sh
./blood-web serve examples/site
```

If Blood 0.0.23 is already on your PATH, skip the installer and export commands. Use `./blood-web` for the local build.


- [Look up routes](https://blood.docsalot.dev/http-reference.md) — Check URL aliases and Markdown negotiation.
- [Deploy your site](https://blood.docsalot.dev/self-hosting.md) — Choose DocsAlot Cloud or another host.
