---
name: studio-plan
description: Transforma uma ideia, roteiro ou arquivo de vídeo num plano de edição do Claude CapCut Studio: objetivo, público, estrutura narrativa, cenas, duração e formato. Use no início de qualquer vídeo novo, e também quando o usuário trouxer um arquivo bruto e não souber o que fazer com ele.
---

# Planejar o vídeo

Primeira etapa. Nada é escrito no CapCut aqui. A saída é um plano em JSON que as outras skills leem.

## 1. Entender antes de planejar

Use o que o usuário já disse. Pergunte no máximo duas coisas, e só o que trava o plano. Se ele disser "você decide", decida e explique a escolha depois.

O que precisa ficar definido:

- **Objetivo:** o que o vídeo precisa conseguir, em uma frase.
- **Público:** quem assiste e o que já sabe.
- **Formato:** 9:16 para Shorts, Reels e TikTok; 16:9 para YouTube longo; 1:1 para feed.
- **Duração alvo:** em segundos.
- **Material:** o que já existe no disco e o que falta.

Quando houver um arquivo de vídeo, inspecione antes de planejar, em vez de perguntar o que ele tem dentro:

1. `node scripts/manifest.mjs add --dir work/<slug> --file <arquivo> --origem local` devolve duração, tamanho, fps e rotação.
2. Se tiver fala, transcreva com `capcut_transcribe` (modelo `small` primeiro, que é mais rápido e ocupa menos disco). O transcript fica em cache ao lado do arquivo.
3. Veja quadros com `capcut_view_frames` a cada N segundos. Isso mostra o que o transcript não mostra: enquadramento, outra pessoa em cena, menu da câmera, espaço acima da cabeça.
4. `capcut_detect_pauses` diz quanto o vídeo encurta se as pausas saírem.

Vídeo de celular vem muitas vezes em paisagem com marca de rotação. O manifest já corrige largura e altura quando isso acontece. Confirme o formato com o usuário se ainda houver dúvida.

## 2. Escrever o plano

Crie `work/<slug>/plano.json` seguindo `templates/plano-de-edicao.schema.json`. O essencial:

```json
{
  "objetivo": "...",
  "publico": "...",
  "formato": "9:16",
  "duracao_alvo_s": 60,
  "modo": "local",
  "cenas": [
    { "id": "gancho", "segundos": 4, "o_que_aparece": "...", "texto_na_tela": "...", "fonte": "fala.mp4 0:03-0:07" }
  ],
  "trilha": { "tipo": "arquivo_do_usuario", "arquivo": "musica.mp3", "volume": 0.3, "ducking": true },
  "legendas": { "fonte": "whisper_local", "estilo": "social, linhas curtas" },
  "falta": ["b-roll da bancada"]
}
```

Regras do plano:

- **Nunca invente fato, número, preço ou citação.** Sem fonte, escreva de forma qualitativa. Marque o que não deu para verificar.
- O gancho são os primeiros 3 segundos. Diga o que aparece e o que se ouve ali.
- Calcule tempo de leitura: cerca de 3 palavras por segundo, e nunca menos de 1,5 segundo por linha na tela.
- Em 9:16, deixe texto fora do quinto de baixo, do décimo de cima e da borda direita, onde Reels e TikTok põem os botões.
- `modo` é `local` ou `nuvem`, nunca os dois. O padrão é `local`.
- Em `falta`, liste o que não existe ainda. Essa lista é o que `studio-research` vai buscar ou gerar.

## 3. Mostrar e seguir

Mostre as cenas em tabela no chat e espere um OK sobre a direção. Depois disso, construa sem perguntar de novo, a não ser que algo mude a direção.

Registre o plano fechado: `node scripts/manifest.mjs log --dir work/<slug> --evento plano --detalhe "<resumo em uma linha>"`.

Em seguida vá para `studio-research` se houver algo em `falta`, ou direto para `studio-edit`.
