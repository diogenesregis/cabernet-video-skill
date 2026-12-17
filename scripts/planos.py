# renderiza cada plano da EDL em 1080x1920 (cru, sem cor), com quadro exato.
# lento=True: quadros intermediarios (Mac: VTFrameProcessor | Windows: RIFE | reserva: ffmpeg) -> camera lenta (vel<1) ou 24/25->29,97 sem engasgo (vel=1)
# vel>1 (normal): acelerado com borrado de movimento (tmix) pra nao ficar picotado
import sys, subprocess, os
sys.path.insert(0, 'src')
from edl import PLANOS, FPS, f
from comum import interpola, tira_pretos, fps_de as _fps
FR = '30000/1001'
def run(a):
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode: print(' '.join(a[:8]), '\n', r.stderr[-1200:]); raise SystemExit(1)
    return r
def fps_de(src):
    s = run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', src]).stdout
    s = s.strip().splitlines()[0].strip().strip(',')
    a, b = s.split('/'); return float(a) / float(b)
def geo(p, dur):
    z0, z1 = p.get('zoom', (1.0, 1.0)); pc = p.get('pancada', 0.0)
    zexp = f"({z0}+({z1}-{z0})*min(t/{dur:.4f}\\,1)+{pc}*pow(max(0\\,1-t/0.16)\\,2))"
    ax, ay = p.get('ancora_x', 0.5), p.get('ancora_y', 0.5)
    dx, dy = p.get('pan', (0, 0))   # acompanha um deslize da camera (px no quadro ampliado, linear no plano)
    return [f"scale=w='trunc(1080*{zexp}/2)*2':h='trunc(1920*{zexp}/2)*2':eval=frame:flags=lanczos",
            f"crop=1080:1920:x='(iw-1080)*{ax}+{dx}*min(t/{dur:.4f}\\,1)':y='(ih-1920)*{ay}+{dy}*min(t/{dur:.4f}\\,1)'"]
def cobre(p, w=1080, h=1920):
    cx, cy = p.get('cx', 0.5), p.get('cy', 0.5)   # onde cortar o 16:9 pra virar 9:16
    return [f"scale=w='if(gt(iw/ih\\,{w}/{h})\\,-2\\,{w})':h='if(gt(iw/ih\\,{w}/{h})\\,{h}\\,-2)':flags=lanczos",
            f"crop={w}:{h}:x='(iw-{w})*{cx}':y='(ih-{h})*{cy}'"]
def roda(p):
    out = f"planos/{p['id']}_cru.mov"
    n = f(p['fim']) - f(p['ini']); dur = n / FPS
    if p.get('foto'):
        vf = ','.join(['loop=loop=-1:size=1:start=0', f'setpts=N/({FR})/TB'] + cobre(p) + geo(p, dur) + ['setsar=1', 'format=yuv420p'])
        run(['ffmpeg', '-v', 'error', '-y', '-i', p['src'], '-vf', vf, '-frames:v', str(n), '-an', '-c:v', 'libx264', '-preset', 'fast', '-crf', '10', '-r', FR, out])
    elif p.get('lento'):
        sfps = fps_de(p['src'])
        fator = 29.97003 / (sfps * p.get('vel', 0.5))
        dur_src = n / fator / sfps
        src1, src2 = f"lento/{p['id']}_src.mov", f"lento/{p['id']}_lento.mov"
        os.makedirs('lento', exist_ok=True)
        run(['ffmpeg', '-v', 'error', '-y', '-ss', f"{p['t0']:.3f}", '-i', p['src'], '-t', f'{dur_src + 0.25:.3f}', '-vf', ','.join(cobre(p, 1440, 2560) + ['format=yuv420p']),
             '-an', '-c:v', 'libx264', '-preset', 'fast', '-crf', '8', src1])
        p['_interp'] = interpola(src1, src2, fator, n)
        k = tira_pretos(src2)   # interp as vezes abre com quadro preto
        if k: p['_interp'] += f' (-{k} preto)'
        vf = ','.join(cobre({}) + geo(p, dur) + ['setsar=1', 'format=yuv420p'])
        run(['ffmpeg', '-v', 'error', '-y', '-i', src2, '-vf', vf, '-frames:v', str(n), '-an', '-c:v', 'libx264', '-preset', 'fast', '-crf', '10', '-r', FR, out])
    else:
        v = p.get('vel', 1.0)
        borra = [f'tmix=frames={int(round(v))}'] if v >= 1.9 else []
        tempo = borra + [f"setpts=(PTS-STARTPTS)/{v}", f'fps={FR}']
        vf = ','.join(tempo + cobre(p) + geo(p, dur) + ['setsar=1', 'format=yuv420p'])
        run(['ffmpeg', '-v', 'error', '-y', '-ss', f"{p['t0']:.3f}", '-i', p['src'], '-vf', vf, '-frames:v', str(n), '-an', '-c:v', 'libx264', '-preset', 'fast', '-crf', '10', '-r', FR, out])
    m = run(['ffprobe', '-v', 'error', '-count_frames', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', out]).stdout.strip().strip(',')
    m = m.splitlines()[0] if m else '?'
    print('%-24s esperado %d | obtido %s%s' % (p['id'], n, m, f"  ({p.get('_interp')})" if p.get('lento') else ''), flush=True)
if __name__ == '__main__':
    ids = sys.argv[1:]
    for p in PLANOS:
        if ids and p['id'] not in ids: continue
        if not os.path.exists(p['src']): print(p['id'], 'fonte nao existe:', p['src']); continue
        roda(p)
