"""Mede no MP4 pronto o que o olho não garante. Uso: python -I scripts/conferir.py <slug>
1) palavra parada: centro do texto claro dentro da âncora, em cada troca de objeto (tolerância 2 px)
2) clarões: inversões grandes de brilho da tela por segundo (limite: 3 pares por segundo)
3) silêncio: queda do som na cena com "silencio"
4) trecho parado: mais de 1,5 s sem mudança relevante na tela (poeira e respiro de câmera não contam). É o que faz o vídeo parecer cru
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
RAIZ = Path(__file__).resolve().parent.parent; sys.stdout.reconfigure(encoding="utf-8")
slug = sys.argv[1]; p = json.loads((RAIZ / f"public/videos/{slug}/plano.json").read_text(encoding="utf-8"))["plano"]
v = RAIZ / "videos" / slug / "postar" / "VIDEO.mp4"; W, H = 540, 960
a = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(v), "-vf", f"scale={W}:{H}", "-pix_fmt", "gray", "-f", "rawvideo", "-"], capture_output=True).stdout, np.uint8).reshape(-1, H, W)
ruim = 0
def ok(c, t):
    global ruim; ruim += (not c); print(("OK    " if c else "RUIM  ") + t)
ok(len(a) == p["total"], f"quadros: {len(a)} de {p['total']}")
for i, c in enumerate(p["cenas"]):
    if c["tipo"] != "objetos" or c.get("entra") or c.get("camera") or p.get("formato") == "janela": continue
    ult = max([l.get("em", 0) for l in c["linhas"]] + [0]) + 6; f = c["inicio"]; xs = []
    for x in c["passos"]:
        q = f + x["q"] // 2; f += x["q"]
        if q - c["inicio"] < ult and ult > 6: continue
        m = a[q, 330:570, 150:390] > 205  # miolo da âncora
        if c.get("ancora") == "circulo": yy, xx = np.ogrid[-120:120, -120:120]; m = m & (yy**2 + xx**2 < 130**2) & (abs(yy) < 60)  # fora do círculo é fundo
        if m.sum() > 40: yy, xx = np.nonzero(m); xs.append((2*(xx.min()+xx.max())/2, 2*(yy.min()+yy.max())/2))
    if len(xs) > 1: d = np.ptp(np.array(xs), axis=0).max(); ok(d <= 2, f"cena {i} '{c['linhas'][0]['t']}': texto variou {d:.0f} px em {len(xs)} objetos")
l = (a[:, ::8, ::8].astype(float) / 255) ** 2.2; m = l.mean((1, 2)); inv = []; ref, d0 = m[0], 0
for q, y in enumerate(m):
    if abs(y - ref) >= .1 and min(y, ref) < .8:
        s = np.sign(y - ref)
        if s != d0: inv.append(q); d0 = s
        ref = y
    elif (y - ref) * d0 > 0: ref = y
pior = max([sum(1 for k in inv if q <= k < q + 30) for q in range(len(m))]); ok(pior <= 6, f"clarões: pior segundo tem {pior} inversões de brilho (limite 6 = 3 pares)")
B = a[:, :960, :540].reshape(len(a), 40, 24, 27, 20).mean((2, 4)).astype(np.float32); muda = np.array([0] * 6 + [(np.abs(B[q] - B[q - 6]) > 14).mean() for q in range(6, len(B))])
par, ini = [], None
for q in range(6, len(B) + 1):
    if q < len(B) and muda[q] < .02: ini = q - 6 if ini is None else ini
    elif ini is not None:
        if q - ini > 45: par.append(f"{ini/30:.1f}-{q/30:.1f} s")
        ini = None
ok(not par, "ritmo: nenhum trecho parado por mais de 1,5 s" if not par else "ritmo: tela quase parada em " + ", ".join(par))
s = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(v), "-ac", "1", "-ar", "48000", "-f", "s16le", "-"], capture_output=True).stdout, np.int16) / 32768
db = lambda q0, q1: 20*np.log10(np.sqrt((s[int(q0*1600):int(q1*1600)]**2).mean()) + 1e-6)
for c in p["cenas"]:
    if c.get("silencio"): i = c["inicio"]; q = db(i-15, i) - db(i+6, i+min([l.get("em", 30) for l in c["linhas"]])-1); ok(q > 20, f"silêncio na virada: som cai {q:.0f} dB")
sys.exit(ruim > 0)
