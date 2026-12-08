# tempos dos blocos de legenda a partir da ENERGIA real da fala (o tempo de palavra do Whisper erra ate 0,5 s):
# divide o tempo de fala em proporcao as silabas de cada bloco e encosta cada fronteira na pausa mais proxima.
import json, os, re, subprocess, hashlib
import numpy as np
CACHE = 'transcripts/legtempo_cache.json'
def energia(src, a, b, sr=16000):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-i', src, '-t', f'{b - a:.3f}', '-map', '0:a:0', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32); w = int(0.01 * sr); n = len(x) // w
    return np.array([20 * np.log10(np.sqrt(np.mean(x[i * w:(i + 1) * w] ** 2)) + 1e-9) for i in range(n)])
def silabas(txt):
    return max(1, len(re.findall(r'[aeiouáéíóúâêôãõàü]+', txt.lower())))
def ilhas(src, a, b):
    e = energia(src, a, b); piso = np.percentile(e, 8); pico = np.percentile(e, 97)
    on = e > piso + 0.33 * (pico - piso)
    seg = []; i = 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j]: j += 1
            seg.append([a + i * 0.01, a + j * 0.01]); i = j
        else: i += 1
    out = []
    for s in seg:   # junta buracos menores que 90 ms
        if out and s[0] - out[-1][1] < 0.09: out[-1][1] = s[1]
        else: out.append(s)
    return [s for s in out if s[1] - s[0] >= 0.04]
def blocos(src, a, b, textos):
    k = hashlib.md5(json.dumps([src, a, b, textos]).encode()).hexdigest()
    cache = json.load(open(CACHE, encoding='utf-8')) if os.path.exists(CACHE) else {}
    if k in cache: return cache[k]
    il = ilhas(src, a, b)
    fala = sum(s[1] - s[0] for s in il)
    def t_de(sf):   # tempo de fala acumulado -> tempo real
        acc = 0.0
        for s in il:
            d = s[1] - s[0]
            if acc + d >= sf: return s[0] + (sf - acc)
            acc += d
        return il[-1][1]
    pausas = [(il[i][1], il[i + 1][0]) for i in range(len(il) - 1)]
    sil = [silabas(t) for t in textos]; tot = sum(sil)
    fronteiras = []; acc = 0
    for s in sil[:-1]:
        acc += s; t = t_de(fala * acc / tot)
        perto = [p for p in pausas if abs((p[0] + p[1]) / 2 - t) < 0.35]
        if perto:
            p = min(perto, key=lambda p: abs((p[0] + p[1]) / 2 - t)); fronteiras.append((p[0], p[1]))
        else:
            fronteiras.append((t, t))
    ini = [il[0][0]] + [fr[1] for fr in fronteiras]
    fim = [fr[0] for fr in fronteiras] + [il[-1][1]]
    res = [[round(x, 3), round(y, 3), t] for x, y, t in zip(ini, fim, textos)]
    cache[k] = res; json.dump(cache, open(CACHE, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    return res
