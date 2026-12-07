---
name: studio-ingest
description: Traz para o disco o que foi gerado ou escolhido na nuvem da CapCut e registra tudo no manifest do vídeo, para a montagem local poder usar. Use depois de studio-research, antes de studio-edit. É a única ponte entre a nuvem e o projeto local.
---

# Trazer da nuvem para o disco

A nuvem e o projeto local não compartilham formato nem identificador. A única ponte é arquivo. Esta skill faz essa travessia e deixa rastro.

## O que cruza e o que não cruza

| Cruza | Não cruza |
| --- | --- |
| Imagem gerada (baixada como arquivo) | Música da biblioteca da CapCut: não pode ser baixada |
| Vídeo gerado (baixado como arquivo) | Fonte, transição, filtro, efeito: identificadores `vimo://` não existem no local |
| Legendas da nuvem, exportadas como SRT | Rascunho de nuvem inteiro: não há conversão para projeto local |
| Vídeo de slides ou motion graphics renderizado localmente | Template da CapCut: serve de referência, não de arquivo |

Quando o usuário pedir algo que não cruza, diga por que e ofereça o equivalente local: arquivo de música dele, nome exato de transição via `capcut_list_types`.

## Passos

1. **Baixar.** Use o script de download do promptcut (`download-media.mjs`), com uma lista JSON de `{url, name}` e nomes descritivos curtos. Destino: `work/<slug>/media/gerados/`. Links de resultado da CapCut são assinados e expiram, então baixe na mesma sessão em que gerou.
2. **Registrar cada arquivo:**
   ```bash
   node scripts/manifest.mjs add --dir work/<slug> --file work/<slug>/media/gerados/<arquivo> --origem nuvem --nota "<modelo e prompt curto>"
   ```
   O manifest grava hash, duração, resolução, fps e rotação. Isso é o que permite a revisão detectar depois que um arquivo foi trocado.
3. **Conferir o que chegou.** Abra as imagens e olhe. Vídeo gerado: `capcut_view_frames` ou ffprobe para confirmar duração e tamanho. Resultado que não serve é melhor descartado agora do que descoberto na revisão. A CapCut pode marcar mídia gerada com uma marca de IA: avise se aparecer.
4. **Legendas da nuvem,** quando usadas: salve como SRT por idioma, com nome `<video>.<idioma>.srt`, e entre no projeto com `capcut_add_subtitle`. Nunca preencha trecho sem legenda com tradução própria. Tradução só quando pedida, e rotulada como tradução no nome do arquivo e na resposta.
5. **Registrar a travessia:**
   ```bash
   node scripts/manifest.mjs log --dir work/<slug> --evento ingest --detalhe "N arquivos da nuvem"
   ```

## Cuidados

- Não renomeie nem mova arquivo já registrado sem registrar de novo: a revisão vai acusar como faltando.
- Não apague o original de nada que o usuário deu.
- Arquivo fora de `~/Movies` é copiado para dentro do projeto pelo kit na hora de salvar. Arquivo dentro de `~/Movies` é referenciado onde está, então alterá-lo depois muda o projeto.

Com tudo no disco e no manifest, vá para `studio-edit`.
