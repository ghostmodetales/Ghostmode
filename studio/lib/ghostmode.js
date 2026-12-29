/* Ghostmode Studio library: mascots, sets, HUD, captions, finishing, outro.
   Everything is deterministic and seek-safe (GSAP timeline only; no Math.random, no Date, no network).
   Episodes call GM.* builders, then choreograph on GM.tl. */
(function () {
  const NS = 'http://www.w3.org/2000/svg';
  const GM = (window.GM = {});
  GM.W = 1080; GM.H = 1920;
  GM.COL = { white: 'c-white', red: 'c-red', yellow: 'c-yellow', ghost: 'c-ghost' };

  // seeded PRNG (mulberry32) for star fields, windows, bokeh
  GM.rng = function (seed) { let a = seed >>> 0; return function () { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
  GM.svg = function (w, h, inner, attrs) { return `<svg xmlns="${NS}" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" ${attrs || ''}>${inner}</svg>`; };
  GM.$ = (s) => document.querySelector(s);

  /* ------------------------------------------------------------------ MASCOT 1: the Ghostmode ghost
     Rounded hood body, scalloped hem, two dark oval eyes with glints, small oval mouth (the channel's ghost). */
  GM.ghost = function (p, opts) {
    opts = opts || {};
    const s = opts.s || 1;
    // local coords: head centre ~ (0,-120); hem at y +260
    const body = 'M-205,150 C-222,-60 -150,-300 0,-300 C150,-300 222,-60 205,150 ' +
      'Q171,215 137,150 Q103,215 68,150 Q34,215 0,150 Q-34,215 -68,150 Q-103,215 -137,150 Q-171,215 -205,150 Z';
    return `
    <g id="${p}">
      <defs>
        <radialGradient id="${p}-bg" cx="40%" cy="30%" r="80%"><stop offset="0" stop-color="#ffffff"/><stop offset=".55" stop-color="#dcefff"/><stop offset="1" stop-color="#8fb8e6"/></radialGradient>
        <linearGradient id="${p}-rim" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#ffb347"/><stop offset=".35" stop-color="#ff7a3c" stop-opacity=".0"/></linearGradient>
        <radialGradient id="${p}-eye" cx="50%" cy="40%" r="60%"><stop offset="0" stop-color="#2a3360"/><stop offset="1" stop-color="#0b0f24"/></radialGradient>
        <radialGradient id="${p}-glow" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#bff4ff" stop-opacity=".95"/><stop offset="1" stop-color="#5fd8ff" stop-opacity="0"/></radialGradient>
        <filter id="${p}-soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="18"/></filter>
      </defs>
      <g id="${p}-float">
        <ellipse cx="0" cy="-40" rx="300" ry="340" fill="#7fd6ff" opacity=".22" filter="url(#${p}-soft)"/>
        <g id="${p}-arm"><path d="M${(opts.armX||300)<0?-150:150},-10 C${(opts.armX||300)<0?-230:230},0 ${(opts.armX||300)<0?-260:260},60 ${opts.armX || 300},${opts.armY || 70}" stroke="#e9f5ff" stroke-width="54" stroke-linecap="round" fill="none"/>
          <circle cx="${opts.armX || 300}" cy="${opts.armY || 70}" r="30" fill="#f4faff"/></g>
        <path id="${p}-body" d="${body}" fill="url(#${p}-bg)" stroke="#29406a" stroke-width="7"/>
        <path id="${p}-rim" d="${body}" fill="url(#${p}-rim)" opacity=".0" style="mix-blend-mode:screen"/>
        <path d="M-120,-230 C-90,-275 -30,-290 20,-284" stroke="#ffffff" stroke-width="16" stroke-linecap="round" fill="none" opacity=".85"/>
        <g id="${p}-face">
          <rect data-qa="face" data-qa-name="${p}-face" x="-115" y="-185" width="230" height="170" fill="none"/>
          <g id="${p}-eyeglow" opacity="0"><ellipse cx="-62" cy="-120" rx="70" ry="80" fill="url(#${p}-glow)"/><ellipse cx="62" cy="-120" rx="70" ry="80" fill="url(#${p}-glow)"/></g>
          <g id="${p}-eyes">
            <g id="${p}-eyeL"><ellipse cx="-62" cy="-120" rx="30" ry="42" fill="url(#${p}-eye)"/><circle cx="-72" cy="-136" r="9" fill="#fff"/><circle cx="-54" cy="-104" r="4" fill="#fff" opacity=".7"/></g>
            <g id="${p}-eyeR"><ellipse cx="62" cy="-120" rx="30" ry="42" fill="url(#${p}-eye)"/><circle cx="52" cy="-136" r="9" fill="#fff"/><circle cx="70" cy="-104" r="4" fill="#fff" opacity=".7"/></g>
          </g>
          <g id="${p}-lids" opacity="0"><path d="M-100,-150 L-24,-128 L-24,-170 L-100,-170Z M100,-150 L24,-128 L24,-170 L100,-170Z" fill="#dcefff"/></g>
          <ellipse id="${p}-blushL" cx="-110" cy="-62" rx="26" ry="12" fill="#ff8fb1" opacity=".35"/><ellipse id="${p}-blushR" cx="110" cy="-62" rx="26" ry="12" fill="#ff8fb1" opacity=".35"/>
          <ellipse id="${p}-mouth" cx="0" cy="-48" rx="16" ry="9" fill="#141a36"/>
          <g id="${p}-grin" opacity="0">
            <path d="M-118,-70 Q0,40 118,-70 Q0,-10 -118,-70Z" fill="#0b0f24"/>
            <path d="M-96,-58 l14,22 l14,-16 l14,24 l14,-20 l14,24 l14,-22 l14,24 l14,-20 l14,22 l14,-18 l14,18 Q0,-12 -96,-58Z" fill="#f4faff"/>
          </g>
        </g>
      </g>
    </g>`;
  };

  /* ------------------------------------------------------------------ MASCOT 2: the hoodie kid (blue hoodie, brown hair) */
  GM.kid = function (p) {
    const eye = (id, cx, big) => `
      <g id="${p}-${id}">
        <clipPath id="${p}-${id}-clip"><ellipse cx="${cx}" cy="0" rx="${big ? 25 : 21}" ry="${big ? 30 : 26}"/></clipPath>
        <ellipse cx="${cx}" cy="0" rx="${big ? 25 : 21}" ry="${big ? 30 : 26}" fill="#fff" stroke="#2b1a12" stroke-width="4"/>
        <g clip-path="url(#${p}-${id}-clip)">
          <g id="${p}-${id}-pupil"><circle cx="${cx - 4}" cy="2" r="${big ? 15 : 13}" fill="#2f6fe0"/><circle cx="${cx - 4}" cy="2" r="${big ? 8 : 7}" fill="#0a0d1c"/><circle cx="${cx - 9}" cy="-5" r="5" fill="#fff"/></g>
          <rect id="${p}-${id}-lid" class="lid" x="${cx - 30}" y="-34" width="60" height="68" fill="#f2b893"/>
        </g>
      </g>`;
    return `
    <g id="${p}">
      <defs>
        <radialGradient id="${p}-skin" cx="38%" cy="35%" r="75%"><stop offset="0" stop-color="#ffe3cc"/><stop offset="1" stop-color="#eba882"/></radialGradient>
        <linearGradient id="${p}-hair" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a5632f"/><stop offset="1" stop-color="#5a3016"/></linearGradient>
        <linearGradient id="${p}-hood" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a8bff"/><stop offset="1" stop-color="#1747b8"/></linearGradient>
      </defs>
      <g id="${p}-body">
        <ellipse cx="45" cy="70" rx="125" ry="118" fill="#1c4fc4"/>
        <path d="M-150,420 C-160,250 -130,150 -40,120 L70,120 C150,150 170,250 160,420Z" fill="url(#${p}-hood)" stroke="#0e2a70" stroke-width="6"/>
        <path d="M-40,120 Q15,170 70,120" fill="#0e2a70" opacity=".5"/>
        <path d="M-20,140 l-6,95 M30,140 l6,95" stroke="#f4f6ff" stroke-width="7" stroke-linecap="round"/>
        <circle cx="-26" cy="238" r="8" fill="#f4f6ff"/><circle cx="36" cy="238" r="8" fill="#f4f6ff"/>
        <path d="M-150,250 L160,250" stroke="#0e2a70" stroke-width="3" opacity=".35"/>
        <path d="M-60,120 L160,420" stroke="#2b2b33" stroke-width="22" opacity=".85"/>
      </g>
      <g id="${p}-head">
        <ellipse cx="80" cy="5" rx="21" ry="30" fill="url(#${p}-skin)" stroke="#2b1a12" stroke-width="4"/>
        <circle cx="0" cy="0" r="98" fill="url(#${p}-skin)" stroke="#2b1a12" stroke-width="5"/>
        <rect data-qa="face" data-qa-name="${p}-face" x="-100" y="-110" width="205" height="205" fill="none"/>
        <ellipse cx="-58" cy="46" rx="22" ry="12" fill="#ff7f8f" opacity=".45"/><ellipse cx="30" cy="50" rx="18" ry="10" fill="#ff7f8f" opacity=".35"/>
        <path d="M-102,-10 C-110,-90 -40,-130 20,-118 C80,-110 112,-60 100,-8 C80,-40 60,-60 30,-62 C10,-40 -30,-40 -50,-58 C-60,-30 -80,-20 -102,-10Z" fill="url(#${p}-hair)" stroke="#2b1a12" stroke-width="5"/>
        <path d="M-60,-92 C-30,-110 10,-112 40,-100" stroke="#d48a4c" stroke-width="9" stroke-linecap="round" fill="none" opacity=".8"/>
        <path d="M5,-118 l14,-28 l10,30Z" fill="#7a4420" stroke="#2b1a12" stroke-width="4"/>
        <g id="${p}-eyes" transform="translate(-6,6)">${eye('eyeN', -62, true)}${eye('eyeF', 0, false)}</g>
        <path id="${p}-browN" d="M-92,-40 Q-64,-52 -38,-44" stroke="#4a2a14" stroke-width="9" stroke-linecap="round" fill="none"/>
        <path id="${p}-browF" d="M-22,-46 Q2,-54 24,-44" stroke="#4a2a14" stroke-width="8" stroke-linecap="round" fill="none"/>
        <path d="M-40,22 q-12,14 2,18" stroke="#b9714f" stroke-width="5" fill="none" stroke-linecap="round"/>
        <g id="${p}-mouths">
          <path id="${p}-m-neutral" d="M-58,62 Q-36,70 -14,60" stroke="#5a1e1e" stroke-width="6" fill="none" stroke-linecap="round"/>
          <g id="${p}-m-o" opacity="0"><ellipse cx="-34" cy="66" rx="17" ry="22" fill="#4a1018" stroke="#2b1a12" stroke-width="4"/><ellipse cx="-34" cy="78" rx="10" ry="6" fill="#ff6f7f"/></g>
          <path id="${p}-m-scared" opacity="0" d="M-64,68 q8,-10 16,0 q8,10 16,0 q8,-10 16,0 q8,10 14,0" stroke="#5a1e1e" stroke-width="6" fill="none" stroke-linecap="round"/>
          <path id="${p}-m-smile" opacity="0" d="M-60,58 Q-36,82 -10,58" stroke="#5a1e1e" stroke-width="6" fill="none" stroke-linecap="round"/>
        </g>
        <path id="${p}-sweat" opacity="0" d="M96,-50 q14,26 0,34 q-14,-8 0,-34Z" fill="#9fe6ff" stroke="#2b6fa0" stroke-width="3"/>
      </g>
      <g id="${p}-arm"><path d="M-90,170 C-150,230 -170,300 -170,330" stroke="#2a73ef" stroke-width="58" stroke-linecap="round" fill="none"/>
        <circle id="${p}-hand" cx="-170" cy="340" r="30" fill="url(#${p}-skin)" stroke="#2b1a12" stroke-width="4"/></g>
    </g>`;
  };

  GM.rigKid = function (tl, p) { tl.set([`#${p}-eyeN-lid`, `#${p}-eyeF-lid`], { scaleY: .001, transformOrigin: '50% 0%' }, 0); };
  // expression presets for the kid (seek-safe: all via tl.to/set)
  GM.kidFace = function (tl, p, t, f, d) {
    d = d === undefined ? .18 : d;
    const mouths = ['neutral', 'o', 'scared', 'smile'];
    mouths.forEach((m) => tl.to(`#${p}-m-${m}`, { opacity: m === (f.mouth || 'neutral') ? 1 : 0, duration: .08 }, t));
    const eyeS = f.eyes || 1, lid = f.lid || 0, look = f.look || [0, 0];
    tl.to([`#${p}-eyeN`, `#${p}-eyeF`], { scale: eyeS, transformOrigin: '50% 50%', duration: d, ease: 'back.out(3)' }, t);
    tl.to([`#${p}-eyeN-pupil`, `#${p}-eyeF-pupil`], { x: look[0] * 9, y: look[1] * 9, scale: f.pupil || 1, transformOrigin: '50% 50%', duration: d }, t);
    tl.to([`#${p}-eyeN-lid`, `#${p}-eyeF-lid`], { scaleY: Math.max(lid, .001), transformOrigin: '50% 0%', duration: f.lidDur || d }, t);
    tl.to(`#${p}-browN`, { rotation: f.worry ? 18 * f.worry : 0, y: f.browY || 0, transformOrigin: '100% 50%', duration: d }, t);
    tl.to(`#${p}-browF`, { rotation: f.worry ? -16 * f.worry : 0, y: f.browY || 0, transformOrigin: '0% 50%', duration: d }, t);
    tl.to(`#${p}-sweat`, { opacity: f.sweat ? 1 : 0, duration: .15 }, t);
  };
  GM.kidBlink = function (tl, p, t) {
    tl.to([`#${p}-eyeN-lid`, `#${p}-eyeF-lid`], { scaleY: 1, transformOrigin: '50% 0%', duration: .06, yoyo: true, repeat: 1 }, t);
  };
  GM.talk = function (tl, sel, t0, dur, amp) {   // mouth flaps for a voice line (deterministic pattern)
    const n = Math.max(2, Math.floor(dur / .11));
    for (let i = 0; i < n; i++) tl.to(sel, { scaleY: 1 + (amp || 1.6) * (.5 + .5 * Math.sin(i * 2.3)), transformOrigin: '50% 50%', duration: .055, yoyo: true, repeat: 1, ease: 'sine.inOut' }, t0 + i * .11);
  };

  /* ------------------------------------------------------------------ parallax night outside (car moves left, world slides right) */
  GM.nightStrip = function (p, W, y0, y1, seed) {
    const r = GM.rng(seed || 7); let stars = '', city = '', trees = '', poles = '', rail = '', dashes = '';
    for (let i = 0; i < 90; i++) stars += `<circle cx="${(r() * W).toFixed(0)}" cy="${(y0 + r() * (y1 - y0) * .45).toFixed(0)}" r="${(1 + r() * 2.4).toFixed(1)}" fill="#fff" opacity="${(.4 + r() * .6).toFixed(2)}"/>`;
    for (let k = 0; k < 2; k++) for (let x = 0; x < W; x += 70 + r() * 60) {   // skyline (two copies for wrapping)
      const w = 60 + r() * 70, h = 90 + r() * 170, X = x + k * W; city += `<rect x="${X.toFixed(0)}" y="${(y1 - 150 - h).toFixed(0)}" width="${w.toFixed(0)}" height="${(h + 150).toFixed(0)}" fill="#1b1640"/>`;
      for (let wy = y1 - 140 - h; wy < y1 - 170; wy += 26) for (let wx = X + 10; wx < X + w - 12; wx += 20) if (r() < .32) city += `<rect x="${wx.toFixed(0)}" y="${wy.toFixed(0)}" width="9" height="12" fill="${r() < .7 ? '#ffd27a' : '#7fe0ff'}" opacity=".85"/>`;
    }
    for (let k = 0; k < 2; k++) for (let x = 0; x < W; x += 150) {
      const X = x + k * W, h = 220 + ((x * 37) % 120);
      trees += `<path d="M${X - 80},${y1 - 50} L${X},${y1 - 50 - h} L${X + 80},${y1 - 50}Z" fill="#0f1c2e"/><path d="M${X - 60},${y1 - 120} L${X},${y1 - 80 - h} L${X + 60},${y1 - 120}Z" fill="#14283c"/>`;
    }
    for (let k = 0; k < 2; k++) for (let x = 0; x < W; x += 700) {
      const X = x + k * W + 200;
      poles += `<rect x="${X - 9}" y="${y0 + 30}" width="18" height="${y1 - y0}" fill="#2a2c3e"/><path d="M${X},${y0 + 40} q-60,-10 -110,8" stroke="#2a2c3e" stroke-width="14" fill="none"/>
        <ellipse cx="${X - 112}" cy="${y0 + 52}" rx="40" ry="12" fill="#ffe2a8"/><ellipse cx="${X - 112}" cy="${y0 + 90}" rx="150" ry="120" fill="url(#${p}-lamp)"/>`;
    }
    for (let k = 0; k < 2; k++) for (let x = 0; x < W; x += 120) rail += `<rect x="${x + k * W}" y="${y1 - 70}" width="12" height="40" fill="#5a5f78"/>`;
    rail += `<rect x="0" y="${y1 - 74}" width="${2 * W}" height="12" fill="#8a90aa"/>`;
    for (let k = 0; k < 2; k++) for (let x = 0; x < W; x += 260) dashes += `<rect x="${x + k * W}" y="${y1 - 22}" width="130" height="8" fill="#ffd27a" opacity=".8"/>`;
    return `
      <defs>
        <linearGradient id="${p}-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#140b3a"/><stop offset=".6" stop-color="#2b1b6e"/><stop offset="1" stop-color="#5a2a7a"/></linearGradient>
        <radialGradient id="${p}-lamp" cx="50%" cy="30%" r="60%"><stop offset="0" stop-color="#ffd08a" stop-opacity=".75"/><stop offset="1" stop-color="#ff9a3c" stop-opacity="0"/></radialGradient>
        <radialGradient id="${p}-moon" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#fff8e1"/><stop offset=".25" stop-color="#ffe9b0" stop-opacity=".9"/><stop offset="1" stop-color="#ffcf7a" stop-opacity="0"/></radialGradient>
      </defs>
      <rect x="-400" y="${y0}" width="${W + 800}" height="${y1 - y0}" fill="url(#${p}-sky)"/>
      <g id="${p}-stars">${stars}</g>
      <circle cx="${W * .78}" cy="${y0 + 140}" r="190" fill="url(#${p}-moon)"/><circle cx="${W * .78}" cy="${y0 + 140}" r="62" fill="#fff6dc"/>
      <circle cx="${W * .78 + 18}" cy="${y0 + 128}" r="12" fill="#efe0b8"/><circle cx="${W * .78 - 20}" cy="${y0 + 160}" r="8" fill="#efe0b8"/>
      <g id="${p}-city">${city}</g>
      <g id="${p}-trees">${trees}</g>
      <rect x="-400" y="${y1 - 60}" width="${W + 800}" height="60" fill="#151726"/>
      <g id="${p}-rail">${rail}</g>
      <g id="${p}-dashes">${dashes}</g>
      <g id="${p}-poles">${poles}</g>`;
  };
  GM.scroll = function (tl, sel, W, speed, dur) {  // seamless wrap: x goes 0..W then wraps (seek-safe)
    tl.fromTo(sel, { x: -W }, { x: -W + speed * dur, duration: dur, ease: 'none', modifiers: { x: gsap.utils.unitize(gsap.utils.wrap(-W, 0)) } }, 0);
  };

  /* ------------------------------------------------------------------ HUD, captions, finishing, outro */
  // countdown icons (viewBox -50..50)
  GM.ICONS = {
    chat: '<path d="M-38,-30 H38 Q46,-30 46,-22 V14 Q46,22 38,22 H-6 L-26,40 L-22,22 H-38 Q-46,22 -46,14 V-22 Q-46,-30 -38,-30Z" fill="#fff" stroke="#000" stroke-width="6"/><circle cx="-20" cy="-4" r="6"/><circle cx="0" cy="-4" r="6"/><circle cx="20" cy="-4" r="6"/>',
    block: '<circle r="40" fill="#fff" stroke="#000" stroke-width="6"/><circle r="28" fill="none" stroke="#ff2d4a" stroke-width="12"/><path d="M-20,20 L20,-20" stroke="#ff2d4a" stroke-width="12"/>',
    power: '<circle r="40" fill="#fff" stroke="#000" stroke-width="6"/><path d="M-17,-15 A24,24 0 1 0 17,-15" fill="none" stroke="#ff8a1e" stroke-width="10" stroke-linecap="round"/><path d="M0,-30 V0" stroke="#ff8a1e" stroke-width="10" stroke-linecap="round"/>',
    camera: '<rect x="-44" y="-26" width="88" height="62" rx="12" fill="#fff" stroke="#000" stroke-width="6"/><rect x="-18" y="-38" width="36" height="16" rx="5" fill="#fff" stroke="#000" stroke-width="5"/><circle cy="5" r="19" fill="#3fb6ff" stroke="#000" stroke-width="6"/>',
    read: '<circle r="40" fill="#fff" stroke="#000" stroke-width="6"/><path d="M-30,2 L-16,16 L8,-12 M-6,6 L4,16 L28,-12" fill="none" stroke="#b06cff" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>'
  };
  GM.buildUI = function (EP) {
    const root = GM.$('#ui');
    if (EP.format === 'story') {               // 2-part horror story: hook -> part badge -> PART 2 TOMORROW card
      root.innerHTML = `
      <div id="hook" class="hud" data-qa="hud"><div class="l1">${EP.hook_title[0]}</div><div class="l2">${EP.hook_title[1]}</div></div>
      <div id="pill" class="hud" data-qa="hud">${EP.badge}</div>
      <div id="captions">${EP.captions.map((c, i) => `<div class="cap" id="cap${i}" data-qa="caption">${c.words.map((w, j) => `<span class="w ${GM.COL[w.c]}" id="cap${i}w${j}" style="font-size:${c.size}px">${w.w}</span>`).join('')}</div>`).join('')}</div>
      <div id="black"></div>
      <div id="outro" class="story">
        <div class="dim"></div>
        <div class="p2">${EP.outro.headline}</div>
        <div class="q">${EP.outro.question}</div>
        <div class="follow">FOLLOW <b>${EP.outro.handle}</b><div class="sub">${EP.outro.follow_sub}</div></div>
      </div>`;
      return;
    }
    if (EP.board_style === 'big') {            // one huge colour-coded badge per entry, its own icon; no small text, no pips
      root.innerHTML = `
      <div id="hook" class="hud" data-qa="hud"><div class="l1">${EP.hook_title[0]}</div><div class="l2">${EP.hook_title[1]}</div></div>
      <div id="board" class="hud big" data-qa="hud">${EP.rows.map((r) => `<div class="now brow" id="now${r.n}" style="--c:${r.color || '#ffd23f'};visibility:hidden">
        <div class="bnum">#${r.n}</div><svg class="bico" viewBox="-50 -50 100 100">${GM.ICONS[r.icon] || ''}</svg><div class="blab">${r.label}</div></div>`).join('')}</div>
      <div id="captions">${EP.captions.map((c, i) => `<div class="cap" id="cap${i}" data-qa="caption">${c.words.map((w, j) => `<span class="w ${GM.COL[w.c]}" id="cap${i}w${j}" style="font-size:${c.size}px">${w.w}</span>`).join('')}</div>`).join('')}</div>
      <div id="outro" class="${EP.outro.like_html ? 'send' : ''}">
        <div class="dim"></div>
        <div class="like">${EP.outro.like_html || "LIKE <b>IF YOU'D DO #1</b>"}</div>
        <svg class="heart" viewBox="-60 -55 120 110">${EP.outro.like_html ? '<path d="M-52,-4 L50,-46 L22,46 L4,12Z" fill="#3fb6ff" stroke="#fff" stroke-width="6" stroke-linejoin="round"/><path d="M4,12 L50,-46" stroke="#fff" stroke-width="5"/>' : '<path d="M0,48 C-90,-6 -40,-70 0,-26 C40,-70 90,-6 0,48Z" fill="#ff2d4a" stroke="#fff" stroke-width="6"/>'}</svg>
        <div class="card"><div class="t1">TOMORROW:</div><div class="t2">${EP.outro.tomorrow}</div></div>
        <div class="follow">FOLLOW <b>${EP.outro.handle}</b></div>
      </div>`;
      return;
    }
    let pips = ''; [5, 4, 3, 2, 1].forEach((n) => (pips += `<div class="pip" id="pip${n}">#${n}</div>`));
    root.innerHTML = `
      <div id="hook" class="hud" data-qa="hud"><div class="l1">${EP.hook_title[0]}</div><div class="l2">${EP.hook_title[1]}</div></div>
      <div id="board" class="hud" data-qa="hud"><div class="title">${EP.board_title}</div><div class="badge">${EP.badge}</div>
        <div class="pips">${pips}</div>${EP.rows.map((r) => `<div class="now" id="now${r.n}" style="visibility:hidden"><span class="num">#${r.n}</span><span class="lab">${r.label}</span></div>`).join('')}</div>
      <div id="captions">${EP.captions.map((c, i) => `<div class="cap" id="cap${i}" data-qa="caption">${c.words.map((w, j) => `<span class="w ${GM.COL[w.c]}" id="cap${i}w${j}" style="font-size:${c.size}px">${w.w}</span>`).join('')}</div>`).join('')}</div>
      <div id="outro" class="${EP.outro.like_html ? 'send' : ''}">
        <div class="dim"></div>
        <div class="like">${EP.outro.like_html || "LIKE <b>IF YOU'D DO #1</b>"}</div>
        ${EP.outro.like_html ? '<svg class="heart" viewBox="-60 -55 120 110"><path d="M-52,-4 L50,-46 L22,46 L4,12Z" fill="#3fb6ff" stroke="#fff" stroke-width="6" stroke-linejoin="round"/><path d="M4,12 L50,-46" stroke="#fff" stroke-width="5"/></svg>'
          : '<svg class="heart" viewBox="-60 -55 120 110"><path d="M0,48 C-90,-6 -40,-70 0,-26 C40,-70 90,-6 0,48Z" fill="#ff2d4a" stroke="#fff" stroke-width="6"/></svg>'}
        <div class="card"><div class="t1">TOMORROW:</div><div class="t2">${EP.outro.tomorrow}</div></div>
        <div class="follow">FOLLOW <b>${EP.outro.handle}</b></div>
      </div>`;
  };

  GM.animateUI = function (tl, EP) {
    const B0 = 1.9;
    if (EP.format === 'story') { GM.animateStoryUI(tl, EP); return; }
    // hook title: on screen from frame 0, punch + pulse, hands over to the board
    tl.set('#hook', { autoAlpha: 1 }, 0);
    tl.fromTo('#hook .l2', { scale: 1.0 }, { scale: 1.06, duration: .45, yoyo: true, repeat: 3, ease: 'sine.inOut', transformOrigin: '50% 50%' }, 0);
    tl.to('#hook', { autoAlpha: 0, y: -40, duration: .25, ease: 'power2.in' }, B0 - .05);
    tl.fromTo('#board', { autoAlpha: 0, y: -280 }, { autoAlpha: 1, y: 0, duration: .4, ease: 'back.out(1.6)' }, B0);
    if (EP.board_style === 'big') {            // slam in big and tilted, settle, icon spins; previous badge flies out
      tl.fromTo('#board', { autoAlpha: 0 }, { autoAlpha: 1, duration: .01 }, B0);
      EP.rows.forEach((r, i) => {
        const next = EP.rows[i + 1], el = `#now${r.n}`;
        tl.set(el, { autoAlpha: 1 }, r.t);
        tl.fromTo(el, { scale: 1.9, rotation: -9, y: 60, transformOrigin: '30% 50%' }, { scale: 1, rotation: -2, y: 0, duration: .32, ease: 'back.out(2.2)' }, r.t);
        tl.to(el, { rotation: 0, duration: .5, ease: 'elastic.out(1,.4)' }, r.t + .32);
        tl.fromTo(`${el} .bico`, { rotation: -200, scale: 0, transformOrigin: '50% 50%' }, { rotation: 0, scale: 1, duration: .45, ease: 'back.out(2)' }, r.t + .1);
        tl.fromTo(`${el} .bnum`, { scale: 1 }, { scale: 1.12, duration: .12, yoyo: true, repeat: 1, ease: 'sine.inOut', transformOrigin: '50% 60%' }, r.t + .32);
        if (next) tl.to(el, { autoAlpha: 0, x: -160, duration: .14, ease: 'power2.in' }, next.t - .14);
      });
      tl.to('#board', { autoAlpha: 0, duration: .2 }, EP.END);
    } else EP.rows.forEach((r, i) => {
      const next = EP.rows[i + 1];
      tl.set(`#now${r.n}`, { autoAlpha: 1 }, r.t);
      tl.fromTo(`#now${r.n}`, { x: -60, scale: .85 }, { x: 0, scale: 1, duration: .3, ease: 'back.out(2)', transformOrigin: '0% 50%' }, r.t);
      if (next) tl.set(`#now${r.n}`, { autoAlpha: 0 }, next.t);
      tl.to(`#pip${r.n}`, { backgroundColor: '#ffd23f', color: '#111', borderColor: '#ffd23f', scale: 1.15, duration: .2 }, r.t);
      tl.to(`#pip${r.n}`, { scale: 1, duration: .2 }, r.t + .2);
    });
    tl.to('#board', { autoAlpha: 0, duration: .2 }, EP.END);
    // captions: chunk visible t0..t1, each word pops on its own time
    EP.captions.forEach((c, i) => {
      if (c.t0 < 1 / 30) gsap.set(`#cap${i}`, { autoAlpha: 1 }); else tl.set(`#cap${i}`, { autoAlpha: 1 }, c.t0);
      tl.set(`#cap${i}`, { autoAlpha: 0 }, c.t1);
      c.words.forEach((w, j) => {
        if (w.t < 1 / 30) return;                         // frame-1 words are already on screen (readable hook)
        tl.fromTo(`#cap${i}w${j}`, { scale: .55, opacity: 0, y: 24 }, { scale: 1, opacity: 1, y: 0, duration: .16, ease: 'back.out(3)' }, Math.max(c.t0, w.t));
      });
    });
    // outro stack (<= 2.5 s): 0 / 0.55 / 1.1 + pulse + micro zoom
    const E = EP.END;
    tl.set('#outro', { autoAlpha: 1 }, E);
    tl.fromTo('#outro .dim', { opacity: 0 }, { opacity: 1, duration: .2 }, E);
    tl.fromTo('#outro .like', { scale: .4, opacity: 0 }, { scale: 1, opacity: 1, duration: .22, ease: 'back.out(2.5)' }, E);
    tl.fromTo('#outro .heart', { scale: 0 }, { scale: 1, duration: .25, ease: 'back.out(3)' }, E + .15);
    tl.to('#outro .heart', { scale: 1.12, duration: .22, yoyo: true, repeat: 5, ease: 'sine.inOut' }, E + .4);
    tl.fromTo('#outro .card', { scale: .3, opacity: 0 }, { scale: 1, opacity: 1, duration: .22, ease: 'back.out(2)' }, E + .55);
    tl.fromTo('#outro .follow', { scale: 1.6, opacity: 0 }, { scale: 1, opacity: 1, duration: .2, ease: 'power3.out' }, E + 1.1);
    tl.to('#outro .follow', { scale: 1.06, duration: .2, yoyo: true, repeat: 3, ease: 'sine.inOut' }, E + 1.35);
    tl.fromTo('#stage', { scale: 1 }, { scale: 1.06, duration: EP.OUTRO, ease: 'none' }, E);
  };

  GM.animateCaptions = function (tl, EP) {
    EP.captions.forEach((c, i) => {
      if (c.t0 < 1 / 30) gsap.set(`#cap${i}`, { autoAlpha: 1 }); else tl.set(`#cap${i}`, { autoAlpha: 1 }, c.t0);
      tl.set(`#cap${i}`, { autoAlpha: 0 }, c.t1);
      c.words.forEach((w, j) => {
        if (w.t < 1 / 30) return;
        tl.fromTo(`#cap${i}w${j}`, { scale: .55, opacity: 0, y: 24 }, { scale: 1, opacity: 1, y: 0, duration: .16, ease: 'back.out(3)' }, Math.max(c.t0, w.t));
      });
    });
  };
  GM.animateStoryUI = function (tl, EP) {
    const H = EP.hook_until || 2.4, E = EP.END;
    gsap.set('#hook', { autoAlpha: 1 });
    tl.fromTo('#hook .l2', { scale: 1.0 }, { scale: 1.06, duration: .45, yoyo: true, repeat: 3, ease: 'sine.inOut', transformOrigin: '50% 50%' }, 0);
    tl.to('#hook', { autoAlpha: 0, y: -40, duration: .25, ease: 'power2.in' }, H - .05);
    tl.fromTo('#pill', { autoAlpha: 0, x: -200 }, { autoAlpha: 1, x: 0, duration: .35, ease: 'back.out(1.8)' }, H);
    tl.to('#pill', { autoAlpha: 0, duration: .15 }, E);
    GM.animateCaptions(tl, EP);
    tl.set('#outro', { autoAlpha: 1 }, E);
    if (EP.OUTRO <= 1.5) {   // compact end card (Case Files 2026-12-29): everything lands in 0.2 s, holds, then the loop tail
      tl.fromTo('#outro .dim', { opacity: 0 }, { opacity: 1, duration: .12 }, E);
      tl.fromTo('#outro .p2', { scale: .5, opacity: 0 }, { scale: 1, opacity: 1, duration: .16, ease: 'back.out(2.5)' }, E);
      tl.fromTo('#outro .q', { scale: .4, opacity: 0 }, { scale: 1, opacity: 1, duration: .16, ease: 'back.out(2)' }, E + .06);
      tl.fromTo('#outro .follow', { scale: 1.4, opacity: 0 }, { scale: 1, opacity: 1, duration: .16, ease: 'power3.out' }, E + .12);
      tl.fromTo('#stage', { scale: 1 }, { scale: 1.04, duration: EP.OUTRO, ease: 'none' }, E);
      return;
    }
    tl.fromTo('#outro .dim', { opacity: 0 }, { opacity: 1, duration: .2 }, E);
    tl.fromTo('#outro .p2', { scale: .4, opacity: 0 }, { scale: 1, opacity: 1, duration: .22, ease: 'back.out(2.5)' }, E);
    tl.fromTo('#outro .q', { scale: .3, opacity: 0 }, { scale: 1, opacity: 1, duration: .25, ease: 'back.out(2)' }, E + .45);
    tl.to('#outro .q', { scale: 1.05, duration: .22, yoyo: true, repeat: 3, ease: 'sine.inOut' }, E + .75);
    tl.fromTo('#outro .follow', { scale: 1.6, opacity: 0 }, { scale: 1, opacity: 1, duration: .2, ease: 'power3.out' }, E + 1.0);
    tl.to('#outro .follow', { scale: 1.06, duration: .2, yoyo: true, repeat: 3, ease: 'sine.inOut' }, E + 1.25);
    tl.fromTo('#stage', { scale: 1 }, { scale: 1.06, duration: EP.OUTRO, ease: 'none' }, E);
  };

  GM.buildFX = function () {
    GM.$('#fxlayer').innerHTML = `
      <div class="fx" id="grade"></div><div class="fx" id="leak"></div><div class="fx" id="vignette"></div>
      <svg class="fx" id="grain" width="540" height="960" style="transform:scale(2);transform-origin:0 0"><filter id="gn" x="0" y="0" width="100%" height="100%"><feTurbulence id="turb" type="fractalNoise" baseFrequency=".85" numOctaves="1" seed="1"/><feColorMatrix type="saturate" values="0"/></filter><rect width="540" height="960" filter="url(#gn)"/></svg>
      <div class="fx" id="flash"></div><div class="fx" id="redflash"></div>`;
  };
  GM.animateFX = function (tl, DUR) {
    const o = { v: 1 }, turb = GM.$('#turb');
    tl.to(o, { v: 1 + Math.round(DUR * 30), duration: DUR, ease: 'none', onUpdate: () => turb.setAttribute('seed', String(Math.floor(o.v))) }, 0);
  };
  GM.flash = function (tl, t, sel, peak, dur) { tl.set(sel || '#flash', { opacity: peak || .8 }, t); tl.to(sel || '#flash', { opacity: 0, duration: dur || .35, ease: 'power2.out' }, t + .001); };
  GM.shake = function (tl, sel, t, dur, amp) {
    const n = Math.round(dur / .04);
    for (let i = 0; i < n; i++) { const k = 1 - i / n; tl.to(sel, { x: `+=${(Math.sin(i * 7.1) * amp * k).toFixed(1)}`, y: `+=${(Math.cos(i * 5.3) * amp * k).toFixed(1)}`, duration: .02, yoyo: true, repeat: 1, ease: 'none' }, t + i * .04); }
  };
  // hard cut to a scene + camera key (cx, cy, zoom) in that scene's world; the point lands on the visual centre (540, 810)
  GM.camTo = function (tl, camSel, t, cx, cy, z, dur, ease, rot) {
    // rotate about the framed point (cx,cy), not the world origin: screen = (540,810) + R*z*(p - c)
    const r = (rot || 0) * Math.PI / 180, rx = Math.cos(r) * cx - Math.sin(r) * cy, ry = Math.sin(r) * cx + Math.cos(r) * cy;
    const v = { x: 540 - rx * z, y: 810 - ry * z, scale: z, rotation: rot || 0 };
    if (!dur) tl.set(camSel, v, t); else tl.to(camSel, Object.assign(v, { duration: dur, ease: ease || 'power2.inOut' }), t);
  };
  GM.now = function (fn) { const t = gsap.timeline({ paused: true }); fn(t); t.progress(1); };   // apply a state immediately (frame 0)
  GM.cuts = [];
  GM.cut = function (tl, t, show, scenes) { GM.cuts.push(t); scenes.forEach((s) => tl.set(s, { visibility: s === show ? 'visible' : 'hidden' }, t)); };
})();
