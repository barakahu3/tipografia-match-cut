// Acabamento "cinema": um mundo só, com profundidade, do primeiro ao último quadro. Tudo vem do JSON (modo "cinema").
import React from "react";
import { Evolucao, Frio, Plateia, Sombra } from "./CenasExplica";
import { Hud, VIAGEM } from "./Viagem";
import { AbsoluteFill, Audio, Easing, Img, OffthreadVideo, Sequence, continueRender, delayRender, interpolate, random, staticFile, useCurrentFrame } from "remotion";

export type CenaC = {
  tipo: "gancho" | "estojo" | "quantos" | "subida" | "olhos" | "escolha" | "marca" | "evolucao" | "sombra" | "frio" | "plateia" | keyof typeof VIAGEM; dur: number; inicio: number;
  sobre?: string; texto?: string; sub?: string; n?: number; video?: string; de?: number; marca?: [number, number, number]; nota?: string;
  a?: { titulo: string; valor: string; n: number }; b?: { titulo: string; valor: string; n: number }; vezes?: string;
  fala?: string; virada?: string; pulo?: [number, number, number]; opcoes?: [string, string]; pede?: string;
  semEstojo?: boolean; claro?: boolean; marcos?: [number, number]; troca?: string; vira?: number; viras?: number[]; img?: string; cartas?: string[]; linhas?: string[]; camada?: string; moeda?: boolean; pontos?: [number, number, string][]; zooms?: { r?: [number, number, number, number]; t?: string; livre?: boolean; foto?: number }[]; fonte?: string; fases?: { img: string; nome: string; peso: string }[];
};
export type Legenda = { t: string; ini: number; fim: number; forte?: boolean };
export type PlanoC = { slug: string; personagem?: { numero: number; nome: string; arte: string; antes: string; depois: string; anteriores: string[] }; som: string; total: number; carta: string; recorte: string; camada: string; logo?: string; cenas: CenaC[]; legendas?: Legenda[]; cor: { ouro: string[]; a: string; b: string; ceu: string }; capa: { sobre: string; valor: string; selo: string; semEstojo?: boolean; claro?: boolean } };
const S = staticFile;
export const W = 1080, H = 1920;
if (typeof document !== "undefined") {
  const h = delayRender("fontes");
  Promise.all([["Bebas", "BebasNeue-Regular", "400"], ["Mont", "Montserrat", "100 900"]].map(([n, a, w]) => new FontFace(n, `url(${S(`fontes/${a}.ttf`)})`, { weight: w }).load().then((x) => (document.fonts as any).add(x)))).then(() => continueRender(h));
}
export const back = Easing.out(Easing.back(1.5));
const expo = Easing.out(Easing.exp), io = Easing.bezier(0.8, 0, 0.15, 1);
export const lin = (f: number, a: number[], b: number[], easing: (x: number) => number = expo) => interpolate(f, a, b, { easing, extrapolateLeft: "clamp", extrapolateRight: "clamp" });
type Pose = { x: number; y: number; s?: number; r?: number; o?: number };

/** move uma camada e borra na direção e na medida da velocidade dela (borrão de movimento) */
export const Mov: React.FC<{ f: number; pose: (f: number) => Pose; id: string; style?: React.CSSProperties; children: React.ReactNode }> = ({ f, pose, id, style, children }) => {
  const p = pose(f), q = pose(f - 0.6), k = 1 / 0.6 * 0.22, bx = Math.min(60, Math.abs(p.x - q.x) * k), by = Math.min(60, Math.abs(p.y - q.y) * k), z = Math.min(14, Math.abs((p.s ?? 1) - (q.s ?? 1)) * 60);
  const X = bx + z, Y = by + z, on = X + Y > 1.2;
  return (<div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, transform: `translate(${p.x}px, ${p.y}px) scale(${p.s ?? 1}) rotate(${p.r ?? 0}deg)`, opacity: p.o ?? 1, filter: on ? `url(#${id})` : undefined, ...style }}>
    {on && <svg width="0" height="0" style={{ position: "absolute" }}><filter id={id} x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation={`${X.toFixed(1)} ${Y.toFixed(1)}`} /></filter></svg>}
    {children}</div>);
};
/** imagem centrada em (x, y) com altura h */
const Foto: React.FC<{ src: string; x: number; y: number; h: number; style?: React.CSSProperties }> = ({ src, x, y, h, style }) => <Img src={S(src)} style={{ position: "absolute", left: x, top: y, height: h, width: "auto", maxWidth: "none", transform: "translate(-50%, -50%)", ...style }} />;

const ouro = (c: PlanoC["cor"]) => `linear-gradient(180deg, ${c.ouro[0]} 8%, ${c.ouro[1]} 48%, ${c.ouro[2]} 88%)`;
/** título que sobe letra por letra de dentro de uma máscara. Largura fixa: `tam` encolhe se passar de `max` */
export const Titulo: React.FC<{ t: string; f: number; y: number; tam: number; fonte?: "Bebas" | "Mont"; cor?: string; grad?: string; brilho?: string; max?: number; esp?: number; passo?: number; x?: number; pronto?: boolean }> = ({ t, f, y, tam, fonte = "Bebas", cor = "#fff", grad, brilho, max = 960, esp = 0, passo = 0.7, x = W / 2, pronto }) => {
  const larg = [...t].reduce((a, c) => a + (fonte === "Bebas" ? (/[.,: ]/.test(c) ? 0.2 : c === "1" ? 0.4 : c === "M" || c === "W" ? 0.52 : 0.41) : (/[.,: iIl]/.test(c) ? 0.33 : 0.74)) + esp, 0); const T = Math.min(tam, max / larg);
  return (<div style={{ position: "absolute", left: x - W, width: W * 2, top: y - T * 0.62, height: T * 1.24, display: "flex", justifyContent: "center", alignItems: "center", fontFamily: fonte, fontWeight: fonte === "Mont" ? 800 : 400, fontSize: T, lineHeight: 1, letterSpacing: `${esp}em`, whiteSpace: "pre", filter: `drop-shadow(0 ${T * 0.03}px ${T * 0.05}px rgba(6,0,24,.85))${brilho ? ` drop-shadow(0 0 ${T * 0.16}px ${brilho})` : ""}` }}>
    {[...t].map((c, i) => { const p = pronto ? 1 : lin(f - i * passo, [0, 11], [0, 1]); return <span key={i} style={{ display: "inline-block", overflow: "hidden", padding: "0.06em 0", opacity: f - i * passo < 0 && !pronto ? 0 : 1 }}><span style={{ display: "inline-block", padding: "0.05em 0 0", transform: `translateY(${(1 - p) * 105}%)`, ...(grad ? { backgroundImage: grad, WebkitBackgroundClip: "text", color: "transparent" } : { color: cor }) }}>{c}</span></span>; })}
  </div>);
};

export const Nevoa: React.FC<{ g: number; cor: string; y: number; o: number; k: number }> = ({ g, cor, y, o, k }) => <>{[0, 1, 2, 3].map((i) => <div key={i} style={{ position: "absolute", left: -500 + i * 420 + Math.sin(g / 50 + i * 2 + k) * 120 - (g * (0.7 + k * 0.5)) % 60, top: y + Math.sin(i * 3 + k + g / 70) * 60, width: 950, height: 460, borderRadius: "50%", opacity: o, background: `radial-gradient(closest-side, ${cor}, transparent)` }} />)}</>;
const Poeira: React.FC<{ g: number; n: number; prof: number; cor: string; dy?: number }> = ({ g, n, prof, cor, dy = 0 }) => <>{Array.from({ length: n }, (_, i) => {
  const v = 0.6 + random(`v${prof}${i}`) * 1.4, x = random(`x${prof}${i}`) * 1200 - 60 + Math.sin(g / 30 + i) * 22 * prof, y = (((random(`y${prof}${i}`) * 2100 - g * v * prof * 1.6 + dy * prof) % 2100) + 2100) % 2100 - 90, r = (1.5 + random(`r${prof}${i}`) * 3) * prof * prof;
  return <div key={i} style={{ position: "absolute", left: x, top: y, width: r * 2, height: r * 2, borderRadius: "50%", background: cor, opacity: (prof > 1.6 ? 0.22 : 0.75) * (0.6 + 0.4 * Math.sin(g / 7 + i * 1.7)), filter: prof > 1.6 ? "blur(5px)" : undefined, boxShadow: prof > 1.6 ? undefined : `0 0 ${r * 4}px ${cor}` }} />; })}</>;
export const Raios: React.FC<{ g: number; cor: string; o: number; y: number }> = ({ g, cor, o, y }) => <div style={{ position: "absolute", left: W / 2 - 1500, top: y - 1500, width: 3000, height: 3000, opacity: o, mixBlendMode: "screen", transform: `rotate(${g * 0.25}deg)`, background: `repeating-conic-gradient(${cor} 0deg 3deg, transparent 7deg 17deg, ${cor} 20deg 21deg, transparent 25deg 31deg)`, WebkitMaskImage: "radial-gradient(closest-side, rgba(0,0,0,.9) 10%, transparent 75%)" }} />;
export const Clarao: React.FC<{ x: number; y: number; w: number; o: number; cor: string }> = ({ x, y, w, o, cor }) => o <= 0.01 ? null : <><div style={{ position: "absolute", left: x - w, top: y - 5, width: w * 2, height: 10, opacity: o, mixBlendMode: "screen", background: `radial-gradient(closest-side, #fff, ${cor} 30%, transparent)`, filter: "blur(1px)" }} /><div style={{ position: "absolute", left: x - w * 0.3, top: y - w * 0.3, width: w * 0.6, height: w * 0.6, opacity: o * 0.6, mixBlendMode: "screen", background: `radial-gradient(closest-side, ${cor}, transparent)` }} /></>;
export const Mundo: React.FC<{ p: PlanoC; g: number; z?: number; dy?: number; escuro?: number }> = ({ p, g, z = 1, dy = 0, escuro = 0 }) => <>
  <Img src={S(`camadas/${p.camada}_fundo0.jpg`)} style={{ position: "absolute", width: W, height: H, transform: `translate(-60px, ${dy * 0.12}px) scale(${1.3 * z + g * 0.0002})`, transformOrigin: "50% 42%" }} />
  <Nevoa g={g} cor={`${p.cor.ceu}66`} y={1350 + dy * 0.3} o={0.75} k={0} /><Poeira g={g} n={34} prof={1} cor="#d9ccff" dy={dy} />
  <AbsoluteFill style={{ background: "#4a22a8", mixBlendMode: "multiply", opacity: Math.min(1, escuro * 1.7) }} /><AbsoluteFill style={{ background: "#07040f", opacity: escuro * 0.55 }} /></>;

/** personagem recortado: `luz` 0 = só contorno, 1 = iluminado; `olhos` 0 a 1 */
export const Heroi: React.FC<{ p: PlanoC; x: number; y: number; h: number; luz: number; olhos: number; r?: number }> = ({ p, x, y, h, luz, olhos, r = 0 }) => <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, transform: `rotate(${r}deg)`, transformOrigin: `${x}px ${y}px` }}>
  <Foto src={`recortes/${p.recorte}_sombra.png`} x={x} y={y} h={h} style={{ filter: "drop-shadow(0 0 40px rgba(140,70,255,.55))" }} />
  {luz > 0 && <Foto src={`recortes/${p.recorte}_cor.png`} x={x} y={y} h={h} style={{ opacity: luz }} />}
  {olhos > 0 && <Foto src={`recortes/${p.recorte}_olhos.png`} x={x} y={y} h={h} style={{ opacity: Math.min(1, olhos), filter: `drop-shadow(0 0 ${26 * olhos}px #ff1e46)` }} />}</div>;
const Estojo: React.FC<{ p: PlanoC; ang?: -22 | 0 | 22; x: number; y: number; h: number; r?: number; brilho?: number }> = ({ p, ang = 0, x, y, h, r = 0, brilho = -1 }) => <div style={{ position: "absolute", left: x, top: y, height: h, transform: `translate(-50%, -50%) rotate(${r}deg)`, filter: `drop-shadow(0 ${h * 0.03}px ${h * 0.04}px rgba(0,0,0,.7)) brightness(1.18) contrast(1.05)` }}>
  <Img src={S(`camadas/${p.camada}_estojo${ang}.png`)} style={{ height: h, width: "auto", maxWidth: "none", display: "block" }} />
  {brilho > -0.5 && brilho < 1.5 && <div style={{ position: "absolute", inset: 0, overflow: "hidden", mixBlendMode: "screen" }}><div style={{ position: "absolute", top: "-20%", height: "140%", width: "26%", left: `${brilho * 100}%`, transform: "rotate(18deg)", background: "linear-gradient(90deg, transparent, rgba(255,255,255,.5), transparent)" }} /></div>}</div>;
const Pilula: React.FC<{ t: string; y: number; f: number; cor: string; tam?: number; x?: number }> = ({ t, y, f, cor, tam = 40, x = W / 2 }) => { const p = lin(f, [0, 10], [0, 1], back); return f < 0 ? null : <div style={{ position: "absolute", left: x, top: y, transform: `translate(-50%, -50%) scale(${p})`, fontFamily: "Mont", fontWeight: 800, fontSize: tam, letterSpacing: "0.06em", color: "#fff", padding: `${tam * 0.42}px ${tam * 0.85}px`, borderRadius: 999, whiteSpace: "nowrap", background: "rgba(12,6,26,.72)", border: `3px solid ${cor}`, boxShadow: `0 0 34px ${cor}88, inset 0 0 18px ${cor}44` }}>{t}</div>; };

// ---------- cenas ----------
const mil = (n: number) => Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ".");
const Gancho: React.FC<{ p: PlanoC; c: CenaC; f: number; g: number }> = ({ p, c, f, g }) => {
  const raio = Math.max(0, 1 - Math.abs(f - 22) / 5) * 0.9 + (f > 22 ? lin(f, [22, 40], [0.55, 0.3]) : 0);
  return <><Mundo p={p} g={g} z={1.08} /><Raios g={g} cor={`${p.cor.b}55`} o={0.5} y={700} />
    <Mov f={f} id="g1" pose={(f) => ({ x: 0, y: lin(f, [0, 60], [0, 20], Easing.linear), s: lin(f, [0, 16], [1.06, 1]) + f * 0.0004 })} style={{ transformOrigin: "50% 25%" }}>
      <Titulo t={c.sobre!} f={f} pronto y={285} tam={64} fonte="Mont" esp={0.08} /><Titulo t={c.texto!} f={f} pronto y={500} tam={430} max={920} grad={c.claro ? `linear-gradient(180deg,#fff 20%,#d9ccff 90%)` : ouro(p.cor)} brilho={c.claro ? `${p.cor.b}aa` : "rgba(255,150,40,.55)"} /></Mov>
    <Mov f={f} id="g2" pose={(f) => ({ x: lin(f, [0, 60], [0, -14], Easing.linear), y: lin(f, [0, 20], [150, 0]), s: 1 + f * 0.0011 })} style={{ transformOrigin: "50% 60%" }}><Heroi p={p} x={545} y={1130} h={1230} luz={raio} olhos={0.85 + 0.15 * Math.sin(f)} /></Mov>
    <Nevoa g={g} cor={`${p.cor.ceu}99`} y={1420} o={0.9} k={1} />
    {!c.semEstojo && <Mov f={f} id="g3" pose={(f) => ({ x: lin(f, [6, 24], [900, 0]), y: lin(f, [6, 60], [120, -14]), r: lin(f, [6, 26], [22, 0], back) })} style={{ transformOrigin: "70% 65%" }}><Estojo p={p} ang={-22} x={800} y={1240} h={700} r={7} brilho={(f - 26) / 18} /></Mov>}</>;
};
const EstojoCena: React.FC<{ p: PlanoC; c: CenaC; f: number; g: number }> = ({ p, c, f }) => {
  const [mx, my, mr] = c.marca ?? [700, 552, 80]; const q = lin(f, [30, 42], [0, 1]);
  return <><Mov f={f} id="e1" pose={(f) => ({ x: 0, y: -58, s: lin(f, [0, 12], [1.3, 1.07]) + f * 0.0008 })} style={{ transformOrigin: "50% 45%" }}><OffthreadVideo muted src={S(c.video!)} startFrom={c.de ?? 0} style={{ width: W, height: H, filter: "contrast(1.08) saturate(1.12)" }} />
    <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0, filter: `drop-shadow(0 0 10px ${p.cor.b})` }}><circle cx={mx} cy={my} r={mr * (1.6 - 0.6 * q)} fill="none" stroke="#fff" strokeWidth={6} opacity={q} strokeDasharray={`${2 * Math.PI * mr * q} 9999`} transform={`rotate(-90 ${mx} ${my})`} /><path d={`M ${mx} ${my - mr} L ${mx} ${my - mr - 90 * q}`} stroke="#fff" strokeWidth={6} opacity={q} /></svg></Mov>
    <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(7,4,15,.5), transparent 22%, transparent 52%, rgba(10,5,24,.93) 68%, rgba(7,4,15,.97))" }} />
    <Pilula t={c.nota!} y={my - mr - 218} x={Math.min(mx, 700)} f={f - 34} cor={p.cor.b} tam={42} />
    <Titulo t={c.sobre!} f={f - 5} y={1345} tam={56} fonte="Mont" esp={0.08} cor="#d9ccff" /><Titulo t={c.texto!} f={f - 9} y={1480} tam={250} brilho={`${p.cor.b}99`} /></>;
};
const Quantos: React.FC<{ p: PlanoC; c: CenaC; f: number; g: number }> = ({ p, c, f, g }) => {
  const n = c.n!, col = 4, vis = Math.min(n, Math.max(0, Math.floor((f - 3) / 3) + 1)), pulo = 1 + 0.14 * Math.exp(-(((f - 3) % 3 + 3) % 3) / 1.2) * (vis < n && f > 3 ? 1 : 0) + 0.25 * Math.exp(-Math.max(0, f - 3 - n * 3) / 4) * (f >= 3 + n * 3 ? 1 : 0);
  return <><Mundo p={p} g={g} z={1.5} dy={-300} escuro={0.1} /><Raios g={g} cor={`${p.cor.b}55`} o={0.45} y={520} />
    <div style={{ position: "absolute", inset: 0, perspective: 1500, perspectiveOrigin: "50% 40%" }}><div style={{ position: "absolute", inset: 0, transformStyle: "preserve-3d", transformOrigin: "50% 60%", transform: `translateY(${40 - f * 0.6}px) rotateX(${lin(f, [0, 75], [30, 20], Easing.linear)}deg) rotateZ(${lin(f, [0, 75], [-9, -4], Easing.linear)}deg)` }}>
      {Array.from({ length: n }, (_, i) => { const e = f - 3 - i * 3, q = lin(e, [0, 9], [0, 1], back); return e < 0 ? null : <div key={i} style={{ position: "absolute", left: 0, top: 0, width: W, height: H, transform: `translateY(${(1 - q) * -260}px) scale(${1 + (1 - q) * 0.9})`, transformOrigin: `${165 + (i % col) * 250}px ${830 + Math.floor(i / col) * 395}px`, opacity: Math.min(1, e / 3 + 0.3) }}><Estojo p={p} x={165 + (i % col) * 250} y={830 + Math.floor(i / col) * 395} h={375} brilho={(f - 42 - (i % col) * 2 - Math.floor(i / col) * 3) / 9} /></div>; })}</div></div>
    <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(14,6,34,.95) 8%, rgba(14,6,34,.72) 27%, transparent 38%, transparent 82%, rgba(7,4,15,.7))" }} />
    <Titulo t={c.sobre!} f={f + 3} y={270} tam={56} fonte="Mont" esp={0.08} cor="#d9ccff" />
    <div style={{ position: "absolute", inset: 0, transform: `scale(${pulo})`, transformOrigin: "50% 445px" }}><Titulo t={String(Math.max(1, vis))} f={0} pronto y={450} tam={380} grad={ouro(p.cor)} brilho="rgba(255,150,40,.5)" /></div>
    <Titulo t={c.texto!} f={f - 14} y={640} tam={64} fonte="Mont" esp={0.04} /></>;
};
const Subida: React.FC<{ p: PlanoC; c: CenaC; f: number; g: number }> = ({ p, c, f, g }) => {
  const ALT = 3400, t0 = 36, t1 = 67, cam = (f: number) => lin(f, [t0, t1], [0, ALT], io), y = cam(f), v = Math.abs(cam(f) - cam(f - 1)), n = c.a!.n * Math.pow(c.b!.n / c.a!.n, lin(f, [t0, t1], [0, 1], io)), topo = f - t1;
  return <><Mundo p={p} g={g} z={1.12} dy={y * 0.9} escuro={0.12} />
    {Array.from({ length: 26 }, (_, i) => <div key={i} style={{ position: "absolute", left: random(`l${i}`) * W, top: ((random(`t${i}`) * 2600 + y * (1 + random(`q${i}`))) % 2600) - 400, width: 3 + random(`w${i}`) * 4, height: 60 + v * 2.2, opacity: Math.min(0.7, v / 160), borderRadius: 9, background: `linear-gradient(180deg, transparent, ${i % 2 ? p.cor.a : p.cor.b}, #fff)` }} />)}
    <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, transform: `translateY(${y}px)` }}>
      <div style={{ position: "absolute", left: 340, width: 400, top: 1330 - lin(f, [t0 - 6, t1 - 2], [16, ALT - 20], io), height: 8000, borderRadius: 40, background: `linear-gradient(90deg, ${p.cor.ouro[2]}00, ${p.cor.ouro[1]}aa 18%, #fff8 50%, ${p.cor.ouro[1]}aa 82%, ${p.cor.ouro[2]}00)`, boxShadow: `0 0 120px ${p.cor.ouro[2]}`, opacity: f > t0 - 6 ? 0.9 : 0 }} />
      <Mov f={f} id="s1" pose={(f) => ({ x: 0, y: lin(f, [0, 12], [-220, 0]), s: lin(f, [0, 12], [1.35, 1]), r: lin(f, [0, 26], [-7, -3]) })} style={{ transformOrigin: "50% 48%" }}><Foto src={p.carta} x={540} y={930} h={730} style={{ borderRadius: 26, filter: "saturate(.55) brightness(.82) drop-shadow(0 30px 40px rgba(0,0,0,.7))" }} /></Mov>
      <div style={{ opacity: lin(f, [t0, t0 + 5], [1, 0], Easing.linear) }}><Titulo t={c.a!.titulo} f={f - 3} y={360} tam={74} fonte="Mont" esp={0.08} /><Titulo t={c.a!.valor} f={f - 7} y={1440} tam={200} /></div>
      <div style={{ position: "absolute", left: 0, top: -ALT, width: W, height: H }}><Clarao x={540} y={930} w={1100} o={lin(topo, [0, 26], [0.9, 0.25]) * (topo >= 0 ? 1 : 0)} cor={p.cor.ouro[1]} /><Raios g={g * 2} cor={`${p.cor.ouro[1]}66`} o={topo > -6 ? 0.8 : 0} y={930} />
        <div style={{ position: "absolute", inset: 0, transform: `scale(${1 + 0.16 * Math.exp(-Math.max(0, topo) / 4) * (topo >= 0 ? 1 : 0)}) rotate(${lin(topo, [0, 30], [0, 3])}deg)`, transformOrigin: "50% 48%" }}><Estojo p={p} x={540} y={930} h={820} brilho={(topo - 5) / 14} /></div></div></div>
    {f >= t0 && <Mov f={f} id="s2" pose={(f) => ({ x: 0, y: 0, s: 1 + 0.2 * Math.exp(-Math.max(0, f - t1) / 4) * (f >= t1 ? 1 : 0) })} style={{ transformOrigin: "50% 350px" }}><Titulo t={`US$ ${mil(n)}`} f={0} pronto y={370} tam={250} max={900} grad={ouro(p.cor)} brilho="rgba(255,150,40,.6)" /></Mov>}
    {topo >= 2 && <><Titulo t={c.b!.titulo} f={topo - 2} y={225} tam={50} fonte="Mont" esp={0.1} /><Pilula t={c.vezes!} y={1455} f={topo - 7} cor={p.cor.ouro[1]} tam={54} /></>}</>;
};
const Olhos: React.FC<{ p: PlanoC; c: CenaC; f: number; g: number }> = ({ p, c, f, g }) => {
  const V = c.vira ?? 60, [px, py, ph] = c.pulo ?? [700, 965, 860], s = f - V;
  const pose = (f: number) => ({ x: lin(f - V, [0, 9], [px, 540]), y: lin(f - V, [0, 9], [py, 1130]), h: lin(f - V, [0, 9], [ph, 1560]) + Math.max(0, f - V - 9) * 3.2 }), q = pose(f), vel = pose(f).h - pose(f - 0.6).h;
  return <>{s < 0 ? <><OffthreadVideo muted src={S(c.video!)} playbackRate={58 / V} style={{ width: W, height: H, filter: "contrast(1.1) saturate(1.1)" }} /><AbsoluteFill style={{ background: `radial-gradient(circle at 60% 48%, transparent 25%, rgba(7,4,15,${lin(f, [V * 0.17, V - 2], [0.1, 0.92], Easing.linear)}) 75%)` }} /><AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(7,4,15,.9), transparent 24%)" }} />
    <Titulo t={c.sobre!} f={f - 4} y={255} tam={150} /></>
    : <><Mundo p={p} g={g} z={1.7} escuro={0.62} /><div style={{ position: "absolute", inset: 0, filter: vel > 6 ? `blur(${Math.min(16, vel / 9)}px)` : undefined }}><Heroi p={p} x={q.x} y={q.y} h={q.h} luz={0} olhos={1} /></div>
      <Nevoa g={g * 2} cor={`${p.cor.b}44`} y={1300} o={0.9} k={1} /><AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(7,4,15,.95) 14%, transparent 44%)" }} />
      <Mov f={s} id="o1" pose={(f) => ({ x: 0, y: 0, s: lin(f, [2, 11], [2.4, 1]) + f * 0.001, o: lin(f, [2, 6], [0, 1]) })} style={{ transformOrigin: "50% 1400px" }}>{c.virada && <Titulo t={c.virada} f={0} pronto y={1400} tam={300} max={890} brilho="rgba(255,30,70,.8)" />}</Mov></>}</>;
};
const Escolha: React.FC<{ p: PlanoC; c: CenaC; f: number; g: number }> = ({ p, c, f, g }) => {
  const lado = (i: number) => { const k = i ? 1 : -1, cor = i ? p.cor.b : p.cor.a, bate = Math.max(0, Math.sin(((f - 22) / 15) * Math.PI)) * (Math.floor((f - 22) / 15) % 2 === i ? 1 : 0) * (f > 22 ? 1 : 0);
    return <Mov key={i} f={f} id={`c${i}`} pose={(f) => ({ x: lin(f, [6 + i * 4, 20 + i * 4], [k * 800, 0], back), y: 0 })}>
      <div style={{ position: "absolute", left: i ? 502 : 72, top: 1060, width: 410, height: 270, borderRadius: 44, transform: `scale(${1 + bate * 0.07}) rotate(${k * 2}deg)`, background: `linear-gradient(160deg, ${cor}, ${cor}66 55%, rgba(12,6,26,.85))`, border: `4px solid ${bate > 0.3 ? "#fff" : cor}`, boxShadow: `0 0 ${50 + bate * 70}px ${cor}aa, inset 0 2px 0 rgba(255,255,255,.4)` }} />
      <div style={{ position: "absolute", inset: 0, transform: `scale(${1 + bate * 0.07}) rotate(${k * 2}deg)`, transformOrigin: `${i ? 707 : 277}px 1195px` }}><Titulo t={c.opcoes![i]} f={0} pronto x={i ? 707 : 277} y={1195} tam={180} max={350} /></div></Mov>; };
  return <><Mundo p={p} g={g} z={1.05} escuro={0.3} /><Raios g={g} cor={`${p.cor.b}44`} o={0.4} y={800} />
    <Mov f={f} id="q1" pose={(f) => ({ x: 0, y: lin(f, [0, 14], [260, 0]), s: 1 + f * 0.0008 })} style={{ transformOrigin: "50% 55%" }}><Heroi p={p} x={550} y={1010} h={1080} luz={lin(f, [4, 24], [0, 0.35], Easing.linear)} olhos={0.88 + 0.12 * Math.sin(f / 5)} /></Mov>
    <Nevoa g={g} cor={`${p.cor.ceu}cc`} y={1330} o={1} k={1} /><AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(7,4,15,.9), transparent 45%)" }} />
    <Titulo t={c.texto!} f={f - 1} y={330} tam={230} max={980} brilho={`${p.cor.b}99`} />{[0, 1].map(lado)}<Pilula t={c.pede!} x={492} y={1400} f={f - 26} cor="#ffffff" tam={34} /></>;
};
const Marca: React.FC<{ p: PlanoC; c: CenaC; f: number; g: number }> = ({ p, c, f, g }) => { const s = lin(f, [0, 14], [0.5, 1], back); return <><Mundo p={p} g={g} z={1.25} escuro={0.45} /><Raios g={g} cor={`${p.cor.b}66`} o={0.6} y={800} />
  <Clarao x={540} y={800} w={900} o={lin(f, [0, 30], [0.9, 0.3])} cor={p.cor.b} />
  {p.logo && <div style={{ position: "absolute", left: 540 - 330, top: 800 - 330, width: 660, height: 660, transform: `scale(${s + f * 0.0012})`, filter: `drop-shadow(0 0 50px ${p.cor.b})` }}><Img src={S(p.logo)} style={{ width: 660, height: 660, objectFit: "contain" }} /><div style={{ position: "absolute", inset: 0, mixBlendMode: "screen", WebkitMaskImage: `url(${S(p.logo)})`, WebkitMaskSize: "contain", WebkitMaskRepeat: "no-repeat", WebkitMaskPosition: "center", background: `linear-gradient(110deg, transparent ${f * 6 - 40}%, rgba(255,255,255,.85) ${f * 6 - 25}%, transparent ${f * 6 - 10}%)` }} /></div>}
  <Titulo t={c.texto!} f={f - 6} y={1250} tam={150} />{c.sub && <Titulo t={c.sub} f={f - 11} y={1375} tam={46} fonte="Mont" esp={0.05} cor="#d9ccff" />}</>; };
const CENAS = { gancho: Gancho, estojo: EstojoCena, quantos: Quantos, subida: Subida, olhos: Olhos, escolha: Escolha, marca: Marca, evolucao: Evolucao, sombra: Sombra, frio: Frio, plateia: Plateia, ...VIAGEM };

/** legenda da fala: um bloco por vez, centro em y 1300; o bloco `forte` cresce */
const LegendaV: React.FC<{ l: Legenda[]; g: number; cor: string }> = ({ l, g, cor }) => { const b = l.find((x) => g >= x.ini && g < x.fim); if (!b) return null; const e = g - b.ini, q = lin(e, [0, 6], [0, 1], back);
  return <div style={{ position: "absolute", left: 90, width: 828 + 72, top: 1300, transform: `translateY(-50%) scale(${0.82 + 0.18 * q})`, opacity: Math.min(1, 0.35 + e / 3), textAlign: "center", lineHeight: 1, color: "#fff", WebkitTextStroke: b.forte ? "14px #0a0418" : "12px #0a0418", paintOrder: "stroke fill", fontFamily: b.forte ? "Bebas" : "Mont", fontWeight: b.forte ? 400 : 800, fontSize: b.forte ? Math.min(170, 820 / (b.t.length * 0.41)) : 64, textShadow: b.forte ? `0 0 46px ${cor}` : "0 6px 18px rgba(0,0,0,.7)" }}>{b.t}</div>; };

/** golpes de câmera: início de cada cena e viradas internas */
export const golpes = (p: PlanoC) => p.cenas.flatMap((c) => [[c.inicio, 0.6], ...(c.tipo === "gancho" ? [[c.inicio + 22, 1]] : []), ...(c.tipo === "quantos" ? [[c.inicio + 3 + c.n! * 3, 0.8]] : []), ...(c.tipo === "subida" ? [[c.inicio + 67, 1.3]] : []), ...(c.tipo === "olhos" ? [[c.inicio + (c.vira ?? 60), 1.5]] : []), ...(c.tipo === "evolucao" ? [[c.inicio + (c.marcos ?? [70, 125])[0], 0.7], [c.inicio + (c.marcos ?? [70, 125])[1] + 38, 1.3]] : []), ...(c.tipo === "sombra" ? [[c.inicio + (c.vira ?? 78), 1.4]] : []), ...(c.tipo === "frio" ? [[c.inicio + (c.vira ?? 86), 0.6]] : []), ...(c.tipo in VIAGEM ? (c.viras ?? []).map((v) => [c.inicio + v, 0.55]) : [])]);
export const Cinema: React.FC<{ plano: PlanoC }> = ({ plano: p }) => {
  const g = useCurrentFrame(), i = p.cenas.findIndex((c) => g < c.inicio + c.dur), c = p.cenas[i < 0 ? p.cenas.length - 1 : i], f = g - c.inicio, C = CENAS[c.tipo], fim = c.inicio + c.dur - g;
  let tr = 0, cl = 0; for (const [q, k] of golpes(p)) if (g >= q && q > 0) { tr += k * Math.exp(-(g - q) / 4.5); cl += k * Math.exp(-(g - q) / 2.2); }
  const sai = fim <= 4 && g < p.total - 5 ? (5 - fim) / 4 : 0, ent = f < 7 && g > 7 ? 1 - lin(f, [0, 7], [0, 1]) : 0;
  const z = 1.035 + tr * 0.036 + sai * sai * 0.22 + ent * 0.14;
  return (<AbsoluteFill style={{ background: "#07040f", overflow: "hidden" }}>{p.som && <Audio src={S(p.som)} />}
    <AbsoluteFill style={{ transform: `translate(${Math.sin(g * 2.9) * tr * 11 + Math.sin(g / 21) * 5}px, ${Math.cos(g * 3.7) * tr * 13 + Math.cos(g / 26) * 6}px) rotate(${Math.sin(g * 2.3) * tr * 0.35}deg) scale(${z})`, filter: sai + ent > 0.05 ? `blur(${(sai * 9 + ent * 8).toFixed(1)}px)` : undefined }}>
      <Sequence from={c.inicio} durationInFrames={c.dur} key={i}><C p={p} c={c} f={f} g={g} /></Sequence></AbsoluteFill>
    <Hud p={p} c={c} f={f} />
    {p.legendas && <LegendaV l={p.legendas} g={g} cor={p.cor.b} />}
    <Poeira g={g} n={9} prof={2.3} cor={p.cor.b} />
    <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 45%, #fff, ${p.cor.b})`, opacity: Math.min(0.32, cl * 0.24), mixBlendMode: "screen" }} />
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 46%, transparent 62%, rgba(4,2,10,.6) 112%)" }} />
    <AbsoluteFill style={{ backgroundImage: `url(${S("camadas/grao.png")})`, backgroundPosition: `${Math.floor(random(`a${g}`) * 640)}px ${Math.floor(random(`b${g}`) * 640)}px`, mixBlendMode: "overlay", opacity: 0.13 }} />
  </AbsoluteFill>);
};

/** capa própria (não é quadro do vídeo): tudo que importa fica entre y 240 e 1680, o corte 3:4 da grade */
export const CapaCinema: React.FC<{ plano: PlanoC }> = ({ plano: p }) => <AbsoluteFill style={{ background: "#07040f", overflow: "hidden" }}>
  <Mundo p={p} g={40} z={1.3} /><Raios g={12} cor={`${p.cor.b}77`} o={0.7} y={820} />
  <Heroi p={p} x={500} y={900} h={1250} luz={0.12} olhos={1} /><Clarao x={440} y={820} w={620} o={0.55} cor="#ff2a50" />
  <Nevoa g={40} cor={`${p.cor.ceu}aa`} y={1380} o={0.9} k={1} />{!p.capa.semEstojo && <Estojo p={p} ang={-22} x={800} y={930} h={760} r={8} brilho={0.55} />}
  <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(7,4,15,.96) 14%, rgba(7,4,15,.7) 26%, transparent 42%)" }} />
  <Titulo t={p.capa.sobre} f={0} pronto y={1310} tam={60} fonte="Mont" esp={0.08} /><Titulo t={p.capa.valor} f={0} pronto y={1490} tam={420} max={1010} grad={p.capa.claro ? "linear-gradient(180deg,#fff 20%,#d9ccff 90%)" : ouro(p.cor)} brilho={p.capa.claro ? "rgba(255,30,70,.8)" : "rgba(255,140,30,.7)"} />
  <AbsoluteFill style={{ backgroundImage: `url(${S("camadas/grao.png")})`, mixBlendMode: "overlay", opacity: 0.12 }} /></AbsoluteFill>;
