---
title: "Deploy your site"
description: "Publish with DocsAlot Cloud or run Blood Web on your own infrastructure."
---

## DocsAlot Cloud

DocsAlot hosts [the original site](https://blood.docsalot.dev/) using Blood. For managed hosting of your own built docs folder, [request access](mailto:faizank@docsalot.dev?subject=Blood%20Web%20hosting) with your public repository URL and preferred domain. Keep credentials out of the request.

For a documentation site, the DocsAlot CLI can publish MDX directly. Start in the Blood Web repository and preview the starter.

```bash
npm install -g docsalot-cli
docsalot docs preview --dir examples/docs --port 41329
```

Open [your preview](http://127.0.0.1:41329/). Edit the guides, then follow the [create, push and publish steps](https://github.com/slashml/blood-web/tree/main/deploy#docsalot-cloud). The CLI publishes MDX documentation. Native hosting for a built directory requires separate activation.

## Other providers

Run the native server on [Cloudflare Containers](https://github.com/slashml/blood-web/tree/main/deploy#cloudflare-containers), [Docker or Cloud Run](https://github.com/slashml/blood-web/tree/main/deploy#docker-or-a-container-host). Use [Vercel](https://github.com/slashml/blood-web/tree/main/deploy#vercel) for a static export or forward requests to an existing Blood server.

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
