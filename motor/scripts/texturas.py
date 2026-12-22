"""Texturas próprias (sintetizadas, sem direitos de terceiros) em public/texturas/*.jpg, 1080x1920.
Uso: python -I scripts/texturas.py
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
W, H = 1080, 1920
SAI = Path(__file__).resolve().parent.parent / "public" / "texturas"
SAI.mkdir(parents=True, exist_ok=True)


def ruido(seed, exp=1.8, ex=1.0, ey=1.0):
    """ruído fractal 1/f^exp; ex/ey esticam o grão (fibras, madeira)."""
    r = np.random.default_rng(seed)
    f = np.fft.rfft2(r.standard_normal((H, W)))
    fy = np.fft.fftfreq(H)[:, None] * H / ey
    fx = np.fft.rfftfreq(W)[None, :] * W / ex
    k = np.sqrt(fx**2 + fy**2)
    k[0, 0] = 1
    n = np.fft.irfft2(f / k**exp, s=(H, W))
    n -= n.mean()
    return n / n.std()


def relevo(h, forca, luz=(-1, -1)):
    """luz rasante vinda do alto-esquerdo."""
    gy, gx = np.gradient(h)
    return np.tanh((gx * luz[0] + gy * luz[1]) * forca)


def cor(base, l):
    b = np.array(base, float)
    return np.clip(b[None, None] * l[..., None], 0, 255)


def vinheta(q=0.16):
    y, x = np.mgrid[0:H, 0:W]
    return 1 - q * (((x - W / 2) / W * 1.6) ** 2 + ((y - H / 2) / H * 1.6) ** 2)


def salvar(nome, img, desfoque=0):
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    if desfoque:
        im = im.filter(ImageFilter.GaussianBlur(desfoque))
    im.save(SAI / f"{nome}.jpg", quality=92)


v = vinheta()
fino = ruido(1, 0.6)
salvar("papel", cor((236, 230, 218), (1 + 0.025 * ruido(2, 1.6) + 0.05 * relevo(ruido(3, 1.0), 0.5)) * v))
g = ruido(4, 1.55)
salvar("gesso", cor((226, 216, 200), (1 + 0.03 * ruido(5, 2) + 0.17 * relevo(g, 3.2)) * v))
p = ruido(6, 1.9)
fenda = np.exp(-(np.abs(ruido(7, 1.9)) / 0.035) ** 2)
salvar("pedra", cor((186, 164, 134), (1 + 0.10 * p + 0.42 * relevo(ruido(8, 1.7), 5) - 0.55 * fenda) * v))
c = ruido(9, 1.3)
poros = (ruido(10, 0.45) > 3.3).astype(float)
salvar("concreto", cor((158, 156, 150), (1 + 0.05 * ruido(11, 1.9) + 0.13 * relevo(c, 1.6) - 0.35 * poros) * v))
veio = np.sin(2.2 * ruido(12, 2.2, 1, 40) + np.linspace(0, 75, W)[None, :])
salvar("madeira", cor((142, 98, 62), (1 + 0.07 * veio + 0.11 * ruido(13, 1.0, 1, 60)) * v))
y, x = np.mgrid[0:H, 0:W]
trama = 0.5 * np.sin(x * 0.9 + ruido(14, 1.6)) + 0.5 * np.sin(y * 0.9 + ruido(15, 1.6))
salvar("tecido", cor((206, 192, 168), (1 + 0.09 * trama + 0.06 * ruido(16, 1.0, 1, 30) + 0.06 * ruido(17, 1.0, 30, 1)) * v))
salvar("lousa", cor((52, 62, 58), (1 + 0.16 * ruido(18, 1.9, 3, 1) + 0.10 * ruido(19, 1.1, 6, 1)) * v))
salvar("pergaminho", cor((222, 196, 148), (1 + 0.08 * ruido(20, 2) + 0.05 * relevo(ruido(21, 1.4), 1.5)) * vinheta(0.45)))
salvar("noite", cor((40, 43, 52), (1 + 0.012 * fino) * vinheta(0.35)))
led = ((x % 12 - 6) ** 2 + (y % 12 - 6) ** 2 < 14).astype(float)
salvar("led", cor((44, 48, 60), (0.45 + 0.9 * led) * vinheta(0.4)))
# sombra de folhas em papel (sol da janela)
fol = np.clip(ruido(22, 2.1) * 1.5 + 0.4, 0, 1)
sombra = np.asarray(Image.fromarray((fol * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14)), float) / 255
salvar("sol", cor((238, 226, 206), (0.72 + 0.32 * sombra + 0.03 * relevo(ruido(3, 1.0), 0.5)) * v))
print("ok", len(list(SAI.glob("*.jpg"))))
