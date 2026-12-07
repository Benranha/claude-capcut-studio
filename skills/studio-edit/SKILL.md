---
name: studio-edit
description: Monta o projeto no CapCut Desktop a partir do plano de edição, usando o servidor MCP local capcut-local: cria o projeto, importa vídeo, remove pausas, corta, adiciona legendas, música com ducking, títulos, imagens, transições, efeitos e movimentos de câmera, e organiza a timeline. Use para qualquer montagem ou alteração de projeto local do CapCut.
---

# Montar o projeto local

Esta é a etapa que escreve no CapCut. Tudo roda no servidor MCP `capcut-local`, com Whisper local e sem subir nada para a internet.

## Antes de começar

1. `node scripts/preflight.mjs`. Se houver bloqueio, resolva ou avise o usuário. O CapCut tem que estar **fechado**.
2. Confira o `modo` do manifest. Se for `nuvem`, pare: este vídeo pertence ao outro ramo.
3. Tenha o plano em mãos (`work/<slug>/plano.json`).

Nunca use `overwrite: true` sem o usuário pedir aquele projeto. Nunca abra com `capcut_open_project` um projeto que tenha campos de nuvem preenchidos.

## Fluxo de um vídeo falado

Esta é a sequência que cobre a maioria dos casos:

1. **Criar o projeto:** `capcut_create_draft` com largura, altura e fps do plano. 9:16 é 1080x1920. Guarde o `draft_id`.
2. **Transcrever:** `capcut_transcribe` com o caminho absoluto. Modelo `small` para começar, `turbo` quando a qualidade importar e houver disco. A primeira execução baixa o modelo, então avise que vai demorar. O transcript fica em cache.
   **Confira os nomes próprios antes de gerar legenda.** O Whisper escreve o que soa, não o que é. Num vídeo sobre o Claude ele escreveu "Cloud" dez vezes. Leia o transcript, corrija marca, nome de pessoa, nome de instituição e endereço de site direto no arquivo `.transcript.json` (texto e palavras), guarde o original ao lado como `.original`, e diga ao usuário o que trocou.
3. **Ver as pausas:** `capcut_detect_pauses` mostra quanto o vídeo encurta.
4. **Entrar com o vídeo sem as pausas:** `capcut_add_video_without_pauses`. Use `punch_in_zoom: 1.12` para alternar um enquadramento mais fechado e disfarçar os cortes secos.
5. **Legendas:** `capcut_add_auto_subtitles`, que alinha ao corte já feito. Linhas curtas, estilo social. Em 9:16, posicione acima do quinto de baixo.
6. **Trilha:** `capcut_add_background_music` com um arquivo do usuário. Ele enche a duração em loop e faz fades. Música da biblioteca da CapCut não existe aqui.
   **Meça antes de aplicar ducking.** Ducking serve para trechos longos de música sozinha. Some a duração das faixas de voz e divida pela duração do vídeo: acima de uns 90 por cento, os silêncios são só respiros de menos de um segundo, e o ducking vira bombeamento. Nesse caso deixe `duck_under` vazio e use volume constante, entre 0,12 e 0,18 com voz por cima. O ducking também só funciona depois de `capcut_transcribe`: sem transcript ele devolve zero trechos.
7. **Títulos:** `capcut_add_text`. A escala de tamanho é a do CapCut: cerca de 5 pequeno, 8 normal, 12 a 15 título grande. Posições vão de 0 a 1 a partir do canto superior esquerdo, com 0.5, 0.5 no centro.
8. **B-roll e logo:** `capcut_add_video` e `capcut_add_image`, com `target_start` para posicionar.
   **Sempre passe `start` e `end` no `capcut_add_video`.** Sem `end`, o clipe entra com duração zero e a timeline fecha mais curta sem erro nenhum. Confira com `capcut_get_timeline` e, na dúvida, com `capcut_view_frames`: clipe vazio responde "no clip at this time on the track".
9. **Movimentos de câmera:** veja quadros antes com `capcut_view_frames` e só então escolha. `capcut_list_camera_moves` mostra os que já estão no draft. Zoom pode mirar um ponto com `focus`.
10. **Transições e efeitos:** os nomes precisam ser exatos. Procure com `capcut_list_types` (por exemplo categoria `transition`, busca `dissolve`). A transição vai no clipe **anterior**.
11. **Conferir a timeline:** `capcut_get_timeline` mostra as faixas e onde cada uma termina.

Salvar é a etapa `studio-deliver`. Não salve aqui.

## Coisas que o CapCut impõe

- **Faixa principal sem buracos.** Clipes em `video_main` ficam encostados a partir do zero. O CapCut fecha qualquer buraco e empurra o que vem depois. Clipe que precisa de buraco vai em outra faixa.
- **Uma faixa não aceita sobreposição.** Item que sobreporia vai sozinho para a primeira faixa livre do mesmo tipo, e a resposta avisa. `auto_track: false` transforma isso em erro.
- **Transição no clipe anterior,** nunca no seguinte.
- **Editar clipe que já existia** no projeto: `capcut_list_clips` diz quais podem ser editados e por que não, e `capcut_edit_clip` corta ou move. Na faixa principal com ímã ligado, um corte mantém o início do clipe e fecha o espaço, e mover é recusado. `ripple_all` mantém títulos e música em compasso.
- **Movimentos de câmera** começam e terminam no enquadramento do próprio clipe. Em trecho já animado, `mode: "replace"` refaz e `"refuse"` dá erro.
- **Clipe do usuário costuma estar travado para edição.** `capcut_list_clips` diz o motivo em `locked_reason`. Dois casos reais: música em que o CapCut gravou detecção de batida, que vira "refers to a material the kit does not know (beats)", e faixa de áudio cuja duração na timeline difere da do arquivo por centésimos. Em ambos o kit só soma faixas novas. **Ele não ajusta volume de clipe existente, em nenhum caso.** Diga isso ao usuário com os números que ele deve usar, em vez de prometer o ajuste.
- **Arquivo dentro de `~/Movies` é referenciado onde está, não copiado** para dentro do projeto. Se o usuário apagar ou mover esse arquivo, a faixa some. Avise sempre que a mídia vier de lá, e ofereça copiar para a pasta do estúdio para o projeto ficar autossuficiente.

## Erros comuns

| Erro | O que fazer |
| --- | --- |
| Recusa porque o CapCut está aberto | Pedir para fechar o app e tentar de novo |
| Nome de transição, animação ou efeito desconhecido | Procurar o nome exato com `capcut_list_types` |
| Keyframe fora de qualquer clipe | Conferir o tempo contra a timeline |
| Backend não responde | `node scripts/preflight.mjs` e ver `vendor/capcut-mcp-kit/vectcut-api/server.log` |
| Transcrição devolve "running" | Chamar de novo com os mesmos argumentos; é a forma de esperar |

Registre cada passo relevante no manifest com `node scripts/manifest.mjs log`. Depois de montar, vá para `studio-review` antes de entregar.
