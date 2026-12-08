# re-transcreve o audio do video final e poe lado a lado com cada bloco de legenda. uso: python src/retranscreve.py final.mp4 R1
import sys, json, subprocess
sys.path.insert(0, 'src')
from comum import transcreve
src, V = sys.argv[1], sys.argv[2]
wav = f'audio/_revisa_{V}.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-ac', '1', '-ar', '16000', wav], check=True)
ws, texto = transcreve(wav, 'Cabernet Butiquim, Cab, vinho, presente, rótulo, espumante, ceia, Réveillon.')
print(V, 'ouvido:', texto)
for a, b, txt in json.load(open(f'verify/legendas_{V}.json', encoding='utf-8')):
    ouvido = ' '.join(x for t, e, x in ws if t >= a - 0.3 and t < b - 0.05)
    print(f'  {a:5.2f}-{b:5.2f}  legenda [{txt}]  |  ouvido [{ouvido}]')
