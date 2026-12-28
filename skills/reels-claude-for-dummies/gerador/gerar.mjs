// Gera o HTML (HyperFrames), a trilha de voz e o SRT de cada vídeo da pasta atual.
// Uso, dentro da pasta do lote: node <skill>/gerador/gerar.mjs [slug]
// chaves: [["palavra"], ...] no vídeo (uma lista por cena) liga o texto grande palavra a palavra, com moldura na palavra-chave,
// no lugar do título parado e da caixa preta. É o padrão do canal desde 25/12/2026. Sem chaves, sai o modelo antigo.
import { readFileSync, writeFileSync, mkdirSync, copyFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { dirname, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import * as pecas from "./pecas.mjs";
const AQUI = dirname(fileURLToPath(import.meta.url)), SONS = resolve(AQUI, "../../../sons"), so = process.argv[2];
const F = JSON.parse(readFileSync("falas.json")), T = JSON.parse(readFileSync("tempos.json"));
const WHOOSH = resolve(SONS, JSON.parse(readFileSync(SONS + "/catalogo.json")).sons.find(s => s.id === "whoosh-golpe").arquivo);
const V = (await import(pathToFileURL(resolve("cenas.mjs")).href)).default(pecas);

const CSS = `:root{--g:#f4ece1;--ink:#1f1b15;--ac:#d86439;--mu:#8a8075;--so:#e9dfd1}*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:var(--g)}#root{width:1080px;height:1920px;position:relative;font-family:Inter,sans-serif;color:var(--ink);overflow:hidden}
.bg{position:absolute;inset:0;opacity:0}.esc{background:var(--ink)}.lar{background:var(--ac)}em{color:var(--ac);font-style:normal}
#hdr{position:absolute;left:60px;right:60px;top:235px;text-align:center;font-size:82px;line-height:1.06;font-weight:700;letter-spacing:-.025em}
.hd{position:absolute;left:0;right:0;top:0;opacity:0}.hd.esc,.hd.lar{background:none;color:#fff}.hd.lar em{color:#1f1b15}
.scene{position:absolute;left:0;top:470px;width:1080px;height:760px;opacity:0}.s-esc,.s-lar{color:#fff}.s-esc .card,.s-esc .bubble,.s-lar .card,.s-esc .bar{color:var(--ink)}
.card{background:#fff;border-radius:30px;box-shadow:0 20px 50px rgba(31,27,21,.14)}.bubble{background:#fff;border-radius:30px 30px 30px 8px;padding:30px 38px;font-size:46px;font-weight:700;line-height:1.2;box-shadow:0 14px 34px rgba(31,27,21,.12)}
.bubble.me{background:var(--ink);color:#fff;border-radius:30px 30px 8px 30px}.bubble.q{display:flex;align-items:center;gap:28px;font-size:50px;padding:34px}.q span,.cui span{width:74px;height:74px;border-radius:50%;background:var(--ac);color:#fff;display:flex;align-items:center;justify-content:center;flex:none;font-size:42px;font-weight:700}
.stamp{border:9px solid var(--ac);color:#fff;background:var(--ac);font-weight:700;font-size:58px;line-height:1.05;padding:20px;border-radius:22px;text-align:center;transform:rotate(-6deg)}
.row3{display:flex;justify-content:center;gap:60px}.kicker{font-size:46px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;text-align:center}.frase{padding:56px;font-size:82px;font-weight:700;line-height:1.14;letter-spacing:-.02em}.frase em{display:inline-block}
.txt{padding:48px;font-size:50px;line-height:1.42;font-weight:500}.txt p{margin:10px 0;padding:14px 20px;border-radius:16px}.txt .al{background:var(--ac);color:#fff}mark{color:inherit;font-weight:700;background:linear-gradient(#f5b89d,#f5b89d) no-repeat 0 0/0% 100%;border-radius:8px}
.bar{background:#fff;border-radius:26px;padding:34px 40px;font-size:58px;font-weight:700;display:flex;align-items:center;gap:30px;box-shadow:0 14px 34px rgba(31,27,21,.1)}.check{width:68px;height:68px;border-radius:50%;background:#4f7a52;color:#fff;display:flex;align-items:center;justify-content:center;font-size:40px;flex:none}.check.x{background:var(--ac)}
.btn{display:inline-block;background:var(--ac);color:#fff;font-size:60px;font-weight:700;padding:28px 64px;border-radius:999px}.big{font-size:104px;line-height:1.05;font-weight:700;letter-spacing:-.03em;text-align:center}.lead{font-size:46px;font-weight:500;text-align:center}.tag{font-size:30px;color:var(--mu);text-align:center;line-height:1.35}
.pill{background:var(--ink);color:#fff;font-size:46px;font-weight:700;padding:22px 40px;border-radius:999px}.doc{height:560px;padding:50px 44px;border:2px solid var(--so)}.doc i{display:block;height:13px;border-radius:7px;background:#cfc4b5;margin-bottom:23px}.doc i:nth-child(3n){width:68%}.doc b{display:block;color:var(--ac);font-size:36px;border-top:4px solid var(--ink);padding-top:12px}
.phone{height:740px;background:var(--ink);border-radius:60px;padding:20px}.scr{height:100%;border-radius:42px;background:var(--g);position:relative}.plus{position:absolute;left:30px;bottom:34px;width:96px;height:96px;border-radius:50%;background:var(--ac);color:#fff;font-size:72px;font-weight:500;display:flex;align-items:center;justify-content:center}.menu{position:absolute;left:30px;bottom:160px;width:310px;background:#fff;border-radius:26px;padding:18px;font-size:44px;font-weight:700}.menu p{padding:16px 20px;border-radius:14px;background:linear-gradient(#f5b89d,#f5b89d) no-repeat 0 0/0% 100%}
#flash{position:absolute;left:0;top:-470px;width:1080px;height:1920px;background:#fff;opacity:0}.cui{display:flex;gap:34px;align-items:center;padding:46px;font-size:50px;font-weight:700;line-height:1.35}.cui s{text-decoration:none;color:var(--mu);font-weight:500;background:linear-gradient(#1f1b15,#1f1b15) no-repeat 0 0/0% 100%}
.robo{width:150px;height:150px;border-radius:34px;background:var(--ink);position:relative}.robo i{position:absolute;top:46px;left:38px;width:20px;height:26px;border-radius:10px;background:#fff}.robo i+i{left:92px}.robo u{position:absolute;left:48px;top:84px;width:54px;height:28px;border-radius:0 0 30px 30px;background:var(--ac)}
.mark{width:120px;height:120px;position:relative}.mark i{position:absolute;left:52px;top:4px;width:16px;height:112px;border-radius:8px;background:var(--ac)}
.cap{position:absolute;left:0;right:0;top:1290px;text-align:center;opacity:0}.cap span{display:inline-block;background:var(--ink);color:#fff;font-size:56px;font-weight:700;padding:20px 36px;border-radius:18px;box-shadow:0 0 0 4px rgba(255,255,255,.16)}
.bar small{display:block;font-size:36px;font-weight:500;color:var(--mu);margin-top:6px}.bar>small{display:inline;margin:0 0 0 auto}.bar span:not(.check){display:block}
.prato{border-radius:50%;background:#fff;border:14px solid #e9dfd1;position:relative;box-shadow:0 20px 50px rgba(31,27,21,.2)}.prato i{position:absolute;border-radius:50%}.ar{left:14%;top:16%;width:40%;height:36%;background:#f6f1e6;box-shadow:inset 0 0 0 6px #ece3d2}.fj{left:48%;top:16%;width:36%;height:32%;background:#5a3420}.fr{left:22%;top:52%;width:38%;height:30%;background:#d9a25c;border-radius:40%!important}.sl{left:58%;top:50%;width:28%;height:32%;background:#5f9a4e}
.xis{width:300px;height:300px;border-radius:50%;background:var(--ac);color:#fff;font-size:220px;font-weight:700;display:flex;align-items:center;justify-content:center}.robo.grande{width:300px;height:300px;border-radius:60px;zoom:1}.robo.grande i{top:92px;left:76px;width:40px;height:52px;border-radius:20px}.robo.grande i+i{left:184px}.robo.grande u{left:96px;top:168px;width:108px;height:56px}
.palavra{display:inline-block;background:var(--ac);color:#fff;font-size:130px;font-weight:700;letter-spacing:.02em;padding:24px 60px;border-radius:28px}.cal{padding:40px;text-align:center}.cal b{font-size:44px;letter-spacing:.1em;color:var(--ac)}.cal div{display:flex;justify-content:space-between;margin-top:30px;font-size:52px;font-weight:700}.cal span{width:72px;height:72px;line-height:72px;border-radius:50%}.cal .dia{background:var(--ac);color:#fff}
.borr{filter:blur(14px)}.s-lar .bar{color:var(--ink)}.pill.sm{font-size:36px;padding:18px 28px;white-space:nowrap}.risc{background:linear-gradient(var(--ac),var(--ac)) no-repeat 0 55%/0% 8px}.resp{padding:28px;font-size:32px;line-height:1.35;font-weight:500;min-height:380px}.resp b{display:block;color:var(--ac);font-size:40px;margin-bottom:12px}
.mold .scene{top:610px}.mold #flash{top:-610px}.leg{position:absolute;left:90px;top:255px;width:900px;font-size:82px;line-height:1.22;font-weight:500;letter-spacing:-.035em;opacity:0;--fx:var(--ac);--ap:#a2978a}.leg.esc{background:none;color:#f4ece1;--ap:#80766a}.leg.lar{background:none;color:#fff;--fx:#1f1b15;--ap:#f3c3ae}.w{display:inline-block;position:relative;opacity:0}.w.k{font-weight:700;margin:0 .14em 0 .16em}
.mo{position:absolute;inset:-4px -16px -6px;border:4px solid var(--fx);opacity:0}.mo i{position:absolute;width:18px;height:18px;background:var(--fx)}.mo i:nth-child(1){left:-11px;top:-11px}.mo i:nth-child(2){right:-11px;top:-11px}.mo i:nth-child(3){left:-11px;bottom:-11px}.mo i:nth-child(4){right:-11px;bottom:-11px}
#br{position:absolute;left:0;right:0;top:1455px;text-align:center;font-size:34px;font-weight:700;color:var(--ac)}.brl{color:#fff!important}`;
const r2 = x => Math.round(x * 1000) / 1000, norm = s => s.toLowerCase().replace(/[^\p{L}\p{N}]/gu, "");
const ts = s => { const m = Math.round(s * 1000), p = (n, k = 2) => String(n).padStart(k, "0"); return `${p(Math.floor(m / 3600000))}:${p(Math.floor(m / 60000) % 60)}:${p(Math.floor(m / 1000) % 60)},${p(m % 1000, 3)}`; };

const NOMES = /^(Android|iPhone|Windows|LocalSend|Claude|IPVA|Mac|Control|Command|Janeiro|Pix|Instagram|WhatsApp|Google)/;
const frases = tk => { const o = []; let g = []; tk.forEach((w, j) => { g.push(j); const resta = tk.length - j - 1; if (/[.?!]$/.test(w) || (/[,:]$/.test(w) && g.length >= 4 && resta >= 2) || g.length >= 9 && resta >= 3) { o.push(g); g = []; } }); if (g.length) o.push(g); return o; };

for (const [v, d] of Object.entries(V)) {
  if (so && v !== so) continue;
  if (!F[v] || !T[v]) throw Error(`${v}: falta em falas.json ou tempos.json (rode narrar.py)`);
  if (F[v].length !== d.cenas.length || d.fundo.length !== d.cenas.length) throw Error(`${v}: ${F[v].length} falas, ${d.cenas.length} cenas, ${d.fundo.length} fundos`);
  if (d.chaves && d.chaves.length !== d.cenas.length) throw Error(`${v}: ${d.chaves.length} chaves, ${d.cenas.length} cenas`);
  let t = 0, js = [], html = "", srt = "", n = 0, caps = "", aud = [], bgs = "";
  d.cenas.forEach((c, i) => {
    const toks = F[v][i].split(/\s+/), tempo = [];
    for (const [a, b, txt] of T[v][i]) { const k = txt.trim().split(/\s+/).length; for (let j = 0; j < k; j++) tempo.push([a + (b - a) * j / k, a + (b - a) * (j + 1) / k]); }
    if (tempo.length !== toks.length) throw Error(`${v} cena ${i + 1}: ${tempo.length}x${toks.length}`);
    const ult = i === d.cenas.length - 1, dur = r2(tempo.at(-1)[1] + (ult ? .9 : .28)), ini = r2(t);
    aud.push({ f: `audio/${v}-${i}.mp3`, ini, len: tempo.at(-1)[1] + .2 });
    const fu = d.fundo[i], S = `#sc${i + 1}`;
    if (fu) bgs += `<div class="bg ${fu}" id="bg${i}"></div>`;
    html += `<div class="hd ${fu}" id="h${i}">${d.chaves ? "" : d.titulo}</div>@@<div class="scene s-${fu}" id="sc${i + 1}">${c.h.replaceAll("\n"," ")}</div>\n`;
    const liga = s => js.push(`tl.set("${s}",{opacity:1},${ini});` + (ult ? "" : `tl.set("${s}",{opacity:0},${r2(ini + dur)});`));
    if (fu) { liga(`#bg${i}`); js.push(`tl.set("#br",{className:"brl"},${ini});`); } else js.push(`tl.set("#br",{className:""},${ini});`);
    liga(`#h${i}`); liga(S);
    if (i) js.push(`tl.fromTo("${S}",{x:120},{x:0,duration:.28,ease:"power3.out"},${ini});`);
    js.push(`tl.fromTo("${S}",{scale:1},{scale:1.025,duration:${dur},ease:"none",transformOrigin:"50% 50%"},${ini});`);
    for (const [sel, pal, ef, at0 = 0, st = 0] of c.a) {
      const k = toks.findIndex(x => norm(x) === norm(pal)); if (k < 0) throw Error(`${v} ${i + 1}: palavra ${pal}`);
      const q = r2(Math.max(ini + .02, ini + tempo[k][0] - .06 + at0)), g = st ? `,stagger:${st}` : "";
      js.push({ up: `tl.fromTo("${sel}",{opacity:0,y:50},{opacity:1,y:0,duration:.28,ease:"power3.out"${g}},${q});`,
        pop: `tl.fromTo("${sel}",{opacity:0,scale:.7},{opacity:1,scale:1,duration:.34,ease:"back.out(2)"${g}},${q});`,
        bate: `tl.fromTo("${sel}",{opacity:0,scale:1.8},{opacity:1,scale:1,duration:.22,ease:"power3.in"${g}},${q});`,
        pulo: `tl.to("${sel}",{scale:1.1,duration:.13,yoyo:true,repeat:1,transformOrigin:"50% 80%"},${q});`,
        voa: `tl.fromTo("${sel}",{x:0,y:0},{x:${st?.[0] ?? 0},y:${st?.[1] ?? 0},duration:${st?.[2] ?? 1},ease:"power2.inOut"},${q});`, // último campo: [dx, dy, duração]
        some: `tl.to("${sel}",{opacity:0,duration:.1},${q});`,
        marca: `tl.to("${sel}",{backgroundSize:"100% 100%",duration:.3},${q});`, risca: `tl.to("${sel}",{backgroundSize:"100% 8px",duration:.3},${q});`, tarja: `tl.to("${sel}",{backgroundSize:"100% 100%",color:"#1f1b15",duration:.35},${q});`,
        zera: `tl.to("${sel}",{width:"0%",duration:.5,ease:"power2.inOut"},${q});`,
        nitido: `tl.to("${sel}",{filter:"blur(0px)",duration:.4},${q});`, flash: `tl.fromTo("${sel}",{opacity:0},{opacity:.95,duration:.07,yoyo:true,repeat:1,repeatDelay:.04},${q});` }[ef]);
    }
    if (d.chaves) { // texto palavra a palavra com moldura
      const ks = d.chaves[i].map(norm), us = new Set(), fr = frases(toks);
      for (const k of ks) if (!toks.some(w => norm(w) === k)) throw Error(`${v} ${i + 1}: chave ${k} não está na fala`);
      fr.forEach((g, q) => {
        const id = `f${i}_${q}`, a0 = q ? ini + tempo[g[0]][0] - .05 : ini, b0 = q < fr.length - 1 ? ini + tempo[fr[q + 1][0]][0] - .05 : ult ? null : ini + dur;
        const kk = g.map(j => { const k = norm(toks[j]); return ks.includes(k) && !us.has(k) && !!us.add(k); });
        caps += `<div class="leg ${fu}" id="${id}">` + g.map((j, z) => { let w = toks[j]; if (!z && !NOMES.test(w) && (w.length === 1 || w !== w.toUpperCase())) w = w[0].toLowerCase() + w.slice(1);
          return `<span class="w${kk[z] ? " k" : ""}" id="w${i}_${j}">${kk[z] ? '<span class="mo"><i></i><i></i><i></i><i></i></span>' : ""}${w.replace(/[,.:]$/, "")}</span>`; }).join(" ") + "</div>";
        js.push(`tl.set("#${id}",{opacity:1},${r2(a0)});` + (b0 ? `tl.set("#${id}",{opacity:0},${r2(b0)});` : ""));
        g.forEach((j, z) => { const s = `#w${i}_${j}`, q0 = r2(Math.max(0, ini + tempo[j][0] - .06));
          js.push(!i && !j ? `tl.set("${s}",{opacity:1},0);` : `tl.fromTo("${s}",{opacity:0,y:26},{opacity:1,y:0,duration:.22,ease:"expo.out"},${q0});`);
          if (kk[z]) js.push(`tl.fromTo("${s} .mo",{opacity:0,scale:1.35},{opacity:1,scale:1,duration:.32,ease:"expo.out"},${r2(q0 + .08)});`);
          else if (z < g.length - 1) js.push(`tl.to("${s}",{color:"var(--ap)",duration:.12},${r2(ini + tempo[g[z + 1]][0] - .02)});`); });
        srt += `${++n}\n${ts(ini + tempo[g[0]][0])} --> ${ts(ini + tempo[g.at(-1)][1] + .1)}\n${g.map(j => toks[j]).join(" ")}\n\n`;
      });
      t = ini + dur; return;
    }
    // legendas: até 24 letras, quebra em pontuação
    let g = []; const solta = () => { if (!g.length) return; const a = ini + tempo[g[0]][0], prox = g.at(-1) + 1, b = ini + (prox < toks.length ? tempo[prox][0] : tempo.at(-1)[1] + .15), tx = g.map(j => toks[j]).join(" ").replace(/[.,:]$/, "");
      caps += `<div class="cap" id="k${++n}"><span>${tx}</span></div>`; js.push(`tl.set("#k${n}",{opacity:1},${r2(a)});tl.set("#k${n}",{opacity:0},${r2(b)});`); srt += `${n}\n${ts(a)} --> ${ts(b)}\n${tx}\n\n`; g = []; };
    toks.forEach((w, j) => { if (g.length && (g.map(x => toks[x]).join(" ") + " " + w).length > (/[.,:?!]$/.test(w) ? 31 : 24)) solta(); g.push(j); if (/[.?!]$/.test(w) || (/[,:]$/.test(w) && g.map(x => toks[x]).join(" ").length > 7)) solta(); }); solta();
    t = ini + dur;
  });
  const total = r2(t), dir = `src-${v}`; mkdirSync(dir, { recursive: true });
  const hds = html.split("\n").filter(Boolean).map(l => l.split("@@"));
  writeFileSync(`${dir}/index.html`, `<!doctype html><html lang="pt-BR" data-resolution="portrait"><head><meta charset="UTF-8"><meta name="viewport" content="width=1080, height=1920"><script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;700&display=swap" rel="stylesheet"><style>${CSS}</style></head><body>
<div id="root"${d.chaves ? ' class="mold"' : ""} data-composition-id="main" data-start="0" data-duration="${total}" data-width="1080" data-height="1920">${bgs}<div id="hdr">${hds.map(x => x[0]).join("")}</div>
${hds.map(x => x[1]).join("\n")}
${caps}<div id="br">${d.marca ?? "Claude For Dummies"}</div></div>
<script>window.__timelines=window.__timelines||{};const tl=gsap.timeline({paused:true});
${js.join("\n")}
window.__timelines["main"]=tl;tl.seek(0);</script></body></html>`);
  for (const f of ["hyperframes.json", "package.json"]) copyFileSync(`${AQUI}/base/${f}`, `${dir}/${f}`);
  writeFileSync(`${dir}/meta.json`, JSON.stringify({ id: v, name: v }));
  mkdirSync(`saida/${v}`, { recursive: true }); writeFileSync(`saida/${v}/legendas.srt`, srt);
  // voz + whoosh discreto nas trocas
  const inp = aud.flatMap(a => ["-i", a.f]).concat(["-i", WHOOSH]), N = aud.length;
  const fc = aud.map((a, i) => `[${i}]atrim=0:${a.len},aresample=48000,adelay=${Math.round(a.ini * 1000)}:all=1[v${i}]`).join(";") + `;[${N}]aresample=48000,volume=0.16,asplit=${N - 1}${aud.slice(1).map((_, i) => `[w${i}]`).join("")};` + aud.slice(1).map((a, i) => `[w${i}]adelay=${Math.max(0, Math.round(a.ini * 1000 - 180))}:all=1[x${i}]`).join(";") + `;${aud.map((_, i) => `[v${i}]`).join("")}${aud.slice(1).map((_, i) => `[x${i}]`).join("")}amix=inputs=${2 * N - 1}:normalize=0,loudnorm=I=-14:TP=-1.5,apad=whole_dur=${total}[o]`;
  execFileSync("ffmpeg", ["-v", "error", "-y", ...inp, "-filter_complex", fc, "-map", "[o]", "-ac", "2", "-ar", "48000", "-t", String(total), `${dir}/voz.wav`]);
  console.log(v, total + "s", n + " legendas");
}
