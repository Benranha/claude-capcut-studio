---
name: reels-claude-for-dummies
description: Cria os Reels e Shorts do Claude for Dummies (@claudefordummies_oficial) do começo ao fim, com roteiro no formato de gancho do Benjamim, narração com a voz do Benjamim no ElevenLabs, cenas animadas, conferência, legenda, texto da DM e agendamento. Use sempre que ele pedir vídeo, Reel, Short, lote, gancho ou hook do Claude for Dummies ou "canal do Claude", e também quando pedir para mudar algo nesses vídeos (gancho, ritmo, voz, visual, duração, final), porque a mudança precisa ser gravada nesta skill.
---

# Reels do Claude for Dummies

**Antes de escrever qualquer coisa, leia `PREFERENCIAS.md` desta pasta.** Lá estão as regras do Benjamim (as de postagem ficam em `PUBLICAR.md`), e elas valem mais que este arquivo. O pedido dele na conversa vale mais que as duas.

## Quando ele pedir uma mudança, atualize a skill

Faça isto na mesma resposta, sem esperar ele pedir:

1. Aplique a mudança no vídeo.
2. Decida se ela serve para os próximos. "O gancho tem que ser pergunta" serve. "Troca caneca por meia" é só daquele vídeo e não entra. Na dúvida, pergunte em uma linha.
3. Se serve, edite a regra em `PREFERENCIAS.md`. **Troque a regra antiga, não deixe duas que se contradizem.** Acrescente uma linha no histórico, com data e as palavras dele.
4. Se a mudança é técnica, altere também o arquivo certo: visual e efeitos em `gerador/gerar.mjs`, desenhos em `gerador/pecas.mjs`, fala errada em `gerador/pronuncia.json`. Rode um exemplo depois.
5. Se ele elogiar ou aprovar um vídeo com formato novo, guarde `falas.json` e `cenas.mjs` em `exemplos/`.
6. Diga em uma linha o que mudou na skill.

A versão pública da skill (`skills-gratis/reels-com-gancho/`, no site claude-capcut-studio.vercel.app) leva só a montagem, nunca o Instagram. Se a mudança servir para ela também, rode `zsh skills-gratis/empacotar-reels.sh` e pergunte antes de publicar de novo.

Só mude regra por pedido dele ou número medido, nunca por gosto próprio. Commit e push só quando ele pedir: o repositório é público, então nada de senha, token ou dado de seguidor aqui.

## Passo a passo

`SKILL` é esta pasta: `~/claude-capcut-studio/skills/reels-claude-for-dummies`. Quando esta skill roda pela conta do Claude, fora do Mac, `SKILL` é a pasta de onde este arquivo foi carregado, e as mudanças pedidas por ele viram uma proposta de atualização da skill.

1. **Tema e fatos.** Confira em página oficial tudo o que o vídeo afirma sobre o Claude (planos, limites, botões, datas). O que não foi confirmado não entra, ou é dito como dúvida ao Benjamim.
2. **Tipo de cada Reel.** Antes de produzir, pergunte ao Benjamim o tipo de cada Reel: **Normal**, **3D** ou **3D Premium** (regra em "Estilos do canal" do `PREFERENCIAS.md`). Normal: os passos abaixo. 3D: `LISO.md`. 3D Premium: `PB.md`. Só se ele pedir pelo nome: cena desenhada (skill `cenas-desenhadas`) e motion (`MOTION.md`). Os passos abaixo são do tipo Normal (texto e cartões); roteiro, voz, capa e publicação valem para todos.
3. **Roteiro.** Siga a fórmula do `PREFERENCIAS.md`. Se o tema tem situação e personagem, escreva em história, pelo `HISTORIA.md`. Se ele trouxe roteiro pronto, use as falas dele.
4. **Pasta do lote.** `cp -R SKILL/exemplos/cartoes-com-moldura ~/fila-tarefas/<lote>` e reescreva `falas.json` e `cenas.mjs`. Para novidade ou aviso, parta de `exemplos/novidade-do-claude`. A chave de cada vídeo (o slug) é igual nos dois arquivos e vira o nome do MP4.
5. **Narrar** com a voz "minha voz2OG" (ElevenLabs, Eleven v4; código em `PUBLICAR.md`). Confira os créditos, gere o texto inteiro do vídeo de uma vez e baixe como `<slug>.mp3` na pasta do lote. Depois rode `uvx --with faster-whisper --with numpy python SKILL/gerador/narrar_eleven.py <slug> [velocidade]`: ele corta uma fala por cena e grava `tempos.json`. O `narrar.py` (Antonio) serve só de rascunho grátis para medir a duração, e nunca vai no vídeo final.
6. **Gerar:** `node SKILL/gerador/gerar.mjs [slug]`.
7. **Olhar os quadros:** `zsh SKILL/gerador/fotos.sh fotos [slug]`. Abra cada folha e procure texto cortado, coisa sobreposta, cena vazia e primeiro quadro sem imagem. Corrija antes de renderizar.
8. **Renderizar:** `zsh SKILL/gerador/renderizar.sh [slug]`. Sai em `saida/<slug>/<slug>.mp4`, com `legendas.srt`. A linha "ok" traz tamanho, duração e volume (esperado 1080x1920 e perto de -14 LUFS).
9. **Capa planejada:** escreva o campo `capa` de cada vídeo no `cenas.mjs` e rode `node SKILL/gerador/capa.mjs [slug]`. Sai `saida/<slug>/capa.jpg` e a folha `capas.png`, no tamanho da grade. O cabeçalho do arquivo explica os campos. Em 3D, faça antes `liso.py capa <slug> <quadro>`.
10. **Mostrar ao Benjamim:** abra o MP4 na tela do Mac (`open`) e mande na conversa, com a capa. Ele quer ver antes de publicar. Diga que você não ouviu a narração e aponte trechos duvidosos.
11. **Legenda, DM e agendamento:** siga `PUBLICAR.md` desta pasta. Ele é só deste Mac (fora do Git) e nada sobe sem o ok dele.

## Como escrever as cenas

Uma cena por fala. Cada vídeo tem `chaves` (uma lista por cena, com as palavras que ganham moldura), `fundo` (um por cena) e `cenas` com `h` (HTML) e `a` (animações).

- **Fundo:** `""` bege, `"esc"` grafite, `"lar"` laranja.
- **Animação:** `["#id", "palavra", "efeito", atraso]`. Dispara quando a voz diz a palavra. A palavra precisa existir na fala; se ela se repete, vale a primeira.
- **Efeitos de entrada:** `up`, `pop`, `bate`. **Ênfase no que já está na tela:** `pulo`, `marca`, `risca`, `tarja`, `nitido` (tira o borrado), `zera` (esvazia barra), `some`, `flash`.
- **Área da cena:** 1080 de largura por 760 de altura. `at(x, y, largura, html, id)` posiciona. Margem de 90 dos lados. O texto da fala, no alto, já é automático. Sem `chaves`, sai o modelo antigo (`titulo` parado e legenda em caixa preta).
- **Peças** em `pecas.mjs`: `BAR` (linha com número ou ícone), `FIM` ("Comenta PALAVRA"), `P` (personagem com humor), `LIM` e `USO` (barra e tela de limite), `GEL`, `PRES`, `PRATO`, `MARK`. Classes prontas: `big`, `lead`, `kicker`, `stamp`, `card`, `bubble`, `pill`, `palavra`, `borr`, `risc`.
- **Ids diferentes** dentro do mesmo vídeo. Não use `h0`, `h1`... nem `bg0`: são do gerador, e o texto some.
- **Objeto que atravessa a tela:** `["#id", "palavra", "voa", atraso, [dx, dy, duração]]`.
- **Primeira cena:** a imagem principal não recebe efeito de entrada, só `pulo`, para o quadro inicial não ficar vazio.
- **Tela do Claude desenhada** leva o aviso "ilustração da tela".

## Problemas conhecidos

| Problema | O que fazer |
| --- | --- |
| "a voz marcou N palavras" | Escreva o número, símbolo ou sigla por extenso, ou use `pronuncia.json` |
| "palavra X" ao gerar | A palavra da animação não está naquela fala |
| edge-tts cai | O script já tenta 3 vezes, uma fala por vez. Espere e rode de novo |
| Whisper escreve "Cloud" | É "Claude". Use o SRT gerado, que vem do roteiro |
| Render falhou | Leia `render-<slug>.log` na pasta do lote |
