"""Acabamento "cinema" (padrão para vídeos novos). Uso, na pasta do motor:
  python -I scripts/cinema.py <slug> --quadros capa 0 24 90     tira quadros em tamanho real (out/q_<slug>)
  python -I scripts/cinema.py <slug>                            vídeo + capa + legenda + story em videos/<slug>/postar
  python -I scripts/cinema.py <slug> --so-video --refazer 1,6   renderiza só essas cenas (a partir de 0) e troca no vídeo
O roteiro é dados/<slug>.json com "modo":"cinema". Nada é enviado nem postado."""
import copy, difflib, json, re, shutil, subprocess, sys, unicodedata, wave
from pathlib import Path
import numpy as np
RAIZ = Path(__file__).resolve().parent.parent; PUB = RAIZ / "public"; FPS, SR = 30, 48000
sys.stdout.reconfigure(encoding="utf-8")
MIN = {"gancho": 45, "estojo": 45, "quantos": 60, "subida": 95, "olhos": 75, "escolha": 60, "marca": 30, "evolucao": 180, "sombra": 120, "frio": 110, "plateia": 80}
def rodar(cmd):
    r = subprocess.run(cmd, cwd=RAIZ, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode: sys.exit(f"ERRO em {cmd[0:3]}:\n{r.stdout[-1500:]}\n{r.stderr[-2500:]}")
    return r
def planejar(slug, p):
    pf = json.loads((RAIZ / "dados/perfis.json").read_text(encoding="utf-8"))[p.get("perfil", "neutro")]; p["slug"], p["logo"], p["_perfil"], t = slug, pf["logo"], pf, 0
    arq = [f"camadas/{p['camada']}_fundo0.jpg"] + ([p["carta"]] + [f"recortes/{p['recorte']}_{x}.png" for x in ("cor", "sombra", "olhos")] + [f"camadas/{p['camada']}_{x}" for x in ("estojo-22.png", "estojo0.png")] if p.get("recorte") else [])
    falta = [a for a in arq + [c[k] for c in p["cenas"] for k in ("img", "audio") if c.get(k)] + [a for c in p["cenas"] for a in c.get("cartas", [])] + [v for k, v in p.get("personagem", {}).items() if k in ("arte", "antes", "depois")] + p.get("personagem", {}).get("anteriores", []) + [c["video"] for c in p["cenas"] if c.get("video")] + [x["img"] for c in p["cenas"] for x in c.get("fases", []) if x["img"] != "heroi"] if not (PUB / a).exists()]
    if falta: sys.exit("faltam em public/: " + ", ".join(falta) + " (veja recorte.py e estojo.py)")
    for i, c in enumerate(p["cenas"]):
        if c["tipo"] not in MIN: sys.exit(f"cena {i}: tipo '{c['tipo']}' não existe; use {', '.join(MIN)}")
        if c["dur"] < MIN[c["tipo"]]: (print if p.get("voz") else sys.exit)(f"cena {i} ({c['tipo']}): mínimo {MIN[c['tipo']]} quadros")
        if t % 15 and not p.get("voz"): print(f"AVISO: cena {i} começa fora da batida (quadro {t})")
        c["inicio"] = t; t += c["dur"]
    if not any("?" in json.dumps(c, ensure_ascii=False) for c in p["cenas"][-2:]): print("AVISO: sem pergunta no fim")
    if "©" not in p["post"].get("creditos", ""): print("AVISO: ponha o crédito © Nintendo / Creatures / GAME FREAK")
    p["total"] = t; legendar(p); p["som"] = f"videos/{slug}/som.wav"; (PUB / "videos" / slug).mkdir(parents=True, exist_ok=True); return p

def ouvir(arq):
    """palavras da narração com tempo (faster-whisper); guarda em <voz>.json para não transcrever de novo"""
    j = arq.with_suffix(".json")
    if j.exists() and j.stat().st_mtime > arq.stat().st_mtime: return json.loads(j.read_text(encoding="utf-8"))
    from faster_whisper import WhisperModel
    segs, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(ler_voz(arq, 16000).astype("float32"), language="pt", word_timestamps=True)
    P = [[w.word.strip(), round(float(w.start), 3), round(float(w.end), 3)] for g in segs for w in g.words]; j.write_text(json.dumps(P, ensure_ascii=False), encoding="utf-8"); return P
def ler_voz(arq, sr): return np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(arq), "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"], capture_output=True, check=True).stdout, "<i2") / 32768
def casar(p):
    """com `voz`, a narração manda no tempo: cada cena começa na sua 1ª palavra e "@" no bloco marca a virada da cena"""
    if not p.get("voz"): return p
    norma = lambda w: {"1": "um", "2": "dois", "3": "tres", "5": "cinco", "100": "cem"}.get(x := re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", w.lower()).encode("ascii", "ignore").decode()), x)
    O = [w for w in ouvir(PUB / p["voz"]) if norma(w[0])]; R = [(i, k, w) for i, c in enumerate(p["cenas"]) for k, b in enumerate(c.get("fala", "").split("|")) for w in b.split() if norma(w)]
    T = [None] * len(R); m = difflib.SequenceMatcher(None, [norma(w) for *_, w in R], [norma(w[0]) for w in O], autojunk=False)
    for a, b, n in m.get_matching_blocks():
        for q in range(n): T[a + q] = O[b + q][1:]
    fora = [R[i][2] for i, t in enumerate(T) if t is None]; print(f"voz: {len(R) - len(fora)}/{len(R)} palavras casadas" + (f"; conferir de ouvido: {', '.join(fora)}" if fora else ""))
    if len(fora) > len(R) * .2: sys.exit("a narração não bate com o texto das cenas")
    ok = [i for i, t in enumerate(T) if t]
    for i, t in enumerate(T):
        if t is None:
            a = max((k for k in ok if k < i), default=None); b = min((k for k in ok if k > i), default=None); x = T[a][1] if a is not None else 0; y = T[b][0] if b is not None else O[-1][2]; n = (b if b is not None else len(T)) - (a if a is not None else -1); T[i] = [x + (y - x) * (i - (a if a is not None else -1) - 1) / max(1, n - 1)] * 2
    ini = {}
    for (i, k, _), t in zip(R, T): c = ini.setdefault(i, {}); b = c.setdefault(k, [t[0], t[1]]); b[1] = max(b[1], t[1])
    fala = sorted(ini); com = [max(0, ini[i][min(ini[i])][0] - .12) for i in fala]; com[0] = 0; com.append(max(b[1] for b in ini[fala[-1]].values()) + .45)
    for n, i in enumerate(fala):
        c = p["cenas"][i]; a, z = com[n], com[n + 1]; c["dur"] = round(z * FPS) - round(a * FPS); c["_v"] = [a, z]; B = c["fala"].split("|"); vira, L = [], []
        for k in sorted(ini[i]):
            t = B[k].strip(); q = round((ini[i][k][0] - a) * FPS)
            if "@" in t[:2]: vira.append(q)
            t = t.replace("@", ""); prox = ini[i].get(k + 1, [z])[0]; tx = t.strip("*").strip()
            if not t.startswith("~"): L.append({"t": tx, "ini": q, "fim": round((min(prox, ini[i][k][1] + .4) - a) * FPS), "forte": t.startswith("*")})
        c["viras"] = vira
        if len(vira) == 2: c["marcos"] = vira
        elif vira: c["vira"] = vira[0]
        c["_leg"] = L
    return p
def legendar(p):
    """`fala` da cena -> blocos: "|" separa, "*bloco*" cresce, "~" é bloco sem texto (o título já diz). Sem voz, o tempo é proporcional às letras."""
    L = []
    for c in p["cenas"]:
        if "_leg" in c: L += [{**x, "ini": x["ini"] + c["inicio"], "fim": x["fim"] + c["inicio"]} for x in c["_leg"]]; continue
        if not c.get("fala"): continue
        b = [x.strip() for x in c["fala"].split("|")]; peso = [max(6, len(x.strip("*~"))) + 3 + 4 * (x.rstrip("*")[-1:] in ".?!…") for x in b]; t = c["inicio"] + c.get("falaDe", 2); passo = (c["dur"] - c.get("falaDe", 2) - 3) / sum(peso)
        for x, k in zip(b, peso):
            fim = t + k * passo; tx = x.strip("*").strip()
            if not x.startswith("~"):
                if len(tx.split()) > 4 or fim - t < 9: print(f"AVISO: bloco '{tx}' tem {len(tx.split())} palavras em {(fim - t) / FPS:.2f} s")
                L.append({"t": tx, "ini": round(t), "fim": round(fim), "forte": x.startswith("*")})
            t = fim
    p["legendas"] = L; return p

def som(p):
    """trilha original sintetizada, em estéreo, a 120 BPM"""
    N = int(p["total"] / FPS * SR); L = N + SR * 4; rng = np.random.default_rng(7); T = lambda s: np.arange(int(s * SR)) / SR
    bat, mus, fx, rev = (np.zeros((L, 2)) for _ in range(4)); duck = np.ones(L)
    def por(b, q, s, g=1.0, pan=0.0, r=0.0):
        i = max(0, int(q / FPS * SR)); s = s[:max(0, L - i)]; e = np.stack([s * np.sqrt((1 - pan) / 2), s * np.sqrt((1 + pan) / 2)], 1) * g * 1.414; b[i:i + len(s)] += e
        if r: rev[i:i + len(s)] += e * r
    def filt(x, a, b):  # passa-faixa por FFT
        X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / (1 + (a / np.maximum(f, 1)) ** 4) / (1 + (f / b) ** 4); return np.fft.irfft(X, len(x))
    ru = lambda s: rng.standard_normal(int(s * SR))
    def bumbo(): t = T(.42); return np.tanh(np.sin(2 * np.pi * np.cumsum(46 + 150 * np.exp(-t * 38)) / SR) * np.exp(-t * 8) * 1.8) + filt(ru(.42), 2000, 9000) * np.exp(-t * 220) * .5
    def palma(): t = T(.3); e = sum(np.exp(-np.maximum(t - d, 0) * k) * (t >= d) for d, k in ((0, 260), (.011, 260), (.023, 24))); return filt(ru(.3), 900, 7500) * e * .55
    def prato(d=.05): t = T(d * 3); return filt(ru(d * 3), 7500, 17000) * np.exp(-t / d * 2.2) * .5
    def impacto(k=1.0): t = T(1.7); return (np.tanh(np.sin(2 * np.pi * np.cumsum(34 + 110 * np.exp(-t * 16)) / SR) * np.exp(-t * 2.8) * 2.2) + filt(ru(1.7), 90, 2600) * np.exp(-t * 9) * .9 + filt(ru(1.7), 2500, 12000) * np.exp(-t * 26) * .5) * k
    def queda(): t = T(1.9); return np.sin(2 * np.pi * np.cumsum(28 + 62 * np.exp(-t * 2.4)) / SR) * np.exp(-t * 1.5) * np.minimum(t * 200, 1)
    def vento(s=.5, a=300, b=5000): t = T(s); u = t / s; return filt(ru(s), a, b) * np.sin(np.pi * u ** .65) ** 2.2 * 1.3
    def subida(s): t = T(s); u = t / s; x = filt(ru(s), 500, 11000) * u ** 2.6 * .55; return x + (np.sin(2 * np.pi * np.cumsum(140 * 2 ** (u * 2.6)) / SR) + np.sin(2 * np.pi * np.cumsum(141.7 * 2 ** (u * 2.6)) / SR)) * u ** 2.2 * .13
    def sino(m, d=.9): t = T(d * 2.2); f = 440 * 2 ** ((m - 69) / 12); return sum(np.sin(2 * np.pi * f * k * t) * a * np.exp(-t / d * (1 + k * .5)) for k, a in ((1, 1), (2.01, .45), (3.02, .22), (5.4, .1)))
    def coro(m, s): t = T(s); f = 440 * 2 ** ((m - 69) / 12); x = sum((((f * d * t + h) % 1) * 2 - 1) for d, h in ((.994, 0), (1, .3), (1.006, .7))) / 3; return filt(x, 90, 900) * np.minimum(1, t / .5) * np.minimum(1, (s - t) / .4)
    def grave(m, s): t = T(s); f = 440 * 2 ** ((m - 69) / 12); return np.tanh((np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t)) * 1.6) * np.minimum(1, t / .006) * np.exp(-t * 2.2)
    mudo = []; olhos_ = []; olho = None
    for c in p["cenas"]:
        i, d, tp = c["inicio"], c["dur"], c["tipo"]; por(fx, i, impacto(.8 if i else 1), .5, r=.25)
        if i: por(fx, i - 7, vento(.42), .55, rng.choice([-.5, .5]), .2)
        if tp == "gancho": por(fx, i + 6, vento(.5), .5, .6); por(fx, i + 22, impacto(1.1), .6, r=.5); por(fx, i + 26, sino(88, .5), .12, .4, .8)
        if tp == "estojo": por(fx, i + 30, sino(76, .5), .2, .2, .6); por(fx, i + 34, sino(83, .8), .24, .2, .8)
        if tp == "quantos":
            for k in range(c["n"]): por(fx, i + 3 + k * 3, sino(64 + [0, 3, 7, 10, 12, 15, 19, 22, 24, 27, 31, 34][k % 12], .16), .22, -.7 + 1.4 * (k % 4) / 3, .35); por(fx, i + 3 + k * 3, filt(ru(.05), 500, 5000) * np.exp(-T(.05) * 90), .7, -.7 + 1.4 * (k % 4) / 3)
            por(fx, i + 3 + c["n"] * 3, impacto(.9), .5, r=.4)
        if tp == "subida":
            por(fx, i + 31, subida(36 / FPS), 1.1, r=.25); [por(fx, i + 36 + k, sino(70 + k * .7, .05), .10 + .006 * k, (-1) ** k * .4) for k in range(0, 31, 2)]
            por(fx, i + 67, impacto(1.3), .75, r=.6); [por(fx, i + 67 + k * 2, sino(m, 1.2), .13, (-1) ** k * .5, .9) for k, m in enumerate((69, 76, 81, 84, 88))]
        if tp == "olhos": V = c.get("vira", 60); por(fx, i + max(0, V - 36), subida(min(V, 36) / FPS), .8, r=.3); olho = i + V; olhos_.append(olho); por(fx, olho, impacto(1.4), .85, r=.8); por(fx, olho, queda(), .8); mudo.append((i + V - 5, i + min(d, V + 45)))
        if tp == "escolha":
            for k in (6, 10): por(fx, i + k, vento(.4), .55, -.7 if k == 6 else .7); por(fx, i + k + 11, impacto(.5), .4, -.4 if k == 6 else .4)
            for k in range(22, d, 15): por(fx, i + k + 7, sino(76 if (k - 22) // 15 % 2 else 71, .22), .2, .5 if (k - 22) // 15 % 2 else -.5, .4)
        if tp == "evolucao":
            a, b = c.get("marcos", [70, 125]); por(fx, i + 10, vento(1.6, 200, 1800), .35, -.3, .5); por(fx, i + a, impacto(.9), .5, r=.4); por(fx, i + b, vento(.5), .6, r=.3); por(fx, i + b + 2, subida(36 / FPS), .9, r=.3); por(fx, i + b + 38, impacto(1.3), .75, r=.6); [por(fx, i + b + 38 + k * 2, sino(m, 1.1), .13, (-1) ** k * .5, .9) for k, m in enumerate((57, 64, 69, 72))]
        if tp == "sombra":
            v = c.get("vira", 78); [por(fx, i + k, filt(ru(.09), 180, 1500) * np.exp(-T(.09) * 60), .9, (-1) ** (k // 16) * .3, .5) for k in range(4, v - 4, 16)]; por(fx, i + v - 24, subida(24 / FPS), .7, r=.3); por(fx, i + v, impacto(1.4), .85, r=.8); por(fx, i + v, queda(), .7); olho = i + v; olhos_.append(olho); mudo.append((i + v - 6, i + v + 24))
        if tp == "frio": por(fx, i + 8, vento(3.2, 1500, 9000), .28, .4, .7); [por(fx, i + 14 + k * 11, sino(93 - k * 2, .5), .13, (-1) ** k * .6, .9) for k in range(6)]; por(fx, i + c.get("vira", 86), queda(), .6); por(fx, i + c.get("vira", 86), sino(58, 1.4), .2, .3, 1)
        if tp == "plateia": [por(fx, i + c.get("vira", 24) + k * 11, impacto(.55), .45, (0, -.5, .5, -.8, .8)[k], .5) for k in range(5)]
        if tp == "marca": [por(fx, i + k * 2, sino(m, 1.6), .17, (-1) ** k * .4, 1) for k, m in enumerate((57, 64, 69, 72, 76))]; por(fx, i + 4, vento(.6, 2000, 12000), .3, r=.4)
    aberto = lambda q: not any(a <= q < z for a, z in mudo); fimb = p["cenas"][-1]["inicio"]; raiz = (33, 33, 29, 32); q = 0.0; b = 0
    while q < p["total"]:
        m = raiz[(b // 4) % 4]
        if aberto(q) and q < fimb:
            if b % 4 in (0, 2) or (b % 8 == 7): por(bat, q, bumbo(), .8); j = int(q / FPS * SR); e = 1 - .62 * np.exp(-T(.3) * 11); duck[j:j + len(e)] = np.minimum(duck[j:j + len(e)], e[:max(0, L - j)])
            if b % 4 == 2: por(bat, q, palma(), .55, r=.35)
            for h in range(4): por(bat, q + h * 3.75, prato(.09 if h == 2 else .035), (.16, .08, .13, .08)[h], .3 if h % 2 else -.3)
            for h, k in ((0, 0), (1.5, 0), (2.5, 12)): por(mus, q + h * 7.5, grave(m + k, .5), .34) if b % 2 == 0 else None
            por(mus, q + 7.5, sino(m + 36 + (0, 3, 7, 10)[b % 4], .3), .07, .5 * (-1) ** b, .7)
        if b % 4 == 0:
            for s, pan in ((12, -.6), (19, .6), (24, -.3), (27, .3)): por(mus, q, coro(m + s, min(2.1, (p["total"] - q) / FPS + .3)), .15 if aberto(q) else .05, pan, .4)
        q += 15; b += 1
    for a, z, o in [(a, z, next((h for h in olhos_ if a <= h < z), z)) for a, z in mudo]: # antes da virada, a música some: o vazio é que dá peso ao golpe
        A, Z, O = int(a / FPS * SR), int(z / FPS * SR), int(o / FPS * SR); mus[A:Z] *= .12; bat[A:Z] *= .0; fx[A:O] *= np.linspace(1, 0, O - A)[:, None] ** .5; rev[A:O] *= .15
    n = int(1.9 * SR); ir = np.stack([filt(ru(1.9), 250, 6500), filt(ru(1.9), 250, 6500)], 1) * np.exp(-T(1.9) * 3.4)[:, None]; ir /= np.sqrt((ir ** 2).sum(0)); M = 2 ** int(np.ceil(np.log2(L + n)))
    molha = np.stack([np.fft.irfft(np.fft.rfft(rev[:, k], M) * np.fft.rfft(ir[:, k], M), M)[:L] for k in (0, 1)], 1)
    x = (bat + mus * duck[:, None] + fx + molha * .55)[:N]; k = int(SR * .35); x[-k:] *= np.linspace(1, 0, k)[:, None]; x = np.tanh(x * .9); x /= np.abs(x).max() * 1.12
    if p.get("voz"):  # voz na frente: música e efeitos 12 dB abaixo enquanto ela fala
        V = ler_voz(PUB / p["voz"], SR); V = V / np.sqrt((V[np.abs(V) > .02] ** 2).mean()) * .16; v = np.zeros(N)
        for c in p["cenas"]:
            if "_v" in c: a, z = (int(k * SR) for k in c["_v"]); y = V[a:z].copy(); k = min(240, len(y) // 2); y[:k] *= np.linspace(0, 1, k); y[-k:] *= np.linspace(1, 0, k); j = int(c["inicio"] / FPS * SR); y = y[:N - j]; v[j:j + len(y)] += y
        for c in p["cenas"]:  # áudio pronto da cena (vinheta cantada): toca no volume da voz
            if c.get("audio"): y = ler_voz(PUB / c["audio"], SR); y = y / np.sqrt((y[np.abs(y) > .02] ** 2).mean()) * .15; j = int(c["inicio"] / FPS * SR); y = y[:min(N - j, int(c["dur"] / FPS * SR))]; v[j:j + len(y)] += y
        b = SR // 50; env = np.array([np.sqrt((v[i:i + b] ** 2).mean()) for i in range(0, N, b)]) > .012; g, q = np.zeros(len(env)), 0.0
        for i, on in enumerate(env): q += ((1 if on or env[i:i + 4].any() else 0) - q) * (.6 if on else .09); g[i] = q  # sobe rápido, volta em ~0,4 s
        ganho = 10 ** (-12 * np.interp(np.arange(N), np.arange(len(g)) * b, g) / 20); x = x * .55 * ganho[:, None] + v[:, None]; x /= max(1, np.abs(x).max() * 1.05)
    with wave.open(str(PUB / p["som"]), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
def medir(a):
    e = rodar(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(a), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr; g = lambda k: float([l for l in e.splitlines() if l.strip().startswith(k)][-1].split()[1]); return g("I:"), g("Peak:")
def finalizar(bruto, wav, saida):
    ent = bruto.with_name(bruto.stem + "_entrega.mp4")  # teto de 12 Mbps: acima disso a rede social só recomprime
    rodar(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(bruto), "-an", "-c:v", "libx264", "-profile:v", "high", "-level", "4.2", "-crf", "19", "-maxrate", "12M", "-bufsize", "24M", "-preset", "medium", "-g", "60", "-pix_fmt", "yuv420p", str(ent)]); bruto = ent
    g = -14 - medir(wav)[0]; lim = .74
    for _ in range(4):  # mede o arquivo pronto e corrige: o limitador e o AAC mudam o volume e o pico
        rodar(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(bruto), "-i", str(wav), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", f"volume={g:.2f}dB,aresample=192000,alimiter=limit={lim:.3f}:level=disabled:attack=2:release=60,aresample=48000", "-c:a", "aac", "-b:a", "320k", "-shortest", "-movflags", "+faststart", str(saida)])
        i, pk = medir(saida)
        if abs(i + 14) < .6 and pk <= -1.2: break
        if pk > -1.2: lim *= 10 ** ((-1.4 - pk) / 20)
        g += -14 - i
    print(f"{saida.name}: {i:.1f} LUFS, pico {pk:.1f} dBFS")
def gravar(slug, p):
    p = planejar(slug, p); som(p); f = PUB / "videos" / slug / "plano.json"; f.write_text(json.dumps({"plano": p}, ensure_ascii=False), encoding="utf-8"); return p, f
def main():
    slug = sys.argv[1]; bruto = (RAIZ / f"dados/{slug}.json").read_text(encoding="utf-8")
    if "<<" in bruto: sys.exit("ainda há campos <<...>> do modelo para preencher")
    base = casar(json.loads(bruto)); p, props = gravar(slug, copy.deepcopy(base)); print(f"{p['total']} quadros = {p['total'] / FPS:.1f} s")
    if "--quadros" in sys.argv: rodar(["node", "scripts/quadros_cinema.mjs", slug, *sys.argv[sys.argv.index("--quadros") + 1:]]); return
    if "--som" in sys.argv: print("som: %.1f LUFS, pico %.1f" % medir(PUB / p["som"])); return
    out = RAIZ / "videos" / slug / "postar"; out.mkdir(parents=True, exist_ok=True); npx = shutil.which("npx.cmd") or "npx"
    refaz = [int(x) for x in sys.argv[sys.argv.index("--refazer") + 1].split(",")] if "--refazer" in sys.argv else []
    def render(sl, props, pl, saida):
        b = RAIZ / "out" / f"{sl}_bruto.mp4"; cmd = lambda arq, *x: rodar([npx, "remotion", "render", "Cinema", str(arq), f"--props={props}", "--concurrency=3", "--muted", "--crf=16", "--log=error", *x])
        if refaz and sl == slug and b.exists():  # troca só as cenas pedidas dentro do bruto anterior (as durações têm de ser as mesmas)
            n = int(rodar(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", str(b)]).stdout.strip().strip(","))
            if n != pl["total"]: sys.exit(f"o bruto tem {n} quadros e o plano {pl['total']}: renderize inteiro")
            ent, filtro, nomes, q = ["-i", str(b)], [], [], 0
            for k, i in enumerate(sorted(refaz)):
                c = pl["cenas"][i]; a, z = c["inicio"], c["inicio"] + c["dur"]; parte = b.with_name(f"{sl}_cena{i}.mp4"); cmd(parte, f"--frames={a}-{z - 1}"); ent += ["-i", str(parte)]
                if a > q: filtro.append(f"[0:v]trim=start_frame={q}:end_frame={a},setpts=PTS-STARTPTS[v{k}a]"); nomes.append(f"[v{k}a]")
                filtro.append(f"[{k + 1}:v]setpts=PTS-STARTPTS[v{k}b]"); nomes.append(f"[v{k}b]"); q = z
            if q < n: filtro.append(f"[0:v]trim=start_frame={q},setpts=PTS-STARTPTS[fim]"); nomes.append("[fim]")
            novo = b.with_name(f"{sl}_novo.mp4"); rodar(["ffmpeg", "-nostdin", "-v", "error", "-y", *ent, "-filter_complex", ";".join(filtro) + f";{''.join(nomes)}concat=n={len(nomes)}:v=1:a=0,fps=30[v]", "-map", "[v]", "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", str(novo)]); novo.replace(b)
        else: cmd(b)
        finalizar(b, PUB / pl["som"], saida)
    if "--so-story" not in sys.argv:
        if p["capa"].get("arquivo"): shutil.copyfile(RAIZ / p["capa"]["arquivo"], out / "CAPA.jpg")  # série com capa própria
        else: rodar([npx, "remotion", "still", "CapaCinema", str(out / "CAPA.jpg"), f"--props={props}", "--image-format=jpeg", "--jpeg-quality=94", "--log=error"])
        po, pf = p["post"], p["_perfil"]; (out / "LEGENDA.txt").write_text("\n\n".join(x for x in (po.get("legenda"), po.get("pergunta"), pf["seguir"], po.get("hashtags") or pf["hashtags"], po.get("creditos")) if x) + "\n", encoding="utf-8")
        if po.get("titulos"): (out / "TITULOS.txt").write_text("\n".join(po["titulos"]) + "\n", encoding="utf-8")
        else: print("AVISO: faltam os 3 títulos em post.titulos")
        render(slug, props, p, out / "VIDEO.mp4")
    if "--so-video" not in sys.argv:  # story: começo do vídeo até 7 s + convite
        s = copy.deepcopy(base); t, cs = 0, []
        for c in s["cenas"]:
            if t + c["dur"] <= s.get("storyAte", 210) and c["tipo"] not in ("olhos", "escolha", "marca", "vinheta"): cs.append(c); t += c["dur"]
        s["cenas"] = cs + [{"tipo": "marca", "dur": 90, "texto": "VÍDEO NOVO NO AR", "sub": "TOCA NO POST"}]; q, pr = gravar(slug + "-story", s); render(slug + "-story", pr, q, out / "STORY.mp4")
    print(out)
main()
