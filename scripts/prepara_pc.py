# -*- coding: utf-8 -*-
"""Prepara e confere o computador pra skill do Cab (uma vez, e de novo quando a skill atualizar).
Instala as bibliotecas que faltam, confere o ffmpeg e a chave do Magnific (sem mostrar) e testa o Whisper de verdade,
com um som inventado numa pasta com acento. Termina em TUDO PRONTO ou diz o que falta e o comando que resolve.
uso: python <skill>/scripts/prepara_pc.py"""
import os, sys, shutil, importlib, importlib.util, platform, subprocess, tempfile
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
MAC = sys.platform == 'darwin'
falta = []
def ok(c, s, resolve=''):
    print(('ok    ' if c else 'FALTA ') + s + ('' if c else f'  ->  {resolve}'), flush=True)
    if not c: falta.append(s)
    return c

print(f'{platform.system()} {platform.machine()}, Python {platform.python_version()} ({sys.executable})')
ok(sys.version_info >= (3, 10), 'Python 3.10 ou mais novo', 'winget install Python.Python.3.12   (feche e abra o terminal)')
libs = {'numpy': 'numpy', 'scipy': 'scipy', 'PIL': 'pillow', 'keyring': 'keyring'}
if not MAC: libs['faster_whisper'] = 'faster-whisper'
pip = [p for m, p in libs.items() if importlib.util.find_spec(m) is None]
if pip: print('instalando:', ', '.join(pip), flush=True); subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', *pip])
importlib.invalidate_caches()
for m, p in libs.items(): ok(importlib.util.find_spec(m) is not None, f'biblioteca {p}', f'{sys.executable} -m pip install {p}')

if ok(bool(shutil.which('ffmpeg') and shutil.which('ffprobe')), 'ffmpeg e ffprobe', 'winget install Gyan.FFmpeg   (feche e abra o terminal)' if os.name == 'nt' else 'brew install ffmpeg'):
    le = lambda o: subprocess.run(['ffmpeg', '-hide_banner', o], capture_output=True, text=True, encoding='utf-8', errors='replace').stdout.split()
    fs, cods = le('-filters'), le('-encoders')
    sem = [f for f in ('zscale', 'minterpolate', 'ebur128', 'loudnorm', 'acompressor') if f not in fs] + ([] if 'libx264' in cods else ['libx264'])
    ok(not sem, 'ffmpeg completo (zscale e libx264)', f'este ffmpeg nao tem {sem}: instale o completo (winget install Gyan.FFmpeg)')

base = not falta                                    # o Whisper so precisa das bibliotecas e do ffmpeg
import comum
try: comum.chave_magnific(); ok(True, 'chave do Magnific guardada no cofre do sistema')
except SystemExit: ok(False, 'chave do Magnific', 'a PROPRIA pessoa roda no terminal: python -m keyring set magnific-api-key cab  (e cola a chave; nunca no chat)')
if not MAC:
    print(('ok    ' if comum._rife() else 'aviso ') + 'RIFE pra camera lenta' + ('' if comum._rife() else ' (opcional: sem ele vai o ffmpeg; ver references/instalacao.md, passo 4)'))

if MAC and importlib.util.find_spec('mlx_whisper') is None:
    ok(False, 'mlx-whisper neste Python', 'no Mac o Whisper roda pelo python do ~/whisper-venv (references/instalacao.md)')
elif base:                                          # Whisper de verdade, com um som inventado
    import wave, numpy as np
    d = tempfile.mkdtemp(prefix='cab ação '); wav = os.path.join(d, 'teste.wav')
    t = np.arange(96000) / 48000; x = (0.2 * np.sin(2 * np.pi * 220 * t) * (np.sin(2 * np.pi * 2 * t) > 0) * 32767).astype(np.int16)
    with wave.open(wav, 'w') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes(x.tobytes())
    print('testando o Whisper (na 1a vez ele baixa o modelo, ~3 GB) ...', flush=True)
    try:
        comum.transcreve(wav)
        ok(True, 'Whisper' + ('' if MAC else ' pela placa de video' if comum._modelo.get('disp') == 'cuda' else ' pelo processador'))
    except Exception as e:
        ok(False, 'Whisper', f'{type(e).__name__}: {str(e)[:300]}')
    shutil.rmtree(d, ignore_errors=True)
print('\nTUDO PRONTO' if not falta else '\nAINDA FALTA: ' + '; '.join(falta))
sys.exit(bool(falta))
