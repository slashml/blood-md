---
title: "Template mode"
description: "Use one name slot to personalize a page for each request."
---

For one personalized page, pass a single file to Blood Web. The optional `--template` flag splits your HTML at each `{{name}}` marker when the server starts. The root page uses **World**. A request to `/hello/Ada` inserts **Ada** instead.

## Try the included template

Use the cloned project directory. For a source build, replace `blood-web` with `./blood-web`.

```bash
PORT=9090 blood-web examples/welcome.html --template
```

Open [Ada’s visitor pass](http://127.0.0.1:9090/hello/Ada) and change the last part of the URL to `Grace`. You can also inspect the response in another terminal.

```bash
curl -i http://127.0.0.1:9090/hello/Grace
```

## Write a template

Save this example as `greeting.html`.

```html
<!doctype html>
<html lang="en">
  <meta charset="utf-8">
  <title>Welcome</title>
  <h1>Hello, {{name}}.</h1>
  <p>Good to see you, {{name}}.</p>
</html>
```

```bash
PORT=8081 blood-web greeting.html --template
```

Both markers receive the same value. Without the flag, the server leaves the markers untouched and the greeting route returns 404.

## Input rules

Use 1–64 ASCII letters, digits, hyphens or underscores. A matched name such as `bad.name` returns 400. Use the marker only in ordinary HTML text. There are no loops, conditionals or expression evaluation.

See the [HTTP reference](/blood-web/blume/http-reference) for cache behavior.
