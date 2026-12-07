#!/usr/bin/env node
// Manifest de um vídeo do estúdio: o que entrou, de onde veio e o que foi decidido.
// Evita que a nuvem e o local briguem pelo mesmo projeto e deixa rastro das alterações.
//
//   node scripts/manifest.mjs init  --dir work/meu-video --name "Meu vídeo" --ratio 9:16 --mode local
//   node scripts/manifest.mjs add   --dir work/meu-video --file media/a.mp4 --origem local|nuvem
//                                   [--papel principal|broll|overlay|trilha|referencia] [--nota "..."]
//   node scripts/manifest.mjs log   --dir work/meu-video --evento "add_video" --detalhe "clipe 1"
//   node scripts/manifest.mjs show  --dir work/meu-video
//   node scripts/manifest.mjs check --dir work/meu-video     confere que toda mídia ainda existe e tem o mesmo hash

import { createHash } from 'node:crypto'
import { existsSync, mkdirSync, readFileSync, statSync, writeFileSync } from 'node:fs'
import { execFileSync } from 'node:child_process'
import { basename, join, resolve } from 'node:path'

const args = process.argv.slice(2)
const cmd = args[0]
const opt = (name, fallback) => {
  const i = args.indexOf(`--${name}`)
  return i === -1 ? fallback : args[i + 1]
}

const dir = opt('dir')
if (!cmd || !dir) {
  console.error('uso: manifest.mjs <init|add|log|show|check> --dir <pasta> [...]')
  process.exit(2)
}
const path = join(dir, 'manifest.json')

const read = () => {
  if (!existsSync(path)) throw new Error(`manifest não encontrado: ${path}. Rode "init" primeiro.`)
  return JSON.parse(readFileSync(path, 'utf8'))
}
const write = (m) => {
  m.atualizado_em = new Date().toISOString()
  writeFileSync(path, JSON.stringify(m, null, 2) + '\n')
}

function hash(file) {
  return createHash('sha256').update(readFileSync(file)).digest('hex').slice(0, 32)
}

/** "30000/1001" -> 29.97 */
function fps(rate) {
  if (!rate) return null
  const [num, den] = rate.split('/').map(Number)
  if (!num || !den) return null
  return +(num / den).toFixed(3)
}

function probe(file) {
  try {
    const out = execFileSync('ffprobe', ['-v', 'error', '-print_format', 'json', '-show_format', '-show_streams', file],
      { encoding: 'utf8', timeout: 30000 })
    const d = JSON.parse(out)
    const v = d.streams.find((s) => s.codec_type === 'video')
    const a = d.streams.find((s) => s.codec_type === 'audio')
    let [w, h] = [v?.width ?? null, v?.height ?? null]
    const rot = Number(v?.side_data_list?.[0]?.rotation ?? v?.tags?.rotate ?? 0)
    if (w && h && Math.abs(rot) % 180 === 90) [w, h] = [h, w]
    return {
      duracao_ms: d.format?.duration ? Math.round(+d.format.duration * 1000) : null,
      largura: w, altura: h,
      fps: fps(v?.r_frame_rate),
      rotacao: rot || 0,
      tem_audio: Boolean(a),
      codec_video: v?.codec_name ?? null,
      codec_audio: a?.codec_name ?? null
    }
  } catch {
    return { erro: 'ffprobe não conseguiu ler o arquivo' }
  }
}

if (cmd === 'init') {
  mkdirSync(dir, { recursive: true })
  const mode = opt('mode', 'local')
  if (!['local', 'nuvem'].includes(mode)) throw new Error('--mode tem que ser local ou nuvem')
  if (existsSync(path)) throw new Error(`já existe um manifest em ${path}`)
  const m = {
    nome: opt('name', basename(resolve(dir))),
    criado_em: new Date().toISOString(),
    atualizado_em: null,
    // Regra de posse: um vídeo é editado no local OU na nuvem, nunca nos dois
    modo: mode,
    formato: opt('ratio', '9:16'),
    projeto_capcut: null,
    draft_id: null,
    midias: [],
    alteracoes: [],
    pendencias_manuais: []
  }
  write(m)
  console.log(JSON.stringify(m, null, 2))
} else if (cmd === 'add') {
  const m = read()
  const file = opt('file')
  if (!file) throw new Error('--file é obrigatório')
  if (!existsSync(file)) throw new Error(`arquivo não existe: ${file}`)
  const origem = opt('origem', 'local')
  if (!['local', 'nuvem'].includes(origem)) throw new Error('--origem tem que ser local ou nuvem')
  // O papel decide o que a revisão cobra: só principal e broll precisam encher o quadro.
  const PAPEIS = ['principal', 'broll', 'overlay', 'trilha', 'referencia']
  const papel = opt('papel', 'principal')
  if (!PAPEIS.includes(papel)) throw new Error(`--papel tem que ser um de: ${PAPEIS.join(', ')}`)
  const entry = {
    arquivo: resolve(file),
    nome: basename(file),
    origem,
    papel,
    bytes: statSync(file).size,
    sha256_32: hash(file),
    ...probe(file),
    nota: opt('nota', null),
    adicionado_em: new Date().toISOString()
  }
  const i = m.midias.findIndex((x) => x.arquivo === entry.arquivo)
  if (i === -1) m.midias.push(entry)
  else m.midias[i] = entry
  write(m)
  console.log(JSON.stringify(entry, null, 2))
} else if (cmd === 'log') {
  const m = read()
  m.alteracoes.push({
    em: new Date().toISOString(),
    evento: opt('evento', 'alteração'),
    detalhe: opt('detalhe', null)
  })
  write(m)
  console.log(JSON.stringify(m.alteracoes.at(-1), null, 2))
} else if (cmd === 'show') {
  console.log(JSON.stringify(read(), null, 2))
} else if (cmd === 'check') {
  const m = read()
  const problemas = []
  for (const x of m.midias) {
    if (!existsSync(x.arquivo)) { problemas.push(`faltando: ${x.arquivo}`); continue }
    if (hash(x.arquivo) !== x.sha256_32) problemas.push(`mudou desde que entrou: ${x.arquivo}`)
  }
  const r = { ok: problemas.length === 0, midias: m.midias.length, problemas }
  console.log(JSON.stringify(r, null, 2))
  if (!r.ok) process.exit(1)
} else {
  console.error(`comando desconhecido: ${cmd}`)
  process.exit(2)
}
