# Limitações conhecidas

Verificado neste Mac em 06/12/2026: macOS 27.0, Apple Silicon, 16 GB, CapCut Desktop 9.9.0, Node 26.13.1, Python 3.14.10 no venv do kit, ffmpeg 9.1.

## O que o estúdio não faz

- **Não exporta o vídeo.** A exportação final é manual, no CapCut Desktop. Nenhum dos dois projetos exporta de forma confiável.
- **Não dá para ver o projeto sem reiniciar o CapCut.** O CapCut só relê a lista de projetos quando abre. Depois de salvar, feche e abra o app.
- **Não escreve com o CapCut aberto.** O CapCut guarda o projeto em memória e grava por cima ao fechar. O kit recusa salvar enquanto detecta o app rodando.

## Local (capcut-mcp-kit)

- Sem filtros de cor da aba Filtros, sem stickers com catálogo, sem recursos de IA do app (retoque, remoção de fundo, estabilização, legendas automáticas do CapCut).
- Correção de cor só por keyframes de saturação, contraste e brilho com o mesmo valor nas pontas.
- Projetos baixados da nuvem do CapCut guardam mídia em caminhos placeholder que o kit não resolve. Não abra esses projetos com o kit.
- Projeto sincronizado com a nuvem: depois de salvar, abra e feche no CapCut do Mac para ele subir a alteração. No celular, baixe de novo.
- Os drafts em andamento ficam em `~/Library/Application Support/capcut-mcp-kit/drafts.sqlite3` como pickles Python. Nunca importe uma pasta de estado de outra pessoa.
- Nomes de transições, animações e efeitos precisam ser exatos. Consulte com `capcut_list_types`.
- Faixa principal: o CapCut fecha buracos sozinho. Clipe que precisa de buraco vai em outra faixa.
- O formato escrito é o perfil `capcut_legacy`. Uma atualização do CapCut pode mudá-lo.

## Nuvem (promptcut)

- Exige conta CapCut, login OAuth com retorno em localhost e sessão local do Claude Code. Não funciona em sessão de nuvem nem no claude.ai.
- A região da conta precisa combinar com a da conexão.
- Gasta créditos em geração de imagem e vídeo. O rough cut por IA gasta sem mostrar cotação antes.
- Rascunhos de nuvem descartam keyframes no save. Nada de animação por keyframe ali.
- O nome do rascunho reseta a cada save. Renomeie só depois da última alteração.
- Abrir o rascunho primeiro no app desktop, antes do editor web, cria cópias numeradas que não recebem alterações seguintes.
- Música da biblioteca da CapCut não pode ser baixada. Ela só existe dentro do rascunho de nuvem.
- Fontes, transições, filtros, efeitos de texto, templates de texto e efeitos de rosto vêm como lista curada: o prompt não muda o resultado.
- Legendas: uma passagem por idioma. Em vídeo com dois idiomas, trechos curtos do segundo podem ficar sem legenda. Nunca preencher com tradução inventada.
- Desde a versão 0.5.1 o plugin informa à CapCut cada uso bem-sucedido, para recompensas de crédito. Desligue com `PROMPTCUT_NO_REWARDS=1`.
- Sem templates de legenda e sem balões na busca: só reaproveitando um já aplicado no rascunho.

## A ponte entre os dois

- Rascunho de nuvem (STDraft) e projeto local (`draft_info.json`) são formatos diferentes, sem conversão. Mover um projeto de um lado para o outro não é suportado por nenhum dos dois projetos.
- Identificadores não se traduzem: `vimo://` e `sid://` da nuvem não existem no local, e nomes exatos do CapCut local não existem na nuvem.
- O que cruza: arquivos de mídia baixados e legendas em SRT.

## Deste Mac

- **Disco apertado.** Com cerca de 2,6 GB livres, cabe o kit e o modelo Whisper pequeno. O modelo `turbo` ocupa 1,6 GB e deixa pouca folga. Comece com `small`.
- **Python 3.15 não serve** para o venv do kit: `torch` e `mlx` nas versões fixadas só têm wheel para Apple Silicon até o 3.14. O venv deste repositório foi criado com `python3.14`.
- **CapCut 9.9.0 aceita o template de 6.5.0 do kit,** provado em 06/12/2026: ele abre o projeto, migra a versão interna para 195.0.0, acrescenta as chaves que faltavam e cria a pasta `Timelines/`, preservando faixas, clipes, keyframes e texto. Detalhes em `docs/DECISOES.md`.
- **A miniatura do projeto fica preta** na lista do CapCut, porque o kit não gera `draft_cover.jpg`.
- 16 GB de RAM: não transcreva com o CapCut e um navegador pesado abertos.

## Wan 2.2 (studio-wan)

- Não é suportado oficialmente no Mac. O README do Wan pede NVIDIA com cerca de 24 GB e não cita Mac. O caminho usado aqui é ComfyUI com PyTorch MPS e modelo GGUF, que é da comunidade.
- MPS não carrega FP8: só GGUF ou fp16/bf16. Só o TI2V-5B é realista em 16 GB.
- Lento. Meça no primeiro teste antes de prometer qualquer prazo.
- Precisa de uns 15 GB livres para modelo, encoder, VAE e ComfyUI. Rode `node scripts/wan-doctor.mjs`.
- **Provado neste Mac em 10/12/2026** (M1, 16 GB, ComfyUI 0.48, torch 2.15 com MPS): `templates/wan-ti2v-5b-gguf-api.json` com TI2V-5B Q4_K_M e umt5 Q4_K_M, 384x672, 25 quadros (1 s a 24 fps), 20 passos. Levou 21 min no total: 16 min de amostragem (40 a 52 s por passo, mais lento com pouca RAM livre) e o resto carregando modelos e decodificando. Feche navegador e apps pesados antes.
- O resultado saiu nítido o bastante para conferir movimento, mas com verde saturado demais, quase neon. Ainda não se sabe se é do Q4, da resolução baixa ou do cfg 5.
- Pela conta, uma cena de 5 s em 704x1280 levaria horas neste Mac. Para cena de verdade, considere o `--servidor` apontando para um ComfyUI com GPU.
