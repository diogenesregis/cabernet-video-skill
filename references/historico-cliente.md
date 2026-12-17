# Histórico do cliente: o que foi aprovado e reprovado

## Quem é
Cabernet Butiquim (@cabernetbutiquim), bar de vinho e comida em Belo Horizonte. Tem adega com preço de loja, sacolas de presente com o logo (taça desenhada) e embrulho na hora. O tom é mineiro, bem-humorado e próximo ("Ah não, sô!", "trem bom no prato"). Cada vídeo novo é comparado com os Reels que já estão no perfil.

## Card da redatora
Os pedidos chegam num card com um bloco por Reels:
```
REELS 1.
CAPA: O presente que todo mundo ama
LEGENDA: Tem presente que a pessoa usa uma vez e esquece. E tem vinho. 🍷 ...
```
- A CAPA vira o texto da capa e costuma inspirar o gancho ou o fechamento.
- A LEGENDA vai sem mudança pro `LEGENDA.txt`.
- O conceito do vídeo nasce da legenda e das falas gravadas.
- Se faltar CAPA ou LEGENDA, sugira no mesmo tom e marque como sugestão.

## Confra da Firma (dez/2026): só música, sem fala
- **v1 reprovada:** letreiro em Bookman com sombra. A revisão pediu "tirar a sombra dos letterings" e "conferir se a fonte é a fonte do Cabernet", que é a Archivo.
- Pediram também:
  - câmera lenta 50% nos planos tremidos;
  - gancho mais curto e direto;
  - quebra de expectativa, com a ideia da "festa da firma no escritório" e uma foto de IA do Pablo de terno, como 2ª versão de teste.
- **Escolhas finais:**
  - preferiram o gancho original (mesa vazia vista de cima com o texto da redatora) à cena de escritório de banco de imagem;
  - entregaram 2 versões, "brinde" e "Pablo", a 2ª fechando com a foto dele fazendo joinha e um "plin" do banco grátis.
- **Ajuste de ouro:** "o 'quando' em cima da mesa no início tá brigando com o guardanapo". Texto vai só na área limpa; conferir pixel claro sob a letra.
- **Estrutura:** gancho com texto sobre plano congelado (3,8 s), depois montagem na batida com 1 letreiro por plano (~2,5 s) e CTA "E RESERVA PELO WHATSAPP!".

## Natal (dez/2026): 3 Reels com o apresentador falando
Pedido: "mantenha fielmente a edição como a anterior pra consistência visual, mas seja ULTRA CRIATIVO". Cada Reels ganhou um conceito próprio, aprovado antes de editar:
1. **O presente que todo mundo ama:**
   - presente esquecido debaixo do móvel, com caixinha de música baixinha;
   - corte seco na rolha estourando + "E TEM VINHO.", quando o samba entra;
   - a fala dele;
   - "ABERTO. / COMPARTILHADO. / LEMBRADO." na batida;
   - CTA dele e cartela final sobre as garrafas e sacolas do Cab.
2. **Qual vinho levar pra ceia?:**
   - mesa posta com a frase da redatora;
   - ele na adega ("Já pensou em comprar bons vinhos a preço de loja…");
   - "CEIA / RÉVEILLON / CONFRA DA FIRMA" na batida;
   - "No Cabernet você pode escolher seu rótulo preferido…";
   - cartela final sobre as garrafas na mão dele.
3. **Amigo secreto? Vinho resolve:**
   - "Embrulhar a garrafa é difícil demais, né?";
   - luta com o papel acelerada, com "3 MIN / 8 MIN / 15 MIN";
   - disco freando;
   - "Mas acertar o presente de final de ano? Ficou fácil.";
   - garrafa embrulhada em câmera lenta;
   - lista falada em letreiro;
   - "VINHO AGRADA TODO MUNDO.";
   - CTA "já sai embrulhadinho";
   - close da sacola do Cab com "AMIGO SECRETO? VINHO RESOLVE.".

Erros pegos na revisão do Natal, que valem pra sempre:
- legenda clara sumindo sobre o papel de presente → halo levíssimo;
- cartela final curta (1 s) e sobre o rosto dele calado → 3 s em plano de produto;
- garrafa que entrou na sacola reaparecendo na mão → close da sacola, continuando a ação;
- recorte perdendo a sacola porque a câmera deslizou → `pan`;
- troca de legenda até 0,9 s antes da fala → `tempos_leg.py`;
- take de som baixo (10 dB a menos) → medir e trocar pelo take mais alto.

## P2 "Um minutinho de Cab" (dez/2026): só imagem, texto da redatora
- O card indicava takes em que o texto não batia com a imagem: "prato saindo da cozinha" sobre o prato já na mesa e "a mesa que parece estar sempre esperando a gente" sobre a entrada, sem mesa. A versão refeita usou:
  - o rolinho sendo finalizado na cozinha (iPhone `IMG_9749`, pasta `NOVOS MATERIAIS`), o mesmo prato que aparece depois no garfo e no sorriso;
  - a taça pousada por uma mão no balcão (`C4955`) no lugar da taça parada;
  - a mesa da calçada vazia (`C4966`) e, no corte seguinte, com a câmera parada, ela já sentada com duas taças, fechando com "SE DEU VONTADE, TÁ NA HORA DE VIR.".
- A mesa vista de cima que se enche de pratos (`C4967`–`C4969`) e o bartender de avental vermelho (`C4985`–`C4987`) abrem e recheiam o Reels da Confra: não repetir no mesmo mês.
- Montagem que acelera (planos de 3 batidas, depois 2) e para na mesa vazia: o contraste de ritmo faz a frase final pesar.

## Pessoas
O apresentador é chamado de Rafa no set. Em letreiros da Confra apareceram Pablo, Xandão (drinks) e Jana. Confirme com quem pediu o vídeo antes de pôr nome na tela.

## Brutos
- Câmera Sony a6500, 4K 29,97 qps, gravado na vertical (rotação no metadado).
- iPhone em HDR: o `trechos.py` converte pra SDR.
- Os takes repetem a mesma fala várias vezes. Em geral os últimos são melhores, mas confira volume, enquadramento estável e boca.
- Muitas vezes a equipe fala no fim do take ("de novo?", "e o que mais?"). Esse áudio nunca entra.
