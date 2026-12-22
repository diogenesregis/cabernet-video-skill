---
name: cabernet-video
description: Edição de vídeos do Cabernet Butiquim (@cabernetbutiquim, "Cab", bar de vinho e comida em BH). Cobre Reels, cortes, capas, legendas, letreiros e trilha no padrão visual aprovado pelo cliente. Letreiro em Archivo, uma palavra vermelha, sem sombra; legenda em Montserrat; imagem escura e quente; câmera lenta sem engasgo; trilha e banco de imagens do Magnific; revisão obrigatória; entrega na pasta POSTAR. Use SEMPRE que o pedido envolver vídeo, Reels, capa, legenda, letreiro, trilha ou corte do Cabernet ou do Cab, mesmo sem citar a skill. Vale também pra ajustar vídeo já entregue, criar versão de teste ou transformar o card da redatora em vídeo.
---

# Vídeos do Cabernet Butiquim

O Cab cuida muito da consistência: cada vídeo novo é comparado com os Reels que já estão no perfil, e o que destoa volta pra ajuste. Tudo nesta skill foi medido nos Reels deles e aprovado em entregas reais: a Confra da Firma (dez/2026) e os 3 Reels de Natal (dez/2026). Siga o padrão à risca na forma e invista a criatividade no conceito: cada Reels pede uma ideia que organize tudo e um dispositivo próprio (ex.: o "3 MIN / 8 MIN / 15 MIN" da luta com o papel de presente). Criatividade aqui é ideia e ritmo, não efeito a mais.

Os scripts rodam no Windows e no Mac. Instalação de uma vez só: `references/instalacao.md`. Depois de instalar ou atualizar a skill, rode `python <skill>/scripts/prepara_pc.py` até dar `TUDO PRONTO`.

## Fluxo de trabalho

Rode tudo de dentro da pasta `edit/` do projeto. No Windows, troque `python3` por `python`. No PowerShell a variável fica `$env:REEL=1;`; no Git Bash, `REEL=1`.

**0. Briefing e conceito (antes de qualquer render).** Leia o card da redatora: CAPA e LEGENDA de cada Reels. Veja quem fala nos brutos e o que cada take diz (passo 2). Para cada Reels, proponha em poucas linhas:
- gancho dos 3 primeiros segundos;
- dispositivo criativo;
- falas escolhidas;
- planos de banco, se precisar;
- fechamento e trilha.

Cada letreiro mostra o que diz: "prato saindo da cozinha" pede a cozinha, "a mesa esperando a gente" pede a mesa vazia. Antes de aceitar os takes que o card indica, monte uma folha de contato da captação inteira (inclusive `NOVOS MATERIAIS`, com os vídeos de celular da cozinha) e confira se o take já apareceu em outro Reels.

Espere o OK antes de editar, porque refazer render custa caro. Numa série, nenhuma fala se repete entre os Reels.

**1. Projeto novo.** Rode `python3 <skill>/scripts/projeto_novo.py "<pasta do projeto>"`. Ele cria `edit/` com os scripts em `edit/src`, as fontes em `edit/fontes` e a pasta `POSTAR/`. O modelo de linha do tempo vai para `edit/src/edl.py` com os 3 Reels de Natal aprovados como exemplo.

**2. Brutos.**
- `ffprobe` em tudo. Os brutos de câmera do Cab são Sony 4K 29,97, vertical por metadado. Os de iPhone vêm em HDR, e o `trechos.py` converte.
- Recorte só os trechos úteis com `python3 src/trechos.py BRUTO INI FIM` (ou `--lista`). Se os originais estão no OneDrive, use `--liberar` pra devolver cada um à nuvem depois do recorte.
- Transcreva com Whisper local (grátis; `comum.transcreve`) e meça o volume de cada take com `python3 src/energia.py TRECHO A B` e o `ebur128` do ffmpeg. Os takes do mesmo dia variam até 10 dB (microfone da câmera × lapela). Prefira o take mais alto e completo.

**3. Banco e trilha (Magnific, grátis).** Busque antes de pensar em gerar qualquer coisa:
- `python3 src/magnific.py video "termo em inglês"` monta uma folha de miniaturas;
- depois `baixa-video ID`. Use o mesmo par pra música (`musica`/`baixa-musica`) e efeito (`efeito`/`baixa-efeito`).

O banco é cheio de "Natal americano" claro; procure cenas escuras e à luz de vela. Gerar música ou efeito gasta crédito: diga o custo e espere o OK. Detalhes e IDs que já funcionaram: `references/magnific.md`.

**4. Linha do tempo (`src/edl.py`).** Um bloco por Reels (`REEL=1`, `2`…). Use as funções já documentadas no topo do arquivo:
- `plano`, `falado`, `grade` (batidas da trilha), `em`, `L`;
- letreiros `larga` / `cond` / `bate`, com `escurece` quando o fundo é claro;
- `MUSICA` e `SFX`.

Meça as batidas da trilha com `python3 src/batidas.py audio/musica/ID.mp3`. Corte as montagens na batida e deixe as falas definirem a duração dos planos falados.

**5. Render.**
```
REEL=1 python3 src/planos.py          # cada plano em 1080x1920, quadro exato (camera lenta com quadros novos)
REEL=1 python3 src/cor_planos.py      # LUT por plano rumo ao visual do Cab + verify/cor_R1.jpg (olhe!)
REEL=1 python3 src/tempos_leg.py      # tempo de cada bloco de legenda (Whisper do plano + pausa real)
REEL=1 python3 src/monta.py cor && REEL=1 python3 src/monta.py camada && REEL=1 python3 src/monta.py audio && REEL=1 python3 src/monta.py final final_R1_v1.mp4
```

**6. Revisão obrigatória.** Rode `revisa.py` e `retranscreve.py`, abra as folhas e leia o vídeo como história. Veja `references/revisao.md`. Só mostre o vídeo depois de passar.

**7. Capa e entrega.**
- Capa: `python3 src/capa.py base_R1.mp4 TEMPO capa/r1.png "LINHA|LINHA|LINHA" PALAVRA_VERMELHA EMOJI [y] [topo|base]`.
- Na pasta `POSTAR/`, para cada Reels:
  - `CAB - <NOME> - REELS.mp4`
  - `CAB - <NOME> - CAPA (REELS).png`
  - `CAB - <NOME> - LEGENDA.txt` com o texto da redatora, sem mudar uma vírgula.
- Se o card não trouxe legenda, escreva uma no mesmo tom e salve como `LEGENDA (SUGESTAO, CONFIRMAR).txt`.
- Mande uma prévia leve (720p, menos de 30 MB) pra aprovação.

## Identidade visual (resumo; medidas completas em `references/identidade-visual.md`)

| Elemento | Padrão do Cab |
|---|---|
| Letreiro de frase | Archivo **Black Expanded** (peso 900, largura 125), 88–104 px, entra palavra a palavra (0,075 s) |
| Batida / CTA | Archivo **Black Condensed** (peso 900, largura 62), 130–290 px, centralizado, leve "pop" |
| Cores do letreiro | creme `#F9F6F2` + **uma** palavra ou expressão em vermelho `#D63A30` |
| Sombra | **nenhuma** na letra (a versão com sombra foi reprovada). Se o fundo é claro, mude o texto de lugar ou escureça suavemente o fundo (`escurece`) |
| Legenda da fala | Montserrat Regular, frase normal (não caixa alta), branca, centralizada, 1 linha, ~50 px, ≤780 px, base em y 1490, halo escuro levíssimo |
| Imagem | preto denso, quente sem amarelar, saturação 0,45–0,55; banco claro desce pro mesmo clima (`cor=` no plano) |
| Ritmo | planos de 1–3 s nas montagens; cortes na batida; câmera lenta 50% com quadros novos nos planos tremidos |
| Área segura (1080x1920) | nada de texto abaixo de y 1536; nada em x>930 entre y 950–1536; acima de y 190 só o que não importa |
| Trilha | música com cara de festa (samba, swing, groove); nunca "música de elevador" |
| Capa | Archivo Black Condensed enorme, centrada, creme + 1 palavra vermelha + emoji no fim, sem sombra, dentro do recorte 3:4 do grid (y 240–1680), sem cobrir rosto |

## Regras de montagem que o cliente e a agência cobram

São erros que já voltaram de revisão. Cada um tem um porquê.

- **Fala inteira.** Bloco de fala termina em ponto ou interrogação, nunca em vírgula com entonação de quem vai continuar. Lista dita vai inteira ("amigo secreto, sogro, aquela tia que tem tudo"). Corte de áudio só em silêncio de verdade (vale de energia ≥60 ms). Senão soa "corte abrupto".
- **Rosto sai quando a fala acaba** (cauda ≤0,14 s). Se o corte precisa cair na batida, a sobra vira pre-roll antes da fala (`falado(..., ate=grade)` já faz isso), nunca o rosto parado depois. Não estique o silêncio com câmera lenta.
- **Nenhuma boca mexendo sem a fala dela.** Inserto de cobertura mostra mão, produto, costas ou o momento antes de falar; num plano acelerado a boca some de qualquer jeito.
- **Cronologia.** Leia os planos como história: onde está a garrafa, quem tem ela na mão, já foi pra sacola? Nenhum plano volta no tempo. Erro real: a garrafa entrava na sacola e voltava pra mão no plano seguinte.
- **Cartela de texto** fica no ar o tempo de ler duas vezes: 1,6 s + 0,22 s por palavra, entre 3 e 4,2 s. A cartela final de 3 s ou mais vai sobre plano de produto (recorte 2x do 4K nas garrafas ou na sacola com o logo), não sobre ele calado. Batida de 1–3 palavras no ritmo da música pode durar ~1,2 s.
- **Enquadramento.** O produto e o logo aparecem inteiros. Se a câmera desliza durante o plano, o recorte acompanha (`pan=`).
- **Letreiro sobre área limpa.** O letreiro não pode brigar com objeto claro (guardanapo, papel, taça, garrafa branca). Confira nas folhas.
- **Sem repetição.** Não repita palavra-chave em falas seguidas nem a mesma fala em dois Reels da série.
- **Nomes.** Na Confra apareceram os nomes Pablo, Xandão e Jana; o apresentador é chamado de Rafa no set. Só ponha nome em letreiro depois de confirmar quem é quem.

## Áudio

- Cada fala é nivelada sozinha em −16 LUFS (passa-alta 80 Hz + compressão leve).
- A trilha fica 15–16 LU abaixo da voz enquanto ele fala: desce 0,2 s antes da fala e sobe 0,3 s depois. Fora da fala, ela volta cheia. Leve recorte em 2,6 kHz abre espaço pra voz.
- Efeitos ficam mais baixos que a voz.
- Mix final: −14 LUFS integrado, pico −1 dBTP, 48 kHz.
- Contraste de ritmo vale mais que efeito: silêncio antes da batida, disco "freando" (`freia=`) antes de uma fala, trilha que volta no plano seguinte.
- `mix.py` faz tudo isso, grava `stem_voz` e `stem_cama` e mostra a diferença voz × trilha em cada fala.

## Legenda

Todo Reels com fala leva legenda queimada; muita gente assiste sem som.
- O texto é o que ele falou, em frase normal, uma linha por bloco, cortada em pausa natural.
- Cada bloco fica no ar pelo menos ~0,6 s; junte blocos curtos.
- O tempo vem do `tempos_leg.py`, que usa o Whisper do próprio plano e encaixa a troca na pausa real. Só proporção de sílabas chegou a errar 0,9 s.
- Quando o letreiro já mostra a fala (lista falada, "VINHO AGRADA / TODO MUNDO."), esse plano fica sem legenda.

## Magnific

A chave é pessoal e nunca vai pra arquivo, chat ou log. Os scripts leem da variável `MAGNIFIC_API_KEY` ou do cofre do sistema (Gerenciador de Credenciais no Windows, Keychain no Mac). Banco de vídeo, música e efeito: buscar e baixar não gera nada. Gerar música (~160 créditos), efeito (60) ou imagem: avise o custo e espere o OK. Se a sessão tiver o conector do Magnific, ele também serve pra buscar e baixar. Endpoints e dicas: `references/magnific.md`.

## Arquivos de referência

- `references/identidade-visual.md`: medidas, posições, animação, cor e ritmo, com os números.
- `references/revisao.md`: a revisão obrigatória passo a passo e o que procurar em cada folha.
- `references/historico-cliente.md`: o que o cliente aprovou e reprovou (Confra e Natal), os conceitos e o formato do card da redatora.
- `references/magnific.md`: API, banco grátis, IDs e trilhas que já funcionaram.
- `references/instalacao.md`: Windows e Mac, uma vez só.
