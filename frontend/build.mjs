import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const srcPath = resolve(here, "src", "ha-family-ai-panel.js");
const outPath = resolve(here, "..", "custom_components", "ha_family_ai", "www", "ha-family-ai-panel.js");

mkdirSync(dirname(outPath), { recursive: true });
const content = readFileSync(srcPath, "utf8");
if (!content.includes("ha-family-ai-panel")) {
  throw new Error("Source panel file missing custom element definition.");
}
copyFileSync(srcPath, outPath);
const size = statSync(outPath).size;
console.log(`Built ${outPath} (${size} bytes)`);
