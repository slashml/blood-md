# Deploy Blood Web

## DocsAlot Cloud

[DocsAlot](https://docsalot.dev/) hosts [Blood Web’s own docs](https://blood.docsalot.dev/) using the native Blood server. To use the same experimental hosting for your project, [request Blood Web hosting](mailto:faizank@docsalot.dev?subject=Blood%20Web%20hosting). Include your **public repository URL**, desired domain, and the path to your built site, page, or template. Leave out passwords, tokens, and other secrets. The team will confirm availability and setup.

### Publish a docs site yourself

The [DocsAlot CLI](https://docs.docsalot.dev/cli/index) publishes standard documentation independently of the native hosting request. Publishing through the CLI does not enable the experimental Blood runtime.

Install Node.js and run these commands from the repository root to preview [the starter docs](../examples/docs/).

```sh
npm install -g docsalot-cli
docsalot docs preview --dir examples/docs --host 127.0.0.1 --port 41329
```

Open [the preview](http://127.0.0.1:41329/), edit the content, then press Ctrl+C. When ready, sign in and create a site once. For an existing site, use `docsalot docs list` to find its ID and skip creation.

```sh
docsalot auth login
docsalot auth whoami
docsalot docs create --name "My Project Docs"
```

Replace the ID below with the one returned by DocsAlot. Push only the docs directory.

```sh
DOCS_ID="your-documentation-id"
docsalot docs push --documentation-id "$DOCS_ID" --dir examples/docs --message "Publish starter guides"
```

Set `VERSION` to the version number from that push, then publish it and open the live URL to verify your changes.

```sh
VERSION=1  # Replace 1 with the pushed version number.
docsalot docs publish --documentation-id "$DOCS_ID" --version "$VERSION"
```

## Choose a site for your own cloud

Run the following examples from the root of your fork. Use public content only. The demo has no authentication.

### Documentation folder

Docker, Cloud Run and Cloudflare Containers start `blood-web serve examples/site` by default. Replace the contents of [examples/site](../examples/site/) in your fork with your built public files. Include an `index.html`, local assets, and optional Markdown siblings, `llms.txt` and `404.html`. Remove any unused demo files. Keep credentials and private files outside the directory.

Before publishing, run `blood-web serve examples/site` from the repository root. With the original example, verify both the HTML and Markdown from another terminal.

```sh
curl -fsS http://127.0.0.1:8080/guide/
curl -fsS -H 'Accept: text/markdown' http://127.0.0.1:8080/guide
curl -fsS http://127.0.0.1:8080/llms.txt
```

Stop the preview with Ctrl+C. Rebuild the container after changing the directory. For Git-based deployments, commit the public files to your fork.

### Single page or template

For a standalone [landing page](../examples/landing.html), copy it over the sample root `index.html`. Change the last line of the [Dockerfile](../Dockerfile) to `CMD ["index.html"]`.

For the personalized [visitor pass](../examples/welcome.html), copy it over the sample root `hello.html` and set the last line to `CMD ["hello.html", "--template"]`. Rebuild and open `/hello/Ada`. The existing image already includes both root files. Keep the `ENTRYPOINT` unchanged.

## Docker or a container host

Use Docker with Linux amd64 support. An ARM laptop requires amd64 emulation or a remote amd64 builder. The compiler runs inside the build stage. The final image runs as a non-root user.

```sh
docker build --platform linux/amd64 -t blood-web .
docker run --rm -p 127.0.0.1:8080:8080 blood-web
```

In a second terminal, run `curl -fsS http://127.0.0.1:8080/health` and expect `ok`. Visit [the page](http://127.0.0.1:8080/). Stop the server with Ctrl+C. To test the dynamic route, run the following command and visit [the greeting](http://127.0.0.1:8080/hello/Ada).

```sh
docker run --rm -p 127.0.0.1:8080:8080 blood-web hello.html --template
```

For a managed container service, build from the root [Dockerfile](../Dockerfile) on Linux amd64. Route HTTP to port 8080 or set `PORT` to the port your provider assigns. Use `GET /health` for readiness and terminate HTTPS at the provider. The image sets `BLOOD_WEB_PUBLIC=1` to listen on all interfaces inside the container. The standalone binary defaults to loopback.

For example, with an authenticated Google Cloud CLI, a billing-enabled test project and permissions for Cloud Run source builds, set your own project ID and choose a new service name.

```sh
gcloud run deploy my-blood-web --project YOUR_PROJECT_ID --region us-central1 \
  --source . --port 8080 --min-instances 0 --max-instances 1 --allow-unauthenticated
```

This creates a public service and can incur build, registry and compute charges. Delete the test service with `gcloud run services delete my-blood-web --project YOUR_PROJECT_ID --region us-central1`. Remove unused images separately.

## Cloudflare Containers

This runs the Blood process behind a Worker. You need a [Containers-enabled Cloudflare account](https://developers.cloudflare.com/containers/get-started/), Docker running and Node.js 24. Use a unique Worker name in [wrangler.jsonc](../wrangler.jsonc) to avoid replacing an existing Worker. Review pricing before deploying.

```sh
npm ci --prefix deploy/cloudflare --ignore-scripts
WRANGLER=./deploy/cloudflare/node_modules/.bin/wrangler
"$WRANGLER" login
"$WRANGLER" whoami
"$WRANGLER" deploy --dry-run
"$WRANGLER" deploy
```

Check the account shown by `whoami` before deploying. Open the printed HTTPS URL and check `/health`. The [Worker](cloudflare/worker.js) sends all paths to one named Durable Object. It starts a lite container with outbound internet disabled, waits for health, and forwards the original path and query. An idle container can sleep after two minutes. The next request may see a cold start. A 503 means the container was unavailable. Check Worker logs and the container status before retrying.

For the personalized template, follow [the welcome page instructions](#single-page-or-template) before deploying. To remove a test deployment, run `"$WRANGLER" delete` for that Worker and check the Containers dashboard and registry for remaining resources.

## Vercel

[Deploy the static folder to Vercel](https://vercel.com/new/clone?repository-url=https%3A%2F%2Fgithub.com%2Fslashml%2Fblood-web) or import your fork at its root. Select **Other** if prompted. The [configuration](../vercel.json) publishes the files in `examples/site`. Request explicit Markdown paths such as `/shortcuts.md`. For content negotiation, templates or the Blood health endpoint, use a live origin. Publish changes by pushing your branch.

### Use Vercel with a live Blood origin

First deploy the container and verify its HTTPS URL. In your fork replace the root `vercel.json` with the following configuration. Replace both occurrences of `origin.example.com` with the container hostname. Keep it separate from the Vercel domain to avoid a routing loop.

```json
{
  "framework": null,
  "installCommand": "",
  "buildCommand": "mkdir -p dist",
  "outputDirectory": "dist",
  "rewrites": [
    { "source": "/", "destination": "https://origin.example.com/" },
    { "source": "/:path*", "destination": "https://origin.example.com/:path*" }
  ]
}
```

Vercel [forwards requests](https://vercel.com/docs/rewrites) to the external origin. Verify `/health` on the Vercel URL and, for template mode, `/hello/Ada`. The origin remains publicly accessible. Delete a test project in Vercel and remove the origin separately.

## Checks before a release

Run `./deploy/test-container.sh` on a Docker host. It builds the image and checks directory, single-file and template modes on an overridden port with a read-only filesystem. CI also checks the static output and bundles the Worker without publishing.

| Upstream incident | What to check here |
| --- | --- |
| [Blood Browser #147](https://github.com/context-dot-dev/blood-browser/pull/147) had compiler memory and platform test failures. | Keep source builds on tested runners. Check build memory and native smoke tests before advertising another architecture. |
| [Blood Browser #138](https://github.com/context-dot-dev/blood-browser/pull/138) fixed a macOS stall with simultaneous large messages. | Before expanding beyond small pages, test slow readers and concurrent health requests. The browser used a different transport. |
| [Bloodshot #150](https://github.com/anomalyco/bloodshot/pull/150) corrected Linux dependency checks, help and examples. | Build in a clean image, run the help command and exercise the documented commands in CI. |
