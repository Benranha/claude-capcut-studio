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

### Pendente: confirmação visual no CapCut

O passo que falta é abrir o projeto no CapCut 9.9 e ver que a timeline carrega. A tentativa de salvar na pasta real foi barrada pela checagem de segurança da sessão, então fica para ser feito com autorização:

```bash
# com o CapCut FECHADO
cd ~/claude-capcut-studio/vendor/capcut-mcp-kit/vectcut-api
CAPCUT_MCP_STATE_DIR=~/claude-capcut-studio/test-state ./venv/bin/python capcut_server.py &
T=$(cat ~/claude-capcut-studio/test-state/token)
curl -s -X POST http://127.0.0.1:9001/save_draft \
  -H "Content-Type: application/json" -H "X-CapCut-Kit-Token: $T" \
  -d '{"draft_id":"dfd_cat_1796609662_1ea2c8a3","project_name":"STUDIO-TESTE-01","request_id":"prova-visual"}'
# depois: abrir o CapCut e procurar o projeto STUDIO-TESTE-01
```

O que conferir ao abrir: a lista mostra o projeto, a timeline tem 5 clipes na faixa principal com cortes secos, o título aparece nos 3 primeiros segundos, a música vai até o fim, o logo fica no canto, e o primeiro trecho tem um leve zoom. Anote aqui o resultado.

Se o CapCut 9.9 recusar o projeto, a saída é gerar um template novo a partir de um projeto criado no 9.9 e apontar o perfil do kit para ele. O `1206`, projeto vazio que já existe na pasta, serve de base.

## Escolhas de projeto

**Submódulos, não cópias.** Os dois repositórios entram em `vendor/` como submódulos git sem modificação. Vantagem: atualizar é um `git submodule update`, e as licenças de terceiros ficam claramente separadas do código próprio. O `NOTICE` registra cada uma.

**Scripts sem dependências.** Tudo em `scripts/` usa só módulos embutidos do Node, como o Promptcut faz. Ninguém precisa rodar `npm install` para usar o estúdio.

**Manifest por vídeo, com papel da mídia.** Cada arquivo registrado leva origem (`local` ou `nuvem`), papel (`principal`, `broll`, `overlay`, `trilha`, `referencia`) e hash do conteúdo. O papel evita falso positivo na revisão: na primeira versão o relatório acusava o logo de 400x400 por não estar na proporção 9:16, o que não faz sentido para um overlay. O hash é o que permite detectar arquivo trocado no mesmo caminho.

**Regra de posse no manifest.** O campo `modo` é `local` ou `nuvem`, nunca os dois, para o mesmo vídeo não ser editado nos dois sistemas.

**A revisão declara o que não verificou.** O relatório tem três listas, e a terceira existe para o estúdio nunca afirmar que olhou o que não olhou. Quadros, legendas contra a fala e mistura de áudio entram sempre nela, porque dependem de olhar e ouvir.
