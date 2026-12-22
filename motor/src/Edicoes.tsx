import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, staticFile } from "remotion";
import { CX, CY, Cena, FONTE, Frase, RET, corpo, lin, passoEm } from "./Filme";

// ---------- temas: mudam a cor e o acabamento do filme inteiro ----------
export type Tema = { papel: string; tinta: string; ancora: string; filtro: string; claro: boolean };
export const TEMAS: Record<string, Tema> = {
  papel: { papel: "#ebe6dc", tinta: "#262a31", ancora: "#23272e", filtro: "none", claro: true },
  noite: { papel: "#17131f", tinta: "#f6f1ff", ancora: "#0e0b14", filtro: "brightness(.42) saturate(.55) contrast(1.15)", claro: false },
  retro: { papel: "#e7d3a8", tinta: "#3a2413", ancora: "#2b2019", filtro: "sepia(.55) saturate(1.25) contrast(1.05)", claro: true },
  revista: { papel: "#f2f0ea", tinta: "#111111", ancora: "#111111", filtro: "grayscale(1) contrast(1.35) brightness(1.08)", claro: true },
};
export const Acabamento: React.FC<{ tema: string; acento: string }> = ({ tema, acento }) => {
  if (tema === "noite") return <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 47%, ${acento}00 28%, ${acento}2e 78%, ${acento}55 100%)`, mixBlendMode: "screen" }} />;
  if (tema === "retro") return <AbsoluteFill style={{ background: "repeating-linear-gradient(0deg, rgba(40,20,5,.13) 0 2px, transparent 2px 6px), radial-gradient(circle at 50% 47%, transparent 45%, rgba(50,25,5,.45) 100%)" }} />;
  if (tema === "revista") return <AbsoluteFill style={{ backgroundImage: "radial-gradient(rgba(0,0,0,.20) 1.4px, transparent 1.7px)", backgroundSize: "9px 9px" }} />;
  return null;
};

// ---------- transições: a cena nova entra POR CIMA da anterior, em TR quadros ----------
export const TR = 8;
export const entrada = (tipo: string | undefined, f: number): React.CSSProperties => {
  if (!tipo || tipo === "corte" || f >= TR) return {};
  const p = interpolate(f, [0, TR], [0, 1], { easing: Easing.out(Easing.exp), extrapolateRight: "clamp" }); const r = 1 - p;
  if (tipo === "empurra") return { transform: `translateX(${r * 1080}px)`, filter: `blur(${r * 14}px)` };
  if (tipo === "sobe") return { transform: `translateY(${r * 1920}px)`, filter: `blur(${r * 14}px)` };
  if (tipo === "zoom") return { transform: `scale(${1 + r * 1.6})`, opacity: Math.min(1, p * 1.6), filter: `blur(${r * 12}px)` };
  if (tipo === "varre") return { clipPath: `polygon(0 0, ${p * 135}% 0, ${p * 135 - 35}% 100%, 0 100%)` };
  if (tipo === "iris") return { clipPath: `circle(${p * 112}% at 50% 47%)` };
  if (tipo === "gira") return { transform: `rotate(${r * -28}deg) scale(${1 + r * 0.9})`, opacity: Math.min(1, p * 1.6), filter: `blur(${r * 9}px)` };
  return {};
};
export const camera = (tipo: string | undefined, f: number, dur: number): React.CSSProperties => {
  const u = Math.min(1, f / dur); const o = `${CX}px ${CY}px`;
  if (tipo === "aproxima") return { transform: `scale(${1 + 0.07 * u})`, transformOrigin: o };
  if (tipo === "afasta") return { transform: `scale(${1.08 - 0.08 * u})`, transformOrigin: o };
  if (tipo === "mao") return { transform: `scale(1.04) translate(${Math.sin(f / 9) * 7 + Math.sin(f / 4.3) * 2}px, ${Math.cos(f / 11) * 8}px) rotate(${Math.sin(f / 17) * 0.45}deg)`, transformOrigin: o };
  if (tipo === "soco") return { transform: `scale(${1 + 0.09 * Math.exp(-f / 3.5)})`, transformOrigin: o };
  return {};
};

// ---------- carta ou objeto recortado, com sombra ----------
const Carta: React.FC<{ src: string; w?: number; css?: React.CSSProperties }> = ({ src, w = RET.w, css }) => (
  <Img src={staticFile(src)} style={{ position: "absolute", width: w, height: w * RET.h / RET.w, left: CX - w / 2, top: CY - (w * RET.h / RET.w) / 2, borderRadius: w * 0.046, boxShadow: "18px 26px 36px rgba(0,0,0,.42)", ...css }} />
);
type P = { c: Cena; f: number; t: Tema; acento: string };
const Chao: React.FC<{ nome?: string; t: Tema }> = ({ nome, t }) => (
  <AbsoluteFill style={{ background: t.papel }}>{nome && <Img src={staticFile(`texturas/${nome}.jpg`)} style={{ width: 1080, height: 1920, filter: t.filtro }} />}</AbsoluteFill>
);

// CINÉTICA: uma palavra por vez, enorme, cada uma com seu movimento
const Cinetica: React.FC<P> = ({ c, f, t, acento }) => {
  const ps = c.passos!; const i = passoEm(ps, f); const p = ps[i]; const g = f - ps.slice(0, i).reduce((s, x) => s + x.q, 0);
  const fundo = p.fundoCor === "acento" ? acento : p.fundoCor === "tinta" ? t.tinta : t.papel;
  const cor = p.fundoCor === "acento" ? "#fff" : p.fundoCor === "tinta" ? t.papel : t.tinta;
  const z = i === 0 ? 1 : lin(g, 0, 6, 0, 1); // a 1ª palavra já nasce pronta: é o quadro 0
  const mov = [`scale(${0.7 + 0.3 * z})`, `translateY(${(1 - z) * 170}px)`, `scale(${1.5 - 0.5 * z})`, `translateX(${(1 - z) * -240}px)`][i % 4];
  const e = p.e ?? "forte"; const linhas = p.t!.split("\n");
  return (<AbsoluteFill style={{ background: fundo }}><div style={{ position: "absolute", left: 0, width: 1080, top: CY, transform: `translateY(-50%)`, textAlign: "center", color: cor }}>
    <div style={{ transform: mov, opacity: Math.min(1, 0.45 + z) }}>{linhas.map((l, k) => <div key={k} style={{ ...FONTE[e], fontSize: corpo(l, e, 430, 940), lineHeight: 0.98, whiteSpace: "nowrap" }}>{l}</div>)}</div></div></AbsoluteFill>);
};

// PILHA: cartas caem uma sobre a outra, com o tranco de stop motion
const Pilha: React.FC<P> = ({ c, f, t, acento }) => {
  const ps = c.passos!; let ini = 0;
  return (<AbsoluteFill><Chao nome={c.fundo} t={t} />
    {ps.map((p, i) => { const g = f - ini; ini += p.q; if (g < 0) return null;
      const s = i === 0 && g < 1 ? 1 : lin(g, 0, 5, 1.55, 1); const ult = i === ps.length - 1; const giro = ult ? 0 : [-9, 7, -4, 11, -12, 5][i % 6];
      return <Carta key={i} src={p.carta ?? p.img!} css={{ transform: `translate(${ult ? 0 : [-38, 46, 22, -52, 30, -20][i % 6]}px, ${ult ? 0 : [18, -26, 34, -12, -30, 24][i % 6]}px) rotate(${giro}deg) scale(${s})`, opacity: i === 0 ? 1 : Math.min(1, g / 2 + 0.4) }} />; })}
    <Frase linhas={c.linhas ?? []} cor={t.tinta} max={820} f={f} risco={c.risco} acento={acento} cy={CY - RET.h / 2 - 150} /></AbsoluteFill>);
};

// ESTEIRA: a câmera corre de uma carta para a outra e para em cada uma
const Esteira: React.FC<P> = ({ c, f, t, acento }) => {
  const ps = c.passos!; const i = passoEm(ps, f); const g = f - ps.slice(0, i).reduce((s, x) => s + x.q, 0); const V = 760;
  const pos = i === 0 ? 0 : i - 1 + interpolate(g, [0, 9], [0, 1], { easing: Easing.inOut(Easing.cubic), extrapolateRight: "clamp" });
  const vel = i > 0 && g < 9 ? Math.sin((g / 9) * Math.PI) : 0;
  return (<AbsoluteFill><Chao nome={c.fundo} t={t} />
    <div style={{ position: "absolute", left: 0, top: CY - 3, width: 1080, height: 6, background: acento, opacity: 0.8 }} />
    {ps.map((p, k) => { const d = k - pos; if (Math.abs(d) > 1.6) return null;
      return <div key={k} style={{ position: "absolute", inset: 0, transform: `translateX(${d * V}px)`, filter: vel > 0.2 ? `blur(${vel * 5}px)` : undefined }}>
        <Carta src={p.carta ?? p.img!} css={{ transform: `scale(${1 - 0.2 * Math.min(1, Math.abs(d))})`, filter: `brightness(${1 - 0.4 * Math.min(1, Math.abs(d))})` }} /></div>; })}
    <Frase linhas={c.linhas ?? []} cor={t.tinta} max={820} f={f} risco={c.risco} acento={acento} cy={CY - RET.h / 2 - 150} />
    {g >= (i ? 8 : 0) && ps[i].rotulo && <Frase linhas={[{ t: ps[i].rotulo!, tam: "p" }]} cor={t.tinta} max={820} f={f} acento={acento} cy={CY + RET.h / 2 + 95} />}
  </AbsoluteFill>);
};

// DIVIDIDA: duelo A x B em diagonal; as metades entram pelos lados
const Dividida: React.FC<P> = ({ c, f, t, acento }) => {
  const z = lin(f, 0, 9); const lado = (x: NonNullable<Cena["a"]>, dir: number, cor: string) => (
    <AbsoluteFill style={{ background: cor, clipPath: dir < 0 ? "polygon(0 0, 100% 0, 100% 41%, 0 53%)" : "polygon(0 53%, 100% 41%, 100% 100%, 0 100%)", transform: `translateX(${(1 - z) * dir * 1080}px)` }}>
      <Carta src={x.carta} w={452} css={{ top: dir < 0 ? 215 : 1010, left: dir < 0 ? 110 : 518, transform: `rotate(${dir * 4}deg)` }} />
      <div style={{ position: "absolute", top: dir < 0 ? 430 : 1235, left: dir < 0 ? 610 : 60, width: 420, textAlign: "center", color: "#fff" }}>
        <div style={{ ...FONTE.forte, fontSize: corpo(x.nome, "forte", 92, 410), whiteSpace: "nowrap" }}>{x.nome}</div>
        <div style={{ ...FONTE.italico, fontSize: corpo(x.rotulo, "italico", 44, 400), marginTop: 8, whiteSpace: "nowrap", opacity: 0.9 }}>{x.rotulo}</div></div>
    </AbsoluteFill>);
  const v = lin(f, 9, 15, 2.4, 1);
  return (<AbsoluteFill style={{ background: t.ancora }}>{lado(c.a!, -1, c.a!.cor ?? "#c8452e")}{lado(c.b!, 1, c.b!.cor ?? "#2c6fb0")}
    {f >= 9 && <div style={{ position: "absolute", left: CX - 95, top: CY - 95, width: 190, height: 190, borderRadius: "50%", background: "#fff", color: "#15171c", display: "flex", alignItems: "center", justifyContent: "center", ...FONTE.italico, fontSize: 96, transform: `scale(${v})`, boxShadow: `0 0 0 12px ${acento}` }}>{c.meio ?? "x"}</div>}
  </AbsoluteFill>);
};

// MERGULHO: a carta inteira aparece e a câmera entra num detalhe dela
const Mergulho: React.FC<P> = ({ c, f, t, acento }) => {
  const [x, y] = c.foco ?? [0.5, 0.3]; const a = c.dur * 0.3; const u = interpolate(f, [a, a + 14], [0, 1], { easing: Easing.inOut(Easing.cubic), extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const z = 1 + u * ((c.vezes ?? 3) - 1) + u * 0.004 * Math.max(0, f - a - 14); const px = (x - 0.5) * RET.w, py = (y - 0.5) * RET.h;
  return (<AbsoluteFill><Chao nome={c.fundo} t={t} />
    <div style={{ position: "absolute", inset: 0, transformOrigin: `${CX}px ${CY}px`, transform: `scale(${z}) translate(${-px * u}px, ${-py * u}px)` }}><Carta src={c.carta!} /></div>
    {/* faixa atrás do texto: legível sobre qualquer arte */}
    <div style={{ position: "absolute", left: 0, right: 0, top: 1330, display: "flex", justifyContent: "center" }}>
      <div style={{ position: "relative", background: t.ancora, borderLeft: `14px solid ${acento}`, padding: "20px 44px", color: "#f8f5ee" }}>{(c.linhas ?? []).map((l, i) => <div key={i} style={{ ...FONTE[l.e ?? "forte"], fontSize: corpo(l.t, l.e ?? "forte", 78, 800), lineHeight: 1.1, whiteSpace: "nowrap", visibility: f >= (l.em ?? 0) ? "visible" : "hidden" }}>{l.t}</div>)}</div></div>
  </AbsoluteFill>);
};

// RANKING: número gigante + carta; cada passo é uma posição
const Ranking: React.FC<P> = ({ c, f, t, acento }) => {
  const ps = c.passos!; const i = passoEm(ps, f); const g = f - ps.slice(0, i).reduce((s, x) => s + x.q, 0); const p = ps[i]; const s = i === 0 ? 1 : lin(g, 0, 6, 0.6, 1);
  return (<AbsoluteFill><Chao nome={c.fundo} t={t} />
    <div style={{ position: "absolute", left: 60, top: 250, ...FONTE.italico, fontSize: 420, lineHeight: 1, color: acento, transformOrigin: "0 50%", transform: `scale(${s})` }}>{p.n ?? ps.length - i}</div>
    <Carta src={p.carta ?? p.img!} css={{ left: CX - 180, top: 560, transform: `translateX(${(1 - (i === 0 ? 1 : lin(g, 0, 8))) * 700}px) rotate(3deg)` }} />
    <Frase linhas={[{ t: p.rotulo ?? "", tam: "m" }]} cor={t.tinta} max={860} f={f} acento={acento} cy={1450} /></AbsoluteFill>);
};

export const EDICOES: Record<string, React.FC<P>> = { cinetica: Cinetica, pilha: Pilha, esteira: Esteira, dividida: Dividida, mergulho: Mergulho, ranking: Ranking };
