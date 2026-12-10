// node --test tests/
// Testes do cliente do ComfyUI e do diagnóstico do Wan. Servidor falso local, sem rede externa.

import { test } from 'node:test'
import assert from 'node:assert/strict'
import { createServer } from 'node:http'
import { mkdtempSync, readFileSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { gerar, prepara, arquivosDaSaida } from '../scripts/wan-gerar.mjs'
import { wanDoctor } from '../scripts/wan-doctor.mjs'

test('prepara troca os marcadores e recusa workflow sem __PROMPT__', () => {
  const wf = { 6: { inputs: { text: '__PROMPT__' } }, 3: { inputs: { seed: '__SEED__', steps: 20 } } }
  const g = prepara(wf, 'um gato', 7)
  assert.equal(g[6].inputs.text, 'um gato')
  assert.equal(g[3].inputs.seed, 7)
  assert.equal(g[3].inputs.steps, 20)
  assert.throws(() => prepara({ 1: { inputs: { text: 'fixo' } } }, 'x', 1), /__PROMPT__/)
})

test('arquivosDaSaida acha arquivos em qualquer chave de qualquer nó', () => {
  const entrada = { outputs: { 9: { images: [{ filename: 'a.mp4', subfolder: 'v', type: 'output' }], animated: [true] } } }
  assert.deepEqual(arquivosDaSaida(entrada).map((a) => a.filename), ['a.mp4'])
})

test('gerar conversa com o ComfyUI e grava o arquivo', async () => {
  const bytes = Buffer.from('video-falso')
  let recebido = null
  const srv = createServer((req, res) => {
    if (req.method === 'POST' && req.url === '/prompt') {
      let corpo = ''
      req.on('data', (c) => (corpo += c))
      req.on('end', () => {
        recebido = JSON.parse(corpo)
        res.end(JSON.stringify({ prompt_id: 'abc' }))
      })
    } else if (req.url === '/history/abc') {
      res.end(JSON.stringify({ abc: { status: { status_str: 'success' }, outputs: { 9: { images: [{ filename: 'out.mp4', subfolder: 's', type: 'output' }] } } } }))
    } else if (req.url.startsWith('/view?')) {
      assert.match(req.url, /filename=out\.mp4/)
      res.end(bytes)
    } else {
      res.statusCode = 404
      res.end()
    }
  })
  await new Promise((r) => srv.listen(0, '127.0.0.1', r))
  const dir = mkdtempSync(join(tmpdir(), 'wan-test-'))
  try {
    const saida = join(dir, 'x', 'plano_01.mp4')
    const r = await gerar({
      servidor: `http://127.0.0.1:${srv.address().port}`,
      workflow: { 6: { inputs: { text: '__PROMPT__' } } },
      prompt: 'um samurai',
      seed: 1,
      saida,
      timeoutMin: 1
    })
    assert.equal(recebido.prompt[6].inputs.text, 'um samurai')
    assert.equal(r.arquivo_origem, 'out.mp4')
    assert.deepEqual(readFileSync(saida), bytes)
  } finally {
    srv.close()
    rmSync(dir, { recursive: true, force: true })
  }
})

test('wan-doctor lista as pendências quando não há ComfyUI', async () => {
  const dir = mkdtempSync(join(tmpdir(), 'wan-doc-'))
  const antes = process.env.COMFYUI_DIR
  process.env.COMFYUI_DIR = join(dir, 'nao-existe')
  try {
    const r = await wanDoctor()
    assert.equal(r.comfyui.instalado, false)
    assert.ok(r.pendencias.some((p) => /ComfyUI não encontrado/.test(p)))
    assert.equal(typeof r.ram_gb, 'number')
  } finally {
    if (antes === undefined) delete process.env.COMFYUI_DIR
    else process.env.COMFYUI_DIR = antes
    rmSync(dir, { recursive: true, force: true })
  }
})
