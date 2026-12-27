import { defineConfig } from "blume";
export default defineConfig({
 deployment: {base:"/blood-web/blume",site:"https://slashml.github.io"},
 title: "Blood Web",
 description: "Serve a documentation site from one directory.",
 logo: "/brand/drop.png",
 content: { root: "docs" },
 theme: { accent: "red" }
});
