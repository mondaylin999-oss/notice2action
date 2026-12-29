#!/usr/bin/env node
/**
 * Rebuild the GitHub Pages demo in docs/ from the Next.js frontend.
 * Preserves the in-browser backend, .nojekyll, architecture notes, and screenshots.
 */
import { spawnSync } from "node:child_process";
import { cpSync, existsSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from "node:fs";
import { dirname, join, relative } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const frontend = join(root, "frontend");
const outDir = join(frontend, "out");
const docsDir = join(root, "docs");

const PRESERVE = new Set([
  ".nojekyll",
  "404.html",
  "architecture.md",
  "backend-src.zip",
  "backend_bridge.py",
  "py-backend-worker.js",
  "pyodide",
  "screenshots",
  "static-api.js",
  "wheels",
]);

function run(command, args, extraEnv = {}) {
  const result = spawnSync(command, args, {
    cwd: frontend,
    stdio: "inherit",
    env: { ...process.env, ...extraEnv },
  });
  if (result.status !== 0) {
    process.exit(result.status ?? 1);
  }
}

function walk(dir, files = []) {
  for (const entry of readdirSync(dir)) {
    const full = join(dir, entry);
    if (statSync(full).isDirectory()) walk(full, files);
    else files.push(full);
  }
  return files;
}

function scriptSrcFor(htmlPath) {
  const rel = relative(docsDir, dirname(htmlPath));
  if (!rel || rel === ".") return "./static-api.js";
  const depth = rel.split(/[\\/]/).filter(Boolean).length;
  return `${"../".repeat(depth)}static-api.js`;
}

if (!existsSync(join(frontend, "node_modules"))) {
  run("npm", ["install"]);
}

run("npx", ["next", "build"], { GITHUB_PAGES: "true" });

if (!existsSync(outDir)) {
  console.error("Next.js export did not produce frontend/out");
  process.exit(1);
}

for (const entry of readdirSync(docsDir)) {
  if (PRESERVE.has(entry)) continue;
  rmSync(join(docsDir, entry), { recursive: true, force: true });
}

for (const entry of readdirSync(outDir)) {
  if (entry === "404.html") continue;
  cpSync(join(outDir, entry), join(docsDir, entry), { recursive: true });
}

if (!existsSync(join(docsDir, ".nojekyll"))) {
  writeFileSync(join(docsDir, ".nojekyll"), "");
}

for (const file of walk(docsDir)) {
  if (!file.endsWith(".html") || file.endsWith("404.html")) continue;
  let html = readFileSync(file, "utf8");
  if (html.includes("static-api.js")) continue;
  const tag = `<script src="${scriptSrcFor(file)}"></script>`;
  if (html.includes("<head>")) html = html.replace("<head>", `<head>${tag}`);
  else html = html.replace("<head ", `<head>${tag}<head `) || html;
  if (!html.includes("static-api.js")) {
    html = html.replace(/<head([^>]*)>/, `<head$1>${tag}`);
  }
  writeFileSync(file, html);
}

console.log("GitHub Pages demo exported to docs/ with base path /notice2action");
