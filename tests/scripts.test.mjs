// node --test tests/
// Testes dos scripts do estúdio. Só módulos embutidos, nada de rede, nada de CapCut.

import { test } from 'node:test'
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { mkdtempSync, writeFileSync, readFileSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

const run = (script, args, env = {}) =>
  execFileSync('node', [join('scripts', script), ...args], {
    encoding: 'utf8',
    env: { ...process.env, ...env },
    timeout: 30000
  })

const tmp = () => mkdtempSync(join(tmpdir(), 'studio-test-'))

test('preflight informa a pasta de projetos e detecta a variável de teste', async () => {
  const dir = tmp()
  try {
    const out = JSON.parse(run('preflight.mjs', [], { CAPCUT_PROJECTS_DIR: dir }))
    assert.equal(out.pasta_de_projetos, dir)
    assert.equal(out.pasta_e_de_teste, true)
    assert.equal(typeof out.capcut_aberto, 'boolean')
    assert.ok(Array.isArray(out.bloqueios))
  } finally {
    rmSync(dir, { recursive: true, force: true })
  }
})

test('preflight bloqueia quando a pasta de projetos não existe', () => {
  const out = JSON.parse(run('preflight.mjs', [], { CAPCUT_PROJECTS_DIR: '/nao/existe/mesmo' }))
  assert.equal(out.ok, false)
  assert.ok(out.bloqueios.some((b) => b.includes('pasta de projetos não existe')))
})

test('manifest: init, add, log, check e detecção de arquivo trocado', () => {
  const dir = tmp()
  try {
    const m = JSON.parse(run('manifest.mjs', ['init', '--dir', dir, '--name', 'Vídeo de teste', '--ratio', '9:16', '--mode', 'local']))
    assert.equal(m.nome, 'Vídeo de teste')
    assert.equal(m.modo, 'local')
    assert.deepEqual(m.midias, [])

    const file = join(dir, 'a.txt')
    writeFileSync(file, 'conteudo original')
    const entry = JSON.parse(run('manifest.mjs', ['add', '--dir', dir, '--file', file, '--origem', 'nuvem', '--nota', 'gerado']))
    assert.equal(entry.origem, 'nuvem')
    assert.equal(entry.nota, 'gerado')
    assert.equal(entry.bytes, 17)
    assert.match(entry.sha256_32, /^[0-9a-f]{32}$/)

    run('manifest.mjs', ['log', '--dir', dir, '--evento', 'add_video', '--detalhe', 'clipe 1'])
    const depois = JSON.parse(run('manifest.mjs', ['show', '--dir', dir]))
    assert.equal(depois.alteracoes.length, 1)
    assert.equal(depois.alteracoes[0].evento, 'add_video')

    assert.equal(JSON.parse(run('manifest.mjs', ['check', '--dir', dir])).ok, true)

    // trocar o arquivo no mesmo caminho tem que ser detectado
    writeFileSync(file, 'conteudo trocado')
    assert.throws(() => run('manifest.mjs', ['check', '--dir', dir]), /./)
  } finally {
    rmSync(dir, { recursive: true, force: true })
  }
})

test('manifest: add não aceita a mesma mídia duas vezes como duas entradas', () => {
  const dir = tmp()
  try {
    run('manifest.mjs', ['init', '--dir', dir, '--mode', 'local'])
    const file = join(dir, 'b.txt')
    writeFileSync(file, 'x')
    run('manifest.mjs', ['add', '--dir', dir, '--file', file])
    run('manifest.mjs', ['add', '--dir', dir, '--file', file])
    assert.equal(JSON.parse(run('manifest.mjs', ['show', '--dir', dir])).midias.length, 1)
  } finally {
    rmSync(dir, { recursive: true, force: true })
  }
})

test('manifest: modo inválido é recusado', () => {
  const dir = tmp()
  try {
    assert.throws(() => run('manifest.mjs', ['init', '--dir', dir, '--mode', 'hibrido']), /./)
  } finally {
    rmSync(dir, { recursive: true, force: true })
  }
})

test('report: lista o que não foi verificado e acusa mídia faltando', () => {
  const dir = tmp()
  try {
    run('manifest.mjs', ['init', '--dir', dir, '--ratio', '9:16', '--mode', 'local'])
    const file = join(dir, 'c.txt')
    writeFileSync(file, 'y')
    run('manifest.mjs', ['add', '--dir', dir, '--file', file])
    rmSync(file)
    const md = run('report.mjs', ['--dir', dir])
    assert.match(md, /## Conferido/)
    assert.match(md, /## Problemas/)
    assert.match(md, /## Não verificado/)
    assert.match(md, /Arquivo faltando/)
    // a revisão nunca pode dar por verificada a parte visual
    assert.match(md, /Quadros do projeto montado/)
    assert.match(md, /manual no CapCut/)
  } finally {
    rmSync(dir, { recursive: true, force: true })
  }
})

test('plano-de-edicao.schema.json é JSON válido e exige modo local ou nuvem', () => {
  const schema = JSON.parse(readFileSync('templates/plano-de-edicao.schema.json', 'utf8'))
  assert.deepEqual(schema.properties.modo.enum, ['local', 'nuvem'])
  assert.ok(schema.required.includes('modo'))
})
