#!/usr/bin/env node
// Gera um plano de vídeo pelo ComfyUI local, usando um workflow exportado em formato API.
// Só módulos embutidos do Node.
//
//   node scripts/wan-gerar.mjs --workflow work/<slug>/wan-api.json \
//        --prompt "Low-angle shot of ..." --saida work/<slug>/media/gerados/plano_01.mp4 \
//        [--seed 42] [--servidor http://127.0.0.1:8188] [--timeout-min 60]
//
// No workflow, o texto do prompt positivo deve ser exatamente "__PROMPT__" e, se quiser
// controlar a semente, o valor da semente deve ser "__SEED__". Para exportar: no ComfyUI,
// menu Workflow > Export (API).

import { mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { dirname } from 'node:path'
import { randomUUID } from 'node:crypto'

function substitui(no, prompt, seed) {
  if (typeof no === 'string') {
    if (no === '__PROMPT__') return prompt
    if (no === '__SEED__') return seed
    return no
  }
  if (Array.isArray(no)) return no.map((x) => substitui(x, prompt, seed))
  if (no && typeof no === 'object') {
    return Object.fromEntries(Object.entries(no).map(([k, v]) => [k, substitui(v, prompt, seed)]))
  }
  return no
}

export function prepara(workflow, prompt, seed) {
  const texto = JSON.stringify(workflow)
  if (!texto.includes('"__PROMPT__"')) {
    throw new Error('O workflow não tem o marcador "__PROMPT__". Troque o texto do prompt positivo por ele e exporte de novo.')
  }
  return substitui(workflow, prompt, seed)
}

// Junta os arquivos de saída de qualquer nó, pois o nome da chave varia entre versões do ComfyUI.
export function arquivosDaSaida(entrada) {
  const achados = []
  for (const no of Object.values(entrada?.outputs || {})) {
    for (const lista of Object.values(no)) {
      if (!Array.isArray(lista)) continue
      for (const item of lista) {
        if (item && typeof item === 'object' && item.filename) achados.push(item)
      }
    }
  }
  return achados
}

const espera = (ms) => new Promise((r) => setTimeout(r, ms))

export async function gerar({ servidor, workflow, prompt, seed, saida, timeoutMin = 60 }) {
  const graph = prepara(workflow, prompt, seed)
  const r = await fetch(`${servidor}/prompt`, {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ prompt: graph, client_id: randomUUID() })
  })
  if (!r.ok) throw new Error(`ComfyUI recusou o workflow (${r.status}): ${await r.text()}`)
  const { prompt_id: id } = await r.json()

  const limite = Date.now() + timeoutMin * 60000
  let entrada = null
  while (Date.now() < limite) {
    const h = await fetch(`${servidor}/history/${id}`)
    if (h.ok) {
      const dados = await h.json()
      if (dados[id]) {
        entrada = dados[id]
        break
      }
    }
    await espera(3000)
  }
  if (!entrada) throw new Error(`Passou de ${timeoutMin} min sem terminar. O ComfyUI pode ainda estar gerando: ${servidor}/history/${id}`)
  if (entrada.status?.status_str === 'error') throw new Error(`O ComfyUI terminou com erro: ${JSON.stringify(entrada.status.messages?.slice(-1))}`)

  const arquivos = arquivosDaSaida(entrada)
  const video = arquivos.find((a) => /\.(mp4|webm|mov)$/i.test(a.filename)) || arquivos[0]
  if (!video) throw new Error('O ComfyUI terminou, mas não devolveu nenhum arquivo de saída.')

  const q = new URLSearchParams({ filename: video.filename, subfolder: video.subfolder || '', type: video.type || 'output' })
  const v = await fetch(`${servidor}/view?${q}`)
  if (!v.ok) throw new Error(`Não consegui baixar ${video.filename} (${v.status}).`)
  mkdirSync(dirname(saida), { recursive: true })
  writeFileSync(saida, Buffer.from(await v.arrayBuffer()))
  return { saida, arquivo_origem: video.filename, prompt_id: id }
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const arg = (nome, padrao) => {
    const i = process.argv.indexOf(`--${nome}`)
    return i > -1 ? process.argv[i + 1] : padrao
  }
  const caminho = arg('workflow')
  const prompt = arg('prompt')
  const saida = arg('saida')
  if (!caminho || !prompt || !saida) {
    console.error('Uso: node scripts/wan-gerar.mjs --workflow <api.json> --prompt "<texto>" --saida <arquivo.mp4> [--seed N] [--servidor URL] [--timeout-min N]')
    process.exit(2)
  }
  const seed = Number(arg('seed', Math.floor(Math.random() * 2 ** 31)))
  try {
    const r = await gerar({
      servidor: arg('servidor', process.env.COMFYUI_URL || 'http://127.0.0.1:8188'),
      workflow: JSON.parse(readFileSync(caminho, 'utf8')),
      prompt,
      seed,
      saida,
      timeoutMin: Number(arg('timeout-min', 60))
    })
    console.log(JSON.stringify({ ...r, seed }, null, 2))
  } catch (e) {
    console.error(e.message)
    process.exit(1)
  }
}
