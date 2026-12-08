# MODELO DE LINHA DO TEMPO (edl.py) dos Reels do Cabernet Butiquim. Copiado pra edit/src/edl.py pelo projeto_novo.py.
# Os 3 blocos REEL abaixo sao os Reels de Natal 2026 APROVADOS, deixados como exemplo: troque pelos do projeto novo.
# Rodar sempre de dentro de edit/:   REEL=1 python src/planos.py   (Windows PowerShell: $env:REEL=1; python src/planos.py)
#
# FUNCOES
#   plano(nome, dur, src=, t0=, ...)  plano sem som direto (b-roll, banco, foto). t0 = onde comeca no arquivo.
#       vel=3.0               acelerado (com borrado de movimento)            lento=True, vel=0.5   camera lenta 50% com quadros novos
#       lento=True, vel=1.0   banco 24/25 qps -> 29,97 sem engasgo              foto=True             foto parada com zoom lento
#       zoom=(z0, z1)         zoom do inicio ao fim (2.0 = recorte 2x do 4K)  ancora_x / ancora_y   onde fica o recorte (0 a 1)
#       cx / cy               onde cortar um 16:9 pra virar 9:16 (0 a 1)        pan=(dx, dy)          recorte acompanha camera que desliza
#       cor=dict(alvo_meio=0.22, alvo_alto=0.58, sat=0.48, forca=0.5)          banco claro desce pro escuro quente do Cab
#   falado(nome, src, t0, a, b, cauda, textos, ate=grade, pre_max=)  plano com a fala dele: fala real de a a b (tempo do arquivo),
#       cauda <= 0.14 (o rosto sai quando a fala acaba), textos = blocos de legenda (1 linha cada), ate = corta na batida da trilha
#   em(plano, t_do_arquivo)  tempo de saida de um momento do arquivo     grade(periodo, ref)  batidas da trilha (ref = uma batida)
#   L(linha1, linha2, ...)   linhas do letreiro: cada linha = [(palavra, B), (palavra, R)]   B = creme  R = vermelho (1 palavra/expressao)
# LETREIROS: (inicio, fim, estilo, linhas, extra)   estilos: 'larga' (frase, Archivo Expanded, palavra a palavra, alinhado a esquerda)
#   'cond' (Archivo Condensed centralizado)  'bate' (1-2 palavras gigantes)   extra: tam, topo, yc, cx, alinh, pop,
#   escurece=(y0, y1, opacidade, 'topo'|'base'|'banda')  -> sombra SUAVE do fundo atras do texto (nunca sombra na letra)
# MUSICA: dict(src, m=tempo na musica, ini, fim, freia=0.42 -> para como disco travando)   abaixa sozinha sob a fala
# SFX: dict(src, t, a, dur, lufs, vel, corte)
#
# EXEMPLO (Natal 2026):
#  1 "O presente que todo mundo ama"   2 "Qual vinho levar pra ceia?"   3 "Amigo secreto? Vinho resolve"
import os, sys
sys.path.insert(0, 'src')
from legtempo import blocos
FPS = 30000 / 1001
REEL = os.environ.get('REEL', '3')
VERSAO = 'R' + REEL
def f(t): return int(round(t * FPS))
def q(t): return f(t) / FPS
B, R = (249, 246, 242), (214, 58, 48)
T = 'trechos/'
C07, C09, C13, C14, C10, C11, C12 = (T + x for x in ('C5007_20_205.mov', 'C5009_0_50.mov', 'C5013_0_46.4.mov', 'C5014_25_39.mov', 'C5010_9_19.mov', 'C5011_0_19.4.mov', 'C5012_0_16.4.mov'))
S = lambda i: f'stock/{i}.mp4'
PLANOS, LETREIROS, LEGENDAS, MUSICA, SFX = [], [], [], [], []
TEXTOS = {}
import json as _json
_TL = _json.load(open('transcripts/legendas_tempos.json', encoding='utf-8')) if os.path.exists('transcripts/legendas_tempos.json') else {}
_t = [0.0]
def plano(nome, dur, **kw):
    ini = q(_t[0]); fim = q(_t[0] + dur)
    p = dict(id=f'R{REEL}_{nome}', ini=ini, fim=fim, **kw); PLANOS.append(p); _t[0] = fim
    return p
def falado(nome, src, t0, a, b, cauda, textos=None, ate=None, pre_max=0.45, **kw):
    """plano com som direto: fala real em [a,b] (tempo do trecho). Legenda por blocos alinhados a energia.
    Com ate=grade: o corte cai na batida; a sobra vira pre-roll (ele calado antes de falar), nao rosto parado depois."""
    dur = (b - t0) + cauda
    if ate:
        alvo = ate(_t[0] + dur); extra = alvo - (_t[0] + dur)
        usa = min(extra, max(0.0, pre_max - (a - t0)))
        t0 -= usa; dur = alvo - _t[0]
    p = plano(nome, dur, src=src, t0=t0, voz=(a, b), **kw)
    if textos:
        TEXTOS[p['id']] = textos
        fixos = _TL.get(p['id'])   # tempos do Whisper do proprio plano encaixados nas pausas (src/tempos_leg.py)
        if fixos and [x[2] for x in fixos] == textos:
            bl = [(x, y, txt) for x, y, txt in fixos]
        else:
            bl = blocos(src, a - 0.06, b + 0.06, textos)
        for x, y, txt in bl:
            LEGENDAS.append([p['ini'] + x - t0, p['ini'] + y - t0, txt, p['fim']])
    return p
def em(p, a):   # tempo do trecho -> tempo de saida, dentro do plano p (velocidade normal)
    return p['ini'] + a - p['t0']
def grade(periodo, ref):   # proxima batida >= t, numa grade que passa por ref (tempo de saida)
    import math
    return lambda t: ref + math.ceil((t - ref) / periodo - 1e-6) * periodo
L = lambda *linhas: [list(l) for l in linhas]

if REEL == '3':
    P = 60 / 122.73                       # Swingin' Celebration
    A = falado('A_embrulhar', C07, 43.38, 43.54, 45.18, 0.12, ['Embrulhar a garrafa', 'é difícil demais, né?'])
    t_luta = A['fim']; bat = grade(P, t_luta)
    l1 = plano('L1_luta', 2 * P, src=C07, t0=63.6, vel=3.0, zoom=(1.0, 1.04))
    l2 = plano('L2_luta', 2 * P, src=C07, t0=66.55, vel=3.0, zoom=(1.0, 1.04))
    l3 = plano('L3_luta', 2 * P, src=C07, t0=69.5, vel=3.0, zoom=(1.0, 1.04))
    Bp = falado('B_acertar', C07, 79.22, 79.34, 82.06, 0.12, ['Mas acertar o presente', 'de final de ano?', 'Ficou fácil.'], ate=bat)
    rv = plano('V_pronto', 3 * P, src=C07, t0=99.62, lento=True, vel=0.5, zoom=(1.0, 1.05))
    Cp = falado('C_amigo', C07, 166.44, 166.56, 169.90, 0.12)
    Dp = falado('D_agrada', C07, 179.12, 179.26, 180.36, 0.12, zoom=(1.34, 1.38), ancora_x=0.10, ancora_y=0.90)
    Ep = falado('E_cta', C09, 6.84, 6.96, 13.54, 0.14, ['Aqui no Cab a gente te ajuda', 'a escolher o vinho,', 'com um preço que cabe', 'no seu bolso.', 'E ele já sai assim,', 'embrulhadinho,', 'pronto pra você entregar.'])
    Z = plano('Z_sacola', 3.55, src=C09, t0=15.30, lento=True, vel=0.73, zoom=(2.5, 2.5), ancora_x=0.786, ancora_y=0.603, pan=(120, -130))   # a garrafa ja na sacola do Cab (continua o plano E, sem rosto)
    FIM = Z['fim']
    LETREIROS += [
     (l1['ini'], l1['fim'], 'bate', L([('3', B), ('MIN', B)])),
     (l2['ini'], l2['fim'], 'bate', L([('8', B), ('MIN', B)])),
     (l3['ini'], l3['fim'], 'bate', L([('15', R), ('MIN', R)])),
    ]
    # lista falada, linha a linha no tempo da fala (sem legenda neste plano: o letreiro e a legenda)
    lista = [(166.56, 'AMIGO SECRETO,'), (167.62, 'SOGRO,'), (168.56, 'AQUELA TIA'), (169.10, 'QUE TEM TUDO.')]
    for k, (a, txt) in enumerate(lista):
        LETREIROS.append((em(Cp, a) - 0.04, Cp['fim'], 'cond', [[(w, B) for w in txt.split()]], {'tam': 118, 'topo': 1000 + k * 124, 'pop': 0.18}))
    LETREIROS.append((em(Dp, 179.26) - 0.04, Dp['fim'], 'cond', L([('VINHO', B), ('AGRADA', B)], [('TODO', R), ('MUNDO.', R)]), {'tam': 150, 'topo': 1150}))
    LETREIROS.append((Z['ini'] + 0.50, Z['fim'], 'cond', L([('AMIGO', B), ('SECRETO?', B)], [('VINHO', B), ('RESOLVE.', R)]), {'tam': 150, 'topo': 215, 'escurece': (0, 860, 0.66, 'topo')}))
    # trilha: entra no corte da luta, para como disco travando antes da fala B, volta no "pronto"
    MUSICA += [dict(src='audio/musica/3075.mp3', m=0.070, ini=t_luta, fim=Bp['ini'], freia=0.42),
               dict(src='audio/musica/3075.mp3', m=0.070 + 6 * P, ini=rv['ini'], fim=FIM)]
    SFX += [dict(src='audio/sfx/2333.mp3', t=t_luta, a=1.2, dur=Bp['ini'] - t_luta - 0.3, lufs=-27, vel=1.35)]

elif REEL == '1':
    P = 60 / 100.23                       # Sorriso no Samba: entra cheia em 1,777 s
    H = plano('H_esquece', 3.95, src=S(10221641), t0=0.05, lento=True, vel=1.0, zoom=(1.0, 1.06), cor=dict(alvo_meio=0.22, alvo_alto=0.55, sat=0.46))
    pop = plano('POP_vinho', 3 * P, src=S(4979838), t0=1.78, cx=0.42, zoom=(1.08, 1.12), cor=dict(alvo_meio=0.20, alvo_alto=0.60, forca=0.5, sat=0.50))
    bat = grade(P, pop['ini'])
    F = falado('F_festas', C13, 36.88, 37.02, 41.88, 0.12, ['Com as festas chegando,', 'então fica a dica:', 'vinho é sempre', 'um ótimo presente', 'para quem gosta de celebrar.'], ate=bat)
    ab = plano('ABERTO', 2 * P, src=S(1887873), t0=9.25, lento=True, vel=1.0, cx=0.5, zoom=(1.0, 1.05), cor=dict(alvo_meio=0.18, alvo_alto=0.55, forca=0.5, sat=0.45))
    co = plano('COMPARTILHADO', 2 * P, src=S(855287), t0=4.0, lento=True, vel=1.0, cx=0.5, zoom=(1.0, 1.04), cor=dict(alvo_meio=0.22, alvo_alto=0.58, sat=0.50))
    le = plano('LEMBRADO', 3 * P, src=S(11035681), t0=0.05, lento=True, vel=1.0, cx=0.5, zoom=(1.0, 1.04), cor=dict(alvo_meio=0.24, alvo_alto=0.60, forca=0.6, sat=0.52))
    G = falado('G_passe', C14, 5.60, 5.74, 11.70, 0.12, ['Passe no Cabernet,', 'escolha seus vinhos', 'e garanta seus presentes', 'de final de ano.', 'Estamos esperando por você.'])
    Fp = plano('FIM_presentes', 3.60, src=C14, t0=11.85, lento=True, vel=0.58, zoom=(2.0, 2.10), ancora_x=0.04, ancora_y=0.80)   # garrafas e sacolas do Cab depois da fala, sem rosto
    FIM = Fp['fim']
    GANCHO = (0.12, H['fim'], 'larga', L([('Tem', B), ('presente', B)], [('que', B), ('a', B), ('pessoa', B)], [('usa', B), ('uma', B), ('vez', B)], [('e', B), ('esquece.', R)]), {'tam': 92, 'topo': 250, 'escurece': (0, 900, 0.6, 'topo')})
    LETREIROS += [GANCHO,
     (pop['ini'], pop['fim'], 'bate', L([('E', B), ('TEM', B)], [('VINHO.', R)]), {'yc': 560}),
     (ab['ini'], ab['fim'], 'cond', L([('ABERTO.', B)]), {'tam': 200, 'cx': 390}),
     (co['ini'], co['fim'], 'cond', L([('COMPARTILHADO.', B)]), {'tam': 200}),
     (le['ini'], le['fim'], 'cond', L([('LEMBRADO.', R)]), {'tam': 200, 'yc': 420}),
     (Fp['ini'] + 0.50, Fp['fim'], 'cond', L([('PASSA', B), ('AQUI', B), ('OU', B)], [('CHAMA', B), ('NO', B), ('DIRECT!', R)]), {'tam': 140, 'topo': 1110, 'escurece': (960, 1920, 0.62, 'base')}),
    ]
    MUSICA += [dict(src='audio/musica/2647.mp3', m=1.777, ini=pop['ini'], fim=FIM)]
    SFX += [dict(src='audio/sfx/5203.mp3', t=0.0, a=0.0, dur=H['fim'] + 0.02, lufs=-23, corte=True),
            dict(src='audio/sfx/2301.mp3', t=le['ini'] + 0.45, a=0.0, dur=1.0, lufs=-22)]

elif REEL == '2':
    P = 60 / 100.23                       # Crosstown Groove Club
    H = plano('H_mesa', 0.480 + 6 * P, src=S(990832), t0=2.2, lento=True, vel=1.0, cx=0.5, zoom=(1.0, 1.05), cor=dict(alvo_meio=0.24, alvo_alto=0.60, sat=0.48))
    bat = grade(P, 0.480 - 0.0)            # trilha comeca em m=0 no tempo 0
    H2 = falado('H_pensou', C10, 2.62, 3.38, 7.20, 0.12, ['Já pensou em comprar', 'bons vinhos a preço de loja', 'sem sair do seu bar favorito?'], ate=bat, pre_max=1.0, cor=dict(sat=0.48))
    ce = plano('CEIA', 2 * P, src=S(6298296), t0=0.4, lento=True, vel=1.0, cx=0.55, zoom=(1.0, 1.04), cor=dict(alvo_meio=0.22, alvo_alto=0.58, sat=0.52))
    re_ = plano('REVEILLON', 2 * P, src=S(6156433), t0=1.6, lento=True, vel=1.0, cx=0.5, zoom=(1.0, 1.04), cor=dict(alvo_meio=0.22, alvo_alto=0.62, forca=0.5, sat=0.50))
    cf = plano('CONFRA', 2 * P, src=S(9995056), t0=5.82, cx=0.55, zoom=(1.0, 1.04), cor=dict(alvo_meio=0.26, alvo_alto=0.62, sat=0.48))
    I = falado('I_rotulo', C11, 13.58, 13.70, 18.24, 0.12, ['No Cabernet você pode', 'escolher seu rótulo preferido', 'e levar pra casa', 'com preços especiais.'], cor=dict(sat=0.48))
    Fp = plano('FIM_garrafas', 3.60, src=C12, t0=0.20, lento=True, vel=0.5, zoom=(1.8, 1.86), ancora_x=0.5, ancora_y=1.0, cor=dict(sat=0.48))   # as garrafas na mao dele, sem rosto
    FIM = Fp['fim']
    GANCHO = (0.12, H['fim'], 'larga', L([('A', B), ('mesa', B), ('tá', B), ('posta,', B)], [('a', B), ('família', B), ('reunida…', B)], [('só', B), ('falta', B), ('o', B)], [('vinho', R), ('certo.', R)]), {'tam': 92, 'topo': 250, 'escurece': (0, 900, 0.6, 'topo')})
    LETREIROS += [GANCHO,
     (ce['ini'], ce['fim'], 'cond', L([('CEIA', B)]), {'tam': 230, 'escurece': (760, 1260, 0.5, 'banda')}),
     (re_['ini'], re_['fim'], 'cond', L([('RÉVEILLON', B)]), {'tam': 230, 'escurece': (760, 1260, 0.55, 'banda')}),
     (cf['ini'], cf['fim'], 'cond', L([('CONFRA', B), ('DA', B)], [('FIRMA', R)]), {'tam': 200, 'escurece': (700, 1320, 0.55, 'banda')}),
     (Fp['ini'] + 0.50, Fp['fim'], 'cond', L([('VEM', B), ('ESCOLHER', B)], [('COM', B), ('QUEM', B), ('ENTENDE.', R)]), {'tam': 130, 'topo': 1150, 'escurece': (900, 1920, 0.6, 'base')}),
    ]
    MUSICA += [dict(src='audio/musica/4797.mp3', m=0.0, ini=0.0, fim=FIM)]

# legenda: cada bloco fica ate o proximo entrar (se a pausa for curta) e nunca passa do fim do plano
LEGENDAS.sort()
for i, l in enumerate(LEGENDAS):
    prox = LEGENDAS[i + 1][0] if i + 1 < len(LEGENDAS) else 1e9
    l[0] = max(l[0] - 0.04, 0)
    l[1] = min(prox - 0.04 if prox - l[1] < 0.6 else l[1] + 0.30, l[3])
FALAS = [(p['ini'] + p['voz'][0] - p['t0'] - 0.10, p['ini'] + p['voz'][1] - p['t0'] + 0.12) for p in PLANOS if p.get('voz')]
