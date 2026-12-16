#!/usr/bin/env node
// Banco de sons do estúdio.
//
// Busca efeitos sonoros livres na Openverse (que indexa o Freesound e outros acervos),
// baixa os que servem e registra cada um em sons/catalogo.json, com licença, autor e nota.
//
//   node scripts/sons.mjs buscar "dragon roar" [--n 8] [--licenca cc0] [--max 10]
//   node scripts/sons.mjs baixar <id-openverse> --categoria monstros --tags rugido,dragao --nota 4 --obs "curto e forte"
//   node scripts/sons.mjs local <arquivo> --id meu-som --categoria ambiente --licenca "..." --autor "..." [--nota 4] [--obs "..."]
//   node scripts/sons.mjs listar [termo]
//   node scripts/sons.mjs usar <id> "<onde foi usado>"
//
// Só entra no banco o que tem licença que permite uso em vídeo monetizado.
// Padrão: CC0 (domínio público, sem crédito obrigatório).

import { readFileSync, writeFileSync, mkdirSync, existsSync, copyFileSync } from "node:fs";
import { execFileSync, spawnSync } from "node:child_process";
import { dirname, join, extname } from "node:path";
import { fileURLToPath } from "node:url";

const RAIZ = join(dirname(fileURLToPath(import.meta.url)), "..");
const PASTA = join(RAIZ, "sons");
const CATALOGO = join(PASTA, "catalogo.json");
const API = "https://api.openverse.org/v1/audio/";
const LICENCAS_OK = new Set(["cc0", "pdm", "by"]);

export function lerCatalogo(caminho = CATALOGO) {
  if (!existsSync(caminho)) return { versao: 1, sons: [] };
  return JSON.parse(readFileSync(caminho, "utf8"));
}

function salvarCatalogo(cat) {
  cat.sons.sort((a, b) => a.categoria.localeCompare(b.categoria) || a.id.localeCompare(b.id));
  writeFileSync(CATALOGO, JSON.stringify(cat, null, 2) + "\n");
}

export function slug(txt) {
  return txt
    .normalize("NFD")
    .replace(/[̀-ͯ]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-|-$/g, "")
    .slice(0, 40);
}

function args(lista) {
  const pos = [];
  const op = {};
  for (let i = 0; i < lista.length; i++) {
    if (lista[i].startsWith("--")) op[lista[i].slice(2)] = lista[++i];
    else pos.push(lista[i]);
  }
  return { pos, op };
}

// Mede duração, loudness integrada e pico real com ffmpeg.
export function medir(arquivo) {
  const dur = Number(
    execFileSync("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", arquivo]).toString().trim()
  );
  let lufs = null;
  let pico = null;
  const r = spawnErr(["-hide_banner", "-nostats", "-i", arquivo, "-af", "loudnorm=print_format=summary", "-f", "null", "-"]);
  const mI = r.match(/Input Integrated:\s+(-?[\d.]+|-inf)/);
  const mP = r.match(/Input True Peak:\s+(-?[\d.]+|-inf)/);
  if (mI && mI[1] !== "-inf") lufs = Number(mI[1]);
  if (mP && mP[1] !== "-inf") pico = Number(mP[1]);
  return { duracao_s: Math.round(dur * 100) / 100, lufs, pico_dbtp: pico };
}

function spawnErr(a) {
  return spawnSync("ffmpeg", a, { encoding: "utf8" }).stderr || "";
}

async function buscar(termo, op) {
  const licenca = op.licenca || "cc0";
  const n = Number(op.n || 8);
  const url = new URL(API);
  url.searchParams.set("q", termo);
  url.searchParams.set("license", licenca);
  url.searchParams.set("page_size", String(Math.min(n * 2, 40)));
  const r = await fetch(url, { headers: { "User-Agent": "claude-capcut-studio" } });
  if (!r.ok) throw new Error(`Openverse respondeu ${r.status}`);
  const d = await r.json();
  const max = op.max ? Number(op.max) * 1000 : Infinity;
  const res = d.results.filter((x) => !x.duration || x.duration <= max).slice(0, n);
  console.log(`${d.result_count} resultados para "${termo}" (licença ${licenca}). Mostrando ${res.length}:`);
  for (const x of res) {
    const s = x.duration ? (x.duration / 1000).toFixed(1) + "s" : "?";
    console.log(`${x.id}  ${s.padStart(6)}  ${x.license}  ${x.creator || "?"}  ${x.title}`);
  }
  return res;
}

async function detalhe(id) {
  const r = await fetch(API + id + "/", { headers: { "User-Agent": "claude-capcut-studio" } });
  if (!r.ok) throw new Error(`Openverse não achou ${id} (${r.status})`);
  return r.json();
}

async function baixar(id, op) {
  if (!op.categoria) throw new Error("Falta --categoria");
  const cat = lerCatalogo();
  if (cat.sons.some((s) => s.openverse_id === id)) {
    console.log(`Já está no banco: ${id}`);
    return;
  }
  const x = await detalhe(id);
  if (!LICENCAS_OK.has(x.license)) throw new Error(`Licença ${x.license} não entra no banco (só cc0, pdm ou by).`);
  const idLocal = op.id || slug(x.title || id);
  if (cat.sons.some((s) => s.id === idLocal)) throw new Error(`Já existe um som com id ${idLocal}. Use --id.`);
  const ext = extname(new URL(x.url).pathname) || ".mp3";
  const rel = join("arquivos", op.categoria, idLocal + ext);
  const destino = join(PASTA, rel);
  mkdirSync(dirname(destino), { recursive: true });
  const r = await fetch(x.url, { headers: { "User-Agent": "claude-capcut-studio" } });
  if (!r.ok) throw new Error(`Download falhou (${r.status})`);
  writeFileSync(destino, Buffer.from(await r.arrayBuffer()));
  const m = medir(destino);
  const entrada = {
    id: idLocal,
    categoria: op.categoria,
    tags: (op.tags || "").split(",").map((t) => t.trim()).filter(Boolean),
    arquivo: rel,
    ...m,
    titulo_original: x.title,
    autor: x.creator || null,
    licenca: x.license + (x.license_version ? " " + x.license_version : ""),
    credito_obrigatorio: x.license === "by",
    fonte: x.source || x.provider,
    pagina: x.foreign_landing_url,
    openverse_id: id,
    nota: op.nota ? Number(op.nota) : null,
    obs: op.obs || "",
    usado_em: [],
    adicionado: new Date().toISOString().slice(0, 10),
  };
  cat.sons.push(entrada);
  salvarCatalogo(cat);
  console.log(`Guardado: ${rel} (${m.duracao_s}s, ${m.lufs} LUFS, pico ${m.pico_dbtp})`);
}

function local(arquivo, op) {
  if (!op.id || !op.categoria || !op.licenca) throw new Error("Precisa de --id, --categoria e --licenca");
  const cat = lerCatalogo();
  if (cat.sons.some((s) => s.id === op.id)) throw new Error(`Já existe ${op.id}`);
  const rel = join("arquivos", op.categoria, op.id + extname(arquivo));
  mkdirSync(dirname(join(PASTA, rel)), { recursive: true });
  copyFileSync(arquivo, join(PASTA, rel));
  const m = medir(join(PASTA, rel));
  cat.sons.push({
    id: op.id,
    categoria: op.categoria,
    tags: (op.tags || "").split(",").map((t) => t.trim()).filter(Boolean),
    arquivo: rel,
    ...m,
    titulo_original: op.titulo || op.id,
    autor: op.autor || null,
    licenca: op.licenca,
    credito_obrigatorio: op.credito === "sim",
    fonte: op.fonte || "local",
    pagina: op.pagina || null,
    openverse_id: null,
    nota: op.nota ? Number(op.nota) : null,
    obs: op.obs || "",
    usado_em: [],
    adicionado: new Date().toISOString().slice(0, 10),
  });
  salvarCatalogo(cat);
  console.log(`Guardado: ${rel}`);
}

function listar(termo) {
  const t = termo ? slug(termo) : "";
  for (const s of lerCatalogo().sons) {
    const txt = slug([s.id, s.categoria, ...s.tags, s.obs].join(" "));
    if (t && !txt.includes(t)) continue;
    console.log(`${"★".repeat(s.nota || 0).padEnd(5)} ${s.categoria}/${s.id}  ${s.duracao_s}s  ${s.licenca}  ${s.obs}`);
  }
}

function remedir() {
  const cat = lerCatalogo();
  for (const s of cat.sons) Object.assign(s, medir(join(PASTA, s.arquivo)));
  salvarCatalogo(cat);
  console.log(`Remedidos ${cat.sons.length} sons.`);
}

function usar(id, onde) {
  const cat = lerCatalogo();
  const s = cat.sons.find((x) => x.id === id);
  if (!s) throw new Error(`Não achei ${id}`);
  if (!s.usado_em.includes(onde)) s.usado_em.push(onde);
  salvarCatalogo(cat);
}

async function main() {
  const [cmd, ...resto] = process.argv.slice(2);
  const { pos, op } = args(resto);
  if (cmd === "buscar") await buscar(pos.join(" "), op);
  else if (cmd === "baixar") await baixar(pos[0], op);
  else if (cmd === "local") local(pos[0], op);
  else if (cmd === "listar") listar(pos.join(" "));
  else if (cmd === "remedir") remedir();
  else if (cmd === "usar") usar(pos[0], pos.slice(1).join(" "));
  else console.log(readFileSync(fileURLToPath(import.meta.url), "utf8").split("\n").slice(1, 15).join("\n"));
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  main().catch((e) => {
    console.error("Erro:", e.message);
    process.exit(1);
  });
}
