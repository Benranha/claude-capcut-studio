// Peças de cena reutilizáveis. Desenho novo que servir para outros vídeos entra aqui.
// Personagem original, em formas simples
const P = (id, { hair = "#5b3a24", shirt = "#d86439", mood = "neutro", beard = "", long = false, w = 380 } = {}) => {
  const boca = { neutro: `<path d="M125 168h50" />`, triste: `<path d="M122 176q28-26 56 0" />`, feliz: `<path d="M118 158q32 38 64 0" />`, susto: `<ellipse cx="150" cy="170" rx="13" ry="17" fill="#1f1b15"/>` }[mood];
  const sob = { neutro: `<path d="M100 98h26M174 98h26"/>`, triste: `<path d="M98 100l28-10M202 100l-28-10"/>`, feliz: `<path d="M98 96q14-12 28 0M174 96q14-12 28 0"/>`, susto: `<path d="M98 88q14-14 28-2M174 86q14-12 28 2"/>` }[mood];
  return `<svg id="${id}" width="${w}" viewBox="0 0 300 400" style="overflow:visible">
${long ? `<path d="M56 130Q50 20 150 20T244 130V250H56Z" fill="${hair}"/>` : ""}
<path d="M30 400V320Q30 236 150 236T270 320V400Z" fill="${shirt}"/><rect x="126" y="200" width="48" height="52" rx="22" fill="#d9a27c"/>
<circle cx="150" cy="130" r="86" fill="#edbd97"/>
<path d="M62 124Q58 26 150 30T238 124Q214 76 150 80T62 124Z" fill="${hair}"/>${beard ? `<path d="M92 160Q150 130 208 160Q200 222 150 224T92 160Z" fill="${beard}"/>` : ""}
<circle cx="114" cy="126" r="9" fill="#1f1b15"/><circle cx="186" cy="126" r="9" fill="#1f1b15"/>
<g fill="none" stroke="#1f1b15" stroke-width="8" stroke-linecap="round">${boca}${sob}</g></svg>`;
};
const MARK = (s = 110) => `<div class="mark" style="zoom:${s / 120}">${[0, 30, 60, 90, 120, 150].map(r => `<i style="transform:rotate(${r}deg)"></i>`).join("")}</div>`;
const at = (x, y, w, inner, id = "", extra = "") => `<div ${id ? `id="${id}"` : ""} style="position:absolute;left:${x}px;top:${y}px;width:${w}px;${extra}">${inner}</div>`;
const PRATO = (id, w = 360) => `<div class="prato" id="${id}" style="width:${w}px;height:${w}px"><i class="ar"></i><i class="fj"></i><i class="fr"></i><i class="sl"></i></div>`;
const FIM = (pal, linha) => at(440, 20, 200, `<div style="display:flex;justify-content:center">${MARK(150)}</div>`) + at(90, 200, 900, `<div class="big" style="font-size:96px">Comenta</div>`, "f1") + at(90, 330, 900, `<div style="text-align:center"><span class="palavra">${pal}</span></div>`, "f2") + at(90, 560, 900, `<div class="lead">${linha}</div>`, "f3");
const FINAL = (a, b) => at(440, 20, 200, `<div style="display:flex;justify-content:center">${MARK(150)}</div>`) + at(90, 230, 900, `<div class="big" style="font-size:110px">${a}</div>`, "f1") + at(90, 540, 900, `<div class="lead">${b}</div>`, "f3");
const BAR = (y, t, id, n = "✓", cor = "") => at(90, y, 900, `<div class="bar" style="font-size:48px;padding:26px 34px"><span class="check" ${cor ? 'style="background:' + cor + '"' : ""}>${n}</span><span>${t}</span></div>`, id);
const GEL = `<svg width="430" viewBox="0 0 430 720"><rect x="10" y="10" width="410" height="690" rx="46" fill="#fff"/><rect x="38" y="38" width="354" height="634" rx="26" fill="#dfeaf0"/><g fill="#b4c8d2"><rect x="38" y="232" width="354" height="12"/><rect x="38" y="440" width="354" height="12"/></g><ellipse cx="215" cy="222" rx="140" ry="14" fill="#fff"/><path d="M100 216Q96 110 215 110T330 216Z" fill="#c9793a"/><path d="M300 170l56-44" stroke="#c9793a" stroke-width="26" stroke-linecap="round"/><circle cx="360" cy="122" r="17" fill="#f4ece1"/><path d="M62 344H204L188 440H78Z" fill="#d86439"/><path d="M66 344Q133 268 200 344Z" fill="#fff"/><path d="M228 344H370L354 440H244Z" fill="#4f7a52"/><path d="M232 344Q299 276 366 344Z" fill="#e2b65c"/><path d="M80 560H350L322 672H108Z" fill="#1f1b15"/><path d="M84 560Q215 470 346 560Z" fill="#f6efcf"/><g fill="#5f9a4e"><circle cx="160" cy="538" r="10"/><circle cx="250" cy="530" r="10"/></g><g fill="#d86439"><circle cx="205" cy="528" r="10"/><circle cx="292" cy="546" r="10"/></g></svg>`;
const LIM = (id, w, cor = "var(--ac)") => '<div style="height:34px;border-radius:17px;background:var(--so);overflow:hidden"><div id="' + id + '" style="width:' + w + '%;height:100%;border-radius:17px;background:' + cor + '"></div></div>';
const USO = (b, extra) => '<div class="card" style="padding:36px 44px"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:24px"><b style="font-size:46px">Seu limite de uso</b><span style="font-size:28px;color:var(--mu)">ilustração da tela</span></div>' + LIM(b, 92) + '<div style="text-align:center;margin-top:36px">' + extra + '</div></div>';
const PRES = '<svg width="250" viewBox="0 0 250 250"><rect x="25" y="105" width="200" height="135" rx="16" fill="#d86439"/><rect x="10" y="70" width="230" height="52" rx="14" fill="#e58a65"/><rect x="105" y="70" width="40" height="170" fill="#f4ece1"/><path d="M125 68Q60 10 48 44T125 68Q190 10 202 44T125 68Z" fill="none" stroke="#f4ece1" stroke-width="16" stroke-linejoin="round"/></svg>';

export { P, MARK, at, PRATO, FIM, FINAL, BAR, GEL, LIM, USO, PRES };
