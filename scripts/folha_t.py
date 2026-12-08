# folha de quadros em tempos escolhidos: python folha_t.py saida.jpg src:t[:rotulo] ...
import sys
sys.path.insert(0, 'src')
import subprocess, numpy as np
from comum import fonte_qa
from PIL import Image, ImageDraw, ImageFont
out = sys.argv[1]; itens = sys.argv[2:]
w, h = 270, 480; cols = 8
fnt = fonte_qa(18)
rows = (len(itens) + cols - 1) // cols
S = Image.new('RGB', (w * cols, h * rows), (0, 0, 0))
for k, it in enumerate(itens):
    p = it.split('@'); src, t = p[0], float(p[1]); rot = p[2] if len(p) > 2 else f'{t:.2f}'
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', src, '-frames:v', '1', '-vf', f'scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    if len(raw) < w * h * 3: continue
    im = Image.fromarray(np.frombuffer(raw, np.uint8).reshape(h, w, 3))
    d = ImageDraw.Draw(im); d.rectangle((0, 0, w, 24), fill=(0, 0, 0)); d.text((4, 2), rot, font=fnt, fill=(255, 220, 0))
    S.paste(im, ((k % cols) * w, (k // cols) * h))
S.save(out, quality=82)
