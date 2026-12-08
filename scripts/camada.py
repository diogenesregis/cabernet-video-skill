# camada RGBA por quadro: (1) escurecimento suave atras do letreiro final, quando pedido; (2) letreiros do Cab (Archivo, sem sombra);
# (3) por cima de tudo, a legenda (Montserrat como nos Reels do Cab) com um halo escuro bem leve so pra ler sobre papel claro
import sys, os
sys.path.insert(0, 'src')
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from edl import LEGENDAS, LETREIROS, FPS, f, FIM
from letreiros_cab import quadro, W, H
import glob as _g
MONT = next((f for f in ['fontes/Montserrat-Regular.ttf'] + _g.glob(os.path.expanduser('~/Library/Fonts/Montserrat-Regular.ttf')) + _g.glob('/Library/Fonts/Montserrat-Regular.ttf') if os.path.exists(f)), 'fontes/Montserrat-Regular.ttf')
LEG_TAM, LEG_MAXW, LEG_BASE = 50, 780, 1490   # area segura: nada abaixo de y 1536
LEG_COR = (250, 248, 245, 255)
_fc = {}
def fonte_leg(tam):
    if tam not in _fc: _fc[tam] = ImageFont.truetype(MONT, tam)
    return _fc[tam]
_halo = {}
def legenda(lay, txt):
    if txt not in _halo:
        tam = LEG_TAM
        while fonte_leg(tam).getlength(txt) > LEG_MAXW and tam > 30: tam -= 1
        m = Image.new('L', (W, H), 0)
        ImageDraw.Draw(m).text((W / 2, LEG_BASE), txt, font=fonte_leg(tam), fill=255, anchor='ms')
        sombra = m.filter(ImageFilter.GaussianBlur(7)).point(lambda v: min(255, int(v * 1.6)))
        h = Image.new('RGBA', (W, H), (0, 0, 0, 0)); h.putalpha(sombra.point(lambda v: int(v * 0.42)))
        t = Image.new('RGBA', (W, H), LEG_COR[:3] + (0,)); t.putalpha(m)
        h.alpha_composite(t)
        _halo[txt] = h
    lay.alpha_composite(_halo[txt])
def veu(t):
    a = np.zeros(H, np.float32)
    for it in LETREIROS:
        ex = it[4] if len(it) > 4 else {}
        if 'escurece' not in ex or not (it[0] <= t < it[1]): continue
        y0, y1, alfa, tipo = ex['escurece']
        k = min(1.0, (t - it[0]) / 0.30)
        y = np.arange(H, dtype=np.float32)
        if tipo == 'topo':      # cheio ate 60% da faixa, some suave ate y1
            p = np.clip((y1 - y) / (0.4 * y1), 0, 1) ** 1.2
        elif tipo == 'base':    # some suave de y0 ate 40% da faixa, cheio dali pra baixo
            p = np.clip((y - y0) / (0.4 * (H - y0)), 0, 1) ** 1.2
        else:
            p = np.where((y >= y0) & (y <= y1), np.sin(np.pi * (y - y0) / (y1 - y0)) ** 0.8, 0)
        a = np.maximum(a, alfa * k * p)
    if a.max() <= 0: return None
    v = np.zeros((H, W, 4), np.uint8); v[..., 3] = (a * 255).astype(np.uint8)[:, None]
    return Image.fromarray(v)
def quadro_total(t):
    base = veu(t)
    lay = quadro(t)
    if lay is not None:
        if base is None: base = lay
        else: base.alpha_composite(lay)
    ls = [l for l in LEGENDAS if l[0] <= t < l[1]]
    if ls:
        if base is None: base = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        legenda(base, ls[-1][2])
    return base
if __name__ == '__main__':
    pasta = sys.argv[1]
    os.makedirs(pasta, exist_ok=True)
    vazio = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    n = f(FIM)
    for i in range(n):
        (quadro_total(i / FPS) or vazio).save(f'{pasta}/{i:04d}.png', compress_level=1)
    print('quadros', n)
