# Instalação (uma vez por computador)

Peça ao Claude: "prepara meu computador pra skill cabernet-video". Ele segue esta lista. Tudo é gratuito.

## Windows 10/11
1. **Python 3.11 ou mais novo:** `winget install Python.Python.3.12`. Depois feche e abra o terminal.
2. **ffmpeg completo:** `winget install Gyan.FFmpeg`. Confira com `ffmpeg -version`; precisa ter `zscale` e `libx264`.
3. **Bibliotecas e teste:** `python "%USERPROFILE%\.claude\skills\cabernet-video\scripts\prepara_pc.py"` (no Git Bash: `python ~/.claude/skills/cabernet-video/scripts/prepara_pc.py`).
   - Instala o que falta (`numpy scipy pillow keyring faster-whisper`), confere o ffmpeg e a chave do Magnific e testa o Whisper de verdade. Só siga quando terminar em `TUDO PRONTO`; se disser `FALTA`, a linha traz o comando que resolve.
   - Com placa NVIDIA, o Whisper usa a placa (bem mais rápido). Se a placa não abrir, ou se faltarem as bibliotecas da CUDA, ele cai sozinho pro processador; basta, porque os trechos são curtos.
   - O modelo `large-v3` (~3 GB) baixa sozinho no primeiro uso.
   - O som vai pro Whisper já lido pelo ffmpeg: o faster-whisper 1.2.1 não abre arquivo com o PyAV 19 (erro `metadata_errors`, 22/12/2026).
4. **Câmera lenta com quadros novos (recomendado):** baixe o **RIFE** (`rife-ncnn-vulkan`, versão Windows, grátis) na página oficial do projeto no GitHub (nihui/rife-ncnn-vulkan, aba Releases). Descompacte em `C:\ferramentas\rife` e crie a variável de ambiente `RIFE=C:\ferramentas\rife\rife-ncnn-vulkan.exe`. Sem o RIFE, os scripts usam o ffmpeg, que gera mais artefato em movimento rápido.
5. **Chave do Magnific:** `python -m keyring set magnific-api-key cab` e cole a chave quando pedir. Ela fica no Gerenciador de Credenciais do Windows.
6. **Acentos no terminal:** se aparecer caractere estranho, rode `setx PYTHONUTF8 1` e abra o terminal de novo.
7. **OneDrive:** os brutos podem ficar "só online". O `trechos.py` baixa ao ler e, com `--liberar`, devolve pra nuvem.

No Windows use `python`, não `python3`. Variável de ambiente no PowerShell: `$env:REEL=1; python src/planos.py`. No Git Bash, que o Claude Code usa: `REEL=1 python src/planos.py`.

## Mac (Apple Silicon)
1. **ffmpeg:** `brew install ffmpeg`. **Python:** o do sistema (`python3`) com `python3 -m pip install --user numpy scipy pillow keyring`.
2. **Whisper rápido:** num ambiente separado, `python3 -m venv ~/whisper-venv && ~/whisper-venv/bin/pip install mlx-whisper numpy scipy pillow keyring`. Rode o `tempos_leg.py` e o `retranscreve.py` com esse python.
3. **Câmera lenta da Apple (VTFrameProcessor, macOS 15.4+):** o `projeto_novo.py` compila sozinho (`src/interp/build_mac.sh`, precisa do Xcode Command Line Tools).
4. **Chave do Magnific:** `python3 -m keyring set magnific-api-key cab`, ou o item `magnific-api-key` que já exista no Keychain.

## Fontes
Archivo e Montserrat Regular vêm na skill (`assets/fontes`, licença livre OFL). O `projeto_novo.py` copia as duas pra cada projeto; não precisa instalar no sistema. O emoji da capa usa o emoji colorido do sistema (Apple no Mac, Segoe no Windows).

## Teste rápido
```
python <pasta-da-skill>/scripts/projeto_novo.py "C:\Videos\CAB TESTE"
cd "C:\Videos\CAB TESTE\edit"
python src/magnific.py musica "samba"
```
Os resultados de busca do Magnific aparecem na tela. Se aparecerem, está tudo pronto (o `prepara_pc.py` já testou o Whisper).
