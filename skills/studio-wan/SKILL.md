---
name: studio-wan
description: Gera cenas fotorrealistas com o Wan 2.2 (IA de vídeo de código aberto) rodando no próprio Mac, por ComfyUI e modelo GGUF. Use quando o plano de edição tiver uma cena de pessoa, lugar ou câmera real que não dá para desenhar no HyperFrames nem filmar. É lento e experimental: avise isso antes.
---

# Cenas fotorrealistas com o Wan 2.2, no Mac

Esta skill preenche o buraco que o `studio-create` deixa: cena com pessoa, lugar e câmera real. O que ela gera entra no projeto como clipe normal, igual às cenas do HyperFrames.

## O que é verdade antes de começar

- **O `generate.py` oficial do Wan não serve no Mac.** O README pede NVIDIA com cerca de 24 GB de VRAM e não cita Mac. Não use o guia de 3 passos do PDF "Wan 2.2 + Claude" aqui.
- **O caminho que funciona é ComfyUI + PyTorch MPS + modelo GGUF.** Não é suportado pela Alibaba, é comunidade. Funciona, mas é lento.
- **MPS não carrega FP8.** Os arquivos `fp8_scaled` dos workflows de exemplo falham no Mac. Use o modelo em GGUF (Q8_0, cerca de 5,4 GB, ou Q4_K_M, cerca de 3,4 GB) e um encoder de texto umt5 em GGUF ou fp16, nunca fp8.
- **Só o TI2V-5B.** Os modelos de 14B não cabem num Mac de 16 GB.
- **Disco.** Contando modelo, encoder, VAE e ComfyUI, reserve uns 15 GB livres. O estúdio já registrou disco apertado neste Mac. Se faltar, aponte `COMFYUI_DIR` para um SSD externo.
- **Nunca prometa tempo nem qualidade.** Meça no primeiro teste e diga o número real ao usuário.

## Antes de gerar

1. Rode `node scripts/wan-doctor.mjs`. Ele mostra RAM, disco livre, se o ComfyUI está instalado, se o modelo GGUF e o encoder estão nos lugares certos e se o servidor está no ar. Obedeça aos bloqueios.
2. Se faltar instalação, **peça autorização** antes de instalar o ComfyUI, o custom node `ComfyUI-GGUF` e baixar os modelos (são vários GB). Os modelos GGUF do TI2V-5B estão em `QuantStack/Wan2.2-TI2V-5B-GGUF` no Hugging Face, na pasta `models/unet` do ComfyUI. Confira no próprio repositório o nome exato do encoder e do VAE que o workflow pede.
3. Suba o ComfyUI pelo terminal do usuário (`python main.py` na pasta do ComfyUI, com o Python do venv dele). Feche o CapCut e navegadores pesados: a memória é dividida com o sistema.
4. Primeiro workflow: abra no ComfyUI o modelo oficial "Wan2.2 5B video generation", troque o carregador do modelo para o nó GGUF e o encoder para a versão que o Mac carrega. Troque o texto do prompt positivo por `__PROMPT__`, a semente por `__SEED__` e exporte em **Workflow > Export (API)** para `work/<slug>/wan-api.json`. Isso é feito uma vez e vale para todos os planos.

## Do roteiro ao plano

1. Divida a cena em 1 a 3 planos curtos. No Mac, cada plano caro custa tempo, então comece pequeno.
2. Para cada plano, defina ângulo, cena, luz e movimento. Escreva o prompt **em inglês**, nesta ordem: ângulo, cena, luz, movimento, estilo.
3. Mostre a lista de planos ao usuário e espere o "ok" antes de gerar.
4. Faça um **teste curto e em resolução baixa** primeiro, só para medir o tempo e ver se a memória aguenta. Só depois suba o tamanho.

## Gerar

```bash
node scripts/wan-gerar.mjs --workflow work/<slug>/wan-api.json \
  --prompt "<prompt do plano em inglês>" \
  --saida work/<slug>/media/gerados/plano_01.mp4
```

Um plano por vez. Se o ComfyUI recusar o workflow ou ficar sem memória, diminua tamanho e duração, troque para o Q4_K_M e tente de novo. Não insista em repetir o mesmo plano sem mudar nada.

## Conferir e entrar no estúdio

1. Meça com `ffprobe`: tamanho, fps e duração. O Wan costuma sair em 24 fps e o projeto do canal é 30 fps. O CapCut aceita, mas confira antes de montar.
2. **Olhe de verdade** o resultado, quadro a quadro. Vídeo de IA tem erro de mão, rosto e física. O que não serve é descartado agora.
3. Registre:
   ```bash
   node scripts/manifest.mjs add --dir work/<slug> --file work/<slug>/media/gerados/plano_01.mp4 --origem local --papel broll --nota "Wan 2.2 TI2V-5B GGUF, seed <seed>, prompt: <resumo>"
   ```
4. Siga para `studio-edit` e entre por `capcut_add_video` **com `start` e `end` explícitos**.
5. Avise o usuário: a cena é gerada por IA e pode exigir o aviso de conteúdo sintético da plataforma onde ele publicar. Confira a regra da plataforma antes de publicar.

## Se o Mac não aguentar

Diga com franqueza e ofereça as saídas, sem gerar nada às cegas: usar o Space oficial do Wan no Hugging Face só para testar a qualidade, rodar o mesmo workflow em uma máquina remota com GPU (o `wan-gerar.mjs` aceita `--servidor` apontando para outro ComfyUI) ou usar filmagem ou o Google Flow, como já previa o `studio-create`.
