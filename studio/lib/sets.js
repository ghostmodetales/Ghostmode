/* Ghostmode studio sets v1: reusable detailed environments with interactive parts, lighting presets, camera presets.
   World units = screen px at camera zoom 1. Interactive parts have ids "<p>-<part>" and are top-level children of the
   set group (untransformed parents), so svgOrigin is safe on them. */
(function () {
  const GM = window.GM;
  const rg = (id, c, a, b) => `<radialGradient id="${id}" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="${c}" stop-opacity="${a}"/><stop offset="1" stop-color="${c}" stop-opacity="${b || 0}"/></radialGradient>`;
  GM.rgrad = rg;

  /* ====================================================================== KITCHEN (W 2200 x H 1920, floor line y 1400)
     parts: fdoor (fridge door, hinge x 150), fglow, cake, cakeSlice, candles, flames, toaster, toastA, toastB, lever,
     jar, jarLid, cookies, cabA..C (upper cabinet doors), lamp (swing, pivot 1180 0), clockH, clockM, switch, plate,
     window sky (sky), steam. Floor y = 1400 (characters stand there). */
  GM.setKitchen = function (p, o) {
    o = o || {}; const r = GM.rng(o.seed || 7);
    let tiles = '';
    for (let j = 0; j < 9; j++) for (let i = -2; i < 16; i++) {
      const y0 = 1400 + j * (40 + j * 14), y1 = y0 + 40 + j * 14 + 7, sx = (yy) => (x) => 1100 + (x - 1100) * (1 + (yy - 1400) / 520);
      const a = sx(y0), b = sx(y1), x0 = i * 150, x1 = x0 + 150;
      tiles += `<path d="M${a(x0).toFixed(0)},${y0} L${a(x1).toFixed(0)},${y0} L${b(x1).toFixed(0)},${y1} L${b(x0).toFixed(0)},${y1}Z" fill="${(i + j) % 2 ? '#f1d9b0' : '#d8b98e'}" stroke="#b48f66" stroke-width="2"/>`;
    }
    let paper = ''; for (let x = 0; x < 2200; x += 70) paper += `<rect x="${x}" y="0" width="32" height="1400" fill="#fff" opacity=".07"/>`;
    for (let x = 35; x < 2200; x += 140) for (let y = 60; y < 1000; y += 140) paper += `<circle cx="${x}" cy="${y}" r="6" fill="#fff" opacity=".12"/>`;
    let city = ''; for (let i = 0; i < 9; i++) { const h = 90 + r() * 160, x = 1460 + i * 52; city += `<rect x="${x}" y="${720 - h}" width="46" height="${h}" fill="#2a2350"/>`; for (let k = 0; k < 6; k++) if (r() > .45) city += `<rect class="win" x="${x + 8 + (k % 2) * 18}" y="${720 - h + 14 + Math.floor(k / 2) * 30}" width="10" height="14" fill="#ffd77a"/>`; }
    const mag = (x, y, c, s, id) => `<g id="${p}-mag${id}"><g transform="translate(${x},${y}) rotate(${s})"><rect x="-26" y="-20" width="52" height="40" rx="8" fill="${c}" stroke="#2b2240" stroke-width="4"/></g></g>`;
    return `
    <defs>
      <linearGradient id="${p}-wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${o.wall || '#7fd0c8'}"/><stop offset="1" stop-color="${o.wall2 || '#4fb0a8'}"/></linearGradient>
      <linearGradient id="${p}-steel" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#e9f1f8"/><stop offset=".55" stop-color="#ffffff"/><stop offset="1" stop-color="#b9c8d8"/></linearGradient>
      <linearGradient id="${p}-wood" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffb86b"/><stop offset="1" stop-color="#e08b3c"/></linearGradient>
      <linearGradient id="${p}-top" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#d6dbe6"/></linearGradient>
      <linearGradient id="${p}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${o.sky ? o.sky[0] : '#7fc8ff'}"/><stop offset="1" stop-color="${o.sky ? o.sky[1] : '#d9f1ff'}"/></linearGradient>
      ${rg(p + '-fg', '#d8fbff', .95)}${rg(p + '-warm', '#ffcf7a', .8)}${rg(p + '-flame', '#ffb13b', 1)}
      <radialGradient id="${p}-sh" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#000" stop-opacity=".45"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
    </defs>
    <rect width="2200" height="1410" fill="url(#${p}-wall)"/>${paper}
    <rect y="1340" width="2200" height="70" fill="#e9fffb" stroke="#3a8a84" stroke-width="5"/>
    ${tiles}
    <!-- window -->
    <rect x="1430" y="420" width="520" height="330" rx="16" fill="url(#${p}-sky)" stroke="#fff" stroke-width="22"/>
    <g id="${p}-sky">${city}<circle id="${p}-moon" cx="1860" cy="500" r="40" fill="#fff6d6" opacity="${o.night ? 1 : 0}"/><circle id="${p}-sun" cx="1520" cy="500" r="46" fill="#fff2a8" opacity="${o.night ? 0 : 1}"/></g>
    <path d="M1690,420 V750 M1430,585 H1950" stroke="#fff" stroke-width="16"/>
    <path d="M1400,390 Q1440,580 1420,800 L1490,800 Q1470,580 1500,390Z" fill="#ff7a8a"/><path d="M1980,390 Q1960,580 1980,800 L1910,800 Q1930,580 1880,390Z" fill="#ff7a8a"/>
    <rect x="1380" y="372" width="620" height="30" rx="12" fill="#c2405a"/>
    <!-- frames + clock + switch -->
    <g transform="translate(1100,300) rotate(3)"><rect x="-70" y="-90" width="140" height="180" rx="8" fill="#fff" stroke="#2b2240" stroke-width="6"/><path d="M-40,40 C-40,-40 40,-40 40,40" fill="#bfe6ff" stroke="#29406a" stroke-width="5"/><circle cx="-14" cy="0" r="7" fill="#141a36"/><circle cx="14" cy="0" r="7" fill="#141a36"/></g>
    <g transform="translate(820,250)"><circle r="78" fill="#fff" stroke="#2b2240" stroke-width="10"/><circle r="6" fill="#2b2240"/>
      ${[...Array(12)].map((_, i) => `<rect x="-3" y="-66" width="6" height="14" fill="#2b2240" transform="rotate(${i * 30})"/>`).join('')}
      <path id="${p}-clockH" d="M0,0 L0,-40" stroke="#2b2240" stroke-width="10" stroke-linecap="round"/><path id="${p}-clockM" d="M0,0 L0,-58" stroke="#ff3d5a" stroke-width="6" stroke-linecap="round"/></g>
    <g id="${p}-switch"><rect x="1310" y="760" width="56" height="86" rx="10" fill="#fff" stroke="#2b2240" stroke-width="5"/><rect id="${p}-switchK" x="1328" y="778" width="20" height="26" rx="5" fill="#cfd6e6" stroke="#2b2240" stroke-width="4"/></g>
    <!-- upper cabinets -->
    <rect x="470" y="420" width="760" height="250" rx="10" fill="url(#${p}-wood)" stroke="#8a4a1c" stroke-width="7"/>
    ${['A', 'B', 'C'].map((k, i) => `<g id="${p}-cab${k}"><rect x="${484 + i * 248}" y="434" width="234" height="222" rx="10" fill="#ffc785" stroke="#8a4a1c" stroke-width="5"/><rect x="${506 + i * 248}" y="456" width="190" height="178" rx="8" fill="none" stroke="#e0964c" stroke-width="5"/><circle cx="${i % 2 ? 498 + i * 248 + 20 : 498 + i * 248 + 200}" cy="600" r="10" fill="#fff" stroke="#8a4a1c" stroke-width="4"/></g>`).join('')}
    <!-- counter -->
    <rect x="470" y="1040" width="800" height="360" fill="url(#${p}-wood)" stroke="#8a4a1c" stroke-width="7"/>
    ${[0, 1, 2].map((i) => `<rect x="${488 + i * 262}" y="1100" width="246" height="282" rx="10" fill="#ffc785" stroke="#8a4a1c" stroke-width="5"/><rect x="${588 + i * 262}" y="1130" width="46" height="12" rx="6" fill="#fff" stroke="#8a4a1c" stroke-width="3"/>`).join('')}
    <rect x="450" y="1010" width="840" height="44" rx="12" fill="url(#${p}-top)" stroke="#5a6a8a" stroke-width="6"/>
    <rect x="1040" y="350" width="28" height="660" fill="#9fb6c8" opacity=".0"/>
    <!-- kettle + steam -->
    <g transform="translate(560,935)"><path d="M-55,75 C-60,20 -40,-20 0,-20 C40,-20 60,20 55,75Z" fill="#ff5a6e" stroke="#7a1a2a" stroke-width="6"/><path d="M50,10 Q100,0 96,-30" stroke="#7a1a2a" stroke-width="14" fill="none" stroke-linecap="round"/><rect x="-20" y="-38" width="40" height="20" rx="8" fill="#2b2240"/></g>
    <g id="${p}-steam" opacity=".7"><path d="M650,890 q-14,-30 6,-56 q20,-26 4,-58" stroke="#fff" stroke-width="12" fill="none" stroke-linecap="round" opacity=".6"/></g>
    <!-- fruit bowl -->
    <g transform="translate(760,980)"><circle cx="-30" cy="-26" r="26" fill="#ff8a1e" stroke="#7a3a00" stroke-width="4"/><circle cx="16" cy="-30" r="24" fill="#7ad04a" stroke="#2a5a12" stroke-width="4"/><circle cx="-4" cy="-52" r="22" fill="#ff3d5a" stroke="#7a1a2a" stroke-width="4"/><path d="M-70,-14 Q0,46 70,-14Z" fill="#3fb6ff" stroke="#1a4a7a" stroke-width="6"/></g>
    <!-- cookie jar -->
    <g id="${p}-jar"><path d="M1140,1012 L1136,900 Q1140,870 1170,866 L1230,866 Q1260,870 1264,900 L1260,1012Z" fill="#cfefff" stroke="#29406a" stroke-width="6" opacity=".95"/>
      <g id="${p}-cookies">${[0, 1, 2, 3].map((i) => `<circle cx="${1166 + (i % 2) * 52 + (i > 1 ? 18 : 0)}" cy="${980 - Math.floor(i / 2) * 44}" r="24" fill="#c9843e" stroke="#6a3a10" stroke-width="4"/><circle cx="${1160 + (i % 2) * 52 + (i > 1 ? 18 : 0)}" cy="${975 - Math.floor(i / 2) * 44}" r="4" fill="#3a1a06"/>`).join('')}</g>
      <rect x="1150" y="930" width="100" height="34" rx="6" fill="#fff" stroke="#29406a" stroke-width="3"/><text x="1200" y="955" text-anchor="middle" font-family="GMDisplay" font-size="24" fill="#29406a">COOKIES</text></g>
    <g id="${p}-jarLid"><rect x="1150" y="842" width="100" height="28" rx="10" fill="#ff5a8a" stroke="#29406a" stroke-width="5"/><circle cx="1200" cy="836" r="12" fill="#ff5a8a" stroke="#29406a" stroke-width="5"/></g>
    <!-- toaster -->
    <g id="${p}-toastA"><rect x="928" y="900" width="62" height="78" rx="14" fill="#f2c27a" stroke="#8a5a20" stroke-width="5"/><rect x="936" y="908" width="46" height="60" rx="10" fill="#ffe3a8"/></g>
    <g id="${p}-toastB"><rect x="1000" y="900" width="62" height="78" rx="14" fill="#f2c27a" stroke="#8a5a20" stroke-width="5"/><rect x="1008" y="908" width="46" height="60" rx="10" fill="#ffe3a8"/></g>
    <g id="${p}-toaster"><rect x="900" y="930" width="190" height="84" rx="26" fill="url(#${p}-steel)" stroke="#4a5a72" stroke-width="6"/><path d="M928,936 L990,936 M1000,936 L1062,936" stroke="#2b2240" stroke-width="10" stroke-linecap="round"/>
      <rect x="922" y="962" width="146" height="10" rx="5" fill="#fff" opacity=".7"/></g>
    <g id="${p}-lever"><rect x="1088" y="944" width="30" height="16" rx="6" fill="#2b2240"/></g>
    <!-- fridge -->
    <rect x="140" y="540" width="330" height="860" rx="30" fill="#bfd8ec" stroke="#4a5a72" stroke-width="7"/>
    <g id="${p}-inside"><rect x="160" y="760" width="290" height="620" rx="14" fill="#eafcff"/><ellipse id="${p}-fglow" cx="305" cy="1000" rx="260" ry="360" fill="url(#${p}-fg)" opacity=".9"/>
      ${[900, 1060, 1220].map((y) => `<rect x="168" y="${y}" width="274" height="10" rx="5" fill="#bfe6f2" stroke="#7aa6c0" stroke-width="3"/>`).join('')}
      <rect x="190" y="826" width="54" height="74" rx="8" fill="#fff" stroke="#29406a" stroke-width="4"/><rect x="190" y="826" width="54" height="22" fill="#3fb6ff"/>
      <rect x="360" y="990" width="64" height="70" rx="10" fill="#7ad04a" stroke="#2a5a12" stroke-width="4"/><circle cx="230" cy="1190" r="28" fill="#ff8a1e" stroke="#7a3a00" stroke-width="4"/></g>
    <rect x="148" y="548" width="314" height="200" rx="24" fill="url(#${p}-steel)" stroke="#4a5a72" stroke-width="6"/><rect x="420" y="600" width="16" height="100" rx="8" fill="#8fa6be"/>
    <g id="${p}-fdoor"><rect x="148" y="756" width="314" height="636" rx="24" fill="url(#${p}-steel)" stroke="#4a5a72" stroke-width="6"/><rect x="420" y="800" width="16" height="170" rx="8" fill="#8fa6be"/>
      ${mag(230, 860, '#ff3d5a', -8, 1)}${mag(320, 900, '#ffd23f', 6, 2)}${mag(250, 960, '#3fe0ff', 4, 3)}
      <rect x="196" y="1010" width="150" height="110" rx="6" fill="#fff" stroke="#2b2240" stroke-width="4" transform="rotate(-4 270 1065)"/><path d="M215,1040 h100 M215,1062 h80 M215,1084 h110" stroke="#29406a" stroke-width="6" stroke-linecap="round" transform="rotate(-4 270 1065)"/></g>
    <!-- table + chairs + plant (right) -->
    <ellipse cx="1650" cy="1420" rx="300" ry="40" fill="url(#${p}-sh)"/>
    <rect x="1440" y="1150" width="420" height="34" rx="12" fill="#ff9a3c" stroke="#8a4a1c" stroke-width="6"/><rect x="1470" y="1180" width="26" height="230" fill="#e07a2c" stroke="#8a4a1c" stroke-width="5"/><rect x="1806" y="1180" width="26" height="230" fill="#e07a2c" stroke="#8a4a1c" stroke-width="5"/>
    <g id="${p}-plate"><ellipse cx="1560" cy="1146" rx="70" ry="14" fill="#fff" stroke="#5a6a8a" stroke-width="4"/></g>
    <g id="${p}-cake" opacity="${o.cake ? 1 : 0}"><path d="M1660,1146 L1660,1060 Q1730,1040 1800,1060 L1800,1146Z" fill="#ffb3d1" stroke="#8a2a5a" stroke-width="6"/><path d="M1660,1080 Q1680,1100 1700,1080 Q1720,1100 1740,1080 Q1760,1100 1780,1080 Q1790,1094 1800,1080" fill="none" stroke="#fff" stroke-width="10" stroke-linecap="round"/>
      <ellipse cx="1730" cy="1060" rx="70" ry="16" fill="#fff0f6" stroke="#8a2a5a" stroke-width="5"/>
      <g id="${p}-candles">${[1705, 1730, 1755].map((x) => `<rect x="${x - 5}" y="1010" width="10" height="44" rx="4" fill="#3fe0ff" stroke="#1a4a7a" stroke-width="3"/>`).join('')}</g>
      <g id="${p}-flames" opacity="0">${[1705, 1730, 1755].map((x) => `<ellipse cx="${x}" cy="1000" rx="30" ry="30" fill="url(#${p}-flame)" opacity=".6"/><path d="M${x},980 q10,14 0,22 q-10,-8 0,-22Z" fill="#ffd23f" stroke="#ff7a1e" stroke-width="2"/>`).join('')}</g></g>
    <g transform="translate(2010,1300)"><path d="M-60,100 L-46,0 L46,0 L60,100Z" fill="#ff7a5a" stroke="#7a2a1a" stroke-width="6"/>${[-60, -30, 0, 30, 60].map((a) => `<path d="M0,0 Q${a * 1.4},-90 ${a * 2},-200" stroke="#2fa85a" stroke-width="22" fill="none" stroke-linecap="round"/>`).join('')}</g>
    <!-- hanging lamp -->
    <g id="${p}-lamp"><path d="M1180,0 V260" stroke="#2b2240" stroke-width="6"/><path d="M1100,330 Q1180,230 1260,330Z" fill="#ffd23f" stroke="#8a6a10" stroke-width="6"/><ellipse cx="1180" cy="334" rx="30" ry="12" fill="#fff6c8"/>
      <path id="${p}-cone" d="M1110,334 L1250,334 L1520,1400 L840,1400Z" fill="url(#${p}-warm)" opacity="${o.lampOn === false ? 0 : .35}" style="mix-blend-mode:screen"/></g>`;
  };

  /* ====================================================================== LIVING ROOM (W 2200 x H 1920, floor y 1400)
     parts: lamp (floor lamp, pivot at its base 520 1400: bend it with rotation + svgOrigin), lampGlow, rug, sofa, cushionA/B,
     sock, remote, frameA/B, shelfBooks, plant, curtainL/R, tv, tvGlow, clockH/M. */
  GM.setLivingRoom = function (p, o) {
    o = o || {};
    let boards = ''; for (let i = 0; i < 22; i++) boards += `<rect x="${i * 100 - 40}" y="1400" width="100" height="520" fill="${i % 2 ? '#b4743e' : '#a5682f'}"/><path d="M${i * 100 - 40},1400 V1920" stroke="#7a4a1c" stroke-width="4"/>`;
    for (let j = 0; j < 6; j++) boards += `<path d="M0,${1460 + j * 80 + j * j * 6} H2200" stroke="#8a5424" stroke-width="3" opacity=".6"/>`;
    let paper = ''; for (let x = 0; x < 2200; x += 120) paper += `<path d="M${x},0 V1400" stroke="#fff" stroke-width="40" opacity=".05"/>`;
    for (let x = 60; x < 2200; x += 120) for (let y = 80; y < 1300; y += 160) paper += `<path d="M${x},${y} l10,16 l-10,16 l-10,-16Z" fill="#fff" opacity=".1"/>`;
    const book = (x, h, c, w) => `<rect x="${x}" y="${0 - h}" width="${w || 34}" height="${h}" rx="4" fill="${c}" stroke="#2b2240" stroke-width="4"/>`;
    const books = (y, xs) => `<g transform="translate(0 ${y})">${xs.map(([x, h, c, w]) => book(x, h, c, w)).join('')}</g>`;
    return `
    <defs>
      <linearGradient id="${p}-wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${o.wall || '#b08cff'}"/><stop offset="1" stop-color="${o.wall2 || '#8a66e0'}"/></linearGradient>
      <linearGradient id="${p}-sofa" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff8a5a"/><stop offset="1" stop-color="#e0603a"/></linearGradient>
      <linearGradient id="${p}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7fd0ff"/><stop offset="1" stop-color="#fff0c8"/></linearGradient>
      ${rg(p + '-glow', '#fff0a8', .9)}${rg(p + '-tvg', '#7ff6ff', .7)}
      <radialGradient id="${p}-sh" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#000" stop-opacity=".4"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
    </defs>
    <rect width="2200" height="1410" fill="url(#${p}-wall)"/>${paper}
    <rect y="1330" width="2200" height="76" fill="#f4e6ff" stroke="#5a3aa8" stroke-width="5"/>
    ${boards}
    <!-- window + curtains -->
    <rect x="620" y="300" width="460" height="520" rx="14" fill="url(#${p}-sky)" stroke="#fff" stroke-width="22"/>
    <circle cx="960" cy="420" r="50" fill="#fff6b0"/><path d="M640,700 Q760,620 880,690 T1080,660 V820 H640Z" fill="#7ad08a"/><path d="M640,760 Q800,700 960,750 T1080,740 V820 H640Z" fill="#4fae6a"/>
    <path d="M850,300 V820 M620,560 H1080" stroke="#fff" stroke-width="14"/>
    <g id="${p}-curtainL"><path d="M590,270 Q640,560 600,860 L700,860 Q670,560 700,270Z" fill="#ffd23f" stroke="#a88a10" stroke-width="5"/></g>
    <g id="${p}-curtainR"><path d="M1110,270 Q1060,560 1100,860 L1000,860 Q1030,560 1000,270Z" fill="#ffd23f" stroke="#a88a10" stroke-width="5"/></g>
    <rect x="570" y="250" width="560" height="30" rx="12" fill="#5a3aa8"/>
    <!-- bookshelf -->
    <rect x="80" y="520" width="330" height="880" rx="10" fill="#8a5424" stroke="#4a2a0c" stroke-width="7"/>
    ${[740, 960, 1180].map((y) => `<rect x="92" y="${y}" width="306" height="16" fill="#6a3a14"/>`).join('')}
    <g id="${p}-shelfBooks">${books(740, [[110, 160, '#ff5a6e'], [148, 180, '#3fb6ff'], [186, 140, '#ffd23f'], [224, 170, '#7ad04a'], [300, 120, '#ff9a3c', 70]])}
      ${books(960, [[110, 150, '#b06cff'], [148, 170, '#ff5a8a'], [230, 130, '#3fe0ff'], [268, 160, '#ffd23f'], [306, 176, '#ff5a6e']])}
      ${books(1180, [[110, 170, '#7ad04a'], [148, 150, '#3fb6ff'], [186, 176, '#ff9a3c'], [300, 90, '#fff', 80]])}
      <circle cx="330" cy="700" r="34" fill="#ffd23f" stroke="#7a5a00" stroke-width="5"/></g>
    <!-- frames -->
    <g id="${p}-frameA" transform="translate(1350 470) rotate(-3)"><rect x="-110" y="-80" width="220" height="160" rx="8" fill="#fff" stroke="#2b2240" stroke-width="7"/><path d="M-90,60 L-30,-10 L10,30 L50,-30 L90,60Z" fill="#7ad08a"/><circle cx="50" cy="-40" r="16" fill="#ffd23f"/></g>
    <g id="${p}-frameB" transform="translate(1660 440) rotate(4)"><rect x="-80" y="-100" width="160" height="200" rx="8" fill="#fff" stroke="#2b2240" stroke-width="7"/><path d="M-40,60 C-40,-30 40,-30 40,60" fill="#dcefff" stroke="#29406a" stroke-width="5"/><circle cx="-14" cy="20" r="7" fill="#141a36"/><circle cx="14" cy="20" r="7" fill="#141a36"/></g>
    <g transform="translate(1930 420)"><circle r="70" fill="#fff" stroke="#2b2240" stroke-width="9"/><circle r="6" fill="#2b2240"/><path id="${p}-clockH" d="M0,0 L28,-10" stroke="#2b2240" stroke-width="9" stroke-linecap="round"/><path id="${p}-clockM" d="M0,0 L0,-50" stroke="#ff3d5a" stroke-width="6" stroke-linecap="round"/></g>
    <!-- rug -->
    <ellipse id="${p}-rug" cx="1150" cy="1520" rx="760" ry="120" fill="#3fb6ff" stroke="#1a4a7a" stroke-width="8"/><ellipse cx="1150" cy="1520" rx="620" ry="88" fill="none" stroke="#fff" stroke-width="10" stroke-dasharray="30 22" opacity=".8"/>
    <!-- sofa -->
    <ellipse cx="1700" cy="1410" rx="460" ry="34" fill="url(#${p}-sh)"/>
    <g id="${p}-sofa"><path d="M1290,1060 Q1290,960 1390,960 L2010,960 Q2110,960 2110,1060 L2110,1240 L1290,1240Z" fill="url(#${p}-sofa)" stroke="#7a2a10" stroke-width="7"/>
      <rect x="1250" y="1150" width="900" height="200" rx="40" fill="#ff7a4a" stroke="#7a2a10" stroke-width="7"/><rect x="1230" y="1100" width="110" height="270" rx="50" fill="#ff9a6a" stroke="#7a2a10" stroke-width="7"/><rect x="2060" y="1100" width="110" height="270" rx="50" fill="#ff9a6a" stroke="#7a2a10" stroke-width="7"/>
      <path d="M1700,1160 V1340" stroke="#c0441e" stroke-width="5"/><rect x="1300" y="1350" width="30" height="50" fill="#5a2a0c"/><rect x="2070" y="1350" width="30" height="50" fill="#5a2a0c"/></g>
    <g id="${p}-cushionA"><rect x="1380" y="1030" width="190" height="150" rx="40" fill="#ffd23f" stroke="#a88a10" stroke-width="6" transform="rotate(-8 1475 1105)"/></g>
    <g id="${p}-cushionB"><rect x="1840" y="1030" width="190" height="150" rx="40" fill="#3fe0ff" stroke="#1a6a8a" stroke-width="6" transform="rotate(7 1935 1105)"/></g>
    <!-- plant -->
    <g transform="translate(2120 1300)"><path d="M-60,100 L-46,0 L46,0 L60,100Z" fill="#ff5a8a" stroke="#7a1a3a" stroke-width="6"/>${[-60, -30, 0, 30, 60].map((a) => `<path d="M0,0 Q${a * 1.4},-110 ${a * 2.2},-230" stroke="#2fa85a" stroke-width="24" fill="none" stroke-linecap="round"/>`).join('')}</g>
    <!-- floor props -->
    <g id="${p}-sock"><path d="M700,1470 l40,-6 l6,40 q20,6 18,24 l-50,4 q-14,-26 -14,-62Z" fill="#fff" stroke="#2b2240" stroke-width="5"/><path d="M700,1478 l42,-6" stroke="#ff3d5a" stroke-width="8"/></g>
    <g id="${p}-remote"><rect x="1500" y="1460" width="44" height="110" rx="12" fill="#2b2240" transform="rotate(70 1522 1515)"/><circle cx="1500" cy="1515" r="7" fill="#ff3d5a"/></g>
    <!-- floor lamp -->
    <g id="${p}-lamp"><ellipse cx="520" cy="1398" rx="80" ry="18" fill="#2b2240"/><rect x="510" y="760" width="20" height="640" rx="8" fill="#ffd23f" stroke="#7a5a00" stroke-width="5"/>
      <ellipse id="${p}-lampGlow" cx="520" cy="820" rx="260" ry="260" fill="url(#${p}-glow)" opacity="${o.lampOn === false ? 0 : .75}" style="mix-blend-mode:screen"/>
      <path d="M420,800 L460,670 L580,670 L620,800Z" fill="#ff5a8a" stroke="#7a1a3a" stroke-width="7" stroke-linejoin="round"/><path d="M430,780 L610,780" stroke="#fff" stroke-width="6" opacity=".6"/></g>`;
  };

  /* comic sound-word burst (world coords). Returns markup; animate with GM.burst. */
  GM.word = function (id, x, y, text, o) {
    o = o || {}; const fs = o.size || 120, c = o.color || '#ffd23f', rot = o.rot || -6;
    return `<g id="${id}" opacity="0"><g transform="translate(${x} ${y}) rotate(${rot})"><g class="wb">
      <path d="${GM.starPath(0, 0, fs * text.length * .42 + 60, fs * .95, 14)}" fill="${o.bg || '#ff3d5a'}" stroke="#2b2240" stroke-width="8" stroke-linejoin="round"/>
      <text x="0" y="${fs * .36}" text-anchor="middle" font-family="GMDisplay" font-size="${fs}" fill="${c}" stroke="#2b2240" stroke-width="10" paint-order="stroke" letter-spacing="2">${text}</text></g></g></g>`;
  };
  GM.starPath = function (cx, cy, rx, ry, n) { let d = ''; for (let i = 0; i < n * 2; i++) { const a = Math.PI * i / n, r = i % 2 ? .78 : 1; d += (i ? 'L' : 'M') + (cx + Math.cos(a) * rx * r).toFixed(1) + ',' + (cy + Math.sin(a) * ry * r).toFixed(1); } return d + 'Z'; };
  GM.burst = function (tl, id, t, hold) {
    tl.set('#' + id, { opacity: 1 }, t);
    tl.fromTo(`#${id} .wb`, { scale: .2, rotation: -20, transformOrigin: '50% 50%' }, { scale: 1, rotation: 0, duration: .22, ease: 'back.out(3)', immediateRender: false }, t);
    tl.to(`#${id} .wb`, { scale: 1.06, duration: .12, yoyo: true, repeat: 1, ease: 'sine.inOut' }, t + .24);
    tl.to('#' + id, { opacity: 0, duration: .12 }, t + (hold || .9));
  };

  /* ====================================================================== LIGHTING PRESETS (overlay, add after characters)
     returns an SVG group; ids <p>-L... so beats can change them. */
  GM.LIGHT = {
    day: { amb: ['#fff6d6', .10], key: ['#ffe9a8', .35, 1500, 500], fill: ['#7fd6ff', .12], vig: .25 },
    evening: { amb: ['#ff9a3c', .16], key: ['#ff7a3c', .4, 1600, 600], fill: ['#b06cff', .25], vig: .4 },
    night: { amb: ['#2a3aa8', .42], key: ['#9ff3ff', .45, 300, 1000], fill: ['#b06cff', .2], vig: .55 },
    spooky: { amb: ['#3a0a5a', .5], key: ['#ff2d4a', .35, 1100, 700], fill: ['#3fe0ff', .25], vig: .65 },
  };
  GM.lightRig = function (p, preset, W, H) {
    const L = GM.LIGHT[preset]; W = W || 2200; H = H || 1920;
    return `<defs>${rg(p + '-Lk', L.key[0], 1)}${rg(p + '-Lf', L.fill[0], 1)}
      <radialGradient id="${p}-Lv" cx="50%" cy="45%" r="70%"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#05030c" stop-opacity="1"/></radialGradient></defs>
      <g id="${p}-light" style="pointer-events:none">
      <rect id="${p}-Lamb" width="${W}" height="${H}" fill="${L.amb[0]}" opacity="${L.amb[1]}" style="mix-blend-mode:multiply"/>
      <ellipse id="${p}-Lkey" cx="${L.key[2]}" cy="${L.key[3]}" rx="${W * .45}" ry="${H * .4}" fill="url(#${p}-Lk)" opacity="${L.key[1]}" style="mix-blend-mode:screen"/>
      <ellipse id="${p}-Lfill" cx="${W - L.key[2]}" cy="${H * .7}" rx="${W * .5}" ry="${H * .35}" fill="url(#${p}-Lf)" opacity="${L.fill[1]}" style="mix-blend-mode:screen"/>
      <rect id="${p}-Lred" width="${W}" height="${H}" fill="#ff1a3c" opacity="0" style="mix-blend-mode:screen"/>
      <rect id="${p}-Ldark" width="${W}" height="${H}" fill="#03020a" opacity="0"/>
      </g>`;
  };
  // screen-space vignette (put inside the scene div, outside the camera) so it never moves with the camera
  GM.vignette = function (a) { return `<div class="vig" style="position:absolute;inset:0;pointer-events:none;background:radial-gradient(ellipse at 50% 46%, rgba(0,0,0,0) 55%, rgba(5,3,12,${a}) 100%)"></div>`; };

  /* ====================================================================== CAMERA PRESETS (kit-measured numbers)
     push: +13-25 % in 16-22 f; reveal: pull-back; whip: 3-17 f pan; hold: still; drift: 8-10 %/s approach. */
  GM.CAM = {
    drift(tl, cam, t, dur, a, b) { GM.camTo(tl, cam, t, a[0], a[1], a[2], 0, 0, a[3] || 0); GM.camTo(tl, cam, t + .001, b[0], b[1], b[2], dur, 'sine.inOut', b[3] || 0); },
    push(tl, cam, t, c, z0, k) { GM.camTo(tl, cam, t, c[0], c[1], z0 * (1 + (k || .18)), .6, 'power2.out'); },
    hit(tl, cam, t, c, z) { GM.camTo(tl, cam, t, c[0], c[1], z, .12, 'power4.out'); },
    reveal(tl, cam, t, a, b, dur) { GM.camTo(tl, cam, t, a[0], a[1], a[2], 0); GM.camTo(tl, cam, t + .001, b[0], b[1], b[2], dur || .7, 'power3.out'); },
    whip(tl, cam, t, a, b) { GM.camTo(tl, cam, t, b[0], b[1], b[2], .3, 'power3.inOut', b[3] || 0); },
  };
})();
