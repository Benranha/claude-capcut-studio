---
name: studio-research
description: Busca referências e materiais e gera mídia na nuvem da CapCut para um vídeo do Claude CapCut Studio: templates, música, fontes, efeitos, imagens e vídeos por IA. Use quando o plano de edição tiver itens em falta que precisem vir da nuvem. Gasta créditos da conta CapCut e sempre pede autorização.
---

# Pesquisar e gerar na nuvem

Esta skill é a única que fala com a conta CapCut. Ela usa o plugin promptcut, cujas skills próprias (`capcut-connect`, `capcut-templates`, `capcut-materials`, `capcut-generate`, `capcut-upload`) têm as instruções detalhadas de cada ferramenta. Siga aquelas skills para a mecânica; siga esta para as regras do estúdio.

## Regras do estúdio

1. **Dinheiro é do usuário.** Mostre a cotação exata de créditos que a ferramenta devolveu e espere um sim claro. Nunca aprove no lugar dele. O rough cut por IA não dá cotação antes: diga isso antes de começar.
2. **Nunca gere o que já existe.** Olhe o manifest primeiro. Material do usuário vence material gerado.
3. **Nada sobe sem autorização.** Subir mídia manda o arquivo para a CapCut. Pergunte antes, mesmo que seja só uma referência.
4. **O que vem da nuvem não fica na nuvem.** Todo resultado útil é baixado por `studio-ingest` e entra no manifest com origem `nuvem`. Links de resultado expiram.
5. **Não misture os ramos.** Se o manifest está em modo `local`, nada de criar rascunho de nuvem para este vídeo. A nuvem aqui serve para produzir arquivos, não para montar a timeline.

## O que vale pedir à nuvem

| Precisa | Ferramenta | Observação |
| --- | --- | --- |
| Ideia de estrutura, ritmo, gancho | busca de templates | Serve como referência, não como arquivo. Resuma as direções úteis no plano |
| Imagem para B-roll, fundo, cartela | geração de imagem | Gere sem texto embutido: o texto vai no CapCut, editável |
| Clipe curto que não existe de filmagem | geração de vídeo | Caro. Pergunte se um B-roll real ou uma imagem com movimento de câmera não resolve |
| Música | busca de materiais | **Não pode ser baixada.** Só existe dentro de rascunho de nuvem. No modo local, use arquivo do usuário |
| Fonte, transição, filtro, efeito | busca de materiais | Identificadores `vimo://` só funcionam na nuvem. No local, use `capcut_list_types` |

A lista de fontes, transições, filtros, efeitos de texto, templates de texto e efeitos de rosto é curada: o prompt não muda o resultado. Diga isso ao usuário em vez de fingir que a busca entendeu o pedido.

## Descrever resultado com honestidade

Descreva só o que a resposta diz. Nunca adivinhe clima, andamento ou instrumento pelo título de uma música. Quando o resultado vier sem descrição, diga que escolheu pelo título e ofereça o link de prévia.

Se a busca não devolver nada que sirva, diga isso e sugira outra descrição. Não invente material.

## Fim da etapa

Escreva no plano o que foi decidido e deixe os itens novos em `falta` com a origem resolvida. Depois vá para `studio-ingest`.
