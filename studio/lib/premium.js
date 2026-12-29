/* Ghostmode premium look layer (2026-12-29, Case Files flagship). ADDITIVE: the sets and rigs are unchanged, these sit on top.
   - GM.premiumDefs(p)          texture patterns, depth/rim/shadow filters, light gradients (put once inside the world <svg>)
   - GM.detailLiving(p, o)      detail pass over GM.setLivingRoom: wallpaper motif, wood grain, rug weave, sofa fabric, ambient occlusion,
                                haze, floor sheen, window light shafts, optional TV unit (o.tv) with screen states + light pool
   - GM.rimOn(tl,t,sel,p) / GM.rimOff                 cool rim light on a character (SVG filter, renders at full res)
   - GM.dofOn(tl,t,sel,p) / GM.dofOff                 depth of field: blur a background group during close-ups
   - GM.buildPremiumFX() + GM.drama(tl,t,o)            screen-space speed lines + colour pop for surprise close-ups
   - GM.fg(tl,t,which,on)                               out-of-focus foreground silhouettes (shoot "through" the room)
   - GM.flicker(tl,sel,t0,t1,seed,lo,hi)               deterministic TV/torch light flicker (dynamic light) */
(function () {
  const rgS = (id, c, a) => `<radialGradient id="${id}" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="${c}" stop-opacity="${a}"/><stop offset="1" stop-color="${c}" stop-opacity="0"/></radialGradient>`;

  GM.premiumDefs = function (p) {
    // wallpaper motif tile (vector, stays crisp at any zoom)
    const motif = `<path d="M60,22 C78,44 78,70 60,96 C42,70 42,44 60,22Z" fill="#fff" opacity=".16"/><path d="M60,40 C68,54 68,66 60,80 C52,66 52,54 60,40Z" fill="#2b1a5a" opacity=".12"/>
      <circle cx="60" cy="110" r="6" fill="#fff" opacity=".16"/><path d="M0,140 C20,128 40,128 60,140 C80,152 100,152 120,140" stroke="#fff" stroke-width="3" fill="none" opacity=".1"/>
      <circle cx="0" cy="0" r="5" fill="#fff" opacity=".12"/><circle cx="120" cy="0" r="5" fill="#fff" opacity=".12"/><circle cx="0" cy="160" r="5" fill="#fff" opacity=".12"/><circle cx="120" cy="160" r="5" fill="#fff" opacity=".12"/>`;
    let grain = ''; for (let i = 0; i < 5; i++) { const x = 10 + i * 19; grain += `<path d="M${x},0 C${x - 6},90 ${x + 7},190 ${x - 2},300 S${x + 5},380 ${x},400" stroke="#5a2a08" stroke-width="${i % 2 ? 2 : 3}" fill="none" opacity="${.18 + (i % 3) * .06}"/>`; }
    grain += `<ellipse cx="62" cy="230" rx="9" ry="20" fill="none" stroke="#5a2a08" stroke-width="3" opacity=".3"/><ellipse cx="62" cy="230" rx="3" ry="8" fill="#5a2a08" opacity=".3"/>`;
    return `<defs>
      <pattern id="${p}-paper" width="120" height="160" patternUnits="userSpaceOnUse">${motif}</pattern>
      <pattern id="${p}-grain" width="100" height="400" patternUnits="userSpaceOnUse" x="-40" y="1400">${grain}</pattern>
      <pattern id="${p}-weave" width="26" height="26" patternUnits="userSpaceOnUse"><path d="M0,6 H26 M0,19 H26" stroke="#0d3a6a" stroke-width="5" opacity=".22"/><path d="M6,0 V26 M19,0 V26" stroke="#fff" stroke-width="3" opacity=".12"/></pattern>
      <pattern id="${p}-fabric" width="22" height="22" patternUnits="userSpaceOnUse"><path d="M0,0 L22,22 M22,0 L0,22" stroke="#7a2a10" stroke-width="2" opacity=".16"/><circle cx="11" cy="11" r="2" fill="#fff" opacity=".14"/></pattern>
      <linearGradient id="${p}-aoV" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a0418" stop-opacity="0"/><stop offset="1" stop-color="#0a0418" stop-opacity=".55"/></linearGradient>
      <linearGradient id="${p}-aoTop" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a0418" stop-opacity=".55"/><stop offset="1" stop-color="#0a0418" stop-opacity="0"/></linearGradient>
      <linearGradient id="${p}-aoL" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#0a0418" stop-opacity=".5"/><stop offset="1" stop-color="#0a0418" stop-opacity="0"/></linearGradient>
      <linearGradient id="${p}-floorD" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a0a2a" stop-opacity=".05"/><stop offset="1" stop-color="#1a0a2a" stop-opacity=".6"/></linearGradient>
      <linearGradient id="${p}-haze" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6a5aff" stop-opacity=".22"/><stop offset="1" stop-color="#ff7ad8" stop-opacity=".08"/></linearGradient>
      <linearGradient id="${p}-ray" x1="0" y1="0" x2=".35" y2="1"><stop offset="0" stop-color="#fff4c8" stop-opacity=".75"/><stop offset="1" stop-color="#ffd27a" stop-opacity="0"/></linearGradient>
      <linearGradient id="${p}-scrOff" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2a3050"/><stop offset=".5" stop-color="#0c0f1e"/><stop offset="1" stop-color="#05060c"/></linearGradient>
      ${rgS(p + '-tvPool', '#7ff0ff', .85)}${rgS(p + '-sheen', '#fff6d6', .5)}${rgS(p + '-warmPool', '#ffb04a', .8)}
      <filter id="${p}-dof" x="-2%" y="-2%" width="104%" height="104%"><feGaussianBlur stdDeviation="3.5"/></filter>
      <filter id="${p}-fgBlur" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="9"/></filter>
      <filter id="${p}-shBlur" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="22"/></filter>
      <filter id="${p}-rim" x="-10%" y="-10%" width="120%" height="120%" color-interpolation-filters="sRGB">
        <feOffset in="SourceAlpha" dx="10" dy="4" result="o"/><feComposite in="SourceAlpha" in2="o" operator="out" result="band"/>
        <feFlood flood-color="#8ff4ff"/><feComposite in2="band" operator="in" result="c"/><feGaussianBlur in="c" stdDeviation="2.5" result="cb"/>
        <feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="cb"/></feMerge></filter>
      <filter id="${p}-rimW" x="-10%" y="-10%" width="120%" height="120%" color-interpolation-filters="sRGB">
        <feOffset in="SourceAlpha" dx="-10" dy="4" result="o"/><feComposite in="SourceAlpha" in2="o" operator="out" result="band"/>
        <feFlood flood-color="#ffd890"/><feComposite in2="band" operator="in" result="c"/><feGaussianBlur in="c" stdDeviation="2.5" result="cb"/>
        <feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="cb"/></feMerge></filter>
    </defs>`;
  };

  /* detail pass for GM.setLivingRoom (same world coords: wall 0-1330, baseboard 1330-1406, floor 1400-1920,
     window 620-1080 x 300-820, bookshelf 80-410, sofa 1230-2170 x 960-1400, lamp x 520, rug ellipse (1150,1520)) */
  GM.detailLiving = function (p, o) {
    o = o || {};
    const tv = o.tv ? `
    <g id="${p}-tvUnit">
      <ellipse cx="860" cy="1404" rx="250" ry="20" fill="#000" opacity=".35"/>
      <rect x="650" y="1250" width="420" height="150" rx="14" fill="#6a3a8a" stroke="#2b1240" stroke-width="7"/>
      <rect x="670" y="1272" width="180" height="108" rx="8" fill="#5a2a7a" stroke="#2b1240" stroke-width="5"/><rect x="870" y="1272" width="180" height="108" rx="8" fill="#5a2a7a" stroke="#2b1240" stroke-width="5"/>
      <circle cx="830" cy="1326" r="7" fill="#ffd23f"/><circle cx="890" cy="1326" r="7" fill="#ffd23f"/>
      <rect x="830" y="1226" width="60" height="28" fill="#2b2240"/>
      <rect x="682" y="990" width="356" height="244" rx="18" fill="#1a1d2e" stroke="#07080f" stroke-width="8"/>
      <g id="${p}-tvScr">
        <rect x="700" y="1006" width="320" height="200" rx="8" fill="url(#${p}-scrOff)"/>
        <g id="${p}-tvOn" opacity="0"><rect x="700" y="1006" width="320" height="200" rx="8" fill="#3fd0ff"/>
          <circle cx="800" cy="1080" r="34" fill="#ffd23f"/><path d="M700,1206 L760,1140 L820,1176 L900,1110 L1020,1206Z" fill="#7ad04a"/><path d="M700,1206 L780,1160 L860,1206Z" fill="#3fa84a"/>
          <g id="${p}-tvToon"><rect x="910" y="1060" width="60" height="80" rx="20" fill="#ff5a8a" stroke="#7a1a3a" stroke-width="5"/><circle cx="930" cy="1088" r="6" fill="#141a36"/><circle cx="952" cy="1088" r="6" fill="#141a36"/></g></g>
        <g id="${p}-tvOn2" opacity="0"><rect x="700" y="1006" width="320" height="200" rx="8" fill="#ff7a3a"/><path d="M700,1006 H1020 V1060 H700Z" fill="#ffd23f"/><text x="860" y="1150" text-anchor="middle" font-family="GMDisplay" font-size="70" fill="#fff" stroke="#7a2a00" stroke-width="5" paint-order="stroke">GOAL!</text></g>
        <g id="${p}-tvStatic" opacity="0">${Array.from({ length: 20 }, (_, i) => `<rect x="700" y="${1006 + i * 10}" width="320" height="10" fill="${['#cfd6ff', '#6a7090', '#eef0ff', '#30364c'][(i * 7) % 4]}"/>`).join('')}</g>
        <g id="${p}-tvGhost" opacity="0"><rect x="700" y="1006" width="320" height="200" rx="8" fill="#0a0c22"/>
          <path d="M760,1220 C748,1120 790,1030 860,1030 C930,1030 972,1120 960,1220Z" fill="#eaf6ff"/>
          <ellipse cx="830" cy="1090" rx="16" ry="22" fill="#141a36"/><ellipse cx="890" cy="1090" rx="16" ry="22" fill="#141a36"/><circle cx="826" cy="1082" r="5" fill="#fff"/><circle cx="886" cy="1082" r="5" fill="#fff"/>
          <path d="M826,1066 L806,1056 M894,1066 L914,1056" stroke="#29406a" stroke-width="8" stroke-linecap="round"/><ellipse cx="860" cy="1140" rx="20" ry="26" fill="#141a36"/>
          <text x="860" y="1200" text-anchor="middle" font-family="GMDisplay" font-size="40" fill="#ff3d5a" stroke="#0a0c22" stroke-width="6" paint-order="stroke">BEDTIME.</text></g>
        <path d="M712,1016 L800,1016 L730,1110 Z" fill="#fff" opacity=".1"/>
        <g id="${p}-tvScan" opacity=".0"><rect x="700" y="1006" width="320" height="200" fill="url(#${p}-scan)"/></g>
      </g>
      <circle id="${p}-tvLed" cx="1012" cy="1222" r="5" fill="#ff2d3a"/>
    </g>
    <ellipse id="${p}-tvPool" cx="900" cy="1150" rx="760" ry="560" fill="url(#${p}-tvPool)" opacity="0" style="mix-blend-mode:screen"/>` : '';
    return `
    <!-- wall: motif, haze, top + corner occlusion, contact shadows -->
    <rect width="2200" height="1330" fill="url(#${p}-paper)"/>
    <rect width="2200" height="1330" fill="url(#${p}-haze)" style="mix-blend-mode:screen"/>
    <rect width="2200" height="360" fill="url(#${p}-aoTop)"/>
    <rect y="1240" width="2200" height="92" fill="url(#${p}-aoV)"/>
    <rect x="410" y="520" width="60" height="880" fill="url(#${p}-aoL)"/>
    <ellipse cx="1700" cy="975" rx="470" ry="40" fill="#0a0418" opacity=".28" filter="url(#${p}-shBlur)"/>
    <path d="M620,820 H1080 V846 H620Z" fill="#f4e6ff" stroke="#5a3aa8" stroke-width="5"/>
    <!-- floor: grain, depth falloff, sheen -->
    <rect y="1400" width="2200" height="520" fill="url(#${p}-grain)"/>
    <rect y="1400" width="2200" height="520" fill="url(#${p}-floorD)"/>
    <ellipse id="${p}-sheen" cx="900" cy="1640" rx="520" ry="70" fill="url(#${p}-sheen)" opacity=".55" style="mix-blend-mode:screen"/>
    <!-- rug weave + sofa fabric -->
    <clipPath id="${p}-rugC"><ellipse cx="1150" cy="1520" rx="760" ry="120"/></clipPath>
    <rect x="390" y="1400" width="1520" height="240" fill="url(#${p}-weave)" clip-path="url(#${p}-rugC)"/>
    <clipPath id="${p}-sofaC"><rect x="1250" y="1150" width="900" height="200" rx="40"/><path d="M1290,1060 Q1290,960 1390,960 L2010,960 Q2110,960 2110,1060 L2110,1240 L1290,1240Z"/></clipPath>
    <rect x="1230" y="950" width="960" height="420" fill="url(#${p}-fabric)" clip-path="url(#${p}-sofaC)"/>
    <path d="M1300,1000 Q1320,972 1390,970 L2000,970" stroke="#ffd0b0" stroke-width="10" fill="none" opacity=".55" stroke-linecap="round"/>
    ${tv}
    <!-- window light shafts (day) -->
    <g id="${p}-rays" opacity="${o.rays === undefined ? 0 : o.rays}" style="mix-blend-mode:screen">
      <path d="M640,320 L1070,320 L1500,1700 L900,1700Z" fill="url(#${p}-ray)"/><path d="M700,330 L820,330 L1080,1700 L930,1700Z" fill="url(#${p}-ray)" opacity=".7"/>
      <ellipse cx="1180" cy="1660" rx="380" ry="60" fill="url(#${p}-warmPool)" opacity=".7"/></g>`;
  };
  GM.scanDefs = (p) => `<defs><pattern id="${p}-scan" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="3" fill="#000" opacity=".25"/></pattern></defs>`;

  // character rim light (cool from the right by default, warm from the left with warm=1)
  GM.rimOn = (tl, t, sel, p, warm) => tl.set(sel, { attr: { filter: `url(#${p}-${warm ? 'rimW' : 'rim'})` } }, t);
  GM.rimOff = (tl, t, sel) => tl.set(sel, { attr: { filter: 'none' } }, t);
  // depth of field: blur a background group (put characters outside it)
  GM.dofOn = (tl, t, sel, p) => tl.set(sel, { attr: { filter: `url(#${p}-dof)` } }, t);
  GM.dofOff = (tl, t, sel) => tl.set(sel, { attr: { filter: 'none' } }, t);

  // deterministic flicker of a light (opacity between lo and hi), e.g. a TV pool
  GM.flicker = function (tl, sel, t0, t1, seed, lo, hi) {
    const r = GM.rng(seed || 3); let t = t0;
    while (t < t1) { const d = .07 + r() * .18; tl.to(sel, { opacity: lo + (hi - lo) * r(), duration: .05, ease: 'none' }, t); t += d; }
  };

  /* screen-space FX: speed lines + colour pop for surprise close-ups, out-of-focus foreground silhouettes */
  GM.buildPremiumFX = function () {
    let lines = ''; const r = GM.rng(77);
    for (let i = 0; i < 64; i++) {
      const a = (i / 64) * Math.PI * 2 + r() * .05, w = .012 + r() * .02, R0 = 640 + r() * 260, R1 = 1500;
      const pt = (rr, aa) => `${(540 + Math.cos(aa) * rr).toFixed(0)},${(860 + Math.sin(aa) * rr * 1.25).toFixed(0)}`;
      lines += `<polygon points="${pt(R0, a)} ${pt(R1, a - w)} ${pt(R1, a + w)}" fill="#fff" opacity="${(.55 + r() * .45).toFixed(2)}"/>`;
    }
    const leaf = (x, y, rot, s, c) => `<path transform="translate(${x} ${y}) rotate(${rot}) scale(${s})" d="M0,0 C60,-80 160,-90 260,-40 C170,-10 80,20 0,0Z" fill="${c}"/>`;
    GM.$('#fxlayer').insertAdjacentHTML('afterbegin', `
      <svg class="fx" id="fgPlant" viewBox="0 0 1080 1920" style="opacity:0"><g filter="url(#pfx-fg)">${leaf(-60, 1700, -40, 2.2, '#0c2a18')}${leaf(-80, 1500, -10, 1.8, '#123a22')}${leaf(-40, 1900, -70, 2.4, '#0a2214')}${leaf(-100, 1280, 10, 1.4, '#0c2a18')}</g>
        <defs><filter id="pfx-fg" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="14"/></filter></defs></svg>
      <svg class="fx" id="fgShelf" viewBox="0 0 1080 1920" style="opacity:0"><g filter="url(#pfx-fg2)"><rect x="930" y="-40" width="220" height="2000" fill="#3a1a08"/>${[0, 1, 2, 3, 4, 5].map((i) => `<rect x="905" y="${120 + i * 300}" width="60" height="240" rx="10" fill="${['#ff5a6e', '#3fb6ff', '#ffd23f', '#7ad04a', '#b06cff', '#ff9a3c'][i]}"/>`).join('')}</g>
        <defs><filter id="pfx-fg2" x="-30%" y="-10%" width="160%" height="120%"><feGaussianBlur stdDeviation="12"/></filter></defs></svg>
      <svg class="fx" id="fgSofa" viewBox="0 0 1080 1920" style="opacity:0"><g filter="url(#pfx-fg3)"><path d="M-100,2000 L-100,1640 Q300,1560 700,1600 Q1000,1630 1200,1560 L1200,2000Z" fill="#7a2a10"/><path d="M-100,1660 Q300,1580 700,1620 Q1000,1650 1200,1580" stroke="#ff9a6a" stroke-width="30" fill="none"/></g>
        <defs><filter id="pfx-fg3" x="-10%" y="-30%" width="120%" height="160%"><feGaussianBlur stdDeviation="14"/></filter></defs></svg>`);
    GM.$('#fxlayer').insertAdjacentHTML('beforeend', `<svg class="fx" id="speed" viewBox="0 0 1080 1920" style="opacity:0">${lines}</svg><div class="fx" id="pop"></div>`);
  };
  // surprise close-up accent: speed lines burst + colour pop (pair it with a camera snap)
  GM.drama = function (tl, t, o) {
    o = o || {}; const d = o.dur || .45;
    tl.set('#speed', { opacity: 1, scale: 1.15, rotation: 0, transformOrigin: '50% 45%' }, t);
    tl.to('#speed', { opacity: 0, scale: 1, rotation: o.spin || 4, duration: d, ease: 'power2.out' }, t + .001);
    tl.set('#pop', { opacity: o.pop === undefined ? .55 : o.pop, background: o.color || '#ff2d6a' }, t);
    tl.to('#pop', { opacity: 0, duration: d * .8, ease: 'power2.out' }, t + .001);
  };
  // foreground silhouette on/off ('fgPlant' | 'fgShelf' | 'fgSofa'), optional drift (px) over dur for parallax
  GM.fg = function (tl, t, id, on, drift, dur) {
    tl.set('#' + id, { opacity: on ? 1 : 0, x: 0 }, t);
    if (on && drift) tl.to('#' + id, { x: drift, duration: dur, ease: 'sine.inOut' }, t + .001);
  };
})();
