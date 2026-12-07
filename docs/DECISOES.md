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

### Pendente: abrir o projeto e ver a timeline

A automação de interface do macOS está bloqueada (o osascript não tem acesso assistivo), então o duplo clique no projeto precisa ser feito à mão. Abra `STUDIO-TESTE-01` no CapCut e confira:

- a timeline carrega com 5 clipes na faixa principal, com cortes secos entre eles
- o título "Teste do estudio" aparece nos 3 primeiros segundos
- a trilha vai do começo ao fim, com fade no final
- o logo fica no canto
- o primeiro trecho tem um leve zoom (punch-in)

Depois de abrir e **fechar** o projeto, dá para confirmar objetivamente que o CapCut interpretou a timeline, comparando o que ele reescreveu:

```bash
node ~/claude-capcut-studio/scripts/verifica-abertura.mjs
```

Se o CapCut tivesse falhado em ler a timeline, ele reescreveria o projeto vazio ou com menos faixas.

## Escolhas de projeto

**Submódulos, não cópias.** Os dois repositórios entram em `vendor/` como submódulos git sem modificação. Vantagem: atualizar é um `git submodule update`, e as licenças de terceiros ficam claramente separadas do código próprio. O `NOTICE` registra cada uma.

**Scripts sem dependências.** Tudo em `scripts/` usa só módulos embutidos do Node, como o Promptcut faz. Ninguém precisa rodar `npm install` para usar o estúdio.

**Manifest por vídeo, com papel da mídia.** Cada arquivo registrado leva origem (`local` ou `nuvem`), papel (`principal`, `broll`, `overlay`, `trilha`, `referencia`) e hash do conteúdo. O papel evita falso positivo na revisão: na primeira versão o relatório acusava o logo de 400x400 por não estar na proporção 9:16, o que não faz sentido para um overlay. O hash é o que permite detectar arquivo trocado no mesmo caminho.

**Regra de posse no manifest.** O campo `modo` é `local` ou `nuvem`, nunca os dois, para o mesmo vídeo não ser editado nos dois sistemas.

**A revisão declara o que não verificou.** O relatório tem três listas, e a terceira existe para o estúdio nunca afirmar que olhou o que não olhou. Quadros, legendas contra a fala e mistura de áudio entram sempre nela, porque dependem de olhar e ouvir.
