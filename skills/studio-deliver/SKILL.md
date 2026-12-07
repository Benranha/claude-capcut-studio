---
name: studio-deliver
description: Entrega o projeto do Claude CapCut Studio: salva na pasta do CapCut Desktop, confirma backup, preserva os originais, registra as alterações e lista o que ainda precisa de revisão manual. Use como última etapa, depois da revisão.
---

# Entregar

## Antes de salvar

1. `node scripts/preflight.mjs`. O CapCut tem que estar fechado. Se estiver aberto, peça para fechar e espere.
2. A revisão de `studio-review` passou, ou o usuário aceitou o que sobrou.
3. Decida o nome do projeto com o usuário. Sem ponto, sem `..`, sem barra.

## Salvar

`capcut_save_draft` com `project_name`. Passe `expected_revision` quando tiver a revisão da última resposta, para o save falhar em vez de passar por cima de alteração de outro cliente.

Regras:

- **Primeira vez com aquele nome:** salva direto.
- **Mesmo nome, mesmo draft:** substitui, e a versão anterior vai para `~/Movies/CapCut MCP Backups`. Nada é apagado.
- **Projeto que este draft não salvou, ou que foi alterado no CapCut depois:** o kit recusa, e está certo. **Não use `overwrite` para contornar.** O usuário pode ter editado. Salve com outro nome, diga que as duas versões estão lado a lado e deixe ele comparar e apagar a que não quiser. Para somar a um projeto que ele editou, use `capcut_open_project`.

Leia os avisos da resposta. O save avisa, por exemplo, buraco na faixa principal, que o CapCut vai fechar. Avisos não são decoração: repasse ao usuário.

## Depois de salvar

1. **Confirme o backup.** A resposta diz para onde a versão anterior foi. Repita isso ao usuário.
2. **Registre:** `node scripts/manifest.mjs log --dir work/<slug> --evento entrega --detalhe "<nome do projeto>, revisão N"`. Grave também o nome do projeto no manifest.
3. **Diga como abrir:** o CapCut só relê a lista de projetos quando inicia. O usuário precisa **fechar e abrir o CapCut** para ver o projeto.
4. **Liste o que falta fazer à mão.** Seja específico, não genérico. Entram nessa lista:
   - A **exportação do vídeo**, que é sempre manual no CapCut.
   - Filtros de cor, stickers, máscaras e recursos de IA do app, que o estúdio não faz.
   - Qualquer item que a revisão marcou como não verificado, como a mistura final de áudio.
   - Qualquer escolha que você tomou no lugar do usuário e que vale conferir.
5. **Projeto sincronizado com a nuvem do CapCut:** depois de salvar, ele precisa abrir e fechar o projeto no CapCut do Mac para a alteração subir. No celular, baixar de novo. Avise só quando for o caso.

## O que nunca fazer

- Apagar ou sobrescrever mídia original.
- Dizer que o vídeo está exportado. O estúdio não exporta.
- Dizer que está pronto sem listar o que falta.
- Salvar na pasta real de projetos quando a sessão está em modo de teste com `CAPCUT_PROJECTS_DIR`.
