// 1 quadro por cena (último instante) + quadro 0, num navegador só: node scripts/quadros.mjs <slug> [quadro quadro ...]
import {bundle} from "@remotion/bundler"; import {openBrowser, selectComposition, renderStill} from "@remotion/renderer"; import fs from "fs"; import path from "path";
const [slug, ...qs] = process.argv.slice(2); const inputProps = JSON.parse(fs.readFileSync(`public/videos/${slug}/plano.json`, "utf8"));
const lista = qs.length ? qs.map(Number) : [0, ...inputProps.plano.cenas.map((c) => c.inicio + c.dur - 2)];
const serveUrl = await bundle({entryPoint: path.resolve("src/index.ts")}); const b = await openBrowser("chrome");
const composition = await selectComposition({serveUrl, id: "Filme", inputProps, puppeteerInstance: b});
for (const f of lista) { await renderStill({serveUrl, composition, inputProps, frame: f, scale: 0.35, puppeteerInstance: b, output: `out/q_${slug}/${String(f).padStart(4, "0")}.png`}); }
console.log(lista.length, "quadros em out/q_" + slug); await b.close({silent: true}); process.exit(0);
