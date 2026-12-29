/* 3 AM. A ghost is texting you (#34) v2: fully animated bedroom story, no phone-insert slides.
   Sets: room (world = screen 1080x1920), selfie (front-camera POV), blanket (inside the blanket fort). */
(function () {
  gsap.registerPlugin(DrawSVGPlugin, CustomEase);
  const EP = window.EP, TL = EP.TL, END = EP.END, DUR = EP.DUR, $ = GM.$;
  const tl = gsap.timeline({ paused: true });
  window.__timelines = window.__timelines || {};
  window.__timelines.main = tl;
  const SC = ['#s-room', '#s-selfie', '#s-blanket'];
  const R = '#cam-room', SF = '#cam-selfie', BL = '#cam-blanket';
  const r = GM.rng(34);
  const LIGHTS = ['#c07cff', '#3fe0ff', '#ff9a3c', '#ff3d5a'];
  const FONT = 'font-family="GMDisplay"';

  /* ---------- helpers */
  const bubble = (id, x, y, txt, o) => {            // floating chat bubble in the world (x,y = left/top)
    o = o || {}; const fs = o.fs || 40, w = o.w || Math.round(txt.length * fs * .52 + fs * 1.3), h = Math.round(fs * 1.9);
    const tail = o.me ? `M${x + w - 34},${y + h - 4} L${x + w + 8},${y + h + 26} L${x + w - 60},${y + h - 4}Z` : `M${x + 34},${y + h - 4} L${x - 8},${y + h + 26} L${x + 60},${y + h - 4}Z`;
    return `<g id="${id}" opacity="0"><g class="bb">
      <rect x="${x + 6}" y="${y + 10}" width="${w}" height="${h}" rx="${h / 2}" fill="#000" opacity=".35"/>
      <path d="${tail}" fill="${o.fill || '#fff'}" stroke="#14102a" stroke-width="5"/>
      <rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${h / 2}" fill="${o.fill || '#fff'}" stroke="#14102a" stroke-width="5"/>
      <rect x="${x + h * .35}" y="${y + 7}" width="${w - h * .7}" height="${h * .22}" rx="${h * .11}" fill="#fff" opacity=".35"/>
      ${o.head ? `<text x="${x + h * .5}" y="${y - 12}" ${FONT} font-size="${fs * .62}" fill="${o.headC || '#fff'}" stroke="#000" stroke-width="6" paint-order="stroke">${o.head}</text>` : ''}
      <text x="${x + w / 2}" y="${y + h * .68}" text-anchor="middle" ${FONT} font-size="${fs}" fill="${o.ink || '#14102a'}">${txt}</text></g></g>`;
  };
  const fairy = (p0, p1, p2, n, sz) => {             // string of coloured bulbs along a quadratic curve
    let s = `<path d="M${p0} Q${p1} ${p2}" fill="none" stroke="#120a22" stroke-width="5"/>`;
    const P = [p0, p1, p2].map((q) => q.split(',').map(Number));
    for (let i = 0; i < n; i++) {
      const t = (i + .5) / n, a = (1 - t) * (1 - t), b = 2 * (1 - t) * t, c = t * t;
      const x = a * P[0][0] + b * P[1][0] + c * P[2][0], y = a * P[0][1] + b * P[1][1] + c * P[2][1], col = LIGHTS[i % 4];
      s += `<g class="bulb"><circle cx="${x.toFixed(1)}" cy="${(y + 16).toFixed(1)}" r="${sz * 4}" fill="url(#glow-${i % 4})"/>
        <rect x="${(x - 4).toFixed(1)}" y="${(y - 2).toFixed(1)}" width="8" height="10" fill="#333"/><ellipse cx="${x.toFixed(1)}" cy="${(y + 16).toFixed(1)}" rx="${sz}" ry="${sz * 1.35}" fill="${col}" stroke="#fff" stroke-width="2"/></g>`;
    }
    return s;
  };
  const glowDefs = LIGHTS.map((c, i) => `<radialGradient id="glow-${i}" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="${c}" stop-opacity=".75"/><stop offset="1" stop-color="${c}" stop-opacity="0"/></radialGradient>`).join('');
  const rg = (id, c, a) => `<radialGradient id="${id}" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="${c}" stop-opacity="${a}"/><stop offset="1" stop-color="${c}" stop-opacity="0"/></radialGradient>`;

  /* ====================================================== SET 1: bedroom */
  let stars = ''; for (let i = 0; i < 22; i++) stars += `<circle cx="${(772 + r() * 216).toFixed(0)}" cy="${(412 + r() * 236).toFixed(0)}" r="${(1.5 + r() * 2.6).toFixed(1)}" fill="#fff" opacity="${(.4 + r() * .6).toFixed(2)}"/>`;
  let quilt = ''; const QC = ['#2fb7a8', '#ff8a5c', '#b06cff', '#3fe0ff'];
  for (let x = 470, i = 0; x < 1080; x += 76, i++) for (let y = 1000, j = 0; y < 1300; y += 76, j++) quilt += `<rect x="${x + 6}" y="${y + 6}" width="64" height="64" rx="9" fill="${QC[(i + j) % 4]}" opacity=".5"/><rect x="${x + 12}" y="${y + 12}" width="52" height="52" rx="6" fill="none" stroke="#fff" stroke-width="2.5" stroke-dasharray="7 6" opacity=".45"/>`;
  let planks = ''; for (let i = -6; i <= 6; i++) planks += `<path d="M${540 + i * 60},1300 L${540 + i * 240},1920" stroke="#0a0614" stroke-width="4" opacity=".7"/>`;
  for (let y = 1340; y < 1920; y += 70 + (y - 1300) * .25) planks += `<path d="M0,${y.toFixed(0)} H1080" stroke="#0a0614" stroke-width="3" opacity=".5"/>`;
  let paper = ''; for (let x = 20; x < 1080; x += 120) for (let y = 40; y < 1300; y += 120) paper += `<path d="M${x + ((y / 120) % 2) * 60},${y} l6,14 l15,2 l-11,10 l3,15 l-13,-8 l-13,8 l3,-15 l-11,-10 l15,-2Z" fill="#fff" opacity=".045"/>`;
  const room = GM.svg(1080, 1920, `
    <defs>${glowDefs}
      <linearGradient id="wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1c0f40"/><stop offset=".7" stop-color="#2f1764"/><stop offset="1" stop-color="#3a1a6e"/></linearGradient>
      <linearGradient id="floorG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a1f4a"/><stop offset="1" stop-color="#160a20"/></linearGradient>
      <linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#bfe0ff" stop-opacity=".35"/><stop offset="1" stop-color="#bfe0ff" stop-opacity="0"/></linearGradient>
      <linearGradient id="wood" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7a4b86"/><stop offset=".5" stop-color="#5a3566"/><stop offset="1" stop-color="#3a2046"/></linearGradient>
      <linearGradient id="cdoorG" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#4a3478"/><stop offset="1" stop-color="#2c1e50"/></linearGradient>
      <linearGradient id="curt" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#6a2f8a"/><stop offset=".5" stop-color="#9a4cc0"/><stop offset="1" stop-color="#5a2478"/></linearGradient>
      <linearGradient id="shade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd27a"/><stop offset="1" stop-color="#ff8a2a"/></linearGradient>
      ${rg('Lcy', '#5ff0ff', .85)}${rg('Lor', '#ff9a3c', .7)}${rg('Lpu', '#c07cff', .55)}${rg('Lcl', '#9ff3ff', .7)}${rg('Lred', '#ff2d4a', .7)}${rg('Ltorch', '#ffb347', .95)}
      ${rg('moonG', '#fff6d6', 1)}
      <radialGradient id="shadowG" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#000" stop-opacity=".7"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
    </defs>
    <rect width="1080" height="1310" fill="url(#wall)"/>${paper}
    <rect y="1290" width="1080" height="630" fill="url(#floorG)"/>${planks}<rect y="1282" width="1080" height="16" fill="#5a3a8a"/>
    <!-- window, moon, curtains -->
    <rect x="770" y="410" width="230" height="250" rx="12" fill="#0b1650"/>${stars}
    <g id="moonG"><circle cx="935" cy="470" r="80" fill="url(#moonG)" opacity=".6"/><circle cx="935" cy="470" r="40" fill="#fff6d6"/><circle cx="922" cy="460" r="8" fill="#e8dcb0"/><circle cx="946" cy="484" r="5" fill="#e8dcb0"/></g>
    <path d="M770,535 H1000 M885,410 V660" stroke="#5a4a8a" stroke-width="12"/><rect x="770" y="410" width="230" height="250" rx="12" fill="none" stroke="#5a4a8a" stroke-width="16"/>
    <path d="M735,390 Q760,560 742,712 L790,712 Q786,560 800,390Z" fill="url(#curt)"/><path d="M970,390 Q984,560 980,712 L1030,712 Q1012,560 1036,390Z" fill="url(#curt)"/>
    <rect x="725" y="372" width="320" height="30" rx="12" fill="#3a1a5a"/>
    <path d="M770,660 L1000,660 L1080,1250 L590,1250Z" fill="url(#beam)" opacity=".75"/>
    <!-- poster (original) -->
    <g transform="translate(470,460) rotate(-4)"><rect width="160" height="210" rx="8" fill="#ffd23f" stroke="#000" stroke-width="5"/><path d="M80,38 L112,124 L48,124Z" fill="#ff2d4a" stroke="#000" stroke-width="4"/><circle cx="80" cy="98" r="13" fill="#3fb6ff" stroke="#000" stroke-width="3"/><path d="M58,134 L80,186 L102,134Z" fill="#ff8a1e"/><text x="80" y="30" text-anchor="middle" ${FONT} font-size="20">GO!</text></g>
    <!-- closet -->
    <rect x="40" y="330" width="350" height="960" rx="10" fill="#160d28" stroke="#5a4a8a" stroke-width="14"/>
    <rect x="56" y="346" width="318" height="928" fill="#06030c"/>
    <path d="M70,400 H360" stroke="#2a2040" stroke-width="10"/><path d="M120,400 v40 M200,400 v52 M300,400 v44" stroke="#3a2a5a" stroke-width="6"/>
    <ellipse id="cGlow" cx="180" cy="720" rx="190" ry="230" fill="url(#Lcl)" opacity=".7" style="mix-blend-mode:screen"/>
    <g id="gcW" transform="translate(170,770) scale(.55)"><g id="gcLean"><g id="gcBob">${GM.ghost('gc', { armX: 250, armY: 30 })}
      <g id="gcPh"><rect x="222" y="-48" width="60" height="104" rx="10" fill="#0c0c14" stroke="#4a4a66" stroke-width="5"/><rect x="228" y="-40" width="48" height="86" rx="6" fill="#bff6ff"/>
        <circle cx="250" cy="34" r="30" fill="#f4faff" stroke="#29406a" stroke-width="5"/></g>
      <ellipse cx="80" cy="-80" rx="190" ry="140" fill="url(#Lcy)" opacity=".75" style="mix-blend-mode:screen"/></g></g></g>
    <g id="cdoorR"><rect x="215" y="346" width="160" height="928" fill="url(#cdoorG)" stroke="#120b20" stroke-width="6"/>
      <path d="M232,390 H358 M232,440 H358 M232,490 H358 M232,540 H358 M232,590 H358 M232,1000 H358 M232,1050 H358 M232,1100 H358 M232,1150 H358" stroke="#1d1430" stroke-width="10"/><circle cx="232" cy="820" r="13" fill="#e0d0ff" stroke="#000" stroke-width="3"/></g>
    <g id="cdoorL"><rect x="56" y="346" width="160" height="928" fill="url(#cdoorG)" stroke="#120b20" stroke-width="6"/>
      <path d="M74,390 H198 M74,440 H198 M74,490 H198 M74,540 H198 M74,590 H198 M74,1000 H198 M74,1050 H198 M74,1100 H198 M74,1150 H198" stroke="#1d1430" stroke-width="10"/><circle cx="198" cy="820" r="13" fill="#e0d0ff" stroke="#000" stroke-width="3"/></g>
    <!-- fairy lights -->
    <g id="fairy">${fairy('-20,380', '540,560', '1100,380', 15, 11)}</g>
    <!-- peek ghost (behind the headboard) -->
    <g id="ghW" transform="translate(915,800) scale(.5)" opacity="0"><g id="ghRise"><g id="ghBob">${GM.ghost('gh', { armX: 260, armY: 90 })}</g></g></g>
    <!-- bed -->
    <rect x="520" y="760" width="560" height="175" rx="44" fill="url(#wood)" stroke="#24142c" stroke-width="8"/>
    <path d="M560,800 Q800,780 1060,800 M560,850 Q800,835 1060,852" stroke="#2a1634" stroke-width="5" fill="none" opacity=".6"/>
    <rect x="540" y="712" width="118" height="56" rx="12" fill="#14080e" stroke="#000" stroke-width="5"/><text id="clock" x="599" y="755" text-anchor="middle" ${FONT} font-size="40" fill="#ff3045">3:00</text>
    <ellipse cx="599" cy="740" rx="120" ry="60" fill="url(#Lred)" opacity=".55" style="mix-blend-mode:screen"/>
    <g id="lamp"><rect x="984" y="700" width="14" height="62" fill="#3a2a40"/><rect x="960" y="752" width="62" height="14" rx="6" fill="#3a2a40"/>
      <path d="M948,648 L1034,648 L1050,712 L932,712Z" fill="url(#shade)" stroke="#5a2a10" stroke-width="5"/></g>
    <rect x="500" y="925" width="580" height="90" rx="22" fill="#efe9ff"/>
    <ellipse cx="820" cy="935" rx="160" ry="60" fill="#fff" stroke="#cfc6f2" stroke-width="5"/>
    <g id="kdW" transform="translate(730,890) scale(.9)"><g id="kdSq">${GM.kid('kd')}</g></g>
    <g id="sweat"><path id="sw1" d="M836,820 q12,22 0,30 q-12,-8 0,-30Z" fill="#9fe6ff" stroke="#2b6fa0" stroke-width="3" opacity="0"/><path id="sw2" d="M850,860 q10,18 0,25 q-10,-7 0,-25Z" fill="#9fe6ff" stroke="#2b6fa0" stroke-width="3" opacity="0"/></g>
    <path id="blanket" d="M470,1010 Q780,962 1080,994 L1080,1300 L470,1300Z" fill="#1f8f84" stroke="#0e4b45" stroke-width="7"/>${quilt}
    <path d="M470,1010 Q780,962 1080,994" stroke="#aaf5ea" stroke-width="10" fill="none" opacity=".6"/><path d="M560,1120 Q700,1100 820,1140 M760,1210 Q900,1180 1060,1220" stroke="#0e4b45" stroke-width="6" fill="none" opacity=".5"/>
    <!-- blanket pulled over the head -->
    <g id="lump" opacity="0"><path d="M560,1015 C560,820 640,750 760,750 C900,750 990,830 1000,1010Z" fill="#1f8f84" stroke="#0e4b45" stroke-width="7"/>
      <path d="M620,900 Q700,860 790,880 M640,960 Q760,930 900,955" stroke="#aaf5ea" stroke-width="7" fill="none" opacity=".5"/>
      <rect x="690" y="800" width="64" height="64" rx="9" fill="#ff8a5c" opacity=".5"/><rect x="800" y="840" width="64" height="64" rx="9" fill="#b06cff" opacity=".5"/><rect x="700" y="900" width="64" height="64" rx="9" fill="#3fe0ff" opacity=".45"/>
      <ellipse id="lumpGlow" cx="770" cy="930" rx="200" ry="120" fill="url(#Lcy)" opacity="0" style="mix-blend-mode:screen"/></g>
    <rect x="460" y="1290" width="620" height="50" rx="8" fill="url(#wood)" stroke="#24142c" stroke-width="6"/><rect x="480" y="1340" width="30" height="60" fill="#3a2046"/><rect x="1030" y="1340" width="30" height="60" fill="#3a2046"/>
    <ellipse cx="770" cy="1390" rx="340" ry="40" fill="url(#shadowG)"/>
    <!-- phone + hands -->
    <g id="rphW"><g id="rph" transform="rotate(-10 600 968)">
      <rect x="556" y="890" width="88" height="156" rx="15" fill="#0c0c14" stroke="#4a4a66" stroke-width="4"/>
      <g id="scrOn"><rect x="562" y="898" width="76" height="140" rx="10" fill="#e9fbff"/><rect x="562" y="898" width="76" height="30" rx="10" fill="#1a1a2e"/>
        <text x="600" y="919" text-anchor="middle" ${FONT} font-size="15" fill="#fff" id="hdrTxt">UNKNOWN</text>
        <rect x="568" y="940" width="44" height="18" rx="8" fill="#c8c8d8"/><rect x="590" y="966" width="42" height="18" rx="8" fill="#2b7bff"/><rect x="568" y="992" width="54" height="18" rx="8" fill="#c8c8d8"/></g>
      <g id="scrBlock" opacity="0"><rect x="562" y="898" width="76" height="140" rx="10" fill="#e9fbff"/><rect x="568" y="990" width="64" height="34" rx="10" fill="#ff2d4a"/><text x="600" y="1013" text-anchor="middle" ${FONT} font-size="16" fill="#fff">BLOCK</text></g>
      <g id="scrMe" opacity="0"><rect x="562" y="898" width="76" height="140" rx="10" fill="#e9fbff"/><rect x="562" y="898" width="76" height="30" rx="10" fill="#ff2d4a"/><text x="600" y="919" text-anchor="middle" ${FONT} font-size="15" fill="#fff">ME (YOU)</text><rect x="568" y="944" width="60" height="18" rx="8" fill="#c8c8d8"/></g>
      <g id="scrBack" opacity="0"><rect x="556" y="890" width="88" height="156" rx="15" fill="#ff5a8a" stroke="#4a1030" stroke-width="4"/><circle cx="582" cy="918" r="13" fill="#111" stroke="#666" stroke-width="3"/><circle cx="582" cy="918" r="5" fill="#3a6aff"/><circle cx="612" cy="916" r="6" fill="#fff6c8"/></g>
      <rect id="scrOff" x="562" y="898" width="76" height="140" rx="10" fill="#000" opacity="0"/>
    </g>
    <circle id="hL" cx="566" cy="1046" r="27" fill="#f2b893" stroke="#2b1a12" stroke-width="4"/><circle id="hR" cx="636" cy="1040" r="27" fill="#f2b893" stroke="#2b1a12" stroke-width="4"/></g>
    <!-- the stretchy ghost arm (#4) -->
    <g id="longArm" opacity="0"><path id="laO" d="M935,820 C1000,930 920,1010 820,1004 S660,990 626,960" fill="none" stroke="#29406a" stroke-width="58" stroke-linecap="round"/>
      <path id="laI" d="M935,820 C1000,930 920,1010 820,1004 S660,990 626,960" fill="none" stroke="#eef7ff" stroke-width="44" stroke-linecap="round"/>
      <circle id="laHand" cx="622" cy="958" r="27" fill="#f4faff" stroke="#29406a" stroke-width="5" opacity="0"/></g>
    <!-- BLOCKED stamp (#4) -->
    <g id="stamp" opacity="0"><g transform="rotate(-14 600 960)"><rect x="470" y="915" width="260" height="96" rx="16" fill="#1a0408" opacity=".7"/><rect x="470" y="915" width="260" height="96" rx="16" fill="none" stroke="#ff2d4a" stroke-width="10"/>
      <text x="600" y="986" text-anchor="middle" ${FONT} font-size="66" fill="#ff2d4a">BLOCKED</text></g></g>
    <!-- floor props (no faces, no data-qa) -->
    <ellipse cx="560" cy="1640" rx="500" ry="170" fill="#5a2f7e"/><ellipse cx="560" cy="1640" rx="420" ry="134" fill="none" stroke="#ff9a3c" stroke-width="10" opacity=".7"/><ellipse cx="560" cy="1640" rx="320" ry="98" fill="none" stroke="#3fe0ff" stroke-width="8" opacity=".55"/>
    <g transform="translate(250,1560)"><path d="M-60,40 C-64,-40 -30,-80 0,-80 C30,-80 64,-40 60,40 Q45,58 30,40 Q15,58 0,40 Q-15,58 -30,40 Q-45,58 -60,40Z" fill="#eef7ff" stroke="#29406a" stroke-width="6"/><ellipse cx="-18" cy="-30" rx="8" ry="11" fill="#0b0f24"/><ellipse cx="18" cy="-30" rx="8" ry="11" fill="#0b0f24"/><ellipse cx="-34" cy="-8" rx="9" ry="5" fill="#ff8fb1"/><ellipse cx="34" cy="-8" rx="9" ry="5" fill="#ff8fb1"/></g>
    <g transform="translate(820,1700) rotate(-8)"><rect x="-90" y="-20" width="180" height="36" rx="8" fill="#ff3d5a" stroke="#000" stroke-width="5"/><rect x="-80" y="-56" width="170" height="36" rx="8" fill="#3fe0ff" stroke="#000" stroke-width="5"/><rect x="-70" y="-92" width="150" height="36" rx="8" fill="#ffd23f" stroke="#000" stroke-width="5"/></g>
    <g transform="translate(560,1820)"><path d="M-150,0 Q-150,-50 -90,-50 L-20,-50 Q10,-30 0,0Z" fill="#fff" stroke="#000" stroke-width="5"/><path d="M-150,0 H0" stroke="#ff2d4a" stroke-width="14"/>
      <path d="M40,10 Q40,-40 100,-40 L170,-40 Q200,-20 190,10Z" fill="#fff" stroke="#000" stroke-width="5"/><path d="M40,10 H190" stroke="#ff2d4a" stroke-width="14"/></g>
    <circle cx="440" cy="1250" r="16" fill="#5ff0ff"/><ellipse cx="440" cy="1250" rx="90" ry="70" fill="url(#Lcy)" opacity=".6"/>
    <!-- light layers -->
    <ellipse id="Lphone" cx="610" cy="950" rx="330" ry="290" fill="url(#Lcy)" opacity=".85" style="mix-blend-mode:screen"/>
    <ellipse id="Llamp" cx="990" cy="730" rx="400" ry="340" fill="url(#Lor)" opacity=".8" style="mix-blend-mode:screen"/>
    <ellipse id="Lfairy" cx="540" cy="520" rx="640" ry="200" fill="url(#Lpu)" opacity=".7" style="mix-blend-mode:screen"/>
    <rect id="Lredwash" width="1080" height="1920" fill="#ff1a3c" opacity="0" style="mix-blend-mode:screen"/>
    <rect id="Ldark" width="1080" height="1920" fill="#03020a" opacity="0"/>
    <!-- in the dark: eyes only, then the ghost with a torch -->
    <g id="kEyes" opacity="0"><ellipse cx="669" cy="895" rx="23" ry="28" fill="#fff"/><ellipse cx="725" cy="895" rx="19" ry="24" fill="#fff"/><circle cx="660" cy="899" r="10" fill="#0a0d1c"/><circle cx="717" cy="899" r="9" fill="#0a0d1c"/></g>
    <g id="gfW" transform="translate(470,890) scale(.62)" opacity="0">${GM.ghost('gf', { armX: -40, armY: 90 })}
      <g transform="translate(-40,96) rotate(-12)"><rect x="-22" y="-10" width="44" height="90" rx="10" fill="#3a3a48" stroke="#000" stroke-width="5"/><rect x="-28" y="-26" width="56" height="22" rx="6" fill="#5a5a6a" stroke="#000" stroke-width="5"/></g>
      <path d="M-80,-10 L80,-10 L150,-260 L-150,-260Z" fill="url(#Ltorch)" opacity=".55" style="mix-blend-mode:screen"/>
      <ellipse cx="0" cy="-60" rx="200" ry="150" fill="url(#Ltorch)" opacity=".8" style="mix-blend-mode:screen"/></g>
    <g id="fbs">
      ${bubble('fb0', 290, 610, 'u up?', { head: 'UNKNOWN', headC: '#9fe6ff', fs: 56 })}
      ${bubble('fb1', 520, 760, 'who dis', { me: true, fill: '#2b7bff', ink: '#fff' })}
      ${bubble('fb2', 205, 540, 'look left', { head: 'UNKNOWN', headC: '#9fe6ff' })}
      ${bubble('fbMe', 430, 690, 'unblock me', { head: 'ME (YOU)', headC: '#ff5a6e', fill: '#ffe1e6' })}
      ${bubble('fbRead', 470, 690, 'answer me', { head: 'UNKNOWN', headC: '#9fe6ff' })}
      <text id="readR" x="740" y="815" text-anchor="end" ${FONT} font-size="34" fill="#c07cff" stroke="#000" stroke-width="6" paint-order="stroke" opacity="0">READ 3:03 AM</text>
    </g>
    <rect id="flashW" width="1080" height="1920" fill="#fff" opacity="0"/>
  `);
  $('#cam-room').innerHTML = room;

  /* ====================================================== SET 2: selfie (front camera POV) */
  let bok = ''; for (let i = 0; i < 26; i++) bok += `<circle cx="${(r() * 1080).toFixed(0)}" cy="${(250 + r() * 800).toFixed(0)}" r="${(26 + r() * 60).toFixed(0)}" fill="${LIGHTS[i % 4]}" opacity="${(.35 + r() * .35).toFixed(2)}"/>`;
  const selfie = GM.svg(1080, 1920, `
    <defs><filter id="bkS" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>
      <linearGradient id="swall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#26125a"/><stop offset="1" stop-color="#4a1f7a"/></linearGradient>
      ${rg('sCy', '#5ff0ff', .8)}${rg('sOr', '#ff9a3c', .6)}</defs>
    <rect width="1080" height="1920" fill="url(#swall)"/>
    <g filter="url(#bkS)"><rect x="-40" y="300" width="330" height="1100" fill="#160d28"/><rect x="40" y="330" width="210" height="1060" fill="#3a2a62"/>${bok}
      <rect x="760" y="340" width="260" height="260" rx="16" fill="#0b1650"/><circle cx="900" cy="420" r="44" fill="#fff6d6"/></g>
    <ellipse cx="900" cy="520" rx="420" ry="360" fill="url(#sOr)" style="mix-blend-mode:screen"/>
    <g id="gsW" transform="translate(770,830) scale(.8)">${GM.ghost('gs', { armX: -250, armY: -170 })}
      <g transform="translate(-250,-170)"><path d="M-16,-10 L-40,-92 M16,-10 L28,-94" stroke="#29406a" stroke-width="34" stroke-linecap="round"/><path d="M-16,-10 L-40,-92 M16,-10 L28,-94" stroke="#f4faff" stroke-width="22" stroke-linecap="round"/></g></g>
    <g id="ksW" transform="translate(500,1080) scale(1.7)">${GM.kid('ks')}</g>
    <ellipse cx="500" cy="1080" rx="420" ry="380" fill="url(#sCy)" opacity=".55" style="mix-blend-mode:screen"/>
    <g id="focus" opacity="0"><path d="M640,650 v-36 h36 M880,650 v-36 h-36 M640,850 v36 h36 M880,850 v36 h-36" stroke="#ffe14a" stroke-width="9" fill="none"/></g>
    <!-- camera UI: fills the bottom of the frame -->
    <rect y="1480" width="1080" height="440" fill="#000" opacity=".55"/>
    <circle cx="540" cy="1650" r="88" fill="none" stroke="#fff" stroke-width="12"/><circle id="shutBtn" cx="540" cy="1650" r="68" fill="#fff"/>
    <rect x="150" y="1600" width="100" height="100" rx="18" fill="#2b2140" stroke="#fff" stroke-width="5"/><circle cx="200" cy="1650" r="22" fill="#ffd23f"/>
    <g transform="translate(900,1650)"><circle r="50" fill="#2b2140" stroke="#fff" stroke-width="5"/><path d="M-22,-6 A24,24 0 0 1 20,-14 M22,6 A24,24 0 0 1 -20,14" fill="none" stroke="#fff" stroke-width="7"/></g>
    <text x="540" y="1560" text-anchor="middle" ${FONT} font-size="34" fill="#ffe14a" letter-spacing="6">PHOTO</text>
    <rect id="sFlash" width="1080" height="1920" fill="#fff" opacity="0"/>
  `);
  $('#cam-selfie').innerHTML = selfie;

  /* ====================================================== SET 3: inside the blanket */
  let squares = ''; for (let i = 0; i < 9; i++) for (let j = 0; j < 6; j++) { const x = -100 + i * 150 + (j % 2) * 40, y = 120 + j * 150 + Math.abs(i - 4) * 18; squares += `<rect x="${x}" y="${y}" width="128" height="128" rx="14" fill="${QC[(i + j) % 4]}" opacity=".32" transform="rotate(${(i - 4) * 3} ${x + 64} ${y + 64})"/>`; }
  const blanket = GM.svg(1080, 1920, `
    <defs><radialGradient id="bIn" cx="45%" cy="62%" r="70%"><stop offset="0" stop-color="#2fd0c0"/><stop offset=".55" stop-color="#11605a"/><stop offset="1" stop-color="#04201e"/></radialGradient>
      ${rg('bCy', '#7ff8ff', .9)}${rg('bPk', '#ff7ab0', .7)}</defs>
    <rect width="1080" height="1920" fill="url(#bIn)"/>${squares}
    <path d="M-40,300 Q540,40 1120,300 M-40,520 Q540,300 1120,520 M-40,1500 Q540,1300 1120,1500" stroke="#03201d" stroke-width="18" fill="none" opacity=".45"/>
    <path d="M0,1350 Q540,1200 1080,1350 L1080,1920 L0,1920Z" fill="#1a7a70" stroke="#0e4b45" stroke-width="8"/>
    <path d="M60,1500 Q300,1440 520,1520 M560,1460 Q800,1400 1040,1480 M80,1700 Q400,1640 700,1720" stroke="#0e4b45" stroke-width="8" fill="none" opacity=".6"/>
    <g id="kbW" transform="translate(320,930) scale(1.45)"><g id="kbSq">${GM.kid('kb')}</g></g>
    <g id="guW" transform="translate(790,960) scale(1.05)"><g id="guSq">${GM.ghost('gu', { armX: -270, armY: 70 })}</g></g>
    <g id="bph"><rect x="250" y="1120" width="100" height="170" rx="16" fill="#0c0c14" stroke="#4a4a66" stroke-width="5" transform="rotate(14 300 1205)"/><rect x="258" y="1130" width="84" height="150" rx="10" fill="#d9fbff" transform="rotate(14 300 1205)"/></g>
    <ellipse cx="420" cy="1080" rx="460" ry="380" fill="url(#bCy)" opacity=".55" style="mix-blend-mode:screen"/>
    <path id="hugArm" d="M600,1080 C540,1210 330,1240 196,1110" fill="none" stroke="#29406a" stroke-width="64" stroke-linecap="round" opacity="0"/>
    <path id="hugArmI" d="M600,1080 C540,1210 330,1240 196,1110" fill="none" stroke="#eef7ff" stroke-width="50" stroke-linecap="round" opacity="0"/>
    ${bubble('fbHi', 70, 560, 'hi', { me: true, fill: '#2b7bff', ink: '#fff', fs: 64, w: 170 })}
    <g id="hearts" opacity="0">${[[650, 640, 1], [900, 600, .8], [560, 560, .7], [980, 760, .6], [760, 520, .9]].map(([x, y, s], i) => `<path class="ht" d="M0,22 C-40,-4 -18,-34 0,-12 C18,-34 40,-4 0,22Z" transform="translate(${x},${y}) scale(${s * 2})" fill="${i % 2 ? '#ff5a8a' : '#ff2d4a'}" stroke="#fff" stroke-width="3"/>`).join('')}</g>
    <ellipse id="bPink" cx="760" cy="860" rx="420" ry="360" fill="url(#bPk)" opacity="0" style="mix-blend-mode:screen"/>
  `);
  $('#cam-blanket').innerHTML = blanket;

  // ghost expression overlays (drawn in each ghost's local face coordinates)
  $('#gu-face').insertAdjacentHTML('beforeend', `
    <g id="guBrows"><path d="M-100,-182 L-36,-196" stroke="#29406a" stroke-width="12" stroke-linecap="round"/><path d="M100,-182 L36,-196" stroke="#29406a" stroke-width="12" stroke-linecap="round"/></g>
    <g id="guTears"><path id="tearL" d="M-70,-78 C-78,-30 -66,10 -74,60" stroke="#6fd0ff" stroke-width="20" stroke-linecap="round" fill="none"/><path id="tearR" d="M70,-78 C78,-30 66,10 74,60" stroke="#6fd0ff" stroke-width="20" stroke-linecap="round" fill="none"/>
      <ellipse id="dropL" cx="-74" cy="70" rx="12" ry="16" fill="#6fd0ff"/><ellipse id="dropR" cx="74" cy="70" rx="12" ry="16" fill="#6fd0ff"/></g>
    <path id="guWob" d="M-34,-40 Q-17,-56 0,-40 Q17,-24 34,-40" stroke="#141a36" stroke-width="9" fill="none" stroke-linecap="round"/>
    <g id="guSpark" opacity="0"><path d="M-62,-150 l9,22 l24,3 l-18,15 l6,24 l-21,-13 l-21,13 l6,-24 l-18,-15 l24,-3Z M62,-150 l9,22 l24,3 l-18,15 l6,24 l-21,-13 l-21,13 l6,-24 l-18,-15 l24,-3Z" fill="#ffe14a" stroke="#fff" stroke-width="4"/></g>
    <path id="guSmile" d="M-46,-56 Q0,10 46,-56" stroke="#141a36" stroke-width="11" fill="#ff7a9a" stroke-linecap="round" opacity="0"/>`);
  $('#gs-face').insertAdjacentHTML('beforeend', `<g id="gsWink" opacity="0"><ellipse cx="62" cy="-120" rx="40" ry="50" fill="#e4f2ff"/><path d="M30,-118 Q62,-96 94,-118" stroke="#0b0f24" stroke-width="10" fill="none" stroke-linecap="round"/></g>`);
  $('#gc-face').insertAdjacentHTML('beforeend', `<g id="gcShy" opacity="0"><path d="M-94,-176 Q-62,-196 -30,-178 M94,-176 Q62,-196 30,-178" stroke="#29406a" stroke-width="10" fill="none" stroke-linecap="round"/></g>`);

  GM.buildFX(); GM.buildUI(EP);

  /* ====================================================== CHOREOGRAPHY */
  const n5 = TL.n5, n4 = TL.n4, n3 = TL.n3, n2 = TL.n2, n1 = TL.n1, g1 = TL.g1;
  tl.set({}, {}, DUR);
  const rep = (d) => Math.floor(DUR / d);
  const squash = (sel, t, sy, sx, d) => { tl.to(sel, { scaleY: sy, scaleX: sx, transformOrigin: '50% 100%', duration: d || .09, ease: 'power2.out' }, t); tl.to(sel, { scaleY: 1, scaleX: 1, transformOrigin: '50% 100%', duration: .45, ease: 'elastic.out(1,.35)' }, t + (d || .09)); };
  const pop = (sel, t, from) => tl.fromTo(sel, { opacity: 0, scale: from || .2, transformOrigin: '50% 100%' }, { opacity: 1, scale: 1, transformOrigin: '50% 100%', duration: .3, ease: 'back.out(2.6)' }, t);

  // continuous life
  tl.fromTo('#gcBob', { y: -10 }, { y: 10, duration: 1.1, repeat: rep(1.1), yoyo: true, ease: 'sine.inOut' }, 0);
  tl.fromTo('#ghBob', { y: -8 }, { y: 8, duration: .9, repeat: rep(.9), yoyo: true, ease: 'sine.inOut' }, 0);
  tl.fromTo('#guSq', { y: -6 }, { y: 6, duration: .8, repeat: rep(.8), yoyo: true, ease: 'sine.inOut' }, 0);
  tl.fromTo('#gs-float', { y: -6 }, { y: 6, duration: .9, repeat: rep(.9), yoyo: true, ease: 'sine.inOut' }, 0);
  tl.fromTo('#Lphone', { opacity: .72 }, { opacity: .95, duration: .21, repeat: rep(.21), yoyo: true, ease: 'sine.inOut' }, 0);
  tl.fromTo('#cGlow', { opacity: .55 }, { opacity: .9, duration: .6, repeat: rep(.6), yoyo: true, ease: 'sine.inOut' }, 0);
  tl.fromTo('#Llamp', { opacity: .7 }, { opacity: .85, duration: 1.3, repeat: rep(1.3), yoyo: true, ease: 'sine.inOut' }, 0);
  tl.fromTo('#fairy .bulb', { opacity: .55 }, { opacity: 1, duration: .5, repeat: rep(.5), yoyo: true, stagger: { each: .13, from: 'random' }, ease: 'sine.inOut' }, 0);
  tl.fromTo('#gc-rim', { opacity: 0 }, { opacity: .7, duration: .4, repeat: rep(.4), yoyo: true }, 0);
  tl.to('#clock', { opacity: .4, duration: .5, repeat: rep(.5), yoyo: true, ease: 'steps(1)' }, 0);
  tl.fromTo('#moonG', { scale: 1 }, { scale: 1.06, svgOrigin: '935 470', duration: 1.5, repeat: rep(1.5), yoyo: true, ease: 'sine.inOut' }, 0);
  GM.animateFX(tl, DUR); GM.now((t) => { GM.rigKid(t, 'kd'); GM.rigKid(t, 'ks'); GM.rigKid(t, 'kb'); });
  tl.set('#clock', { textContent: '3:01' }, n4); tl.set('#clock', { textContent: '3:02' }, n2); tl.set('#clock', { textContent: '3:03' }, n1);

  // ---------- frame-0 state
  gsap.set('#s-room', { visibility: 'visible' });
  gsap.set('#cdoorL', { scaleX: .36, svgOrigin: '56 800' });
  gsap.set('#gc-eyeglow', { opacity: .8 }); gsap.set('#gc-face', { x: 20 });
  gsap.set('#fb0', { opacity: 1 }); gsap.set('#fb0 .bb', { scale: .75, transformOrigin: '50% 100%' });
  ['#tearL', '#tearR'].forEach((s) => gsap.set(s, { drawSVG: '0%' }));
  GM.now((t) => GM.kidFace(t, 'kd', 0, { eyes: 1.45, pupil: .6, look: [-1, .6], mouth: 'o', worry: 1, sweat: 1, browY: -8 }, .01));
  GM.cut(tl, 0, '#s-room', SC);

  // ---------- SHOT 1 (0 - n5) hook: the phone buzzes, "u up?" pops out, eyes + phone glow in the closet gap
  tl.fromTo(R, { x: 540 - 486 * 1.07, y: 810 - 850 * 1.07, scale: 1.07, rotation: -1.6 }, { x: 540 - 468 * 1.17, y: 810 - 862 * 1.17, scale: 1.17, rotation: .6, duration: n5, ease: 'power1.inOut' }, 0);
  GM.shake(tl, '#rph', 0, .5, 7);
  tl.to('#fb0 .bb', { scale: 1, duration: .35, ease: 'back.out(3)' }, 0);
  tl.to('#fb0', { y: -30, duration: n5, ease: 'sine.out' }, 0);
  tl.to('#cdoorL', { scaleX: .3, svgOrigin: '56 800', duration: n5, ease: 'sine.inOut' }, 0);
  squash('#kdSq', .02, .9, 1.08);
  GM.kidFace(tl, 'kd', 1.25, { eyes: 1.55, pupil: .5, look: [-1, 0], mouth: 'scared', worry: 1, sweat: 1, browY: -10 });
  tl.to('#gc-face', { x: -6, duration: .4, ease: 'power2.inOut' }, 1.4);
  GM.kidBlink(tl, 'kd', 2.3);

  // ---------- SHOT 2 (n5 - n5+1.55) close-up: frantic typing, "who dis" launches toward the closet
  GM.cut(tl, n5, '#s-room', SC); tl.set('#fb0', { opacity: 0 }, n5);
  GM.camTo(tl, R, n5, 660, 930, 2.0, 0, 0, 4);
  GM.camTo(tl, R, n5 + .01, 650, 925, 2.15, 1.5, 'power1.out', 2);
  GM.kidFace(tl, 'kd', n5, { eyes: 1.2, pupil: .8, look: [-1, .9], mouth: 'scared', worry: .8, sweat: 1 }, .01);
  for (let i = 0; i < 5; i++) tl.to(['#hL', '#hR'][i % 2], { y: -9, duration: .06, yoyo: true, repeat: 1 }, n5 + .2 + i * .14);
  tl.to('#rph', { rotation: -4, svgOrigin: '600 968', duration: .3, yoyo: true, repeat: 1 }, n5 + .2);
  tl.set('#fb1', { opacity: 1 }, n5 + .9);
  tl.fromTo('#fb1 .bb', { scale: .2, transformOrigin: '90% 100%' }, { scale: 1.05, duration: .25, ease: 'back.out(3)' }, n5 + .9);
  tl.to('#fb1', { x: -330, y: -150, rotation: -10, duration: .55, ease: 'power2.in' }, n5 + 1.0);
  tl.to('#fb1', { opacity: 0, duration: .12 }, n5 + 1.43);
  tl.fromTo('#sw1', { opacity: 1, x: 0, y: 0 }, { opacity: 0, x: 70, y: -60, duration: .5, ease: 'power2.out' }, n5 + .3);
  tl.fromTo('#sw2', { opacity: 1, x: 0, y: 0 }, { opacity: 0, x: 90, y: -10, duration: .5, ease: 'power2.out' }, n5 + .5);

  // ---------- SHOT 3 (n5+1.55 - n4) whip-pan to the closet: door creaks, the ghost is texting too; shy wave
  const s3 = n5 + 1.55;
  GM.cut(tl, s3, '#s-room', SC);
  GM.camTo(tl, R, s3, 300, 720, 1.6, 0, 0, -3);
  GM.camTo(tl, R, s3 + .01, 236, 712, 1.78, .35, 'power3.out', 0);
  GM.camTo(tl, R, s3 + .37, 230, 714, 1.86, n4 - s3 - .39, 'sine.inOut', 0);
  tl.to('#cdoorL', { scaleX: .1, svgOrigin: '56 800', duration: .7, ease: 'power2.out' }, n5 + 1.6);
  tl.to('#gcLean', { x: -46, rotation: -6, transformOrigin: '50% 100%', duration: .5, ease: 'back.out(2)' }, n5 + 1.7);
  for (let i = 0; i < 4; i++) tl.to('#gcPh', { y: -6, duration: .05, yoyo: true, repeat: 1 }, n5 + 1.75 + i * .12);
  tl.set('#fb2', { opacity: 1 }, n5 + 2.25);
  tl.fromTo('#fb2 .bb', { scale: .2, transformOrigin: '10% 100%' }, { scale: 1, duration: .3, ease: 'back.out(3)' }, n5 + 2.25);
  tl.to('#fb2', { y: -24, duration: 1.2, ease: 'sine.out' }, n5 + 2.3);
  tl.to('#gc-eyeglow', { opacity: 0, duration: .3 }, n5 + 2.2);
  tl.to(['#gc-blushL', '#gc-blushR'], { opacity: .95, scale: 1.5, transformOrigin: '50% 50%', duration: .25 }, n5 + 2.5);
  tl.set('#gcShy', { opacity: 1 }, n5 + 2.5);
  tl.to('#gc-arm', { rotation: -14, svgOrigin: '150 -10', duration: .14, yoyo: true, repeat: 5, ease: 'sine.inOut' }, n5 + 2.6);

  // ---------- SHOT 4 (n4 - n4+1.55) BLOCK: thumb stab, red stamp slams, the closet is suddenly empty
  const s4 = n4;
  GM.cut(tl, s4, '#s-room', SC);
  tl.set('#fb2', { opacity: 0 }, s4); tl.set('#gcW', { opacity: 0 }, s4); tl.set('#cGlow', { opacity: .15 }, s4);
  tl.set('#scrOn', { opacity: 0 }, s4); tl.set('#scrBlock', { opacity: 1 }, s4);
  GM.camTo(tl, R, s4, 640, 950, 1.9, 0, 0, -2);
  GM.camTo(tl, R, s4 + .01, 630, 950, 2.05, 1.5, 'power1.in', -1);
  GM.kidFace(tl, 'kd', s4, { eyes: 1.1, pupil: 1, look: [-1, .9], mouth: 'neutral', worry: -.6, sweat: 0, browY: 4 }, .01);   // determined
  tl.to('#hR', { x: -30, y: -40, duration: .3, ease: 'power2.in' }, s4 + .25);
  tl.to('#hR', { x: 0, y: 0, duration: .3, ease: 'power2.out' }, s4 + .6);
  tl.fromTo('#stamp', { opacity: 0, scale: 3, svgOrigin: '600 960', rotation: 8 }, { opacity: 1, scale: 1, svgOrigin: '600 960', rotation: 0, duration: .16, ease: 'power4.in' }, n4 + .56);
  GM.shake(tl, '#cam-room svg', n4 + .72, .35, 12); GM.flash(tl, n4 + .72, '#redflash', .6, .35);
  GM.kidFace(tl, 'kd', n4 + .8, { eyes: 1.05, look: [-1, .9], mouth: 'smile', worry: -.4, browY: 2 });
  tl.to('#stamp', { opacity: 0, duration: .2 }, n4 + 1.35);

  // ---------- SHOT 5 (n4+1.55 - n3) the stretchy arm comes over the headboard and texts from YOUR phone
  const s5 = n4 + 1.55;
  GM.cut(tl, s5, '#s-room', SC);
  tl.set('#stamp', { opacity: 0 }, s5); tl.set('#scrBlock', { opacity: 0 }, s5); tl.set('#scrMe', { opacity: 1 }, s5);
  GM.camTo(tl, R, s5, 770, 920, 1.42, 0, 0, -3);
  GM.camTo(tl, R, s5 + .01, 760, 925, 1.52, n3 - s5 - .02, 'power1.inOut', -1);
  GM.kidFace(tl, 'kd', s5, { eyes: 1.1, look: [-1, .9], mouth: 'smile', worry: -.3 }, .01);
  tl.set('#ghW', { opacity: 1 }, s5);
  tl.fromTo('#ghRise', { y: 240 }, { y: 0, duration: .35, ease: 'back.out(2)' }, s5);
  tl.set('#longArm', { opacity: 1 }, s5 + .1);
  tl.fromTo(['#laO', '#laI'], { drawSVG: '0%' }, { drawSVG: '100%', duration: .55, ease: 'power2.inOut' }, s5 + .1);
  tl.set('#laHand', { opacity: 1 }, s5 + .62);
  for (let i = 0; i < 4; i++) tl.to('#laHand', { y: 8, duration: .05, yoyo: true, repeat: 1 }, s5 + .7 + i * .12);
  tl.set('#fbMe', { opacity: 1 }, s5 + .95);
  tl.fromTo('#fbMe .bb', { scale: .2, transformOrigin: '20% 100%' }, { scale: 1, duration: .28, ease: 'back.out(3)' }, s5 + .95);
  tl.to('#fbMe', { y: -18, duration: .8, ease: 'sine.out' }, s5 + 1.0);
  GM.kidFace(tl, 'kd', s5 + .95, { eyes: 1.65, pupil: .45, look: [1, -.2], mouth: 'o', worry: 1, sweat: 1, browY: -10 }, .08);
  squash('#kdSq', s5 + .95, 1.14, .9);
  tl.fromTo('#kd-m-o', { scale: 1 }, { scale: 1.45, transformOrigin: '50% 0%', duration: .15 }, s5 + .95);
  tl.to('#gh-face', { x: -16, duration: .3 }, s5 + .4);
  GM.flash(tl, s5 + .95, '#redflash', .55, .4);

  // ---------- SHOT 6 (n3 - n2) lights out: eyes only, then the ghost lights his own face with a torch
  GM.cut(tl, n3, '#s-room', SC);
  tl.set(['#longArm', '#laHand', '#fbMe', '#ghW'], { opacity: 0 }, n3); tl.set('#kd-m-o', { scale: 1 }, n3);
  GM.camTo(tl, R, n3, 640, 905, 1.5);
  GM.camTo(tl, R, n3 + .01, 640, 902, 1.6, 1.44, 'sine.inOut');
  GM.kidFace(tl, 'kd', n3, { eyes: 1.2, look: [-1, .9], mouth: 'neutral', worry: .4 }, .01);
  tl.to('#hR', { y: -14, duration: .12, yoyo: true, repeat: 1 }, n3 + .45);
  tl.set('#scrOff', { opacity: 1 }, n3 + .55); tl.set(['#Lphone', '#Llamp', '#Lfairy'], { opacity: 0 }, n3 + .55);
  tl.set('#Ldark', { opacity: .94 }, n3 + .55); tl.set('#kEyes', { opacity: 1 }, n3 + .55);
  tl.to('#kEyes circle', { x: -4, duration: .3, yoyo: true, repeat: 1 }, n3 + .75);
  tl.set('#gfW', { opacity: 1 }, n3 + 1.45); tl.set('#gf-grin', { opacity: 1 }, n3 + 1.45); tl.set('#gf-mouth', { opacity: 0 }, n3 + 1.45);
  tl.fromTo('#gfW', { scale: .62 }, { scale: .62, duration: .01 }, n3 + 1.45);
  tl.set('#kEyes', { opacity: 0 }, n3 + 1.5); tl.set('#Ldark', { opacity: .62 }, n3 + 1.5); tl.set('#Lredwash', { opacity: .16 }, n3 + 1.5);
  GM.camTo(tl, R, n3 + 1.5, 662, 892, 1.78, .14, 'power4.out', -4);
  GM.shake(tl, '#cam-room svg', n3 + 1.5, .5, 14);
  GM.kidFace(tl, 'kd', n3 + 1.5, { eyes: 1.7, pupil: .4, look: [-1, 0], mouth: 'o', worry: 1, sweat: 1, browY: -12 }, .06);
  squash('#kdSq', n3 + 1.5, 1.18, .86);
  tl.fromTo('#kd-m-o', { scale: 1 }, { scale: 1.6, transformOrigin: '50% 0%', duration: .12 }, n3 + 1.5);
  tl.to('#gf-face', { y: -6, duration: .18, yoyo: true, repeat: 3 }, n3 + 1.6);

  // ---------- SHOT 7 (n2 - n2+1.52) lights back, selfie pose, flash
  GM.cut(tl, n2, '#s-room', SC);
  tl.set(['#gfW', '#kEyes', '#scrOff', '#scrMe'], { opacity: 0 }, n2); tl.set(['#Ldark', '#Lredwash'], { opacity: 0 }, n2);
  tl.set(['#Lphone', '#Llamp', '#Lfairy'], { opacity: .85 }, n2); tl.set('#kd-m-o', { scale: 1 }, n2);
  tl.set('#scrBack', { opacity: 1 }, n2);
  GM.camTo(tl, R, n2, 700, 920, 1.6, 0, 0, 2);
  GM.camTo(tl, R, n2 + .01, 690, 915, 1.72, 1.48, 'power1.out', 0);
  GM.kidFace(tl, 'kd', n2, { eyes: .95, pupil: 1, look: [-1, -.3], mouth: 'smile', worry: .9, sweat: 1, lid: .25 }, .01);   // forced nervous smile
  tl.fromTo('#rphW', { x: 0, y: 0 }, { x: -40, y: -120, duration: .45, ease: 'back.out(1.6)' }, n2 + .1);
  tl.to('#rph', { rotation: 6, svgOrigin: '600 968', duration: .45, ease: 'back.out(1.6)' }, n2 + .1);
  tl.set('#flashW', { opacity: 1 }, n2 + 1.2); tl.to('#flashW', { opacity: 0, duration: .3 }, n2 + 1.22);

  // ---------- SHOT 8 (n2+1.52 - n1) the selfie: check the background (photobomb, wink)
  const s8 = n2 + 1.52;
  GM.cut(tl, s8, '#s-selfie', SC);
  GM.camTo(tl, SF, s8, 540, 900, 1.0);
  GM.camTo(tl, SF, s8 + .01, 560, 900, 1.06, .9, 'power1.out');
  tl.set('#sFlash', { opacity: .9 }, s8); tl.to('#sFlash', { opacity: 0, duration: .35 }, s8 + .01);
  GM.now((t) => GM.kidFace(t, 'ks', 0, { eyes: .95, look: [.2, -.2], mouth: 'smile', worry: .9, sweat: 1, lid: .25 }, .01));
  tl.set('#gs-grin', { opacity: 1 }, s8); tl.set('#gs-mouth', { opacity: 0 }, s8);
  tl.set('#gsWink', { opacity: 1 }, n2 + 2.45);
  tl.fromTo('#focus', { opacity: 0, scale: 1.5, svgOrigin: '760 750' }, { opacity: 1, scale: 1, svgOrigin: '760 750', duration: .2, ease: 'power3.out' }, n2 + 2.4);
  GM.camTo(tl, SF, n2 + 2.45, 620, 880, 1.24, .22, 'power4.out');
  GM.shake(tl, '#cam-selfie svg', n2 + 2.45, .35, 10);
  GM.kidFace(tl, 'ks', n2 + 2.55, { eyes: 1.6, pupil: .45, look: [1, -.6], mouth: 'o', worry: 1, sweat: 1, browY: -10 }, .08);
  tl.to(['#gs-blushL', '#gs-blushR'], { opacity: .95, duration: .2 }, n2 + 2.45);

  // ---------- SHOT 9 (n1 - g1) phone face-down, "READ 3:03", blanket over the head; something buzzes inside
  GM.cut(tl, n1, '#s-room', SC);
  tl.set(['#scrBack'], { opacity: 0 }, n1); tl.set('#scrOn', { opacity: 1 }, n1); tl.set('#rphW', { x: -40, y: -120 }, n1); tl.set('#rph', { rotation: 6 }, n1);
  GM.camTo(tl, R, n1, 700, 930, 1.36);
  GM.camTo(tl, R, n1 + .01, 710, 935, 1.5, g1 - n1 - .02, 'power1.in');
  GM.kidFace(tl, 'kd', n1, { eyes: 1.05, look: [-1, .5], mouth: 'neutral', worry: .2, lid: .35 }, .01);
  tl.to('#rphW', { x: 30, y: 60, duration: .35, ease: 'power2.in' }, n1 + .2);
  tl.to('#rph', { rotation: 80, svgOrigin: '600 968', duration: .35, ease: 'power2.in' }, n1 + .2);
  tl.set('#scrOn', { opacity: 0 }, n1 + .4); tl.set('#scrBack', { opacity: 1 }, n1 + .4); tl.set('#Lphone', { opacity: .25 }, n1 + .5);
  tl.set('#fbRead', { opacity: 1 }, n1 + .6);
  tl.fromTo('#fbRead .bb', { scale: .2, transformOrigin: '20% 100%' }, { scale: 1, duration: .28, ease: 'back.out(3)' }, n1 + .6);
  tl.fromTo('#readR', { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: .2, ease: 'back.out(2)' }, n1 + 1.0);
  GM.kidFace(tl, 'kd', n1 + .9, { eyes: 1, look: [-1, -.4], mouth: 'smile', worry: -.4, lid: .5 }, .12);    // smug
  tl.set('#lump', { opacity: 1 }, n1 + 1.3);
  tl.fromTo('#lump', { scaleY: .1, svgOrigin: '780 1012' }, { scaleY: 1, svgOrigin: '780 1012', duration: .28, ease: 'back.out(2)' }, n1 + 1.3);
  tl.set('#kdW', { opacity: 0 }, n1 + 1.42);
  tl.to('#fbRead', { opacity: 0, y: -40, duration: .3 }, n1 + 1.6); tl.to('#readR', { opacity: 0, duration: .3 }, n1 + 1.6);
  tl.to('#lump', { x: 4, duration: .05, yoyo: true, repeat: 7 }, n1 + 1.7);
  tl.fromTo('#lumpGlow', { opacity: 0 }, { opacity: 1, duration: .1, yoyo: true, repeat: 3 }, n1 + 1.9);

  // ---------- SHOT 10 (g1 - g1+1.75) under the blanket: he's IN there, crying
  GM.cut(tl, g1, '#s-blanket', SC);
  GM.camTo(tl, BL, g1, 560, 900, 1.0, 0, 0, 3);
  GM.camTo(tl, BL, g1 + .01, 560, 905, 1.08, 1.7, 'sine.inOut', 0);
  GM.now((t) => GM.kidFace(t, 'kb', 0, { eyes: 1.6, pupil: .45, look: [1, 0], mouth: 'o', worry: 1, sweat: 1, browY: -10 }, .01));
  GM.shake(tl, '#cam-blanket svg', g1, .3, 10);
  tl.fromTo(['#tearL', '#tearR'], { drawSVG: '0%' }, { drawSVG: '100%', duration: .5, ease: 'power1.in' }, g1 + .15);
  tl.fromTo(['#dropL', '#dropR'], { y: 0, opacity: 1 }, { y: 120, opacity: 0, duration: .5, repeat: 2, ease: 'power1.in' }, g1 + .5);
  tl.set('#gu-mouth', { opacity: 0 }, g1);
  GM.talk(tl, '#guWob', g1 + .15, 1.35, 1.1);
  for (let i = 0; i < 3; i++) squash('#guSq', g1 + .25 + i * .45, .93, 1.05, .08);   // sobs
  GM.kidFace(tl, 'kb', g1 + .9, { eyes: 1.3, pupil: .7, look: [1, 0], mouth: 'scared', worry: 1, sweat: 1 });

  // ---------- SHOT 11 (g1+1.75 - END) he texts back "hi" -> sparkle eyes, the hug
  const s11 = g1 + 1.75;
  GM.cut(tl, s11, '#s-blanket', SC);
  GM.camTo(tl, BL, s11, 540, 880, 1.04, 0, 0, -2);
  GM.camTo(tl, BL, s11 + .01, 545, 885, 1.12, END - s11 - .02, 'power1.inOut', 0);
  tl.to('#bph', { y: -30, rotation: -8, svgOrigin: '300 1205', duration: .25, ease: 'back.out(2)' }, s11);
  tl.set('#fbHi', { opacity: 1 }, g1 + 1.95);
  tl.fromTo('#fbHi .bb', { scale: .2, transformOrigin: '90% 100%' }, { scale: 1, duration: .28, ease: 'back.out(3)' }, g1 + 1.95);
  tl.set(['#guTears', '#guWob', '#guBrows'], { opacity: 0 }, g1 + 2.1);
  tl.set(['#guSpark', '#guSmile'], { opacity: 1 }, g1 + 2.1);
  tl.fromTo('#guSpark', { scale: .3, transformOrigin: '50% 50%' }, { scale: 1.15, duration: .25, ease: 'back.out(3)' }, g1 + 2.1);
  tl.to(['#gu-blushL', '#gu-blushR'], { opacity: 1, scale: 1.6, transformOrigin: '50% 50%', duration: .2 }, g1 + 2.1);
  squash('#guSq', g1 + 2.1, 1.12, .92);
  tl.to('#bPink', { opacity: 1, duration: .3 }, g1 + 2.15);
  tl.set(['#hugArm', '#hugArmI'], { opacity: 1 }, g1 + 2.3);
  tl.fromTo(['#hugArm', '#hugArmI'], { drawSVG: '0%' }, { drawSVG: '100%', duration: .3, ease: 'power2.out' }, g1 + 2.3);
  tl.to('#guSq', { x: -60, duration: .3, ease: 'back.out(2)' }, g1 + 2.3);
  GM.kidFace(tl, 'kb', g1 + 2.35, { eyes: 1, look: [1, -.2], mouth: 'smile', worry: .8, sweat: 1, lid: .3 });
  squash('#kbSq', g1 + 2.35, .94, 1.06);
  tl.set('#hearts', { opacity: 1 }, g1 + 2.35);
  tl.fromTo('#hearts .ht', { opacity: 0, y: 40 }, { opacity: 1, y: -50, duration: .6, stagger: .08, ease: 'power2.out' }, g1 + 2.35);
  tl.to('#fbHi', { opacity: 0, duration: .2 }, g1 + 2.9);

  GM.animateUI(tl, EP);
  window.QA_EXEMPT = [];
  tl.seek(0);
})();
