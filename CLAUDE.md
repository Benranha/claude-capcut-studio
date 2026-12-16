# Claude CapCut Studio

Estúdio de produção e edição de vídeo. O Claude Code é o coordenador. O CapCut Desktop é o ambiente de edição e de entrega.

Escreva em português do Brasil, sem travessão.

## Criar, não só montar

O estúdio produz vídeo novo, não só edita o que foi gravado. Cena de texto, abertura, explicador, gráfico e contador são escritos em HTML e renderizados em MP4 na própria máquina, pelo HyperFrames, sem crédito e sem nuvem. Veja `studio-create`. O que não dá para desenhar, como cena fotorrealista com pessoa e câmera real, continua vindo de filmagem ou do Google Flow.

A narração é do Benjamim. Voz sintetizada só como trilha de rascunho, sempre avisando que é provisória.

## Os dois mundos, e quem manda em quê

| | Local (`capcut-local`) | Nuvem (`plugin:promptcut:capcut`) |
| --- | --- | --- |
| O que é | Servidor MCP do capcut-mcp-kit, escreve projetos do CapCut Desktop no disco | MCP hospedado da CapCut, rascunhos de nuvem no formato STDraft |
| Formato | `draft_info.json` na pasta de projetos | STDraft, identificadores `vimo://` e `sid://` |
| Responsável por | Cortes, legendas, música, títulos, câmera, timeline, projeto final | Gerar imagem e vídeo, buscar templates e materiais, rough cut por IA |

**O projeto local é a fonte de verdade do vídeo final.** Um rascunho de nuvem é um ramo separado. Nunca use os dois no mesmo vídeo.

A ponte da nuvem para o local é só por arquivo: mídia gerada é baixada para `media/gerados/` e registrada no manifest; legendas da nuvem viram SRT. Música da biblioteca da CapCut não cruza a ponte, porque não pode ser baixada. No fluxo local use arquivos de áudio do usuário.

Efeitos sonoros: antes de gerar som com crédito, procure no banco do estúdio (`node scripts/sons.mjs listar <termo>`) e na Openverse (`buscar`). Som bom que entrar num vídeo vai para o banco com nota; veja `sons/LEIA-ME.md`.

Transcrição padrão: Whisper local do kit. A da nuvem só se o usuário pedir.

## Antes de qualquer escrita no CapCut

Rode `node scripts/preflight.mjs` e obedeça ao resultado. Ele verifica CapCut fechado, backend no ar, espaço em disco e a pasta de projetos em uso.

Regras que não se negociam:

1. O CapCut tem que estar fechado para salvar. O kit recusa sozinho, mas avise o usuário antes em vez de deixar falhar.
2. Enquanto não houver autorização explícita do usuário para usar a pasta real, trabalhe com `CAPCUT_PROJECTS_DIR` apontando para `test-projects/`.
3. Nunca passe `overwrite: true` sem o usuário pedir aquele projeto específico.
4. Nunca abra com `capcut_open_project` um projeto que veio da nuvem do CapCut. O sinal, no `draft_meta_info.json`, é `draft_cloud_last_action_download` verdadeiro, ou `tm_draft_cloud_modified` acima de zero, ou algum `tm_draft_cloud_*_id` diferente de -1. Projeto local normal tem esses campos em -1, zero e falso. O kit não resolve os caminhos placeholder de projeto baixado da nuvem.
5. Use `expected_revision` nos saves quando tiver a revisão anterior.
6. Nunca apague mídia original. O kit já faz backup do que substitui, em `~/Movies/CapCut MCP Backups`.

## Autorizações do usuário

Pergunte antes e espere o sim para: gerar imagem ou vídeo na nuvem (mostre a cotação de créditos exata que a ferramenta devolveu), rough cut por IA (não há cotação prévia, diga isso), subir mídia para a CapCut, instalar dependências, salvar na pasta real de projetos.

Nunca diga que revisou um vídeo sem ter olhado quadros com `capcut_view_frames` ou medido com ffprobe.

## Ordem de trabalho

1. `studio-plan`: objetivo, público, formato, cenas, duração, plano de edição.
2. `studio-research`: templates, materiais e geração na nuvem, se o usuário quiser.
3. `studio-create`: cria as cenas que não existem, no HyperFrames, local e de graça. Cena fotorrealista, só se o usuário pedir, por `studio-wan` (lento e experimental no Mac).
4. `studio-ingest`: baixa o que veio da nuvem e registra no manifest.
5. `studio-edit`: monta o projeto local.
6. `studio-review`: confere arquivos, duração, sincronia, proporção e quadros. Gera relatório.
7. `studio-deliver`: salva, confirma backup, registra as alterações e lista o que falta fazer à mão.

Pule etapas que não se aplicam, mas nunca pule a revisão antes de entregar.

## Limites conhecidos

Leia `docs/LIMITACOES.md` antes de prometer qualquer coisa ao usuário. Em resumo: a exportação do vídeo é manual no CapCut, o CapCut precisa ser reiniciado para ver um projeto novo, a nuvem descarta keyframes, e o kit não faz filtros de cor, stickers nem recursos de IA do app.
