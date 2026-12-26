# Blood Web examples

Run these commands from the repository root. Each example is a single HTML file with inline styles and no JavaScript, external fonts, or build step. [Install Blood Web](../README.md#quick-start) and use the command for your installation. Stop the server with Ctrl+C before switching examples.

## Static landing page

[landing.html](landing.html) includes an inline SVG illustration. With the installed command, run

```sh
blood-web examples/landing.html
```

With the binary built by [the source build](../build.sh), run

```sh
./blood-html examples/landing.html
```

Visit [the landing page](http://127.0.0.1:8080/) or [check server health](http://127.0.0.1:8080/health). The server reads the file once at startup. After editing it, restart the process and refresh the page.

## Personalized welcome page

[welcome.html](welcome.html) uses the same `{{name}}` slot in the page title, greeting, and personal link. With the installed command, run

```sh
blood-web examples/welcome.html --template
```

With the source build, run

```sh
./blood-html examples/welcome.html --template
```

Open [the default pass](http://127.0.0.1:8080/) to see “World”, then visit [Ada](http://127.0.0.1:8080/hello/Ada) or [Grace](http://127.0.0.1:8080/hello/Grace). Try your own name using 1–64 ASCII letters, digits, underscores, or hyphens. Use a public nickname because the name appears in the URL.

To check the server response in a second terminal, run

```sh
curl -fsS http://127.0.0.1:8080/hello/Ada | grep -F 'Welcome, Ada'
```

## Publish a companion guide

The [DocsAlot starter](docs/) explains how to run the welcome page and customize the guest list. Replace the sample text in `docs/getting-started.mdx` and `docs/customize.mdx` inside this examples folder. Run these commands from the repository root.

```sh
npm install -g docsalot-cli
docsalot docs preview --dir examples/docs --host 127.0.0.1 --port 41329
```

Open [the guide](http://127.0.0.1:41329/getting-started). [Publish the guide on DocsAlot or request hosting for the native app](../deploy/README.md#docsalot-cloud).
