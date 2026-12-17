# Revisão obrigatória (antes de mostrar qualquer versão)

Nenhuma versão vai pra aprovação sem passar por aqui. Os erros que já voltaram de revisão (corte abrupto, cartela rápida demais, cor desigual, boca mexendo sem fala, plano voltando no tempo) não aparecem nos números: aparecem olhando as folhas e lendo o vídeo como história.

## 1. Rodar

```
REEL=1 python3 src/revisa.py final_R1_v1.mp4        # emendas, fluidez, varredura, cartelas, audio
REEL=1 python3 src/retranscreve.py final_R1_v1.mp4 R1  # o que se ouve no final x cada bloco de legenda
```

Saídas:
- `verify/emendas_R1.jpg`: último quadro que sai e primeiro que entra, em cada corte;
- `verify/varredura_R1.jpg`: um quadro a cada 2 s;
- `verify/cor_R1.jpg`: antes e depois da cor, um quadro por plano (do `cor_planos.py`);
- no terminal: quadros esperados × obtidos, quadros repetidos por plano, cartelas curtas e volume final.

Pra conferir texto em pontos escolhidos: `python3 src/folha_qa.py final_R1_v1.mp4 verify/qa.jpg 0.3,1.2,...`. Ela pinta de vermelho as zonas da interface do Reels.

## 2. O que precisa estar certo

**Números**
- `quadros obtidos = esperados`; **zero quadro repetido** em plano de câmera (quadro repetido = engasgo). Em plano de câmera parada (mesa vazia, fachada) a compressão faz o `revisa.py` acusar "repetidos" sem haver: confira o `planos/ID_cru.mov`; se lá a diferença entre quadros vizinhos nunca chega a zero, está certo.
- Áudio final: −14 LUFS (±0,5), pico ≤ −0,9 dBFS. No `mix.py`, cada fala dá voz ≈ −16 e trilha ≈ −31/−33 LUFS (15–17 LU abaixo).
- Cartela de 3 palavras ou mais fica no ar 1,6 s + 0,22 s por palavra (mínimo 3 s, máximo 4,2 s). O aviso "CURTA" pode ser ignorado só pra batida no ritmo da música (1–3 palavras gigantes) ou pra letreiro que repete a fala no instante em que ela é dita.

**Fala e legenda**
- A re-transcrição lida de ponta a ponta forma frases inteiras, e cada fala termina em ponto ou interrogação. A ideia fecha (lista inteira, nada de "suporte humanizado" cortado antes do complemento).
- Cada bloco de legenda mostra o que se ouve naquele momento. O Whisper erra até 0,3–0,5 s nos tempos; quem manda é a pausa real (`energia.py`). Bloco entrando mais de 0,15 s depois da palavra ou trocando no meio dela precisa ser corrigido.
- Nenhuma legenda sobre cartela, e toda palavra falada aparece em legenda ou letreiro.

**Imagem**
- Em cada emenda, o rosto de quem fala sai até 0,14 s depois da última palavra e ninguém aparece mexendo a boca calado.
- A cor é a mesma em todos os planos: banco de imagem não pode destoar claro, esbranquiçado ou frio. Dois planos da mesma câmera parada emendados (antes e depois de alguém chegar) usam a mesma LUT: copie o `.cube` do primeiro pro segundo antes do `monta.py cor`.
- Nenhuma piscada preta nas emendas. O interp do Mac às vezes abre o plano lento com um quadro preto; o `planos.py` corta sozinho e avisa "(-2 preto)" no log, mas confira a folha de emendas.
- Texto: nada sobre a interface (zonas vermelhas), nada sobre objeto claro (papel, guardanapo, taça), nada cobrindo rosto. A palavra vermelha precisa de fundo escuro.
- Produto, logo e sacola aparecem inteiros. Recorte que acompanha câmera deslizando não perde o assunto no fim do plano.

**História** (leia as emendas na ordem)
- Onde está o objeto e quem segura. Nenhum plano volta no tempo (ex.: garrafa que já entrou na sacola não reaparece na mão).
- Cada fala acrescenta uma ideia nova; nenhuma palavra-chave se repete em falas seguidas e nenhuma fala se repete entre os Reels da série.
- O gancho se entende sem som (texto ou imagem) nos primeiros 2–3 s.
- Cada letreiro bate com a imagem que está embaixo dele. Se a captação não tem a imagem, troque o plano antes de trocar o texto da redatora.

## 3. Se algo falhar

Corrija na `edl.py` e renderize de novo só o necessário:
- **mudou um plano:** `planos.py ID`, depois `cor_planos.py ID` e `monta.py cor`;
- **mudou letreiro ou legenda:** `monta.py camada`;
- **mudou o tempo:** `camada`, `audio` e `final`.

Rode a revisão de novo. Versão nova ganha número novo (`final_R1_v2.mp4`). A antiga vai pra `antigos/`; nada é apagado.

## 4. Mostrar

Gere uma prévia leve pra aprovação (`ffmpeg -i final.mp4 -vf scale=720:1280 -crf 24 previa.mp4`, menos de 30 MB). Diga em 1–3 linhas o que mudou e o que precisa de decisão, sem relatório longo.
