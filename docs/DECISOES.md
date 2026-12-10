# Decisões e provas

Registro do que foi testado, com o resultado medido. Datas no formato dia/mês/ano.

## 06/12/2026: instalação no Mac mini (Apple Silicon, 16 GB, macOS 27.0)

**Python 3.14, não 3.15.** O venv do backend foi criado com `/opt/homebrew/bin/python3.14`. Motivo: `torch 2.14.1` e `mlx 0.32.3`, versões fixadas nos locks do kit por causa do mlx-whisper, só publicam wheel para Apple Silicon até cp314. Com o 3.15, que é o `python3` padrão deste Mac, o `pip install` tentaria compilar do zero e falharia. O `setup.sh` do kit usa `python3` do PATH, então ele não foi usado: os passos equivalentes foram feitos à mão.

Resultado: ambiente Python com 1,3 GB, `flask`, `imageio`, `requests`, `json5` e `mlx_whisper` importando. Testes do backend: **460 passaram, 1 ignorado**, em 2 minutos. Testes do servidor MCP: **24 passaram**. Ou seja, o kit funciona no Python 3.14 apesar de ter sido fixado em 3.12.

**Claude Code atualizado de 2.1.274 para 2.1.337,** porque o Promptcut exige 2.1.292 ou mais.

**Promptcut 0.5.1 instalado** como plugin em escopo de usuário. A autenticação OAuth na conta CapCut continua pendente: é um passo de navegador.

**Nome do MCP local: `capcut-local`,** declarado no `.mcp.json` deste repositório, em escopo de projeto. O `setup.sh` do kit registraria como `capcut` em escopo de usuário, o que colidiria com o servidor `capcut` que o Promptcut traz da nuvem.

## 06/12/2026: prova do formato com o CapCut 9.9.0

Feita com mídia sintética do ffmpeg, backend apontado para `test-projects/` pela variável `CAPCUT_PROJECTS_DIR`, estado separado em `test-state/`. Nenhum projeto real foi tocado.

Fluxo executado pela API local, sem nuvem e sem créditos:

| Passo | Resultado |
| --- | --- |
| `create_draft` 1080x1920 30fps | ok, canvas gravado com razão `9:16` |
| `detect_pauses` em 20 s de áudio em blocos | achou os 5 blocos que o gerador criou, com 4 cortes, 14,39 s mantidos de 20 s, método `audio` |
| `add_video_without_pauses` com `punch_in_zoom` 1.12 | 5 segmentos na faixa principal |
| `add_text` título | ok |
| `add_background_music` volume 0.3, fade 2 s | ok, **`ducked_spans: 0`** |
| `add_image` logo como overlay | ok |
| `add_camera_move` `punch_in` 0 a 3 s | 1 clipe, keyframes gravados |
| `timeline` | 4 faixas: `video_main` 5 clipes, `text_main`, `music`, `image_main`; duração 14,386 s |
| `view_frames` em 0,5 s, 7 s e 13 s | 3 quadros; o de 7 s na timeline veio de 9,386 s do arquivo, ou seja o mapeamento através dos cortes está certo |
| `save_draft` com `expected_revision` | gravou a pasta do projeto, 38 MB, mídia copiada para `assets/` com nome por hash de conteúdo |

**Achado: o ducking depende do transcript.** `add_background_music` devolveu zero trechos abaixados porque não havia transcrição do vídeo. Para a música abaixar sob a voz, é preciso rodar `capcut_transcribe` antes. Isso está agora no fluxo da skill `studio-edit`.

**Comparação do JSON gerado com um projeto real do CapCut 9.9.0:**

| | Gerado pelo kit | CapCut 9.9.0 |
| --- | --- | --- |
| `version` | 360000 | 360000 |
| `new_version` | 110.0.0 | 195.0.0 |
| `platform.app_version` | 6.5.0 | 9.9.0 |

O projeto gerado tem todas as chaves do real menos oito: `draft_type`, `function_assistant_info`, `is_drop_frame_timecode`, `lyrics_effects`, `mixed_track_mode_on`, `path`, `smart_ads_info`, `uneven_animation_template_info`. Nenhuma chave sobrando. O espelho `template-2.tmp` ficou idêntico ao `draft_info.json`, como o CapCut faz.

**Marcadores de nuvem:** o projeto gerado traz `tm_draft_cloud_*_id` em -1, exatamente como o projeto local real. Então -1 não indica projeto de nuvem. O sinal de projeto baixado da nuvem é `draft_cloud_last_action_download` verdadeiro, `tm_draft_cloud_modified` acima de zero, ou algum desses ids diferente de -1. A regra no `CLAUDE.md` foi corrigida para isso.

### 06/12/2026, parte 2: o save na pasta real funcionou

Com o CapCut fechado e o preflight sem bloqueios, o `save_draft` gravou em
`~/Movies/CapCut/User Data/Projects/com.lveditor.draft/STUDIO-TESTE-01`, 38 MB.

Conferido no que foi gravado: canvas 1080x1920 com razão `9:16`, 30 fps, duração 14,386 s, quatro faixas (5 clipes de vídeo, 1 de áudio, 1 de imagem, 1 de texto), espelho `template-2.tmp` idêntico ao `draft_info.json`, e as três mídias copiadas para dentro da pasta do projeto, com nome por hash e todas existindo. O `draft_fold_path` aponta para a pasta real.

**O CapCut 9.9.0 lista o projeto.** Depois de reiniciar o app, a tela inicial mostra `STUDIO-TESTE-01` ao lado do `1206`, com duração 00:15.

Ressalva importante: esse 00:15 vem do campo `tm_duration` do `draft_meta_info.json`, que o próprio kit escreve. Então a listagem prova que o CapCut aceita a pasta e lê o metadado, mas **não prova** que ele interpreta a timeline. A miniatura sai preta porque o kit não gera `draft_cover.jpg`.

### 06/12/2026, parte 3: PROVADO, o CapCut 9.9 abre o projeto

O projeto foi aberto no CapCut 9.9.0 e a timeline carregou inteira. Visto na tela:

- quatro faixas na ordem certa: texto com "Teste do estudio", imagem `image_5ad27849414b7e96.png` cobrindo 14 s, vídeo com os cinco clipes cortados, e a trilha `audio_35ae118b7436f198.mp3` com o desenho do fade nas pontas
- painel de detalhes: proporção 9:16, 30.00 fps, caminho correto, mídia importada marcada como "Stay in original location"
- o player no fim da timeline, em 00:00:14:13, mostrava o contador do arquivo original em **19 s**. Isso confirma que os cortes por pausa são reais: 20 s de origem viraram 14,4 s de timeline

Confirmação objetiva pelo arquivo, com `scripts/verifica-abertura.mjs`: o CapCut reescreveu o projeto mantendo as quatro faixas e os oito clipes, duração 14,4 s.

**O CapCut atualiza o projeto no lugar.** Ao abrir, ele subiu `new_version` de 110.0.0 para 195.0.0, acrescentou as oito chaves que faltavam (`draft_type`, `function_assistant_info`, `is_drop_frame_timecode`, `lyrics_effects`, `mixed_track_mode_on`, `path`, `smart_ads_info`, `uneven_animation_template_info`), não removeu nenhuma, manteve o espelho `template-2.tmp` consistente e preservou os keyframes do punch-in e o texto do título.

**Ele também cria a pasta `Timelines/`.** Depois de aberto uma vez, o projeto ganha `Timelines/project.json` apontando para uma timeline com id próprio, com a cópia completa do conteúdo. O kit já entende esse formato: o `open_project` lê o seletor `Timelines/project.json`, a timeline principal que ele nomeia e cada cópia com seu hash. Então um projeto escrito pelo kit e depois aberto no CapCut continua podendo ser reaberto pelo kit.

Conclusão: o template de 6.5.0 que o kit carrega é aceito pelo CapCut 9.9.0, que o migra sozinho. Não é preciso refazer o template.

Observações menores: o CapCut não gerou `draft_cover.jpg`, então a miniatura na lista fica preta. O painel de mídia mostrou só o mp3, não o vídeo, embora o vídeo esteja na timeline.

## Escolhas de projeto

**Submódulos, não cópias.** Os dois repositórios entram em `vendor/` como submódulos git sem modificação. Vantagem: atualizar é um `git submodule update`, e as licenças de terceiros ficam claramente separadas do código próprio. O `NOTICE` registra cada uma.

**Scripts sem dependências.** Tudo em `scripts/` usa só módulos embutidos do Node, como o Promptcut faz. Ninguém precisa rodar `npm install` para usar o estúdio.

**Manifest por vídeo, com papel da mídia.** Cada arquivo registrado leva origem (`local` ou `nuvem`), papel (`principal`, `broll`, `overlay`, `trilha`, `referencia`) e hash do conteúdo. O papel evita falso positivo na revisão: na primeira versão o relatório acusava o logo de 400x400 por não estar na proporção 9:16, o que não faz sentido para um overlay. O hash é o que permite detectar arquivo trocado no mesmo caminho.

**Regra de posse no manifest.** O campo `modo` é `local` ou `nuvem`, nunca os dois, para o mesmo vídeo não ser editado nos dois sistemas.

**A revisão declara o que não verificou.** O relatório tem três listas, e a terceira existe para o estúdio nunca afirmar que olhou o que não olhou. Quadros, legendas contra a fala e mistura de áudio entram sempre nela, porque dependem de olhar e ouvir.

## 07/12/2026: montagem do Short do Einstein

Seis cenas criadas no HyperFrames, montadas no projeto `TNC Short Einstein 45s`: 1080x1920, 30 fps, 45 s, 5,6 MB. Cada cena entra em sequência, com corte seco. Sem áudio: a narração é gravada por último.

**Achado do kit, que custou uma montagem inteira:** `add_video` sem `end` explícito grava o clipe com duração zero. A primeira tentativa saiu com os seis clipes vazios e a timeline fechando em 40 s em vez de 45. O `view_frames` denunciou, respondendo "no clip at this time on the track" em todos os tempos. Passar `start` e `end` resolve. A skill `studio-edit` registra isso.

## 07/12/2026: narração, legendas e a recusa de sobrescrever

Narração no ElevenLabs, modelo `eleven_v4`, voz Luca (brasileira, jovem, descrita como expressiva). Contra a leitura linear: marcação de atuação trocando dentro da cena, não só entre cenas, mais reticências e uma palavra em maiúscula por cena. Duas versões por cena, 12 gerações, cerca de 19 centavos.

A narração somou 57,4 s contra 45 s de vídeo. Em vez de cortar o roteiro aprovado, cada cena foi esticada para o tempo da sua fala e os momentos de tela foram resincronizados. O Short passou de 45 s para 60,1 s.

Legendas geradas da própria narração: Whisper local em cada MP3, depois `add_auto_subtitles` por cena, que já desloca as marcas para a posição da cena na timeline. 37 legendas, em `transform_y -0.70` para não bater no texto de design das cenas.

**O kit recusou substituir o projeto**, porque ele tinha mudado no CapCut depois do último save. A mensagem ofereceu `capcut_open_project` ou `overwrite=true`. Nenhum dos dois foi usado sem autorização: a versão legendada foi salva com outro nome, `TNC Short Einstein 60s legendado`, deixando a versão do usuário intacta. Essa é a conduta padrão quando o usuário pode ter editado.

## 07/12/2026: a trilha, e por que sem ducking

O usuário escolheu a música e a colocou no CapCut. Ao abrir o projeto com `capcut_open_project`, os clipes dele apareceram travados para edição: a música por referir "um material que o kit não conhece (beats)", porque o CapCut gravou detecção de batida nela, e as faixas de narração por uma divergência de dois centésimos entre a duração na timeline e a do arquivo. Ou seja, o kit soma faixas mas não ajusta volume de clipe existente.

**Medição que mudou a recomendação:** a narração ocupa 57,47 s dos 60,1 s, 95,6% do tempo, e os únicos trechos sem voz são seis buracos de menos de meio segundo nas trocas de cena. Ducking existe para trechos longos de música sozinha. Aqui ele só produziria bombeamento em intervalos de 0,4 s. A decisão foi volume constante.

O usuário então exportou a música para `~/Movies/CapCut/1207.MP3`. A transcrição confirmou que é instrumental puro: o Whisper só devolveu alucinações típicas de faixa sem fala. A trilha entrou por `add_background_music` com `duck_under` nulo, volume 0,15, fade in de 1 s e fade out de 2,5 s, salva como `TNC Short Einstein 60s completo`.

## 10/12/2026: nuvem provada com vídeo real, e Whisper continua na legenda final

Login OAuth da conta CapCut feito por `/mcp`. O Short do Einstein completo (`.mov`, 60,1 s, 20 MB) subiu pelo `capcut-upload.mjs` e voltou com `vid` público. A legenda automática da CapCut (`auto_caption_submit`, pt-BR) respondeu em segundos com 28 falas cobrindo o vídeo inteiro, sem pedido de crédito ou assinatura.

Comparada com o Whisper local da mesma narração:

- A CapCut ouviu "Ohio State University" como "ao raio State University". O Whisper acertou.
- A CapCut escreve números por extenso ("quinze por cento", "e igual a m c ao quadrado"). O Whisper devolve "15%".
- A CapCut não põe pontuação nem maiúscula.

**Decisão:** a legenda final dos vídeos do canal continua saindo do Whisper local, conferido à mão. A legenda da CapCut serve para conferência rápida, ou para quem não instalou o Whisper. Nos dois casos, o transcript é revisado antes de entrar no vídeo.
