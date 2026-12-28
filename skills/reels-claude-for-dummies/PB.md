# 3D Premium: preto e branco, um objeto grande e duas linhas de texto

O Benjamim chama este tipo de **3D Premium** (nome dado em 27/12/2026). É o "novo, do Mini Revólver".

Referência: Reel de @osantosslucas, "Por que animações com cara de I.A?" (97 s, vertical), enviado pelo Benjamim em 27/12/2026 com o pedido "eu quero um vídeo completo, baseado nesse modelo, pra aprender com ele". Aprender a técnica, não copiar: o computador com rosto, a moeda, o disco, as telas e o texto são dele.

Primeiro uso: propaganda do Mini Revólver (30 s), feita no mesmo dia. Os scripts estão em `exemplos/pb-mini-revolver/`.

Segundo uso: Reel do Claude Duet (35 s, 27/12/2026), com todos os objetos modelados em Blender. Os scripts estão em `exemplos/pb-claude-duet/`.

## Dois jeitos de fazer

| | Objeto filmado | Objeto modelado |
| --- | --- | --- |
| Quando | existe um produto de verdade para mostrar | o tema é aplicativo, ideia ou situação, sem produto para filmar |
| Como | recorte do vídeo dele, OpenCV | Blender (Cycles) no Modal, texto e fundo por cima com OpenCV |
| Exemplo | `pb-mini-revolver` | `pb-claude-duet` |
| Custo | quase nada | perto de US$ 0,0008 por quadro: 35 s deram uns US$ 0,90 |

Visual, texto, movimento e som são iguais nos dois.

## Quando usar

- Objeto ou produto de verdade, filmado no celular: propaganda, "olha o que chegou", comparação, detalhe de um aparelho.
- Aplicativo ou novidade que caiba em objetos simples: despertador, envelope, celular, agenda, cancela, cadeado. Uma ideia por objeto.
- Para lista longa ou passo a passo com tela do Claude, os outros estilos servem melhor.

## Visual

- Tudo em tons de cinza, inclusive o objeto. É o único estilo do canal sem o laranja.
- Dois fundos que se alternam: escuro (cinza 44 no centro caindo para 7 nas bordas) e claro (250 caindo para 220). Gradiente radial, com o centro um pouco acima do meio.
- Troca entre escuro e claro: abre em círculo a partir do objeto, em 0,4 s. Entre cenas do mesmo fundo, corte com clarão curto.
- O objeto fica no terço de cima (centro perto de y 770). O texto fica embaixo (y 1250 e 1345). Nada nos 200 px de cima nem nos 300 px de baixo.
- No fundo claro, sombra oval no chão. No escuro, halo branco fraco atrás do objeto.
- Grão leve por cima de tudo.

## Texto na tela

É a exceção à regra da moldura do `PREFERENCIAS.md`.

- Fonte Inter Display. Duas linhas centralizadas: a de cima fina (Regular, 78 px), a de baixo em negrito (Bold, 112 a 132 px), espaçamento entre letras de -3,5%.
- Entra palavra por palavra, no instante em que é dita: sobe 46 px e sai do desfoque em 0,32 s, com 0,085 s entre uma e outra. Sai subindo e desfocando.
- Maiúscula só no começo da frase. Ponto final na linha em negrito.
- **Nome do produto:** na primeira vez que é dito, ele é a linha grande em negrito, mesmo que venha em cima. Nunca deixe o nome partido entre a linha fina e a grossa.
- Fonte, "História de exemplo." e condição do plano: linha pequena (38 px) em y 1548, na cena em que valem.

## Recursos de cena

Dois ou três por vídeo, não todos.

- Sublinhado desenhado à mão embaixo da linha em negrito.
- Palavra riscada, trocada por outra dentro de uma caixa invertida. Serve para o "erro comum" da fórmula do gancho.
- Número gigante contando, com o objeto desfocado e escuro atrás.
- Etiqueta redonda pequena (01, 02, 03) nos closes.
- Anel com tracinhos girando em volta do objeto pequeno.
- Círculo que fecha em volta de um detalhe e pulsa.
- Brilho em cruz num ponto de reflexo.
- Botão em pílula com seta e cursor que entra e clica. No canal, é o lugar do "Comenta PALAVRA".

## Movimento

O objeto nunca fica parado.

- Entrada: vem grande, desfocado e girado, e assenta em 1,2 s.
- Em cena: balança em y, gira alguns graus e faz um giro 3D falso (perspectiva em torno do eixo vertical, até 15 graus).
- Closes: escala 1,4 a 1,75, câmera correndo de um ponto de foco a outro, faixa de luz diagonal passando.
- Destaque: giro de 360 graus enquanto muda de tamanho.
- Brinquedo que dispara: clarão em estrela por 4 quadros, fumaça, faíscas, recuo com mola e tremida de tela. Dizer ao Benjamim que é efeito visual.

## Como recortar o objeto filmado na mão

1. Quadros com ffmpeg. Escolha os mais nítidos.
2. Recorte com `rembg`, modelo `isnet-general-use` (o `u2net` pega os dedos junto).
3. Tire a pele: máscara em YCrCb (Cr acima de 137, Cb abaixo de 125), só manchas maiores que 2500 px, dilatadas.
4. Feche os buracos pequenos e abra só os vazados de verdade (fundo escuro e liso visto por dentro da peça).
5. Níveis dentro da máscara pelos percentis 1,5 e 99,5. Converta para cinza.
6. Parte escondida pela mão: peça outro vídeo mostrando só ela e junte as duas num recorte único (posição, escala e ângulo). Avise que é montagem e peça para ele conferir.
7. Guarde o recorte com alfa pré-multiplicado e use o mesmo no vídeo inteiro.

## Como fazer com objeto modelado (Blender no Modal)

1. Roteiro, `falas.json` e narração como nos outros Reels. Se uma ação acontece depois da última palavra da cena (toque no botão, carta saindo), aumente o tempo dessa cena no `tempos.json` e na voz **antes** do render. No Duet foram 0,95 s.
2. Copie `exemplos/pb-claude-duet/` para a pasta do lote. No `cena.py`, troque `T` (textos), `NOTA` (linhas pequenas) e as funções `c0`, `c1`... (uma por cena). Peças prontas: `relogio`, `fone`, `carta`, `agenda`, `cancela`, `cadeado`, `balao`, `logo`, `duet`.
3. `K(i)` é o instante em que a palavra `i` é dita. Prenda nele toda entrada de objeto. No `som.py`, os números também são palavras: troque pelos do vídeo novo.
4. **Prova:** `modal run nuvem_pb.py --quadros 10,60,...`, com dois quadros por cena e um no meio de uma transição. Centavos.
5. **Capa:** o mesmo comando com `--limpo` e um quadro só. O texto da capa fica no bloco `limpo` do `cena.py`. Escolha um quadro com o objeto parado e nítido, fora da entrada e da transição. Aqui a capa também é preta e branca, com linha fina e linha em negrito, sem moldura.
6. Mostre a prova e a capa ao Benjamim e **pergunte tudo o que muda a imagem: logo, nome na tela, objeto, texto.** Diga o custo e espere o ok.
7. **Vídeo inteiro:** `modal run nuvem_pb.py --tudo`. São uns 6 minutos de desenho e mais uns 6 de montagem, que parece travada e não está. Não baixe nem apague os quadros da nuvem enquanto isso.
8. Som: `uv run --no-project --with numpy --with scipy python som.py`.
9. Exporte com `emenda.py` ou com ffmpeg em duas passadas a 5,2 Mb/s (35 s deram 23 MB).

### Mudança depois de pronto

Refaça só os trechos: gere os quadros com `--quadros` e rode `python3 emenda.py 265:357,940:1053 saida/<slug>.mp4`. Junte todas as mudanças num render só e **diga o custo a mais antes**. No Duet, refazer nome e logos somou uns US$ 0,28 sem aviso, e uma parte foi jogada fora porque a logo veio logo depois.

### Logo de marca

- Use a oficial. Se o aplicativo está instalado no Mac, tire do `.icns` dele com `sips -s format png`. Não redesenhe de memória e não baixe de site de logos.
- `logo/tira.py` e `logo/tira2.py` transformam o ícone em contorno, que vira peça 3D. Os limites de cor são de cada ícone: confira na prova.
- Em cinza, inteira, sem deformar nem fazer gracinha. Entra quando a voz diz o nome e volta pequena no alto do cartão final (y perto de 200), sem encostar no objeto. Se faltar espaço, diminua o objeto.
- Pergunte se é publi paga. Se for, #publi e aviso de parceria paga do Instagram. Se não for, a legenda diz "Não é publi. Canal independente, sem ligação com a <marca>."

### Erros que já aconteceram

| Problema | O que fazer |
| --- | --- |
| Objeto escuro sumindo no fundo escuro | Clareie o material ou use a cena de fundo claro |
| Reflexo forte cobrindo a tela do celular | Mude o ângulo do celular na cena |
| Um objeto atravessando outro (envelope e cancela) | Afaste em y, que é a profundidade |
| Objeto encostando no texto | Suba ou diminua o objeto: nada abaixo de y 1230 |
| Toque caindo na troca de cena | Aumente o tempo da cena (passo 1) |
| "no matches found: [o]" no ffmpeg | O zsh leu os colchetes: ponha aspas, ou use o `emenda.py` |
| Comando do Modal passou do tempo limite | Ele segue em segundo plano. Espere, não rode de novo: cobra outra vez |

## Como fazer com objeto filmado

1. Roteiro pela fórmula do `PREFERENCIAS.md`, uma ideia por cena, 2 a 4,5 s cada. Só escreva o que dá para ver no vídeo dele: não invente material, medida, preço nem função.
2. `falas.json` e narração como nos outros Reels (`narrar_eleven.py`), para ter o tempo de cada palavra.
3. Copie `exemplos/pb-mini-revolver/` para a pasta do lote. `mask.py` e `gun.py` recortam, `hero.py` junta as partes, `render.py` desenha as cenas (uma função por cena), `som.py` faz a trilha.
4. Antes do vídeo inteiro: `python3 render.py <cena> <segundo> <segundo>` desenha quadros soltos. Olhe texto em cima do objeto, objeto cortado na borda e branco estourado.
5. Render: um arquivo por cena, depois concat com cópia e o som por último. 1080 x 1920, 30 quadros por segundo, perto de 9 Mb/s.
6. Este jeito é leve (OpenCV, sem 3D): o vídeo de 30 s saiu em poucos minutos em duas CPUs. Pode rodar no Modal como os outros ou numa sessão do Claude na nuvem.

## Som

- Base discreta: pad grave e bumbo suave a 100 bpm.
- **Todo objeto que se mexe tem o seu som**, no instante do movimento: ponteiro faz tique, envelope faz papel, cadeado faz trinco, celular vibra, botão clica. Só sopro e pad não bastam: o Benjamim sentiu falta no Duet.
- Liste os movimentos de cada cena no `cena.py` e faça um `ev(...)` para cada um. `exemplos/pb-claude-duet/som.py` traz os sons prontos (relógio, campainha, papel, vibração, aviso, encaixe, trinco, baque, toque, envio) e roda no Mac sem custo.
- Sopro baixo em cada troca de cena, preso ao começo real da cena (`INI`). Confira o número da palavra: no Duet, a primeira versão saiu com sopros até 1,4 s antes da troca.
- Base e efeitos em faixas separadas. A base abaixa bastante com a voz; os efeitos abaixam só um pouco e ficam 5 a 10 dB abaixo dela.
- Vale a regra do `MOTION.md`: sem efeito é melhor que efeito feio. Prefira o banco do estúdio (`sons/`).

## Conferência antes de entregar

- [ ] Alguma cor fora do cinza?
- [ ] Texto encostando no objeto ou fora da margem?
- [ ] Objeto parado por mais de 1 s?
- [ ] Um objeto atravessando outro, ou sumindo no fundo?
- [ ] Nome do produto grande na primeira vez, e logo oficial inteira?
- [ ] Alguma ação cortada pela troca de cena?
- [ ] Algum objeto se mexe sem som, ou som fora do movimento?
- [ ] Mais de três recursos de cena no mesmo vídeo?
- [ ] Emenda da montagem aparecendo no fundo claro?
- [ ] Frase afirmando algo que o vídeo dele não mostra?
