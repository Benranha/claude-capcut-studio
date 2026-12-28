#!/bin/zsh
# Renderiza, junta a voz e confere. Uso: zsh <skill>/gerador/renderizar.sh [slug]   (3 a 5 min por vídeo; até 3 em paralelo)
AQUI=${0:A:h}; MOTION=${AQUI:h:h:h}/vendor/promptcut/scripts/motion.mjs
for v in ${1:-$(node -p 'Object.keys(JSON.parse(require("fs").readFileSync("tempos.json"))).join("\n")')}; do for s in ${(f)v}; do (
 o="saida/$s/$s.mp4"; mkdir -p "saida/$s"
 node "$MOTION" hf render -w 2 -q delivery -f 30 -o "$PWD/mudo-$s.mp4" "src-$s" > "render-$s.log" 2>&1 &&
 ffmpeg -v error -y -i "mudo-$s.mp4" -i "src-$s/voz.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart "$o" &&
 ffmpeg -v error -xerror -i "$o" -f null - &&
 echo "$s ok: $(ffprobe -v error -select_streams v -show_entries stream=codec_name,width,height,r_frame_rate:format=duration -of csv=p=0 "$o" | tr "\n" " ") $(ffmpeg -hide_banner -nostats -i "$o" -map 0:a -af ebur128 -f null - 2>&1 | grep "I:" | tail -1)" || { echo "$s FALHOU"; tail -5 "render-$s.log"; }
) & done; done; wait
