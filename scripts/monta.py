# monta o Reels (REEL=1|2|3): cor por plano (LUT) -> concatena -> camada (letreiros + legenda por cima) -> audio -> final
import sys, os, subprocess
sys.path.insert(0, 'src')
from edl import PLANOS, FIM, VERSAO
V = VERSAO
FR = '30000/1001'
PY = sys.executable
def run(a):
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode: print(' '.join(a[:6]), '...\n', r.stderr[-1500:]); sys.exit(1)
    return r
etapa = sys.argv[1] if len(sys.argv) > 1 else 'tudo'
if etapa in ('tudo', 'cor'):
    lista = []
    for p in PLANOS:
        cru, cor = f"planos/{p['id']}_cru.mov", f"planos/{p['id']}_cor.mp4"
        run(['ffmpeg', '-v', 'error', '-y', '-i', cru, '-vf', f"lut3d=luts/{p['id']}.cube:interp=tetrahedral,format=yuv420p",
             '-c:v', 'libx264', '-preset', 'medium', '-crf', '12', '-r', FR, '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', cor])
        lista.append("file '" + os.path.abspath(cor).replace(chr(92), '/') + "'")   # barra normal: o concat do ffmpeg no Windows
    open(f'planos/lista_{V}.txt', 'w', encoding='utf-8').write('\n'.join(lista) + '\n')
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'planos/lista_{V}.txt', '-c', 'copy', f'base_{V}.mp4'])
    print(f'base_{V}.mp4 ok')
if etapa in ('tudo', 'camada'):
    run([PY, 'src/camada.py', f'camada_{V}']); print('camada ok')
if etapa in ('tudo', 'audio'):
    print(run([PY, 'src/mix.py']).stdout)
if etapa in ('tudo', 'final'):
    out = sys.argv[2] if len(sys.argv) > 2 else f'final_{V}.mp4'
    run(['ffmpeg', '-v', 'error', '-y', '-i', f'base_{V}.mp4', '-framerate', FR, '-i', f'camada_{V}/%04d.png', '-i', f'audio/mix_{V}.wav',
         '-filter_complex', '[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]', '-map', '[v]', '-map', '2:a',
         '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-profile:v', 'high', '-r', FR,
         '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000',
         '-movflags', '+faststart', '-t', f'{FIM:.3f}', out])
    print('final ok', out)
