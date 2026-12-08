# cabernet-video: skill do Claude para os vídeos do Cabernet Butiquim

Padrão de edição dos vídeos do Cab (@cabernetbutiquim): letreiros, legenda, cor, ritmo, câmera lenta, mixagem, capa, revisão e banco do Magnific. Funciona no Windows e no Mac.

## Instalar (instruções para o Claude)
1. Clone este repositório como pasta de skill do usuário:
   - Windows: `git clone https://github.com/diogenesregis/cabernet-video-skill "$env:USERPROFILE\.claude\skills\cabernet-video"` (PowerShell) ou `git clone https://github.com/diogenesregis/cabernet-video-skill ~/.claude/skills/cabernet-video` (Git Bash)
   - Mac: `git clone https://github.com/diogenesregis/cabernet-video-skill ~/.claude/skills/cabernet-video`
   - Sem git: baixe https://github.com/diogenesregis/cabernet-video-skill/archive/refs/heads/main.zip e descompacte o conteúdo em `~/.claude/skills/cabernet-video/`. O `SKILL.md` tem que ficar direto dentro dessa pasta.
2. Prepare o computador seguindo `references/instalacao.md`: Python, ffmpeg, bibliotecas, Whisper e RIFE no Windows.
3. Chave do Magnific: peça ao usuário para rodar ele mesmo, no terminal, `python -m keyring set magnific-api-key cab` e colar a chave quando pedir. Nunca peça a chave no chat nem grave em arquivo.
4. Avise que a skill só aparece numa conversa nova do Claude Code.

## Atualizar
`git -C ~/.claude/skills/cabernet-video pull` (Windows: `git -C "$env:USERPROFILE\.claude\skills\cabernet-video" pull`).

Fontes incluídas (Archivo e Montserrat) sob a SIL Open Font License 1.1; veja `assets/fontes/LICENCA-FONTES.txt`.
