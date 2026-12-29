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
  /* BATHROOM (2026-12-29, Case Files #3). World 2200x1920, wall 0-1330, floor 1400-1920 (glossy tiles: use GM.reflect).
     Interactive ids: <p>-curtain (shower curtain, origin at the rod), <p>-duck, <p>-tp (toilet-paper roll) + <p>-tpTail,
     <p>-mirror (x 880-1320, y 470-960) with clipPath <p>-mirrorC, <p>-mirrorFog, <p>-towel, <p>-nl (night light),
     <p>-lampGlow, <p>-moon (window light), <p>-cup (toothbrush cup), <p>-door. */
  GM.setBathroom = function (p, o) {
    o = o || {};
    let tiles = ''; for (let x = 0; x < 2200; x += 110) for (let y = 560; y < 1330; y += 110) tiles += `<rect x="${x + 4}" y="${y + 4}" width="102" height="102" rx="8" fill="${(x / 110 + y / 110) % 7 === 3 ? '#5ad8d0' : '#7fe8de'}"/><path d="M${x + 14},${y + 18} h40" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity=".35"/>`;
    let floor = ''; for (let i = 0; i < 12; i++) for (let j = 0; j < 4; j++) { const d = (i + j) % 2; floor += `<rect x="${i * 200 - 100}" y="${1400 + j * 130}" width="200" height="130" fill="${d ? '#f2ecff' : '#3a3a6a'}"/>`; }
    const fish = (x, y, c) => `<path d="M${x},${y} q22,-16 44,0 q-22,16 -44,0Z M${x + 44},${y} l14,-10 v20Z" fill="${c}" opacity=".7"/>`;
    let curtainFish = ''; for (let i = 0; i < 9; i++) curtainFish += fish(150 + (i % 3) * 170, 560 + Math.floor(i / 3) * 200 + (i % 2) * 40, ['#ffd23f', '#3fb6ff', '#fff'][i % 3]);
    return `
    <defs>
      <linearGradient id="${p}-wallTop" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${o.wall || '#8a6cff'}"/><stop offset="1" stop-color="${o.wall2 || '#6a4ad8'}"/></linearGradient>
      <linearGradient id="${p}-tub" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#cfd6ff"/></linearGradient>
      <linearGradient id="${p}-curt" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ff7ab0"/><stop offset=".5" stop-color="#ff5a9a"/><stop offset="1" stop-color="#e03a7a"/></linearGradient>
      <linearGradient id="${p}-glass" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#cfefff"/><stop offset=".5" stop-color="#9ad8f0"/><stop offset="1" stop-color="#6ab0d8"/></linearGradient>
      <linearGradient id="${p}-night" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a2a6a"/><stop offset="1" stop-color="#4a3a9a"/></linearGradient>
      <clipPath id="${p}-mirrorC"><rect x="896" y="486" width="408" height="458" rx="22"/></clipPath>
      ${rg(p + '-glow', '#fff0a8', .9)}${rg(p + '-nlg', '#ffb04a', .9)}${rg(p + '-moonG', '#bfe6ff', .8)}
      <radialGradient id="${p}-sh" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#000" stop-opacity=".45"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
      <pattern id="${p}-grout" width="110" height="110" patternUnits="userSpaceOnUse"><rect width="110" height="110" fill="none" stroke="#3a9a94" stroke-width="5"/></pattern>
    </defs>
    <rect width="2200" height="1410" fill="url(#${p}-wallTop)"/>
    <rect y="556" width="2200" height="780" fill="#3a9a94"/>${tiles}
    <rect y="548" width="2200" height="20" fill="#f4f6ff" stroke="#3a3a6a" stroke-width="4"/>
    <rect y="1326" width="2200" height="80" fill="#f4f6ff" stroke="#3a3a6a" stroke-width="5"/>
    <g id="${p}-floor">${floor}<rect y="1400" width="2200" height="520" fill="url(#${p}-sh)" opacity=".0"/>
      <path d="M0,1404 H2200" stroke="#2a2a4a" stroke-width="6"/>
      <ellipse cx="1100" cy="1560" rx="900" ry="60" fill="#fff" opacity=".1"/></g>
    <!-- window + moon -->
    <g id="${p}-window"><rect x="1640" y="150" width="380" height="330" rx="16" fill="url(#${p}-night)" stroke="#f4f6ff" stroke-width="18"/>
      <circle id="${p}-moon" cx="1900" cy="250" r="52" fill="#fff6d6"/><circle cx="1880" cy="236" r="10" fill="#e8dcb0"/><circle cx="1920" cy="270" r="7" fill="#e8dcb0"/>
      <path d="M1830,150 V480 M1640,315 H2020" stroke="#f4f6ff" stroke-width="12"/>
      ${[[1700, 210], [1760, 400], [1990, 420], [1680, 300]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="5" fill="#fff"/>`).join('')}</g>
    <!-- bathtub + shower curtain -->
    <ellipse cx="420" cy="1408" rx="400" ry="30" fill="url(#${p}-sh)"/>
    <rect x="60" y="380" width="760" height="22" rx="11" fill="#c0c6e0" stroke="#3a3a6a" stroke-width="5"/>
    <path d="M110,380 Q150,300 220,300 Q290,300 300,380" stroke="#c0c6e0" stroke-width="16" fill="none"/><circle cx="300" cy="400" r="26" fill="#dfe4ff" stroke="#3a3a6a" stroke-width="5"/>
    <g id="${p}-curtain"><path d="M70,396 Q120,800 90,1180 L560,1180 Q600,800 560,396Z" fill="url(#${p}-curt)" stroke="#8a1a4a" stroke-width="6"/>
      <path d="M180,400 Q200,800 180,1180 M300,400 Q330,800 300,1180 M430,400 Q450,800 430,1180" stroke="#b02a6a" stroke-width="8" opacity=".45" fill="none"/>${curtainFish}
      ${[100, 180, 260, 340, 420, 500].map((x) => `<circle cx="${x}" cy="398" r="12" fill="none" stroke="#c0c6e0" stroke-width="6"/>`).join('')}</g>
    <g id="${p}-tub"><path d="M50,1120 L790,1120 L770,1330 Q760,1390 690,1390 L150,1390 Q80,1390 70,1330Z" fill="url(#${p}-tub)" stroke="#3a3a6a" stroke-width="7"/>
      <rect x="36" y="1096" width="780" height="44" rx="22" fill="#fff" stroke="#3a3a6a" stroke-width="7"/>
      <path d="M110,1180 Q400,1220 720,1180" stroke="#fff" stroke-width="12" opacity=".8" fill="none"/>
      <rect x="120" y="1384" width="40" height="22" rx="6" fill="#ffd23f" stroke="#3a3a6a" stroke-width="4"/><rect x="680" y="1384" width="40" height="22" rx="6" fill="#ffd23f" stroke="#3a3a6a" stroke-width="4"/></g>
    <g id="${p}-duck"><g transform="translate(700 1060)"><ellipse cx="0" cy="12" rx="52" ry="34" fill="#ffd23f" stroke="#a87a00" stroke-width="6"/><circle cx="28" cy="-24" r="28" fill="#ffd23f" stroke="#a87a00" stroke-width="6"/>
      <path d="M50,-24 l26,6 l-26,8Z" fill="#ff8a2a" stroke="#a84a00" stroke-width="4"/><circle cx="36" cy="-30" r="5" fill="#141a36"/><path d="M-20,8 q14,-14 30,0" stroke="#a87a00" stroke-width="5" fill="none"/></g></g>
    <!-- vanity, sink, mirror -->
    <ellipse cx="1100" cy="1410" rx="270" ry="22" fill="url(#${p}-sh)"/>
    <g id="${p}-vanity"><rect x="880" y="1150" width="440" height="250" rx="16" fill="#ff9a4a" stroke="#7a3a10" stroke-width="7"/>
      <rect x="902" y="1180" width="190" height="196" rx="10" fill="#ffb06a" stroke="#7a3a10" stroke-width="5"/><rect x="1108" y="1180" width="190" height="196" rx="10" fill="#ffb06a" stroke="#7a3a10" stroke-width="5"/>
      <circle cx="1076" cy="1278" r="9" fill="#ffd23f"/><circle cx="1124" cy="1278" r="9" fill="#ffd23f"/>
      <path d="M850,1110 L1350,1110 L1330,1160 L870,1160Z" fill="#fff" stroke="#3a3a6a" stroke-width="7" stroke-linejoin="round"/>
      <ellipse cx="1100" cy="1128" rx="150" ry="18" fill="#cfd6ff"/>
      <path d="M1100,1110 V1050 Q1100,1030 1130,1030 L1160,1030" stroke="#c0c6e0" stroke-width="20" fill="none" stroke-linecap="round"/></g>
    <g id="${p}-cup"><path d="M1240,1110 L1250,1030 L1300,1030 L1306,1110Z" fill="#3fb6ff" stroke="#123a6a" stroke-width="5"/>
      <path d="M1262,1030 L1250,960 M1286,1030 L1300,966" stroke="#ff3d5a" stroke-width="10" stroke-linecap="round"/><path d="M1240,958 h22 M1290,962 h22" stroke="#fff" stroke-width="10" stroke-linecap="round"/></g>
    <g id="${p}-paste"><path d="M920,1104 L1010,1092 Q1030,1092 1030,1104 Q1030,1116 1010,1114Z" fill="#fff" stroke="#3a3a6a" stroke-width="5"/><rect x="1028" y="1094" width="18" height="18" rx="4" fill="#ff3d5a"/></g>
    <rect x="870" y="460" width="460" height="510" rx="34" fill="#f4f6ff" stroke="#3a3a6a" stroke-width="8"/>
    <g id="${p}-mirror"><rect x="896" y="486" width="408" height="458" rx="22" fill="url(#${p}-glass)"/>
      <g clip-path="url(#${p}-mirrorC)"><g id="${p}-mirrorIn"></g>
        <path d="M900,700 L1080,486 L1160,486 L940,760Z" fill="#fff" opacity=".28"/><path d="M1180,944 L1304,780 L1304,830 L1220,944Z" fill="#fff" opacity=".2"/>
        <rect id="${p}-mirrorFog" x="896" y="486" width="408" height="458" fill="#eef6ff" opacity="0"/></g></g>
    <!-- toilet + paper -->
    <ellipse cx="1660" cy="1410" rx="210" ry="22" fill="url(#${p}-sh)"/>
    <g id="${p}-toilet"><rect x="1560" y="860" width="230" height="200" rx="22" fill="#fff" stroke="#3a3a6a" stroke-width="7"/><rect x="1700" y="890" width="56" height="18" rx="8" fill="#c0c6e0"/>
      <path d="M1520,1080 L1830,1080 Q1830,1240 1720,1270 L1700,1396 L1610,1396 L1600,1270 Q1520,1240 1520,1080Z" fill="url(#${p}-tub)" stroke="#3a3a6a" stroke-width="7" stroke-linejoin="round"/>
      <rect x="1500" y="1052" width="350" height="46" rx="23" fill="#fff" stroke="#3a3a6a" stroke-width="7"/></g>
    <g transform="translate(1930 1010)"><rect x="-10" y="-50" width="20" height="60" rx="6" fill="#c0c6e0" stroke="#3a3a6a" stroke-width="4"/></g>
    <g id="${p}-tp"><g transform="translate(1930 1030)"><circle r="56" fill="#fff" stroke="#3a3a6a" stroke-width="6"/><circle r="20" fill="#cfd6ff" stroke="#3a3a6a" stroke-width="5"/></g></g>
    <path id="${p}-tpTail" d="M1980,1040 L1986,1180 L1946,1196 L1940,1060Z" fill="#fff" stroke="#3a3a6a" stroke-width="5"/>
    <!-- towel rack -->
    <rect x="1360" y="640" width="250" height="16" rx="8" fill="#c0c6e0" stroke="#3a3a6a" stroke-width="4"/>
    <g id="${p}-towel"><path d="M1380,648 L1590,648 L1580,900 Q1485,920 1390,900Z" fill="#7ad04a" stroke="#2a6a1a" stroke-width="6"/><path d="M1392,860 H1580 M1394,880 H1580" stroke="#fff" stroke-width="10" opacity=".7"/></g>
    <!-- door (right edge) + night light -->
    <g id="${p}-door"><rect x="2060" y="560" width="160" height="840" fill="#b4743e" stroke="#5a2a0c" stroke-width="7"/><circle cx="2090" cy="1000" r="14" fill="#ffd23f" stroke="#7a5a00" stroke-width="4"/></g>
    <g id="${p}-nl"><rect x="1430" y="1160" width="40" height="56" rx="10" fill="#fff" stroke="#3a3a6a" stroke-width="4"/><circle cx="1450" cy="1180" r="12" fill="#ffb04a"/></g>
    <ellipse id="${p}-nlGlow" cx="1450" cy="1200" rx="380" ry="300" fill="url(#${p}-nlg)" opacity="${o.night ? .55 : 0}" style="mix-blend-mode:screen"/>
    <ellipse id="${p}-moonPool" cx="1500" cy="900" rx="900" ry="800" fill="url(#${p}-moonG)" opacity="${o.night ? .35 : 0}" style="mix-blend-mode:screen"/>
    <g id="${p}-lamp"><rect x="1060" y="0" width="80" height="60" fill="#3a3a6a"/><path d="M1000,60 L1200,60 L1170,130 L1030,130Z" fill="#ffd23f" stroke="#7a5a00" stroke-width="6"/></g>
    <ellipse id="${p}-lampGlow" cx="1100" cy="500" rx="1000" ry="800" fill="url(#${p}-glow)" opacity="${o.night ? 0 : .35}" style="mix-blend-mode:screen"/>`;
  };

  /* Bedroom (2200x1920, floor line y=1400). Side-view bed with real space underneath (#p-under), opening closet
     (#p-closet hinge x 2060, glowing eyes #p-eyes inside), moon window + moon pool, nightstand lamp, alarm clock,
     posters, toy shelf, rug + floor toys. Parts: blanket, pillow, under, closet, closetIn, eyes, lamp, lampGlow,
     moonPool, clock, clockTxt, teddy, ball, sock. o.night: moonlit; otherwise morning. */
  GM.setBedroom = function (p, o) {
    o = o || {}; const N = o.night !== false, R = GM.rng(41);
    let stars = ''; for (let x = 40; x < 2200; x += 150) for (let y = 70; y < 1080; y += 150) stars += `<path d="M${x + ((y / 150) % 2) * 75},${y} l7,16 l17,2 l-13,11 l4,17 l-15,-9 l-15,9 l4,-17 l-13,-11 l17,-2Z" fill="#ffe9a8" opacity="${N ? .09 : .14}"/>`;
    let planks = ''; for (let i = 0; i < 24; i++) planks += `<rect x="${i * 96 - 20}" y="1400" width="96" height="520" fill="${['#7a4a2a', '#84522f', '#6f4426'][i % 3]}"/><path d="M${i * 96 - 20},1400 V1920" stroke="#3a2010" stroke-width="4"/>`;
    for (let j = 0; j < 7; j++) planks += `<path d="M0,${1450 + j * 70 + j * j * 5} H2200" stroke="#4a2a14" stroke-width="2.5" opacity=".55"/>`;
    for (let k = 0; k < 40; k++) planks += `<path d="M${(R() * 2200).toFixed(0)},${(1420 + R() * 480).toFixed(0)} q30,-4 60,0" stroke="#5a3418" stroke-width="2" fill="none" opacity=".5"/>`;
    let quilt = ''; const QC = ['#2fb7a8', '#ff8a5c', '#b06cff', '#3fe0ff'];
    for (let x = 470, i = 0; x < 1290; x += 80, i++) for (let y = 1040, j = 0; y < 1180; y += 70, j++) quilt += `<rect x="${x + 5}" y="${y + 5}" width="70" height="60" rx="9" fill="${QC[(i + j) % 4]}" opacity=".55"/>`;
    const book = (x, y, w, h, c) => `<rect x="${x}" y="${y - h}" width="${w}" height="${h}" rx="4" fill="${c}" stroke="#1a1030" stroke-width="4"/><path d="M${x + 4},${y - h + 12} h${w - 8}" stroke="#fff" stroke-width="3" opacity=".5"/>`;
    return `
    <defs>
      <linearGradient id="${p}-wallG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${N ? '#2a2468' : '#8a8cf0'}"/><stop offset="1" stop-color="${N ? '#3a2f80' : '#a8a8ff'}"/></linearGradient>
      <linearGradient id="${p}-skyG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${N ? '#0a1238' : '#7fd0ff'}"/><stop offset="1" stop-color="${N ? '#22306a' : '#d8f4ff'}"/></linearGradient>
      <radialGradient id="${p}-lampG" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#ffcf7a" stop-opacity=".85"/><stop offset="1" stop-color="#ffcf7a" stop-opacity="0"/></radialGradient>
      <radialGradient id="${p}-eyeG" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#d8ff5a" stop-opacity=".9"/><stop offset="1" stop-color="#d8ff5a" stop-opacity="0"/></radialGradient>
      <linearGradient id="${p}-underG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#05030e"/><stop offset="1" stop-color="#1a1030"/></linearGradient>
    </defs>
    <g id="${p}-wall"><rect width="2200" height="1400" fill="url(#${p}-wallG)"/>${stars}
      <rect y="1080" width="2200" height="320" fill="${N ? '#231c5a' : '#6a6ad8'}"/><path d="M0,1080 H2200" stroke="#14103a" stroke-width="10"/>
      ${Array.from({ length: 23 }, (_, i) => `<path d="M${i * 100},1090 V1390" stroke="#14103a" stroke-width="4" opacity=".5"/>`).join('')}
      <rect y="1370" width="2200" height="34" fill="#1a1238"/></g>
    <!-- window + moon + curtains -->
    <g id="${p}-window"><rect x="1500" y="200" width="420" height="500" rx="18" fill="url(#${p}-skyG)" stroke="#f2e6ff" stroke-width="18"/>
      <circle id="${p}-moon" cx="${N ? 1800 : 1600}" cy="${N ? 330 : 300}" r="${N ? 70 : 60}" fill="${N ? '#fff6d0' : '#fff3a0'}"/>${N ? `<circle cx="1830" cy="310" r="62" fill="#22306a" opacity=".0"/>` : ''}
      ${N ? Array.from({ length: 9 }, () => `<circle cx="${(1520 + R() * 380).toFixed(0)}" cy="${(220 + R() * 300).toFixed(0)}" r="${(2 + R() * 3).toFixed(1)}" fill="#fff"/>`).join('') : '<path d="M1530,560 q60,-50 130,0 q50,-40 110,0 q50,-30 120,0Z" fill="#fff" opacity=".9"/>'}
      <path d="M1710,200 V700 M1500,450 H1920" stroke="#f2e6ff" stroke-width="14"/>
      <path d="M1470,170 Q1520,450 1460,740 L1540,740 Q1590,450 1550,170Z" fill="#ff6a8a" stroke="#7a1a3a" stroke-width="6"/>
      <path d="M1950,170 Q1900,450 1960,740 L1880,740 Q1830,450 1870,170Z" fill="#ff6a8a" stroke="#7a1a3a" stroke-width="6"/>
      <rect x="1440" y="150" width="540" height="26" rx="12" fill="#c89a4a" stroke="#5a3a10" stroke-width="5"/></g>
    <!-- posters + shelf -->
    <g id="${p}-posters"><g transform="rotate(-4 640 420)"><rect x="520" y="280" width="250" height="320" rx="8" fill="#ffd23f" stroke="#1a1030" stroke-width="6"/>
        <path d="M645,330 q40,70 30,170 h-60 q-10,-100 30,-170Z" fill="#fff" stroke="#1a1030" stroke-width="5"/><circle cx="645" cy="420" r="18" fill="#3fb6ff" stroke="#1a1030" stroke-width="4"/>
        <path d="M615,500 l-30,50 l40,-14Z M675,500 l30,50 l-40,-14Z" fill="#ff3d5a" stroke="#1a1030" stroke-width="4"/><path d="M630,500 q15,60 30,0" fill="#ff8a2a"/></g>
      <g transform="rotate(5 1000 400)"><rect x="880" y="300" width="230" height="200" rx="6" fill="#fff" stroke="#1a1030" stroke-width="6"/>
        <path d="M910,460 q30,-90 80,-60 q40,-40 70,10 q20,30 0,50Z" fill="#7ad04a" stroke="#2a6a1a" stroke-width="5"/><circle cx="1050" cy="400" r="6" fill="#141a36"/>
        <path d="M930,480 l10,-30 M960,480 l8,-28 M1010,480 l6,-28" stroke="#2a6a1a" stroke-width="6"/></g>
      <rect x="1180" y="700" width="260" height="20" rx="6" fill="#c89a4a" stroke="#5a3a10" stroke-width="5"/>
      ${book(1196, 700, 34, 110, '#3fb6ff')}${book(1234, 700, 30, 96, '#ff6a8a')}${book(1268, 700, 38, 120, '#ffd23f')}
      <g transform="translate(1360 700)"><rect x="-26" y="-30" width="52" height="30" rx="6" fill="#e0a020" stroke="#5a3a10" stroke-width="4"/><path d="M-30,-90 h60 q0,50 -30,60 q-30,-10 -30,-60Z" fill="#ffd23f" stroke="#5a3a10" stroke-width="5"/></g></g>
    <!-- closet -->
    <g id="${p}-closetW"><rect x="1600" y="540" width="480" height="860" fill="#1a1238" stroke="#0e0a24" stroke-width="10"/>
      <g id="${p}-closetIn"><rect x="1620" y="560" width="440" height="830" fill="#05030e"/><path d="M1640,640 H2040" stroke="#3a2f60" stroke-width="10"/>
        ${[1680, 1760, 1860, 1960].map((x, i) => `<path d="M${x},640 v20 l-50,40 v160 h100 v-160 l-50,-40" fill="${['#2a2a60', '#3a1a40', '#1a3a40', '#30304a'][i]}" stroke="#05030e" stroke-width="4"/>`).join('')}
        <g id="${p}-eyes" opacity="0"><ellipse cx="1840" cy="1250" rx="120" ry="70" fill="url(#${p}-eyeG)"/><ellipse cx="1810" cy="1250" rx="16" ry="20" fill="#e8ff7a"/><ellipse cx="1870" cy="1250" rx="16" ry="20" fill="#e8ff7a"/>
          <ellipse cx="1810" cy="1250" rx="4" ry="14" fill="#141a36"/><ellipse cx="1870" cy="1250" rx="4" ry="14" fill="#141a36"/></g></g>
      <g id="${p}-closet"><rect x="1620" y="560" width="440" height="830" fill="#c8823e" stroke="#5a3010" stroke-width="7"/>
        <rect x="1660" y="610" width="360" height="330" rx="10" fill="none" stroke="#8a5424" stroke-width="7"/><rect x="1660" y="1000" width="360" height="330" rx="10" fill="none" stroke="#8a5424" stroke-width="7"/>
        <circle cx="1650" cy="980" r="16" fill="#ffd23f" stroke="#5a3a10" stroke-width="4"/>
        <rect x="1720" y="700" width="160" height="110" rx="8" fill="#fff" stroke="#1a1030" stroke-width="4" transform="rotate(-6 1800 755)"/><text x="1800" y="772" font-family="GMDisplay" font-size="42" text-anchor="middle" fill="#ff3d5a" transform="rotate(-6 1800 755)">KEEP OUT</text></g></g>
    <!-- nightstand + lamp + clock -->
    <g id="${p}-stand"><rect x="1330" y="1150" width="220" height="250" rx="12" fill="#a8683a" stroke="#4a2a10" stroke-width="7"/>
      <rect x="1350" y="1210" width="180" height="70" rx="8" fill="#8a5424" stroke="#4a2a10" stroke-width="5"/><circle cx="1440" cy="1245" r="9" fill="#ffd23f"/>
      <g id="${p}-lamp"><rect x="1370" y="1110" width="60" height="40" rx="8" fill="#3fb6ff" stroke="#123a6a" stroke-width="5"/><path d="M1400,1110 V1040" stroke="#123a6a" stroke-width="8"/>
        <path id="${p}-shade" d="M1340,1050 L1460,1050 L1430,960 L1370,960Z" fill="#ffd27a" stroke="#7a4a10" stroke-width="6"/></g>
      <g id="${p}-clock"><rect x="1450" y="1090" width="100" height="62" rx="12" fill="#2b2240" stroke="#0e0a24" stroke-width="5"/><text id="${p}-clockTxt" x="1500" y="1136" font-family="GMDisplay" font-size="38" text-anchor="middle" fill="#ff3d5a">3:03</text></g></g>
    <!-- floor -->
    <g id="${p}-floor">${planks}<ellipse id="${p}-rug" cx="1000" cy="1660" rx="760" ry="150" fill="#ff8a5c" stroke="#8a3a1a" stroke-width="8"/>
      <ellipse cx="1000" cy="1660" rx="640" ry="112" fill="none" stroke="#ffd23f" stroke-width="10" stroke-dasharray="26 18"/></g>
    <!-- bed: headboard, legs, the dark space under it, frame, mattress, quilt, pillow -->
    <g id="${p}-bed"><path d="M280,1400 V760 Q280,700 340,700 Q400,700 400,760 V1400Z" fill="#c8823e" stroke="#5a3010" stroke-width="8"/><circle cx="340" cy="760" r="22" fill="#ffd23f" stroke="#5a3010" stroke-width="5"/>
      <rect id="${p}-under" x="380" y="1218" width="900" height="182" fill="url(#${p}-underG)"/>
      <g id="${p}-underStuff"><ellipse cx="560" cy="1386" rx="40" ry="14" fill="#3a3460" opacity=".8"/><path id="${p}-sock" d="M980,1380 q10,-40 30,-40 h20 v40 q0,18 -20,18 h-30Z" fill="#ff6a8a" opacity=".55"/>
        <rect x="1110" y="1330" width="110" height="64" rx="6" fill="#2a2450" stroke="#0e0a24" stroke-width="4"/></g>
      <rect x="1262" y="1180" width="30" height="220" fill="#a8683a" stroke="#4a2a10" stroke-width="6"/>
      <rect x="380" y="1180" width="912" height="44" rx="8" fill="#a8683a" stroke="#4a2a10" stroke-width="7"/>
      <rect x="400" y="1090" width="880" height="96" rx="20" fill="#f2f0ff" stroke="#3a3a6a" stroke-width="6"/>
      <g id="${p}-blanket"><path d="M460,1030 Q860,1000 1300,1030 Q1320,1110 1300,1200 L460,1200 Q440,1110 460,1030Z" fill="#3a3ac8" stroke="#141a60" stroke-width="7"/>${quilt}
        <path d="M460,1200 Q470,1240 500,1260 L1280,1260 Q1300,1240 1300,1200" fill="#2a2aa8" stroke="#141a60" stroke-width="7"/></g>
      <g id="${p}-pillow"><path d="M408,1000 Q420,960 520,968 Q600,972 600,1020 Q596,1080 510,1078 Q410,1074 408,1000Z" fill="#fff" stroke="#3a3a6a" stroke-width="6"/></g>
      <g id="${p}-teddy" transform="translate(1180 1010)"><circle cx="0" cy="0" r="40" fill="#c8823e" stroke="#5a3010" stroke-width="5"/><circle cx="-30" cy="-32" r="16" fill="#c8823e" stroke="#5a3010" stroke-width="5"/><circle cx="30" cy="-32" r="16" fill="#c8823e" stroke="#5a3010" stroke-width="5"/>
        <circle cx="-13" cy="-6" r="5" fill="#141a36"/><circle cx="13" cy="-6" r="5" fill="#141a36"/><ellipse cx="0" cy="10" rx="13" ry="9" fill="#f2c27a"/></g></g>
    <!-- floor toys -->
    <g id="${p}-toys"><g id="${p}-ball"><circle cx="1650" cy="1560" r="48" fill="#ff3d5a" stroke="#7a0a1a" stroke-width="6"/><path d="M1604,1560 q46,-30 92,0 M1650,1512 q-24,48 0,96" stroke="#fff" stroke-width="8" fill="none"/></g>
      <rect x="160" y="1560" width="80" height="80" rx="8" fill="#3fb6ff" stroke="#123a6a" stroke-width="6"/><text x="200" y="1620" font-family="GMDisplay" font-size="54" text-anchor="middle" fill="#fff">A</text>
      <rect x="230" y="1600" width="70" height="70" rx="8" fill="#ffd23f" stroke="#7a5a00" stroke-width="6"/><text x="265" y="1652" font-family="GMDisplay" font-size="48" text-anchor="middle" fill="#7a3a00">B</text>
      ${book(1900, 1700, 120, 26, '#7ad04a')}</g>
    <!-- light pools -->
    <path id="${p}-moonPool" d="M1500,700 L1920,700 L2150,1920 L1000,1920Z" fill="#bfe8ff" opacity="${N ? .14 : 0}" style="mix-blend-mode:screen"/>
    <ellipse id="${p}-lampGlow" cx="1400" cy="1010" rx="420" ry="360" fill="url(#${p}-lampG)" opacity="${N ? .55 : 0}" style="mix-blend-mode:screen"/>`;
  };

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
