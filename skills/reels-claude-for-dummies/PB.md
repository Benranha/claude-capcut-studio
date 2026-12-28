# 3D Premium: preto e branco, objeto real recortado e duas linhas de texto

O Benjamim chama este tipo de **3D Premium** (nome dado em 27/12/2026). É o "novo, do Mini Revólver".

Referência: Reel de @osantosslucas, "Por que animações com cara de I.A?" (97 s, vertical), enviado pelo Benjamim em 27/12/2026 com o pedido "eu quero um vídeo completo, baseado nesse modelo, pra aprender com ele". Aprender a técnica, não copiar: o computador com rosto, a moeda, o disco, as telas e o texto são dele.

Primeiro uso: propaganda do Mini Revólver (30 s), feita no mesmo dia. Os scripts estão em `exemplos/pb-mini-revolver/`.

## Quando usar

Quando o vídeo mostra um objeto ou produto de verdade, filmado no celular: propaganda, "olha o que chegou", comparação, detalhe de um aparelho. Para tela do Claude, lista ou novidade, os outros estilos servem melhor.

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

## Como fazer

1. Roteiro pela fórmula do `PREFERENCIAS.md`, uma ideia por cena, 2 a 4,5 s cada. Só escreva o que dá para ver no vídeo dele: não invente material, medida, preço nem função.
2. `falas.json` e narração como nos outros Reels (`narrar_eleven.py`), para ter o tempo de cada palavra.
3. Copie `exemplos/pb-mini-revolver/` para a pasta do lote. `mask.py` e `gun.py` recortam, `hero.py` junta as partes, `render.py` desenha as cenas (uma função por cena), `som.py` faz a trilha.
4. Antes do vídeo inteiro: `python3 render.py <cena> <segundo> <segundo>` desenha quadros soltos. Olhe texto em cima do objeto, objeto cortado na borda e branco estourado.
5. Render: um arquivo por cena, depois concat com cópia e o som por último. 1080 x 1920, 30 quadros por segundo, perto de 9 Mb/s.
6. Este estilo é leve (OpenCV, sem 3D): o vídeo de 30 s saiu em poucos minutos em duas CPUs. Pode rodar no Modal como os outros ou numa sessão do Claude na nuvem.

## Som

- Base discreta: pad grave e bumbo suave a 100 bpm.
- Sopro em cada troca de cena, tique por palavra, impacto na troca de palavra, clique no botão.
- Abaixe a trilha pela metade enquanto a voz fala.
- Vale a regra do `MOTION.md`: sem efeito é melhor que efeito feio. Prefira o banco do estúdio (`sons/`).

## Conferência antes de entregar

- [ ] Alguma cor fora do cinza?
- [ ] Texto encostando no objeto ou fora da margem?
- [ ] Objeto parado por mais de 1 s?
- [ ] Mais de três recursos de cena no mesmo vídeo?
- [ ] Emenda da montagem aparecendo no fundo claro?
- [ ] Frase afirmando algo que o vídeo dele não mostra?
