# Deploy your site

Publish with DocsAlot Cloud or run Blood Web on your own infrastructure.

Choose **Vercel** for static pages such as a product launch. Choose **Cloudflare Containers** to run Blood Web itself, including HTML and Markdown at one URL, compression and verified asset caching.

## Preview the sample

[Fork Blood Web](https://github.com/slashml/blood-web/fork), replace `YOUR_USER` with your GitHub username and run these commands with Git and npm installed.

```bash
git clone https://github.com/YOUR_USER/blood-web.git
cd blood-web
npx --yes @docsalot/blood-web serve ./examples/site
```

Open [the sample](http://127.0.0.1:8080/) and follow **Shortcuts**. Stop with Ctrl+C. Both tutorials use this folder. Keep the sample for the first deployment, then replace its contents with your built public files. Include `index.html` at the top level. Keep secrets and source files outside this folder.

## Deploy to Vercel

1. Open [New Project](https://vercel.com/new), select your team and import your GitHub fork. Grant Vercel access to the fork if it is missing.
2. Keep the root directory at the repository root. Select **Other** for the framework preset. Leave build overrides off. The included [vercel.json](https://github.com/slashml/blood-web/blob/main/vercel.json) copies `examples/site/` into `dist/` and publishes that folder.
3. Click **Deploy**. Open the resulting URL and confirm the sample homepage loads. Replace the URL below with your deployment URL.

```bash
SITE=https://your-project.vercel.app
curl -fsSL "$SITE/shortcuts.html"
curl -fsSL "$SITE/shortcuts.md"
```

Expect HTML first and Markdown starting with `# URL shortcuts` second. Vercel serves the files directly. Use explicit extensions in links. If the homepage returns 404, check the root directory and confirm `examples/site/index.html` is committed. Push your changes to the production branch to update the site.

For native routes on a Vercel domain, deploy the Cloudflare origin below first. Then [configure the external rewrite](https://github.com/slashml/blood-web/tree/main/deploy#use-vercel-with-a-live-blood-origin) and repeat the native checks on the Vercel domain.

## Deploy to Cloudflare Containers

Use Node.js 24, Docker with Linux amd64 support and a [Containers-enabled Cloudflare account](https://developers.cloudflare.com/containers/get-started/). Review [pricing](https://developers.cloudflare.com/containers/pricing/) before deploying. The Worker forwards requests to Blood Web on port 8080 inside the container.

### 1. Choose a Worker name

In the root `wrangler.jsonc`, change the top-level `name` from `blood-web` to a unique name such as `orbit-docs-demo`. Keep the class and binding names unchanged. Start Docker, then run these commands from the repository root in one terminal.

```bash
docker info
npm ci --prefix deploy/cloudflare --ignore-scripts
WRANGLER=./deploy/cloudflare/node_modules/.bin/wrangler
"$WRANGLER" login
"$WRANGLER" whoami
```

### 2. Check and publish

Confirm the account shown by `whoami`. Run the dry run first to check the Worker bundle. The second command builds and uploads the container and publishes the Worker.

```bash
"$WRANGLER" deploy --dry-run --containers-rollout=none
"$WRANGLER" deploy
```

### 3. Verify the live server

Copy the HTTPS address Wrangler prints into `SITE` below. The first request may take longer while the container starts.

```bash
SITE=https://orbit-docs-demo.your-subdomain.workers.dev
curl -fsS "$SITE/health"
curl -fsS "$SITE/shortcuts"
curl -fsS -H 'Accept: text/markdown' "$SITE/shortcuts"
```

Expect `ok`, an HTML page and then Markdown. If you get a 503, check the container status in Cloudflare and run `"$WRANGLER" tail` while retrying the request. Confirm Docker built the image and the service listens on port 8080.

### 4. Update or remove the example

Run `"$WRANGLER" deploy` again after editing files. To remove a test Worker, confirm its name and account before running `"$WRANGLER" delete`. Check the Containers dashboard and registry for remaining resources.

For other hosts, see [Docker and Cloud Run](https://github.com/slashml/blood-web/tree/main/deploy#docker-or-a-container-host).

## DocsAlot Cloud

DocsAlot hosts this site using Blood. For managed hosting of your own built docs folder, [request access](mailto:faizank@docsalot.dev?subject=Blood%20Web%20hosting) with your public repository URL and preferred domain. Keep credentials out of the request.

For a documentation site, the DocsAlot CLI can publish MDX directly. Start in the Blood Web repository and preview the starter.

```bash
npm install -g docsalot-cli
docsalot docs preview --dir examples/docs --port 41329
```

Open [your preview](http://127.0.0.1:41329/). Edit the guides, then follow the [create, push and publish steps](https://github.com/slashml/blood-web/tree/main/deploy#docsalot-cloud). The CLI publishes MDX documentation. Native hosting for a built directory requires separate activation.

## Private Linux preview

Blood Web is experimental and binds to loopback by default. It has no built-in authentication or TLS. Keep the listener private and serve only content suitable for every user on that machine.

### Start on the server

Follow the [source build instructions](https://github.com/slashml/blood-web#build-from-source) on the remote host. With the release installer, use `blood-web` instead of `./blood-web`. From the repository directory, start the included documentation site.

```bash
PORT=9090 ./blood-web serve examples/site
```

Copy the executable and the complete public directory to a compatible host. Keep the process running.

### Connect from your laptop

Replace `user@host` with your SSH destination. Run this in a separate terminal on your laptop.

```bash
ssh -N -L 9090:127.0.0.1:9090 user@host
```

Visit [the forwarded page](http://127.0.0.1:9090/). Press Ctrl+C to close the tunnel. Stop the server separately on the host.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| The installer cannot create `.blood` | Reuse the existing compiler by exporting its directory on PATH. |
| The server exits with an I/O error | Check the input path, read permissions and port availability. |
| The browser shows old content | Restart the server and reload after the one-minute cache lifetime. |
| Images or styles return 404 | Use `serve DIR` and verify asset paths relative to the document root. |
| The tunnel cannot bind locally | Change the first 9090 in the tunnel command to an unused local port. |
