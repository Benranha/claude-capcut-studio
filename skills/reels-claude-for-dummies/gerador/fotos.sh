#!/bin/zsh
# Fotografa o começo do vídeo e o fim de cada cena. Uso: zsh <skill>/gerador/fotos.sh <pasta de saída> [slug]
AQUI=${0:A:h}; MOTION=${AQUI:h:h:h}/vendor/promptcut/scripts/motion.mjs; OUT=${1:?pasta de saída}; mkdir -p "$OUT"; OUT=${OUT:A}
for v in ${2:-$(node -p 'Object.keys(JSON.parse(require("fs").readFileSync("tempos.json"))).join("\n")')}; do for s in ${(f)v}; do (
 at=$(node -e 'const T=JSON.parse(require("fs").readFileSync("tempos.json"))[process.argv[1]];let t=0,o=[.1];T.forEach((e,i)=>{const f=e.at(-1)[1];o.push((t+f-.05).toFixed(2));t+=f+(i==T.length-1?.9:.28)});console.log(o.join(","))' "$s")
 d="$OUT/quadros-$s"; rm -rf "$d"; mkdir -p "$d/o"; node "$MOTION" hf snapshot --at "$at" -o "$d" "src-$s" > "$OUT/$s.log" 2>&1
 i=0; for f in $(ls "$d"/*.png | grep -v -i sheet | sort -V); do cp "$f" "$d/o/$(printf %02d $i).png"; i=$((i+1)); done
 ffmpeg -v error -y -i "$d/o/%02d.png" -vf "scale=400:-1,tile=4x3" -frames:v 1 "$OUT/$s.png" && echo "$OUT/$s.png" || { echo "$s FALHOU"; tail -5 "$OUT/$s.log"; }
) & done; done; wait
