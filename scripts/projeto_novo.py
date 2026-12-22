# prepara um projeto novo de video do Cab:  python <pasta_da_skill>/scripts/projeto_novo.py "<pasta do projeto>"
# cria <projeto>/edit (src, fontes, trechos, stock, audio, planos, luts, verify, transcripts, capa, previa, antigos) e <projeto>/POSTAR,
# copia os scripts e as fontes da skill e, no Mac, compila o interpolador de quadros. Nao apaga nada que ja exista.
import sys, os, shutil, subprocess, platform
SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
proj = os.path.abspath(sys.argv[1]); ed = os.path.join(proj, 'edit')
for d in ('src', 'fontes', 'trechos', 'stock', 'audio/musica', 'audio/sfx', 'planos', 'luts', 'verify', 'transcripts/falas', 'capa', 'previa', 'antigos'):
    os.makedirs(os.path.join(ed, d), exist_ok=True)
os.makedirs(os.path.join(proj, 'POSTAR'), exist_ok=True)
src = os.path.join(SK, 'scripts')
for n in os.listdir(src):
    a, b = os.path.join(src, n), os.path.join(ed, 'src', n)
    if n in ('projeto_novo.py', 'prepara_pc.py', '__pycache__'): continue
    if n == 'edl_modelo.py':
        b = os.path.join(ed, 'src', 'edl.py')
        if os.path.exists(b): continue
    if os.path.isdir(a): shutil.copytree(a, b, dirs_exist_ok=True)
    else: shutil.copy2(a, b)
for n in os.listdir(os.path.join(SK, 'assets', 'fontes')):
    shutil.copy2(os.path.join(SK, 'assets', 'fontes', n), os.path.join(ed, 'fontes', n))
if platform.system() == 'Darwin' and not os.path.exists(os.path.join(ed, 'src', 'interp', 'interp')):
    subprocess.run(['sh', os.path.join(ed, 'src', 'interp', 'build_mac.sh')])
print('projeto pronto em', ed)
print('proximo passo: cd "%s"  e seguir o fluxo do SKILL.md (trechos -> edl -> planos -> cor -> legendas -> monta -> revisa)' % ed)
