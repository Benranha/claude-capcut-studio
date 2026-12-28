// Estilo motion design (regras em ../MOTION.md): título palavra a palavra, moldura na palavra-chave,
// cena que nasce de um ponto da anterior (círculo) e peças que entram rápido com rastro e freiam.
// Uso, na pasta do vídeo (falas.json, tempos.json e audio/ prontos): node <skill>/gerador/gerar-motion.mjs [slug]
// cenas-motion.mjs: export default (pecas) => ({ slug: { cenas: [{ fundo, de:[x,y], chaves:[...], h, a }] } })
//   fundo: "" bege, "esc" grafite, "lar" laranja. de: ponto da cena ANTERIOR de onde esta nasce.
//   chaves: uma palavra por frase, ganha moldura. h: objeto (área útil: x 90 a 990, y 640 a 1500).
//   a: ["#id", "palavra", efeito, atraso, qual]; efeito é um nome de EF ou {de:{...}, para:{...}} do GSAP. qual: 1 = segunda vez da palavra.
import { readFileSync, writeFileSync, mkdirSync, copyFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { dirname, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import * as pecas from "./pecas.mjs";
const AQUI = dirname(fileURLToPath(import.meta.url)), so = process.argv[2];
const F = JSON.parse(readFileSync("falas.json")), T = JSON.parse(readFileSync("tempos.json"));
const V = (await import(pathToFileURL(resolve("cenas-motion.mjs")).href)).default(pecas);
const CSS = `:root{--ink:#1f1b15;--ac:#d86439;--g:#f4ece1;--mu:#a2978a;--so:#e4d8c8}*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:var(--g)}#root{width:1080px;height:1920px;position:relative;font-family:Inter,sans-serif;overflow:hidden}
.sc{position:absolute;inset:0;background:var(--g);color:var(--ink);opacity:0;overflow:hidden;--fx:var(--ac);--ap:#aca093}
.sc.esc{background:radial-gradient(circle at 50% 56%,#4a2c1d 0,#1f1b15 58%);color:#f4ece1;--ap:#80766a}.sc.lar{background:var(--ac);color:#fff;--fx:#1f1b15;--ap:#f3c3ae}
.fr{position:absolute;left:90px;top:255px;width:900px;font-size:88px;line-height:1.2;font-weight:500;letter-spacing:-.035em;opacity:0}
.w{display:inline-block;position:relative;opacity:0}.w.k{font-weight:700;margin:0 .14em 0 .16em}
.mo{position:absolute;inset:-4px -16px -6px;border:4px solid var(--fx);opacity:0}.mo i{position:absolute;width:18px;height:18px;background:var(--fx)}.mo i:nth-child(1){left:-11px;top:-11px}.mo i:nth-child(2){right:-11px;top:-11px}.mo i:nth-child(3){left:-11px;bottom:-11px}.mo i:nth-child(4){right:-11px;bottom:-11px}
.ob{position:absolute;inset:0}.br{position:absolute;left:0;right:0;top:1580px;text-align:center;font-size:32px;font-weight:700;opacity:.55}
.card{background:#fff;color:var(--ink);border-radius:36px;box-shadow:0 30px 70px rgba(31,27,21,.22)}.tag{font-size:32px;line-height:1.35;text-align:center;opacity:.8}
.tk{background:#fff;color:var(--ink);border-radius:40px;display:flex;align-items:center;justify-content:center;font-weight:700;box-shadow:inset 0 -10px 0 #ece2d5,0 22px 0 #cdbfae,0 50px 60px rgba(31,27,21,.28)}.tk.on{background:var(--ac);color:#fff;box-shadow:inset 0 -10px 0 #c4552c,0 22px 0 #9c4322,0 50px 60px rgba(31,27,21,.28)}.tk.ne{background:#2c261e;color:#fff;box-shadow:inset 0 -10px 0 #17130e,0 22px 0 #0d0a07,0 50px 60px rgba(31,27,21,.28)}
.chip{background:#fff;color:var(--ink);border-radius:999px;font-weight:700;font-size:52px;padding:26px 46px;display:inline-block;box-shadow:0 18px 40px rgba(31,27,21,.2);white-space:nowrap}.chip.on{background:var(--ac);color:#fff}
.borr{filter:blur(18px)}.risc{background:linear-gradient(var(--ac),var(--ac)) no-repeat 0 55%/0% 9px}mark{color:inherit;font-weight:700;border-radius:8px;background:linear-gradient(#f5b89d,#f5b89d) no-repeat 0 0/0% 100%}`;
const r2 = x => Math.round(x * 1000) / 1000, norm = s => s.toLowerCase().replace(/[^\p{L}\p{N}]/gu, "");
const NOMES = /^(Claude|IPVA|Mac|Control|Command|Janeiro|Pix)/;
const ts = s => { const m = Math.round(s * 1000), p = (n, k = 2) => String(n).padStart(k, "0"); return p(Math.floor(m / 3600000)) + ":" + p(Math.floor(m / 60000) % 60) + ":" + p(Math.floor(m / 1000) % 60) + "," + p(m % 1000, 3); };
const EF = {
  sobe: { de: { opacity: 0, y: 620, scaleY: 1.22, filter: "blur(14px)" }, para: { opacity: 1, y: 0, scaleY: 1, filter: "blur(0px)", duration: .55, ease: "expo.out" } },
  desce: { de: { opacity: 0, y: -620, scaleY: 1.22, filter: "blur(14px)" }, para: { opacity: 1, y: 0, scaleY: 1, filter: "blur(0px)", duration: .55, ease: "expo.out" } },
  esq: { de: { opacity: 0, x: -900, scaleX: 1.3, filter: "blur(16px)" }, para: { opacity: 1, x: 0, scaleX: 1, filter: "blur(0px)", duration: .55, ease: "expo.out" } },
  dir: { de: { opacity: 0, x: 900, scaleX: 1.3, filter: "blur(16px)" }, para: { opacity: 1, x: 0, scaleX: 1, filter: "blur(0px)", duration: .55, ease: "expo.out" } },
  pop: { de: { opacity: 0, scale: .4 }, para: { opacity: 1, scale: 1, duration: .5, ease: "back.out(1.7)" } },
  surge: { de: { opacity: 0, y: 40 }, para: { opacity: 1, y: 0, duration: .45, ease: "expo.out" } },
  aperta: { para: { y: 20, duration: .09, ease: "power3.out", yoyo: true, repeat: 1, repeatDelay: .05 } },
  segura: { para: { y: 20, duration: .16, ease: "power3.out" } }, solta: { para: { y: 0, duration: .4, ease: "back.out(3)" } },
  pulo: { para: { scale: 1.09, duration: .13, ease: "power3.out", yoyo: true, repeat: 1 } },
  marca: { para: { backgroundSize: "100% 100%", duration: .4, ease: "expo.out" } }, risca: { para: { backgroundSize: "100% 9px", duration: .35, ease: "expo.out" } },
  nitido: { para: { filter: "blur(0px)", duration: .45, ease: "expo.out" } }, some: { para: { opacity: 0, duration: .15 } },
  cai: { para: { y: 1300, rotation: 35, duration: .7, ease: "power3.in" } },
};
// quebra a fala em frases curtas para o título
const frases = tk => { const o = []; let g = []; tk.forEach((w, j) => { g.push(j); const resta = tk.length - j - 1; if (/[.?!]$/.test(w) || (/[,:]$/.test(w) && g.length >= 4 && resta >= 2) || g.length >= 9 && resta >= 3) { o.push(g); g = []; } }); if (g.length) o.push(g); return o; };

for (const [v, d] of Object.entries(V)) {
  if (so && v !== so) continue;
  if (!F[v] || !T[v]) throw Error(v + ": falta em falas.json ou tempos.json");
  if (F[v].length !== d.cenas.length) throw Error(v + ": " + F[v].length + " falas, " + d.cenas.length + " cenas");
  let t = 0, js = [], html = "", srt = "", n = 0, aud = []; const fotos = [.05];
  d.cenas.forEach((c, i) => {
    const toks = F[v][i].split(/\s+/), tempo = [];
    for (const [a, b, txt] of T[v][i]) { const k = txt.trim().split(/\s+/).length; for (let j = 0; j < k; j++) tempo.push([a + (b - a) * j / k, a + (b - a) * (j + 1) / k]); }
    if (tempo.length !== toks.length) throw Error(v + " cena " + (i + 1) + ": " + tempo.length + "x" + toks.length);
    const ult = i === d.cenas.length - 1, dur = tempo.at(-1)[1] + (ult ? 1.1 : (d.folga ?? .12)), ini = t, S = "#s" + i;
    aud.push({ f: "audio/" + v + "-" + i + ".mp3", ini, len: tempo.at(-1)[1] + .2 });
    const ks = (c.chaves ?? []).map(norm), usadas = new Set(), fr = frases(toks);
    let tit = "";
    fr.forEach((g, q) => {
      const id = "f" + i + "_" + q, a0 = q ? ini + tempo[g[0]][0] - .05 : ini - (i ? .1 : 0), b0 = q < fr.length - 1 ? ini + tempo[fr[q + 1][0]][0] - .05 : null;
      tit += '<div class="fr" id="' + id + '">' + g.map((j, z) => { let w = toks[j]; if (!z && !NOMES.test(w) && (w.length === 1 || w !== w.toUpperCase())) w = w[0].toLowerCase() + w.slice(1); const k = ks.includes(norm(w)) && !usadas.has(norm(w)) && usadas.add(norm(w)); g[z] = [j, k];
        return '<span class="w' + (k ? " k" : "") + '" id="w' + i + "_" + j + '">' + (k ? '<span class="mo"><i></i><i></i><i></i><i></i></span>' : "") + w.replace(/[,.:]$/, "") + "</span>"; }).join(" ") + "</div>";
      js.push('tl.set("#' + id + '",{opacity:1},' + r2(Math.max(0, a0)) + ");" + (b0 ? 'tl.set("#' + id + '",{opacity:0},' + r2(b0) + ");" : ""));
      g.forEach(([j, k], z) => { const s = "#w" + i + "_" + j, q0 = r2(Math.max(0, ini + tempo[j][0] - .06));
        if (!i && !j) js.push('tl.set("' + s + '",{opacity:1},0);'); else js.push('tl.fromTo("' + s + '",{opacity:0,y:26},{opacity:1,y:0,duration:.22,ease:"expo.out"},' + q0 + ");");
        if (k) js.push('tl.fromTo("' + s + ' .mo",{opacity:0,scale:1.35},{opacity:1,scale:1,duration:.32,ease:"expo.out"},' + r2(q0 + .08) + ");");
        else if (z < g.length - 1) js.push('tl.to("' + s + '",{color:"var(--ap)",duration:.12},' + r2(ini + tempo[g[z + 1][0]][0] - .02) + ");"); });
      const tx = g.map(([j]) => toks[j]).join(" "); srt += ++n + "\n" + ts(ini + tempo[g[0][0]][0]) + " --> " + ts(ini + tempo[g.at(-1)[0]][1] + .1) + "\n" + tx + "\n\n";
    });
    html += '<div class="sc ' + c.fundo + '" id="s' + i + '" style="z-index:' + (i + 1) + (i ? "" : ";opacity:1") + '">' + tit + '<div class="ob" id="objs' + i + '">' + c.h.replaceAll("\n", " ") + '</div><div class="br">Claude For Dummies</div></div>\n';
    if (!i) js.push('tl.set("' + S + '",{opacity:1},0);');
    else { const [x, y] = c.de ?? [540, 1050], P = r => "circle(" + r + "px at " + x + "px " + y + "px)", a = r2(ini - .2);
      js.push('tl.set("' + S + '",{opacity:1,clipPath:"' + P(0) + '"},' + a + ');tl.fromTo("' + S + '",{clipPath:"' + P(0) + '"},{clipPath:"' + P(54) + '",duration:.13,ease:"power3.out"},' + a + ');tl.to("' + S + '",{clipPath:"' + P(1900) + '",duration:.3,ease:"power3.inOut"},' + r2(a + .13) + ');tl.set("#s' + (i - 1) + '",{opacity:0},' + r2(a + .5) + ");"); }
    js.push('tl.fromTo("#objs' + i + '",{y:10},{y:-14,duration:' + r2(dur + .3) + ',ease:"sine.inOut"},' + r2(Math.max(0, ini - .1)) + ");");
    for (const [sel, pal, ef, at0 = 0, qual = 0] of c.a) {
      const oc = toks.map((x, k) => norm(x) === norm(pal) ? k : -1).filter(k => k >= 0), k = oc[qual]; if (k === undefined) throw Error(v + " " + (i + 1) + ": palavra " + pal);
      const e = typeof ef === "string" ? EF[ef] : ef; if (!e) throw Error("efeito " + ef);
      const q = r2(Math.max(ini + (i ? .02 : 0), ini + tempo[k][0] - .06 + at0)), par = { duration: .5, ease: "expo.out", ...e.para };
      js.push(e.de ? 'tl.fromTo("' + sel + '",' + JSON.stringify(e.de) + "," + JSON.stringify(par) + "," + q + ");" : 'tl.to("' + sel + '",' + JSON.stringify(par) + "," + q + ");");
    }
    fotos.push(r2(ini + dur * .45), r2(ini + dur - .24)); t = ini + dur;
  });
  const total = r2(t), dir = "src-" + v; mkdirSync(dir, { recursive: true });
  writeFileSync(dir + "/index.html", '<!doctype html><html lang="pt-BR" data-resolution="portrait"><head><meta charset="UTF-8"><meta name="viewport" content="width=1080, height=1920"><script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></' + 'script>\n<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;700&display=swap" rel="stylesheet"><style>' + CSS + '</style></head><body>\n<div id="root" data-composition-id="main" data-start="0" data-duration="' + total + '" data-width="1080" data-height="1920">\n' + html + '</div>\n<script>window.__timelines=window.__timelines||{};const tl=gsap.timeline({paused:true});\n' + js.join("\n") + '\nwindow.__timelines["main"]=tl;tl.seek(0);</' + "script></body></html>");
  for (const f of ["hyperframes.json", "package.json"]) copyFileSync(AQUI + "/base/" + f, dir + "/" + f);
  writeFileSync(dir + "/meta.json", JSON.stringify({ id: v, name: v })); writeFileSync(dir + "/fotos.txt", fotos.join(","));
  mkdirSync("saida/" + v, { recursive: true }); writeFileSync("saida/" + v + "/legendas.srt", srt);
  // só a voz: sem efeito é melhor que efeito genérico
  const N = aud.length, fc = aud.map((a, i) => "[" + i + "]atrim=0:" + r2(a.len) + ",aresample=48000,adelay=" + Math.round(a.ini * 1000) + ":all=1[v" + i + "]").join(";") + ";" + aud.map((_, i) => "[v" + i + "]").join("") + "amix=inputs=" + N + ":normalize=0,loudnorm=I=-14:TP=-1.5,apad=whole_dur=" + total + "[o]";
  execFileSync("ffmpeg", ["-v", "error", "-y", ...aud.flatMap(a => ["-i", a.f]), "-filter_complex", fc, "-map", "[o]", "-ac", "2", "-ar", "48000", "-t", String(total), dir + "/voz.wav"]);
  console.log(v, total + "s");
}
