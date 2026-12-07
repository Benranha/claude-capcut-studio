# Claude CapCut Studio: Relatório da Fase 1 (auditoria) e proposta da Fase 2 (arquitetura)

Data: 06/12/2026. Repositórios clonados em `~/claude-capcut-studio-pesquisa/`:

| Repo | Versão | Último commit | Licença |
| --- | --- | --- | --- |
| dsbabbar/promptcut | 0.5.1 | 03/12/2026 | MIT |
| simopa/capcut-mcp-kit | 0.12.1 (README diz 0.8) | 14/11/2026 | MIT (kit e capcut-mcp-server) + Apache-2.0 (VectCutAPI, com NOTICE) |

Nada foi instalado. Testes executados: `npm test` do Promptcut (81 testes, 0 falhas, sem dependências) e `claude plugin validate .` (passou com 1 aviso). Os testes do kit exigem `npm ci` e um venv Python, então não foram rodados.

## 1. Resumo executivo

Os dois projetos são complementares e quase não se sobrepõem. O Promptcut é um plugin do Claude Code sem servidor próprio: ele aponta para o MCP hospedado da CapCut e adiciona 10 skills e 7 scripts Node sem dependências. Ele dá acesso a IA generativa, busca de templates e materiais, legendas automáticas, rough cut por IA e edição de rascunhos na nuvem (formato STDraft). O CapCut MCP Kit é um servidor MCP local (Node, stdio) mais um backend Python (Flask, porta 9001) que escreve projetos do CapCut Desktop diretamente na pasta de projetos, com transcrição Whisper local, remoção de pausas, legendas sincronizadas, música com ducking, 77 movimentos de câmera por keyframes e um sistema de salvamento com journaling e backups.

Conclusão: a integração é viável, mas os dois sistemas não compartilham formato nem identificadores. O rascunho de nuvem (STDraft) e o projeto local (`draft_info.json`) são mundos separados e o próprio Promptcut documenta que mover um projeto entre eles não foi testado. A ponte prática é por arquivos de mídia e legendas: a nuvem gera imagens, vídeos e SRT; o local monta o projeto editável. Recomendo um repositório próprio que apenas orquestre (skills + camada de abstração), sem copiar código dos dois, e que o CapCut Desktop local seja a única fonte de verdade do projeto final.

Quatro bloqueios do seu Mac precisam ser resolvidos antes do protótipo: disco quase cheio (4,9 GB livres, o kit precisa de 2 a 3 GB), Python padrão 3.15 sem wheel do torch (usar o 3.14 instalado), Claude Code 2.1.274 abaixo do mínimo 2.1.292 que o Promptcut exige, e CapCut Desktop 9.9.0 nunca testado pelo kit (testado em 9.1).

## 2. Análise individual

### 2.1 Promptcut

Arquitetura: plugin do Claude Code (`.claude-plugin/plugin.json`, `.mcp.json` com dois servidores HTTP: `https://www.capcut.com/api/external_mcp` com OAuth e `/resource` sem login). Um hook `SessionStart` checa Node e ffmpeg. Scripts em Node puro: `capcut-upload.mjs` (upload para VOD/ImageX da ByteDance usando ticket de curta duração), `stdraft.mjs` (1357 linhas, editor local do documento STDraft: `new`, `summary`, `validate`, `apply` com cerca de 25 operações), `captions-to-subtitles.mjs` (SRT/VTT), `download-media.mjs`, `slides.mjs`, `slides-pptx.mjs`, `motion.mjs` (HyperFrames).

Skills: capcut-connect, capcut-upload, capcut-templates, capcut-materials, capcut-generate, capcut-captions, capcut-rough-cut, capcut-draft, capcut-slides, capcut-motion.

Ferramentas da nuvem usadas pelas skills (não há lista oficial no repo, os nomes vêm das skills): `capcut_get_profile`, `capcut_asset_upload_credential`, `capcut_batch_media_url`, `capcut_template_search` e polls, `search_capcut_material` (music, sound_effect, font, text_effect, text_template, video_effect, face_effect, transition, filter), `capcut_image_generate`, `capcut_video_generate`, `capcut_generation_poll`, `generation_result`, `capcut_generation_cancel`, `auto_caption_submit`/`auto_caption_query`, `capcut_ailab_start_edit`/`poll`/`submit_plan_response`, `video_preview`, `start_stdraft_session`, `get_stdraft_snapshot`, `check_stdraft_state`, `push_stdraft_snapshot`, `capcut_report_plugin_use`.

Autenticação: OAuth no navegador com callback em localhost. Só funciona em sessão local do Claude Code. A região da conta precisa coincidir com a da conexão.

Limitações relevantes: gera créditos (imagem, vídeo, rough cut sem cotação prévia); rascunhos de nuvem descartam keyframes; nome do rascunho reseta a cada save; abrir só no desktop cria cópias; música da biblioteca (`sid://`) não pode ser baixada; tipos curados (fontes, transições, filtros) ignoram o prompt; desde 0.5.1 reporta uso à CapCut para recompensas de crédito (desligável com `PROMPTCUT_NO_REWARDS=1`).

### 2.2 CapCut MCP Kit

Arquitetura: `capcut-mcp-server/` (TypeScript, SDK MCP, stdio por padrão, 27 ferramentas com contratos zod) chama `vectcut-api/` (Flask em 127.0.0.1:9001, 45 rotas, token compartilhado em `~/Library/Application Support/capcut-mcp-kit/token`, modo 600). O MCP server inicia o backend sozinho no primeiro uso.

Ferramentas: create_draft, add_video, add_audio, add_text, add_subtitle, add_image, add_effect, add_keyframe, add_sticker, list_types, save_draft, add_background_music, get_timeline, list_projects, open_project, list_clips, edit_clip, get_duration, transcribe, detect_pauses, add_video_without_pauses, add_auto_subtitles, add_camera_move, list_camera_moves, remove_camera_move, move_camera_move, view_frames.

Transcrição: mlx-whisper em Apple Silicon (modelos turbo 1,6 GB, large, small 481 MB), cache ao lado do arquivo, uma transcrição por vez. O `capcut_view_frames` extrai quadros com ffmpeg, o que permite revisão visual real.

Salvamento: staging + rename, backups em `~/Movies/CapCut MCP Backups`, journaling com recuperação após crash, lock por projeto e por draft, request_id idempotente, `expected_revision`. Recusa salvar com o CapCut aberto (detecta por `pgrep -x CapCut`, que funciona no 9.9.0).

Formato: perfil `capcut_legacy` (`draft_info.json` + espelho `template-2.tmp`). O projeto `1206` existente no seu Mac (CapCut 9.9.0) usa exatamente esse layout: `draft_info.json` idêntico a `template-2.tmp`, sem pasta `Timelines/`. O template do kit traz `new_version 138.0.0` e `app_version 6.5.0`; o seu projeto tem `new_version 195.0.0` e `app_version 9.9.0`, com quatro chaves a mais (`draft_type`, `function_assistant_info`, `mixed_track_mode_on`, `smart_ads_info`). O 9.9 provavelmente abre projetos do template antigo, mas isso precisa ser provado com um projeto sintético.

Limitações: stickers sem catálogo, sem filtros de cor, sem recursos de IA do app, reinício do CapCut para ver o projeto, projetos baixados da nuvem usam caminhos placeholder que o kit não lê, drafts em SQLite são pickles Python (não importar pastas de terceiros), Windows não testado, `setup.sh` usa `python3` do PATH.

## 3. Comparação de funcionalidades

| Capacidade | Promptcut (nuvem) | Kit (local) | Responsável proposto |
| --- | --- | --- | --- |
| Gerar imagem/vídeo por IA | Sim (créditos) | Não | Nuvem |
| Buscar templates | Sim | Não | Nuvem |
| Música/efeitos sonoros da biblioteca | Sim, só dentro de rascunho de nuvem | Não (precisa de arquivo local) | Nuvem só para rascunho de nuvem; local usa arquivos do usuário |
| Fontes, transições, filtros, efeitos | IDs `vimo://` | Nomes exatos do CapCut via `list_types` | Local (IDs não são conversíveis) |
| Transcrição | Nuvem (pode custar créditos, limitada a 1 idioma por passagem) | Whisper local, grátis, privado | Local; nuvem como alternativa |
| Remover pausas / jump cuts | Não | Sim, em uma chamada | Local |
| Rough cut por IA | Sim (sem cotação) | Não | Nuvem, opcional |
| Legendas sincronizadas | Sim (cues) | Sim (do transcript ou SRT) | Local |
| Keyframes / movimentos de câmera | Descartados pela nuvem | 77 movimentos | Local |
| Música com ducking | Sim (por corte de trechos) | Sim (por keyframes de volume) | Local |
| Editar projeto já existente do CapCut | Não (só rascunho de nuvem) | Sim (open_project, edit_clip) | Local |
| Ver quadros do vídeo | Não | `view_frames` | Local |
| Backups e integridade | Validação da CapCut e conflito de versão | Journaling, backups, locks | Local |
| Trabalhar com CapCut aberto | Sim | Não | Regra do orquestrador |
| Exportar vídeo final | Não | Não | CapCut Desktop, manual |
| Slides e motion graphics (HTML) | Sim (HyperFrames) | Não | Nuvem/local via arquivo MP4 |

Duplicações reais: legendas e música. Decisão: local é o padrão; nuvem só quando o usuário pedir um rascunho de nuvem.

## 4. Compatibilidade técnica com o Mac

| Item | Informado | Encontrado | Impacto |
| --- | --- | --- | --- |
| Node | 25.1.0 | 26.13.1 | OK. Promptcut pede 20+ (22+ para motion); kit pede 18+. Testes do Promptcut passaram no 26. |
| npm | 11.6.2 | 11.20.0 | OK |
| Python | 3.14.7 | 3.15.2 padrão; 3.14.10 em `/opt/homebrew/bin/python3.14` | O lock do kit foi gerado em 3.12. `torch 2.14.1` (exigido por mlx-whisper) tem wheel arm64 até cp314, não cp315. `mlx 0.32.3` idem. O `setup.sh` usa `python3` (3.15) e falharia. Solução: criar o venv com `python3.14`. |
| ffmpeg | não citado | 9.1 instalado | OK |
| Homebrew | não citado | 7.0.18 | OK |
| Claude Code | não citado | 2.1.274 | Promptcut exige 2.1.292+. Atualizar antes de instalar o plugin. |
| CapCut Desktop | instalado | 9.9.0, estava aberto durante a auditoria | Kit testado em 9.1. Layout de arquivos confere, mas precisa de validação. O kit recusa salvar com o app aberto. |
| Disco | não citado | 4,9 GB livres de 228 GB | Bloqueio. Kit: ~1,3 GB de pacotes + 0,5 a 1,6 GB de modelo Whisper. Liberar pelo menos 10 GB antes. |
| RAM | 16 GB | 16 GB | Whisper turbo cabe; evitar rodar CapCut, Whisper e navegador pesados ao mesmo tempo. |
| Portas | | 9001 livre; 3000 em uso por outro Node | Kit usa 9001 e stdio; sem conflito. |
| MCPs existentes | | só `myjournal` no escopo de usuário | Sem conflito de nomes hoje. |
| Pasta de projetos | | `~/Movies/CapCut/User Data/Projects/com.lveditor.draft` com 1 projeto (`1206`, vazio) | Caminho esperado pelo kit. |
| Whisper existente | | `~/whisper-models/ggml-small.bin` (formato whisper.cpp) | Não serve ao mlx-whisper; o kit baixa o próprio modelo do Hugging Face. |

Licenças: MIT + MIT + Apache-2.0 são compatíveis. Obrigações: manter `LICENSE` e `NOTICE` do kit, cabeçalhos de modificação nos arquivos Apache, e não copiar nada do plugin oficial CapCut x Codex (proprietário).

## 5. Arquitetura recomendada

Princípio: um agente coordenador (o próprio Claude Code com um `CLAUDE.md` e skills), não múltiplos processos. Os "agentes" da sua visão viram skills especializadas invocadas em sequência. Dois MCPs ficam como estão, sem fork, instalados como dependências externas (submódulos ou instalação separada), e o repositório próprio só adiciona orquestração.

```
Claude Code (coordenador, CLAUDE.md + skills do Studio)
 ├─ studio-plan        planejamento: objetivo, público, formato, cenas, plano de edição (JSON)
 ├─ studio-research    nuvem: templates, materiais, geração (Promptcut, com cotação e aprovação)
 ├─ studio-ingest      traz mídia da nuvem para o disco (download-media.mjs) e cataloga em manifest
 ├─ studio-edit        local: cria projeto, cortes, legendas, música, títulos, câmera (Kit)
 ├─ studio-review      verificação: arquivos, duração, sync, proporção, quadros (view_frames + ffprobe)
 └─ studio-deliver     salva, backups, log de alterações, lista do que falta revisar à mão
      │
      ▼
 Camada de abstração (scripts Node do Studio, sem dependências)
 ├─ manifest.json por projeto: mídias (origem nuvem ou local, hash, caminho), legendas, decisões
 ├─ regras de posse: um projeto local nunca é tocado pela nuvem; um rascunho de nuvem nunca é tocado pelo kit
 └─ pré-checagens: CapCut fechado? disco? mídia existe? conta logada? créditos autorizados?
      │
      ├─ MCP `plugin:promptcut:capcut` (nuvem)      ├─ MCP `capcut-local` (kit, stdio → Flask 9001)
      ▼                                             ▼
 Rascunhos de nuvem (STDraft)                 CapCut Desktop (pasta de projetos)
                                                    ▼
                                             Projeto editável + exportação manual
```

Decisões de responsabilidade:

1. Fonte de verdade do produto final: projeto local do CapCut Desktop escrito pelo kit. Rascunhos de nuvem são opcionais e tratados como ramo separado (nunca os dois no mesmo vídeo).
2. Ponte nuvem → local: só por arquivos. Imagens e vídeos gerados são baixados para `media/gerados/` e registrados no manifest com hash; legendas da nuvem viram SRT e entram por `capcut_add_subtitle`. Música da biblioteca CapCut não cruza a ponte (não pode ser baixada); no local se usa arquivo do usuário.
3. Transcrição padrão: Whisper local (grátis, privado). Nuvem só como alternativa explícita.
4. Integridade: antes de qualquer `save_draft`, o coordenador confirma CapCut fechado, usa `expected_revision`, e nunca passa `overwrite: true` sem autorização do usuário. Projetos com `draft_cloud_*`/`tm_draft_cloud_*` preenchidos no `draft_meta_info.json` (baixados da nuvem) são proibidos para o kit.
5. Testes: `CAPCUT_PROJECTS_DIR` apontando para uma pasta de teste, mídias sintéticas geradas com ffmpeg (`testsrc`, `sine`), nenhum projeto real.
6. Registro do MCP local sob o nome `capcut-local`, em escopo de projeto (`.mcp.json` do Studio), não `capcut` em escopo de usuário como o `setup.sh` faz, para não confundir com o `capcut` do Promptcut.

## 6. Estrutura sugerida do repositório

```
claude-capcut-studio/
├── README.md, LICENSE (MIT), NOTICE (cita Promptcut, kit, VectCutAPI, capcut-mcp-server)
├── CLAUDE.md                     regras do coordenador: ordem das etapas, limites, autorizações
├── .mcp.json                     capcut-local → vendor/capcut-mcp-kit/capcut-mcp-server/dist/index.js
├── .claude-plugin/plugin.json    (opcional, fase 4) empacotar as skills como plugin
├── skills/
│   ├── studio-plan/SKILL.md
│   ├── studio-research/SKILL.md
│   ├── studio-ingest/SKILL.md
│   ├── studio-edit/SKILL.md
│   ├── studio-review/SKILL.md
│   └── studio-deliver/SKILL.md
├── scripts/                      Node puro, sem npm install
│   ├── preflight.mjs             CapCut fechado, disco, backend, versões
│   ├── manifest.mjs              cria/valida manifest.json, hashes
│   ├── synth-media.mjs           gera mídias sintéticas com ffmpeg para testes
│   └── report.mjs                relatório de qualidade a partir do manifest + ffprobe
├── vendor/
│   ├── promptcut/                submódulo git (ou instalado como plugin, sem cópia)
│   └── capcut-mcp-kit/           submódulo git, sem modificações
├── templates/plano-de-edicao.schema.json
├── tests/                        testes dos scripts (node --test)
└── docs/ARQUITETURA.md, LIMITACOES.md, DECISOES.md
```

## 7. Riscos técnicos

| Risco | Gravidade | Mitigação |
| --- | --- | --- |
| Disco com 4,9 GB livres | Alta, bloqueia instalação | Liberar 10 GB+ antes; usar modelo Whisper `small` no início |
| CapCut 9.9 não testado pelo kit (template de 6.5.0) | Alta | Projeto sintético em pasta de teste, abrir no CapCut, confirmar que carrega; comparar `draft_info.json` gerado com o do projeto `1206` |
| Python 3.15 sem wheel do torch | Média | venv com `python3.14`; não alterar o lock sem testar |
| Claude Code 2.1.274 < 2.1.292 | Média | `claude update` antes do Promptcut |
| CapCut aberto durante save | Média | `preflight.mjs` recusa; o kit também recusa |
| Dois MCPs chamados `capcut` | Baixa | registrar como `capcut-local` |
| Créditos CapCut gastos sem querer | Média | Skill de pesquisa exige cotação e sim explícito; rough cut só com aviso de que não há cotação |
| Formato do CapCut muda em atualização | Alta a longo prazo | Pinar versão do CapCut nos testes; backups do kit; documentar em LIMITACOES.md |
| Sincronização de nuvem do CapCut Desktop sobrescrever edição local | Média | Nunca editar projetos com flags de nuvem; manter "Project sync" desligado nos testes |
| Rascunho de nuvem e projeto local do mesmo vídeo | Média | Regra de posse no manifest |
| Privacidade: upload de mídia para ByteDance e relatório de uso | Baixa | Perguntar antes de subir; oferecer `PROMPTCUT_NO_REWARDS=1` |
| 16 GB de RAM com Whisper turbo + CapCut | Baixa | Transcrever com CapCut fechado |

## 8. Plano de implementação por etapas

Entregas pequenas, cada uma verificável:

1. Preparar o Mac: liberar disco, `claude update`, confirmar `python3.14`. (sua ação)
2. Criar o repositório `claude-capcut-studio` com README, LICENSE, NOTICE, CLAUDE.md e os dois submódulos. Sem código ainda.
3. Instalar o kit em venv Python 3.14 (variante do `setup.sh` ou passos manuais equivalentes), registrar como `capcut-local` em escopo de projeto, backend com `CAPCUT_PROJECTS_DIR` de teste.
4. Prova de formato: criar projeto sintético 9:16 com um clipe `testsrc`, salvar, abrir no CapCut 9.9. Registrar resultado em LIMITACOES.md. Se falhar, parar e avaliar.
5. Instalar Promptcut como plugin, autenticar, rodar `capcut_get_profile` e uma busca de materiais (grátis). Nenhuma geração.
6. Scripts `preflight.mjs` e `manifest.mjs` com testes.
7. Skills `studio-plan` e `studio-edit` com o fluxo básico: vídeo falado → transcrever → remover pausas → legendas → música local → salvar.
8. Skill `studio-review` com `view_frames`, ffprobe, checagem de arquivos e relatório.
9. Skill `studio-research` e `studio-ingest`: geração com cotação, download, entrada no manifest e no projeto local.
10. Skill `studio-deliver`: log de alterações, lista de pendências manuais, backups confirmados.
11. Validação com um vídeo real seu, só depois de 4 a 10 passarem em mídia sintética.

## 9. Primeiro protótipo recomendado

"Short falado com legendas": um MP4 vertical sintético de 60 s (voz sintetizada ou gravação sua curta, cor sólida `testsrc`), fluxo 100% local: `capcut_create_draft` 1080x1920 → `capcut_transcribe` (modelo small) → `capcut_detect_pauses` → `capcut_add_video_without_pauses` com `punch_in_zoom` → `capcut_add_auto_subtitles` → `capcut_add_background_music` com um MP3 seu → `capcut_add_text` título → `capcut_view_frames` para revisão → `capcut_save_draft` em pasta de teste → abrir no CapCut 9.9. Isso prova formato, Whisper, ffmpeg e integridade sem gastar créditos nem tocar projetos reais. Só depois entra a nuvem (uma imagem gerada como B-roll, com cotação).

## 10. Comandos que precisarão da sua autorização

Nenhum foi executado. Agrupados por etapa:

Preparação do Mac:
- `claude update` (Promptcut exige 2.1.292+)
- liberar espaço em disco (você decide o quê)

Instalação do kit (fase 3, etapa 3):
- `python3.14 -m venv ~/claude-capcut-studio/vendor/capcut-mcp-kit/vectcut-api/venvs/<data>` e `pip install -r requirements.lock.txt` e `-r requirements-whisper-mlx.lock.txt` (cerca de 1,3 GB)
- `npm ci` e `npx tsc` em `capcut-mcp-server/`
- `claude mcp add capcut-local -s project -e CAPCUT_API_URL=http://localhost:9001 -- node .../dist/index.js`
- download do modelo Whisper do Hugging Face na primeira transcrição (481 MB small ou 1,6 GB turbo)

Instalação do Promptcut (etapa 5):
- `claude plugin install promptcut --marketplace dsbabbar/promptcut`
- autenticação OAuth em `/mcp` (você faz no navegador)
- aprovar `capcut_asset_upload_credential` quando houver upload

Operações que gastam créditos ou sobem mídia (sempre com pergunta antes):
- `capcut_image_generate`, `capcut_video_generate`, `capcut_ailab_start_edit`, `auto_caption_submit`, uploads

Operações de escrita no CapCut:
- `capcut_save_draft` fora da pasta de teste; qualquer `overwrite: true`; qualquer `capcut_open_project` em projeto real
