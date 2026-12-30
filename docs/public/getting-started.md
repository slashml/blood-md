# Getting started

Serve a built site or try the sample docs.

## Run with npm

From a project containing a public `dist/` directory, run the following command.

```bash
npx --yes @docsalot/blood-web serve ./dist
```

Open [localhost:8080](http://127.0.0.1:8080/). Use Ctrl+C to stop the server. To keep the command available across projects, install it once.

```bash
npm install -g @docsalot/blood-web
blood-web serve ./dist
```

The first run uses curl and tar to download the native binary, verify its SHA-256 checksum and cache it locally. Supported systems are Linux x64 or ARM64 with glibc and Apple Silicon with macOS 15 or newer. The Mac binary is ad hoc signed and unnotarized. See [Docker](https://github.com/slashml/blood-web/tree/main/deploy#docker-or-a-container-host) for other platforms.

Use only public files that fit in memory. Restart the server to pick up changes.

## What can you serve?

- **Landing page** — Launch a product with a single [HTML page](https://github.com/slashml/blood-web/blob/main/examples/landing.html) at `index.html`.
- **Marketing site** — Add `pricing.html` and `customers.html` for `/pricing` and `/customers`. Share images and styles under `assets/`.
- **Ad campaigns** — Send search ads to `/trial/?utm_source=search` and newsletter readers to `/demo/?utm_source=newsletter`. Give each offer its own `index.html` and track conversions in your analytics tool.
- **Documentation** — Pair `install.html` with `install.md` so readers and agents can use the same `/install` URL.

### Try all four in one folder

Run these commands in a new directory. Each file is ready to serve as written. If you use a site generator, build your site first and point Blood Web at its output folder.

```bash
mkdir -p site/trial site/demo
echo '<h1>Meet Orbit</h1><a href="/pricing">See plans</a>' > site/index.html
echo '<h1>Plans</h1><a href="/trial/">Try Orbit free</a>' > site/pricing.html
echo '<h1>Start a 14-day trial</h1>' > site/trial/index.html
echo '<h1>Book a guided demo</h1>' > site/demo/index.html
echo '<h1>Install Orbit</h1>' > site/install.html
echo '# Install Orbit' > site/install.md
npx --yes @docsalot/blood-web serve ./site
```

Open [the landing page](http://127.0.0.1:8080/), follow **See plans**, then **Try Orbit free**. Compare the [newsletter offer](http://127.0.0.1:8080/demo/?utm_source=newsletter). Open [the install guide](http://127.0.0.1:8080/install) and run this in another terminal to see the Markdown version.

```bash
curl -fsS -H 'Accept: text/markdown' http://127.0.0.1:8080/install
```

To [deploy this example](https://blood.docsalot.dev/self-hosting), replace the sample files inside `examples/site/` in your fork with the contents of `site/`. Use `/install.md` for the static check and `/install` for the native check.

## Try the sample

With Git and the CLI installed, run these commands in a new terminal. Stop any server already using port 8080 first.

```bash
git clone https://github.com/slashml/blood-web.git my-site
cd my-site
blood-web serve examples/site
```

Open [the sample site](http://127.0.0.1:8080/) and follow [Shortcuts](http://127.0.0.1:8080/shortcuts). In a second terminal, request the same guide as Markdown. Look for the heading `# URL shortcuts`. The health check returns `ok`.

```bash
curl -fsS -H 'Accept: text/markdown' http://127.0.0.1:8080/shortcuts
curl -fsS http://127.0.0.1:8080/health
curl -fsS http://127.0.0.1:8080/llms.txt
```

Stop the server with Ctrl+C before switching examples.

## Install without npm

Download the [native release](https://github.com/slashml/blood-web/releases/tag/v0.3.0), or run the installer from a fresh clone.

```bash
sh install.sh
export PATH="$HOME/.local/bin:$PATH"
```

The installer leaves existing binaries in place. To install in another directory, run `BLOOD_WEB_INSTALL_DIR="$PWD/bin" sh install.sh`.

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
