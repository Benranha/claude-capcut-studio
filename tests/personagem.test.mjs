// node --test tests/
// Gerador de cena do personagem estudante. Sem navegador: só a linha do tempo e o HTML.

import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { DURACAO, GESTOS, linhaDoTempo, montaCena } from '../scripts/personagem-cena.mjs'

test('as durações do gerador batem com as da biblioteca', () => {
  const lib = readFileSync(new URL('../personagens/estudante/estudante.js', import.meta.url), 'utf8')
  for (const g of GESTOS) {
    assert.match(lib, new RegExp(`${g}: ${DURACAO[g]}(\\.0)?[,} ]`), `duração de ${g}`)
    assert.match(lib, new RegExp(`\\n      ${g}\\(tl, t\\) \\{`), `função ${g}`)
  }
})

test('linhaDoTempo encadeia os gestos com pausa e soma a duração', () => {
  const { passos, duracao } = linhaDoTempo(['acenar', 'lupa'])
  assert.deepEqual(passos.map((p) => p.inicio), [0.3, 3.6])
  assert.equal(duracao, 8.9)
})

test('linhaDoTempo recusa gesto desconhecido ou lista vazia', () => {
  assert.throws(() => linhaDoTempo(['dançar']), /desconhecido: dançar/)
  assert.throws(() => linhaDoTempo([]), /ao menos um gesto/)
})

test('montaCena escapa o texto e encolhe o boneco quando há texto', () => {
  const com = montaCena({ gestos: ['pensar'], texto: 'A <lupa> & o olho' })
  assert.match(com, /A &lt;lupa&gt; &amp; o olho/)
  assert.match(com, /escala: 0.78/)
  const sem = montaCena({ gestos: ['pensar'] })
  assert.doesNotMatch(sem, /id="texto"/)
  assert.match(sem, /escala: 1,/)
  assert.match(sem, /data-duration="3.9"/)
})
