---
name: studio-review
description: Revisa um projeto do Claude CapCut Studio antes da entrega: confere que os arquivos existem, mede duração, proporção e resolução, procura problemas de sincronia, confere legendas e olha quadros de verdade. Gera um relatório de qualidade. Use sempre antes de entregar um vídeo.
---

# Revisar antes de entregar

Esta etapa nunca é opcional. Ela existe para o estúdio não afirmar que algo está certo sem ter olhado.

**Nunca diga que revisou visualmente sem ter chamado `capcut_view_frames` ou medido com ffprobe.** Se uma verificação não deu para fazer, diga qual e por quê.

## Verificações

1. **Mídia ainda está lá e igual:** `node scripts/manifest.mjs check --dir work/<slug>`. Isso compara o hash de cada arquivo com o que entrou. Arquivo trocado no mesmo caminho é um problema, não um detalhe.
2. **Timeline:** `capcut_get_timeline` com o `draft_id`. Confira as faixas, onde cada uma termina e se há aviso de buraco na faixa principal (o CapCut fecharia esse buraco e empurraria o resto).
3. **Duração:** compare o fim da timeline com `duracao_alvo_s` do plano. Diferença acima de 10 por cento merece aviso.
4. **Proporção e resolução:** o projeto tem que ter a largura e a altura do plano. Clipe que não enche o quadro precisa de fundo, senão sobra barra preta.
5. **Quadros:** `capcut_view_frames` no draft, a cada poucos segundos e também nos momentos que importam: o primeiro segundo, cada corte, onde entra título, onde entra o movimento de câmera. Olhe de verdade. Procure texto cortado, texto sobre rosto, barra preta, enquadramento que corta a cabeça, legenda fora da área segura.
6. **Legendas:** confira contra o transcript. Linha longa demais quebra errado em 9:16 (acima de cerca de 28 caracteres). Legenda não pode cair no quinto de baixo, onde o Reels põe os botões. Se o transcript tiver trecho com fala e sem legenda, diga quais tempos.
7. **Sincronia:** legenda e corte vêm do mesmo transcript, então o risco está no que foi movido depois. Se clipes foram cortados ou movidos sem `ripple_all`, títulos e música podem ter ficado para trás. Verifique na timeline e nos quadros.
8. **Áudio:** a trilha abaixa quando a voz fala? O fade final existe? `capcut_get_timeline` mostra as faixas de áudio; a prova final é ouvir no CapCut, e isso é tarefa do usuário.

## Relatório

Gere o relatório e mostre o resumo no chat:

```bash
node scripts/report.mjs --dir work/<slug> --draft <draft_id> > work/<slug>/relatorio.md
```

O relatório tem três listas: **conferido** (o que foi verificado e passou), **problemas** (o que está errado e precisa de correção) e **não verificado** (o que não deu para checar daqui, como a mistura final de áudio).

Problema encontrado volta para `studio-edit`. Só vá para `studio-deliver` quando a lista de problemas estiver vazia ou o usuário aceitar o que sobrou.
