# Blood Web

Serve your docs from one folder.

Readers get HTML. AI agents can request Markdown at the same URL. Start in a project with a built site in `dist/`.

```bash
npx --yes @docsalot/blood-web serve ./dist
```

Open [localhost:8080](http://127.0.0.1:8080/). Replace `./dist` with your public folder. Restart after editing files.

Blood Web serves stylesheets, scripts, images and WebAssembly alongside your pages. Browsers can reuse verified, content-hashed files for a year.

[Getting started](https://blood.docsalot.dev/getting-started.md) · [HTTP and caching](https://blood.docsalot.dev/http-reference.md) · [Deployment options](https://blood.docsalot.dev/self-hosting.md) · [GitHub](https://github.com/slashml/blood-web)
