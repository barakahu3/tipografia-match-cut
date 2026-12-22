import React from "react";
import { AbsoluteFill, Audio, Easing, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Acabamento, EDICOES, TEMAS, TR, camera, entrada } from "./Edicoes";

// ---------- dados ----------
export type Linha = { t: string; e?: "forte" | "italico" | "serifada" | "mao" | "mono"; tam?: "g" | "m" | "p"; em?: number;
  conta?: { de: number; ate: number; dur?: number; pre?: string; pos?: string; casas?: number }; digita?: number; y?: number };
export type Passo = { img?: string; carta?: string; rotulo?: string; t?: string; e?: string; n?: number; fundoCor?: "acento" | "tinta"; fundo?: string; estilo?: string; q: number; caixa?: [number, number, number, number] };
export type Cena = {
  tipo: "objetos" | "cartas" | "rajada" | "limpo" | "mosaico" | "final" | "cinetica" | "pilha" | "esteira" | "dividida" | "mergulho" | "ranking" | "video";
  video?: string;
  entra?: string; camera?: string; a?: { carta: string; nome: string; rotulo: string; cor?: string }; b?: { carta: string; nome: string; rotulo: string; cor?: string }; meio?: string;
  carta?: string; foco?: [number, number]; vezes?: number;
  ancora?: "circulo" | "retangulo"; passos?: Passo[]; palavra?: string; linhas?: Linha[]; fundo?: string; escuro?: boolean;
  risco?: number; anel?: boolean; logo?: string; silencio?: boolean; seguir?: number; dur: number; inicio: number;
};
export type Plano = {
  slug: string; tema?: string; formato?: "cheio" | "janela"; manchete?: string; total: number; minis: string[]; som?: string; nome?: string; logo?: string | null;
  post?: { capa?: string; capaLogo?: boolean; capaImg?: string; selo?: string };
  cor?: { papel?: string; tinta?: string; ancora?: string; acento?: string }; cenas: Cena[];
};

// ---------- geometria fixa: a MESMA de scripts/objetos.py ----------
export const CX = 540, CY = 900, RET = { w: 560, h: 782 }, CIRC = 620;
const SANS = "Arial, Helvetica, sans-serif";
export const FONTE: Record<string, React.CSSProperties> = {
  forte: { fontFamily: SANS, fontWeight: 700, letterSpacing: "-0.055em" },
  italico: { fontFamily: SANS, fontWeight: 700, fontStyle: "italic", letterSpacing: "-0.05em" },
  serifada: { fontFamily: "Georgia, serif", fontWeight: 700, fontStyle: "italic", letterSpacing: "-0.035em" },
  mao: { fontFamily: '"Segoe Print", cursive', fontWeight: 700, letterSpacing: "-0.03em" },
  mono: { fontFamily: "Consolas, monospace", fontWeight: 700, letterSpacing: "-0.03em" },
};
const TAM = { g: 124, m: 92, p: 62 };

let ctx: CanvasRenderingContext2D | null = null;
const largura = (t: string, e: string) => {
  ctx = ctx ?? document.createElement("canvas").getContext("2d")!;
  const f = FONTE[e];
  ctx.font = `${f.fontStyle ?? "normal"} ${f.fontWeight} 100px ${f.fontFamily}`;
  return ctx.measureText(t).width / 100 + t.length * parseFloat(String(f.letterSpacing));
};
// tamanho desejado, limitado para caber na âncora
export const corpo = (t: string, e: string, alvo: number, max: number) => Math.min(alvo, max / largura(t, e));

export const lin = (f: number, a: number, b: number, de = 0, ate = 1) =>
  interpolate(f, [a, b], [de, ate], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });

// ---------- texto: todas as linhas já ocupam seu lugar; cada uma só APARECE no quadro `em` ----------
// texto de uma linha neste quadro: contador (`conta`) ou digitação (`digita` = quadros por letra)
const valor = (n: number, k: NonNullable<Linha["conta"]>) => (k.pre ?? "") + n.toFixed(k.casas ?? 0).replace(".", ",") + (k.pos ?? "");
const conteudo = (l: Linha, f: number): React.ReactNode => {
  const g = f - (l.em ?? 0);
  if (l.conta) return valor(interpolate(g, [0, l.conta.dur ?? 24], [l.conta.de, l.conta.ate], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.quad) }), l.conta);
  if (l.digita) { const n = Math.max(0, Math.floor(g / l.digita) + 1); return <>{l.t.slice(0, n)}<span style={{ visibility: "hidden" }}>{l.t.slice(n)}</span></>; }
  return l.t;
};
export const Frase: React.FC<{ linhas: Linha[]; cor: string; max: number; f: number; risco?: number; acento: string; escala?: number; cy?: number }> = ({ linhas, cor, max, f, risco, acento, escala = 1, cy = CY }) => (
  <div style={{ position: "absolute", left: 0, width: 1080, top: cy, transform: "translateY(-50%)", textAlign: "center", color: cor }}>
    {linhas.map((l, i) => {
      const e = l.e ?? "forte"; const em = l.em ?? 0;
      const alvo = TAM[l.tam ?? (linhas.length === 1 ? "g" : "m")] * escala;
      return <div key={i} style={{ ...FONTE[e], fontSize: corpo(l.conta ? valor(l.conta.ate, l.conta) : l.t, e, alvo, max), lineHeight: e === "mao" ? 1.25 : 1.06, whiteSpace: "nowrap", visibility: f >= em ? "visible" : "hidden", transform: `translateY(${em && !l.digita ? lin(f, em, em + 4, 14, 0) : 0}px)` }}>{conteudo(l, f)}</div>;
    })}
    {risco !== undefined && <div style={{ margin: "26px auto 0", height: 7, borderRadius: 4, background: acento, width: max * 0.8, clipPath: `inset(0 ${100 - lin(f, risco, risco + 12, 0, 100)}% 0 0)` }} />}
  </div>
);

const Filtro = React.createContext("none"); // acabamento do tema nas texturas e objetos (nunca nas cartas)
const Fundo: React.FC<{ nome?: string; cor: string }> = ({ nome, cor }) => { const filter = React.useContext(Filtro); return (
  <AbsoluteFill style={{ background: cor }}>{nome && <Img src={staticFile(`texturas/${nome}.jpg`)} style={{ width: 1080, height: 1920, objectFit: "cover", filter }} />}</AbsoluteFill>
); };

// imagem própria: `caixa` = [x, y, w, h] (0 a 1) da parte ESCURA dentro da foto; ela é encaixada na âncora
const Objeto: React.FC<{ p: Passo; ancora: "circulo" | "retangulo" }> = ({ p, ancora }) => {
  const [nat, setNat] = React.useState<[number, number] | null>(null);
  const src = staticFile(p.img!); const filter = React.useContext(Filtro);
  if (!p.caixa) return <Img src={src} style={{ position: "absolute", width: 1080, height: 1920, filter }} />;
  const [x, y, w, h] = p.caixa; const aw = ancora === "circulo" ? CIRC : RET.w, ah = ancora === "circulo" ? CIRC : RET.h;
  // escala uniforme que faz a parte escura COBRIR a âncora
  const s = nat ? Math.max(aw / (w * nat[0]), ah / (h * nat[1])) : 1;
  const W = (nat?.[0] ?? 1) * s, H = (nat?.[1] ?? 1) * s;
  return <Img src={src} onLoad={(e) => setNat([e.currentTarget.naturalWidth, e.currentTarget.naturalHeight])}
    style={{ position: "absolute", maxWidth: "none", width: W, height: H, left: CX - (x + w / 2) * W, top: CY - (y + h / 2) * H, opacity: nat ? 1 : 0, filter }} />;
};

export const passoEm = (ps: Passo[], f: number) => { let a = 0; for (let i = 0; i < ps.length; i++) { if (f < a + ps[i].q) return i; a += ps[i].q; } return ps.length - 1; };

// ---------- rajada: mesma palavra, mesmo lugar, material novo a cada 2–4 quadros ----------
const ESTILO: Record<string, { e: string; css: React.CSSProperties }> = {
  tinta: { e: "forte", css: { color: "#22252b" } },
  entalhe: { e: "forte", css: { color: "rgba(48,36,26,.82)", textShadow: "2px 3px 1px rgba(255,248,232,.65), -2px -2px 2px rgba(0,0,0,.45)" } },
  relevo: { e: "forte", css: { color: "#cfc9bd", textShadow: "7px 9px 9px rgba(0,0,0,.5), -2px -2px 1px rgba(255,255,255,.85)" } },
  queimado: { e: "forte", css: { color: "#24140b", textShadow: "0 0 7px rgba(30,12,4,.8), 1px 2px 0 rgba(255,214,170,.3)" } },
  serifada: { e: "serifada", css: { color: "#2b1d12" } },
  mao: { e: "mao", css: { color: "#20242c" } },
  giz: { e: "mao", css: { color: "rgba(244,244,236,.92)", textShadow: "0 0 3px rgba(255,255,255,.55)" } },
  maquina: { e: "mono", css: { color: "#2a2a2c", textShadow: "1px 0 1px rgba(0,0,0,.5)" } },
  led: { e: "forte", css: { color: "#eef6ff", textShadow: "0 0 22px rgba(150,210,255,.85)" } },
  branco: { e: "forte", css: { color: "#f6f3ec" } },
  bolha: { e: "forte", css: { color: "#22252b" } },
  carimbo: { e: "forte", css: { color: "#8c2a22", opacity: 0.88 } },
};
const Rajada: React.FC<{ c: Cena; f: number; cor: { papel: string }; escuro: boolean }> = ({ c, f, cor, escuro }) => {
  const p = c.passos![passoEm(c.passos!, f)]; const s = ESTILO[p.estilo ?? "tinta"]; const t = c.palavra!;
  return (<AbsoluteFill><Fundo nome={p.fundo} cor={cor.papel} />
    {p.estilo === "bolha" && <><div style={{ position: "absolute", left: 90, top: CY - 118, width: 900, height: 236, borderRadius: 70, background: "#f6f3ec" }} />
      <div style={{ position: "absolute", left: 90, top: CY - 380, width: 520, height: 170, borderRadius: 60, background: "rgba(222,190,180,.75)" }} />
      <div style={{ position: "absolute", left: 540, top: CY + 200, width: 450, height: 150, borderRadius: 60, background: "rgba(222,190,180,.75)" }} /></>}
    <div style={{ position: "absolute", left: 0, width: 1080, top: CY, transform: "translateY(-50%)", textAlign: "center", whiteSpace: "nowrap", lineHeight: 1.06, ...FONTE[s.e], fontSize: corpo(t, s.e, 250, 800), ...s.css, ...(escuro && p.estilo !== "bolha" ? { color: "#f8f5ee", textShadow: "0 0 26px rgba(0,0,0,.8)", opacity: 1 } : {}) }}>{t}</div>
  </AbsoluteFill>);
};

// ---------- mosaico: os quadros já vistos viram parede e a "câmera" recua ----------
const Mosaico: React.FC<{ minis: string[]; f: number; dur: number }> = ({ minis, f, dur }) => {
  const k = Math.floor(f / 2) * 2; // recua em degraus de 2 quadros
  const w = 560 * Math.pow(84 / 560, Math.min(1, k / (dur * 0.8))); const h = (w * 4) / 3;
  const nx = Math.ceil(540 / w + 0.5), ny = Math.ceil(1100 / h + 0.5); const cel: React.ReactNode[] = [];
  if (!minis.length) return null;
  for (let j = -ny; j <= ny; j++) for (let i = -nx; i <= nx; i++) {
    const r = Math.sin(i * 127.1 + j * 311.7) * 43758.5453; const n = Math.floor((r - Math.floor(r)) * minis.length);
    cel.push(<Img key={`${i},${j}`} src={staticFile(minis[n])} style={{ position: "absolute", left: CX + (i - 0.5) * w, top: CY + (j - 0.5) * h, width: w + 1, height: h + 1, objectFit: "cover" }} />);
  }
  return <AbsoluteFill style={{ background: "#ddd5c8" }}>{cel}</AbsoluteFill>;
};

// botão da casa (Pokédex): aparece, é tocado e vira "seguindo ✓"
const Seguir: React.FC<{ f: number; em: number; acento: string; y: number }> = ({ f, em, acento, y }) => {
  const toque = em + 16; const ok = f >= toque; const s = lin(f, em, em + 6, 0.6, 1) * (ok ? 1 - 0.1 * (1 - lin(f, toque, toque + 6)) : 1);
  return <div style={{ position: "absolute", top: y, width: 1080, textAlign: "center", visibility: f >= em ? "visible" : "hidden", transform: `scale(${s})` }}>
    <span style={{ ...FONTE.forte, letterSpacing: "-0.03em", display: "inline-block", fontSize: 54, padding: "16px 54px", borderRadius: 999, color: ok ? "#1b1e24" : "#fff", background: ok ? "#f8f5ee" : acento }}>{ok ? "seguindo ✓" : "+ seguir"}</span></div>;
};

const CenaV: React.FC<{ c: Cena; plano: Plano }> = ({ c, plano }) => {
  const f = useCurrentFrame(); const tm = TEMAS[plano.tema ?? "papel"];
  const cor = { papel: tm.papel, tinta: tm.tinta, ancora: tm.ancora, acento: "#8fd3dd", ...plano.cor };
  const claro = "#f8f5ee";
  if (c.tipo === "rajada") return <Rajada c={c} f={f} cor={cor} escuro={!tm.claro} />;
  const Ed = EDICOES[c.tipo]; if (Ed) return <Ed c={c} f={f} t={{ ...tm, ...cor }} acento={cor.acento} />;
  if (c.tipo === "objetos") {
    const a = c.ancora ?? "retangulo"; const i = passoEm(c.passos!, f);
    return (<AbsoluteFill style={{ background: cor.papel }}>
      {/* todos montados: evita piscar no corte */}
      {c.passos!.map((p, k) => <AbsoluteFill key={k} style={{ opacity: k === i ? 1 : 0 }}><Objeto p={p} ancora={a} /></AbsoluteFill>)}
      {c.anel && <div style={{ position: "absolute", left: CX - CIRC / 2 - 10, top: CY - CIRC / 2 - 10, width: CIRC + 20, height: CIRC + 20, borderRadius: "50%", border: `4px solid ${cor.acento}`, boxSizing: "border-box" }} />}
      <Frase linhas={c.linhas ?? []} cor={claro} max={a === "circulo" ? 510 : 480} f={f} risco={c.risco} acento={cor.acento} />
    </AbsoluteFill>);
  }
  if (c.tipo === "video") return (<AbsoluteFill style={{ background: cor.ancora }}>{/* tomada 3D ou gravada, muda; cada linha tem seu y (0 a 1) */}
    <OffthreadVideo muted src={staticFile(c.video!)} style={{ width: 1080, height: 1920, objectFit: "cover" }} />
    <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(8,5,16,.6) 0%, rgba(8,5,16,0) 24%, rgba(8,5,16,0) 66%, rgba(8,5,16,.62) 82%)" }} />
    <AbsoluteFill style={{ filter: "drop-shadow(0 5px 14px rgba(0,0,0,.75))" }}>{(c.linhas ?? []).map((l, k) => <Frase key={k} linhas={[l]} cor="#ffffff" max={900} f={f} acento={cor.acento} cy={1920 * (l.y ?? 0.76)} />)}</AbsoluteFill>
  </AbsoluteFill>);
  if (c.tipo === "cartas") {  // cartas reais encaixadas na âncora; texto em cima, rótulo embaixo (nunca por cima da arte)
    const i = passoEm(c.passos!, f); const p = c.passos![i]; const tx = c.escuro ? claro : cor.tinta;
    return (<AbsoluteFill style={{ background: c.escuro ? cor.ancora : cor.papel }}>
      {c.passos!.map((q, k) => <AbsoluteFill key={k} style={{ opacity: k === i ? 1 : 0 }}>
        {q.fundo && <Fundo nome={q.fundo} cor={cor.papel} />}
        <Img src={staticFile(q.carta!)} style={{ position: "absolute", left: CX - RET.w / 2, top: CY - RET.h / 2, width: RET.w, height: RET.h, objectFit: "fill", borderRadius: 26, boxShadow: "26px 32px 38px rgba(40,30,20,.45), 3px 4px 5px rgba(40,30,20,.4)" }} /></AbsoluteFill>)}
      <Frase linhas={c.linhas ?? []} cor={tx} max={800} f={f} risco={c.risco} acento={cor.acento} cy={CY - RET.h / 2 - 130} />
      {p.rotulo && <Frase linhas={[{ t: p.rotulo, tam: "p" }]} cor={tx} max={800} f={f} acento={cor.acento} cy={CY + RET.h / 2 + 95} />}
    </AbsoluteFill>);
  }
  if (c.tipo === "mosaico") return (<AbsoluteFill><Mosaico minis={plano.minis} f={f} dur={c.dur} />
    <div style={{ position: "absolute", left: CX - RET.w / 2, top: CY - RET.h / 2, width: RET.w, height: RET.h, background: cor.ancora, boxShadow: "0 10px 40px rgba(0,0,0,.35)" }} />
    <Frase linhas={c.linhas ?? []} cor={claro} max={480} f={f} acento={cor.acento} risco={c.risco} /></AbsoluteFill>);
  if (c.tipo === "limpo") return (<AbsoluteFill><Fundo nome={c.fundo} cor={c.escuro ? cor.ancora : cor.papel} />
    <Frase linhas={c.linhas ?? []} cor={c.escuro ? claro : cor.tinta} max={860} f={f} risco={c.risco} acento={cor.acento} escala={1.35} /></AbsoluteFill>);
  // final
  return (<AbsoluteFill style={{ background: cor.ancora }}>
    {[0, 5].map((d) => <div key={d} style={{ position: "absolute", left: CX, top: CY, width: 0, height: 0 }}><div style={{ position: "absolute", width: 1700, height: 1700, left: -850, top: -850, borderRadius: "50%", border: `${d ? 3 : 7}px solid ${claro}`, boxSizing: "border-box", transform: `scale(${lin(f, d, d + 18, 0.15, 1.15)})`, opacity: 1 - lin(f, d + 6, d + 20) }} /></div>)}
    {c.logo && <Img src={staticFile(c.logo)} style={{ position: "absolute", left: CX - 270, top: CY - 330, width: 540, transform: `scale(${lin(f, 0, 8, 0.9, 1)})` }} />}
    <Frase linhas={c.linhas ?? []} cor={claro} max={860} f={f} risco={c.risco} acento={cor.acento} cy={c.logo ? CY + 330 : CY} />
    {c.seguir !== undefined && <Seguir f={f} em={c.seguir} acento={cor.acento} y={c.logo ? CY + 430 : CY + 130} />}
  </AbsoluteFill>);
};

const Quadro: React.FC<{ c: Cena; plano: Plano }> = ({ c, plano }) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{ overflow: "hidden", ...entrada(c.entra, f) }}><AbsoluteFill style={camera(c.camera, f, c.dur)}><CenaV c={c} plano={plano} /></AbsoluteFill></AbsoluteFill>;
};

export const Filme: React.FC<{ plano: Plano }> = ({ plano }) => {
  const tema = plano.tema ?? "papel";
  const filme = <Filtro.Provider value={TEMAS[tema].filtro}>{plano.cenas.map((c, i) => {
    const prox = plano.cenas[i + 1]?.entra; const sobra = prox && prox !== "corte" ? TR : 0; // a cena continua embaixo enquanto a próxima entra
    return <Sequence key={i} from={c.inicio} durationInFrames={(c.dur || 1) + sobra} premountFor={20}><Quadro c={c} plano={plano} /></Sequence>; })}
    <Acabamento tema={tema} acento={plano.cor?.acento ?? "#8fd3dd"} /></Filtro.Provider>;
  const som = plano.som ? <Audio src={staticFile(plano.som)} /> : null;
  if (plano.formato !== "janela") return <AbsoluteFill>{filme}{som}</AbsoluteFill>;
  // janela 4:5 com manchete fixa embaixo (a "embalagem" do original, sem fingir tela filmada)
  return (<AbsoluteFill style={{ background: "#0d0e12" }}>
    <div style={{ position: "absolute", left: 40, top: 170, width: 1000, height: 1250, overflow: "hidden", borderRadius: 14 }}>
      <div style={{ position: "absolute", width: 1080, height: 1920, transformOrigin: "0 0", transform: `scale(${1000 / 1080}) translateY(${-(CY - 675)}px)` }}>{filme}</div></div>
    <div style={{ position: "absolute", left: 70, width: 940, top: 1452, textAlign: "center", color: "#fff", fontFamily: "Georgia, serif", fontWeight: 700, fontSize: 58, lineHeight: 1.18 }}>{plano.manchete}</div>{som}</AbsoluteFill>);
};

// ---------- capa no padrão da casa: objeto no centro, pílula com o perfil, caixa vermelha com o gancho (tudo entre y 240 e 1680, o recorte da grade) ----------
export const Capa: React.FC<{ plano: Plano }> = ({ plano }) => {
  const cor = { ancora: "#23272e", acento: "#8fd3dd", ...plano.cor }; const p = plano.post ?? {};
  const img = p.capaImg ?? plano.cenas.flatMap((c) => c.passos ?? []).find((x) => x.img)?.img;
  return (<AbsoluteFill style={{ background: cor.ancora }}>
    {img && <Img src={staticFile(img)} style={{ position: "absolute", width: 1080, height: 1920 }} />}
    <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(20,22,28,.5) 0%, rgba(20,22,28,0) 28%, rgba(20,22,28,0) 58%, rgba(20,22,28,.72) 100%)" }} />
    {(p.selo ?? plano.nome) && <div style={{ position: "absolute", top: 280, width: 1080, textAlign: "center" }}><span style={{ ...FONTE.forte, letterSpacing: "-0.02em", display: "inline-block", fontSize: 52, padding: "14px 46px", borderRadius: 999, background: "#f8f5ee", color: "#1b1e24" }}>{p.selo ?? plano.nome}</span></div>}
    {plano.logo && p.capaLogo !== false && <Img src={staticFile(plano.logo)} style={{ position: "absolute", left: CX - 200, top: CY - 190, width: 400 }} />}
    <div style={{ position: "absolute", top: 1370, left: 80, right: 80, textAlign: "center" }}><span style={{ ...FONTE.forte, letterSpacing: "-0.04em", display: "inline-block", fontSize: 96, lineHeight: 1.05, padding: "22px 40px", borderRadius: 18, background: "#ff3d5a", color: "#fff", transform: "rotate(-2deg)", whiteSpace: "pre-line" }}>{p.capa}</span></div>
  </AbsoluteFill>);
};

// ---------- story de ~10 s: começo do vídeo + cartão "novo reel no ar" ----------
export const Story: React.FC<{ plano: Plano; corte: number }> = ({ plano, corte }) => {
  const Cartao: React.FC = () => {
    const f = useCurrentFrame(); const cor = { ancora: "#23272e", acento: "#8fd3dd", ...plano.cor };
    return (<AbsoluteFill style={{ background: cor.ancora }}>
      {plano.logo && <Img src={staticFile(plano.logo)} style={{ position: "absolute", left: CX - 230, top: CY - 420, width: 460 }} />}
      <Frase linhas={[{ t: "vídeo novo no ar.", tam: "g" }, { t: "toca no post", e: "italico", em: 12 }]} cor="#f8f5ee" max={860} f={f} risco={24} acento={cor.acento} cy={plano.logo ? CY + 190 : CY} />
    </AbsoluteFill>);
  };
  return (<AbsoluteFill><Sequence durationInFrames={corte}><Filme plano={plano} /></Sequence><Sequence from={corte}><Cartao /></Sequence></AbsoluteFill>);
};
