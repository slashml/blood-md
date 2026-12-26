import { DurableObject } from "cloudflare:workers";

export class BloodWeb extends DurableObject {
  async ready() {
    const server = this.ctx.container;
    if (!server.running) {
      server.start({ image: server.images.base, instance: "lite", enableInternet: false });
    }
    await server.setInactivityTimeout(120000);
    const port = server.getTcpPort(8080);
    const deadline = Date.now() + 25000;
    while (Date.now() < deadline) {
      try {
        const probe = await port.fetch("http://container/health", { signal: AbortSignal.timeout(1000) });
        await probe.body?.cancel();
        if (probe.ok) return port;
      } catch {
        // The process can be running before the listener opens.
      }
      await scheduler.wait(250);
    }
    throw new Error("Blood Web readiness timeout");
  }

  async fetch(request) {
    const server = this.ctx.container;
    if (!server.running || !this.startup) {
      this.startup = this.ready().catch(error => {
        this.startup = undefined;
        throw error;
      });
    }
    try {
      const port = await this.startup;
      const target = new URL(request.url);
      target.protocol = "http:";
      target.host = "container";
      const proxy = new Request(target, request);
      proxy.headers.delete("host");
      return await port.fetch(proxy);
    } catch (error) {
      this.startup = undefined;
      console.error("Blood Web unavailable", error);
      return new Response("Service unavailable", { status: 503, headers: { "Retry-After": "5" } });
    }
  }
}

export default {
  fetch(request, env) {
    return env.SERVER.getByName("site").fetch(request);
  }
};
