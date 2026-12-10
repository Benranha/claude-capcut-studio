---
name: studio-create
description: Cria do zero as partes de vídeo que ainda não existem, em vez de só montar material gravado: cenas animadas, aberturas, títulos em movimento, explicadores, gráficos, contadores e narração de rascunho. Tudo renderizado na própria máquina. Use quando o plano de edição tiver cena marcada como "falta" e ela puder ser desenhada em vez de filmada.
---

# Criar as partes que faltam

Esta skill produz vídeo novo. Ela roda antes de `studio-edit`, e o que ela gera entra no projeto como clipe normal, editável no CapCut.

Tudo aqui é local e gratuito. Nada sobe para a nuvem e nenhum crédito é gasto, com a única exceção da narração pelo ElevenLabs, que é opcional e pede autorização.

## Escolher a ferramenta certa

| A cena é | Ferramenta | Custo |
| --- | --- | --- |
| Texto, explicação, passo a passo, abertura, cartela, gráfico, números | **HyperFrames**: cena escrita em HTML com GSAP e renderizada em MP4 | grátis, local |
| Contador animado ou barra de progresso simples | `video_mograph_count` e `video_mograph_progress` do mcp-video | grátis, local |
| Animação que o HTML não dá conta, controlada por código | **Revideo** pelo mcp-video (`revideo_render_job`) | grátis, local |
| Cena fotorrealista, pessoa, lugar, câmera real | **Não dá para desenhar.** Filmagem do usuário, o Google Flow que ele já usa, ou o Wan 2.2 local pela skill `studio-wan` (lento, experimental, confira antes se o Mac aguenta) | fora do estúdio, ou grátis e local |
| Narração de rascunho, para sentir o ritmo antes de gravar | ElevenLabs | créditos, pedir autorização |

**Regra do canal Toda a Natureza Canta:** o Benjamim é o narrador. Voz sintetizada serve só como trilha temporária para testar o tempo da cena. Nunca entregue um vídeo com voz de IA como se fosse a narração final, e diga sempre que é provisória.

Ele já tinha descartado o ElevenLabs em outubro de 2026, por falta de um português do Brasil bom no plano grátis. Em 07/12/2026 ele mandou manter o motor ligado mesmo assim, para rascunho. Então ofereça quando ajudar a medir o ritmo, avise do custo em créditos e confira a qualidade do português antes de entregar a faixa.

## HyperFrames, o caminho principal

Chame sempre pelo runner do promptcut, nunca por `npx` nem instalação global:

```
node vendor/promptcut/scripts/motion.mjs hf <comando>
```

Dentro do estúdio o mcp-video também já está ligado ao mesmo HyperFrames, então as operações `hyperframes_*` dele funcionam sobre os mesmos projetos.

### Fluxo

1. **Pasta por filme:** `work/<slug>/source` com o projeto e `work/<slug>/exports` com os MP4.
   `motion.mjs hf init source --non-interactive --example blank --resolution portrait` (ou `landscape`, `square`).
2. **Uma composição por cena** em `source/compositions/<id>.html`, cada uma uma página completa do tamanho do quadro.
3. **Montar as cenas em ordem** no `source/index.html`, cada uma com seu `data-start` e `data-duration` na linha do tempo do filme.
4. **Conferir:** `motion.mjs hf check` e corrigir todo erro.
5. **Olhar antes de renderizar:** `motion.mjs hf snapshot --composition <id> --frames 4`. Ele salva uma folha de contato. **Abra e olhe de verdade**: texto cortado, sobreposição, contraste fraco, zona segura.
6. **Renderizar:** `motion.mjs hf render --composition compositions/<id>.html --output ../exports/<id>.mp4 --quality delivery`. Uma cena de 8 segundos em 1080x1920 leva cerca de 18 segundos.
7. **Medir:** `motion.mjs probe exports/*.mp4`. Tamanho, fps e duração têm que bater com o plano.
8. **Registrar:** `node scripts/manifest.mjs add --dir work/<slug> --file <mp4> --origem local --papel broll --nota "cena criada no HyperFrames"`.

### Regras de autoria

- **Raiz da composição** com `data-composition-id`, `data-width`, `data-height`, `data-start` e `data-duration` em segundos. Elementos com tempo próprio levam `class="clip"` com seus `data-start` e `data-duration`.
- **GSAP com a linha do tempo pausada**, registrada em `window.__timelines["<id da composição>"]`. O renderizador avança quadro a quadro.
- **Determinismo obrigatório:** nada de `Math.random()` sem semente, relógio, `setTimeout`, `requestAnimationFrame` movendo a imagem, nem dado buscado durante a renderização. Imagens, vídeo e fontes vão em `source/assets/` por caminho relativo.
- **Legibilidade:** mínimo de 48 px num quadro de 1080 de largura, contraste forte. Em 9:16, nada essencial no quinto de baixo, no décimo de cima nem na borda direita.
- **Tempo de leitura:** cerca de 3 palavras por segundo, nunca menos de 1,5 segundo por linha.
- **O primeiro quadro conta.** Animação que começa em opacidade zero deixa o quadro inicial vazio. Em Short, esse quadro é a miniatura no player. Comece com o essencial já composto e deixe o movimento para o que muda.
- **A duração da cena sai da narração, não do palpite.** Se o vídeo é falado, gere ou grave o áudio primeiro, meça com `ffprobe` e só então defina `data-duration`, com uns 0,4 segundo de folga. Num teste real a narração somou 57,4 segundos contra 45 de cenas planejadas: esticar as cenas preserva o roteiro aprovado, cortar o roteiro não. Depois de esticar, reposicione os momentos de tela para caírem junto com a frase correspondente.

### Personagem do canal

Para cena com o estudante do Toda a Natureza Canta, não desenhe de novo nem gere no Wan. Use a biblioteca em `personagens/estudante/`:

```
node scripts/personagem-cena.mjs --dir work/<slug> --gestos acenar,pensar,apontar,lupa --texto "..."
```

Ela escreve o `source/index.html` com o boneco articulado e os gestos em sequência. Depois siga o fluxo normal (check, snapshot, render). Gestos, durações e como criar um novo estão em `personagens/estudante/README.md`.

### Identidade visual

Nunca invente paleta quando já existe material. Extraia do próprio vídeo do cliente ou do canal:

```bash
ffmpeg -y -ss <s> -i <video> -frames:v 1 /tmp/pal.png
```

e conte as cores dominantes, as de destaque (saturação alta) e a cor do texto. Foi assim que a abertura do curso Claude for Dummies saiu com o bege `#F4ECE1`, o laranja `#D86439` e o grafite `#1F1B15` do próprio vídeo.

Para o canal Toda a Natureza Canta, use a identidade registrada na memória do projeto em vez de improvisar.

## Narração de rascunho

Só com autorização, porque gasta créditos. Gere pelo ElevenLabs, use como faixa temporária para medir o ritmo da cena e diga ao usuário que é provisória. Quando ele gravar a voz dele, troque a faixa e descarte a sintetizada.

## Entregar para a edição

Cena criada é um arquivo como qualquer outro. Depois de renderizar:

1. Registre no manifest com papel `broll` ou `principal`.
2. Siga para `studio-edit` e entre com ela por `capcut_add_video`, na posição que o plano pede.
3. Avise o usuário do que é editável: no CapCut ele reordena, corta, troca e remove a cena, e mexe em música e legenda. **O movimento e o texto de dentro da cena são parte do vídeo**: mudar exige editar o HTML e renderizar aquela cena de novo, o que você faz por ele.

## Erros comuns

| Problema | O que fazer |
| --- | --- |
| `hyperframes_not_found` no mcp-video | O HyperFrames não está instalado ou não foi encontrado. Rode `node vendor/promptcut/scripts/motion.mjs setup` e confira o caminho em `.mcp.json` |
| Quadro preto ou vazio | Confira se o id da composição bate com a chave em `window.__timelines`, se a linha do tempo está pausada e se os caminhos dos assets são relativos |
| Fonte errada na renderização | O HyperFrames baixa e fixa as fontes do Google Fonts na primeira vez. Sem internet, ele cai para a fonte do sistema |
| Renderização lenta ou travada | Mantenha uma renderização por vez e espere. Arquivo deixado por renderização que falhou não é resultado |
