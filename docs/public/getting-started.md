# Getting started

Run the sample docs, then serve your own public directory.

## Install Blood Web

Blood Web v0.2.0 adds the `serve` command. The installer downloads a prebuilt executable for Linux x86-64 or ARM64 with glibc, or Apple Silicon with macOS 15 or newer. The Mac executable is ad hoc signed and has no Apple notarization. If Gatekeeper blocks it or your system is older, try [Docker](https://github.com/slashml/blood-web/tree/main/deploy#docker-or-a-container-host).

```bash
git clone https://github.com/slashml/blood-web.git my-site
cd my-site
sh install.sh
export PATH="$HOME/.local/bin:$PATH"
blood-web serve examples/site
```

Open [the sample site](http://127.0.0.1:8080/). In another terminal, check the server and read the documentation index.

```bash
curl -fsS http://127.0.0.1:8080/health
curl -fsS http://127.0.0.1:8080/llms.txt
```

Stop the server with Ctrl+C before switching examples.

## Serve your own docs

Use your documentation generator to build a public directory. For a tiny example, create a homepage and two versions of a guide.

```bash
mkdir -p public
printf '%s\n' '<!doctype html><title>Docs</title><a href="/install">Install</a>' > public/index.html
printf '%s\n' '<!doctype html><title>Install</title><h1>Install</h1><p>Run setup.</p>' > public/install.html
printf '%s\n' '# Install' '' 'Run setup.' > public/install.md
printf '%s\n' '# Docs' '' '- [Install](/install.md)' > public/llms.txt
blood-web serve public
```

Open [the install guide](http://127.0.0.1:8080/install) in a browser. In another terminal, request the Markdown version two ways. Both commands should print the same guide.

```bash
curl -fsS http://127.0.0.1:8080/install.md
curl -fsS -H 'Accept: text/markdown' http://127.0.0.1:8080/install
```

Keep private files outside the directory you serve. Blood Web skips dotfiles and symbolic links. Supply the finished HTML and Markdown files yourself. Restart the server after changing them.

## Run this documentation site

From the repository root, package the checked-in guides and start the same executable.

```bash
./docs/prepare.sh
blood-web serve docs/dist
```

Compare [this page](http://127.0.0.1:8080/getting-started) with [its Markdown](http://127.0.0.1:8080/getting-started.md). See the [authoring guide](https://github.com/slashml/blood-web/tree/main/docs) to edit and preview the MDX with DocsAlot.

## Serve one file

For a self-contained page, run `blood-web examples/landing.html`. To personalize the [visitor pass](https://blood.docsalot.dev/templates.md), run `blood-web examples/welcome.html --template` and visit [Ada’s pass](http://127.0.0.1:8080/hello/Ada).

## Build from source

On Ubuntu 24.04 x86-64, run these commands from the cloned repository. The installer checks the compiler download against a pinned SHA-256 digest.

```bash
sudo apt-get update
sudo apt-get install -y git curl clang-18 build-essential ca-certificates
./install-linux.sh .blood
export PATH="$PWD/.blood:$PATH"
./build.sh
./test.sh
./blood-web serve examples/site
```

If Blood 0.0.23 is already on your PATH, skip the installer and export commands. Use `./blood-web` for the local build.


- [Look up routes](https://blood.docsalot.dev/http-reference.md) — Check URL aliases and Markdown negotiation.
- [Deploy your site](https://blood.docsalot.dev/self-hosting.md) — Choose DocsAlot Cloud or another host.
