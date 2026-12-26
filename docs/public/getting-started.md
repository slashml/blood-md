# Getting started

Run a landing page, then personalize a visitor pass.

The v0.1.0 CLI reads one HTML file at startup. It has fixed routes and one optional placeholder. For a site with multiple routes, see the [separate docs server](https://github.com/slashml/blood-web/tree/main/docs#run-the-blood-server).

## Start with an example

Use the prebuilt executable on Linux x86-64 or ARM64 with glibc, or on Apple Silicon with macOS 15 or newer. The Mac build is ad hoc signed and has no Apple notarization. If Gatekeeper blocks it or your system is older, try [Docker](https://github.com/slashml/blood-web/tree/main/deploy#docker-or-a-container-host).

```bash
git clone https://github.com/slashml/blood-web.git my-site
cd my-site
sh install.sh
export PATH="$HOME/.local/bin:$PATH"
blood-web examples/landing.html
```

Open [your landing page](http://127.0.0.1:8080/). Edit the heading in `examples/landing.html`, stop the process with Ctrl+C, then restart it to see the change.

## Render a name from the URL

Stop the first example and run the welcome template.

```bash
blood-web examples/welcome.html --template
```

Compare [Ada](http://127.0.0.1:8080/hello/Ada) and [Grace](http://127.0.0.1:8080/hello/Grace). The server inserts the name from the URL into the page. When ready, [deploy with DocsAlot](https://blood.docsalot.dev/self-hosting.md).

## Build from source instead

Start from a fresh directory. Run the compiled executable as `./blood-web` from the project root.

Use Ubuntu 24.04 on x86-64. Install the build tools first.

```bash
sudo apt-get update
sudo apt-get install -y git curl clang-18 build-essential ca-certificates
```

The installer verifies the Blood 0.0.23 compiler download and extracts it to a new local directory.

```bash
git clone https://github.com/slashml/blood-web.git
cd blood-web
./install-linux.sh .blood
export PATH="$PWD/.blood:$PATH"
./build.sh
./test.sh
```

If Blood 0.0.23 is already on your PATH, skip the installer and export commands. Look for **Both modes passed** before starting the server.

## Open the sample page

```bash
./blood-web index.html
```

Open [127.0.0.1:8080](http://127.0.0.1:8080/) on the same machine. You should see **Your page is online.** From another terminal, check the health route.

```bash
curl -fsS http://127.0.0.1:8080/health
```

The response is `ok`. Press Ctrl+C in the server terminal to stop it.

## Serve your own HTML

```bash
printf '%s\n' '<!doctype html><title>My page</title><h1>Hello, Blood</h1>' > my-page.html
PORT=9090 ./blood-web my-page.html
```

Open [port 9090](http://127.0.0.1:9090/). Keep styles and scripts inline because the server only serves one file. Restart after editing.


- [Add a template](https://blood.docsalot.dev/templates.md) — Use a name from the request URL.
- [Deploy your site](https://blood.docsalot.dev/self-hosting.md) — Choose DocsAlot Cloud or another host.
