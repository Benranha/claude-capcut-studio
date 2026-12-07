#!/usr/bin/env node
// Relatório de qualidade de um vídeo do estúdio, em Markdown.
//
//   node scripts/report.mjs --dir work/meu-video [--draft <draft_id>] > work/meu-video/relatorio.md
//
// O relatório tem três listas: conferido, problemas e não verificado.
// O que este script NÃO consegue checar daqui (quadros do draft, mistura de áudio) entra como
// não verificado, para o estúdio nunca afirmar que revisou o que não olhou.

import { createHash } from 'node:crypto'
import { existsSync, readFileSync } from 'node:fs'
import { join } from 'node:path'

const args = process.argv.slice(2)
const opt = (name, fallback) => {
  const i = args.indexOf(`--${name}`)
  return i === -1 ? fallback : args[i + 1]
}

const dir = opt('dir')
if (!dir) {
  console.error('uso: report.mjs --dir <pasta do vídeo> [--draft <draft_id>]')
  process.exit(2)
}

const manifest = JSON.parse(readFileSync(join(dir, 'manifest.json'), 'utf8'))
const plano = existsSync(join(dir, 'plano.json'))
  ? JSON.parse(readFileSync(join(dir, 'plano.json'), 'utf8'))
  : null

const conferido = []
const problemas = []
const naoVerificado = []

// Mídia: existe e está igual ao que entrou
for (const m of manifest.midias) {
  if (!existsSync(m.arquivo)) {
    problemas.push(`Arquivo faltando: \`${m.arquivo}\``)
    continue
  }
  const atual = createHash('sha256').update(readFileSync(m.arquivo)).digest('hex').slice(0, 32)
  if (atual !== m.sha256_32) problemas.push(`Arquivo mudou desde que entrou no projeto: \`${m.arquivo}\``)
  else conferido.push(`\`${m.nome}\` existe e tem o mesmo conteúdo de quando entrou (origem: ${m.origem})`)
}
if (manifest.midias.length === 0) problemas.push('Nenhuma mídia registrada no manifest')

// Formato e resolução contra o plano
const alvo = plano?.formato ?? manifest.formato
const esperado = { '9:16': [1080, 1920], '16:9': [1920, 1080], '1:1': [1080, 1080] }[alvo]
// Só mídia que enche o quadro precisa bater com a proporção do projeto.
// Overlay (logo, selo), trilha e referência ficam fora dessa cobrança.
const encheOQuadro = (m) => ['principal', 'broll'].includes(m.papel ?? 'principal')

if (esperado) {
  for (const m of manifest.midias.filter((x) => x.largura && x.altura && encheOQuadro(x))) {
    const razao = (m.largura / m.altura).toFixed(3)
    const razaoAlvo = (esperado[0] / esperado[1]).toFixed(3)
    if (razao !== razaoAlvo) {
      problemas.push(`\`${m.nome}\` é ${m.largura}x${m.altura} (razão ${razao}), e o projeto é ${alvo} (${razaoAlvo}). ` +
        'Sem fundo desfocado ou recorte, vai sobrar barra.')
    } else {
      conferido.push(`\`${m.nome}\` está na proporção ${alvo}`)
    }
    if (m.largura < esperado[0] && m.altura < esperado[1]) {
      problemas.push(`\`${m.nome}\` tem resolução menor que o projeto (${m.largura}x${m.altura} contra ${esperado[0]}x${esperado[1]}): vai perder nitidez`)
    }
  }
} else {
  naoVerificado.push(`Proporção: formato "${alvo}" não está na tabela do script`)
}

// Duração contra o alvo do plano
const alvoS = plano?.duracao_alvo_s
if (alvoS) {
  const principal = manifest.midias.find((m) => m.duracao_ms && m.papel === 'principal')
    ?? manifest.midias.find((m) => m.duracao_ms && m.tem_audio)
    ?? manifest.midias.find((m) => m.duracao_ms)
  if (principal) {
    const s = principal.duracao_ms / 1000
    const desvio = Math.abs(s - alvoS) / alvoS
    const linha = `Material principal \`${principal.nome}\` tem ${s.toFixed(1)}s; o alvo é ${alvoS}s`
    if (desvio > 0.1) problemas.push(`${linha} (diferença de ${Math.round(desvio * 100)}%). A duração final depende do corte.`)
    else conferido.push(linha)
  }
  naoVerificado.push('Duração final da timeline: confira com `capcut_get_timeline` no draft')
}

// Rotação de vídeo de celular
for (const m of manifest.midias.filter((x) => x.rotacao)) {
  conferido.push(`\`${m.nome}\` tem rotação ${m.rotacao}°, já considerada na largura e altura registradas`)
}

// Áudio
if (!manifest.midias.some((m) => m.tem_audio)) problemas.push('Nenhuma mídia registrada tem áudio')
if (plano?.trilha?.ducking) naoVerificado.push('Música abaixando sob a voz: só dá para confirmar ouvindo no CapCut')

// O que nunca dá para checar daqui
naoVerificado.push('Quadros do projeto montado: use `capcut_view_frames` e olhe cada um')
naoVerificado.push('Legendas contra a fala: compare com o transcript e confira a área segura em 9:16')
naoVerificado.push('Mistura final de áudio e exportação: manual no CapCut')

const draft = opt('draft')
const lista = (xs) => xs.length ? xs.map((x) => `- ${x}`).join('\n') : '- (nada)'

console.log(`# Relatório de qualidade: ${manifest.nome}

Gerado em ${new Date().toISOString()}. Modo: ${manifest.modo}. Formato: ${alvo}.${draft ? ` Draft: \`${draft}\`.` : ''}

## Conferido

${lista(conferido)}

## Problemas

${lista(problemas)}

## Não verificado

${lista(naoVerificado)}

## Alterações registradas

${manifest.alteracoes.length
  ? manifest.alteracoes.map((a) => `- ${a.em}: **${a.evento}**${a.detalhe ? ` — ${a.detalhe}` : ''}`).join('\n')
  : '- (nenhuma)'}
`)

if (problemas.length && args.includes('--strict')) process.exit(1)
