# LUT por plano (a partir do plano cru 1080x1920) + folha antes/depois. Alvo: visual dos Reels do Cab
# (preto fundo, quente sem amarelar, saturacao ~0,45-0,55). Banco de imagem claro desce pro mesmo clima.
# uso: REEL=n python src/cor_planos.py [id ...]
import sys
sys.path.insert(0, 'src')
import subprocess, os
from comum import fonte_qa
sys.path.insert(0, 'src')
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from grade import ajusta, cube, aplica
from edl import PLANOS, f, FPS, VERSAO
# ajuste por plano vem da EDL: plano(..., cor=dict(alvo_meio=0.22, alvo_alto=0.58, sat=0.48, forca=0.5)); sem nada, sat 0,50
os.makedirs('luts', exist_ok=True)
fnt = fonte_qa(22)
pares = []
ids = sys.argv[1:]
for p in PLANOS:
    if ids and p['id'] not in ids: continue
    src = f"planos/{p['id']}_cru.mov"
    dur = (f(p['fim']) - f(p['ini'])) / FPS
    aj = dict(sat=0.50); aj.update(p.get('cor', {}))
    prm, antes, depois = ajusta(src, 0.05, dur - 0.05, **aj)
    cube(prm, f"luts/{p['id']}.cube")
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{dur * 0.6:.3f}', '-i', src, '-frames:v', '1', '-vf', 'scale=360:640', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(640, 360, 3)
    b = (aplica(a.reshape(-1, 3).astype(np.float32) / 255, prm).reshape(a.shape) * 255 + 0.5).astype(np.uint8)
    pares.append((p['id'], a, b))
    print(p['id'], 'antes', antes['luma'], antes['sat'], '| depois', depois['luma'], depois['sat'])
W = 360 * 2 + 10
folha = Image.new('RGB', (W * 4, 670 * ((len(pares) + 3) // 4)), (0, 0, 0))
for k, (nome, a, b) in enumerate(pares):
    x, y = (k % 4) * W, (k // 4) * 670
    folha.paste(Image.fromarray(a), (x, y + 30)); folha.paste(Image.fromarray(b), (x + 360, y + 30))
    ImageDraw.Draw(folha).text((x + 4, y + 4), nome + '  (antes | depois)', fill=(255, 220, 0), font=fnt)
folha.save(f'verify/cor_{VERSAO}.jpg', quality=85)
