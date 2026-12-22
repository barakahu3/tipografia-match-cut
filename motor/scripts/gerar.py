"""Do roteiro (dados/<slug>.json) ao MP4 pronto. Tudo local e grátis.
Uso (na pasta do projeto):
  python -I scripts/gerar.py <slug> --quadros     só monta plano + som e tira 1 quadro por cena (rápido, para conferir)
  python -I scripts/gerar.py <slug> --story       o mesmo que o completo + STORY.mp4 de ~10 s
  python -I scripts/gerar.py <slug>               render completo + som em -14 LUFS + folhas de conferência
Saída: videos/<slug>/postar/ (VIDEO.mp4, CAPA.jpg, LEGENDA.txt) + videos/<slug>/FOLHA.jpg e RAJADA.jpg
"""
import json, re, shutil, subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image
RAIZ = Path(__file__).resolve().parent.parent
PUB = RAIZ / "public"
FPS, SR = 30, 44100
sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")


TEMAS = ("papel", "noite", "retro", "revista")
ENTRA = ("corte", "empurra", "sobe", "zoom", "varre", "iris", "gira")
CAMERA = ("fixa", "aproxima", "afasta", "mao", "soco")


def rodar(cmd, **k):
    r = subprocess.run(cmd, cwd=RAIZ, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace", **k)
    if r.returncode: sys.exit(f"ERRO em {cmd[0:3]}:\n{r.stdout[-1500:]}\n{r.stderr[-2500:]}")
    return r


def planejar(slug):
    bruto = (RAIZ / "dados" / f"{slug}.json").read_text(encoding="utf-8")
    if "<<" in bruto: sys.exit("ERRO: ainda há campos do modelo para preencher: " + ", ".join(sorted(set(re.findall(r"<<.*?>>", bruto)))))
    p = json.loads(bruto)
    for c in p["cenas"]:
        for l in c.get("linhas", []):
            if l.get("conta"): k = l["conta"]; l["t"] = k.get("pre", "") + f"{k['ate']:.{k.get('casas', 0)}f}".replace(".", ",") + k.get("pos", "")
    pf = json.loads((RAIZ / "dados" / "perfis.json").read_text(encoding="utf-8"))[p.get("perfil", "neutro")]
    p["slug"] = slug; p["nome"], p["logo"] = pf["nome"], pf["logo"]; p["_perfil"] = pf; p["cor"] = {"acento": pf["acento"], **p.get("cor", {})}; bpm = p.get("bpm", 120); batida = 60 * FPS / bpm; t = 0; avisos = []; usadas = []
    if p.get("tema", "papel") not in TEMAS: sys.exit(f"tema não existe; use {', '.join(TEMAS)}")
    for i, c in enumerate(p["cenas"]):
        if c.get("passos"): c["dur"] = sum(x["q"] for x in c["passos"])
        c["inicio"] = t; t += c["dur"]
        if abs(c["inicio"] / batida - round(c["inicio"] / batida)) > 1e-6: avisos.append(f"cena {i} ({c['tipo']}) começa fora da batida: quadro {c['inicio']}")
        if c["tipo"] == "video" and not (PUB / c["video"]).exists(): sys.exit(f"cena {i}: falta o clipe {c['video']}")
        for campo, op in (("entra", ENTRA), ("camera", CAMERA)):
            if c.get(campo, op[0]) not in op: sys.exit(f"cena {i}: {campo} '{c[campo]}' não existe; use {', '.join(op)}")
        if c.get("fundo") and not (PUB / f"texturas/{c['fundo']}.jpg").exists(): sys.exit(f"cena {i}: falta a textura {c['fundo']}")
        for x in c.get("passos", []) + [y for y in (c.get("a"), c.get("b"), c) if y and y.get("carta")]:
            for campo, arq in (("img", x.get("img")), ("carta", x.get("carta")), ("fundo", x.get("fundo") and f"texturas/{x['fundo']}.jpg")):
                if arq and not (PUB / arq).exists(): sys.exit(f"cena {i}: falta public/{arq}")
                if arq and campo == "img" and (arq, tuple(x.get("caixa") or ())) not in usadas: usadas.append((arq, tuple(x.get("caixa") or ())))
            if x.get("carta") and (x["carta"], "carta") not in usadas: usadas.append((x["carta"], "carta"))
            if x.get("img") and x.get("caixa"):  # a foto, depois de encaixada na âncora, cobre o quadro todo?
                (iw, ih), (bx, by, bw, bh) = Image.open(PUB / x["img"]).size, x["caixa"]; aw, ah = (620, 620) if c.get("ancora") == "circulo" else (560, 782)
                e = max(aw/(bw*iw), ah/(bh*ih)); x0, y0 = 540 - (bx+bw/2)*iw*e, 900 - (by+bh/2)*ih*e
                if x0 > 1 or y0 > 1 or x0 + iw*e < 1079 or y0 + ih*e < 1919: avisos.append(f"cena {i}: {x['img']} não cobre o quadro e deixa moldura vazia; use foto com mais fundo em volta")
                if e > 1.6: avisos.append(f"cena {i}: {x['img']} será ampliada {e:.1f}x e pode ficar borrada")
        q = [x["q"] for x in c.get("passos", [])]
        if c["tipo"] == "rajada" and min(q) < 2: avisos.append(f"cena {i}: variante com 1 quadro vira borrão")
    avisos += roteiro(p)
    for c in p["cenas"]:
        if c["tipo"] == "final" and pf["logo"]: c.setdefault("logo", pf["logo"])
    p["total"] = t; d = PUB / "videos" / slug; d.mkdir(parents=True, exist_ok=True); p["minis"] = []
    # miniaturas do mosaico: só o que já apareceu no próprio vídeo
    for n, (arq, cx) in enumerate(usadas):
        im = Image.open(PUB / arq).convert("RGBA"); W, H = im.size
        if cx == "carta":  # carta sobre papel, na mesma proporção dos outros quadros
            fd = Image.open(PUB / "texturas/papel.jpg").convert("RGBA").resize((300, 400)); k = im.resize((182, 254)); fd.paste(k, (59, 73), k); fd.convert("RGB").save(d / f"mini{n:02d}.jpg", quality=88); p["minis"].append(f"videos/{slug}/mini{n:02d}.jpg"); continue
        im = im.convert("RGB")
        if cx: # recorte em volta da parte escura
            x, y, w, h = cx; m = 0.35; im = im.crop((int(max(0, x - w*m)*W), int(max(0, y - h*m)*H), int(min(1, x + w*(1+m))*W), int(min(1, y + h*(1+m))*H)))
        else: im = im.crop((int(W*.07), int(H*.16), int(W*.93), int(H*.16 + W*.86*4/3)))
        im.resize((300, 400)).save(d / f"mini{n:02d}.jpg", quality=85); p["minis"].append(f"videos/{slug}/mini{n:02d}.jpg")
    p["som"] = f"videos/{slug}/som.wav"
    for a in avisos: print("AVISO:", a)
    return p


def roteiro(p):
    """regras aprendidas nos vídeos anteriores (GANCHOS.md, auditoria do IG, feedback do Orvalis)"""
    a, cs = [], p["cenas"]; txt = lambda c: " ".join([l["t"] for l in c.get("linhas", [])] + ([c["palavra"]] if c.get("palavra") else []) + [x["t"] for x in c.get("passos", []) if x.get("t")])
    dur = lambda c: sum(x["q"] for x in c["passos"]) if c.get("passos") else c["dur"]
    ini, t = "", 0
    for c in cs:
        if t < 90: ini += " " + txt(c)
        t += dur(c)
    if not cs[0].get("palavra") and cs[0]["tipo"] not in ("cinetica", "ranking") and (not cs[0].get("linhas") or cs[0]["linhas"][0].get("em", 0) > 0): a.append("quadro 0 sem texto: o gancho tem que estar na tela já no início")
    if not any(ch.isdigit() for ch in ini): a.append("gancho sem número, valor ou data nos 3 primeiros segundos (regra 1 do GANCHOS.md)")
    if not any("?" in txt(c) for c in cs[-3:]): a.append("não há pergunta no fim: sem ela o vídeo não puxa comentário")
    if not (cs[-1]["tipo"] == "final" and cs[-1].get("seguir") is not None): a.append("o final não pede pra seguir")
    if len({c["entra"] for c in cs if c.get("entra")}) > 3: a.append("mais de 3 tipos de transição no mesmo vídeo vira bagunça: escolha 1 principal e 1 de destaque")
    if not 11*FPS <= t <= 22*FPS: a.append(f"duração de {t/FPS:.0f} s: o alvo é 12 a 20 s")
    for i, c in enumerate(cs):
        n = len(txt(c).split()); fim = max([l.get("em", 0) + (len(l["t"])*l["digita"] if l.get("digita") else l["conta"].get("dur", 24) if l.get("conta") else 0) for l in c.get("linhas", [])] + [0])
        if c["tipo"] == "cinetica":
            if any(x["q"] < 6 * len(x["t"].split()) for x in c["passos"]): a.append(f"cena {i}: palavra rápida demais (mínimo 6 quadros por palavra)")
            continue
        if n > 9: a.append(f"cena {i}: {n} palavras é texto demais numa tela (um bloco por vez)")
        if n >= 4 and dur(c) < 36: a.append(f"cena {i}: {n} palavras em {dur(c)/FPS:.1f} s, não dá pra ler")
        if c.get("linhas") and fim and dur(c) - fim < 18: a.append(f"cena {i}: a última linha fica menos de 0,6 s na tela")
        if c["tipo"] in ("cartas", "esteira", "ranking") and any(not x.get("rotulo") for x in c["passos"]): a.append(f"cena {i}: carta sem rótulo (coleção e número); mostrar sem comentar aumenta o risco de claim")
    po = p.get("post", {})
    if any(y.get("carta") for c in cs for y in [c, c.get("a") or {}, c.get("b") or {}] + c.get("passos", [])) and "©" not in po.get("creditos", ""): a.append("tem carta real: ponha o crédito © Nintendo / Creatures / GAME FREAK em post.creditos")
    for k in ("capa", "legenda", "pergunta"):
        if not po.get(k): a.append(f"falta post.{k}")
    if len(po.get("capa", "").split()) > 6: a.append("post.capa: use até 6 palavras (ideal 3)")
    return a


def postar(p, out, props, npx):
    """pasta postar/ igual à das outras séries: VIDEO.mp4, CAPA.jpg, LEGENDA.txt"""
    po, pf = p.get("post", {}), p["_perfil"]
    rodar([npx, "remotion", "still", "Capa", str(out / "CAPA.jpg"), f"--props={props}", "--image-format=jpeg", "--jpeg-quality=92", "--log=error"])
    partes = [po.get("legenda", ""), po.get("pergunta", ""), pf["seguir"], po.get("hashtags") or pf["hashtags"], po.get("creditos", "")]
    (out / "LEGENDA.txt").write_text("\n\n".join(x for x in partes if x) + "\n", encoding="utf-8")


def som(p):
    """trilha e efeitos sintetizados na mesma grade dos cortes"""
    N = int(p["total"] / FPS * SR); bpm = p.get("bpm", 120); rng = np.random.default_rng(5)
    mus, fx = np.zeros(N + SR * 3), np.zeros(N + SR * 3)
    T = lambda s: np.arange(int(s * SR)) / SR
    def por(b, q, s, g=1.0): i = int(q / FPS * SR); b[i:i+len(s)] += s[:max(0, len(b) - i)] * g
    def tique(f=2600, s=.045): t = T(s); return (np.sin(2*np.pi*f*t)*.35 + rng.standard_normal(len(t))*.65) * np.exp(-t*140)
    def tecla(): t = T(.09); return rng.standard_normal(len(t))*np.exp(-t*90)*.5 + np.sin(2*np.pi*190*t)*np.exp(-t*60)*.8
    def impacto(): t = T(.7); return np.sin(2*np.pi*np.cumsum(38 + 85*np.exp(-t*22))/SR)*np.exp(-t*6.5)
    def risco(): t = T(.4); x = np.diff(rng.standard_normal(len(t)+1)); return x*np.sin(np.pi*t/.4)**2*.22
    def subida(s):
        t = T(s); u = t/s; x = np.diff(rng.standard_normal(len(t)+1)); return x*u**2.4*.42 + np.sin(2*np.pi*np.cumsum(110+640*u**2)/SR)*u**2*.18
    def nota(m, s, d): t = T(s); f = 440*2**((m-69)/12); return sum(np.sin(2*np.pi*f*k*t)/k**2 for k in (1, 2, 3))*np.minimum(t/.02, 1)*np.exp(-t/d)
    def vupt():
        t = T(.34); u = t/.34; x = np.convolve(rng.standard_normal(len(t)), np.ones(5)/5, "same"); return x*np.sin(np.pi*u**.6)**2*1.1
    mudo = []
    for c in p["cenas"]:
        i, tp = c["inicio"], c["tipo"]
        if tp != "limpo" or not c.get("silencio"): por(fx, i, impacto(), .55)
        if c.get("entra", "corte") != "corte": por(fx, max(0, i - 2), vupt(), .8)
        if tp == "dividida": por(fx, i + 9, impacto(), .8)
        if tp == "video": por(fx, i, vupt(), .5); por(fx, max(0, i + c["dur"] - 27), subida(27/FPS), .45)
        if tp == "mergulho": por(fx, i + int(c["dur"]*.3), vupt(), .7)
        a = i
        for k, x in enumerate(c.get("passos", [])):
            por(fx, a, tique(2100 + 260*(k % 5)) if tp == "rajada" else tecla(), .42 if tp == "rajada" else .55); a += x["q"]
        if tp == "mosaico":
            por(fx, i, subida(c["dur"]/FPS), 1.0)
            for k in range(0, c["dur"], 2): por(fx, i+k, tique(1500 + 40*k, .03), .16 + .2*k/c["dur"])
        for l in c.get("linhas", []):
            if l.get("digita"):
                for k, ch in enumerate(l["t"]): ch != " " and por(fx, i + l.get("em", 0) + k*l["digita"], tecla(), .5)
            elif l.get("conta"):
                for k in range(0, l["conta"].get("dur", 24), 2): por(fx, i + l.get("em", 0) + k, tique(1700 + 45*k, .03), .3)
            elif l.get("em"): por(fx, i + l["em"], tecla(), .7)
        if c.get("risco") is not None: por(fx, i + c["risco"], risco(), .8)
        if c.get("seguir") is not None: por(fx, i + c["seguir"], tecla(), .7); por(fx, i + c["seguir"] + 16, nota(81, .8, .25), .22)
        if c.get("silencio"): mudo.append((i, i + c["dur"]))
        if tp == "final":
            for k, m in enumerate((57, 64, 69, 73)): por(fx, i + k*2, nota(m, 2.6, .9), .16)
    beat = 60/bpm; ac = [57, 53, 48, 55]; b = 0
    while b*beat < N/SR:
        q = b*beat*FPS; m = ac[(b//4) % 4]; por(mus, q, nota(m-24, beat, .22), .55)
        for h in (0, .5): por(mus, q + h*beat*FPS, tique(6500, .03), .07)
        if b % 4 == 0:
            for s in (0, 7, 12): por(mus, q, nota(m+s, beat*4, 1.4), .06)
        b += 1
    env = np.ones(len(mus))
    for a, z in mudo: env[int(a/FPS*SR):int(z/FPS*SR)] = 0   # corte seco: o silêncio é o efeito
    for a, z in mudo: k = int(a/FPS*SR); fx[k:k+int(SR*.35)] *= np.linspace(.25, 0, int(SR*.35)) if len(fx[k:]) > SR else 1
    for c in p["cenas"]:  # devolve os toques das linhas dentro do silêncio (se caírem no trecho abafado)
        if c.get("silencio"):
            for l in c["linhas"]:
                if 0 < l.get("em", 0) < .35*FPS: por(fx, c["inicio"] + l["em"], tecla(), .7)
    x = (mus*env*.8 + fx)[:N]; f = int(SR*.4); x[-f:] *= np.linspace(1, 0, f); x = np.tanh(x*1.1); x /= np.abs(x).max()*1.15
    with wave.open(str(PUB / p["som"]), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype(np.int16).tobytes())


def medir(arq):
    e = rodar(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(arq), "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
    g = lambda k: float([l for l in e.splitlines() if l.strip().startswith(k)][-1].split()[1]); return g("I:"), g("Peak:")


def main():
    slug = sys.argv[1]; p = planejar(slug); som(p); d = PUB / "videos" / slug; props = d / "plano.json"
    props.write_text(json.dumps({"plano": p}, ensure_ascii=False), encoding="utf-8"); print(f"{p['total']} quadros = {p['total']/FPS:.1f} s, {len(p['cenas'])} cenas")
    if "--quadros" in sys.argv: print(rodar(["node", "scripts/quadros.mjs", slug]).stdout); return
    out = RAIZ / "videos" / slug / "postar"; conf = out.parent; out.mkdir(parents=True, exist_ok=True); bruto = RAIZ / "out" / f"{slug}_bruto.mp4"
    npx = shutil.which("npx.cmd") or "npx"
    rodar([npx, "remotion", "render", "Filme", str(bruto), f"--props={props}", "--concurrency=2", "--crf=17", "--log=error"])
    i, _ = medir(bruto); v = out / "VIDEO.mp4"
    rodar(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(bruto), "-c:v", "copy", "-af", f"volume={-14-i:.2f}dB,aresample=192000,alimiter=limit=0.66:level=disabled:attack=2:release=60,aresample=48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(v)])
    print("som: %.1f LUFS, pico %.1f dBFS" % medir(v))
    n = -(-p["total"] // 8); rodar(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(v), "-vf", f"select='not(mod(n\\,8))',scale=150:-1,tile=10x{-(-n//10)}", "-fps_mode", "vfr", "-frames:v", "1", str(conf / "FOLHA.jpg")])
    r = next((c for c in p["cenas"] if c["tipo"] == "rajada"), None)
    if r: rodar(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(v), "-vf", f"select='between(n\\,{r['inicio']}\\,{r['inicio']+r['dur']-1})',scale=150:-1,tile=12x{-(-r['dur']//12)}", "-fps_mode", "vfr", "-frames:v", "1", str(conf / "RAJADA.jpg")])
    postar(p, out, props, npx)
    if "--story" in sys.argv:
        sb = RAIZ / "out" / f"{slug}_story.mp4"; rodar([npx, "remotion", "render", "Story", str(sb), f"--props={props}", "--concurrency=2", "--crf=18", "--log=error"])
        rodar(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(sb), "-c:v", "copy", "-af", f"volume={-14-i:.2f}dB,alimiter=limit=0.66:level=disabled,aresample=48000", "-c:a", "aac", "-b:a", "192k", str(out / "STORY.mp4")]); print("story ok")
    print(v.parent)


main()
