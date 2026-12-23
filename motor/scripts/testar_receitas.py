"""Executa as receitas FFmpeg escritas no SKILL.md e mede o resultado de cada uma. Uso: python -I scripts/testar_receitas.py [SKILL.md]"""
import json, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
sys.stdout.reconfigure(encoding="utf-8"); M = Path(__file__).resolve().parent.parent
sk = Path(sys.argv[1]) if len(sys.argv) > 1 else next(p for p in (M.parent.parent / ".claude/skills/tipografia-match-cut/SKILL.md", M.parent / "SKILL.md") if p.exists())
R = {a: b for a, b in re.findall(r"\*\*(R\d+[ab]?)\..*?```bash\n(.*?)```", sk.read_text(encoding="utf-8"), re.S)}
bash = next((b for b in (r"C:\Program Files\Git\bin\bash.exe", shutil.which("bash")) if b and Path(b).exists()), None) or sys.exit("sem bash")
D = Path(tempfile.mkdtemp(prefix="receitas_")); ff = lambda *a: subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *map(str, a)], cwd=D, check=True)
def pr(f): j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", f], cwd=D, capture_output=True, text=True).stdout); return next((s for s in j["streams"] if s["codec_type"] == "video"), {}), next((s for s in j["streams"] if s["codec_type"] == "audio"), {}), float(j["format"]["duration"])
def lufs(f): e = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", f, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], cwd=D, capture_output=True, text=True).stderr; g = lambda k: float(re.findall(rf"^\s+{k}:\s+(-?[\d.]+)", e, re.M)[-1]); return g("I"), g("Peak")
def quadro(f, t): return np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(t), "-i", f, "-frames:v", "1", "-pix_fmt", "gray", "-f", "rawvideo", "-"], cwd=D, capture_output=True).stdout, np.uint8).reshape(1920, 1080).astype(int)
def pcm(f): return np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-ac", "1", "-ar", "48000", "-f", "s16le", "-"], cwd=D, capture_output=True).stdout, np.int16) / 32768
# material de teste: vídeo vertical, vídeo deitado, voz intermitente e música
ff("-f", "lavfi", "-i", "color=0x303848:s=1080x1920:r=30:d=4,drawbox=x=440:y=860:w=200:h=200:color=white:t=fill", "-f", "lavfi", "-i", "anoisesrc=d=4:c=pink:a=0.05", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-ac", "2", "-shortest", "vert.mp4")
ff("-f", "lavfi", "-i", "testsrc2=s=1280x720:r=25:d=3", "-f", "lavfi", "-i", "sine=f=300:d=3", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "deit.mp4")
ff("-f", "lavfi", "-i", "anoisesrc=d=8:c=pink:a=0.5,volume='if(between(t,2,6),1,0)':eval=frame", "-ar", "48000", "voz.wav"); ff("-f", "lavfi", "-i", "sine=f=9000:d=8,volume=2", "-ar", "48000", "musica.wav")
(D / "legendas.srt").write_text("1\n00:00:01,000 --> 00:00:03,000\ncafé COADO\n\n", encoding="utf-8")
for n in ("clipe1.mp4", "clipe2.mp4"): shutil.copy(D / "vert.mp4", D / n)
VINTE = "MELHOR CAFE DO MUNDO"; assert len(VINTE) == 20  # pior caso da Fase 6: 20 caracteres em caixa alta, com espaços (senão não teria onde quebrar) e sem acento (que aumenta a altura)
(D / "vinte.srt").write_text(f"1\n00:00:01,000 --> 00:00:03,000\n{VINTE}\n\n", encoding="utf-8")
def rodar(k, entrada="vert.mp4", troca=(), log=False):
    c = R[k].replace("entrada.mp4", entrada)
    for a, b in troca: assert a in c, f"receita sem {a}"; c = c.replace(a, b)
    sh = D / f"{k}_{abs(hash(c))}.sh"; sh.write_text(c, encoding="utf-8", newline="\n")  # por arquivo: em "bash -c" o Windows come as barras
    r = subprocess.run([bash, "-e", sh.name], cwd=D, capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL, env={**os.environ, "MOTOR": M.as_posix()}); assert r.returncode == 0, (r.stderr or r.stdout)[-300:]; return r.stderr if log else r.stdout
def ok(c, t): assert c, t; return t
def r1(): rodar("R1", "deit.mp4"); v, a, d = pr("r1.mp4"); return ok((v["width"], v["height"], v["r_frame_rate"], a["sample_rate"]) == (1080, 1920, "30/1", "48000"), f"{v['width']}x{v['height']} {v['r_frame_rate']}")
def r2a(): rodar("R2a"); i, p = lufs("r2a.mp4"); return ok(abs(i + 14) <= 1.5 and p <= -1, f"{i} LUFS, pico {p}")
def r2b(): rodar("R2b"); i, p = lufs("r2b.mp4"); return ok(abs(i + 14) <= .6 and p <= -1, f"{i} LUFS, pico {p}")
def r3():
    fonte = re.findall(r"fontselect: \(Montserrat[^)]*\) -> ([^,\s]+)", rodar("R3", log=True)); assert fonte and set(fonte) == {"Montserrat-Bold"}, f"fonte aplicada: {fonte or 'desconhecida'}, esperada Montserrat-Bold"
    rodar("R3", troca=[("FontName=Montserrat", "FontName=Arial"), ("r3.mp4", "r3_arial.mp4")]); larg = lambda f: np.ptp(np.nonzero(abs(quadro(f, 2) - quadro("vert.mp4", 2)) > 60)[1]); a, b = larg("r3.mp4"), larg("r3_arial.mp4"); assert abs(a - b) > .05 * b, f"mesma largura que Arial: {a} e {b} px"
    d = quadro("r3.mp4", 2) - quadro("vert.mp4", 2); y, x = np.nonzero(abs(d) > 60); y0, y1 = y.min(), y.max(); fora = (abs(quadro("r3.mp4", .5) - quadro("vert.mp4", .5)) > 60).sum(); return ok(1250 <= (y0 + y1) / 2 <= 1350 and 35 <= y1 - y0 <= 90 and x.max() <= 918 and fora == 0, f"{fonte[0]} ({a} px; Arial daria {b}), texto em y {y0}-{y1}, x {x.min()}-{x.max()}, some fora do tempo: {fora == 0}")
# Teto seguro: 92 (acima quebra em 2 linhas para bloco de 20 chars CAIXA ALTA)
def r3_20(tam=None, quebra=False):
    atual = re.search(r"FontSize=\d+", R["R3"]).group(); saida = f"r3_20_{tam or 'atual'}.mp4"
    fonte = set(re.findall(r"fontselect: \(Montserrat[^)]*\) -> ([^,\s]+)", rodar("R3", troca=[("legendas.srt", "vinte.srt"), ("r3.mp4", saida), (atual, f"FontSize={tam}" if tam else atual)], log=True))); assert fonte == {"Montserrat-Bold"}, f"fonte aplicada: {fonte or 'desconhecida'}"
    tinta = lambda s: abs(quadro(saida, s) - quadro("vert.mp4", s)) > 60; m = tinta(2); y, x = np.nonzero(m); assert len(y), "legenda não apareceu"
    cheia = m.any(1).astype(int); linhas = int((np.diff(np.r_[0, cheia]) == 1).sum()); x0, x1, y0, y1 = x.min(), x.max(), y.min(), y.max(); med = f"{linhas} linha(s), {y1 - y0} px de altura, x {x0}-{x1}, y {y0}-{y1}"
    if quebra: return ok(linhas == 2, ("quebra detectada, como esperado: " if linhas == 2 else "devia quebrar em 2 linhas: ") + med)
    assert linhas == 1, "quebrou: " + med; assert 35 <= y1 - y0 <= 45, "altura fora de 35-45: " + med; assert x0 >= 90 and x1 <= 918 and y0 >= 192 and y1 <= 1440, "fora da safe zone: " + med
    assert not tinta(.5).any() and not tinta(3.5).any(), "aparece fora do tempo"; return med
def r3_20_92(): return r3_20(92)
def r3_20_94_quebra(): return r3_20(94, quebra=True)
def r4(): rodar("R4"); return ok(abs(pr("r4.mp4")[2] - 8) < .2, f"{pr('r4.mp4')[2]:.2f} s de 2 clipes de 4 s")
def r5():
    rodar("R5"); s = pcm("r5.wav"); f = lambda a, b: np.abs(np.fft.rfft(s[int(a*48000):int(b*48000)] * np.hanning(int(b*48000) - int(a*48000)))); g = lambda a: 20*np.log10(f(a, a + 1)[8998:9003].max()); q = g(.5) - g(4); return ok(9 <= q <= 16, f"música cai {q:.1f} dB com a voz")
def r6():
    fala = next((p for p in M.glob("videos/exemplo-edicao/VIDEO.mp4")), None)
    if not fala: return "áudio ok; transcrição NÃO testada (sem vídeo com fala)" if subprocess.run([bash, "-e", "-c", R["R6"].split("\n")[0].replace("entrada.mp4", "vert.mp4")], cwd=D, capture_output=True).returncode == 0 else 1/0
    ff("-t", "10", "-i", fala, "-c", "copy", "fala.mp4"); o = rodar("R6", "fala.mp4"); a = pr("audio.wav")[1]; b = (D / "audio.srt").read_text(encoding="utf-8").strip().split("\n\n"); return ok(a["sample_rate"] == "16000" and a["channels"] == 1 and len(b) > 3 and max(len(x.split("\n")[2].split()) for x in b) <= 3, o.split("\n")[0])
def r7(): rodar("R7"); v = pr_img(); return ok(v == (1080, 1920), f"{v}")
def pr_img(): j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", "r7.jpg"], cwd=D, capture_output=True, text=True).stdout)["streams"][0]; return j["width"], j["height"]
def r8(): rodar("R8"); w = [(quadro("r8.mp4", t)[960] > 150).sum() for t in (.5, 1.5, 3)]; return ok(abs(w[1] / w[0] - 1.12) < .02 and abs(w[2] - w[0]) <= 2, f"quadrado de {w[0]} para {w[1]} px e volta a {w[2]}")
def r9(): o = rodar("R9"); return ok("ffmpeg ok" in o, " / ".join(o.strip().split("\n")[1:]))
def r10(): rodar("R10"); v, a, d = pr("r10.mp4"); return ok((v["profile"], v["pix_fmt"], v["r_frame_rate"], v["color_space"]) == ("High", "yuv420p", "30/1", "bt709"), f"{v['profile']} {v['pix_fmt']} {v['color_space']}")
def r11(): o = rodar("R11"); return ok("width=1080" in o and "I:" in o and "Peak:" in o, "medidas impressas")
T = [r1, r2a, r2b, r3, r3_20, r3_20_92, r3_20_94_quebra, r4, r5, r6, r7, r8, r9, r10, r11]; ruim = 0
def um(t):
    try: return True, t()
    except Exception as e: return False, f"{type(e).__name__}: {e}"
with ThreadPoolExecutor(3) as ex:
    for t, (c, m) in zip(T, ex.map(um, T)): ruim += not c; print("OK   " if c else "RUIM ", "R" + t.__name__[1:], m)
print(f"{len(T) - ruim}/{len(T)} receitas passaram"); shutil.rmtree(D, ignore_errors=True); sys.exit(ruim > 0)
