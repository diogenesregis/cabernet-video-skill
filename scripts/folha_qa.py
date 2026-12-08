# folha de conferencia: quadros do video final em tempos escolhidos, com as zonas da interface do Reels
import sys
sys.path.insert(0, 'src')
import subprocess
from comum import fonte_qa
from PIL import Image, ImageDraw, ImageFont
src, out = sys.argv[1], sys.argv[2]
ts = [float(x) for x in sys.argv[3].split(',')]
fnt = fonte_qa(20)
cols = 5; w, h = 324, 576
folha = Image.new('RGB', (w * cols, (h + 26) * ((len(ts) + cols - 1) // cols)), (0, 0, 0))
for k, t in enumerate(ts):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-ss', f'{t:.3f}', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    im = Image.frombytes('RGB', (1080, 1920), raw)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 1536, 1079, 1919], outline=(255, 0, 0), width=5); d.rectangle([930, 950, 1079, 1536], outline=(255, 0, 0), width=5)
    x, y = (k % cols) * w, (k // cols) * (h + 26)
    folha.paste(im.resize((w, h), Image.LANCZOS), (x, y + 26))
    ImageDraw.Draw(folha).text((x + 4, y + 2), f'{t:.2f}s', fill=(255, 220, 0), font=fnt)
folha.save(out, quality=86)
