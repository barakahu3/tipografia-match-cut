// quadros em tamanho real: node scripts/quadros_cinema.mjs <slug> [--escala 1] [capa] [quadro ...]
import {bundle} from "@remotion/bundler"; import {openBrowser, selectComposition, renderStill} from "@remotion/renderer"; import fs from "fs"; import path from "path";
const a = process.argv.slice(2), slug = a.shift(); let scale = 1; const k = a.indexOf("--escala"); if (k >= 0) { scale = Number(a[k + 1]); a.splice(k, 2); }
const inputProps = JSON.parse(fs.readFileSync(`public/videos/${slug}/plano.json`, "utf8")), serveUrl = await bundle({entryPoint: path.resolve("src/index.ts")}), b = await openBrowser("chrome"), comps = {};
for (const x of a) { const id = x === "capa" ? "CapaCinema" : "Cinema"; comps[id] ??= await selectComposition({serveUrl, id, inputProps, puppeteerInstance: b}); await renderStill({serveUrl, composition: comps[id], inputProps, frame: x === "capa" ? 0 : Number(x), scale, puppeteerInstance: b, output: `out/q_${slug}/${x === "capa" ? "capa" : x.padStart(4, "0")}.png`}); }
await b.close({silent: true}); process.exit(0);
