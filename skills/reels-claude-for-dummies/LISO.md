# 3D liso: o estilo do robozinho de brinquedo

Usado desde 24/12/2026 (TV Detox, árvore, material escolar, retrospectiva, tradução, controle remoto). Nasceu de um Reel de referência que o Benjamim mandou: "Eu quero um video nesse modelo, com esse visual, a voz, e os ganchos". Depois ele juntou com o texto do motion: "com esse mesmo estilo de texto aparecendo na tela, só que com aqueles itens em 3D".

É diferente da cena desenhada (lápis e aquarela, skill `cenas-desenhadas`). Se ele disser só "3D", é este. "Desenho", "lápis" ou "aquarela" é o outro.

## Visual

- Brinquedo liso: cantos redondos, sombra longa, chão bege com pontinhos. Robô laranja com antena amarela.
- Texto da fala no alto, palavra por palavra, com moldura na palavra-chave. Sem título fixo e sem caixa preta.
- Uma ação para cada frase, no instante da palavra. Algo muda a cada 1 ou 2 segundos.
- A câmera corre de lado até a próxima cena, com borrão. Nunca corte seco, menos dentro do mesmo lugar em Reel de história (`HISTORIA.md`).
- Uma metáfora por vídeo (a TV é uma casa, as propagandas são os inquilinos). Objeto que a pessoa conhece.
- Voz a uns 3,8 palavras por segundo, com pausas curtas.

## Como fazer

`LISO` é `SKILL/gerador/liso/liso.py`. Rode tudo na pasta do lote.

1. `falas.json`, voz e `narrar_eleven.py`, como no `SKILL.md`.
2. `python3 LISO preparar <slug>` cria `<slug>-3d/` com o motor, os tempos e a voz. Se não houver `cenas.js`, copia o exemplo.
3. Reescreva `<slug>-3d/motor3d/cenas.js`. Modelos: `exemplos/liso-retrospectiva/` e `exemplos/liso-volta-ao-trabalho/` (pilha de papel, caixas, calendário).
4. `python3 LISO prova <slug>` desenha 3 quadros por cena no Modal (menos de 1 centavo de dólar). Abra `folha.png` e corrija. Para rever alguns: `prova <slug> 0,120,300`.
5. Mostre os quadros, diga o custo e espere o ok. Um Reel de 25 s custou de US$ 0,03 a 0,07 e levou poucos minutos.
6. `python3 LISO tudo <slug>` e depois `python3 LISO fechar <slug>`. A voz não sobe para o Modal.
7. Capa: `python3 LISO capa <slug> <quadro>` tira a cena sem texto (escolha um quadro parado, com o gancho montado). Depois siga o passo 9 do `SKILL.md`, com `img` apontando para `capa3d.png`.
8. Abra `final.png` (um quadro por segundo) antes de mostrar o vídeo.

## Como escrever o `cenas.js`

- `CHAVE`: por cena, as palavras com moldura, em minúsculas e sem pontuação. `RODAPE`: por cena, fonte ou aviso pequeno, ou vazio.
- `FUNDO` (opcional): por cena, cor do fundo, do texto e luz. Serve para noite, fundo laranja do pedido e final quente. Exemplo com corte seco (`plano`, `so`) e gente com braço e expressão (`pessoa`): `exemplos/liso-historia-mei/`.
- `cenas`: uma função por fala, `(g, W, S, E)`. `g` é o grupo da cena, `W('palavra')` dá o segundo em que ela é dita (`W('palavra', 1)` é a segunda vez), `S` e `E` são o começo e o fim. Devolve `cam(t)`, com alvo `a` e distância `d`, e `anda(t)`, que posiciona tudo naquele instante.
- `P(objeto, t, quando, duração, tamanho)` faz o objeto entrar com balanço. `pulo(t, quando, altura)` faz pular.
- Enquadramento que funcionou: `a:[0, 2, .4]` e `d` de 15 a 17. Objetos entre x -1,8 e 1,8, com altura até uns 3,4, para não encostar no texto.
- Peças prontas em `base.js`:

| Tema | Peças |
| --- | --- |
| Personagens | `robo gente intruso caracol pisca` |
| Texto e sinais | `placa balao tx carta xis certo confete onda estrela` |
| Computador | `note2 janela linhas qr fone celular tecla teclado mic ondas doc seta` |
| Casa e escola | `tv sofa porta escola caderno lapis copo rolo cesta livro lista lupa caixa` |
| Tempo e viagem | `calendario ampulheta aviao mala torre folha peca foto` |
| Natal | `gorro arvore mao` |

- Objeto que vira personagem (foto com olhos e pés que corre), nuvem, roteador, wi-fi e cabo: `exemplos/liso-enviar/cenas.js`.
- Peça nova que ficou boa vai para `gerador/liso/base.js`.

## Cuidados que vieram de erro

- Se `tudo` passar de 5 min com `mudo.mp4` vazio, os quadros já estão prontos e só a montagem travou (26/12/2026). Não refaça: pare o `modal run`, baixe a pasta `v...` com `modal volume get reel-3d-liso`, monte com ffmpeg (30 qps, crf 16) e rode `fechar`.
- Dois vídeos ao mesmo tempo misturaram quadros. O motor atual separa as pastas; ainda assim, olhe `final.png` inteiro.
- Objeto alto passa por cima do texto: confira o **meio** de cada voo e pulo, não só o fim.
- Se a voz soletra algo ("F N") e a tela deve mostrar "Fn", corrija a palavra no `tempos.json` de `<slug>-3d`, sem mudar os tempos.
- Tela de aplicativo desenhada leva "Ilustração da tela" no `RODAPE`.
- Quadro quase vazio só na passagem entre cenas.
- Vídeo com a marca de um parceiro: troque as cores em `C` só na cópia do vídeo, use a logo oficial e mantenha o robô laranja. As regras de parceria estão em `PUBLICAR.md`.
