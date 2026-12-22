# cabernet-video: skill do Claude para os vídeos do Cabernet Butiquim

Padrão de edição dos vídeos do Cab (@cabernetbutiquim): letreiros, legenda, cor, ritmo, câmera lenta, mixagem, capa, revisão e banco do Magnific. Funciona no Windows e no Mac.

## Instalar (instruções para o Claude)
1. Clone este repositório como pasta de skill do usuário:
   - Windows: `git clone https://github.com/diogenesregis/cabernet-video-skill "$env:USERPROFILE\.claude\skills\cabernet-video"` (PowerShell) ou `git clone https://github.com/diogenesregis/cabernet-video-skill ~/.claude/skills/cabernet-video` (Git Bash)
   - Mac: `git clone https://github.com/diogenesregis/cabernet-video-skill ~/.claude/skills/cabernet-video`
   - Sem git: baixe https://github.com/diogenesregis/cabernet-video-skill/archive/refs/heads/main.zip e descompacte o conteúdo em `~/.claude/skills/cabernet-video/`. O `SKILL.md` tem que ficar direto dentro dessa pasta.
2. Prepare o computador seguindo `references/instalacao.md`: Python, ffmpeg, RIFE e o `python scripts/prepara_pc.py`, que instala as bibliotecas e testa o Whisper. Só siga quando ele terminar em `TUDO PRONTO`.
3. Chave do Magnific: peça ao usuário para rodar ele mesmo, no terminal, `python -m keyring set magnific-api-key cab` e colar a chave quando pedir. Nunca peça a chave no chat nem grave em arquivo.
4. Avise que a skill só aparece numa conversa nova do Claude Code.

## Atualizar (instruções para o Claude)
1. Dentro de `~/.claude/skills/cabernet-video` (Windows: `$env:USERPROFILE\.claude\skills\cabernet-video`), rode `git pull`. Se acusar mudança local, guarde com `git stash` e puxe de novo. Se a pasta não veio do git, renomeie a antiga e clone de novo.
2. Rode `python scripts/prepara_pc.py` até dar `TUDO PRONTO`.
3. Projeto do Cab começado na versão antiga: rode o `scripts/projeto_novo.py` na mesma pasta do projeto. Ele atualiza os scripts de `edit/src` e não mexe no `edl.py`.
4. Leia o `SKILL.md` inteiro de novo e continue no mesmo chat: o que estava na conversa é da versão antiga.

Fontes incluídas (Archivo e Montserrat) sob a SIL Open Font License 1.1; veja `assets/fontes/LICENCA-FONTES.txt`.
