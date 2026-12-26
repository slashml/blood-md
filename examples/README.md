# Blood Web examples

[Install Blood Web](../README.md#quick-start) and run these commands from the repository root. If you built from source, use `./blood-web` instead of `blood-web`. Stop the server with Ctrl+C before switching examples.

## Static landing page

```sh
blood-web examples/landing.html
```

Open [the landing page](http://127.0.0.1:8080/). Edit [landing.html](landing.html), restart the server and refresh to see your changes. The page includes its styles and SVG illustration in one file.

## Personalized visitor pass

```sh
blood-web examples/welcome.html --template
```

Visit [Ada](http://127.0.0.1:8080/hello/Ada) or [Grace](http://127.0.0.1:8080/hello/Grace). Each name replaces `{{name}}` throughout [welcome.html](welcome.html). The [root page](http://127.0.0.1:8080/) uses `World`. Names appear in the URL, so use a public nickname.

## Publish a companion guide

Edit the [DocsAlot starter](docs/) to explain how your visitors can use the pass. Preview it locally with the DocsAlot CLI.

```sh
npm install -g docsalot-cli
docsalot docs preview --dir examples/docs --host 127.0.0.1 --port 41329
```

Open [the guide](http://127.0.0.1:41329/getting-started), then [publish on DocsAlot or request native hosting](../deploy/README.md#docsalot-cloud).
