#!/usr/bin/env node
// Confirma que o CapCut realmente interpretou um projeto escrito pelo kit.
//
//   node scripts/verifica-abertura.mjs [nome-do-projeto]
//
// Rode DEPOIS de abrir e fechar o projeto no CapCut. Se o CapCut leu a timeline,
// ele reescreve o arquivo com a própria versão e mantém as faixas e os clipes.
// Se não leu, o projeto volta vazio ou perde faixas.

import { readFileSync, existsSync, statSync } from 'node:fs'
import { homedir } from 'node:os'
import { join } from 'node:path'

const nome = process.argv[2] || 'STUDIO-TESTE-01'
const dir = process.env.CAPCUT_PROJECTS_DIR
  || join(homedir(), 'Movies', 'CapCut', 'User Data', 'Projects', 'com.lveditor.draft')
const proj = join(dir, nome)
if (!existsSync(proj)) {
  console.error(`projeto não encontrado: ${proj}`)
  process.exit(2)
}

const c = JSON.parse(readFileSync(join(proj, 'draft_info.json'), 'utf8'))
const faixas = c.tracks.map((t) => ({ tipo: t.type, clipes: t.segments.length }))
const clipes = faixas.reduce((n, t) => n + t.clipes, 0)
const appVersion = c.platform?.app_version ?? null
const newVersion = c.new_version ?? null
// O kit escreve app_version 6.5.0 / new_version 110.0.0. Se mudou, quem reescreveu foi o CapCut.
const reescritoPeloCapCut = appVersion !== '6.5.0' || newVersion !== '110.0.0'

const r = {
  projeto: proj,
  modificado_em: statSync(join(proj, 'draft_info.json')).mtime.toISOString(),
  app_version: appVersion,
  new_version: newVersion,
  reescrito_pelo_capcut: reescritoPeloCapCut,
  faixas,
  clipes_no_total: clipes,
  duracao_s: c.duration ? +(c.duration / 1e6).toFixed(3) : 0,
  veredito: !reescritoPeloCapCut
    ? 'O CapCut ainda não reescreveu o projeto. Abra e feche o projeto no CapCut e rode de novo.'
    : clipes >= 8 && c.duration > 0
      ? 'PROVADO: o CapCut leu a timeline, reescreveu com a versão dele e manteve as faixas e os clipes.'
      : 'ATENÇÃO: o CapCut reescreveu o projeto mas perdeu conteúdo. O template do kit precisa ser refeito a partir de um projeto do CapCut 9.9.'
}
console.log(JSON.stringify(r, null, 2))
