// @ts-check
import { defineConfig } from "astro/config";

// Served from https://<owner>.github.io/kuberoutectl-skills/ — the base must match
// the repository name or every asset URL 404s on Pages.
export default defineConfig({
  site: "https://ymedlop.github.io",
  base: "/kuberoutectl-skills",
  build: { format: "directory" },
});
