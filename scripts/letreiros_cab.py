# Camada de letreiros do Reels (PNG RGBA por quadro), no padrao dos Reels do Cabernet
import sys, os, math
sys.path.insert(0, 'src')
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from edl import LETREIROS, FPS, f, FIM
W, H = 1080, 1920
ARCHIVO = 'fontes/Archivo-Variable.ttf'
LARGA = (ARCHIVO, 900, 125)   # Archivo Black Expanded: frases (igual aos Reels do Cab)
ESTREITA = (ARCHIVO, 900, 62) # Archivo Black Condensed: batidas e CTA
EST = {
 'larga': dict(fonte=LARGA, tam=104, grosso=0, track=-2, entre=1.0, alinh='esq', x0=74, yc=1240, intervalo=0.075, dur=0.26, sobe=28, pop=0.0),
 'cond':  dict(fonte=ESTREITA, tam=184, grosso=0, track=0, entre=1.10, alinh='centro', x0=0, yc=1010, intervalo=0.07, dur=0.18, sobe=0, pop=0.22),
 'bate':  dict(fonte=ESTREITA, tam=290, grosso=0, track=0, entre=0.98, alinh='centro', x0=0, yc=960, intervalo=0.0, dur=0.13, sobe=0, pop=0.30),
}
_fc = {}
def fonte(spec, tam):
    k = (spec, tam)
    if k not in _fc:
        fn = ImageFont.truetype(spec[0], tam)
        fn.set_variation_by_axes([spec[1], spec[2]])
        _fc[k] = fn
    return _fc[k]
def ease(x):
    x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** 3
def larg(fn, w, track):
    return sum(fn.getlength(c) for c in w) + track * max(len(w) - 1, 0)
def layout(linhas, e):
    fn = fonte(e['fonte'], e['tam'])
    esp = fn.getlength(' ') + e['track']
    asc, desc = fn.getmetrics()
    ps = []; y = 0; lw_max = 0; lws = []
    for li, linha in enumerate(linhas):
        x = 0
        for (w, cor) in linha:
            lw = larg(fn, w, e['track'])
            ps.append(dict(w=w, cor=cor, x=x, y=y, lw=lw, li=li)); x += lw + esp
        lws.append(x - esp); lw_max = max(lw_max, x - esp)
        y += int(e['tam'] * e['entre'])
    alt = y - int(e['tam'] * e['entre']) + asc
    return fn, ps, lws, lw_max, alt
def quadro(t):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ativo = False
    for item in LETREIROS:
        ini, fim, est, linhas = item[:4]
        extra = item[4] if len(item) > 4 else {}
        if not (ini <= t < fim): continue
        ativo = True
        e = dict(EST[est]); e.update(extra); tl = t - ini
        fn, ps, lws, lwm, alt = layout(linhas, e)
        maxw = 830 if e['alinh'] == 'esq' else 840
        if lwm > maxw:
            e['tam'] = int(e['tam'] * maxw / lwm); e['track'] = e['track'] * maxw / lwm
            fn, ps, lws, lwm, alt = layout(linhas, e)
        y0 = e['topo'] if 'topo' in e else e['yc'] - alt / 2
        for k, p in enumerate(ps):
            x0 = e['x0'] if e['alinh'] == 'esq' else e.get('cx', W / 2) - lws[p['li']] / 2
            prog = ease((tl - k * e['intervalo']) / e['dur'])
            if prog <= 0: continue
            a = int(255 * min(1.0, prog * 1.5))
            s = 1 + e['pop'] * (1 - prog)
            dy = (1 - prog) * e['sobe']
            # palavra numa camada propria (permite escala a partir do centro da palavra)
            pad = 30
            wl = int(p['lw'] + 2 * pad); hl = int(e['tam'] * 1.5 + 2 * pad)
            cam = Image.new('RGBA', (wl, hl), (0, 0, 0, 0)); d = ImageDraw.Draw(cam)
            xx = pad
            for ch in p['w']:
                d.text((xx, pad), ch, font=fn, fill=p['cor'] + (255,), stroke_width=e['grosso'], stroke_fill=p['cor'] + (255,))
                xx += fn.getlength(ch) + e['track']
            if s != 1:
                cam = cam.resize((max(1, int(wl * s)), max(1, int(hl * s))), Image.LANCZOS)
            if a < 255:
                al = cam.getchannel('A').point(lambda v: v * a // 255); cam.putalpha(al)
            cx = x0 + p['x'] + p['lw'] / 2; cy = y0 + p['y'] + dy + e['tam'] * 0.75 / 2 + pad * 0
            px = int(round(cx - cam.width / 2)); py = int(round(y0 + p['y'] + dy - pad - (cam.height - hl) / 2))
            lay.alpha_composite(cam, (max(px, 0), max(py, 0)), (max(-px, 0), max(-py, 0)))
    if not ativo:
        return None
    return lay
if __name__ == '__main__':
    pasta = sys.argv[1] if len(sys.argv) > 1 else 'letreiros'
    os.makedirs(pasta, exist_ok=True)
    vazio = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    n = f(FIM)
    for i in range(n):
        t = i / FPS
        q = quadro(t)
        (q or vazio).save(f'{pasta}/{i:04d}.png', compress_level=1)
    print('quadros', n)
