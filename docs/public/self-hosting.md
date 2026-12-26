# Self-hosting

Run Blood HTML on a Linux machine and reach it privately over SSH.

Blood HTML is experimental and binds to loopback. It has no built-in authentication or TLS. Keep the listener private and serve only content suitable for every user on that machine.

## Start on the server

Follow the [build instructions](https://blood.docsalot.dev/getting-started.md) on the remote host. From the repository directory, start the included page.

```bash
PORT=9090 ./blood-html index.html
```

Once built, you need only the executable and your HTML file on a compatible host. Keep the process running.

## Connect from your laptop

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
| Images or styles return 404 | Inline local assets in the HTML file. |
| The tunnel cannot bind locally | Change the first 9090 in the tunnel command to an unused local port. |
