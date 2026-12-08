# Identidade visual dos vídeos do Cab (medida e aprovada)

## Sumário
1. Referência: os Reels do próprio Cab
2. Letreiros (Archivo)
3. Legenda da fala (Montserrat)
4. Cor
5. Ritmo, câmera lenta e montagem
6. Área segura do Reels
7. Capa
8. Exemplos de texto aprovado

## 1. Referência: os Reels do próprio Cab

Três Reels prontos do perfil foram medidos (`scripts/analisa_ref.py` faz a mesma medição em qualquer vídeo novo de referência):

| Reels | Duração | Planos | Plano médio | Luma p5 / p50 / p95 | Saturação |
|---|---|---|---|---|---|
| Vinho na calçada | 39 s | 11 | 3,6 s (mediana 3,4) | 0,04 / 0,27 / 0,76 | 0,39 |
| Couve-flor | 50 s | 14 | 3,6 s (mediana 3,0) | 0,00 / 0,20 / 0,70 | 0,36 |
| Indicações | 71 s | 17 | 4,2 s (mediana 2,3) | 0,06 / 0,39 / 0,69 | 0,49 |

Leitura: preto denso, meio-tom baixo, altas contidas; cor quente que não puxa pro amarelo; saturação moderada. Peças de entrevista têm planos de 3–4 s; peças de música, de 1–3 s.

Antes de um projeto novo, abra 2 ou 3 Reels recentes do perfil @cabernetbutiquim e compare. O padrão pode ter evoluído.

## 2. Letreiros (Archivo)

A fonte é a **Archivo** (variável, em `assets/fontes/Archivo-Variable.ttf`). No PIL a largura e o peso são escolhidos com `set_variation_by_axes([peso, largura])`. A 1ª versão da Confra usou Bookman com sombra e voltou da revisão: "tirar a sombra dos letterings", "conferir se a fonte é a fonte do Cabernet".

| Estilo (`letreiros_cab.py`) | Fonte | Tamanho | Posição padrão | Animação |
|---|---|---|---|---|
| `larga`: frase, gancho | Archivo Black **Expanded** (900, 125) | 88–104 px | alinhado à esquerda em x 74 (ou `alinh='centro'`) | palavra a palavra, 0,075 s entre palavras, sobe 28 px, 0,26 s |
| `cond`: batida, lista, CTA | Archivo Black **Condensed** (900, 62) | 118–230 px | centralizado, yc 1010 | 0,07 s entre palavras, pop de escala 0,22 |
| `bate`: 1–2 palavras gigantes | Archivo Black Condensed | 290 px | centralizado, yc 960 | pop 0,30, entra em 0,13 s |

- Cores: creme `#F9F6F2` (249, 246, 242) e **uma** palavra ou expressão-chave em vermelho `#D63A30` (214, 58, 48). Exemplos: "sala de reunião…", "NO CAB.", "esquece.", "TODO MUNDO.", "RESOLVE.".
- Largura máxima: o texto encolhe sozinho até 830 px (esquerda) ou 840 px (centro).
- **Sem sombra e sem contorno.** Se o fundo for claro, primeiro mude o texto pra uma área escura. Se não der, use `escurece=(y0, y1, opacidade, 'topo'|'base'|'banda')`: o fundo escurece em degradê suave e a letra continua limpa. Opacidade de 0,5 a 0,66.
- A frase do gancho vem do card da redatora, como ela escreveu (ex.: "Quando alguém sugere fazer a confra da firma na sala de reunião…").

## 3. Legenda da fala (Montserrat)

Medida nos Reels do Cab ("Há 11 anos a gente colocou", "entrou em sete categorias."):
- Montserrat **Regular**, frase normal (maiúscula só no começo da frase e em nome próprio), branca, centralizada, **uma linha**.
- ~50 px de corpo (a linha medida tinha 46 px de altura e 527–685 px de largura); no máximo 780 px, encolhe se passar.
- Eles põem em y≈1570–1617, sobre a interface do Instagram. Aqui a base fica em **y 1490**, fora da área coberta, com um halo escuro levíssimo (desfoque de 7 px, 42%) que só aparece sobre papel, sacola ou mármore claro.
- O texto vem do que ele falou, com a pontuação de frase. "Cab" se escreve Cab (o Whisper às vezes escreve "Cabo"). "Pra" e "para" ficam como ele falou.

## 4. Cor

`grade.py` cria uma LUT por plano. Ela ajusta a curva de tons pelos percentis de luma, o equilíbrio de cor em sombras, meios e luzes e a saturação:
- p2 ≈ 0,008, p10 ≈ 0,045 (preto denso), p98 ≈ 0,88 com as altas comprimidas acima de 0,92;
- R−B: sombras +0,06, meios +0,20, luzes +0,15 (quente); G levemente negativo (nada de verde);
- saturação-alvo 0,50 (planos do Cab 0,48–0,50; banco 0,45–0,52).

Planos de banco claros ("Natal americano", escritório branco) precisam de `cor=dict(alvo_meio=0.20–0.26, alvo_alto=0.55–0.62)`. Confira sempre a folha `verify/cor_R*.jpg` (antes | depois) e se todos os planos parecem do mesmo lugar.

## 5. Ritmo, câmera lenta e montagem

- Montagem de música: planos de ~1–2,6 s cortados na batida (`batidas.py` mede o BPM e a fase; `grade()` dá as batidas no tempo de saída).
- Os brutos de câmera são 29,97 qps. Plano tremido ou de ação vai a 50% com quadros novos (`lento=True, vel=0.5`): Mac usa o VTFrameProcessor, Windows usa o RIFE e a reserva é o ffmpeg. Duplicar quadro dá engasgo; nunca.
- Banco a 24/25 qps entra com `lento=True, vel=1.0`, convertido pra 29,97 sem engasgo.
- Acelerado (ex.: luta com o papel de presente) com `vel=3.0`: o script borra o movimento (tmix) pra não picotar.
- Recorte 2x–2,5x do 4K (`zoom`, `ancora_x/y`) serve pra inserto de produto sem perder nitidez.
- Plano nunca começa cortando o assunto: produto, placa e logo entram inteiros.

## 6. Área segura do Reels (1080x1920)

- Abaixo de y 1536: legenda, @ e áudio do Instagram cobrem. Nenhum texto.
- x > 930 entre y 950 e 1536: ícones de curtir e comentar.
- Acima de y 190: só o que não importa.
- `folha_qa.py` pinta essas zonas de vermelho nas folhas de conferência.

## 7. Capa

Padrão aprovado na Confra: texto enorme em Archivo Black Condensed, centrado, creme, com a palavra-chave em vermelho e um emoji no fim da última linha (🍷, 🎁). Sem sombra.
- Tudo dentro do recorte 3:4 do grid (y 240–1680).
- Fundo é um quadro do próprio vídeo, já com a cor final (`base_R*.mp4`): mesa, garrafas e sacolas do Cab ou um plano de produto.
- Se o quadro tem rosto, o texto vai acima ou abaixo dele, nunca por cima.
- Faça 2–3 opções em `edit/capa/` e escolha uma pra `POSTAR`.

## 8. Exemplos de texto aprovado

- Confra: gancho "Quando alguém sugere fazer a confra da firma na sala de reunião…", depois "NEM PENSAR.", "ESSE ANO A CONFRA É NO CAB.", "Drink do Xandão pra quem merece", "Vinho pra turma toda", "Comida que até o chefe vai elogiar", "MANDA NO GRUPO DO TRABALHO" e "E RESERVA PELO WHATSAPP!".
- Natal 1:
  - gancho "Tem presente que a pessoa usa uma vez e esquece." sobre presente empurrado pra baixo do móvel;
  - "E TEM VINHO." na rolha estourando;
  - "ABERTO. / COMPARTILHADO. / LEMBRADO.";
  - fecha com "PASSA AQUI OU CHAMA NO DIRECT!".
- Natal 2:
  - gancho "A mesa tá posta, a família reunida… só falta o vinho certo.";
  - "CEIA / RÉVEILLON / CONFRA DA FIRMA";
  - fecha com "VEM ESCOLHER COM QUEM ENTENDE.".
- Natal 3:
  - "3 MIN / 8 MIN / 15 MIN" na luta com o papel de presente;
  - a lista falada "AMIGO SECRETO, SOGRO, AQUELA TIA QUE TEM TUDO.";
  - "VINHO AGRADA TODO MUNDO.";
  - fecha com "AMIGO SECRETO? VINHO RESOLVE." sobre a sacola do Cab.
