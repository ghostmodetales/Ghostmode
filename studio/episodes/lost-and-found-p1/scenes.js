/* Story #34, Part 1: "Don't open the lost and found. Tomorrow, you're in it." */
(function () {
  gsap.registerPlugin(CustomEase);
  const EP = window.EP, TL = EP.TL, END = EP.END, DUR = EP.DUR, $ = GM.$;
  const tl = gsap.timeline({ paused: true });
  window.__timelines = window.__timelines || {};
  window.__timelines.main = tl;
  const SC = ['#s-hall', '#s-tag'];
  const { b1, b2, b3, b4, b5 } = TL;
  const r = GM.rng(34);

  /* ====================================================== SET 1: school hallway after the last bell (world = screen space) */
  const VP = [540, 760];                                    // vanishing point
  const lerp = (a, b, f) => a + (b - a) * f;
  const depth = [1, .62, .4, .27, .19, .14, .105];         // perspective spacing, near -> far
  // a point on the left/right wall at depth f (1 = camera plane x=-260 / 1340, 0 = back wall x=400 / 680), height row y0 (near) -> y1 (far)
  const L = (f, yNear, yFar) => [lerp(400, -260, f), lerp(yFar, yNear, f)];
  const R = (f, yNear, yFar) => [lerp(680, 1340, f), lerp(yFar, yNear, f)];
  const P = (pts) => pts.map((p) => p.map((v) => v.toFixed(1)).join(',')).join(' ');
  let lockers = '';
  for (let i = 0; i < depth.length - 1; i++) {
    const f0 = depth[i], f1 = depth[i + 1];
    [['L', L, i % 2 ? '#139a8f' : '#1fc2b3', '#0b5e57'], ['R', R, i % 2 ? '#c93a33' : '#ec4b40', '#7a1f1b']].forEach(([s, fn, col, dark]) => {
      const q = [fn(f0, 160, 600), fn(f1, 160, 600), fn(f1, 2240, 990), fn(f0, 2240, 990)];
      lockers += `<polygon points="${P(q)}" fill="${col}" stroke="${dark}" stroke-width="${(10 * f0).toFixed(1)}"/>`;
      for (let v = 0; v < 3; v++) {                         // vent slots
        const fy = .18 + v * .05, a = [lerp(q[0][0], q[1][0], .2), lerp(q[0][1], q[3][1], fy)], b = [lerp(q[0][0], q[1][0], .8), lerp(q[1][1], q[2][1], fy)];
        lockers += `<line x1="${a[0].toFixed(1)}" y1="${a[1].toFixed(1)}" x2="${b[0].toFixed(1)}" y2="${b[1].toFixed(1)}" stroke="${dark}" stroke-width="${(8 * f0).toFixed(1)}" stroke-linecap="round"/>`;
      }
      const h = [lerp(q[0][0], q[1][0], .78), lerp(lerp(q[0][1], q[3][1], .45), lerp(q[1][1], q[2][1], .45), .78)];
      lockers += `<rect x="${(h[0] - 6 * f0).toFixed(1)}" y="${h[1].toFixed(1)}" width="${(12 * f0).toFixed(1)}" height="${(60 * f0).toFixed(1)}" rx="4" fill="#e9eef5" opacity=".85"/>`;
    });
  }
  // ceiling light panels (ids L0 near ... L4 far) + their floor pools
  let panels = '', pools = '';
  [.86, .58, .38, .25, .16].forEach((f, i) => {
    const y = lerp(560, -380, f), w = lerp(120, 760, f), h = lerp(16, 120, f), py = lerp(1000, 2150, f);
    panels += `<g id="L${i}"><rect x="${(540 - w / 2).toFixed(1)}" y="${y.toFixed(1)}" width="${w.toFixed(1)}" height="${h.toFixed(1)}" rx="${(h / 4).toFixed(1)}" fill="#fffbe6"/>
      <ellipse cx="540" cy="${(y + h / 2).toFixed(1)}" rx="${(w * .9).toFixed(1)}" ry="${(h * 2.4).toFixed(1)}" fill="url(#panelGlow)"/></g>`;
    pools += `<ellipse id="P${i}" cx="540" cy="${py.toFixed(1)}" rx="${(w * .62).toFixed(1)}" ry="${(h * 1.3).toFixed(1)}" fill="url(#poolG)"/>`;
  });
  const pack = (p, flip) => `
    <g id="${p}">
      <path d="M-70,-120 Q0,-160 70,-120 L84,110 Q0,140 -84,110Z" fill="url(#packG)" stroke="#0b2a6e" stroke-width="6"/>
      <path d="M-50,-10 L50,-10 L56,90 Q0,108 -56,90Z" fill="#2a63e0" stroke="#0b2a6e" stroke-width="5"/>
      <path d="M-50,-10 L50,-10" stroke="#ffd23f" stroke-width="6"/>
      <path d="M-30,-60 l20,10 M-36,-40 l26,8" stroke="#0b2a6e" stroke-width="4" stroke-linecap="round"/>
      <path d="M20,30 l18,22 M34,26 l10,30" stroke="#9fc0ff" stroke-width="5" stroke-linecap="round"/>
      <g id="${p}-key" transform="translate(${flip ? -40 : 40},-8)"><line x1="0" y1="0" x2="0" y2="34" stroke="#ddd" stroke-width="3"/>
        <path d="M-18,70 C-19,44 -10,34 0,34 C10,34 19,44 18,70 Q15,76 12,70 Q9,76 6,70 Q3,76 0,70 Q-3,76 -6,70 Q-9,76 -12,70 Q-15,76 -18,70Z" fill="#9fffb5" stroke="#1d6b34" stroke-width="3"/>
        <circle cx="-6" cy="50" r="3" fill="#123"/><circle cx="6" cy="50" r="3" fill="#123"/></g>
    </g>`;
  const hall = GM.svg(1080, 1920, `
    <defs>
      <linearGradient id="ceil" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d9d6c8"/><stop offset="1" stop-color="#8f8c84"/></linearGradient>
      <linearGradient id="floorG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6b5f7a"/><stop offset="1" stop-color="#2c2236"/></linearGradient>
      <linearGradient id="backG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a3550"/><stop offset="1" stop-color="#1d1a2c"/></linearGradient>
      <linearGradient id="packG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a8dff"/><stop offset="1" stop-color="#1a4bc0"/></linearGradient>
      <linearGradient id="binG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3d6fd6"/><stop offset="1" stop-color="#1c2f78"/></linearGradient>
      <radialGradient id="panelGlow" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#fff6cf" stop-opacity=".55"/><stop offset="1" stop-color="#fff6cf" stop-opacity="0"/></radialGradient>
      <radialGradient id="poolG" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#fff3c4" stop-opacity=".45"/><stop offset="1" stop-color="#fff3c4" stop-opacity="0"/></radialGradient>
      <radialGradient id="greenG" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#8dffc0" stop-opacity=".95"/><stop offset=".45" stop-color="#3bff9a" stop-opacity=".45"/><stop offset="1" stop-color="#3bff9a" stop-opacity="0"/></radialGradient>
      <radialGradient id="exitG" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#47ff7e" stop-opacity=".8"/><stop offset="1" stop-color="#47ff7e" stop-opacity="0"/></radialGradient>
      <clipPath id="binMouth"><rect x="-200" y="-400" width="1500" height="1630"/></clipPath>
    </defs>
    <polygon points="${P([[-300, -500], [1380, -500], [680, 560], [400, 560]])}" fill="url(#ceil)"/>
    <polygon points="${P([[400, 1000], [680, 1000], [1500, 2300], [-420, 2300]])}" fill="url(#floorG)"/>
    <g opacity=".35">${[...Array(9)].map((_, i) => { const f = i / 8; return `<line x1="${lerp(400, 680, f)}" y1="1000" x2="${lerp(-420, 1500, f)}" y2="2300" stroke="#1d1626" stroke-width="3"/>`; }).join('')}</g>
    ${pools}
    <rect x="400" y="560" width="280" height="440" fill="url(#backG)"/>
    <rect x="470" y="700" width="140" height="300" fill="#251f35" stroke="#120e1c" stroke-width="6"/><rect x="520" y="720" width="40" height="70" fill="#7fa0c8" opacity=".5"/>
    <ellipse cx="540" cy="660" rx="90" ry="40" fill="url(#exitG)"/><rect x="500" y="645" width="80" height="30" rx="5" fill="#0b3"/><text x="540" y="668" text-anchor="middle" font-family="GMDisplay" font-size="24" fill="#eaffea">EXIT</text>
    ${lockers}
    ${panels}
    <g id="clock" transform="translate(1000,420)"><circle r="78" fill="#fff" stroke="#1a1a24" stroke-width="12"/>
      ${[...Array(12)].map((_, i) => `<line x1="0" y1="-62" x2="0" y2="-52" stroke="#222" stroke-width="5" transform="rotate(${i * 30})"/>`).join('')}
      <line id="hourH" x1="0" y1="0" x2="0" y2="-34" stroke="#111" stroke-width="9" stroke-linecap="round" transform="rotate(${3 * 30 + 14 * .5})"/>
      <line id="minH" x1="0" y1="0" x2="0" y2="-56" stroke="#111" stroke-width="6" stroke-linecap="round" transform="rotate(${14 * 6})"/>
      <circle r="7" fill="#e33"/></g>
    <g id="sign" transform="translate(330,990) rotate(-2)"><rect x="-210" y="-58" width="420" height="116" rx="8" fill="#fbf7ea" stroke="#c8bfa4" stroke-width="4"/>
      <rect x="-40" y="-70" width="80" height="22" fill="#e8e2c4" opacity=".85" transform="rotate(4)"/>
      <text x="0" y="22" text-anchor="middle" font-family="GMDisplay" font-size="66" fill="#d8272f">LOST &amp; FOUND</text></g>
    <rect id="hallDark" x="-400" y="-500" width="1900" height="2900" fill="#05030d" opacity="0"/>
    <g id="kdW" transform="translate(800,1060)">
      <g id="ownPack" transform="translate(-160,235) rotate(-10) scale(1.05)">${pack('op', true)}</g>
      <g id="kdLean">${GM.kid('kd')}</g></g>
    <g id="pack3" opacity="0" transform="translate(585,1215) rotate(-12) scale(.92)">${pack('p3', false)}</g>
    <ellipse id="kidGreen" cx="760" cy="1180" rx="300" ry="340" fill="url(#greenG)" opacity="0" style="mix-blend-mode:screen"/>
    <g id="bin">
      <path d="M110,1235 L570,1235 L540,1520 L140,1520Z" fill="#14204f"/>
      <ellipse id="binGlow" cx="340" cy="1235" rx="300" ry="120" fill="url(#greenG)" style="mix-blend-mode:screen"/>
      <g clip-path="url(#binMouth)"><g id="pack2" transform="translate(330,1400)">${pack('p2', false)}</g>
        <g id="grab" transform="translate(330,1560) scale(1.45)">
          <path d="M-26,180 C-30,90 -26,30 -10,-10 L20,-10 C34,30 34,90 30,180Z" fill="#d6e2ea" stroke="#2c3a46" stroke-width="5"/>
          <path d="M-14,-6 C-34,-30 -40,-64 -34,-88 M-2,-10 C-6,-50 -4,-84 4,-104 M10,-10 C16,-48 22,-80 32,-96 M20,-4 C38,-24 50,-50 56,-66" stroke="#d6e2ea" stroke-width="20" stroke-linecap="round" fill="none"/>
          <path d="M-14,-6 C-34,-30 -40,-64 -34,-88 M-2,-10 C-6,-50 -4,-84 4,-104 M10,-10 C16,-48 22,-80 32,-96 M20,-4 C38,-24 50,-50 56,-66" stroke="#4d6070" stroke-width="3" fill="none"/></g></g>
      <path d="M100,1240 L580,1240 L548,1560 L132,1560Z" fill="url(#binG)" stroke="#0e1a48" stroke-width="7"/>
      ${[0, 1, 2, 3].map((i) => `<line x1="${170 + i * 115}" y1="1290" x2="${180 + i * 108}" y2="1520" stroke="#2c4fa8" stroke-width="10" stroke-linecap="round"/>`).join('')}
      <rect x="80" y="1226" width="520" height="30" rx="12" fill="#2d58c4" stroke="#0e1a48" stroke-width="6"/>
      <g id="lid"><rect x="84" y="1196" width="512" height="34" rx="14" fill="#3c6fe0" stroke="#0e1a48" stroke-width="6"/><rect x="300" y="1184" width="80" height="18" rx="8" fill="#0e1a48"/></g>
    </g>
  `);
  $('#cam-hall').innerHTML = hall;

  /* ====================================================== SET 2: the tag (screen space) */
  let fabric = ''; for (let i = 0; i < 40; i++) fabric += `<line x1="-100" y1="${i * 52}" x2="1200" y2="${i * 52 + 140}" stroke="#163c9c" stroke-width="6" opacity=".55"/>`;
  $('#cam-tag').innerHTML = GM.svg(1080, 1920, `
    <defs><linearGradient id="fab" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2d6cf0"/><stop offset="1" stop-color="#0f2f8c"/></linearGradient>
      <radialGradient id="tagLight" cx="45%" cy="40%" r="70%"><stop offset="0" stop-color="#8dffc0" stop-opacity=".45"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
      <filter id="soft"><feGaussianBlur stdDeviation="7"/></filter></defs>
    <rect x="-100" y="-100" width="1300" height="2200" fill="url(#fab)"/><g filter="url(#soft)">${fabric}</g>
    <path d="M-100,1500 Q540,1380 1200,1520" stroke="#ffd23f" stroke-width="40" fill="none" filter="url(#soft)"/>
    <rect x="-100" y="-100" width="1300" height="2200" fill="url(#tagLight)"/>
    <g id="tagG" transform="translate(540,330)">
      <path d="M0,-40 C-30,30 -10,80 0,130" stroke="#efe9d4" stroke-width="7" fill="none"/>
      <g id="tagBody">
        <rect data-qa="ui" data-qa-name="tag" x="-270" y="120" width="540" height="680" rx="34" fill="#f3e8c8" stroke="#a88f5c" stroke-width="8"/>
        <circle cx="0" cy="175" r="26" fill="#2d6cf0" stroke="#a88f5c" stroke-width="6"/>
        <text x="0" y="300" text-anchor="middle" font-family="GMDisplay" font-size="54" fill="#6a5a3a">LOST &amp; FOUND</text>
        <line x1="-210" y1="330" x2="210" y2="330" stroke="#a88f5c" stroke-width="4"/>
        <text id="tFound" x="-210" y="430" font-family="GMDisplay" font-size="76" fill="#2a2418">FOUND:</text>
        <text id="tTom" x="0" y="560" text-anchor="middle" font-family="GMDisplay" font-size="118" fill="#d8172a" transform="rotate(-4 0 520)">TOMORROW</text>
        <text id="tTime" x="0" y="700" text-anchor="middle" font-family="GMDisplay" font-size="104" fill="#d8172a">3:15 PM</text>
        <path id="tLine" d="M-170,725 L170,725" stroke="#d8172a" stroke-width="8" stroke-linecap="round"/>
      </g>
    </g>
  `);

  GM.buildUI(EP); GM.buildFX();

  /* ====================================================== CHOREOGRAPHY */
  GM.now((t) => { GM.rigKid(t, 'kd'); });
  gsap.set('#s-hall', { visibility: 'visible' });
  GM.now((t) => GM.kidFace(t, 'kd', 0, { eyes: 1.3, pupil: .6, look: [-1, .6], mouth: 'o', worry: 1, sweat: 1, browY: -6 }, .01));
  gsap.set('#lid', { rotation: -12, svgOrigin: '84 1213' }); gsap.set('#binGlow', { opacity: .9, scale: 1.0, svgOrigin: '340 1235' }); gsap.set('#kidGreen', { opacity: .3 });
  GM.cut(tl, 0, '#s-hall', SC);

  // HOOK (0 - b1): lid creaks open on its own, green light pours out toward the kid, camera pushes
  tl.fromTo('#cam-hall', { x: 540 - 560 * 1.0, y: 810 - 1060 * 1.0, scale: 1.0, rotation: -1.2 }, { x: 540 - 540 * 1.1, y: 810 - 1100 * 1.1, scale: 1.1, rotation: 0, duration: b1, ease: 'power1.out' }, 0);
  tl.to('#lid', { rotation: -24, svgOrigin: '84 1213', duration: 1.6, ease: 'power2.out' }, 0);
  tl.to('#binGlow', { opacity: 1, scale: 1.25, svgOrigin: '340 1235', duration: 1.4, ease: 'power2.out' }, 0);
  tl.to('#kidGreen', { opacity: .55, duration: 1.4 }, 0);
  tl.to('#kdLean', { x: 14, rotation: 2, transformOrigin: '50% 100%', duration: 1.2, ease: 'power2.out' }, .1);
  [.35, .5, 1.6].forEach((t, i) => { tl.to('#L1', { opacity: .25, duration: .04, yoyo: true, repeat: 1 }, t); tl.to('#P1', { opacity: .2, duration: .04, yoyo: true, repeat: 1 }, t); });
  GM.kidBlink(tl, 'kd', 1.9);

  // B1: close on the bin, hand pulls out a backpack (his)
  GM.cut(tl, b1, '#s-hall', SC); GM.flash(tl, b1, '#flash', .35, .25);
  tl.set('#cam-hall', { x: 540 - 360 * 1.6, y: 810 - 1250 * 1.6, scale: 1.6, rotation: 0 }, b1);
  tl.to('#cam-hall', { y: 810 - 1215 * 1.66, scale: 1.66, x: 540 - 360 * 1.66, duration: b2 - b1, ease: 'power1.inOut' }, b1);
  tl.set('#lid', { rotation: -24, svgOrigin: '84 1213' }, b1);
  tl.to('#kd-arm', { rotation: 24, transformOrigin: '92% 4%', duration: .5, ease: 'power2.inOut' }, b1 + .1);
  tl.fromTo('#pack2', { y: 1400 }, { y: 1130, duration: .9, ease: 'power2.out' }, b1 + .6);
  tl.to('#kd-arm', { rotation: 8, transformOrigin: '92% 4%', duration: .9, ease: 'power2.out' }, b1 + .6);
  tl.fromTo('#p2-key', { rotation: 0 }, { rotation: 26, transformOrigin: '50% 0%', duration: .3, yoyo: true, repeat: 5, ease: 'sine.inOut' }, b1 + 1.2);

  // B2: on the kid, holding the bag. Same rips, same keychain, then the look back at his own bag
  GM.cut(tl, b2, '#s-hall', SC);
  tl.set('#cam-hall', { x: 540 - 700 * 1.4, y: 810 - 1130 * 1.4, scale: 1.4, rotation: 0 }, b2);
  tl.to('#cam-hall', { x: 540 - 720 * 1.5, y: 810 - 1120 * 1.5, scale: 1.5, duration: 1.8, ease: 'power1.inOut' }, b2);
  tl.set('#pack2', { opacity: 0 }, b2); tl.set('#pack3', { opacity: 1 }, b2);
  tl.fromTo('#p3-key', { rotation: 14 }, { rotation: -14, transformOrigin: '50% 0%', duration: .4, yoyo: true, repeat: 7, ease: 'sine.inOut' }, b2);
  tl.set('#kd-arm', { rotation: 2, transformOrigin: '92% 4%' }, b2);
  GM.kidFace(tl, 'kd', b2, { eyes: 1.1, look: [-1, .5], mouth: 'neutral', worry: .6 });
  tl.fromTo('#op-key', { rotation: -10 }, { rotation: 18, transformOrigin: '50% 0%', duration: .4, yoyo: true, repeat: 7, ease: 'sine.inOut' }, b2);
  tl.to('#kd-head', { x: -26, rotation: -12, transformOrigin: '50% 100%', duration: .45, ease: 'power2.inOut' }, b2 + .9);
  GM.kidFace(tl, 'kd', b2 + .9, { eyes: 1.0, look: [-1, 1], mouth: 'neutral', worry: .8 });
  tl.to('#cam-hall', { x: 540 - 690 * 1.85, y: 810 - 1200 * 1.85, scale: 1.85, duration: .22, ease: 'power3.in' }, b2 + 1.85);
  GM.kidFace(tl, 'kd', b2 + 1.9, { eyes: 1.4, pupil: .5, look: [-1, 1], mouth: 'o', worry: 1, sweat: 1, browY: -8 }, .12);
  GM.flash(tl, b2 + 1.9, '#redflash', .55, .4); GM.shake(tl, '#kdW', b2 + 1.9, .3, 8);

  // B3: the tag
  GM.cut(tl, b3, '#s-tag', SC); GM.flash(tl, b3, '#flash', .45, .25);
  tl.fromTo('#cam-tag', { x: 540 - 540 * 1.0, y: 810 - 820 * 1.0, scale: 1.0 }, { x: 540 - 540 * 1.08, y: 810 - 800 * 1.08, scale: 1.08, duration: b4 - b3, ease: 'power1.out' }, b3);
  tl.fromTo('#tagG', { rotation: -9, svgOrigin: '540 290' }, { rotation: 3, svgOrigin: '540 290', duration: b4 - b3, ease: 'elastic.out(1, .4)' }, b3);
  tl.fromTo(['#tTom', '#tTime', '#tLine'], { opacity: 0 }, { opacity: 0, duration: .01 }, b3);
  tl.fromTo('#tTom', { opacity: 0, scale: 2.2, transformOrigin: '50% 50%' }, { opacity: 1, scale: 1, transformOrigin: '50% 50%', duration: .22, ease: 'power4.in' }, b3 + 1.0);
  GM.shake(tl, '#tagBody', b3 + 1.22, .25, 10);
  tl.fromTo('#tTime', { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: .25, ease: 'back.out(2)' }, b3 + 1.55);
  tl.fromTo('#tLine', { opacity: 0, scaleX: 0, transformOrigin: '0% 50%' }, { opacity: 1, scaleX: 1, transformOrigin: '0% 50%', duration: .3 }, b3 + 1.75);

  // B4: wide hallway, lights die from the far end toward the kid
  GM.cut(tl, b4, '#s-hall', SC);
  tl.set('#pack3', { opacity: 0 }, b4);
  tl.set('#kd-head', { x: 0, rotation: 0, transformOrigin: '50% 100%' }, b4);
  GM.kidFace(tl, 'kd', b4, { eyes: 1.2, pupil: .7, look: [.6, -.6], mouth: 'scared', worry: 1, sweat: 1 }, .05);
  tl.fromTo('#cam-hall', { x: 540 - 560 * 1.02, y: 810 - 1030 * 1.02, scale: 1.02, rotation: 0 }, { x: 540 - 560 * 1.12, y: 810 - 1020 * 1.12, scale: 1.12, duration: b5 - b4, ease: 'power1.in' }, b4);
  ['L4', 'L3', 'L2', 'L1', 'L0'].forEach((id, i) => {
    const t = b4 + .35 + i * .4, pid = 'P' + id.slice(1);
    tl.to([`#${id}`, `#${pid}`], { opacity: .15, duration: .04, yoyo: true, repeat: 1 }, t - .12);
    tl.to([`#${id}`, `#${pid}`], { opacity: 0, duration: .06 }, t);
    tl.to('#hallDark', { opacity: .16 * (i + 1), duration: .1 }, t);
  });
  tl.to('#kidGreen', { opacity: .6, duration: .6 }, b4 + 1.6);
  tl.to('#binGlow', { scale: 1.45, svgOrigin: '340 1235', duration: .6 }, b4 + 1.6);
  tl.to('#minH', { rotation: 15 * 6, svgOrigin: '1000 420', duration: .08 }, b4 + 2.2);
  for (let i = 0; i < 6; i++) tl.to('#lid', { rotation: -24 + (i % 2 ? -7 : 5), svgOrigin: '84 1213', duration: .05 }, b4 + 2.1 + i * .05);
  tl.to('#lid', { rotation: -24, svgOrigin: '84 1213', duration: .05 }, b4 + 2.4);

  // B5: he reaches in again... something grabs his sleeve. Smash to black.
  GM.cut(tl, b5, '#s-hall', SC);
  tl.set('#hallDark', { opacity: .72 }, b5);
  tl.set('#cam-hall', { x: 540 - 650 * 1.35, y: 810 - 1180 * 1.35, scale: 1.35, rotation: 0 }, b5);
  tl.to('#cam-hall', { x: 540 - 640 * 1.42, y: 810 - 1190 * 1.42, scale: 1.42, duration: 1.5, ease: 'power1.inOut' }, b5);
  GM.kidFace(tl, 'kd', b5, { eyes: 1.0, look: [-1, .8], mouth: 'neutral', worry: .9, sweat: 1 }, .05);
  tl.to('#kd-arm', { rotation: 26, transformOrigin: '92% 4%', duration: .9, ease: 'power1.inOut' }, b5 + .15);
  tl.to('#kdLean', { x: -18, rotation: -4, transformOrigin: '50% 100%', duration: .9, ease: 'power1.inOut' }, b5 + .15);
  tl.to('#grab', { x: 455, y: 1225, rotation: 18, transformOrigin: '50% 100%', duration: .32, ease: 'power4.in' }, b5 + 1.25);
  tl.to('#kdLean', { x: -60, rotation: -9, transformOrigin: '50% 100%', duration: .12, ease: 'power3.out' }, b5 + 1.57);
  GM.kidFace(tl, 'kd', b5 + 1.57, { eyes: 1.5, pupil: .45, look: [-1, 1], mouth: 'o', worry: 1, sweat: 1, browY: -10 }, .08);
  tl.to('#cam-hall', { x: 540 - 680 * 1.55, y: 810 - 1150 * 1.55, scale: 1.55, duration: .2, ease: 'power3.out' }, b5 + 1.57);
  GM.flash(tl, b5 + 1.57, '#redflash', .85, .5); GM.shake(tl, '#cam-hall', b5 + 1.6, .6, 14);
  tl.to('#binGlow', { scale: 1.5, svgOrigin: '340 1235', opacity: 1, duration: .3 }, b5 + 1.57);
  tl.to('#black', { opacity: 1, duration: .06 }, b5 + 2.6);
  tl.set('#black', { opacity: 0 }, END);

  GM.animateFX(tl, DUR);
  GM.animateUI(tl, EP);
  window.QA_EXEMPT = [[b5 + 1.5, b5 + 2.4]];            // snap push + shake on the grab
  tl.seek(0);
})();
