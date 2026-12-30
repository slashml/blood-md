<a href="https://blood.docsalot.dev/">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/blood-dark.png">
  <img alt="Blood Web" src="assets/blood-light.png" width="264">
</picture>
</a>

# Blood Web

Serve a static website from one folder. Readers get HTML and AI agents can request Markdown at the same URL.

[![Blood Web video preview showing mobile Largest Contentful Paint for Mintlify, Blume, Astro and Blood Web](assets/launch-preview.jpg)](https://github.com/slashml/blood-web/releases/download/v0.2.0/Blood-Web-Comparison.mp4)

## Quick start

From a project with a built site in `dist/`, run one command.

```sh
npx --yes @docsalot/blood-web serve ./dist
```

Open [localhost:8080](http://127.0.0.1:8080/). Replace `./dist` with your public folder. Blood Web loads it into memory at startup, so restart after edits.

Prefer to install once?

```sh
npm install -g @docsalot/blood-web
blood-web serve ./dist
```

The first run downloads and verifies the native binary. You’ll need curl and tar on Linux x64 or ARM64 with glibc, or Apple Silicon with macOS 15+. You can also [download a binary](https://github.com/slashml/blood-web/releases/tag/v0.3.1) or [run Docker](deploy/README.md#docker-or-a-container-host).

## What can you serve?

- **Landing page** — Launch a product with a single [HTML page](https://github.com/slashml/blood-web/blob/main/examples/landing.html) at `index.html`.
- **Marketing site** — Add `pricing.html` and `customers.html` for `/pricing` and `/customers`. Share images and styles under `assets/`.
- **Ad campaigns** — Send search ads to `/trial/?utm_source=search` and newsletter readers to `/demo/?utm_source=newsletter`. Give each offer its own `index.html` and track conversions in your analytics tool.
- **Documentation** — Pair `install.html` with `install.md` so readers and agents can use the same `/install` URL.

## One URL, two formats

Put `install.html` and `install.md` side by side in `dist/`. Visit [the guide](http://127.0.0.1:8080/install) in a browser, then request the Markdown from a second terminal.

```sh
curl -H 'Accept: text/markdown' http://127.0.0.1:8080/install
```

Blood Web also serves static assets, including WebAssembly. Browsers can reuse verified, content-hashed files for a year. [How caching works](https://blood.docsalot.dev/http-reference)

## Generate Markdown from an HTML site

If you only have HTML, use the [conversion guide](CONVERSION.md) to generate matching Markdown pages and an `llms.txt` index before serving.

## Deploy

[Publish static files on Vercel](https://blood.docsalot.dev/self-hosting#deploy-to-vercel) · [Run the Blood server on Cloudflare Containers](https://blood.docsalot.dev/self-hosting#deploy-to-cloudflare-containers)

[Run the sample site](https://blood.docsalot.dev/getting-started) · [Deployment options](deploy/README.md) · [Performance and tuning](PERFORMANCE.md) · [Full documentation](https://blood.docsalot.dev/)

## Build from source

<details>
<summary>Ubuntu 24.04 instructions</summary>

On Ubuntu 24.04 x86-64, run these commands from a fresh clone.

```sh
sudo apt-get update
sudo apt-get install -y git curl clang-18 build-essential ca-certificates python3
./install-linux.sh .blood
export PATH="$PWD/.blood:$PATH"
./build.sh
./test.sh
./blood-web serve examples/site
```

</details>

[MIT license](LICENSE) · Built with [Blood](https://github.com/anomalyco/blood) by [DocsAlot](https://docsalot.dev/)
