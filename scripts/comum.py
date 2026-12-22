# utilidades comuns, Windows e Mac: fonte das folhas de conferencia, chave do Magnific, Whisper local,
# camera lenta por interpolacao (Mac: VTFrameProcessor | Windows: RIFE | reserva: ffmpeg minterpolate), liberar arquivo do OneDrive
import os, sys, glob, shutil, subprocess, platform, tempfile
WIN = platform.system() == 'Windows'
MAC = platform.system() == 'Darwin'
try:
    sys.stdout.reconfigure(encoding='utf-8'); sys.stderr.reconfigure(encoding='utf-8')
except Exception:
    pass

def fonte_qa(tam):
    """fonte das etiquetas das folhas de conferencia (nao aparece no video)"""
    from PIL import ImageFont
    for f in ('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 'C:/Windows/Fonts/arialbd.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
        if os.path.exists(f): return ImageFont.truetype(f, tam)
    return ImageFont.load_default()

def chave_magnific():
    """chave da API do Magnific SEM gravar em arquivo: variavel MAGNIFIC_API_KEY, ou cofre do sistema
    (Windows: Gerenciador de Credenciais | Mac: Keychain), servico 'magnific-api-key'. Nunca imprimir."""
    k = os.environ.get('MAGNIFIC_API_KEY')
    if k: return k.strip()
    serv = os.environ.get('MAGNIFIC_SERVICO', 'magnific-api-key')
    try:
        import keyring
        for usuario in (os.environ.get('MAGNIFIC_USUARIO', 'cab'), os.environ.get('USERNAME') or os.environ.get('USER') or ''):
            k = keyring.get_password(serv, usuario)
            if k: return k.strip()
    except Exception:
        pass
    if MAC:
        r = subprocess.run(['security', 'find-generic-password', '-s', serv, '-w'], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip(): return r.stdout.strip()
    raise SystemExit("chave do Magnific nao encontrada. Guarde uma vez com:  python -m keyring set magnific-api-key cab  (cola a chave quando pedir)")

_modelo = {}
def transcreve(wav, prompt=None):
    """Whisper local (gratis). Devolve [(inicio, fim, palavra), ...] e o texto. Mac: mlx-whisper; Windows: faster-whisper."""
    try:
        import mlx_whisper
        r = mlx_whisper.transcribe(wav, path_or_hf_repo='mlx-community/whisper-large-v3-mlx', language='pt', word_timestamps=True,
                                   **({'initial_prompt': prompt} if prompt else {}))
        ws = [(x['start'], x['end'], x['word'].strip()) for s in r['segments'] for x in s.get('words', [])]
        return ws, r['text'].strip()
    except ImportError:
        pass
    som = som_16k(wav)
    op = dict(language='pt', word_timestamps=True, initial_prompt=prompt, vad_filter=False)
    try:
        segs = list(_whisper_pc().transcribe(som, **op)[0])
    except Exception as e:
        if _modelo.get('disp') == 'cpu': raise
        # placa NVIDIA sem as bibliotecas da CUDA (cuBLAS/cuDNN): o erro so aparece aqui, na hora de transcrever
        print('a placa de video falhou no Whisper, vai pelo processador:', str(e)[:160], file=sys.stderr)
        segs = list(_whisper_pc(so_cpu=True).transcribe(som, **op)[0])
    ws = [(w.start, w.end, w.word.strip()) for s in segs for w in (s.words or [])]
    return ws, ' '.join(s.text.strip() for s in segs)

def som_16k(arq):
    """som do arquivo lido pelo ffmpeg (mono, 16 kHz, float32), no formato que o faster-whisper aceita direto.
    O faster-whisper 1.2.1 nao abre arquivo com o PyAV 19 (TypeError: open() got an unexpected keyword argument
    'metadata_errors', 22/12/2026); passando o som ja lido, ele nem chama o PyAV."""
    import numpy as np
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', arq, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True)
    som = np.frombuffer(r.stdout, np.float32).copy()
    if not som.size:
        raise SystemExit(f'nao consegui ler o som de {arq}: ' + r.stderr.decode('utf-8', 'replace')[-300:])
    return som

def _whisper_pc(so_cpu=False):
    """modelo do faster-whisper, carregado uma vez: placa NVIDIA se ela responder, senao o processador (int8)."""
    if 'fw' in _modelo and not (so_cpu and _modelo['disp'] != 'cpu'): return _modelo['fw']
    from faster_whisper import WhisperModel
    nome = os.environ.get('WHISPER_MODELO', 'large-v3')
    if not so_cpu:
        try:
            import ctranslate2
            if ctranslate2.get_cuda_device_count():
                _modelo['fw'], _modelo['disp'] = WhisperModel(nome, device='cuda', compute_type='float16'), 'cuda'
                return _modelo['fw']
        except Exception as e:
            print('a placa de video nao abriu o Whisper, vai pelo processador:', str(e)[:160], file=sys.stderr)
    _modelo['fw'], _modelo['disp'] = WhisperModel(nome, device='cpu', compute_type='int8'), 'cpu'
    return _modelo['fw']

def fps_de(src):
    s = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', src],
                       capture_output=True, text=True).stdout.strip().splitlines()[0].strip().strip(',')
    a, b = (s.split('/') + ['1'])[:2]; return float(a) / float(b)

def _rife():
    for c in (os.environ.get('RIFE', ''), shutil.which('rife-ncnn-vulkan') or '', *glob.glob('ferramentas/rife*/rife-ncnn-vulkan*'),
              *glob.glob(os.path.expanduser('~/rife*/rife-ncnn-vulkan*'))):
        if c and os.path.exists(c): return c
    return None

def tira_pretos(arq, limite=0.35):
    """O interp do Mac as vezes devolve o 1o quadro PRETO e o 2o misturado com o preto (P2 do Cab, 17/12/2026: piscada
    preta no corte dos drinks). Corta do comeco os quadros bem mais escuros que o resto. O trecho de entrada ja vem com
    0,25 s de sobra, entao a contagem de quadros continua fechando. Devolve quantos cortou."""
    import numpy as np
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', arq, '-vf', 'scale=64:112', '-frames:v', '10', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True)
    a = np.frombuffer(r.stdout, np.uint8)
    if a.size < 64 * 112 * 5: return 0
    m = a[:a.size // (64 * 112) * 64 * 112].reshape(-1, 64 * 112).mean(1)
    ref = float(np.median(m[3:]))
    k = 0
    while k < 4 and m[k] < ref * (1 - limite): k += 1
    if k:
        tmp = arq + '.tmp.mov'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', arq, '-vf', f"select='gte(n,{k})',setpts=N/(30000/1001)/TB", '-r', '30000/1001',
                        '-an', '-c:v', 'libx264', '-preset', 'fast', '-crf', '8', '-pix_fmt', 'yuv420p', tmp], check=True)
        os.replace(tmp, arq)
    return k
def interpola(src1, src2, fator, n_saida):
    """gera src2 (29,97 qps) com n_saida quadros a partir de src1, criando quadros intermediarios.
    fator = quadros de saida por quadro de entrada (2,0 = camera lenta 50%; 1,25 = 24->29,97 sem engasgo)."""
    modo = os.environ.get('CAB_INTERP', '')
    mac_bin = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'interp', 'interp')
    if (modo in ('', 'mac')) and MAC and os.path.exists(mac_bin):
        r = subprocess.run([mac_bin, src1, src2, f'{fator:.5f}'], capture_output=True, text=True)
        if r.returncode == 0: return 'VTFrameProcessor'
        print('interp do Mac falhou, tentando outro:', r.stderr[-300:])
    rife = _rife() if modo in ('', 'rife') else None
    if rife:
        tmp = tempfile.mkdtemp(prefix='cab_rife_')
        ent, sai = os.path.join(tmp, 'in'), os.path.join(tmp, 'out'); os.makedirs(ent); os.makedirs(sai)
        subprocess.run(['ffmpeg', '-v', 'error', '-i', src1, os.path.join(ent, '%08d.png')], check=True)
        r = subprocess.run([rife, '-i', ent, '-o', sai, '-n', str(int(n_saida) + 2), '-m', os.environ.get('RIFE_MODELO', 'rife-v4.6'), '-f', '%08d.png'],
                           capture_output=True, text=True, cwd=os.path.dirname(rife))
        if r.returncode == 0 and len(os.listdir(sai)) >= n_saida:
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30000/1001', '-i', os.path.join(sai, '%08d.png'),
                            '-c:v', 'libx264', '-preset', 'fast', '-crf', '8', '-pix_fmt', 'yuv420p', src2], check=True)
            shutil.rmtree(tmp, ignore_errors=True)
            return 'RIFE'
        print('RIFE falhou, usando o ffmpeg:', (r.stderr or '')[-300:])
        shutil.rmtree(tmp, ignore_errors=True)
    # reserva: ffmpeg (mais artefato em movimento rapido; serve pra plano curto e lento)
    sfps = fps_de(src1)
    alvo = sfps * fator   # quadros por segundo do tempo original
    vf = f"minterpolate=fps={alvo:.5f}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,setpts=PTS*{alvo / 29.97003:.6f},fps=30000/1001"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src1, '-vf', vf, '-frames:v', str(int(n_saida) + 2), '-c:v', 'libx264', '-preset', 'fast',
                    '-crf', '8', '-pix_fmt', 'yuv420p', src2], check=True)
    return 'ffmpeg-minterpolate'

def liberar_nuvem(path):
    """devolve o original pro OneDrive (libera o disco) sem apagar nada. Mac: evict compilado | Windows: attrib +U -P"""
    try:
        if WIN:
            subprocess.run(['attrib', '+U', '-P', path], capture_output=True)
        elif MAC:
            b = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'evict', 'evict')
            if os.path.exists(b): subprocess.run([b, path], capture_output=True)
    except Exception:
        pass
