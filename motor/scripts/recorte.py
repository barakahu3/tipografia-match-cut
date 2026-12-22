"""Recorta o personagem da arte da carta e devolve em tamanho grande, com luz de contorno. Só numpy + OpenCV.
Uso: python -I scripts/recorte.py cartas/x.png saida --janela x0,y0,x1,y1 --hsv 118-165,45,55 [--fora 95,370] [--altura 1500] [--olhos x,y;x,y] [--apagar x0,y0,x1,y1;...]
Saída em public/recortes: <saida>_cor.png (iluminado), <saida>_sombra.png (só o contorno aceso), <saida>_olhos.png (brilho dos olhos). Coordenadas em pixels da carta."""
import sys, cv2, numpy as np
from pathlib import Path
RAIZ = Path(__file__).resolve().parent.parent; A = sys.argv[1:]
op = lambda n, d=None: A[A.index(n) + 1] if n in A else d
carta, nome = A[:2]; x0, y0, x1, y1 = map(int, op("--janela").split(",")); alt = int(op("--altura", 1500))
im = cv2.imdecode(np.fromfile(str(RAIZ / "public" / carta), np.uint8), 1); c = im[y0:y1, x0:x1]
faixa, s0, v0 = op("--hsv").split(","); h0, h1 = map(int, faixa.split("-")); h = cv2.cvtColor(c, cv2.COLOR_BGR2HSV)
m = np.full(c.shape[:2], cv2.GC_PR_BGD, np.uint8); m[(h[..., 0] > h0) & (h[..., 0] < h1) & (h[..., 1] > int(s0)) & (h[..., 2] > int(v0))] = cv2.GC_PR_FGD
if op("--fora"): a, b = map(int, op("--fora").split(",")); m[:, :a] = 0; m[:, b:] = 0
cv2.setRNGSeed(1); cv2.grabCut(c, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 8, cv2.GC_INIT_WITH_MASK); a = np.isin(m, (1, 3)).astype(np.uint8)
def maior(a): n, l, s, _ = cv2.connectedComponentsWithStats(a); return (l == 1 + np.argmax(s[1:, 4])).astype(np.uint8)

if op("--apagar"):
    for t in op("--apagar").split(";"): u0, v0_, u1, v1_ = map(int, t.split(",")); a[v0_ - y0:v1_ - y0, u0 - x0:u1 - x0] = 0
a = maior(cv2.morphologyEx(a, cv2.MORPH_OPEN, cv2.getStructuringElement(2, (5, 5)))); cs, _ = cv2.findContours(a, 0, 2); a[:] = 0; cv2.drawContours(a, cs, -1, 1, -1)
bx, by, bw, bh = cv2.boundingRect(a); p = 12; bx, by = max(0, bx - p), max(0, by - p); a, c = a[by:by + bh + 2 * p, bx:bx + bw + 2 * p], c[by:by + bh + 2 * p, bx:bx + bw + 2 * p]
e = alt / a.shape[0]; T = (round(a.shape[1] * e), alt)
# tira a trama da impressão, amplia aos poucos e devolve textura fina
g = cv2.fastNlMeansDenoisingColored(c, None, 7, 12, 5, 15)
while g.shape[0] < alt: k = min(2, alt / g.shape[0]); g = cv2.resize(g, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); g = cv2.bilateralFilter(g, 7, 22, 5); g = cv2.addWeighted(g, 1.55, cv2.GaussianBlur(g, (0, 0), 2.2), -.55, 0)
g = cv2.resize(g, T).astype(np.float32) / 255
M = cv2.GaussianBlur(cv2.resize(a.astype(np.float32), T, interpolation=cv2.INTER_CUBIC), (0, 0), e * 1.1); M = np.clip((M - .52) / .16, 0, 1)
# volume a partir da silhueta: dá normais e, com elas, luz de contorno
S = (M > .5).astype(np.uint8); d = cv2.distanceTransform(S, cv2.DIST_L2, 5); R = alt * .13; z = np.sqrt(np.clip(1 - (1 - np.clip(d / R, 0, 1)) ** 2, 0, 1)) * R; z = cv2.GaussianBlur(z, (0, 0), alt * .006)
nx, ny = -cv2.Sobel(z, 5, 1, 0) / 8, -cv2.Sobel(z, 5, 0, 1) / 8; q = np.sqrt(nx**2 + ny**2 + 1); nx, ny, nz = nx / q, ny / q, 1 / q
borda = np.clip((1 - nz) * 1.15, 0, 1) ** 1.7; tex = .55 + .9 * g.mean(2)
luz = lambda lx, ly: borda * np.clip(nx * lx + ny * ly, 0, 1) * tex
E, D, C = luz(-.85, -.5)[..., None], luz(.95, -.2)[..., None], luz(0, -1)[..., None]
azul, rosa, branco = np.float32([1, .55, .35]), np.float32([.75, .2, 1]), np.float32([1, .93, .95])  # BGR
RIM = 1.9 * E * azul + 1.7 * D * rosa + .9 * C * branco
gr = np.clip(g, 0, 1) ** 1.25; cor = gr * (.62 + .55 * np.clip(-nx * .5 - ny * .6 + nz * .75, 0, 1))[..., None] * 1.0 + RIM * .30
som = gr * .10 * np.float32([1.3, .8, 1]) + RIM * .95
def salvar(n, rgb, al): cv2.imencode(".png", (np.clip(np.dstack([rgb, al]), 0, 1) * 255 + .5).astype(np.uint8))[1].tofile(str(RAIZ / f"public/recortes/{nome}_{n}.png"))
(RAIZ / "public/recortes").mkdir(exist_ok=True)
ol = np.zeros(M.shape, np.float32)
if op("--olhos"):
    dif = np.clip((g[..., 2] - g[..., 1] - .17) / .16, 0, 1)
    for t in op("--olhos").split(";"):
        ox, oy = map(float, t.split(",")); yy, xx = np.mgrid[:M.shape[0], :M.shape[1]]; r = np.hypot(xx - (ox - x0 - bx) * e, yy - (oy - y0 - by) * e) / e; ol = np.maximum(ol, dif * np.clip((40 - r) / 8, 0, 1))
    ol = cv2.GaussianBlur(ol, (0, 0), 2); halo = cv2.GaussianBlur(ol, (0, 0), alt * .02) * .9; al = np.clip(ol + halo, 0, 1); q = np.clip(ol, 0, 1)[..., None]
    salvar("olhos", q * (np.float32([.42, .30, 1]) * (.75 + .5 * g)) + (1 - q) * np.float32([.2, .05, 1]), al)
salvar("cor", cor / (1 + .35 * cor.max(2, keepdims=True) ** 3), M); salvar("sombra", som, M); print(nome, T, f"ampliado {e:.1f}x")
