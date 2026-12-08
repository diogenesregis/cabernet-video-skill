# tempo dos blocos de legenda: Whisper so no audio de cada plano falado (palavra a palavra) + encaixe da troca na pausa real
# (vale de energia >= 60 ms) mais perto do ponto do Whisper. Grava transcripts/legendas_tempos.json (tempo do trecho).
# uso (python do ambiente do Whisper): REEL=n python src/tempos_leg.py
import os, sys, json, re, subprocess, unicodedata
import numpy as np
sys.path.insert(0, 'src')
from comum import transcreve
from edl import PLANOS, TEXTOS
os.makedirs('transcripts/falas', exist_ok=True)
OUT = 'transcripts/legendas_tempos.json'
res = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {}
def norm(w):
    w = unicodedata.normalize('NFD', w.lower()); w = ''.join(c for c in w if unicodedata.category(c) != 'Mn')
    w = re.sub(r'[^a-z0-9]', '', w)
    return {'para': 'pra', 'cabo': 'cab'}.get(w, w)
def energia(src, a, b, sr=16000):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-i', src, '-t', f'{b - a:.3f}', '-map', '0:a:0', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32); w = int(0.01 * sr); n = len(x) // w
    return np.array([20 * np.log10(np.sqrt(np.mean(x[i * w:(i + 1) * w] ** 2)) + 1e-9) for i in range(n)])
for p in PLANOS:
    if p['id'] not in TEXTOS: continue
    src, t0, a, b = p['src'], p['t0'], p['voz'][0], p['voz'][1]
    textos = TEXTOS[p['id']]
    ini, fim = a - 0.25, b + 0.25
    wav = f"transcripts/falas/_{p['id']}.wav"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{ini:.3f}', '-i', src, '-t', f'{fim - ini:.3f}', '-map', '0:a:0', '-ac', '1', '-ar', '16000', wav], check=True)
    ws = [(ini + x0, ini + x1, norm(w)) for x0, x1, w in transcreve(wav, ' '.join(textos))[0]]
    ws = [w for w in ws if w[2]]
    n_alvo = sum(len([w for w in t.split() if norm(w)]) for t in textos)
    if len(ws) < 0.8 * n_alvo:   # Whisper engoliu parte: tenta de novo sem prompt
        ws2 = [(ini + x0, ini + x1, norm(w)) for x0, x1, w in transcreve(wav)[0]]
        ws2 = [w for w in ws2 if w[2]]
        if len(ws2) > len(ws): ws = ws2
    if len(ws) < 0.8 * n_alvo:
        print('  !! o Whisper nao pegou todas as palavras deste plano; confira esses blocos na re-transcricao do final')
    # pausas reais
    e = energia(src, ini, fim); piso = np.percentile(e, 8); pico = np.percentile(e, 97); on = e > piso + 0.33 * (pico - piso)
    gaps = []; k = 0
    while k < len(on):
        if not on[k]:
            j = k
            while j < len(on) and not on[j]: j += 1
            if j - k >= 6: gaps.append((ini + k * 0.01, ini + j * 0.01))
            k = j
        else: k += 1
    voz = [ini + k * 0.01 for k in range(len(on)) if on[k]]
    v0, v1 = (voz[0], voz[-1] + 0.01) if voz else (a, b)
    # casa as palavras dos blocos com as do Whisper, na ordem
    alvo = [(bi, norm(w)) for bi, t in enumerate(textos) for w in t.split() if norm(w)]
    j = 0; inicio_bloco = {}
    for bi, w in alvo:
        for k in range(j, min(j + 4, len(ws))):
            if ws[k][2] == w or (len(w) > 3 and (ws[k][2].startswith(w[:4]) or w.startswith(ws[k][2][:4]))):
                if bi not in inicio_bloco: inicio_bloco[bi] = ws[k][0]
                j = k + 1; break
    blocos = []
    for bi in range(len(textos)):
        if bi == 0: blocos.append([max(a - 0.02, v0 - 0.02), None, textos[0]]); continue
        t = inicio_bloco.get(bi)
        if t is None: t = blocos[-1][0] + 0.8; print('  !! sem casamento:', textos[bi])
        # pausa longa (>=150 ms) vale ate 0,45 s do ponto do Whisper; pausa curta so ate 0,2 s
        perto = [g for g in gaps if g[0] > blocos[-1][0] + 0.2 and
                 (g[0] - (0.45 if g[1] - g[0] >= 0.15 else 0.2)) <= t <= (g[1] + (0.45 if g[1] - g[0] >= 0.15 else 0.2))]
        if perto:
            g = min(perto, key=lambda g: abs((g[0] + g[1]) / 2 - t) - 0.3 * (g[1] - g[0]))
            t = g[1] - 0.03   # troca no fim da pausa, logo antes da palavra
        else:
            t = t - 0.05
        blocos[-1][1] = t; blocos.append([t, None, textos[bi]])
    blocos[-1][1] = v1 + 0.05
    res[p['id']] = [[round(x, 3), round(y, 3), txt] for x, y, txt in blocos]   # tempo absoluto no trecho
    print(p['id'], '| whisper:', ' '.join(f'{w[2]}@{w[0] - t0:.2f}' for w in ws))
    for x, y, txt in res[p['id']]: print(f'    {x - t0:5.2f}-{y - t0:5.2f}  {txt}')
json.dump(res, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
