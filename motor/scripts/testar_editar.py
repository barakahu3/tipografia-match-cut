"""Testes do editar.py com mídia sintética (cenas, batidas e silêncios conhecidos): python -I scripts/testar_editar.py [pasta]"""
import json, re, shutil, subprocess, sys, tempfile, wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
sys.stdout.reconfigure(encoding="utf-8"); ED = Path(__file__).with_name("editar.py"); D = Path(sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp(prefix="editar_")).resolve(); D.mkdir(parents=True, exist_ok=True); SR = 48000
def ed(*a, falha=False):
    r = subprocess.run([sys.executable, "-I", str(ED), *map(str, a)], capture_output=True, text=True, encoding="utf-8"); s = r.stdout + r.stderr
    if (r.returncode != 0) != falha: raise AssertionError(f"{a[0]} saiu com {r.returncode}: {s[-1200:]}")
    return s
def ff(*a): return subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", *map(str, a)], capture_output=True, check=True)
def wav(p, x): 
    with wave.open(str(p), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32000).astype(np.int16).tobytes())
def quadro(v, t, w=108, h=192): return np.frombuffer(ff("-v", "error", "-ss", t, "-i", v, "-frames:v", 1, "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-").stdout, np.uint8).reshape(h, w, 3).astype(int)
def sonda(v): return json.loads(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-show_streams", "-of", "json", str(v)], capture_output=True).stdout)["streams"]
def tl(n, **k): p = D / f"{n}.json"; p.write_text(json.dumps({"direitos": "teste sintético", "fps": 30, **k}, ensure_ascii=False), encoding="utf-8"); return p
def cortes(v):
    q = np.frombuffer(ff("-v", "error", "-i", v, "-an", "-vf", "scale=8:8:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-").stdout, np.uint8).reshape(-1, 192).astype(int); return [(k + 1) / 30 for k in np.flatnonzero(np.abs(np.diff(q, axis=0)).mean(1) > 12)]
BASH = next((b for b in (r"C:\Program Files\Git\bin\bash.exe", shutil.which("bash")) if b and Path(b).exists() and "system32" not in b.lower() and "windowsapps" not in b.lower()), None)  # no Windows, o bash do WSL não serve
V, M, F = D / "base.mp4", D / "musica.wav", D / "foto.png"
def midia():
    t = np.arange(12 * SR) / SR; voz = np.sin(2 * np.pi * 220 * t) * (.5 + .5 * np.sin(2 * np.pi * 4 * t)) * .4 * ((t % 2.5) < 1.5); wav(D / "voz.wav", voz)  # som 1,5 s / silêncio 1 s
    x = np.zeros(12 * SR); rng = np.random.default_rng(1)
    for k in range(24): a = int((.2 + k * .48) * SR); n = min(6000, len(x) - a); u = np.arange(n) / SR; x[a:a + n] += (np.sin(2 * np.pi * 70 * u) * .7 + rng.standard_normal(n) * .2) * np.exp(-u * 30)
    wav(M, x)  # 125 BPM, primeira batida em 0,2 s
    cor = ["0x203050", "0x803020", "0x206030", "0x909090"]; ent = []; fi = ""
    for k, c in enumerate(cor): ent += ["-f", "lavfi", "-i", f"color={c}:s=1280x720:r=30:d=3", "-f", "lavfi", "-i", "color=white:s=120x120:r=30:d=3"]; fi += f"[{2 * k}:v][{2 * k + 1}:v]overlay=x='960+20*sin(t*6)':y=300[o{k}];"
    ff("-y", *ent, "-i", D / "voz.wav", "-filter_complex", fi + "".join(f"[o{k}]" for k in range(4)) + "concat=n=4[v]", "-map", "[v]", "-map", "8:a", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", V)
    ff("-y", "-f", "lavfi", "-i", "testsrc2=s=1200x900", "-frames:v", 1, F)
def t_analise():
    a = json.loads((D / "an/analise.json").read_text(encoding="utf-8")); c = [x["ini"] for x in a["cenas"]]; assert len(c) == 4 and max(abs(x - y) for x, y in zip(c, [0, 3, 6, 9])) < .05, c
    s = a["silencios"]; assert len(s) == 5 and abs(s[0][0] - 1.5) < .12 and abs(s[0][1] - 2.5) < .12, s; assert all(abs(x["foco"][0] - .797) < .06 for x in a["cenas"]), a["cenas"]; assert a["fala"] is None; return "4 cenas, 5 silêncios, foco no objeto, fala não inventada"
def t_batidas():
    b = json.loads((D / "bat.json").read_text(encoding="utf-8")); e = [min(abs(x - (.2 + k * .48)) for k in range(24)) for x in b["batidas"] if x < 11.3]; assert abs(b["bpm"] - 125) < 2 and np.median(e) < .025 and max(e) < .05, (b["bpm"], max(e)); return f"{b['bpm']} BPM (real 125), erro mediano {np.median(e) * 1000:.0f} ms"
def t_pausas():
    ed("sugerir", "pausas", D / "an/analise.json", "--saida", D / "p.json", "--punch"); T = json.loads((D / "p.json").read_text(encoding="utf-8")); assert T["direitos"] == ""; assert "direitos" in ed("montar", D / "p.json", "--saida", D / "p", falha=True)
    T["direitos"] = "teste"; (D / "p.json").write_text(json.dumps(T), encoding="utf-8"); ed("montar", D / "p.json", "--saida", D / "p"); s = ed("conferir", D / "p/9x16/FINAL.mp4", "--timeline", D / "p/9x16/timeline.json"); d = float(sonda(D / "p/9x16/FINAL.mp4")[0]["duration"]); assert 7.4 < d < 8.6, d
    q = quadro(D / "p/9x16/FINAL.mp4", .5); xs = np.where(q.min(2) > 200)[1]; assert 35 < xs.mean() < 73, xs.mean(); return f"12,0 s -> {d:.1f} s; objeto a x=0,80 ficou no centro do 9:16"
def t_ritmo():
    ed("sugerir", "batidas", D / "an/analise.json", "--batidas", D / "bat.json", "--saida", D / "r.json", "--duracao", 6); T = json.loads((D / "r.json").read_text(encoding="utf-8")); T["direitos"] = "teste"; (D / "r.json").write_text(json.dumps(T), encoding="utf-8")
    assert "licenca" in ed("montar", D / "r.json", "--saida", D / "r", falha=True); T["musica"]["licenca"] = "sintetizada no teste"; (D / "r.json").write_text(json.dumps(T), encoding="utf-8"); ed("montar", D / "r.json", "--saida", D / "r"); s = ed("conferir", D / "r/9x16/FINAL.mp4", "--timeline", D / "r/9x16/timeline.json"); assert "OK    cortes na batida" in s, s
    c = cortes(D / "r/9x16/FINAL.mp4"); b = [k * .48 for k in range(24)]; e = [min(abs(x - y) for y in b) for x in c]; assert len(c) >= 8 and max(e) < .05, (c, e); return f"{len(c)} cortes medidos no vídeo pronto, erro máximo {max(e) * 1000:.0f} ms"
def t_velocidade():
    T = tl("v", clipes=[{"arquivo": str(V), "ini": 0, "fim": 3, "velocidade": [[0, 2], [.5, .4], [1, 2]], "suave": True}, {"arquivo": str(V), "ini": 3, "fim": 5, "congela": {"em": 1, "dur": 1.5}, "zoom": "soco"}, {"arquivo": str(V), "ini": 6, "fim": 8, "velocidade": 2}]); ed("montar", T, "--saida", D / "v"); O = json.loads((D / "v/9x16/timeline.json").read_text(encoding="utf-8")); c = O["cortes"]; assert abs(c[1] - c[0] - 3.5) < .04 and abs(O["duracao"] - c[1] - 1) < .04, O["cortes"]
    ed("conferir", D / "v/9x16/FINAL.mp4", "--timeline", D / "v/9x16/timeline.json"); a, b = (quadro(D / "v/9x16/FINAL.mp4", c[0] + z) for z in (1.6, 2.3)); assert abs(a - b).mean() < 1.5; return f"curva 2x-0,4x-2x, congelado 1,5 s e 2x: {O['duracao']} s, bate com o cálculo"
def t_estilos():
    p = str(V); T = tl("e", cor="cinema", barras=1.2, clipes=[{"tipo": "dividida", "lados": [{"arquivo": p, "ini": 0, "fim": 2}, {"arquivo": p, "ini": 3, "fim": 5}]}, {"tipo": "imagem", "arquivo": str(F), "dur": 1.5, "zoom": [1, 1.15], "entra": {"tipo": "dissolver", "dur": .4}}, {"arquivo": p, "ini": 6, "fim": 8, "enquadre": "borrado", "entra": {"tipo": "empurra", "dur": .3}}, {"arquivo": p, "ini": 9, "fim": 11, "trilha": [[0, .5, .5], [1, .8, .5]]}],
        broll=[{"arquivo": str(F), "tipo": "imagem", "em": 5.6, "dur": .8}], textos=[{"t": "ANTES", "ini": 0, "fim": 1.5, "y": .1, "caixa": True}], musica={"arquivo": str(M), "licenca": "teste", "volume": .3}); ed("montar", T, "--saida", D / "e"); O = json.loads((D / "e/9x16/timeline.json").read_text(encoding="utf-8")); assert abs(O["duracao"] - 6.8) < .04, O["duracao"]
    ed("conferir", D / "e/9x16/FINAL.mp4", "--timeline", D / "e/9x16/timeline.json"); q = quadro(D / "e/9x16/FINAL.mp4", .8); assert abs(q[70, 5] - q[120, 5]).sum() > 60 and q[2].max() < 25; assert abs(quadro(D / "e/9x16/FINAL.mp4", 6).astype(int) - quadro(D / "e/9x16/FINAL.mp4", 6.6)).mean() > 25; return "tela dividida, foto, dissolver, empurra, fundo borrado, seguir assunto, b-roll, barras, texto, cor e música"
def t_legendas():
    a = json.loads((D / "an/analise.json").read_text(encoding="utf-8")); a["fala"] = [{"p": w, "ini": .1 + k * .4, "fim": .42 + k * .4, "conf": .9} for k, w in enumerate("Olá, isso é só uma demonstração de edição não automática".split())]; (D / "falsa.json").write_text(json.dumps(a), encoding="utf-8")
    T = tl("l", analises={str(V.resolve()): str(D / "falsa.json")}, legendas={"y": .7}, clipes=[{"arquivo": str(V), "ini": 1.2, "fim": 3}, {"arquivo": str(V), "ini": 0, "fim": 1.2, "velocidade": 1.5}]); ed("montar", T, "--saida", D / "l"); s = (D / "l/9x16/legendas.srt").read_text(encoding="utf-8"); assert "demonstração" in s and s.index("demonstração") < s.index("Olá"), s
    q = quadro(D / "l/9x16/FINAL.mp4", .35)[120:150]; assert ((q[..., 0] > 200) & (q[..., 1] > 160) & (q[..., 2] < 110)).sum() > 6; return "acentos, destaque amarelo na palavra e tempo refeito após reordenar e acelerar"
def t_formatos():
    T = tl("f", clipes=[{"arquivo": str(V), "ini": 0, "fim": 1.5}]); ed("montar", T, "--saida", D / "f", "--formatos", "9:16,16:9,4:5,1:1"); r = {n: (s["width"], s["height"]) for n in ("9x16", "16x9", "4x5", "1x1") for s in sonda(D / f"f/{n}/FINAL.mp4")[:1]}; assert r == {"9x16": (1080, 1920), "16x9": (1920, 1080), "4x5": (1080, 1350), "1x1": (1080, 1080)}, r; return "9:16, 16:9, 4:5 e 1:1"
def t_comandos():
    T = tl("c", clipes=[{"arquivo": str(V), "ini": 0, "fim": 1}, {"arquivo": str(V), "ini": 3, "fim": 4, "entra": {"tipo": "dissolver", "dur": .2}}]); s = ed("montar", T, "--saida", D / "c", "--so-comandos"); assert "NÃO renderizado" in s and not (D / "c/9x16/FINAL.mp4").exists()
    if not BASH: return "gerou timeline e comandos.sh (sem bash para rodar aqui)"
    r = subprocess.run([BASH, "comandos.sh"], cwd=D / "c/9x16", capture_output=True, text=True); assert r.returncode == 0, r.stderr[-800:]; n = int(sonda(D / "c/9x16/FINAL.mp4")[0]["nb_read_frames"]); assert n == 54, n; return "comandos.sh rodou sozinho e deu 54 quadros, o esperado"
def t_recusas():
    c = {"arquivo": str(V), "ini": 0, "fim": 1}
    for nome, k, pal in (("x1", {"clipes": [{**c, "fim": 99}]}, "original acaba"), ("x2", {"clipes": [{**c, "arquivo": "nada.mp4"}]}, "não encontrado"), ("x3", {"clipes": [{**c, "zoom": .5}]}, "zoom"), ("x4", {"clipes": []}, "não tem clipes")): assert pal in ed("montar", tl(nome, **k), "--saida", D / nome, falha=True), nome
    (D / "o/9x16").mkdir(parents=True, exist_ok=True); shutil.copy(V, D / "o/9x16/FINAL.mp4"); assert "contém um dos originais" in ed("montar", tl("x5", clipes=[{**c, "arquivo": str(D / "o/9x16/FINAL.mp4")}]), "--saida", D / "o", falha=True); return "tempo inválido, arquivo ausente, zoom inválido, timeline vazia e gravar por cima do original"
midia(); import hashlib; h0 = hashlib.sha256(V.read_bytes()).hexdigest()
with ThreadPoolExecutor(2) as ex: list(ex.map(lambda f: f(), [lambda: ed("analisar", V, "--saida", D / "an", "--sem-fala"), lambda: ed("batidas", M, "--saida", D / "bat.json")]))
ts = [t_analise, t_batidas, t_pausas, t_ritmo, t_velocidade, t_estilos, t_legendas, t_formatos, t_comandos, t_recusas]; falhas = 0
def um(t):
    try: return t.__name__[2:], True, t()
    except Exception as e: return t.__name__[2:], False, f"{type(e).__name__}: {e}"[:1500]
with ThreadPoolExecutor(4) as ex:
    for n, ok, m in ex.map(um, ts): falhas += not ok; print("PASSOU" if ok else "FALHOU", n, "-", m, flush=True)
ig = hashlib.sha256(V.read_bytes()).hexdigest() == h0; print("PASSOU" if ig else "FALHOU", "originais - arquivo de origem idêntico depois de tudo"); print("pasta:", D); sys.exit(bool(falhas or not ig))
