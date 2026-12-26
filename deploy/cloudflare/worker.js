import { Container } from "@cloudflare/containers";

export class BloodWeb extends Container {
  defaultPort = 8080;
  sleepAfter = "5m";
}

export default {
  fetch(request, env) {
    return env.SERVER.getByName("site").fetch(request);
  }
};
