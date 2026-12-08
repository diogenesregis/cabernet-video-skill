# Correcao de cor por plano: ajusta curva de tons (percentis de luma), equilibrio de cor por faixa e saturacao
# em direcao ao visual dos Reels do Cabernet (Vinho na calcada / Couve-flor). Gera um .cube por plano.
import sys, json, numpy as np
from scipy.interpolate import PchipInterpolator
sys.path.insert(0, 'src')
from cor import quadros, stats
LW = np.array([0.2126, 0.7152, 0.0722])
ALVO = {'luma': [0.008, 0.045, None, None, 0.88], 'sat': 0.50, 'RB': {'sombras': 0.06, 'meios': 0.20, 'luzes': 0.15}, 'G': {'sombras': -0.012, 'meios': -0.008, 'luzes': 0.0}}
def mascaras(y):
    s = np.clip(1 - y / 0.3, 0, 1) ** 1.5
    l = np.clip((y - 0.55) / 0.4, 0, 1) ** 1.2
    m = np.clip(1 - s - l, 0, 1)
    return s, m, l
def aplica(rgb, p):
    y = rgb @ LW
    yc = np.clip(p['curva'](np.clip(y, 0, 1)), 0, 1)
    k = np.where(y > 1e-4, yc / np.maximum(y, 1e-4), 1.0)
    out = rgb * k[..., None]
    out = np.where((y < 1e-4)[..., None], yc[..., None], out)
    # equilibrio por faixa (depois da curva)
    y2 = out @ LW
    s, m, l = mascaras(y2)
    dR = p['dRB']['sombras'] * s + p['dRB']['meios'] * m + p['dRB']['luzes'] * l
    dG = p['dG']['sombras'] * s + p['dG']['meios'] * m + p['dG']['luzes'] * l
    out = out + np.stack([dR / 2 - dG / 3, dG * 2 / 3, -dR / 2 - dG / 3], -1)
    y3 = out @ LW
    out = y3[..., None] + p['sat'] * (out - y3[..., None])
    # rolagem suave das altas pra nao estourar
    out = np.where(out > 0.92, 0.92 + (1 - np.exp(-(out - 0.92) / 0.08)) * 0.08, out)
    return np.clip(out, 0, 1)
def ajusta(src, ini, fim, alvo_meio=None, alvo_alto=None, forca=1.0, extra=None, sat=None):
    ims = quadros(src, ini, fim, n=6, w=320)
    st = stats(ims)
    L = st['luma']
    t50 = alvo_meio if alvo_meio is not None else float(np.clip(0.55 * L[2] + 0.45 * 0.26, 0.16, 0.42))
    t90 = alvo_alto if alvo_alto is not None else float(np.clip(0.5 * L[3] + 0.5 * 0.62, 0.45, 0.8))
    tgt = [ALVO['luma'][0], ALVO['luma'][1], t50, t90, max(ALVO['luma'][4], t90 + 0.08)]
    xs = [0.0] + L + [1.0]; ys = [0.0] + tgt + [1.0]
    # garante monotonia
    X, Y = [xs[0]], [ys[0]]
    for a, b in zip(xs[1:], ys[1:]):
        if a > X[-1] + 1e-3 and b > Y[-1] + 1e-4:
            X.append(a); Y.append(b)
    p = {'curva': PchipInterpolator(X, Y), 'dRB': {'sombras': 0, 'meios': 0, 'luzes': 0}, 'dG': {'sombras': 0, 'meios': 0, 'luzes': 0}, 'sat': 1.0}
    f = np.concatenate([im.reshape(-1, 3) for im in ims]).astype(np.float32) / 255
    sat_alvo = sat if sat is not None else ALVO['sat']
    for it in range(4):
        g = aplica(f, p)
        y = g @ LW
        s, m, l = mascaras(y)
        for nome, w in (('sombras', s), ('meios', m), ('luzes', l)):
            if w.sum() < 100: continue
            c = (g * w[:, None]).sum(0) / w.sum()
            rb, gg = c[0] - c[2], c[1] - (c[0] + c[2]) / 2
            p['dRB'][nome] += forca * (ALVO['RB'][nome] - rb) * 0.8
            p['dG'][nome] += forca * (ALVO['G'][nome] - gg) * 0.8
        mx, mn = g.max(1), g.min(1); sat_m = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0).mean()
        p['sat'] *= float(np.clip(((sat_alvo) / max(sat_m, 1e-3)) ** 0.8, 0.6, 1.4))
    if extra:
        for k, v in extra.items():
            if k == 'sat': p['sat'] *= v
    return p, st, stats([(aplica(im.reshape(-1, 3).astype(np.float32) / 255, p).reshape(im.shape) * 255).astype(np.uint8) for im in ims])
def cube(p, path, n=33):
    g = np.linspace(0, 1, n)
    b, gg, r = np.meshgrid(g, g, g, indexing='ij')
    rgb = np.stack([r, gg, b], -1).reshape(-1, 3)
    out = aplica(rgb, p)
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(f'LUT_3D_SIZE {n}\n')
        for v in out:
            fh.write('%.6f %.6f %.6f\n' % tuple(v))
if __name__ == '__main__':
    src, ini, fim, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
    p, a, d = ajusta(src, ini, fim)
    cube(p, out)
    print('antes ', json.dumps(a)); print('depois', json.dumps(d))
