import { test } from "node:test";
import assert from "node:assert/strict";
import { existsSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { lerCatalogo, slug } from "../scripts/sons.mjs";

const RAIZ = join(dirname(fileURLToPath(import.meta.url)), "..");
const cat = lerCatalogo(join(RAIZ, "sons", "catalogo.json"));

test("todo som do catálogo tem arquivo, licença e id único", () => {
  const ids = new Set();
  for (const s of cat.sons) {
    assert.ok(!ids.has(s.id), `id repetido: ${s.id}`);
    ids.add(s.id);
    assert.ok(existsSync(join(RAIZ, "sons", s.arquivo)), `falta o arquivo de ${s.id}`);
    assert.ok(s.licenca, `sem licença: ${s.id}`);
    if (s.nota !== null) assert.ok(s.nota >= 1 && s.nota <= 5, `nota fora de 1 a 5: ${s.id}`);
  }
});

test("só entram licenças que permitem uso em vídeo monetizado", () => {
  for (const s of cat.sons) assert.ok(!/nc|nd/i.test(s.licenca.split(" ")[0]), `licença restrita: ${s.id}`);
});

test("slug tira acento e espaço", () => {
  assert.equal(slug("Rugido do Dragão!"), "rugido-do-dragao");
});
