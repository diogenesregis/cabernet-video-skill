# mixagem do Reels em numpy: voz direta (cada fala no mesmo volume), trilha que abaixa sob a fala (15-16 LU abaixo),
# efeitos, "disco freando" quando pedido; depois loudnorm em duas passadas (-14 LUFS, pico -1 dBTP)
import sys, os, json, subprocess
sys.path.insert(0, 'src')
import numpy as np
from edl import PLANOS, MUSICA, SFX, FALAS, FIM, VERSAO
SR = 48000
VOZ_LUFS, MUS_CHEIA, MUS_FALA = -16.0, -16.5, -31.5
def run(a):
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode: print(' '.join(a[:8]), r.stderr[-800:]); sys.exit(1)
    return r
def le(src, a, dur, af=None, rate=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{a:.4f}', '-i', src, '-t', f'{dur:.4f}', '-map', '0:a:0']
    if af: cmd += ['-af', af]
    cmd += ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    x = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
    return x
def lufs(x):
    if len(x) < SR * 0.4: x = np.concatenate([x, np.zeros((int(SR * 0.4) - len(x), 2), np.float32)])
    tmp = f'audio/_med_{os.getpid()}.wav'
    escreve(tmp, x)
    m = run(['ffmpeg', '-v', 'info', '-i', tmp, '-af', 'ebur128', '-f', 'null', '-']).stderr
    os.remove(tmp)
    lin = [l for l in m.splitlines() if l.strip().startswith('I:')][-1]
    return float(lin.split()[1])
def escreve(path, x):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', path], stdin=subprocess.PIPE)
    p.communicate(np.ascontiguousarray(x, np.float32).tobytes())
def rampa(n, ini, fim):
    return np.linspace(ini, fim, n, dtype=np.float32)
N = int(round(FIM * SR)) + SR
mix = np.zeros((N, 2), np.float32)
cama = np.zeros((N, 2), np.float32)   # trilha + efeitos (pra medir contra a voz)
pos = lambda t: int(round(t * SR))
# ---- voz direta
for p in PLANOS:
    if not p.get('voz'): continue
    dur = p['fim'] - p['ini']
    x = le(p['src'], p['t0'], dur, af='highpass=f=80,acompressor=threshold=-24dB:ratio=2.2:attack=8:release=140')
    a, b = p['voz']
    fala = x[pos(a - p['t0']):pos(b - p['t0'])]
    g = 10 ** ((VOZ_LUFS - lufs(fala)) / 20)
    x *= g
    nf = int(0.03 * SR)
    x[:nf] *= rampa(nf, 0, 1)[:, None]; x[-nf:] *= rampa(nf, 1, 0)[:, None]
    i = pos(p['ini']); mix[i:i + len(x)] += x[:N - i]
    print(f"voz {p['id']}: ganho {20*np.log10(g):+.1f} dB")
# ---- envelope da trilha: cheia fora da fala, baixa sob a fala (desce 0,2 s antes, sobe 0,3 s depois)
t = np.arange(N) / SR
env_db = np.full(N, MUS_CHEIA, np.float32)
for a, b in FALAS:
    env_db[(t >= a) & (t < b)] = MUS_FALA
    m = (t >= a - 0.20) & (t < a); env_db[m] = np.minimum(env_db[m], MUS_CHEIA + (MUS_FALA - MUS_CHEIA) * ((t[m] - (a - 0.20)) / 0.20))
    m = (t >= b) & (t < b + 0.30); env_db[m] = np.minimum(env_db[m], MUS_FALA + (MUS_CHEIA - MUS_FALA) * ((t[m] - b) / 0.30))
for mu in MUSICA:
    dur = mu['fim'] - mu['ini']
    x = le(mu['src'], mu['m'], dur + 0.05, af='equalizer=f=2600:t=q:w=1.0:g=-4')[:pos(dur)]   # abre espaco pra voz
    ref = le(mu['src'], 0, 60)                 # nivel de referencia da faixa (primeiro minuto)
    x *= 10 ** ((0 - lufs(ref)) / 20)          # faixa a 0 LUFS; o envelope poe no nivel certo
    if mu.get('freia'):                        # disco freando: velocidade cai a zero no fim do trecho
        nf = pos(mu['freia']); cauda = x[-nf:]
        vel = np.linspace(1, 0, nf) ** 1.3
        idx = np.cumsum(vel) - vel[0]
        cauda2 = np.stack([np.interp(idx, np.arange(nf), cauda[:, c]) for c in (0, 1)], 1) * np.linspace(1, 0, nf)[:, None] ** 0.6
        x[-nf:] = cauda2
    i = pos(mu['ini']); seg = env_db[i:i + len(x)]
    x = x[:len(seg)] * (10 ** (seg / 20))[:, None]
    nf = int(0.012 * SR); x[:nf] *= rampa(nf, 0, 1)[:, None]
    if abs(mu['fim'] - FIM) < 0.05:
        nf = pos(0.6); x[-nf:] *= rampa(nf, 1, 0)[:, None]
    else:
        nf = int(0.02 * SR); x[-nf:] *= rampa(nf, 1, 0)[:, None]
    cama[i:i + len(x)] += x
    print(f"trilha {mu['src'].split('/')[-1]} m={mu['m']:.2f} {mu['ini']:.2f}-{mu['fim']:.2f}")
# ---- efeitos
for s in SFX:
    af = f"asetrate={int(SR * s['vel'])},aresample={SR}" if s.get('vel') else None
    x = le(s['src'], s.get('a', 0), s['dur'] * s.get('vel', 1) + 0.1, af=af)[:pos(s['dur'])]
    x *= 10 ** ((s['lufs'] - lufs(x)) / 20)
    nf = int(0.015 * SR) if s.get('corte') else int(0.06 * SR)
    x[:int(0.01 * SR)] *= rampa(int(0.01 * SR), 0, 1)[:, None]; x[-nf:] *= rampa(nf, 1, 0)[:, None]
    i = pos(s['t']); cama[i:i + len(x)] += x[:N - i]
    print(f"efeito {s['src'].split('/')[-1]} em {s['t']:.2f}s")
voz = mix[:pos(FIM)].copy(); cama = cama[:pos(FIM)]
mix = voz + cama
for a, b in FALAS:   # meta: trilha 15-18 LU abaixo da voz durante a fala
    i, j = pos(max(a, 0)), pos(min(b, FIM))
    if j - i > SR * 0.5:
        print(f'  fala {a:5.2f}-{b:5.2f}: voz {lufs(voz[i:j]):6.1f} | trilha {lufs(cama[i:j]):6.1f} LUFS')
escreve(f'audio/stem_voz_{VERSAO}.wav', voz); escreve(f'audio/stem_cama_{VERSAO}.wav', cama)
bruto = f'audio/mix_bruto_{VERSAO}.wav'; escreve(bruto, mix)
m = run(['ffmpeg', '-v', 'info', '-i', bruto, '-af', 'loudnorm=I=-14:TP=-1:LRA=11:print_format=json', '-f', 'null', '-']).stderr
js = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
run(['ffmpeg', '-v', 'error', '-y', '-i', bruto, '-af',
     f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true",
     '-ar', '48000', '-c:a', 'pcm_s16le', f'audio/mix_{VERSAO}.wav'])
print('audio ok', js['input_i'], '-> -14 LUFS')
