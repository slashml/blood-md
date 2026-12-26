# Getting started

Serve a single HTML page from memory with Blood HTML.

Give `blood-html` a self-contained HTML file. The server reads it once at startup, then returns the same bytes on every request. No database or JavaScript runtime is required.

## Build on Ubuntu

Use Ubuntu 24.04 on x86-64. Install the build tools first.

```bash
sudo apt-get update
sudo apt-get install -y git curl clang-18 build-essential ca-certificates
```

The repository still uses its original name, `blood-md`. The installer verifies the Blood 0.0.23 compiler download and extracts it to a new local directory.

```bash
git clone https://github.com/slashml/blood-md.git
cd blood-md
./install-linux.sh .blood
export PATH="$PWD/.blood:$PATH"
./build.sh
./test.sh
```

If Blood 0.0.23 is already on your PATH, skip the installer and export commands. Look for **Both modes passed** before starting the server.

## Open the sample page

```bash
./blood-html index.html
```

Open [127.0.0.1:8080](http://127.0.0.1:8080/) on the same machine. You should see **Your server is running.** From another terminal, check the health route.

```bash
curl -fsS http://127.0.0.1:8080/health
```

The response is `ok`. Press Ctrl+C in the server terminal to stop it.

## Serve your own HTML

```bash
printf '%s\n' '<!doctype html><title>My page</title><h1>Hello, Blood</h1>' > my-page.html
PORT=9090 ./blood-html my-page.html
```

Open [port 9090](http://127.0.0.1:9090/). Keep styles and scripts inline because the server only serves one file. Restart after editing.


- [Add a template](https://blood.docsalot.dev/templates.md) — Use a name from the request URL.
- [Run on a remote host](https://blood.docsalot.dev/self-hosting.md) — Connect through a private SSH tunnel.
