# Motion design: o que aprender com a referência

Referência: Reel de @gabeberaldo, "3 dicas pra tirar a cara de IA dos seus vídeos" (81 s, 720x1280, 30 qps), enviado pelo Benjamim em 24/12/2026 com o pedido "aprende". Aprender a técnica, não copiar: a TV laranja, o robô, o rosto em desenho, a fonte PP Mori e o texto são dele.

## Os quatro princípios

1. **Curva:** nada anda em velocidade constante. Entra rápido e freia no fim (`power3.out`, `expo.out`). Movimento linear só para mostrar o errado.
2. **Rastro (motion blur):** só no movimento rápido. O objeto estica na direção em que anda e deixa rastro que some; parado, fica nítido.
3. **Um elemento vira o próximo (one take):** em vez de cortar, uma peça da cena cresce e vira o fundo da seguinte. Na referência, a bolinha do gráfico escurece, cresce em círculo e cobre a tela em uns 0,2 s, e o título novo já aparece dentro dela.
4. **Atraso entre elementos:** as peças entram em fila, nunca todas juntas. Palavra entra no instante em que é dita.

## Texto na tela

- O texto falado **é** o título: no alto, à esquerda, uma ou duas linhas curtas, trocadas a cada frase. Não há caixa de legenda embaixo.
- Palavra que está sendo dita: cor cheia. Palavras já ditas: cinza. Palavra-chave: negrito, dentro de uma **moldura de seleção** fina com quatro quadradinhos nos cantos.
- Uma palavra-chave por frase.
- Tudo em minúsculas, ponto final na cor de destaque nas frases de efeito.

## Cor e fundo

- Três cores: destaque, escura, clara. O fundo alterna entre as três, e cada troca marca ideia nova.
- Fundo de destaque só para abrir item ("1.", "2.", "3.", número gigante) e para o pedido de seguir.
- No fundo escuro, um brilho fraco da cor de destaque atrás do objeto. No claro, sombra macia.
- **No nosso canal:** laranja #D86439, grafite #1F1B15, bege #F4ECE1, fonte Inter. Não usar o laranja nem a fonte dele.

## Composição

- Um objeto só por cena, grande, no centro. Muito espaço vazio e a parte de baixo livre.
- O desenho **mostra** o que a frase diz: curva sendo traçada, tesoura entre duas cenas, linha do tempo com blocos em escada.
- Um objeto volta o vídeo todo mudando de função (na referência, a TV). No nosso, escolher um por vídeo.
- Algo muda na tela a cada 1 a 1,5 s; a cena troca a cada 3 a 5 s.

## Roteiro

- Promessa com número já na primeira frase: "siga essas 3 dicas pra...". O problema aparece na imagem desde o quadro 1.
- Cada item: nome curto, o que é em uma frase, o que fazer.
- Pedido de seguir no **meio** (39 a 51 s), logo depois de entregar valor, com motivo sincero. No fim, só "salva pra não esquecer".
- Fala: 3,65 palavras por segundo no total, frases curtas.

## Som

- Não usar efeito genérico sugerido por IA. Usar o banco do estúdio (`sons/`) ou nenhum: sem efeito é melhor que com efeito feio.

## Conferência antes de entregar

- [ ] Alguma entrada em velocidade constante?
- [ ] Alguma troca de cena com corte seco que podia nascer de um objeto?
- [ ] Duas peças entrando no mesmo instante sem motivo?
- [ ] Mais de uma palavra em moldura na mesma frase?
- [ ] Mais de três cores ou de duas fontes?

## Como fazer

1. `falas.json` e narração como nos outros Reels (`narrar_eleven.py`, 3,8 a 4 palavras por segundo).
2. `cenas-motion.mjs` na pasta do vídeo e `node <skill>/gerador/gerar-motion.mjs [slug]`. O cabeçalho do arquivo explica os campos.
3. Render no Modal: `modal run <skill>/gerador/nuvem-motion.py --slugs a,b --teste "0,2.5"` para poucos quadros. Sem `--teste`, faz o vídeo inteiro: diga o custo e espere o ok. A voz não sobe.

- `de` é o ponto da cena anterior de onde a nova nasce: ponha em cima de um objeto da cor do próximo fundo.
- Uma moldura por frase. Ids não podem se repetir entre cenas do mesmo vídeo.
- Confira sempre o quadro 0 e um quadro no meio de cada troca.
