"""Edição de vídeo gravado: análise, cortes, velocidade, legendas, som, cor e exportação (FFmpeg + numpy).

  python -I scripts/editar.py ferramentas
  python -I scripts/editar.py analisar VIDEO --saida PASTA [--sem-fala] [--idioma pt] [--rosto modelo.onnx]
  python -I scripts/editar.py batidas MUSICA --saida batidas.json
  python -I scripts/editar.py sugerir pausas|melhores|batidas ANALISE.json [ANALISE2.json ...] --saida timeline.json
  python -I scripts/editar.py montar timeline.json --saida PASTA [--formatos 9:16,1:1] [--so-comandos]
  python -I scripts/editar.py conferir VIDEO [--timeline timeline.json]
Nunca grava por cima do original. Campos da timeline: references/timeline.md."""
import argparse, hashlib, importlib.util, json, math, re, shlex, shutil, subprocess, sys, wave
from pathlib import Path

FMT = {"9:16": (1080, 1920), "16:9": (1920, 1080), "4:5": (1080, 1350), "1:1": (1080, 1080)}
CORES = {"neutro": "", "cinema": "curves=r='0/0 0.25/0.22 0.75/0.79 1/1':b='0/0.03 0.25/0.28 0.75/0.71 1/0.97',eq=contrast=1.06:saturation=0.92",
         "quente": "colorbalance=rm=.05:bm=-.05,eq=saturation=1.05", "frio": "colorbalance=rm=-.04:bm=.05", "pb": "hue=s=0,eq=contrast=1.12",
         "vivo": "eq=contrast=1.06:saturation=1.18", "auto": "normalize=smoothing=30:strength=0.35:independence=0"}
TRANS = {"dissolver": "fade", "preto": "fadeblack", "branco": "fadewhite", "empurra": "slideleft", "sobe": "slideup", "varre": "wipeleft", "zoom": "zoomin", "circulo": "circleopen", "borrao": "hblur"}
for s in (sys.stdout, sys.stderr): s.reconfigure(encoding="utf-8")
ler = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
def gravar(p, d): Path(p).parent.mkdir(parents=True, exist_ok=True); Path(p).write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8"); print("gravado:", p)
def erro(m): sys.exit("ERRO: " + m)
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
def tem(x): return shutil.which(x) is not None
def ff(*a, bruto=False):
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", *map(str, a)], capture_output=True)
    if r.returncode: erro("ffmpeg falhou:\n" + r.stderr.decode("utf-8", "replace")[-1800:])
    return r.stdout if bruto else r.stderr.decode("utf-8", "replace")
def sonda(p):
    if not Path(p).exists(): erro(f"arquivo não encontrado: {p}")
    r = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(p)], capture_output=True)
    if r.returncode: erro(f"não consegui ler {p}: " + r.stderr.decode("utf-8", "replace")[-300:])
    d = json.loads(r.stdout); v = next((s for s in d["streams"] if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic")), None)
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    o = {"dur": float(d["format"].get("duration", 0)), "audio": bool(a), "video": bool(v)}
    if v:
        w, h = v["width"], v["height"]; giro = next((abs(int(x["rotation"])) for x in v.get("side_data_list", []) if "rotation" in x), 0)
        if giro % 180 == 90: w, h = h, w
        n, m = map(int, v["avg_frame_rate"].split("/")); o.update(w=w, h=h, fps=round(n / m, 3) if m else 0, codec=v["codec_name"], pix=v.get("pix_fmt"), dur_v=float(v.get("duration", o["dur"])))
    if a: o.update(dur_a=float(a.get("duration", o["dur"])))
    return o
def pcm(p, sr=22050):
    import numpy as np
    return np.frombuffer(ff("-v", "error", "-i", p, "-vn", "-ac", 1, "-ar", sr, "-f", "f32le", "-", bruto=True), np.float32)
def volume(p):
    t = ff("-i", p, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"); f = lambda k: [float(x) for x in re.findall(k + r":\s+(-?[\d.]+|-inf)", t)][-1]
    return f("I"), f("Peak")

# ---------------------------------------------------------------- ferramentas
def ferramentas():
    mod = lambda m: importlib.util.find_spec(m) is not None
    filt = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout if tem("ffmpeg") else ""
    enc = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True).stdout if tem("ffmpeg") else ""
    f = {x: bool(re.search(rf"\s{x}\s", filt)) for x in ("silencedetect", "ass", "xfade", "loudnorm", "sidechaincompress", "minterpolate", "zoompan", "afftdn", "normalize")}
    base = tem("ffmpeg") and tem("ffprobe") and "libx264" in enc; np = mod("numpy")
    r = {"ffmpeg": tem("ffmpeg"), "ffprobe": tem("ffprobe"), "libx264": "libx264" in enc, "filtros": f, "numpy": np, "faster_whisper": mod("faster_whisper"), "opencv": mod("cv2")}
    r["pode"] = {"analisar_cenas": base and np, "transcrever": mod("faster_whisper"), "batidas": base and np, "renderizar": base and f["xfade"], "legendas": f["ass"],
                 "camera_lenta_suave": f["minterpolate"], "musica_abaixa_com_voz": f["sidechaincompress"], "volume_padrao": f["loudnorm"], "detectar_rosto": mod("cv2") and "só com --rosto MODELO.onnx (YuNet)"}
    r["sem_render"] = None if base else "use `montar --so-comandos`: entrega a timeline e o comandos.sh para rodar em outro computador"
    return r

# ---------------------------------------------------------------- análise
def cortes_de(p, fps, sens):
    """Troca de cena = salto de cor bem maior que o movimento em volta. Pega cortes de mesmo brilho e ignora câmera tremida."""
    import numpy as np
    q = np.frombuffer(ff("-v", "error", "-i", p, "-an", "-vf", "scale=32:32:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-", bruto=True), np.uint8).reshape(-1, 32 * 32 * 3).astype(np.int16)
    d = np.concatenate([[0], np.abs(np.diff(q, axis=0)).mean(1)]) if len(q) > 1 else np.zeros(1); r = []
    for k in np.flatnonzero(d > sens):
        viz = np.concatenate([d[max(0, k - 8):k], d[k + 1:k + 9]])
        if d[k] >= viz.max(initial=0) and d[k] > 3 * np.median(viz) + 2: r.append(k / fps)
    return r
def foco_cenas(p, info, cenas, rosto):
    """Centro de interesse por cena. Com --rosto usa detecção; sem ele, estima por movimento + detalhe (heurística: confira nos quadros)."""
    import numpy as np
    L = 160; A = max(2, round(L * info["h"] / info["w"] / 2) * 2); FA = 5
    q = np.frombuffer(ff("-v", "error", "-i", p, "-an", "-vf", f"fps={FA},scale={L}:{A},format=gray", "-f", "rawvideo", "-", bruto=True), np.uint8).reshape(-1, A, L).astype(np.float32)
    mov = np.concatenate([[0], np.abs(np.diff(q, axis=0)).mean((1, 2))]) if len(q) > 1 else np.zeros(len(q)); yy, xx = np.mgrid[0:A, 0:L]; saida = []
    det = None
    if rosto:
        import cv2
        det = cv2.FaceDetectorYN.create(str(rosto), "", (640, round(640 * info["h"] / info["w"])), 0.7)
    for c in cenas:
        a, b = int(c["ini"] * FA), max(int(c["ini"] * FA) + 1, int(c["fim"] * FA)); s = q[a:b]; pts = []; metodo = "movimento+detalhe"
        if det is not None:
            import cv2
            for t in np.linspace(c["ini"], max(c["ini"], c["fim"] - .1), 6):
                h = round(640 * info["h"] / info["w"]); raw = ff("-v", "error", "-ss", f"{t:.2f}", "-i", p, "-frames:v", 1, "-vf", f"scale=640:{h}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-", bruto=True)
                if len(raw) == 640 * h * 3:
                    _, r = det.detect(np.frombuffer(raw, np.uint8).reshape(h, 640, 3).copy())
                    if r is not None: m = max(r, key=lambda z: z[2] * z[3]); pts.append(((m[0] + m[2] / 2) / 640, (m[1] + m[3] / 2) / h))
            if pts: metodo = "rosto"
        conc = 1.0
        if not pts and len(s):
            m = np.abs(np.diff(s, axis=0)).mean(0) if len(s) > 1 else np.zeros((A, L)); md = s.mean(0); gy, gx = np.gradient(md)
            w = m / (m.max() + 1e-6) * min(1, m.max() / 6) + .35 * np.hypot(gx, gy) / (np.hypot(gx, gy).max() + 1e-6); w = np.where(w > np.percentile(w, 85), w, 0) ** 1.5
            if w.sum() > 0:
                x, y = (w * xx).sum() / w.sum(), (w * yy).sum() / w.sum(); pts = [(x / L, y / A)]; conc = float(1 - min(1, math.sqrt((w * (xx - x) ** 2).sum() / w.sum()) / (L * .29)))
            else: pts = [(.5, .5)]; conc = 0.0
        x, y = np.median(np.array(pts or [(.5, .5)]), 0); c.update(foco=[round(float(x), 3), round(float(y), 3)], foco_metodo=metodo, foco_confianca=round(conc, 2), movimento=round(float(mov[a:b].mean()) if len(mov[a:b]) else 0, 2))
    return [round(float(mov[i * FA:(i + 1) * FA].mean()), 2) for i in range(math.ceil(len(mov) / FA))]
def transcrever(p, idioma, modelo, baixar):
    if importlib.util.find_spec("faster_whisper") is None: return None, "faster-whisper não está instalado"
    from faster_whisper import WhisperModel
    try: m = WhisperModel(modelo, device="cpu", compute_type="int8", local_files_only=not baixar)
    except Exception as e: return None, f"modelo '{modelo}' não está neste computador (use --baixar-modelo com autorização): {type(e).__name__}"
    segs, _ = m.transcribe(str(p), language=idioma, word_timestamps=True, vad_filter=True, condition_on_previous_text=False)
    return [{"p": w.word.strip(), "ini": round(w.start, 3), "fim": round(w.end, 3), "conf": round(w.probability, 2)} for s in segs for w in s.words], None
def analisar(a):
    p = Path(a.video).resolve(); i = sonda(p); out = Path(a.saida); out.mkdir(parents=True, exist_ok=True)
    if not i["video"]: erro("o arquivo não tem vídeo")
    cs = [0.0] + cortes_de(p, i["fps"] or 30, a.corte); cs = [c for k, c in enumerate(cs) if k == 0 or c - cs[k - 1] > .1] + [i["dur"]]
    cenas = [{"ini": round(x, 3), "fim": round(y, 3)} for x, y in zip(cs, cs[1:]) if y - x > .05]
    r = {"arquivo": str(p), "sha256": sha(p), "info": i, "cenas": cenas, "movimento_por_s": foco_cenas(p, i, cenas, a.rosto), "silencios": [], "fala": None, "fala_motivo": "vídeo sem áudio"}
    if i["audio"]:
        import numpy as np
        x = pcm(p, 16000); r["energia_por_s"] = [round(float(20 * np.log10(np.sqrt((x[k:k + 16000] ** 2).mean()) + 1e-6)), 1) for k in range(0, len(x), 16000)]
        lufs, pico = volume(p); r["volume"] = {"lufs": lufs, "pico": pico}; lim = a.silencio if a.silencio is not None else max(-50, min(-28, lufs - 16))
        t = ff("-i", p, "-vn", "-af", f"silencedetect=noise={lim}dB:d=0.3", "-f", "null", "-"); ini = [max(0, float(z)) for z in re.findall(r"silence_start: (-?[\d.]+)", t)]; fim = [float(z) for z in re.findall(r"silence_end: ([\d.]+)", t)]
        r["silencios"] = [[round(u, 3), round(v, 3)] for u, v in zip(ini, fim + [i["dur"]])]; r["silencio_limite_db"] = round(lim, 1)
        r["fala"], r["fala_motivo"] = (None, "pulada a pedido") if a.sem_fala else transcrever(p, a.idioma, a.modelo, a.baixar_modelo)
        if r["fala"]:
            baixa = [w["p"] for w in r["fala"] if w["conf"] < .5]; r["fala_revisar"] = baixa; print(f"fala: {len(r['fala'])} palavras; {len(baixa)} com baixa confiança")
    passo = max(.5, i["dur"] / 40); ff("-v", "error", "-y", "-i", p, "-an", "-vf", f"fps=1/{passo},scale=200:-2,tile=10x4", "-frames:v", 1, out / "contato.jpg"); r["contato_passo_s"] = round(passo, 2)
    print(f"{len(cenas)} cenas, {len(r['silencios'])} silêncios" + (f"; fala indisponível: {r['fala_motivo']}" if r["fala"] is None else "")); gravar(out / "analise.json", r)

# ---------------------------------------------------------------- batidas (fluxo espectral + programação dinâmica)
def achar_batidas(x, sr=22050, hop=256):
    import numpy as np
    n = 1024
    if len(x) < sr * 2: erro("música curta demais para achar batidas (mínimo 2 s)")
    x = np.pad(x, (n // 2, n)); k = (len(x) - n) // hop; idx = np.arange(n)[None] + hop * np.arange(k)[:, None]; S = np.log1p(50 * np.abs(np.fft.rfft(x[idx] * np.hanning(n), axis=1)))
    o = np.concatenate([[0], np.maximum(np.diff(S, axis=0), 0).mean(1)]); o = np.maximum(o - np.convolve(o, np.ones(41) / 41, "same"), 0)
    if o.std() < 1e-6: erro("a música não tem ataques detectáveis")
    o /= o.std(); fps = sr / hop; ac = np.correlate(o, o, "full")[len(o) - 1:]; lag = np.arange(1, min(len(ac), int(fps * 2))); bpm = 60 * fps / lag; w = np.exp(-.5 * (np.log2(bpm / 120) / .9) ** 2) * ((bpm > 55) & (bpm < 210))
    L = int(lag[np.argmax(ac[lag] * w)]); a, b, c = ac[L - 1:L + 2]; P = L + (.5 * (a - c) / (a - 2 * b + c) if a - 2 * b + c else 0); conf = float(max(0, ac[L] / ac[0]))
    s = o.copy(); ant = np.full(len(o), -1)
    for t in range(int(P * 2), len(o)):
        d = np.arange(t - int(P * 2), t - int(P / 2)); v = s[d] - 100 * np.log((t - d) / P) ** 2; j = int(np.argmax(v)); s[t] += max(0, v[j]); ant[t] = d[j] if v[j] > 0 else -1
    t = int(len(s) - P + np.argmax(s[-int(P):])); r = []
    while t >= 0: r.append(t / fps); t = ant[t]
    r = r[::-1]; f = [float(o[min(len(o) - 1, max(0, int(z * fps) - 2)):int(z * fps) + 3].max(initial=0)) for z in r]
    return round(60 * fps / P, 2), [round(z, 3) for z in r], [round(z, 2) for z in f], round(conf, 2)
def batidas(a):
    b, t, f, c = achar_batidas(pcm(a.musica)); gravar(a.saida, {"arquivo": str(Path(a.musica).resolve()), "bpm": b, "confianca": c, "batidas": t, "forca": f})
    print(f"{b} BPM, {len(t)} batidas, confiança {c}" + ("  AVISO: confiança baixa, confira de ouvido" if c < .3 else ""))

# ---------------------------------------------------------------- sugestões de corte (sempre para revisão)
def trechos_fala(an, pausa, folga):
    d = an["info"]["dur"]
    if an.get("fala"):
        r = []
        for w in an["fala"]:
            if w.get("cortar"): continue
            if r and w["ini"] - r[-1][1] <= pausa: r[-1][1] = w["fim"]
            else: r.append([w["ini"], w["fim"]])
    else:
        r = []; t = 0
        for u, v in [s for s in an["silencios"] if s[1] - s[0] > pausa] + [[d, d]]:
            if u - t > .15: r.append([t, u])
            t = v
    r = [[max(0, u - folga), min(d, v + folga)] for u, v in r]; j = []
    for u, v in r:
        if j and u <= j[-1][1]: j[-1][1] = max(v, j[-1][1])
        else: j.append([u, v])
    return [[round(u, 3), round(v, 3)] for u, v in j]
def cena_em(an, t): return next((c for c in an["cenas"] if c["ini"] <= t < c["fim"]), an["cenas"][-1])
def pontuar(an):
    """Nota por trecho com o motivo de cada ponto. Mede sinal (som, movimento, números, perguntas); não entende se é engraçado ou importante."""
    import numpy as np
    e = np.array(an.get("energia_por_s") or [0]); m = np.array(an["movimento_por_s"] or [0]); z = lambda v, x: float((x - v.mean()) / (v.std() + 1e-6)); r = []
    if an.get("fala"):
        fr = []; at = []
        for k, w in enumerate(an["fala"]):
            if w.get("cortar"): continue
            at.append(w); prox = an["fala"][k + 1]["ini"] if k + 1 < len(an["fala"]) else 9e9
            if re.search(r"[.!?…]$", w["p"]) or prox - w["fim"] > .7 or w["fim"] - at[0]["ini"] > 9: fr.append(at); at = []
        if at: fr.append(at)
        base = [(f[0]["ini"], f[-1]["fim"], " ".join(w["p"] for w in f)) for f in fr]
    else: base = [(t, min(t + 4, c["fim"]), None) for c in an["cenas"] for t in np.arange(c["ini"], max(c["ini"] + .1, c["fim"] - 1), 4)]
    for u, v, txt in base:
        if v - u < .6: continue
        s = slice(int(u), max(int(u) + 1, math.ceil(v))); por = []; n = 0
        for nome, arr in (("som mais forte", e), ("mais movimento", m)):
            if len(arr[s]): q = max(-1, min(2, z(arr, arr[s].mean()))); n += q; q > .5 and por.append(nome)
        if txt:
            if re.search(r"\d|\b(mil|milhão|milhões|cem|metade|dobro)\b", txt, re.I): n += 1; por.append("tem número")
            if "?" in txt: n += .8; por.append("é pergunta")
            if re.search(r"\b(nunca|sempre|segredo|erro|verdade|ninguém|primeir[oa]|melhor|pior|mas)\b", txt, re.I): n += .6; por.append("palavra de contraste")
        r.append({"ini": round(float(u), 3), "fim": round(float(v), 3), "nota": round(n, 2), "motivos": por or ["sem destaque"], "texto": txt})
    return sorted(r, key=lambda x: -x["nota"])
def sugerir(a):
    ans = [ler(p) for p in a.analises]; T = {"formato": a.formato, "fps": 30, "revisar": True, "analises": {x["arquivo"]: str(Path(p).resolve()) for x, p in zip(ans, a.analises)}, "direitos": "", "clipes": []}; an = ans[0]; C = T["clipes"]
    if a.modo == "pausas":
        for x in ans:
            if not x["info"]["audio"]: erro(f"{x['arquivo']}: sem áudio, não há pausas para remover")
            for k, (u, v) in enumerate(trechos_fala(x, a.pausa, a.folga)): C.append({"arquivo": x["arquivo"], "ini": u, "fim": v, "foco": cena_em(x, (u + v) / 2)["foco"], **({"zoom": 1.12} if a.punch and k % 2 else {})})
        tot = sum(x["info"]["dur"] for x in ans); fica = sum(c["fim"] - c["ini"] for c in C); print(f"{tot:.1f} s -> {fica:.1f} s em {len(C)} trechos")
    elif a.modo == "melhores":
        todos = sorted([{**m, "a": x} for x in ans for m in pontuar(x)], key=lambda x: -x["nota"]); t = 0; esc = []
        for m in todos:
            d = m["fim"] - m["ini"]
            if t + d <= a.duracao * 1.08: esc.append(m); t += d
        for m in sorted(esc, key=lambda m: (ans.index(m["a"]), m["ini"])): C.append({"arquivo": m["a"]["arquivo"], "ini": max(0, round(m["ini"] - .06, 3)), "fim": min(m["a"]["info"]["dur"], round(m["fim"] + .1, 3)), "foco": cena_em(m["a"], m["ini"])["foco"], "nota": m["nota"], "motivos": m["motivos"], **({"texto": m["texto"]} if m["texto"] else {})})
        for m in todos[:12]: print(f"{m['nota']:5.2f}  {m['ini']:7.2f}-{m['fim']:7.2f}  {', '.join(m['motivos'])}  {(m['texto'] or '')[:70]}")
    else:
        if not a.batidas: erro("informe --batidas batidas.json")
        b = ler(a.batidas); t = [x for x in b["batidas"] if x <= a.duracao][::a.cada]
        if len(t) < 2: erro("poucas batidas na duração pedida")
        cand = sorted([(c["movimento"], k, c, x) for x in ans for k, c in enumerate(x["cenas"]) if c["fim"] - c["ini"] > .2], key=lambda z: -z[0])
        cand = sorted(cand[:max(len(t) - 1, 1)], key=lambda z: (ans.index(z[3]), z[1])); usados = {}; ini0 = t[0]
        for k, (u, v) in enumerate(zip(t, t[1:])):
            for tent in range(len(cand)):
                _, i, c, x = cand[(k + tent) % len(cand)]; ch = (x["arquivo"], i); p = usados.get(ch, c["ini"])
                if p + (v - u) <= c["fim"] + .001: break
            else: print(f"AVISO: acabou o material sem repetir aos {u - ini0:.1f} s; a montagem para aí"); break
            usados[ch] = p + v - u; C.append({"arquivo": x["arquivo"], "ini": round(p, 3), "fim": round(p + v - u, 3), "foco": c["foco"], "audio": "mudo"})
        T["musica"] = {"arquivo": b["arquivo"], "inicio": ini0, "volume": 1.0, "licenca": ""}; T["batidas"] = [round(x - ini0, 3) for x in t[:len(C) + 1]]
    if not C: erro("nenhum trecho encontrado")
    gravar(a.saida, T); print("Revise os trechos e preencha 'direitos'" + (" e a 'licenca' da música" if T.get("musica") else "") + " antes de montar.")

# ---------------------------------------------------------------- tempo: origem -> saída
def mapa(c):
    """Devolve (nós [(t_origem, t_saída)], pedaços de áudio, duração de saída). Tempos relativos ao início do clipe."""
    D = c["fim"] - c["ini"]; v = c.get("velocidade", 1); N = 1
    if isinstance(v, list):
        if len(v) < 2 or v[0][0] != 0 or v[-1][0] != 1 or any(q[0] <= p[0] for p, q in zip(v, v[1:])): erro("curva de velocidade: use pontos [posição, velocidade] de 0 a 1, em ordem")
        N = 32
    def vel(u):
        if not isinstance(v, list): return v
        for (a, x), (b, y) in zip(v, v[1:]):
            if u <= b: k = (u - a) / (b - a); k = k * k * (3 - 2 * k); return x + (y - x) * k
        return v[-1][1]
    if min([p[1] for p in v] if isinstance(v, list) else [v]) < .1: erro("velocidade mínima é 0.1")
    nos = [(0.0, 0.0)]; ped = []; fz = c.get("congela")
    cortes = sorted({D * k / N for k in range(N + 1)} | ({min(D, fz["em"])} if fz else set()))
    for a, b in zip(cortes, cortes[1:]):
        if fz and abs(a - fz["em"]) < 1e-9: nos.append((a, nos[-1][1] + fz["dur"])); ped.append((None, None, fz["dur"]))
        s = vel((a + b) / 2 / D); nos.append((b, nos[-1][1] + (b - a) / s)); ped.append((a, b, s))
    if fz and fz["em"] >= D: nos.append((D, nos[-1][1] + fz["dur"])); ped.append((None, None, fz["dur"]))
    return nos, ped, nos[-1][1]
def saida_de(nos, t):
    for (a, x), (b, y) in zip(nos, nos[1:]):
        if a <= t <= b and b > a: return x + (y - x) * (t - a) / (b - a)
    return None
def duracao(c):
    if c.get("tipo") == "imagem": return c["dur"]
    if c.get("tipo") == "dividida": return min(duracao(x) for x in c["lados"])
    return mapa(c)[2]

# ---------------------------------------------------------------- montagem
class Oficina:
    """Roda ou só registra os comandos; tudo vai para comandos.sh."""
    def __init__(s, pasta, rodar): s.p = pasta; s.rodar = rodar; s.linhas = []
    def ff(s, *a):
        cmd = ["ffmpeg", "-nostdin", "-hide_banner", "-v", "error", "-y", *map(str, a)]; s.linhas.append(shlex.join(cmd))
        if s.rodar:
            r = subprocess.run(cmd, cwd=s.p, capture_output=True)
            if r.returncode: s.fechar(); erro("comando falhou:\n" + s.linhas[-1][:900] + "\n" + r.stderr.decode("utf-8", "replace")[-1500:])
    def fechar(s): (s.p / "comandos.sh").write_text("#!/usr/bin/env bash\n# Recria esta edição. Rode com: bash comandos.sh\nset -e\ncd \"$(dirname \"$0\")\"\nmkdir -p partes\n" + "\n".join(s.linhas) + "\n", encoding="utf-8", newline="\n")
def cor_de(c):
    if not c: return ""
    if isinstance(c, str): c = {"base": c}
    if c.get("base", "neutro") not in CORES: erro(f"cor '{c['base']}' não existe; use {', '.join(CORES)}")
    f = [CORES[c.get("base", "neutro")]]; e = [f"{k}={c[n]}" for n, k in (("brilho", "brightness"), ("contraste", "contrast"), ("saturacao", "saturation"), ("gama", "gamma")) if n in c]
    return ",".join(x for x in f + (["eq=" + ":".join(e)] if e else []) if x)
def enquadrar(c, W, H, fps, f):
    """Filtro que leva o quadro para WxH. zoom: número (punch-in), [de, até] (push-in) ou "soco" (tranco que volta)."""
    z = c.get("zoom", 1); modo = c.get("enquadre", "cortar"); fx, fy = c.get("foco") or [.5, .5]; ax, ay = c.get("ancora") or [.5, .5]; fixo = z if isinstance(z, (int, float)) else 1
    if fixo < 1: erro("zoom não pode ser menor que 1")
    if modo in ("caber", "borrado"):
        ent = f"scale={W}:{H}:force_original_aspect_ratio=decrease:force_divisible_by=2"
        g = f"{ent},pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:black" if modo == "caber" else f"split[_a][_b];[_a]scale={W // 8 * 2}:{H // 8 * 2}:force_original_aspect_ratio=increase,crop={W // 8 * 2}:{H // 8 * 2},gblur=sigma=12,scale={W}:{H},eq=brightness=-0.12[_f];[_b]{ent}[_g];[_f][_g]overlay=(W-w)/2:(H-h)/2"
        fx = fy = .5
        if fixo > 1: g += f",scale={round(W * fixo / 2) * 2}:-2,crop={W}:{H}"
    elif modo == "cortar":
        a, b = round(W * fixo / 2) * 2, round(H * fixo / 2) * 2; tr = c.get("trilha")
        if tr:  # [[t, x, y], ...] em segundos do clipe: o quadro acompanha o assunto
            def ex(k):
                e = str(tr[-1][k])
                for p, q in reversed(list(zip(tr, tr[1:]))): e = f"if(lt(t,{q[0]}),{p[k]}+({q[k]}-{p[k]})*max(0,t-{p[0]})/{q[0] - p[0]:.4f},{e})"
                return e
            X, Y = ex(1), ex(2)
        else: X, Y = fx, fy
        g = f"scale={a}:{b}:force_original_aspect_ratio=increase:force_divisible_by=2:flags=lanczos,crop={W}:{H}:x='max(0,min(iw-{W},({X})*iw-{ax}*{W}))':y='max(0,min(ih-{H},({Y})*ih-{ay}*{H}))'"
    else: erro(f"enquadre '{modo}' não existe; use cortar, borrado ou caber")
    if z == "soco": e = f"1+0.13*exp(-on/{fps}*7)"
    elif isinstance(z, list): e = f"{z[0]}+({z[1]}-{z[0]})*min(1,on/{max(1, f - 1)})"
    else: e = None
    if e: f2 = f",scale={W * 2}:{H * 2}:flags=bicubic,zoompan=z='{e}':x='iw/2-iw/zoom/2':y='ih*0.45-ih*0.45/zoom':d=1:s={W}x{H}:fps={fps}"
    else: f2 = ""
    return g, f2
def clipe(of, c, W, H, fps, n, sai, cor=""):
    """Um clipe -> um arquivo com exatamente n quadros e áudio PCM do mesmo tamanho."""
    dur = n / fps; fim = ["-frames:v", n, "-c:v", "libx264", "-preset", "veryfast", "-crf", 14, "-pix_fmt", "yuv420p", "-r", fps, "-video_track_timescale", 90000, "-c:a", "pcm_s16le", "-ar", 48000, "-ac", 2, sai]
    cor = ",".join(x for x in (cor_de(c.get("cor")) or cor, ) if x); pos = f"setsar=1{',' + cor if cor else ''},format=yuv420p"; mudo = f"anullsrc=r=48000:cl=stereo,atrim=0:{dur:.6f}[a]"
    if c.get("tipo") == "dividida":
        vert = c.get("orientacao", "vertical") == "vertical"; w, h = (W, H // 2) if vert else (W // 2, H)
        if len(c["lados"]) != 2: erro("tela dividida precisa de 2 lados")
        ent = []
        for k, l in enumerate(c["lados"]): p = sai.replace(".mkv", f"_{'ab'[k]}.mkv"); clipe(of, l, w, h, fps, n, p, cor); ent += ["-i", p]
        fi = c.get("divisoria", 6); box = f",drawbox=x=0:y={h - fi // 2}:w={W}:h={fi}:color=white:t=fill" if vert else f",drawbox=x={w - fi // 2}:y=0:w={fi}:h={H}:color=white:t=fill"
        q = c.get("audio_de", 0); som = mudo if q is None else f"[{q}:a]anull[a]"
        return of.ff(*ent, "-filter_complex", f"[0:v][1:v]{'v' if vert else 'h'}stack{box if fi else ''},{pos}[v];{som}", "-map", "[v]", "-map", "[a]", *fim)
    g, zp = enquadrar(c, W, H, fps, n)
    if c.get("tipo") == "imagem": return of.ff("-loop", 1, "-framerate", fps, "-t", f"{dur + .2:.3f}", "-i", c["arquivo"], "-filter_complex", f"[0:v]{g}{zp},{pos}[v];{mudo}", "-map", "[v]", "-map", "[a]", *fim)
    nos, ped, _ = mapa(c); D = c["fim"] - c["ini"]; lento = c.get("suave") and min(s for a, b, s in ped if a is not None) < .95
    if len(nos) == 2 and abs(ped[0][2] - 1) < 1e-9: tempo = "setpts=PTS-STARTPTS"
    else:
        e = f"{nos[-1][1]:.5f}"
        for (a, x), (b, y) in reversed(list(zip(nos, nos[1:]))):
            if b > a: e = f"if(lt(T,{b:.5f}),{x:.5f}+(T-{a:.5f})*{(y - x) / (b - a):.6f},{e})"
        tempo = f"setpts=PTS-STARTPTS,setpts='({e})/TB'"
    v = f"[0:v]{g},{tempo}" + (f",minterpolate=fps={fps}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1" if lento else f",fps={fps}") + f",tpad=stop_mode=clone:stop_duration=1{zp},{pos}[v]"
    aud = c.get("audio", "mudo" if isinstance(c.get("velocidade"), list) else "manter")
    if aud == "mudo" or not c["_audio"]: s = mudo
    else:
        def at(x):
            r = []
            while x < .5: r.append("atempo=0.5"); x /= .5
            return ",".join(r + [f"atempo={x:.5f}"])
        nr = sum(p[0] is not None for p in ped); s = f"[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit={nr}" + "".join(f"[s{k}]" for k in range(nr)) + ";"; k = 0; r = ""
        for j, (a, b, x) in enumerate(ped):
            if a is None: s += f"anullsrc=r=48000:cl=stereo,atrim=0:{x:.5f}[p{j}];"
            else: s += f"[s{k}]atrim={a:.5f}:{b:.5f},asetpts=PTS-STARTPTS,{at(x)}[p{j}];"; k += 1
            r += f"[p{j}]"
        g3 = min(.008, dur / 4); s += f"{r}concat=n={len(ped)}:v=0:a=1,apad,atrim=0:{dur:.6f},afade=t=in:d={g3:.4f},afade=t=out:st={dur - g3:.5f}:d={g3:.4f}[a]"
    of.ff("-ss", f"{c['ini']:.4f}", "-t", f"{D:.4f}", "-i", c["arquivo"], "-filter_complex", v + ";" + s, "-map", "[v]", "-map", "[a]", *fim)

def preparar(T, base):
    """Confere tudo antes de gastar tempo de render."""
    if not T.get("clipes"): erro("a timeline não tem clipes")
    av = []; info = {}
    def arq(o, ch="arquivo"):
        p = Path(o[ch]); o[ch] = str((p if p.is_absolute() else base / p).resolve()); info.setdefault(o[ch], None)
        if info[o[ch]] is None: info[o[ch]] = sonda(o[ch]) if tem("ffprobe") else {"dur": 9e9, "audio": True, "video": True}
        return info[o[ch]]
    def ver(c, nome):
        t = c.get("tipo", "video")
        if t == "dividida": [ver(l, f"{nome}, lado {k + 1}") for k, l in enumerate(c["lados"])]; return
        i = arq(c); c["_audio"] = i["audio"]
        if t == "imagem": return
        if not i["video"]: erro(f"{nome}: o arquivo não tem vídeo")
        if not 0 <= c["ini"] < c["fim"]: erro(f"{nome}: tempos inválidos ({c['ini']} a {c['fim']})")
        if c["fim"] > i["dur"] + .06: erro(f"{nome}: pede até {c['fim']} s, mas o original acaba em {i['dur']:.2f} s")
        z = c.get("zoom", 1); z = max(z) if isinstance(z, list) else 1.13 if z == "soco" else z
        if i.get("w") and c.get("enquadre", "cortar") == "cortar": c["_px"] = min(i["w"], i["h"]) / z
        v = c.get("velocidade", 1); m = min(p[1] for p in v) if isinstance(v, list) else v
        if m < .95 and i.get("fps") and i["fps"] * m < 20 and not c.get("suave"): av.append(f"{nome}: {i['fps']:.0f} fps a {m}x mostra ~{i['fps'] * m:.0f} quadros por segundo e trava; use \"suave\": true ou menos câmera lenta")
    for k, c in enumerate(T["clipes"]): ver(c, f"clipe {k}")
    for k, b in enumerate(T.get("broll", [])): b.setdefault("ini", 0); b.setdefault("fim", b["ini"] + b["dur"]); b["audio"] = "mudo"; ver(b, f"b-roll {k}")
    m = T.get("musica")
    if m:
        if not str(m.get("licenca", "")).strip(): erro("musica.licenca está vazia: diga de onde vem a autorização (própria, biblioteca com licença, domínio público + link)")
        if not arq(m)["audio"]: erro("o arquivo da música não tem áudio")
    if not str(T.get("direitos", "")).strip(): erro("'direitos' está vazio: diga de quem são os vídeos ou a autorização de uso")
    return av, info
def tempos(T, fps):
    """Quadro inicial de cada clipe na saída, já descontando as transições."""
    r = []; t = 0.0; q0 = 0
    for k, c in enumerate(T["clipes"]):
        tr = c.get("entra") if k else None; d = 0
        if tr:
            if tr["tipo"] not in TRANS: erro(f"transição '{tr['tipo']}' não existe; use {', '.join(TRANS)}")
            d = max(1, round(tr.get("dur", .3) * fps))
        t += duracao(c); q1 = round(t * fps); n = q1 - q0
        if n < 1: erro(f"clipe {k}: curto demais (menos de 1 quadro)")
        if d and (d >= n or d >= r[-1]["n"]): erro(f"clipe {k}: transição maior que o clipe")
        r.append({"n": n, "d": d, "q": (r[-1]["q"] + r[-1]["n"] - d) if r else 0}); q0 = q1
    return r
def palavras_saida(T, tp, fps):
    """Leva as palavras da transcrição para o tempo da edição. Só usa o que está na análise; não cria texto."""
    r = []; cache = {}
    for c, t in zip(T["clipes"], tp):
        a = T.get("analises", {})
        fonte = c if c.get("tipo", "video") == "video" else c["lados"][c.get("audio_de") or 0] if c.get("tipo") == "dividida" else None
        if not fonte or fonte.get("audio") == "mudo" or isinstance(fonte.get("velocidade"), list) or fonte["arquivo"] not in a: continue
        an = cache.setdefault(fonte["arquivo"], ler(a[fonte["arquivo"]])); nos = mapa(fonte)[0]
        for w in an.get("fala") or []:
            m = (w["ini"] + w["fim"]) / 2
            if w.get("cortar") or not fonte["ini"] <= m <= fonte["fim"]: continue
            u = saida_de(nos, max(0, w["ini"] - fonte["ini"])); v = saida_de(nos, min(fonte["fim"], w["fim"]) - fonte["ini"])
            if u is not None and v is not None: r.append({"p": w["p"], "ini": u + t["q"] / fps, "fim": min(v, t["n"] / fps) + t["q"] / fps, "conf": w.get("conf", 1), "q": t["q"]})
    return r
def ass(T, tp, fps, W, H, sai):
    L = T.get("legendas"); X = T.get("textos", []); E = []; k = W / 1080 if W <= H else H / 1080
    hexa = lambda c: "&H00" + c.lstrip("#")[4:6] + c.lstrip("#")[2:4] + c.lstrip("#")[0:2]; tm = lambda t: f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{int(round(t * 100)) % 6000 / 100:05.2f}"; limpo = lambda s: s.replace("\\", "").replace("{", "(").replace("}", ")")
    f = {"fonte": "Arial Black", "tam": 84, "cor": "#FFFFFF", "destaque": "#FFD400", "y": .70, "max": 3, "maiusculas": True, "modo": "palavra", **(L or {})}; lin = []; srt = []
    if L:
        P = palavras_saida(T, tp, fps); g = []
        if not P: print("AVISO: legendas pedidas, mas não há transcrição para os trechos usados; o vídeo sai sem legenda")
        lim = (W * .84) / (f["tam"] * k * .74)
        for w in P:
            if g and len(g[-1]) < f["max"] and g[-1][-1]["q"] == w["q"] and w["ini"] - g[-1][-1]["fim"] < .45 and not re.search(r"[.!?,:]$", g[-1][-1]["p"]) and sum(len(q["p"]) + 1 for q in g[-1]) + len(w["p"]) <= lim: g[-1].append(w)
            else: g.append([w])
        for i, q in enumerate(g):
            tx = [limpo(w["p"]).strip(",.;:") for w in q]; tx = [s.upper() for s in tx] if f["maiusculas"] else tx; fim = min(q[-1]["fim"] + .25, g[i + 1][0]["ini"] if i + 1 < len(g) else 9e9); srt.append((q[0]["ini"], fim, " ".join(w["p"] for w in q)))
            esc = min(1, lim / max(1, len(" ".join(tx)))); fs = f"\\fs{f['tam'] * k * esc:.0f}"
            for j, w in enumerate(q):
                a, b = w["ini"], q[j + 1]["ini"] if j + 1 < len(q) else fim
                if f["modo"] == "bloco":
                    if j: continue
                    b = fim
                t = " ".join(("{\\c" + hexa(f["destaque"]) + "&\\fscx112\\fscy112\\t(0,90,\\fscx100\\fscy100)}" + s + "{\\c" + hexa(f["cor"]) + "&}") if o == j and f["modo"] == "palavra" else s for o, s in enumerate(tx))
                if b - a > .01: lin.append(f"Dialogue: 0,{tm(a)},{tm(b)},L,,0,0,0,,{{\\an5\\pos({W // 2},{round(H * f['y'])}){fs}}}{t}"); E.append((a, b, len(" ".join(tx))))
        rel = [w["p"] for w in P if w["conf"] < .5]
        if rel: print("REVISAR na legenda (baixa confiança):", ", ".join(rel[:20]))
    for x in X:
        tam = x.get("tam", 72) * k; ls = limpo(x["t"]).split("\n"); tam = min(tam, W * .84 / (max(map(len, ls)) * .62)); an = "\\fad(120,100)" if x.get("anima", True) else ""
        lin.append(f"Dialogue: 1,{tm(x['ini'])},{tm(x['fim'])},{'C' if x.get('caixa') else 'L'},,0,0,0,,{{\\an5\\pos({round(W * x.get('x', .5))},{round(H * x.get('y', .2))})\\fs{tam:.0f}\\c{hexa(x.get('cor', '#FFFFFF'))}&{an}}}" + "\\N".join(ls))
    if not lin: return False
    est = lambda n, b, o, s, bc: f"Style: {n},{f['fonte']},{f['tam'] * k:.0f},{hexa(f['cor'])},&H0,{bc},&H96000000,0,0,0,0,100,100,0,0,{b},{o},{s},5,40,40,40,1"
    (sai / "legendas.ass").write_text(f"[Script Info]\nScriptType: v4.00+\nPlayResX: {W}\nPlayResY: {H}\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n" + est("L", 1, round(7 * k), round(3 * k), "&H00101010") + "\n" + est("C", 3, round(16 * k), 0, "&H00202020") + "\n\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n" + "\n".join(lin) + "\n", encoding="utf-8-sig")
    if srt: s3 = lambda t: f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(t * 1000 % 1000):03d}"; (sai / "legendas.srt").write_text("\n".join(f"{i + 1}\n{s3(a)} --> {s3(b)}\n{t}\n" for i, (a, b, t) in enumerate(srt)), encoding="utf-8")
    return True
def montar(a):
    base = Path(a.timeline).resolve().parent; raiz = Path(a.saida).resolve(); rodar = not a.so_comandos
    if rodar and not (tem("ffmpeg") and tem("ffprobe")): print("AVISO: sem ffmpeg neste computador; gerando só a timeline e os comandos"); rodar = False
    T0 = ler(a.timeline); fmts = (a.formatos or T0.get("formato", "9:16")).split(",")
    for fm in fmts:
        if fm not in FMT: erro(f"formato '{fm}' não existe; use {', '.join(FMT)}")
    for fm in fmts:
        T = json.loads(json.dumps(T0)); av, info = preparar(T, base); W, H = FMT[fm]; fps = T.get("fps", 30); sai = raiz / fm.replace(":", "x"); 
        if any(Path(p).parent == sai or Path(p).parent == sai / "partes" for p in info): erro("a pasta de saída contém um dos originais; escolha outra")
        (sai / "partes").mkdir(parents=True, exist_ok=True); antes = {p: sha(p) for p in info if Path(p).exists()} if rodar else {}
        px = [c["_px"] for c in T["clipes"] if c.get("_px")]
        if px and min(px) < 700: av.append(f"material com ~{min(px):.0f} px no lado menor depois do zoom: vai ficar mole em {W}x{H}")
        for x in av: print("AVISO:", x)
        of = Oficina(sai, rodar); tp = tempos(T, fps); cor = cor_de(T.get("cor")); C = T["clipes"]; total = (tp[-1]["q"] + tp[-1]["n"]) / fps
        for k, (c, t) in enumerate(zip(C, tp)): clipe(of, c, W, H, fps, t["n"], f"partes/c{k:03d}.mkv", cor)
        # 1) corte seco: junta sem recomprimir; 2) transições: xfade entre os blocos
        blocos = []
        for k, t in enumerate(tp):
            if k == 0 or t["d"]: blocos.append({"i": [], "n": 0, "d": t["d"]})
            blocos[-1]["i"].append(k); blocos[-1]["n"] += t["n"]
        for b, B in enumerate(blocos):
            (sai / f"partes/b{b:02d}.txt").write_text("".join(f"file 'c{k:03d}.mkv'\n" for k in B["i"]), encoding="utf-8"); of.linhas.append("printf '%s\\n' " + " ".join(f"\"file 'c{k:03d}.mkv'\"" for k in B["i"]) + f" > partes/b{b:02d}.txt")
            of.ff("-f", "concat", "-safe", 0, "-i", f"partes/b{b:02d}.txt", "-c", "copy", f"partes/b{b:02d}.mkv")
        ent = [z for b in range(len(blocos)) for z in ("-i", f"partes/b{b:02d}.mkv")]; F = []; v, s = "0:v", "0:a"; pos = blocos[0]["n"]
        for b in range(1, len(blocos)):
            d = blocos[b]["d"]; tr = TRANS[C[blocos[b]["i"][0]]["entra"]["tipo"]]; F.append(f"[{v}]settb=1/90000,setpts=PTS-STARTPTS[x{b}];[{b}:v]settb=1/90000,setpts=PTS-STARTPTS[y{b}];[x{b}][y{b}]xfade=transition={tr}:duration={d / fps:.5f}:offset={(pos - d) / fps:.5f}[v{b}];[{s}][{b}:a]acrossfade=d={d / fps:.5f}[a{b}]"); v, s = f"v{b}", f"a{b}"; pos += blocos[b]["n"] - d
        n = len(blocos)
        for k, b in enumerate(T.get("broll", [])):
            q = round(duracao(b) * fps); clipe(of, b, W, H, fps, q, f"partes/r{k:02d}.mkv", cor); ent += ["-i", f"partes/r{k:02d}.mkv"]; F.append(f"[{n}:v]setpts=PTS-STARTPTS+{b['em']}/TB[r{k}];[{v}][r{k}]overlay=eof_action=pass:enable='between(t,{b['em']},{b['em'] + q / fps - .5 / fps:.4f})'[w{k}]"); v = f"w{k}"; n += 1
        pv = []
        if T.get("barras"): h = round((H - W / T["barras"]) / 2); h > 0 and pv.append(f"drawbox=0:0:{W}:{h}:black:fill,drawbox=0:{H - h}:{W}:{h}:black:fill")
        if ass(T, tp, fps, W, H, sai): pv.append("ass=legendas.ass")
        F.append(f"[{v}]{','.join(pv + ['format=yuv420p'])}[vf]"); A = T.get("audio", {}); voz = []
        if A.get("limpar_ruido"): voz.append("afftdn=nr=12:nf=-35")
        if A.get("voz", True): voz += ["highpass=f=75", "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120"]
        F.append(f"[{s}]{','.join(voz + ['volume=' + str(A.get('volume', 1))])}[vz]"); m = T.get("musica"); s = "vz"
        if m:
            ent += ["-ss", m.get("inicio", 0), "-i", m["arquivo"]]; fo = min(m.get("some", .8), total / 3); F.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={m.get('volume', .25)},apad,atrim=0:{total:.4f},afade=t=out:st={total - fo:.3f}:d={fo:.3f}[mu]")
            if m.get("abaixa", True): F.append("[vz]asplit[vz1][vz2];[mu][vz2]sidechaincompress=threshold=0.03:ratio=6:attack=25:release=350[mb];[vz1][mb]amix=inputs=2:duration=first:normalize=0[mx]")
            else: F.append("[vz][mu]amix=inputs=2:duration=first:normalize=0[mx]")
            s = "mx"
        alvo = A.get("lufs", -14); ln = f"loudnorm=I={alvo}:TP=-1.5:LRA=11"; F.append(f"[{s}]aresample=48000,atrim=0:{total:.5f}[af]")
        of.ff(*ent, "-filter_complex", ";".join(F), "-map", "[vf]", "-map", "[af]", "-c:v", "libx264", "-preset", "medium", "-crf", a.crf, "-r", fps, "-t", f"{total:.5f}", "-c:a", "pcm_s16le", "partes/junto.mkv")
        if rodar:
            junto = sai / "partes/junto.mkv"; med, _ = volume(junto); g = min(30, alvo - med); teto = .75; ln = None
            if med < -60: print("AVISO: a edição está muda ou quase; volume não ajustado"); ln = "anull"
        fim = lambda af: ("-i", "partes/junto.mkv", "-c:v", "copy", "-af", af + ",aresample=48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "FINAL.mp4")
        if ln: of.ff(*fim(ln))
        else:  # ganho + limitador medidos no arquivo final (o AAC pode passar do teto) e corrigidos; só a última versão fica no comandos.sh
            for v in range(5):
                if v: of.linhas.pop()
                of.ff(*fim(f"volume={g:.2f}dB,alimiter=limit={teto:.3f}:attack=3:release=60:level=disabled:latency=1")); m2, pk = volume(sai / "FINAL.mp4")
                if abs(m2 - alvo) < .5 and pk <= -1.1: break
                if pk > -1.1: teto *= 10 ** ((-1.4 - pk) / 20)
                g = min(30, g + alvo - m2)
        of.fechar()
        lim = json.loads(json.dumps(T)); [c.pop(k, None) for c in lim["clipes"] + lim.get("broll", []) for k in ("_audio", "_px")]; lim.update(formato=fm, duracao=round(total, 3), cortes=[round(t["q"] / fps, 4) for t in tp[1:]]); (sai / "timeline.json").write_text(json.dumps(lim, ensure_ascii=False, indent=1), encoding="utf-8")
        mud = [p for p, h in antes.items() if sha(p) != h]
        if mud: erro("um original mudou durante o render: " + ", ".join(mud))
        if rodar and not a.manter: shutil.rmtree(sai / "partes")
        print(f"{fm}: {total:.2f} s, {len(C)} clipes -> {sai / ('FINAL.mp4' if rodar else 'comandos.sh')}" + (f"; {len(antes)} originais intactos" if rodar else "; NÃO renderizado"))

# ---------------------------------------------------------------- conferência
def conferir(a):
    import numpy as np
    p = Path(a.video); i = sonda(p); ruim = 0; T = ler(a.timeline) if a.timeline else None
    def ok(c, t, aviso=False):
        nonlocal ruim
        ruim += (not c and not aviso); print(("OK    " if c else "AVISO " if aviso else "RUIM  ") + t)
    ok((i["w"], i["h"]) in FMT.values(), f"tamanho {i['w']}x{i['h']}"); ok(i["codec"] == "h264" and i["pix"] == "yuv420p", f"{i['codec']} {i['pix']}, {i['fps']} fps"); ok(i["audio"], "tem faixa de áudio")
    if i["audio"]:
        ok(abs(i["dur_v"] - i["dur_a"]) < .08, f"vídeo {i['dur_v']:.2f} s, áudio {i['dur_a']:.2f} s"); l, pk = volume(p); mudo = l < -60; baixo = -19 < l < -15 and pk > -4; ok(abs(l + 14) <= 1, f"volume {l} LUFS" + (" (mudo)" if mudo else " (som muito percussivo: o pico não deixa subir mais)" if baixo else ""), mudo or baixo); ok(pk <= -1, f"pico {pk} dBFS")
    lg = ff("-i", p, "-an", "-vf", "blackdetect=d=0.12:pix_th=0.08,freezedetect=n=-60dB:d=1.5", "-f", "null", "-"); pr = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", lg); fr = re.findall(r"freeze_start: ([\d.]+)", lg)
    ok(not pr, "sem tela preta" if not pr else f"tela preta em {pr}", True); ok(not fr, "sem imagem parada longa" if not fr else f"imagem parada desde {fr} (normal se for proposital)", True)
    y = np.frombuffer(ff("-v", "error", "-i", p, "-an", "-vf", "scale=36:64,format=gray", "-f", "rawvideo", "-", bruto=True), np.uint8).reshape(-1, 64 * 36).astype(float); m = y.mean(1); inv = 0; ult = m[0]; dr = 0; ev = []
    for k, x in enumerate(m):
        if abs(x - ult) > 25 and np.sign(x - ult) != dr: dr = np.sign(x - ult); ev.append(k); ult = x
        elif (x - ult) * dr > 0: ult = x
    f = round(i["fps"]); inv = max([sum(k <= e < k + f for e in ev) for k in ev] or [0]); ok(inv <= 6, f"clarões: até {inv} inversões de brilho por segundo (limite 6)")
    dif = float(np.abs(y[0] - y[-1]).mean()); print(f"INFO  emenda do loop: diferença {dif:.0f} de 255 entre o último e o primeiro quadro" + (" (emenda bem)" if dif < 12 else ""))
    if T:
        ok(abs(i["dur_v"] - T["duracao"]) < .05, f"duração pedida {T['duracao']} s, saiu {i['dur_v']:.2f} s"); n = round(T["duracao"] * T.get("fps", 30)); ok(abs(len(y) - n) <= 1, f"{len(y)} quadros de {n}")
        if T.get("batidas") and T.get("cortes"): e = max(min(abs(c - b) for b in T["batidas"]) for c in T["cortes"]) * 1000; ok(e <= 1000 / T.get("fps", 30), f"cortes na batida: erro máximo {e:.0f} ms")
        g = T.get("legendas")
        if g and T["formato"] == "9:16": ok(.12 <= g.get("y", .7) <= .78, f"legenda em y={g.get('y', .7)} (fora dos botões do app: 0.12 a 0.78)")
    ff("-v", "error", "-y", "-i", p, "-an", "-vf", f"fps={min(30, 30 / max(1, i['dur'])):.4f},scale=180:-2,tile=10x3", "-frames:v", 1, p.with_name("FOLHA.jpg")); print("veja:", p.with_name("FOLHA.jpg")); sys.exit(1 if ruim else 0)

def main():
    P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); S = P.add_subparsers(dest="c", required=True); S.add_parser("ferramentas")
    q = S.add_parser("analisar"); q.add_argument("video"); q.add_argument("--saida", required=True); q.add_argument("--sem-fala", action="store_true"); q.add_argument("--idioma", default="pt"); q.add_argument("--modelo", default="small"); q.add_argument("--baixar-modelo", action="store_true"); q.add_argument("--corte", type=float, default=12); q.add_argument("--silencio", type=float); q.add_argument("--rosto")
    q = S.add_parser("batidas"); q.add_argument("musica"); q.add_argument("--saida", required=True)
    q = S.add_parser("sugerir"); q.add_argument("modo", choices=["pausas", "melhores", "batidas"]); q.add_argument("analises", nargs="+"); q.add_argument("--saida", required=True); q.add_argument("--formato", default="9:16", choices=FMT); q.add_argument("--pausa", type=float, default=.35); q.add_argument("--folga", type=float, default=.08); q.add_argument("--punch", action="store_true"); q.add_argument("--duracao", type=float, default=30); q.add_argument("--batidas"); q.add_argument("--cada", type=int, default=1)
    q = S.add_parser("montar"); q.add_argument("timeline"); q.add_argument("--saida", required=True); q.add_argument("--formatos"); q.add_argument("--so-comandos", action="store_true"); q.add_argument("--manter", action="store_true"); q.add_argument("--crf", type=int, default=18)
    q = S.add_parser("conferir"); q.add_argument("video"); q.add_argument("--timeline")
    a = P.parse_args()
    if a.c == "ferramentas": print(json.dumps(ferramentas(), ensure_ascii=False, indent=1))
    elif a.c != "montar" and not (tem("ffmpeg") and tem("ffprobe")): erro("esta etapa precisa de ffmpeg e ffprobe no PATH")
    else: globals()[a.c](a)
if __name__ == "__main__": main()
