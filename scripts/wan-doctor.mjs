#!/usr/bin/env node
// Diagnóstico do Wan 2.2 neste Mac. Só módulos embutidos do Node. Não baixa nem instala nada.
//
//   node scripts/wan-doctor.mjs            imprime JSON
//   node scripts/wan-doctor.mjs --strict   sai com código 1 se houver bloqueio
//
// O caminho suportado é ComfyUI + PyTorch MPS + modelo em GGUF. O generate.py oficial do Wan
// foi escrito para NVIDIA e não é usado aqui.

import { existsSync, readdirSync, statfsSync } from 'node:fs'
import { homedir, totalmem } from 'node:os'
import { join } from 'node:path'

const MIN_FREE_GB = 15 // unet Q8 (5,4) + encoder de texto + VAE + ComfyUI + folga para as saídas
const MIN_RAM_GB = 16
const SERVER = process.env.COMFYUI_URL || 'http://127.0.0.1:8188'

export function comfyDir() {
  return process.env.COMFYUI_DIR || join(homedir(), 'ComfyUI')
}

export function freeGB(path) {
  try {
    const s = statfsSync(path)
    return +((s.bsize * s.bavail) / 1e9).toFixed(2)
  } catch {
    return null
  }
}

function listGguf(dir) {
  try {
    return readdirSync(dir).filter((f) => f.toLowerCase().endsWith('.gguf'))
  } catch {
    return []
  }
}

async function serverUp() {
  try {
    const r = await fetch(`${SERVER}/system_stats`, { signal: AbortSignal.timeout(2500) })
    return r.ok
  } catch {
    return false
  }
}

export async function wanDoctor() {
  const bloqueios = []
  const avisos = []
  const dir = comfyDir()
  const temComfy = existsSync(join(dir, 'main.py'))

  const ehAppleSilicon = process.platform === 'darwin' && process.arch === 'arm64'
  if (!ehAppleSilicon) avisos.push('Não é um Mac Apple Silicon: este guia vale para MPS.')

  const ramGB = +(totalmem() / 1073741824).toFixed(1)
  if (ramGB < MIN_RAM_GB) {
    avisos.push(`RAM de ${ramGB} GB. Com menos de ${MIN_RAM_GB} GB, só o GGUF Q4_K_M e vídeo curto e pequeno, com tudo mais fechado.`)
  }

  const livre = freeGB(temComfy ? dir : homedir())
  if (livre !== null && livre < MIN_FREE_GB) {
    bloqueios.push(`Só ${livre} GB livres. Precisa de uns ${MIN_FREE_GB} GB. Libere espaço ou aponte COMFYUI_DIR para um SSD externo.`)
  }

  const unets = listGguf(join(dir, 'models', 'unet'))
  const modelo = unets.filter((f) => /wan2\.?2.*ti2v.*5b/i.test(f))
  const encoder = [
    ...listGguf(join(dir, 'models', 'text_encoders')),
    ...listGguf(join(dir, 'models', 'clip'))
  ].filter((f) => /umt5/i.test(f))
  const nodeGguf = existsSync(join(dir, 'custom_nodes', 'ComfyUI-GGUF'))

  const pendencias = []
  if (!temComfy) pendencias.push(`ComfyUI não encontrado em ${dir} (defina COMFYUI_DIR se estiver em outro lugar)`)
  if (temComfy && !nodeGguf) pendencias.push('custom node ComfyUI-GGUF ausente em custom_nodes/')
  if (temComfy && modelo.length === 0) pendencias.push('modelo Wan2.2-TI2V-5B em GGUF ausente em models/unet/')
  if (temComfy && encoder.length === 0) pendencias.push('encoder de texto umt5 em formato que o Mac carregue (GGUF ou fp16, nunca fp8) ausente')

  const no_ar = await serverUp()

  return {
    ok: bloqueios.length === 0,
    mac_apple_silicon: ehAppleSilicon,
    ram_gb: ramGB,
    disco_livre_gb: livre,
    comfyui: { pasta: dir, instalado: temComfy, servidor_no_ar: no_ar, url: SERVER },
    modelo_gguf: modelo,
    encoder_texto: encoder,
    node_gguf: nodeGguf,
    pendencias,
    bloqueios,
    avisos
  }
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const r = await wanDoctor()
  console.log(JSON.stringify(r, null, 2))
  if (process.argv.includes('--strict') && !r.ok) process.exit(1)
}
