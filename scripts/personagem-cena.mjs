#!/usr/bin/env node
// Gera uma cena do HyperFrames com o personagem estudante fazendo uma sequência de gestos.
//
//   node scripts/personagem-cena.mjs --dir work/<slug> --gestos acenar,lupa [--texto "Olha só isso"]
//
// Cria work/<slug>/source (se não existir), copia o personagem para source/assets e escreve o index.html.
// Depois: hf check, hf snapshot e hf render, como em qualquer cena (veja skills/studio-create).

import { spawnSync } from 'node:child_process'
import { copyFileSync, existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const RAIZ = resolve(dirname(fileURLToPath(import.meta.url)), '..')
const LIB = join(RAIZ, 'personagens/estudante/estudante.js')
const FONTE = join(RAIZ, 'personagens/estudante/fontes/Lora.ttf')

// Mesmos valores de personagens/estudante/estudante.js, para calcular a duração sem abrir o navegador
export const DURACAO = { acenar: 2.9, lupa: 4.7, apontar: 2.9, pensar: 3.0 }
export const GESTOS = Object.keys(DURACAO)

const PAUSA = 0.4 // respiro entre um gesto e o próximo
const INICIO = 0.3 // o primeiro quadro mostra o boneco parado, já composto
const FINAL = 0.6

export function linhaDoTempo(gestos) {
  if (!gestos.length) throw new Error(`Diga ao menos um gesto. Disponíveis: ${GESTOS.join(', ')}`)
  const ruins = gestos.filter((g) => !GESTOS.includes(g))
  if (ruins.length) throw new Error(`Gesto desconhecido: ${ruins.join(', ')}. Disponíveis: ${GESTOS.join(', ')}`)
  let t = INICIO
  const passos = gestos.map((g, i) => {
    const passo = { gesto: g, inicio: +t.toFixed(2) }
    t += DURACAO[g] + (i < gestos.length - 1 ? PAUSA : 0)
    return passo
  })
  return { passos, duracao: +(t + FINAL).toFixed(2) }
}

const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')

export function montaCena({ gestos, texto }) {
  const { passos, duracao } = linhaDoTempo(gestos)
  const escala = texto ? 0.78 : 1
  const chamadas = passos.map((p) => `      e.${p.gesto}(tl, ${p.inicio});`).join('\n')
  const cartela = texto
    ? `\n        <div id="texto"><p>${esc(texto)}</p></div>`
    : ''
  return `<!doctype html>
<html lang="pt-BR" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <script src="assets/estudante.js"></script>
    <style>
      @font-face { font-family: Lora; src: url("assets/Lora.ttf") format("truetype"); font-weight: 400 700; }
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { width: 1080px; height: 1920px; overflow: hidden; background: #1f4e68; }
      #root { position: relative; width: 100%; height: 100%; overflow: hidden; }
      #palco { position: absolute; inset: 0; overflow: hidden; }
      svg { display: block; }
      #texto { position: absolute; left: 110px; right: 110px; top: 200px; height: 230px; display: flex; align-items: center; justify-content: center;
        background: #0f4260; border-radius: 28px; box-shadow: 0 10px 10px rgba(15, 47, 68, .45); border-bottom: 10px solid #ea6113; }
      #texto p { font-family: Lora, serif; font-weight: 700; font-size: 72px; line-height: 1.15; color: #ffe3b3; text-align: center; padding: 0 40px; }
    </style>
  </head>
  <body>
    <!-- Gerado por scripts/personagem-cena.mjs. Gestos: ${gestos.join(', ')} -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="${duracao}" data-width="1080" data-height="1920">
      <div id="palco" class="clip" data-start="0" data-duration="${duracao}" data-track-index="0">
        <svg width="1080" height="1920" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg">
          <rect width="1080" height="1920" fill="#1f4e68" />
          <rect x="70" y="60" width="940" height="1680" rx="40" fill="#24566f" filter="url(#sombra)" />
          <rect id="grao" width="1080" height="1920" filter="url(#grao)" style="mix-blend-mode: multiply" />
        </svg>${cartela}
      </div>
    </div>
    <script>
      const e = Estudante.desenhar(document.querySelector("svg"), { escala: ${escala}, antesDe: document.querySelector("#grao") });
      const tl = gsap.timeline({ paused: true });
      e.respirar(tl, ${duracao});
${chamadas}
      e.piscar(tl, ${(duracao - 0.45).toFixed(2)});
      e.ligar(tl);
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
`
}

function args(argv) {
  const o = {}
  for (let i = 0; i < argv.length; i++) {
    if (argv[i].startsWith('--')) o[argv[i].slice(2)] = argv[i + 1]?.startsWith('--') || argv[i + 1] === undefined ? true : argv[++i]
  }
  return o
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const o = args(process.argv.slice(2))
  if (!o.dir || !o.gestos) {
    console.error('Uso: node scripts/personagem-cena.mjs --dir work/<slug> --gestos acenar,lupa,apontar,pensar [--texto "..."]')
    process.exit(2)
  }
  const gestos = String(o.gestos).split(',').map((g) => g.trim()).filter(Boolean)
  let html
  try {
    html = montaCena({ gestos, texto: typeof o.texto === 'string' ? o.texto : '' })
  } catch (err) {
    console.error(err.message)
    process.exit(2)
  }
  const dir = resolve(o.dir)
  const source = join(dir, 'source')
  if (!existsSync(join(source, 'hyperframes.json'))) {
    mkdirSync(dir, { recursive: true })
    const r = spawnSync('node', [join(RAIZ, 'vendor/promptcut/scripts/motion.mjs'), 'hf', 'init', 'source', '--non-interactive', '--example', 'blank', '--resolution', 'portrait'], { cwd: dir, stdio: 'inherit' })
    if (r.status !== 0) process.exit(r.status ?? 1)
  }
  mkdirSync(join(source, 'assets'), { recursive: true })
  mkdirSync(join(dir, 'exports'), { recursive: true })
  copyFileSync(LIB, join(source, 'assets/estudante.js'))
  copyFileSync(FONTE, join(source, 'assets/Lora.ttf'))
  writeFileSync(join(source, 'index.html'), html)
  const { passos, duracao } = linhaDoTempo(gestos)
  console.log(`Cena escrita em ${join(source, 'index.html')} (${duracao} s)`)
  for (const p of passos) console.log(`  ${p.inicio.toFixed(2)} s  ${p.gesto}`)
}
