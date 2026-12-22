// Cenas de explicação do acabamento cinema: evolução, sombra, frio e plateia. Recebem as peças de Cinema.tsx para não duplicar código.
import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, random, staticFile } from "remotion";
import { Heroi, Mov, Mundo, Nevoa, Raios, Titulo, Clarao, lin, back, W, H, type CenaC, type PlanoC } from "./Cinema";
type Pr = { p: PlanoC; c: CenaC; f: number; g: number };
const reta = Easing.linear, LED = "#ff1e46";

/** silhueta de pessoa: pés em (x, y), altura h */
export const Pessoa: React.FC<{ x: number; y: number; h: number; cor?: string; olhos?: number; style?: React.CSSProperties }> = ({ x, y, h, cor = "#0a0518", olhos = 0, style }) => <svg viewBox="0 0 200 500" style={{ position: "absolute", left: x - h * 0.2, top: y - h, width: h * 0.4, height: h, overflow: "visible", ...style }}>
  <path fill={cor} d="M100 8c24 0 38 19 38 43 0 20-9 36-21 43v12c34 5 53 17 58 47l13 122c2 14-16 19-20 5l-19-96-3 92 7 204c1 16-34 16-36 0l-14-176h-6L83 480c-2 16-37 16-36 0l7-204-3-92-19 96c-4 14-22 9-20-5l13-122c5-30 24-42 58-47V94C71 87 62 71 62 51 62 27 76 8 100 8z" />
  {olhos > 0 && [82, 118].map((k) => <ellipse key={k} cx={k} cy={50} rx={8} ry={5 * olhos} fill={LED} style={{ filter: `drop-shadow(0 0 9px ${LED})` }} />)}</svg>;

/** a → b → troca → c. Cada fase: nome e peso no alto, figura no centro */
export const Evolucao: React.FC<Pr> = ({ p, c, f, g }) => {
  const [t1, t2] = c.marcos ?? [70, 125], fs = c.fases!, tr = t2 + 38, k = f < t1 ? 0 : f < tr ? 1 : 2, e = f - [0, t1, tr][k], a = fs[k];
  const some = k === 1 ? lin(f, [t2, t2 + 14], [0, 1]) : 0, gira = k === 1 ? lin(f, [t2 + 8, tr], [0, 1], Easing.in(Easing.cubic)) : 0;
  const Fig = (i: number, x: number, y: number, h: number, br = 1) => fs[i].img === "heroi" ? <Heroi p={p} x={x} y={y} h={h * 1.12} luz={0.92} olhos={0.6} /> : <Img src={staticFile(fs[i].img)} style={{ position: "absolute", left: x - h / 2, top: y - h / 2, width: h, height: h, filter: `brightness(${br}) drop-shadow(0 0 46px ${p.cor.b}cc) drop-shadow(0 26px 30px rgba(0,0,0,.6))` }} />;
  return <><Mundo p={p} g={g} z={1.15 + k * 0.18} dy={-k * 160} escuro={0.2} /><Raios g={g} cor={`${p.cor.b}55`} o={0.45 + gira * 0.5} y={850} />
    {k === 0 && <Nevoa g={g * 3} cor={`${p.cor.b}66`} y={760} o={0.9} k={2} />}
    <Mov f={f} id={`v${k}`} pose={(f) => { const q = f - [0, t1, tr][k]; return { x: [Math.sin(f / 13) * 26, lin(q, [0, 14], [760, 0]), 0][k], y: Math.sin(f / 11) * 16, s: k === 2 ? lin(q, [0, 14], [0.55, 1], back) + lin(q, [28, 38], [0, 0.14], back) + q * 0.0012 : lin(q, [0, 12], [1.25, 1]) + q * 0.0012 }; }} style={{ transformOrigin: "50% 45%" }}>
      {k === 1 && some > 0 ? <div style={{ position: "absolute", inset: 0, transform: `rotate(${gira * 540}deg) scale(${1 - gira * 0.45})`, transformOrigin: "540px 850px" }}>{Fig(1, 540 - some * 240, 910 - some * 60, 760 - some * 290, 1 + gira)}
        <div style={{ position: "absolute", left: 540 + some * 240 - 150, top: 850 - 210, width: 300, height: 420, borderRadius: 26, opacity: some, background: `linear-gradient(150deg, ${p.cor.a}, #17123a)`, border: "5px solid #fff", boxShadow: `0 0 60px ${p.cor.a}` }}><div style={{ position: "absolute", inset: 0, display: "grid", placeItems: "center", color: "#fff", fontFamily: "Bebas", fontSize: 240 }}>?</div></div></div> : Fig(k, 540, 910, k === 2 ? 720 : 760)}</Mov>
    <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(10,5,24,.88) 6%, transparent 32%, transparent 58%, rgba(7,4,15,.85) 80%)" }} />
    <Clarao x={540} y={850} w={1100} o={k ? lin(e, [0, 22], [0.95, 0]) : 0} cor={p.cor.b} />
    <Titulo key={`n${k}`} t={some > 0.3 ? c.troca! : a.nome} f={some > 0.3 ? f - t2 - 4 : e + (k ? 0 : 12)} y={330} tam={some > 0.3 ? 210 : 250} brilho={`${p.cor.b}bb`} />
    {some < 0.3 && <Titulo key={`k${k}`} t={a.peso} f={e - 8} y={490} tam={66} fonte="Mont" cor="#d9ccff" />}</>;
};

/** a sombra da pessoa cresce na parede e vira o personagem */
export const Sombra: React.FC<Pr> = ({ p, c, f, g }) => {
  const v = c.vira ?? 78, s = f - v, sx = lin(f, [0, v], [300, 610], reta), cresce = lin(f, [0, v], [0.78, 1.06], reta), fl = 0.94 + 0.06 * Math.sin(g * 1.9) * (random(`l${g >> 2}`) > 0.6 ? 1 : 0.2);
  return <><AbsoluteFill style={{ background: "linear-gradient(180deg, #1b1146 0%, #2c1a66 62%, #120a2c 62.2%, #0a0618 100%)" }} />
    {Array.from({ length: 13 }, (_, r) => <div key={r} style={{ position: "absolute", left: 0, right: 0, top: r * 92, height: 3, background: "rgba(5,2,18,.45)" }} />)}
    {Array.from({ length: 78 }, (_, i) => <div key={i} style={{ position: "absolute", left: (i % 6) * 196 - (Math.floor(i / 6) % 2 ? 98 : 0), top: Math.floor(i / 6) * 92, width: 3, height: 92, background: "rgba(5,2,18,.38)" }} />)}
    <AbsoluteFill style={{ mixBlendMode: "screen", opacity: fl, background: `radial-gradient(ellipse 62% 44% at ${sx / 10.8}% 37%, rgba(255,214,140,.85), rgba(255,170,90,.34) 48%, transparent 76%)` }} />
    {s < 0 ? <div style={{ position: "absolute", inset: 0, transform: `translateX(${sx - 540}px) scale(${cresce}) skewX(${-5 + Math.sin(f / 8) * 2.5}deg)`, transformOrigin: "540px 1190px", filter: "blur(5px)", opacity: 0.93 }}><Pessoa x={540} y={1190} h={900 + Math.abs(Math.sin(f / 5)) * 14} cor="#0b0422" /></div>
      : <Mov f={s} id="b1" pose={(f) => ({ x: lin(f, [0, 12], [70, 0]), y: 0, s: lin(f, [0, 12], [0.72, 1], back) + Math.max(0, f - 12) * 0.0016 })} style={{ transformOrigin: "50% 60%" }}><Heroi p={p} x={550} y={760} h={1080} luz={0} olhos={lin(s, [6, 14], [0, 1]) * (s > 40 && s < 44 ? 0.1 : 1)} /></Mov>}
    <Pessoa x={lin(f, [0, c.dur], [210, 390], reta)} y={1760 + Math.abs(Math.sin(f / 5)) * -10} h={620} cor="#05020e" style={{ filter: "drop-shadow(-6px -5px 0 rgba(255,196,120,.55))", transform: s > 0 ? `translateX(${lin(s, [2, 12], [0, -70])}px) rotate(${lin(s, [2, 12], [0, -7])}deg)` : undefined }} />
    <Nevoa g={g} cor={`${p.cor.ceu}aa`} y={1560} o={0.8} k={1} /><AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(7,4,15,.8), transparent 32%)" }} />
    {s >= 0 && <Titulo t={c.virada!} f={s - 5} y={270} tam={230} max={940} brilho="rgba(255,30,70,.75)" />}</>;
};

/** temperatura cai, gelo fecha nas bordas e olhos abrem no canto */
export const Frio: React.FC<Pr> = ({ p, c, f, g }) => {
  const n = lin(f, [14, 74], [c.a!.n, c.b!.n], io2), q = lin(f, [14, 80], [0, 1], reta), olho = f - (c.vira ?? 86), pisca = olho > 24 && olho < 28 ? 0.05 : 1;
  return <><AbsoluteFill style={{ background: `linear-gradient(180deg, ${mix(q)} 0%, #0a0a24 64%, #05040f 100%)` }} />
    <div style={{ position: "absolute", left: 90, top: 900, width: 330, height: 430, border: "16px solid #0a0a20", background: "linear-gradient(180deg,#30509a,#8fb4ff55)", boxShadow: "0 0 90px rgba(120,170,255,.45)" }}><div style={{ position: "absolute", left: 143, top: 0, bottom: 0, width: 12, background: "#0a0a20" }} /><div style={{ position: "absolute", top: 193, left: 0, right: 0, height: 12, background: "#0a0a20" }} /></div>
    <div style={{ position: "absolute", left: 0, top: 1330, width: W, height: 600, background: "linear-gradient(100deg, rgba(130,175,255,.26), transparent 52%)", clipPath: "polygon(8% 0, 40% 0, 86% 100%, 14% 100%)" }} />
    <Mov f={f} id="f2" pose={(f) => ({ x: 0, y: 0, s: 1 + Math.max(0, f - (c.vira ?? 86)) * 0.0028 })} style={{ transformOrigin: "70% 55%" }}><div style={{ opacity: lin(olho, [-26, 6], [0, 1], reta) }}><Heroi p={p} x={735} y={1130} h={880} luz={0} olhos={lin(olho, [0, 7], [0, 1]) * pisca} /></div></Mov>
    {Array.from({ length: 46 }, (_, i) => <div key={i} style={{ position: "absolute", left: random(`a${i}`) * W + Math.sin(g / 20 + i) * 26, top: (random(`b${i}`) * 2000 + g * (1.6 + random(`c${i}`) * 3)) % 2000 - 40, width: 5 + random(`d${i}`) * 9, height: 5 + random(`d${i}`) * 9, borderRadius: "50%", background: "#dcebff", opacity: q * 0.8, filter: i % 4 ? undefined : "blur(3px)" }} />)}
    <AbsoluteFill style={{ opacity: q, boxShadow: "inset 0 0 190px 50px rgba(190,222,255,.6)" }} />
    <Mov f={f} id="f1" pose={(f) => ({ x: 0, y: 0, s: lin(f, [0, 10], [1.25, 1]) })} style={{ transformOrigin: "50% 22%" }}><Titulo t={`${n.toFixed(0)}°C`} f={0} pronto y={470} tam={440} max={900} grad={`linear-gradient(180deg,#fff 10%, ${q > 0.5 ? "#9cc6ff" : "#ffd9a8"} 60%, ${q > 0.5 ? "#4d86ff" : "#ff9a5a"} 92%)`} brilho="rgba(120,175,255,.7)" /></Mov><Titulo t={c.sobre!} f={f + 6} y={225} tam={58} fonte="Mont" esp={0.06} cor="#e6efff" /></>;
};
const io2 = Easing.bezier(0.5, 0, 0.3, 1), mix = (q: number) => `rgb(${interpolate(q, [0, 1], [84, 22])},${interpolate(q, [0, 1], [52, 44])},${interpolate(q, [0, 1], [70, 112])})`;

/** pessoas em fila: uma a uma acendem os olhos, com o personagem atrás */
export const Plateia: React.FC<Pr> = ({ p, c, f, g }) => {
  const xs = [540, 250, 830, 60, 1020], v0 = c.vira ?? 24;
  return <><Mundo p={p} g={g} z={1.5} escuro={0.5} /><Raios g={g} cor={`${LED}33`} o={lin(f, [v0, 80], [0, 0.7], reta)} y={760} />
    <Mov f={f} id="p1" pose={(f) => ({ x: 0, y: lin(f, [0, 16], [220, 0]), s: 1 + f * 0.0022 })} style={{ transformOrigin: "50% 50%" }}><Heroi p={p} x={545} y={760} h={1080} luz={0} olhos={1} /></Mov>
    <Nevoa g={g * 2} cor={`${p.cor.ceu}cc`} y={1180} o={1} k={1} />
    {[4, 3, 2, 1, 0].map((i) => { const s = f - v0 - i * 11; return <div key={i} style={{ position: "absolute", inset: 0, transform: `translateY(${lin(f - i * 2, [0, 14], [420, 0]) + Math.exp(-Math.max(0, s) / 3) * (s >= 0 ? -26 : 0)}px)` }}><Pessoa x={xs[i]} y={2010 - (i > 2 ? 60 : 0)} h={i ? (i > 2 ? 560 : 640) : 720} cor={i > 2 ? "#110828" : "#070314"} olhos={lin(s, [0, 5], [0, 1])} style={{ filter: s >= 0 ? `drop-shadow(0 0 22px ${p.cor.b})` : `drop-shadow(0 -4px 0 ${p.cor.ceu})` }} /></div>; })}
  </>;
};
export const _ = H;
