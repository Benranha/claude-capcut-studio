# Personagem estudante

O estudante do canal Toda a Natureza Canta, redesenhado em vetor e articulado: moletom mostarda com bolso canguru, calça oliva com barra dobrada, tênis creme e a lupa de cabo laranja pendurada no pescoço. É o mesmo desenho da imagem de referência, refeito em quatro rodadas de ajuste até ficar fiel.

Tudo roda no HyperFrames, local e de graça. Não usa Wan nem nuvem.

## Gerar uma cena

```bash
node scripts/personagem-cena.mjs --dir work/<slug> --gestos acenar,lupa --texto "O que tem nessa folha?"
cd work/<slug>/source
node ../../../vendor/promptcut/scripts/motion.mjs hf check
node ../../../vendor/promptcut/scripts/motion.mjs hf snapshot --composition main --frames 8
node ../../../vendor/promptcut/scripts/motion.mjs hf render --output ../exports/<slug>.mp4 --quality delivery
```

Os gestos entram na ordem da lista, com 0,4 s de respiro entre eles. Com `--texto` o boneco encolhe para 78% e uma cartela azul com o texto fica no alto da tela.

## Gestos

| Gesto | Duração | O que faz |
| --- | --- | --- |
| `acenar` | 2,9 s | Levanta o braço e acena com o antebraço, sobrancelhas para cima, pisca no meio |
| `lupa` | 4,7 s | Pega a lupa do peito, leva ao olho, o olho aparece aumentado e olha de um lado para o outro, devolve a lupa |
| `apontar` | 2,9 s | Aponta para cima e para a direita da tela, olhando para lá. Bom para apresentar um texto ou imagem |
| `pensar` | 3,0 s | Mão no queixo, olhos para cima, batendo os dedos |

Sempre presentes: respiração leve o tempo todo e uma piscada no final. Cada gesto termina com o boneco de volta à pose parada, então qualquer ordem funciona.

## Arquivos

- `estudante.js`: o desenho (SVG) e os gestos. Carregado na cena como `assets/estudante.js`.
- `fontes/Lora.ttf`: a fonte da cartela.
- `scripts/personagem-cena.mjs`: gera a cena a partir da lista de gestos.
- `tests/personagem.test.mjs`: confere que as durações do gerador batem com as da biblioteca.

## Criar um gesto novo

1. Escreva a função em `estudante.js`, no objeto devolvido por `desenhar`, com a assinatura `nome(tl, t)`. Ela anima as juntas a partir do segundo `t` e devolve `t + DURACAO.nome`, com o boneco de volta à `POSE`.
2. Ponha a duração em `DURACAO` nos dois arquivos (`estudante.js` e `personagem-cena.mjs`) e o nome em `GESTOS`.
3. Juntas disponíveis, todas com pivô já ajustado: `#cabeca`, `#ombroE`, `#cotoveloE`, `#maoE` (braço da esquerda da tela), `#ombroD`, `#cotoveloD` (braço da direita), `#olhos`, `#sobrancelhaE`, `#sobrancelhaD`, `#boca`, `#boneco` (corpo inteiro).
4. Olhe o gesto quadro a quadro com `hf snapshot --at <segundos> --no-end` antes de renderizar.

## Limites

- **Fonte:** a cartela usa Lora, da identidade do canal. O arquivo fica em `fontes/Lora.ttf` (licença livre SIL OFL, em `fontes/OFL.txt`) e o gerador copia para `source/assets/`.
- **De frente só:** o boneco não vira de lado nem anda. Isso pediria um segundo desenho.
- **Boca fixa:** ele não fala. Sincronizar a boca com a narração é um trabalho à parte.
