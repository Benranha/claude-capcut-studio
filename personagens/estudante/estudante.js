// Personagem estudante do canal Toda a Natureza Canta, em vetor articulado, com a biblioteca de gestos.
// Gerado a partir de work/personagem-vetor (rodada 4). Coordenadas do desenho = quadro 1080x1920.
//
// Uso numa composição do HyperFrames (GSAP já carregado):
//   const e = Estudante.desenhar(document.querySelector("svg"), { escala: 1 })
//   const tl = gsap.timeline({ paused: true })
//   let t = 0.3
//   t = e.acenar(tl, t) + 0.3
//   t = e.lupa(tl, t) + 0.3
//   e.respirar(tl, t + 0.6)
//   e.ligar(tl)
//   window.__timelines["main"] = tl
//
// Cada gesto recebe a linha do tempo e o segundo em que começa, e devolve o segundo em que termina,
// com o boneco de volta à pose parada. Assim os gestos se encadeiam em qualquer ordem.

(function () {
  const DEFS = `<!-- Sombra dura deslocada, como papel recortado sobre papel -->
<filter id="sombra" x="-20%" y="-20%" width="140%" height="140%">
  <feDropShadow dx="0" dy="10" stdDeviation="5" flood-color="#0f2f44" flood-opacity=".42" />
</filter>
<!-- Textura de papel, semente fixa -->
<filter id="grao" x="0" y="0" width="100%" height="100%">
  <feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="11" />
  <feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .16 0" result="fino" />
  <feTurbulence type="fractalNoise" baseFrequency=".03 .18" numOctaves="2" seed="5" result="fibra0" />
  <feColorMatrix in="fibra0" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .07 0" result="fibra" />
  <feMerge><feMergeNode in="fino" /><feMergeNode in="fibra" /></feMerge>
</filter>`;
  const CHAO = `<ellipse cx="540" cy="1652" rx="250" ry="24" fill="#123a52" opacity=".55" />`;
  const BONECO = `<g id="boneco">
  <!-- Calça: uma peça com as duas pernas, separadas a partir da coxa -->
  <g filter="url(#sombra)">
    <path d="M405 1130 H675 V1525 Q675 1535 665 1535 H552 Q545 1535 545 1525 V1262 Q540 1248 535 1262 V1525 Q535 1535 528 1535 H415 Q405 1535 405 1525 Z" fill="#8a852c" />
    <rect x="397" y="1482" width="146" height="52" rx="16" fill="#958f33" />
    <rect x="537" y="1482" width="146" height="52" rx="16" fill="#958f33" />
  </g>
  <!-- Tênis: altos e arredondados, ponta virada para fora, duas tiras, sola -->
  <g filter="url(#sombra)">
    <g transform="translate(-16 -70) translate(420 1716) scale(.88) translate(-420 -1716)">
      <path d="M528 1584 Q546 1714 512 1716 H340 Q298 1716 304 1676 Q312 1616 392 1590 Q466 1568 528 1584 Z" fill="#f5e0b0" />
      <path d="M304 1694 Q298 1640 366 1612 Q352 1660 370 1704 Z" fill="#fbecc9" />
      <rect x="404" y="1612" width="118" height="28" rx="13" fill="#ead29f" transform="rotate(-12 463 1626)" />
      <rect x="398" y="1656" width="128" height="28" rx="13" fill="#ead29f" transform="rotate(-8 462 1670)" />
      <rect x="300" y="1700" width="236" height="20" rx="10" fill="#e3c68f" />
    </g>
    <g transform="translate(16 -70) translate(660 1716) scale(.88) translate(-660 -1716)">
      <path d="M552 1584 Q534 1714 568 1716 H740 Q782 1716 776 1676 Q768 1616 688 1590 Q614 1568 552 1584 Z" fill="#f5e0b0" />
      <path d="M776 1694 Q782 1640 714 1612 Q728 1660 710 1704 Z" fill="#fbecc9" />
      <rect x="558" y="1612" width="118" height="28" rx="13" fill="#ead29f" transform="rotate(12 617 1626)" />
      <rect x="554" y="1656" width="128" height="28" rx="13" fill="#ead29f" transform="rotate(8 618 1670)" />
      <rect x="544" y="1700" width="236" height="20" rx="10" fill="#e3c68f" />
    </g>
  </g>

  <!-- Tronco: moletom largo, em forma de A -->
  <g id="tronco" filter="url(#sombra)">
    <path d="M420 668 Q540 650 660 668 Q700 676 712 720 L734 1090 Q738 1162 680 1164 H400 Q342 1162 346 1090 L368 720 Q380 676 420 668 Z" fill="#eaae3e" />
    <rect x="350" y="1100" width="380" height="66" rx="30" fill="#d9a032" />
    <path d="M432 950 Q440 925 470 925 H610 Q640 925 648 950 L676 1100 H404 Z" fill="#f0b94c" />
    <path d="M432 952 Q418 1030 404 1100" stroke="#d2952b" stroke-width="7" fill="none" />
    <path d="M648 952 Q662 1030 676 1100" stroke="#d2952b" stroke-width="7" fill="none" />
  </g>

  <!-- Capuz: a parte de trás sobe atrás da cabeça, as bordas da frente cruzam em V -->
  <path d="M396 712 Q376 602 456 566 Q540 548 624 566 Q704 602 684 712 Z" fill="#d39a2e" filter="url(#sombra)" />
  <!-- Pescoço -->
  <path d="M486 640 H594 L540 780 Z" fill="#cf8d57" />
  <!-- Borda esquerda da tela do capuz, cai até o V -->
  <path d="M408 660 Q420 610 470 618 Q500 690 548 786 Q520 800 506 790 Q440 720 408 660 Z" fill="#eab040" filter="url(#sombra)" />
  <!-- Borda direita da tela, por cima da esquerda -->
  <path d="M672 660 Q660 610 610 618 Q580 690 532 786 Q556 804 574 792 Q640 720 672 660 Z" fill="#efb646" filter="url(#sombra)" />
  <path d="M444 650 Q480 700 520 770" stroke="#d2952b" stroke-width="5" fill="none" opacity=".7" />
  <path d="M636 650 Q600 700 560 770" stroke="#d2952b" stroke-width="5" fill="none" opacity=".7" />

  <!-- Cordão: as pontas seguem a lupa, onde quer que ela esteja -->
  <path id="cordaoA" d="M506 700 Q516 780 556 840" stroke="#6b3a1f" stroke-width="7" fill="none" />
  <path id="cordaoB" d="M576 700 Q600 780 592 840" stroke="#6b3a1f" stroke-width="7" fill="none" />
  <!-- Lupa pendurada no peito. O cabo fica no eixo +y do desenho local. -->
  <g id="lupaPeito" transform="translate(575 875) rotate(40)" filter="url(#sombra)">
    <rect x="-13" y="58" width="26" height="96" rx="12" fill="#ea6113" />
    <circle r="66" fill="#8a8c86" />
    <circle r="51" fill="#d9e2dd" />
    <path d="M-28 -20 Q-14 -40 14 -36" stroke="#ffffff" stroke-width="8" stroke-linecap="round" fill="none" opacity=".9" />
    <circle class="ponto" r="1" fill="none" />
  </g>

  <!-- Cabeça, articulada no pescoço -->
  <g id="cabeca" filter="url(#sombra)">
    <circle cx="362" cy="490" r="38" fill="#de9a60" />
    <circle cx="718" cy="490" r="38" fill="#de9a60" />
    <circle cx="368" cy="490" r="17" fill="#cc8650" />
    <circle cx="712" cy="490" r="17" fill="#cc8650" />
    <path d="M540 288 C662 288 726 368 726 472 C726 580 650 642 540 642 C430 642 354 580 354 472 C354 368 418 288 540 288 Z" fill="#e6a46a" />
    <!-- Cabelo: volume arredondado, mais largo que o rosto, franja caindo para a esquerda da tela -->
    <path d="M342 470 C318 330 392 196 540 190 C680 186 764 296 738 470 C726 420 712 388 694 366 C650 384 592 370 550 340 C510 390 440 402 386 392 C366 414 352 440 342 470 Z" fill="#5e3a22" />
    <path d="M404 250 C396 214 420 186 456 180 C446 204 448 224 462 240 Z" fill="#5e3a22" />
    <path d="M520 196 C532 164 566 150 600 158 C578 168 566 182 566 200 Z" fill="#5e3a22" />
    <path d="M668 228 C694 218 720 228 732 252 C712 248 696 254 688 266 Z" fill="#5e3a22" />
    <path d="M470 236 C520 220 580 224 626 246" stroke="#714729" stroke-width="9" stroke-linecap="round" fill="none" opacity=".8" />
    <path d="M590 312 C630 326 668 324 700 310" stroke="#714729" stroke-width="8" stroke-linecap="round" fill="none" opacity=".8" />
    <!-- Sobrancelhas -->
    <path id="sobrancelhaE" d="M436 430 Q470 412 506 424" stroke="#4f2c17" stroke-width="13" stroke-linecap="round" fill="none" />
    <path id="sobrancelhaD" d="M574 424 Q610 412 644 430" stroke="#4f2c17" stroke-width="13" stroke-linecap="round" fill="none" />
    <!-- Olhos -->
    <g id="olhos">
      <ellipse cx="472" cy="476" rx="16" ry="21" fill="#3b2516" />
      <ellipse cx="608" cy="476" rx="16" ry="21" fill="#3b2516" />
      <circle cx="478" cy="468" r="5" fill="#ffffff" opacity=".8" />
      <circle cx="614" cy="468" r="5" fill="#ffffff" opacity=".8" />
    </g>
    <!-- Nariz, bochechas, boca -->
    <path d="M528 526 Q540 538 552 526" stroke="#c07a46" stroke-width="7" stroke-linecap="round" fill="none" />
    <ellipse cx="436" cy="546" rx="30" ry="16" fill="#e2875f" opacity=".4" />
    <ellipse cx="644" cy="546" rx="30" ry="16" fill="#e2875f" opacity=".4" />
    <path id="boca" d="M488 568 Q540 608 592 568" stroke="#4f2c17" stroke-width="10" stroke-linecap="round" fill="none" />
  </g>

  <!-- Braço esquerdo do personagem (direita da tela), parado -->
  <g id="ombroD" filter="url(#sombra)">
    <path d="M750 700 Q713 668 676 700 Q646 810 666 932 Q713 952 760 932 Q780 810 750 700 Z" fill="#eaae3e" />
    <path d="M706 730 Q720 830 712 916" stroke="#d2952b" stroke-width="5" fill="none" opacity=".6" />
    <g id="cotoveloD">
      <path d="M758 900 Q713 884 668 900 Q650 1000 664 1088 Q713 1100 764 1088 Q778 1000 758 900 Z" fill="#e6a93a" />
      <rect x="660" y="1076" width="106" height="52" rx="22" fill="#d9a032" />
      <path d="M680 1124 Q676 1210 720 1214 Q760 1210 756 1124 Z" fill="#e6a46a" />
      <path d="M754 1136 Q780 1144 772 1174 Q764 1178 754 1166 Z" fill="#e6a46a" />
    </g>
  </g>

  <!-- Braço direito do personagem (esquerda da tela), o que acena -->
  <g id="ombroE" filter="url(#sombra)">
    <path d="M330 700 Q367 668 404 700 Q434 810 414 932 Q367 952 320 932 Q300 810 330 700 Z" fill="#eaae3e" />
    <path d="M374 730 Q360 830 368 916" stroke="#d2952b" stroke-width="5" fill="none" opacity=".6" />
    <g id="cotoveloE">
      <path d="M322 900 Q367 884 412 900 Q430 1000 416 1088 Q367 1100 316 1088 Q302 1000 322 900 Z" fill="#e6a93a" />
      <rect x="314" y="1076" width="106" height="52" rx="22" fill="#d9a032" />
      <!-- Lupa na mão: posta no antebraço de modo a coincidir com a do peito na pose de pegar -->
      <g id="lupaMao" transform="translate(511 1203.9) rotate(102.6)" opacity="0">
        <rect x="-13" y="58" width="26" height="96" rx="12" fill="#ea6113" />
        <circle r="66" fill="#8a8c86" />
        <circle r="51" fill="#d9e2dd" />
        <!-- Olho aumentado, aparece quando a lupa chega no olho -->
        <g id="olhoGrande" transform="rotate(-7.3)" opacity="0">
          <circle r="51" fill="#e6a46a" />
          <g id="pupilaGrande">
            <ellipse cx="0" cy="5" rx="26" ry="34" fill="#3b2516" />
            <circle cx="10" cy="-9" r="8" fill="#ffffff" opacity=".85" />
          </g>
          <path d="M-36 -36 Q0 -52 36 -38" stroke="#4f2c17" stroke-width="10" stroke-linecap="round" fill="none" />
        </g>
        <path d="M-28 -20 Q-14 -40 14 -36" stroke="#ffffff" stroke-width="8" stroke-linecap="round" fill="none" opacity=".6" />
        <circle class="ponto" r="1" fill="none" />
      </g>
      <g id="maoE">
        <path d="M324 1124 Q320 1210 360 1214 Q404 1210 400 1124 Z" fill="#e6a46a" />
        <path d="M326 1136 Q300 1144 308 1174 Q316 1178 326 1166 Z" fill="#e6a46a" />
      </g>
    </g>
  </g>
</g>`;

  // Pose parada
  const POSE = { ombroE: 9, cotoveloE: 0, maoE: 0, ombroD: -9, cotoveloD: -4 };

  // Duração de cada gesto, em segundos, do início até voltar à pose parada
  const DURACAO = { acenar: 2.9, lupa: 4.7, apontar: 2.9, pensar: 3.0, piscar: 0.14 };

  function desenhar(svg, opcoes = {}) {
    const escala = opcoes.escala ?? 1;
    const ns = "http://www.w3.org/2000/svg";
    const defs = document.createElementNS(ns, "defs");
    defs.innerHTML = DEFS;
    svg.insertBefore(defs, svg.firstChild);
    const g = document.createElementNS(ns, "g");
    g.setAttribute("id", "estudante");
    // A escala é feita em volta do ponto entre os pés, para o boneco continuar no chão
    if (escala !== 1) g.setAttribute("transform", `translate(540 1660) scale(${escala}) translate(-540 -1660)`);
    g.innerHTML = CHAO + BONECO;
    (opcoes.antesDe ? svg.insertBefore(g, opcoes.antesDe) : svg.appendChild(g));

    // Juntas (pivôs), em coordenadas do desenho
    gsap.set("#ombroE", { svgOrigin: "367 712", rotation: POSE.ombroE });
    gsap.set("#cotoveloE", { svgOrigin: "365 910" });
    gsap.set("#maoE", { svgOrigin: "362 1126" });
    gsap.set("#ombroD", { svgOrigin: "713 712", rotation: POSE.ombroD });
    gsap.set("#cotoveloD", { svgOrigin: "715 910", rotation: POSE.cotoveloD });
    gsap.set("#cabeca", { svgOrigin: "540 642", scale: 1.1 });
    gsap.set("#boneco", { svgOrigin: "540 1650" });
    gsap.set("#olhos", { svgOrigin: "540 462" });
    gsap.set("#pupilaGrande", { svgOrigin: "0 4" });

    // O cordão liga o pescoço à lupa que estiver visível (peito ou mão)
    function cordao() {
      const mao = document.querySelector("#lupaMao");
      const alvo = parseFloat(getComputedStyle(mao).opacity) > 0.5 ? mao : document.querySelector("#lupaPeito");
      const a = document.querySelector("#cordaoA");
      const m = a.parentNode.getCTM().inverse().multiply(alvo.querySelector(".ponto").getCTM());
      const x = m.e, y = m.f;
      a.setAttribute("d", `M506 700 Q${(506 + x) / 2 - 20} ${(700 + y) / 2 + 30} ${x} ${y}`);
      document.querySelector("#cordaoB").setAttribute("d", `M576 700 Q${(576 + x) / 2 + 20} ${(700 + y) / 2 + 30} ${x} ${y}`);
    }
    cordao();

    return {
      DURACAO,

      // Chame depois de montar os gestos: mantém o cordão da lupa preso a cada quadro
      ligar(tl) {
        tl.eventCallback("onUpdate", cordao);
        tl.seek(0);
        cordao();
      },

      // Respiração leve do começo até o segundo "ate"
      respirar(tl, ate) {
        const n = Math.max(1, Math.floor(ate / 0.6));
        tl.to("#boneco", { scaleY: 1.01, duration: 0.6, ease: "sine.inOut", yoyo: true, repeat: n - 1 + (n % 2) }, 0);
      },

      piscar(tl, t) {
        tl.to("#olhos", { scaleY: 0.1, duration: 0.07, yoyo: true, repeat: 1, ease: "none" }, t);
        return t + DURACAO.piscar;
      },

      // Levanta o braço e acena com o antebraço
      acenar(tl, t) {
        tl.to("#ombroE", { rotation: 112, duration: 0.55, ease: "back.out(1.3)" }, t);
        tl.to("#cotoveloE", { rotation: 62, duration: 0.55, ease: "back.out(1.3)" }, t + 0.07);
        tl.to("#cabeca", { rotation: -5, duration: 0.5, ease: "sine.inOut" }, t + 0.05);
        tl.to("#sobrancelhaE, #sobrancelhaD", { y: -10, duration: 0.3, ease: "power2.out" }, t + 0.1);
        tl.to("#cotoveloE", { rotation: 88, duration: 0.24, ease: "sine.inOut", yoyo: true, repeat: 5 }, t + 0.65);
        tl.to("#maoE", { rotation: 12, duration: 0.24, ease: "sine.inOut", yoyo: true, repeat: 5 }, t + 0.65);
        this.piscar(tl, t + 1.55);
        tl.to("#cotoveloE", { rotation: POSE.cotoveloE, duration: 0.5, ease: "power2.inOut" }, t + 2.15);
        tl.to("#ombroE", { rotation: POSE.ombroE, duration: 0.6, ease: "power2.inOut" }, t + 2.2);
        tl.to("#maoE", { rotation: 0, duration: 0.4, ease: "power2.inOut" }, t + 2.15);
        tl.to("#cabeca", { rotation: 0, duration: 0.5, ease: "sine.inOut" }, t + 2.25);
        tl.to("#sobrancelhaE, #sobrancelhaD", { y: 0, duration: 0.3, ease: "power2.out" }, t + 2.35);
        return t + DURACAO.acenar;
      },

      // Pega a lupa do peito, leva ao olho, olha de um lado para o outro e devolve
      lupa(tl, t) {
        tl.to("#ombroE", { rotation: 36.8, duration: 0.6, ease: "power2.inOut" }, t);
        tl.to("#cotoveloE", { rotation: -99.4, duration: 0.6, ease: "power2.inOut" }, t);
        tl.to("#cabeca", { rotation: 4, duration: 0.4, ease: "sine.inOut" }, t + 0.1);
        tl.set("#lupaPeito", { opacity: 0 }, t + 0.6);
        tl.set("#lupaMao", { opacity: 1 }, t + 0.6);
        tl.to("#ombroE", { rotation: 113.9, duration: 0.8, ease: "power2.inOut" }, t + 0.65);
        tl.to("#cotoveloE", { rotation: -209.2, duration: 0.8, ease: "power2.inOut" }, t + 0.65);
        tl.to("#cabeca", { rotation: 0, duration: 0.5, ease: "sine.inOut" }, t + 0.9);
        tl.to("#olhoGrande", { opacity: 1, duration: 0.15, ease: "none" }, t + 1.4);
        tl.to("#sobrancelhaD", { y: -16, duration: 0.25, ease: "back.out(2)" }, t + 1.45);
        tl.to("#pupilaGrande", { x: -8, duration: 0.35, ease: "sine.inOut", yoyo: true, repeat: 3 }, t + 1.65);
        tl.to("#cotoveloE", { rotation: -212, duration: 0.35, ease: "sine.inOut", yoyo: true, repeat: 3 }, t + 1.65);
        tl.to("#pupilaGrande", { scaleY: 0.1, duration: 0.07, yoyo: true, repeat: 1, ease: "none" }, t + 3.1);
        tl.to("#olhoGrande", { opacity: 0, duration: 0.12, ease: "none" }, t + 3.3);
        tl.to("#sobrancelhaD", { y: 0, duration: 0.3, ease: "power2.out" }, t + 3.3);
        tl.to("#ombroE", { rotation: 36.8, duration: 0.7, ease: "power2.inOut" }, t + 3.35);
        tl.to("#cotoveloE", { rotation: -99.4, duration: 0.7, ease: "power2.inOut" }, t + 3.35);
        tl.set("#lupaMao", { opacity: 0 }, t + 4.05);
        tl.set("#lupaPeito", { opacity: 1 }, t + 4.05);
        tl.to("#ombroE", { rotation: POSE.ombroE, duration: 0.6, ease: "power2.inOut" }, t + 4.1);
        tl.to("#cotoveloE", { rotation: POSE.cotoveloE, duration: 0.6, ease: "power2.inOut" }, t + 4.1);
        return t + DURACAO.lupa;
      },

      // Aponta para cima e para a direita da tela, onde costuma entrar um texto ou imagem
      apontar(tl, t) {
        tl.to("#ombroD", { rotation: -125, duration: 0.5, ease: "back.out(1.4)" }, t);
        tl.to("#cotoveloD", { rotation: -15, duration: 0.5, ease: "back.out(1.4)" }, t + 0.05);
        tl.to("#cabeca", { rotation: 5, duration: 0.45, ease: "sine.inOut" }, t + 0.05);
        tl.to("#olhos", { x: 10, y: -4, duration: 0.3, ease: "power2.out" }, t + 0.1);
        tl.to("#sobrancelhaE, #sobrancelhaD", { y: -8, duration: 0.3, ease: "power2.out" }, t + 0.1);
        tl.to("#cotoveloD", { rotation: -24, duration: 0.25, ease: "sine.inOut", yoyo: true, repeat: 3 }, t + 0.7);
        this.piscar(tl, t + 1.5);
        tl.to("#ombroD", { rotation: POSE.ombroD, duration: 0.6, ease: "power2.inOut" }, t + 2.25);
        tl.to("#cotoveloD", { rotation: POSE.cotoveloD, duration: 0.55, ease: "power2.inOut" }, t + 2.25);
        tl.to("#cabeca", { rotation: 0, duration: 0.5, ease: "sine.inOut" }, t + 2.3);
        tl.to("#olhos", { x: 0, y: 0, duration: 0.3, ease: "power2.inOut" }, t + 2.3);
        tl.to("#sobrancelhaE, #sobrancelhaD", { y: 0, duration: 0.3, ease: "power2.out" }, t + 2.35);
        return t + DURACAO.apontar;
      },

      // Mão no queixo, olhando para cima, batendo os dedos
      pensar(tl, t) {
        tl.to("#ombroE", { rotation: -3.9, duration: 0.6, ease: "power2.inOut" }, t);
        tl.to("#cotoveloE", { rotation: -148.8, duration: 0.6, ease: "power2.inOut" }, t);
        tl.to("#cabeca", { rotation: -6, duration: 0.5, ease: "sine.inOut" }, t + 0.1);
        tl.to("#olhos", { x: -6, y: -9, duration: 0.35, ease: "power2.out" }, t + 0.3);
        tl.to("#sobrancelhaD", { y: -14, duration: 0.3, ease: "power2.out" }, t + 0.35);
        tl.to("#maoE", { rotation: 10, duration: 0.2, ease: "sine.inOut", yoyo: true, repeat: 5 }, t + 0.8);
        tl.to("#olhos", { x: 6, duration: 0.4, ease: "sine.inOut", yoyo: true, repeat: 1 }, t + 1.2);
        tl.to("#ombroE", { rotation: POSE.ombroE, duration: 0.6, ease: "power2.inOut" }, t + 2.4);
        tl.to("#cotoveloE", { rotation: POSE.cotoveloE, duration: 0.6, ease: "power2.inOut" }, t + 2.4);
        tl.to("#cabeca", { rotation: 0, duration: 0.5, ease: "sine.inOut" }, t + 2.4);
        tl.to("#olhos", { x: 0, y: 0, duration: 0.3, ease: "power2.inOut" }, t + 2.45);
        tl.to("#sobrancelhaD", { y: 0, duration: 0.3, ease: "power2.out" }, t + 2.5);
        return t + DURACAO.pensar;
      },
    };
  }

  window.Estudante = { desenhar, DURACAO, GESTOS: ["acenar", "lupa", "apontar", "pensar"] };
})();
