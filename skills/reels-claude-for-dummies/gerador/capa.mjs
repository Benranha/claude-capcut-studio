// Capa planejada do Reel (1080x1920), feita à parte do vídeo. Uso, na pasta do lote: node <skill>/gerador/capa.mjs [slug]
// Em cenas.mjs, no vídeo: capa: { fundo: "esc" | "lar" | "", texto: "duas ou três<br>linhas <k>chave</k>", tam: 150, h: "objeto grande" }
// Para Reel em 3D: img: "caminho/capa3d.png" (de liso.py capa) no lugar de h. cor e fx trocam a cor do texto e da moldura; y sobe ou desce a cena; chao é a cor que completa a borda; corte: [de, até] usa só essa faixa da imagem (para tirar título e legenda de um quadro pronto); z diminui a cena (0.88).
// Tudo o que importa fica entre y 240 e 1680: na grade do perfil, o Instagram corta em cima e embaixo (3:4).
// A área do objeto vai de y 850 a 1600 (at() conta a partir daí). Sai saida/<slug>/capa.jpg e, para conferir no tamanho da grade, capas.png.
import { readFileSync, writeFileSync, mkdirSync, copyFileSync, readdirSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { dirname, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import * as pecas from "./pecas.mjs";
const AQUI = dirname(fileURLToPath(import.meta.url)), so = process.argv[2], MOTION = resolve(AQUI, "../../../vendor/promptcut/scripts/motion.mjs");
const V = (await import(pathToFileURL(resolve("cenas.mjs")).href)).default(pecas);
const CSS = readFileSync(AQUI + "/gerar.mjs", "utf8").match(/const CSS = `([\s\S]*?)`;/)[1];
const MO = '<span class="mo"><i></i><i></i><i></i><i></i></span>', feitas = [];
for (const [v, d] of Object.entries(V)) {
  if (so && v !== so) continue;
  if (!d.capa) throw Error(v + ": falta o campo capa em cenas.mjs");
  const c = d.capa, fu = c.fundo ?? "esc", cor = c.cor ?? (fu ? "#fff" : "#1f1b15"), fx = c.fx ?? (fu === "lar" ? "#1f1b15" : "#d86439"), dir = "src-capa-" + v;
  mkdirSync(dir, { recursive: true }); mkdirSync("saida/" + v, { recursive: true });
  if (c.img) copyFileSync(c.img, dir + "/cena.png");
  const texto = c.texto.replace(/<k>(.*?)<\/k>/g, (_, w) => '<span class="kc">' + MO + w + "</span>");
  writeFileSync(dir + "/index.html", '<!doctype html><html lang="pt-BR" data-resolution="portrait"><head><meta charset="UTF-8"><meta name="viewport" content="width=1080, height=1920"><script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></' + 'script><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;700;800&display=swap" rel="stylesheet"><style>' + CSS +
    ' .tc{position:absolute;left:80px;width:920px;top:300px;font-weight:800;letter-spacing:-.045em;line-height:1.1;color:' + cor + '}.kc{position:relative;display:inline-block;margin:.06em .16em 0}.tc .mo{opacity:1;inset:-2px -22px -8px;border:7px solid ' + fx + '}.tc .mo i{width:28px;height:28px;background:' + fx + '}.tc .mo i:nth-child(1),.tc .mo i:nth-child(3){left:-17px}.tc .mo i:nth-child(2),.tc .mo i:nth-child(4){right:-17px}.tc .mo i:nth-child(1),.tc .mo i:nth-child(2){top:-17px}.tc .mo i:nth-child(3),.tc .mo i:nth-child(4){bottom:-17px}.ob{position:absolute;left:0;top:850px;width:1080px;height:750px}</style></head><body>' +
    '<div id="root" data-composition-id="main" data-start="0" data-duration="1" data-width="1080" data-height="1920"><div class="bg ' + fu + '" style="opacity:1' + (c.img ? ";background:" + (c.chao ?? "#efe8db") : "") + '"></div>' + (c.img ? '<img src="cena.png" style="position:absolute;left:0;top:' + (c.y ?? 0) + 'px;width:1080px;height:1920px' + (c.z ? ';transform:scale(' + c.z + ')' : '') + (c.corte ? ';-webkit-mask-image:linear-gradient(transparent ' + c.corte[0] + 'px,#000 ' + (c.corte[0] + 50) + 'px,#000 ' + (c.corte[1] - 50) + 'px,transparent ' + c.corte[1] + 'px)' : '') + '">' : "") + '<div class="tc" style="font-size:' + (c.tam ?? 150) + 'px">' + texto + '</div><div class="ob s-' + fu + '">' + (c.h ?? "") + '</div>' + (c.img ? "" : '<div id="br" style="top:1620px;color:' + cor + '">Claude For Dummies</div>') + '</div><script>window.__timelines={main:gsap.timeline({paused:true}).to("#root",{opacity:1,duration:1})}</' + "script></body></html>");
  for (const f of ["hyperframes.json", "package.json"]) copyFileSync(AQUI + "/base/" + f, dir + "/" + f);
  writeFileSync(dir + "/meta.json", JSON.stringify({ id: "capa-" + v, name: "capa-" + v }));
  execFileSync("node", [MOTION, "hf", "snapshot", "--at", "0.5", "--no-end", "-o", resolve(dir, "foto"), dir], { stdio: "pipe" });
  const png = readdirSync(dir + "/foto").filter(f => f.endsWith(".png") && !/sheet/i.test(f))[0], o = "saida/" + v + "/capa.jpg";
  execFileSync("ffmpeg", ["-v", "error", "-y", "-i", dir + "/foto/" + png, "-vf", "scale=1080:1920", "-q:v", "2", "-frames:v", "1", o]); feitas.push(o); console.log(o);
}
// como aparecem na grade do perfil: corte 3:4, pequenas
execFileSync("ffmpeg", ["-v", "error", "-y", ...feitas.flatMap(f => ["-i", f]), "-filter_complex", feitas.map((_, i) => "[" + i + "]crop=1080:1440,scale=360:-1,pad=370:490:5:5:white[a" + i + "]").join(";") + ";" + feitas.map((_, i) => "[a" + i + "]").join("") + (feitas.length > 1 ? "hstack=inputs=" + feitas.length : "null") + "[o]", "-map", "[o]", "-frames:v", "1", "capas.png"]);
