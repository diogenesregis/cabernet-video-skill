# Magnific: banco grátis primeiro, gerar só com OK

## Chave
A chave da API é da conta de quem edita. Ela nunca vai pra arquivo do projeto, commit, chat ou log, e nunca se faz `echo` dela. Os scripts (`comum.chave_magnific`) procuram nesta ordem:
1. variável de ambiente `MAGNIFIC_API_KEY`;
2. cofre do sistema, pela biblioteca `keyring`: Gerenciador de Credenciais no Windows, Keychain no Mac. O serviço é `magnific-api-key` e o usuário, `cab`.

Pra guardar uma vez só, quem edita roda `python -m keyring set magnific-api-key cab` e cola a chave quando pedir. No Mac também vale o item antigo do Keychain criado com `security add-generic-password -s magnific-api-key ...`.

## O que é grátis e o que gasta
- **Grátis:** buscar e baixar do banco de vídeos, músicas e efeitos sonoros. Baixe daí antes de pensar em gerar.
- **Gasta crédito** (avise o valor e espere o OK): gerar música (Lyria ~160 créditos), efeito sonoro (~60), imagem ou vídeo.
- Se a sessão tiver o **conector do Magnific** no Claude, ele também busca e baixa. O resultado é o mesmo, e a regra do crédito vale igual.

## Script (`src/magnific.py`)
```
python3 src/magnific.py video "wine pour candle dark" "friends toast red wine christmas"   # folha de miniaturas em stock/
python3 src/magnific.py baixa-video 4979838 855287                                       # stock/<id>.mp4 (4K quando houver)
python3 src/magnific.py musica "samba" "swing" "jazz groove"                              # lista com gênero, clima, duração
python3 src/magnific.py baixa-musica 3075 2647                                            # audio/musica/<id>.mp3
python3 src/magnific.py efeito "glasses clink" "paper crumple" "whoosh"
python3 src/magnific.py baixa-efeito 2301 2333                                            # audio/sfx/<id>.mp3
```
Endpoints (base `https://api.magnific.com/v1`, cabeçalho `x-magnific-api-key`):
- vídeos: `GET /videos?term=` e `GET /videos/{id}/download`;
- música: `GET /music?q=` e `GET /music/{id}/download`;
- efeitos: `GET /sound-effects?q=` e `GET /sound-effects/{id}/download`.

O download devolve um JSON com o link (`data.url` ou `download_url`). O mapa completo da API está em `https://docs.magnific.com/llms-full.txt`.

## Dicas de busca
- Busque em inglês e com clima: "dark", "candlelit", "moody", "bokeh", "night". O banco tem muito "Natal americano" claro, com parede branca e suéter, que destoa do Cab.
- Prefira 4K (dá recorte 9:16 nítido). Vídeo vertical 9:16 do banco é ouro.
- Alguns clipes têm cortes internos. Ache os cortes (diferença de quadro) antes de escolher o `t0`.
- Vídeo de banco a 24/25 qps entra com `lento=True, vel=1.0`.

## O que já funcionou (Natal 2026)
| ID | O que é | Uso |
|---|---|---|
| 10221641 | mão empurrando presente verde pra baixo do móvel (vertical 4K) | "presente esquecido" |
| 4979838 | rolha de espumante estourando, bokeh dourado (4K) | corte seco "E TEM VINHO." |
| 1887873 | saca-rolhas puxando a rolha, fundo preto | "ABERTO." |
| 855287 | vinho tinto servido, vela ao fundo | "COMPARTILHADO." |
| 11035681 | brinde de tinto com bokeh de Natal | "LEMBRADO." |
| 990832 | mesa de Natal posta, travelling | gancho "A mesa tá posta…" |
| 6298296 | taças vermelhas e decoração de ceia | "CEIA" |
| 6156433 | duas flûtes brindando com fogos | "RÉVEILLON" |
| 9995056 | colegas brindando em restaurante (cortes internos em 1,70 e 5,77 s) | "CONFRA DA FIRMA" |
| 9438241 | brinde (Confra) | fechamento da Confra |

**Trilhas** (banco grátis):
- 3075 Swingin' Celebration (swing, 122,7 bpm, ótimo pra comédia);
- 2647 Sorriso no Samba (100,2 bpm, entra cheia em 1,777 s, ótimo pra corte seco);
- 4797 Crosstown Groove Club (100,2 bpm);
- 2703 Alma Carioca;
- 2195 Elegant Party.

**Efeitos:**
- 2301 taças brindando;
- 2333 papel amassando;
- 5203 caixinha de música;
- 305 "plin" (Short Ding);
- 6784 disco parando.
