# capa do Reels no padrao da capa da Confra (aprovada): Archivo Black Condensed enorme, centrado, branco + 1 palavra vermelha,
# emoji no fim, sem sombra. uso: python src/capa.py base_R1.mp4 tempo saida.png "LINHA|LINHA|LINHA" PALAVRA_VERMELHA emoji [y_centro] [topo|base]
# o texto fica dentro do recorte 3:4 do grid (y 240-1680) e nunca em cima do rosto
import sys, subprocess
from PIL import Image, ImageDraw, ImageFont
src, t, out, txt, verm, emo = sys.argv[1:7]
yc = float(sys.argv[7]) if len(sys.argv) > 7 else 930
veu = sys.argv[8] if len(sys.argv) > 8 else ''   # 'base' ou 'topo': escurece suave atras do texto
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-ss', t, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
im = Image.frombytes('RGB', (1080, 1920), raw).convert('RGBA')
if veu:
    import numpy as np
    y = np.arange(1920, dtype=np.float32)
    p = np.clip((y - 760) / 520, 0, 1) ** 1.2 if veu == 'base' else np.clip((1160 - y) / 520, 0, 1) ** 1.2
    v = np.zeros((1920, 1080, 4), np.uint8); v[..., 3] = (0.62 * p * 255).astype(np.uint8)[:, None]
    im.alpha_composite(Image.fromarray(v))
B, R = (249, 246, 242, 255), (214, 58, 48, 255)
linhas = txt.split('|')
def fonte(tam):
    fn = ImageFont.truetype('fontes/Archivo-Variable.ttf', tam); fn.set_variation_by_axes([900, 62]); return fn
import os
def _emoji(ch):   # emoji colorido do sistema (Mac: Apple | Windows: Segoe UI Emoji); se nao der, a capa sai sem emoji
    for f, tam in (('/System/Library/Fonts/Apple Color Emoji.ttc', 160), ('C:/Windows/Fonts/seguiemj.ttf', 136), ('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)):
        if not os.path.exists(f): continue
        try:
            fn = ImageFont.truetype(f, tam); im = Image.new('RGBA', (260, 260), (0, 0, 0, 0))
            ImageDraw.Draw(im).text((10, 10), ch, font=fn, embedded_color=True)
            if im.getbbox(): return im.crop(im.getbbox())
        except Exception:
            pass
    return None
emo_img = _emoji(emo) if emo else None
tam = 300
while True:
    fn = fonte(tam); esp = fn.getlength(' ')
    extra = (0.62 * tam + 0.12 * tam) if emo_img is not None else 0
    lw = [fn.getlength(l) + (0 if k < len(linhas) - 1 else extra) for k, l in enumerate(linhas)]
    if max(lw) <= 860 or tam < 120: break
    tam -= 4
asc, desc = fn.getmetrics(); passo = int(tam * 0.98)
alt = passo * (len(linhas) - 1) + asc
y0 = yc - alt / 2
d = ImageDraw.Draw(im)
for k, l in enumerate(linhas):
    x = 540 - lw[k] / 2; y = y0 + k * passo
    for w in l.split(' '):
        d.text((x, y), w, font=fn, fill=R if w.strip('?!.,').upper() == verm.upper() else B)
        x += fn.getlength(w + ' ')
    if k == len(linhas) - 1 and emo_img is not None:
        e = emo_img.resize((int(0.62 * tam), int(0.62 * tam * emo_img.height / emo_img.width)), Image.LANCZOS)
        bb = fn.getbbox(l); base_y = y + bb[3]
        im.alpha_composite(e, (int(540 - lw[k] / 2 + fn.getlength(l) + 0.12 * tam), int(base_y - e.height)))
im.convert('RGB').save(out)
print(out, 'fonte', tam)
