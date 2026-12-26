# Deploy Blood Web

Start in the root of your own clone. Replace `index.html` with one self-contained public page. Inline the assets. Rebuild after changes. The example has no authentication.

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

For template mode change the final Dockerfile instruction to `CMD ["hello.html", "--template"]` and redeploy. To remove a test deployment, run `"$WRANGLER" delete` for that Worker and check the Containers dashboard and registry for remaining resources.

## Vercel

[Deploy the static page to Vercel](https://vercel.com/new/clone?repository-url=https%3A%2F%2Fgithub.com%2Fslashml%2Fblood-web) or import your fork at its root. Select **Other** if prompted. The [configuration](../vercel.json) copies only `index.html` into the output directory on a clean build. This mode has no running Blood process, template routes or health endpoint. Publish changes by pushing your branch.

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

Run `./deploy/test-container.sh` on a Docker host. It builds the image and checks both modes on an overridden port with a read-only filesystem. CI also checks the static output and bundles the Worker without publishing.

| Upstream incident | What to check here |
| --- | --- |
| [Blood Browser #147](https://github.com/context-dot-dev/blood-browser/pull/147) had compiler memory and platform test failures. | Keep source builds on tested runners. Check build memory and native smoke tests before advertising another architecture. |
| [Blood Browser #138](https://github.com/context-dot-dev/blood-browser/pull/138) fixed a macOS stall with simultaneous large messages. | Before expanding beyond small pages, test slow readers and concurrent health requests. The browser used a different transport. |
| [Bloodshot #150](https://github.com/anomalyco/bloodshot/pull/150) corrected Linux dependency checks, help and examples. | Build in a clean image, run the help command and exercise the documented commands in CI. |
