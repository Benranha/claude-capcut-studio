#!/usr/bin/env node
// Checagens antes de escrever qualquer coisa no CapCut. Só módulos embutidos do Node.
//
//   node scripts/preflight.mjs            checa tudo e imprime JSON
//   node scripts/preflight.mjs --strict    sai com código 1 se houver qualquer bloqueio
//
// Bloqueios: CapCut aberto, backend fora do ar, disco abaixo do mínimo, pasta de projetos ausente.

import { execFileSync } from 'node:child_process'
import { existsSync, statfsSync } from 'node:fs'
import { homedir } from 'node:os'
import { join } from 'node:path'

const MIN_FREE_GB = 2
const API = process.env.CAPCUT_API_URL || 'http://localhost:9001'

function run(cmd, args) {
  try {
    return { ok: true, out: execFileSync(cmd, args, { encoding: 'utf8', timeout: 5000 }).trim() }
  } catch (error) {
    return { ok: false, code: error.status, out: (error.stdout || '').trim() }
  }
}

export function capcutIsRunning() {
  const r = run('pgrep', ['-x', 'CapCut'])
  if (r.ok) return true
  if (r.code === 1) return false
  return null // não foi possível saber: trate como aberto
}

export function projectsDir() {
  if (process.env.CAPCUT_PROJECTS_DIR) return process.env.CAPCUT_PROJECTS_DIR
  return join(homedir(), 'Movies', 'CapCut', 'User Data', 'Projects', 'com.lveditor.draft')
}

export function freeGB(path = homedir()) {
  try {
    const s = statfsSync(path)
    return +(s.bsize * s.bavail / 1e9).toFixed(2)
  } catch {
    return null
  }
}

async function backendHealth() {
  try {
    const res = await fetch(`${API}/health`, { signal: AbortSignal.timeout(2000) })
    const body = await res.json()
    const out = body?.output ?? {}
    return { up: out.service === 'capcut-mcp-kit', service: out.service ?? null, version: out.version ?? null, api: out.api ?? null, pid: out.pid ?? null }
  } catch (error) {
    return { up: false, error: error.name === 'TimeoutError' ? 'sem resposta' : error.message }
  }
}

export async function preflight() {
  const running = capcutIsRunning()
  const dir = projectsDir()
  const free = freeGB()
  const backend = await backendHealth()
  const blocks = []

  if (running !== false) blocks.push(running === null
    ? 'não foi possível saber se o CapCut está aberto; trate como aberto'
    : 'o CapCut Desktop está aberto: feche-o antes de salvar')
  if (!backend.up) blocks.push(`backend do kit não respondeu em ${API}: ${backend.error ?? 'outro serviço atendeu'}`)
  if (free !== null && free < MIN_FREE_GB) blocks.push(`só ${free} GB livres em disco (mínimo ${MIN_FREE_GB} GB)`)
  if (!existsSync(dir)) blocks.push(`pasta de projetos não existe: ${dir}`)

  return {
    ok: blocks.length === 0,
    capcut_aberto: running,
    pasta_de_projetos: dir,
    pasta_e_de_teste: Boolean(process.env.CAPCUT_PROJECTS_DIR),
    disco_livre_gb: free,
    backend,
    bloqueios: blocks
  }
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const r = await preflight()
  console.log(JSON.stringify(r, null, 2))
  if (process.argv.includes('--strict') && !r.ok) process.exit(1)
}
