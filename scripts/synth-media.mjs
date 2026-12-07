#!/usr/bin/env node
// Gera mídia sintética para testar o estúdio sem tocar em material real.
//
//   node scripts/synth-media.mjs --out test-media [--seconds 20] [--ratio 9:16]
//
// Produz:
//   fala.mp4     vídeo com contador visível e trilha de "fala" em blocos, com pausas reais
//   broll.mp4    vídeo de B-roll com padrão diferente
//   musica.mp3   música sintética (acordes simples), para testar trilha e ducking
//   logo.png     imagem com fundo transparente, para testar overlay
//
// A "fala" são tons em blocos separados por silêncio, então detect_pauses tem o que achar.
// Whisper não vai transcrever palavras de verdade nisso: para testar legendas de verdade,
// grave 30 segundos falando e passe esse arquivo no lugar de fala.mp4.

import { execFileSync } from 'node:child_process'
import { mkdirSync } from 'node:fs'
import { join } from 'node:path'

const args = process.argv.slice(2)
const opt = (name, fallback) => {
  const i = args.indexOf(`--${name}`)
  return i === -1 ? fallback : args[i + 1]
}

const out = opt('out', 'test-media')
const seconds = Number(opt('seconds', 20))
const ratio = opt('ratio', '9:16')
const [w, h] = ratio === '16:9' ? [1920, 1080] : ratio === '1:1' ? [1080, 1080] : [1080, 1920]

mkdirSync(out, { recursive: true })

function ffmpeg(label, ffArgs) {
  process.stderr.write(`${label}... `)
  execFileSync('ffmpeg', ['-y', '-hide_banner', '-loglevel', 'error', ...ffArgs], { timeout: 180000 })
  process.stderr.write('ok\n')
}

// Blocos de "fala": [início, fim] em segundos, com pausas entre eles
const blocks = []
for (let t = 0.5; t + 2.5 < seconds; t += 4) blocks.push([t, Math.min(t + 2.5, seconds - 0.2)])
const speech = blocks.map(([a, b]) => `between(t,${a},${b})`).join('+')

const fala = join(out, 'fala.mp4')
ffmpeg('fala.mp4', [
  '-f', 'lavfi', '-i', `testsrc2=size=${w}x${h}:rate=30:duration=${seconds}`,
  '-f', 'lavfi', '-i', `sine=frequency=220:sample_rate=48000:duration=${seconds}`,
  '-filter_complex',
  `[0:v]drawtext=text='%{eif\\:t\\:d}s':fontsize=${Math.round(h / 12)}:fontcolor=white:x=(w-text_w)/2:y=(h-text_h)/2[v];` +
  `[1:a]volume='if(${speech},0.8,0)':eval=frame[a]`,
  '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p',
  '-c:a', 'aac', '-shortest', fala
])

const broll = join(out, 'broll.mp4')
ffmpeg('broll.mp4', [
  '-f', 'lavfi', '-i', `smptebars=size=${w}x${h}:rate=30:duration=8`,
  '-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', '-an', broll
])

const musica = join(out, 'musica.mp3')
ffmpeg('musica.mp3', [
  '-f', 'lavfi', '-i', `sine=frequency=330:duration=${seconds + 10}`,
  '-f', 'lavfi', '-i', `sine=frequency=440:duration=${seconds + 10}`,
  '-filter_complex', '[0:a][1:a]amix=inputs=2:duration=longest,volume=0.3[a]',
  '-map', '[a]', '-c:a', 'libmp3lame', '-q:a', '5', musica
])

const logo = join(out, 'logo.png')
ffmpeg('logo.png', [
  '-f', 'lavfi', '-i', 'color=c=0x00000000:s=400x400,format=rgba',
  '-vf', "drawtext=text='STUDIO':fontsize=64:fontcolor=white:x=(w-text_w)/2:y=(h-text_h)/2," +
         'drawbox=x=0:y=0:w=400:h=400:color=white@0.9:t=8',
  '-frames:v', '1', logo
])

console.log(JSON.stringify({
  out, ratio, width: w, height: h, seconds,
  files: { fala, broll, musica, logo },
  blocos_de_fala: blocks,
  nota: 'Whisper não acha palavras reais em tons. Para testar legendas de verdade, use uma gravação sua.'
}, null, 2))
