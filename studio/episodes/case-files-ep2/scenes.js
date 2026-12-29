/* CASE FILES · CASE #2 "The Missing Remote" — flagship mystery format, premium look (lib/premium.js).
   Clue planted for rewatches: the remote is already sticking out of the plant pot in frame 0. */
(function () {
  gsap.registerPlugin(DrawSVGPlugin, CustomEase);
  const EP = window.EP, TL = EP.TL, END = EP.END, DUR = EP.DUR, $ = GM.$;
  const tl = gsap.timeline({ paused: true });
  window.__timelines = window.__timelines || {}; window.__timelines.main = tl;
  const SC = ['#s-room'], C = '#cam-r';
  const n1 = TL.n1, n2 = TL.n2, g1 = TL.g1, n3 = TL.n3, n4 = TL.n4, n5 = TL.n5, n6 = TL.n6, g2 = TL.g2;
  const FONT = 'font-family="GMDisplay"';
  const KX = 1560, KY = 1470, KS = 1.15, GX = 1900, GY = 1040, GS = .55;
  const R = (x, y, rot, s) => `<g transform="translate(${x} ${y}) rotate(${rot || 0}) scale(${s || 1})"><rect x="-20" y="-52" width="40" height="104" rx="12" fill="#2b2240" stroke="#0a0814" stroke-width="5"/>
    <circle cx="0" cy="-30" r="8" fill="#ff3d5a"/><circle cx="-8" cy="-4" r="5" fill="#9fb0ff"/><circle cx="8" cy="-4" r="5" fill="#9fb0ff"/><circle cx="-8" cy="14" r="5" fill="#9fb0ff"/><circle cx="8" cy="14" r="5" fill="#9fb0ff"/></g>`;
  const cushion = (c, s) => `<rect x="-95" y="-75" width="190" height="150" rx="40" fill="${c}" stroke="${s}" stroke-width="6"/><path d="M-60,-40 Q0,-10 60,-40" stroke="#fff" stroke-width="8" fill="none" opacity=".35"/>`;

  $(C).innerHTML = GM.svg(2200, 1920, `
    ${GM.premiumDefs('r')}${GM.scanDefs('r')}
    <g id="bg">${GM.setLivingRoom('r', { lampOn: true, wall: '#9a6cff', wall2: '#6a3ad0' })}${GM.detailLiving('r', { tv: true })}
      <g id="potRemote">${R(2104, 1296, 18, .9)}</g>
      <g transform="translate(2120 1300)"><path d="M-60,0 L60,0 L57,22 L-57,22Z" fill="#c43a6a"/></g>
      <g id="spyCam" opacity="0"><rect x="262" y="900" width="62" height="40" rx="8" fill="#1a1d2e" stroke="#000" stroke-width="4"/><circle cx="293" cy="920" r="12" fill="#3a4a8a" stroke="#000" stroke-width="3"/><circle id="spyDot" cx="316" cy="906" r="5" fill="#ff2d3a"/></g>
    </g>
    <path id="ghWallSh" d="${GM.ghostBody(0)}" fill="#05030c" opacity="0" filter="url(#r-shBlur)"/>
    <g id="ghM"><g transform="translate(${GX},${GY}) scale(${GS})"><g id="ghS">${GM.ghostPro('gh', { armL: [-140, 60], armR: [140, 60], shadow: 0 })}</g></g></g>
    <g id="sofaFront" opacity="0"><path d="M1290,1060 Q1290,960 1390,960 L2010,960 Q2110,960 2110,1060 L2110,1240 L1290,1240Z" fill="url(#r-sofa)" stroke="#7a2a10" stroke-width="7"/>
      <rect x="1230" y="950" width="960" height="300" fill="url(#r-fabric)" clip-path="url(#r-sofaC)"/>
      <rect x="1250" y="1150" width="900" height="200" rx="40" fill="#ff7a4a" stroke="#7a2a10" stroke-width="7"/><rect x="2060" y="1100" width="110" height="270" rx="50" fill="#ff9a6a" stroke="#7a2a10" stroke-width="7"/>
      <g transform="translate(1935 1105) rotate(7)">${cushion('#3fe0ff', '#1a6a8a')}</g></g>
    <g id="kdM"><g id="kdR" transform="translate(${KX},${KY}) scale(${KS})">${GM.kidPro('kd')}</g></g>
    <g id="blanket" opacity="0"><path id="blanketP" d="M1350,1270 Q1500,1240 1660,1270 Q1690,1330 1680,1400 Q1500,1430 1330,1400 Q1320,1330 1350,1270Z" fill="#3fb6ff" stroke="#1a4a7a" stroke-width="7"/>
      <path d="M1400,1300 H1620 M1395,1350 H1630" stroke="#fff" stroke-width="10" stroke-dasharray="26 18" opacity=".6"/></g>
    <g id="remoteW" opacity="0">${R(0, 0, 0, 1)}</g>
    <g id="cushFlyA" opacity="0"><g transform="translate(1475 1105)"><g class="in">${cushion('#ffd23f', '#a88a10')}</g></g></g>
    ${GM.word('wSus', 1900, 760, 'SUSPECT #1', { size: 84, color: '#ffd23f', rot: -8 })}
    ${GM.word('wAah', 1330, 640, 'AAAH!', { size: 120, color: '#ff3d5a', rot: 6 })}
    ${GM.lightRig('L', 'evening')}
  `);

  // remote in the kid's hands (A = left hand for the sleeping shot, B = right hand for the click)
  const hy = GM.K.shY + GM.K.U + GM.K.F;
  $('#kd-handA').insertAdjacentHTML('beforeend', `<g id="kremA" opacity="0">${R(-GM.K.shX, hy + 10, -20, .9)}</g>`);
  $('#kd-handB').insertAdjacentHTML('beforeend', `<g id="kremB" opacity="0">${R(GM.K.shX, hy + 4, 10, .9)}</g>`);
  // phone with the night clip (morning shot)
  $('#kd-lean').insertAdjacentHTML('beforeend', `<g id="kphone" opacity="0"><g transform="translate(0 -300) rotate(-6)"><rect x="-62" y="-104" width="124" height="208" rx="18" fill="#1a1d2e" stroke="#0a0b14" stroke-width="6"/>
    <rect x="-52" y="-86" width="104" height="168" rx="6" fill="#2a8a4a"/><circle cx="-36" cy="-70" r="6" fill="#ff2d3a"/>
    <path d="M-10,60 C-14,10 0,-30 22,-30 C44,-30 56,10 52,60Z" fill="#d8ffe0"/><rect x="-46" y="20" width="44" height="50" rx="12" fill="#0f3a1e"/><circle cx="-24" cy="10" r="16" fill="#0f3a1e"/></g></g>`);
  $('#kd-head').insertAdjacentHTML('beforeend', `<g id="zz" opacity="0" ${FONT} font-size="54" fill="#fff" stroke="#0f3a1e" stroke-width="4" paint-order="stroke"><text class="z" x="90" y="-560">Z</text><text class="z" x="130" y="-620" font-size="40">z</text></g>`);
  // ghost props: popcorn (L hand), soda (R hand), party hat, the remote (R hand)
  $('#gh-float').insertAdjacentHTML('beforeend', `<g id="gh-props" opacity="0">
    <g transform="translate(-268 -30)"><path d="M-80,-10 L80,-10 L60,90 L-60,90Z" fill="#ff3d5a" stroke="#7a0a1a" stroke-width="7"/><path d="M-40,-10 L-30,90 M0,-10 V90 M40,-10 L30,90" stroke="#fff" stroke-width="14"/>
      ${[-60, -30, 0, 30, 60, -45, -15, 15, 45].map((x, i) => `<circle cx="${x}" cy="${-20 - (i > 4 ? 28 : 0)}" r="24" fill="#fff6d6" stroke="#c9a860" stroke-width="4"/>`).join('')}</g>
    <g transform="translate(268 -40)"><path d="M-44,-70 L44,-70 L34,90 L-34,90Z" fill="#3fb6ff" stroke="#123a6a" stroke-width="7"/><rect x="-50" y="-84" width="100" height="22" rx="8" fill="#fff" stroke="#123a6a" stroke-width="6"/><path d="M14,-84 L40,-170" stroke="#ff3d5a" stroke-width="12" stroke-linecap="round"/></g>
    <g transform="translate(40 -300) rotate(14)"><path d="M-60,0 L0,-150 L60,0Z" fill="#ffd23f" stroke="#7a5a00" stroke-width="7"/><circle cx="0" cy="-150" r="20" fill="#ff3d5a"/><path d="M-36,-60 L36,-60 M-50,-25 L50,-25" stroke="#ff3d5a" stroke-width="10"/></g></g>
    <g id="gh-remote" opacity="0">${R(250, 20, 0, 1.6)}</g>`);

  GM.buildFX(); GM.buildPremiumFX(); GM.buildUI(EP);

  const shot = (t) => GM.cut(tl, t, '#s-room', SC);
  const cam = (t, cx, cy, z, rot) => GM.camTo(tl, C, t, cx, cy, z, 0, 0, rot || 0);
  const camGo = (t, cx, cy, z, d, ease, rot) => GM.camTo(tl, C, t + .001, cx, cy, z, d, ease || 'sine.inOut', rot || 0);
  const kidAt = (t, x, y) => tl.set('#kdM', { x: x - KX, y: (y || KY) - KY }, t);
  const ghostAt = (t, x, y, s) => { tl.set('#ghM', { x: x - GX, y: y - GY }, t); tl.set('#ghS', { scale: (s || GS) / GS, transformOrigin: '0px 0px' }, t); };
  const vis = (t, sel, on) => tl.set(sel, { autoAlpha: on ? 1 : 0 }, t);
  tl.set({}, {}, DUR);

  GM.ghostIdle(tl, 'gh', DUR, { amp: 8, per: .9 });
  for (let t = 2.2; t < DUR; t += 3.1) GM.kidBlink2(tl, 'kd', t);
  for (let t = 1.0; t < DUR; t += 2.4) GM.ghostBlink(tl, 'gh', t);
  tl.fromTo('#kd-torso', { scaleY: 1 }, { scaleY: 1.012, transformOrigin: '50% 100%', duration: 1.4, repeat: Math.floor(DUR / 1.4), yoyo: true, ease: 'sine.inOut' }, 0);
  // the TV plays a cartoon in the evening: screen on + cyan light pool flickering on the room (dynamic light)
  gsap.set('#r-tvOn', { opacity: 1 }); gsap.set('#r-tvPool', { opacity: .45 });
  GM.flicker(tl, '#r-tvPool', 0, n4 + 1.35, 5, .3, .6);
  tl.to('#r-tvToon', { x: 40, duration: .5, yoyo: true, repeat: Math.floor((n4 + 1.35) / .5), ease: 'sine.inOut' }, 0);

  /* frame 0: mid-search. Cushion already flying at the lens, kid frantic, sofa slot empty. */
  gsap.set('#s-room', { visibility: 'visible' });
  gsap.set('#ghM', { autoAlpha: 0 }); gsap.set('#r-remote', { opacity: 0 }); gsap.set('#r-cushionA', { opacity: 0 });
  gsap.set('#L-Lamb', { opacity: .14 }); gsap.set('#L-Lkey', { attr: { cx: 600, cy: 800 } });
  GM.kidLight('kd', 180);
  const fling = { A: GM.kidArm('A', -200, -520), B: GM.kidArm('B', 120, -560), head: -8, lean: -3 };
  const dig = { A: GM.kidArm('A', -90, -330, 1), B: GM.kidArm('B', 150, -300, -1), head: 12, lean: 8, dy: 10 };
  GM.kidPoseNow('kd', fling);
  GM.now((t) => { GM.kidFace2(t, 'kd', 0, 'shock', { quick: 1 }); });
  gsap.set('#cushFlyA', { opacity: 1 }); gsap.set('#cushFlyA .in', { x: 210, y: -270, rotation: -20, scale: 1.25, transformOrigin: '50% 50%' });
  GM.now((t) => GM.camTo(t, C, 0, 1580, 1030, 1.32, 0, 0, -3));
  shot(0);

  /* S1 (0 - n2): the search. Cushions fly at the lens (foreground blur = depth), camera pushes in. */
  camGo(0, 1570, 1020, 1.5, n2 - .02, 'power1.out', 0);
  tl.to('#cushFlyA .in', { x: -260, y: 330, rotation: -80, scale: 5.0, duration: .5, ease: 'power2.in' }, 0);
  tl.set('#cushFlyA', { attr: { filter: 'url(#r-fgBlur)' } }, .25); tl.set('#cushFlyA', { opacity: 0 }, .56);
  GM.kidPose(tl, 'kd', .3, dig, .18, 'power2.out');
  GM.kidPose(tl, 'kd', .62, fling, .12, 'power3.out');
  tl.fromTo('#r-cushionB', { x: 0, y: 0, rotation: 0 }, { x: 700, y: -420, rotation: 80, svgOrigin: '1935 1105', duration: .5, ease: 'power2.out', immediateRender: false }, .66);
  GM.kidPose(tl, 'kd', 1.0, dig, .18, 'power2.out');
  GM.kidFace2(tl, 'kd', 1.0, 'nervous', { quick: 1 });
  GM.kidPose(tl, 'kd', 1.5, Object.assign(GM.KPOSE.shrug(), { head: -6 }), .18, 'back.out(1.6)');   // "...my TV remote" to camera
  GM.kidFace2(tl, 'kd', 1.5, { mouth: 'shout', angry: .7, eyes: 1.1 }); GM.lipsync(tl, 'kd', 'n1', n1, { rest: 'frown' });
  for (let i = 0; i < 4; i++) tl.fromTo(`#kd-head`, { x: 0 }, { x: i % 2 ? 4 : -4, duration: .03, immediateRender: false }, 1.5 + i * .03);

  /* S2 (n2 - g1): whip to the suspect: mugshot framing, SUSPECT #1 stamp */
  shot(n2); ghostAt(n2, 1900, 1040); vis(n2, '#ghM', 1); kidAt(n2, 3000);
  GM.now((t) => GM.ghostFace(t, 'gh', 0, 'neutral', { quick: 1 }));
  GM.ghostFace(tl, 'gh', n2, 'neutral', { quick: 1 });
  cam(n2, 1500, 1080, 1.5, 6); GM.camTo(tl, C, n2 + .001, 1900, 960, 1.9, .3, 'power3.inOut', -3);
  camGo(n2 + .31, 1900, 965, 1.98, g1 - n2 - .33, 'sine.inOut', -3);
  GM.ghostFace(tl, 'gh', n2 + .55, 'nervous', { quick: 1 }); GM.squash(tl, '#gh-float', n2 + .55, .9, 1.08);
  GM.burst(tl, 'wSus', n2 + .55, 1.0); GM.drama(tl, n2 + .55, { pop: .35, color: '#ffd23f' });
  GM.rimOn(tl, n2, '#ghM', 'r');

  /* S3 (g1 - n3): extreme close-up "I can't even hold things!" ... pull back: popcorn, soda, party hat */
  shot(g1); cam(g1, 1905, 965, 2.7, 3); camGo(g1, 1905, 965, 2.8, 1.0, 'sine.inOut', 3);
  GM.dofOn(tl, g1, '#bg', 'r');
  GM.ghostFace(tl, 'gh', g1, 'gasp', { quick: 1 }); GM.lipsync(tl, 'gh', 'g1', g1, { rest: 'wobble' });
  vis(g1, '#gh-props', 1); GM.ghostArm(tl, 'gh', 'L', g1, -270, -40, 0); GM.ghostArm(tl, 'gh', 'R', g1, 270, -40, 0);
  const rv = g1 + 1.05;
  GM.camTo(tl, C, rv, 1880, 1010, 1.38, .32, 'power3.out', 0); GM.dofOff(tl, rv, '#bg');
  GM.ghostFace(tl, 'gh', rv, 'nervous'); GM.squash(tl, '#gh-float', rv, 1.06, .95, .1);
  tl.to('#gh-props', { y: -14, duration: .12, yoyo: true, repeat: 3, ease: 'sine.inOut' }, rv + .1);

  /* S4 (n3 - n4): the kid hides a camera in the bookshelf. Shot through the out-of-focus shelf edge. */
  shot(n3); vis(n3, '#ghM', 0); GM.rimOff(tl, n3, '#ghM'); kidAt(n3, 470);
  cam(n3, 420, 1030, 1.62, -2); camGo(n3, 430, 1040, 1.74, n4 - n3 - .02);
  GM.fg(tl, n3, 'fgPlant', 1, 40, n4 - n3);
  GM.kidPose(tl, 'kd', n3, GM.KPOSE.reach((300 - 470) / KS, (930 - KY) / KS), 0);
  GM.kidFace2(tl, 'kd', n3, 'smug', { quick: 1 }); GM.kidLook(tl, 'kd', n3, .6, .01);
  vis(n3 + .55, '#spyCam', 1); GM.squash(tl, '#spyCam', n3 + .55, .8, 1.15, .07);
  tl.to('#spyDot', { opacity: 0, duration: .01, repeat: 7, yoyo: true, repeatDelay: .18 }, n3 + .6);
  GM.kidPose(tl, 'kd', n3 + .75, 'relaxed', .2, 'power2.out'); GM.kidLook(tl, 'kd', n3 + .75, 0, .1);
  GM.lipsync(tl, 'kd', 'n3', n3, { rest: 'smirk' });
  tl.set('#L-Ldark', { opacity: .92 }, n4 - .12); GM.fg(tl, n4 - .12, 'fgPlant', 0);

  /* S5a (n4 - n4+1.9): the camera's night clip. He's asleep on the sofa holding the remote. The ghost drifts in,
     its shadow huge on the wall (TV light), slides the remote out of his hand, switches the TV off. */
  const s5 = n4, s5b = n4 + 1.9, SX = 1500, SY = 1350;
  shot(s5); tl.set('#L-Ldark', { opacity: 0 }, s5); tl.set('#L-Lamb', { opacity: .3 }, s5); tl.set('#r-lampGlow', { opacity: 0 }, s5);
  tl.set('#nv', { visibility: 'visible' }, s5); tl.set(C, { filter: 'grayscale(1) brightness(1.4) contrast(1.25)' }, s5);
  tl.set('#spyCam', { autoAlpha: 0 }, s5); tl.set('#r-cushionB', { x: 0, y: 0, rotation: 0 }, s5);
  kidAt(s5, SX, SY); vis(s5, '#blanket', 1); vis(s5, '#kremA', 1);
  const sleep = { dy: 90, head: 16, lean: -5, A: GM.kidArm('A', -50, -215, -1), B: GM.kidArm('B', 60, -215, 1),
    legs: { A: GM.kidLeg('A', -70, -40, 90, -1), B: GM.kidLeg('B', 70, -40, 90, 1) } };
  GM.kidPose(tl, 'kd', s5, sleep, 0); GM.kidFace2(tl, 'kd', s5, { mouth: 'o', lid: .97 }, { quick: 1 });
  tl.set('#zz', { opacity: 1 }, s5); tl.fromTo('#zz .z', { y: 0, opacity: 1 }, { y: -40, opacity: 0, duration: .9, stagger: .3, repeat: 3, immediateRender: false }, s5);
  cam(s5, 1180, 1120, .98); camGo(s5, 1200, 1120, 1.04, s5b - s5 - .02, 'none');
  [0, 1, 2, 3, 4].forEach((i) => { tl.set(`#nv .ts span:nth-child(${i + 1})`, { opacity: 1 }, s5 + i * .75); if (i) tl.set(`#nv .ts span:nth-child(${i})`, { opacity: 0 }, s5 + i * .75); });
  tl.to('#nv .rec i', { opacity: 0, duration: .01, repeat: 7, yoyo: true, repeatDelay: .4 }, s5);
  // the ghost glides in from the left (wall shadow follows, bigger: the light is low, at the TV)
  ghostAt(s5, 520, 1060); vis(s5, '#ghM', 1); GM.ghostFace(tl, 'gh', s5, 'smile', { quick: 1 }); vis(s5, '#gh-props', 0);
  GM.ghostArm(tl, 'gh', 'L', s5, -150, 60, 0); GM.ghostArm(tl, 'gh', 'R', s5, 150, 60, 0);
  tl.to('#ghM', { x: 1260 - GX, duration: .85, ease: 'power2.inOut' }, s5 + .2);
  tl.set('#ghWallSh', { opacity: .55, attr: { transform: `translate(700 880) scale(1.5)` } }, s5);
  tl.to('#ghWallSh', { attr: { transform: `translate(1500 860) scale(1.75)` }, duration: .85, ease: 'power2.inOut' }, s5 + .2);
  // hand to the remote in the kid's left hand (world ~ SX-78..; ghost local)
  const remW = [SX + (-50 - 0) * KS - 30, SY + (-215 + 90) * KS + 30];
  const gl = (wx, wy, gx, gy) => [(wx - gx) / GS, (wy - gy) / GS];
  const [hx1, hy1] = gl(remW[0], remW[1], 1260, 1060);
  GM.ghostArm(tl, 'gh', 'R', s5 + .95, hx1, hy1, .2, 'power2.out');
  vis(s5 + 1.15, '#kremA', 0); tl.set('#gh-remote', { opacity: 1, attr: { transform: `translate(${hx1 - 250} ${hy1 - 20})` } }, s5 + 1.15);
  GM.ghostArm(tl, 'gh', 'R', s5 + 1.17, 120, -230, .16, 'power2.out'); tl.to('#gh-remote', { attr: { transform: 'translate(-130 -250)' }, duration: .16, ease: 'power2.out' }, s5 + 1.17);
  // click: TV off, the room light dies
  tl.set('#r-tvOn', { opacity: 0 }, s5 + 1.35); tl.set('#r-tvStatic', { opacity: 1 }, s5 + 1.35); tl.set('#r-tvStatic', { opacity: 0 }, s5 + 1.42);
  tl.set('#r-tvPool', { opacity: 0 }, s5 + 1.42); tl.to('#L-Lamb', { opacity: .55, duration: .1 }, s5 + 1.42); tl.set('#ghWallSh', { opacity: 0 }, s5 + 1.42);
  GM.ghostFace(tl, 'gh', s5 + 1.45, 'happy');

  /* S5b (s5b - n5): closer. Pulls the blanket up to his chin, pats his head, drops the remote in the plant pot. */
  shot(s5b); ghostAt(s5b, 1700, 1050); cam(s5b, 1670, 1160, 1.15, 2); camGo(s5b, 1672, 1160, 1.19, n5 - s5b - .02);
  
  tl.set('#gh-remote', { attr: { transform: 'translate(-60 -80)' } }, s5b);
  GM.ghostArm(tl, 'gh', 'R', s5b, 150, 40, 0);
  const [bx, by] = gl(1640, 1270, 1700, 1050);
  GM.ghostArm(tl, 'gh', 'L', s5b, bx, by, 0);
  GM.ghostArm(tl, 'gh', 'L', s5b + .3, bx + 10, (1160 - 1050) / GS, .35, 'power2.inOut');
  tl.to('#blanketP', { attr: { d: 'M1360,1150 Q1500,1120 1650,1150 Q1690,1280 1680,1400 Q1500,1430 1330,1400 Q1320,1280 1360,1150Z' }, duration: .35, ease: 'power2.inOut' }, s5b + .3);
  GM.ghostFace(tl, 'gh', s5b + .3, 'love', { quick: 1 }); GM.kidFace2(tl, 'kd', s5b + .7, { mouth: 'smile', lid: .97 }, { quick: 1 });
  GM.ghostArm(tl, 'gh', 'L', s5b + .75, (1540 - 1700) / GS, (930 - 1050) / GS, .2);   // pat pat
  tl.to('#kd-head', { y: 6, duration: .08, yoyo: true, repeat: 3 }, s5b + .95);
  GM.ghostArm(tl, 'gh', 'L', s5b + 1.3, -150, 60, .2);
  tl.to('#ghM', { x: 1985 - GX, duration: .4, ease: 'power2.inOut' }, s5b + 1.0);
  const [px, py] = gl(2104, 1270, 1985, 1050);
  GM.ghostArm(tl, 'gh', 'R', s5b + 1.2, px, py, .15, 'power2.in'); tl.to('#gh-remote', { attr: { transform: `translate(${px - 250} ${py - 20})` }, duration: .15, ease: 'power2.in' }, s5b + 1.2);
  tl.set('#gh-remote', { opacity: 0 }, s5b + 1.35); tl.fromTo('#potRemote', { y: -60 }, { y: 0, duration: .15, ease: 'power2.in', immediateRender: false }, s5b + 1.35);
  GM.ghostFace(tl, 'gh', s5b + 1.4, 'smile', { quick: 1 });

  /* S6 (n5 - n6): morning, sun shafts. Watching the clip. "He was... tucking me in?" The ghost peeks over the sofa, blushing. */
  shot(n5); tl.set('#nv', { visibility: 'hidden' }, n5); tl.set(C, { filter: 'none' }, n5);
  vis(n5, '#blanket', 0); tl.set('#zz', { opacity: 0 }, n5);
  tl.set('#r-rays', { opacity: .9 }, n5); tl.set('#L-Lamb', { opacity: .08, attr: { fill: '#fff6d6' } }, n5);
  tl.set('#L-Lkey', { opacity: .45, attr: { cx: 900, cy: 600 } }, n5); tl.set('#L-Lfill', { opacity: .1 }, n5); tl.set('#r-tvOn', { opacity: 0 }, n5);
  kidAt(n5, 1400); vis(n5, '#kphone', 1); GM.kidLight('kd', 160);
  ghostAt(n5, 1815, 985); vis(n5, '#sofaFront', 1); GM.ghostArm(tl, 'gh', 'L', n5, -170, 40, 0); GM.ghostArm(tl, 'gh', 'R', n5, 170, 40, 0);
  tl.fromTo('#ghM', { y: 985 - GY + 200 }, { y: 985 - GY, duration: .3, ease: 'back.out(1.6)', immediateRender: false }, n5 + .12);
  GM.ghostFace(tl, 'gh', n5, 'love', { quick: 1 });
  GM.kidPose(tl, 'kd', n5, 'phone', 0); GM.kidFace2(tl, 'kd', n5, { mouth: 'o', eyes: 1.15, look: [0, .7] }, { quick: 1 });
  cam(n5, 1550, 1010, 1.2, -2); camGo(n5, 1550, 1005, 1.3, n6 - n5 - .02, 'power1.out');
  GM.lipsync(tl, 'kd', 'n5', n5 + .02, { rest: 'o' });
  GM.kidFace2(tl, 'kd', n5 + .75, 'love');

  /* S7 (n6 - g2): "Cute. Anyway." pulls the remote out of the pot, aims, click. */
  shot(n6); vis(n6, '#sofaFront', 0); vis(n6, '#ghM', 0); vis(n6, '#kphone', 0); kidAt(n6, 1950);
  cam(n6, 1820, 1150, 1.5, 3); camGo(n6, 1810, 1150, 1.6, g2 - n6 - .02);
  GM.kidPose(tl, 'kd', n6, GM.KPOSE.reach((2110 - 1950) / KS, (1290 - KY) / KS), 0);
  GM.kidFace2(tl, 'kd', n6, 'smug', { quick: 1 }); GM.kidLook(tl, 'kd', n6, .5, .01);
  vis(n6 + .1, '#potRemote', 0); vis(n6 + .1, '#kremB', 1);
  GM.kidPose(tl, 'kd', n6 + .12, { A: GM.kidArm('A', -92, -182), B: GM.kidArm('B', 150, -470), head: -4 }, .18, 'back.out(1.8)');
  GM.lipsync(tl, 'kd', 'n6', n6, { rest: 'smirk' });
  GM.kidPose(tl, 'kd', n6 + .75, { A: GM.kidArm('A', -92, -182), B: GM.kidArm('B', -230, -360, 1), head: 8, lean: -4 }, .18, 'power2.out');
  GM.kidLook(tl, 'kd', n6 + .75, -.8, .12);
  tl.to('#kremB', { scale: .9, transformOrigin: '50% 50%', duration: .05, yoyo: true, repeat: 1 }, n6 + .95);

  /* S8 (g2 - END): snap to the TV: static... the ghost's face. "Bedtime." Pull back: he jumps, the remote flies, the ghost catches it. */
  shot(g2 - .12); cam(g2 - .12, 860, 1110, 2.7); camGo(g2 - .12, 860, 1110, 3.0, .6, 'power2.out');
  tl.set('#r-tvStatic', { opacity: 1 }, g2 - .12); tl.set('#r-tvStatic', { opacity: 0 }, g2); tl.set('#r-tvGhost', { opacity: 1 }, g2);
  tl.set('#r-tvPool', { opacity: .7, attr: { fill: 'url(#r-tvPool)' } }, g2); tl.set('#r-rays', { opacity: .4 }, g2);
  GM.drama(tl, g2, { color: '#ff2d4a', pop: .5 });
  tl.fromTo('#r-tvGhost', { scale: 1.15, transformOrigin: '860px 1106px' }, { scale: 1, duration: .25, ease: 'power3.out', immediateRender: false }, g2);
  kidAt(g2, 1560); vis(g2, '#kremB', 1);
  GM.kidPose(tl, 'kd', g2, { A: GM.kidArm('A', -92, -182), B: GM.kidArm('B', -230, -360, 1), head: 8, lean: -4 }, 0);
  const wb = g2 + .7;
  GM.camTo(tl, C, wb, 1275, 1080, .98, .28, 'power3.out', 0);
  GM.kidFace2(tl, 'kd', wb, { mouth: 'shout', eyes: 1.3, pupil: .5, browY: -16 }, { quick: 1 });
  GM.kidJump(tl, 'kd', wb + .02, 160, { root: '#kdM' });
  GM.burst(tl, 'wAah', wb + .1, 1.0);
  vis(wb + .25, '#kremB', 0);
  tl.set('#remoteW', { opacity: 1, x: 1380, y: 980, rotation: 0 }, wb + .25);
  tl.to('#remoteW', { x: 1225, duration: .55, ease: 'none' }, wb + .25);
  tl.to('#remoteW', { y: 700, duration: .25, ease: 'power2.out' }, wb + .25); tl.to('#remoteW', { y: 910, duration: .3, ease: 'power2.in' }, wb + .5);
  tl.to('#remoteW', { rotation: 540, duration: .55, ease: 'none' }, wb + .25);
  ghostAt(wb + .3, 1180, 1050); vis(wb + .3, '#ghM', 1); GM.ghostFace(tl, 'gh', wb + .3, 'smug', { quick: 1 });
  tl.fromTo('#ghS', { opacity: 0 }, { opacity: 1, duration: .15, immediateRender: false }, wb + .3);
  GM.ghostArm(tl, 'gh', 'R', wb + .55, 90, -230, .15, 'power2.out'); GM.ghostArm(tl, 'gh', 'L', wb + .3, -170, 40, 0);
  tl.set('#remoteW', { opacity: 0 }, wb + .8); tl.set('#gh-remote', { opacity: 1, attr: { transform: 'translate(-160 -250)' } }, wb + .8);
  GM.ghostFace(tl, 'gh', wb + .85, 'happy');
  tl.set('#r-tvGhost', { opacity: 0 }, wb + .85); tl.set('#r-tvPool', { opacity: 0 }, wb + .85);
  GM.kidFace2(tl, 'kd', wb + .95, { mouth: 'flat', lid: .5, angry: .5 }, { quick: 1 });
  GM.rimOn(tl, wb, '#kdM', 'r', 1);

  GM.applyBlinks(tl);
  GM.animateUI(tl, EP);
  window.QA_EXEMPT = [[n2, n2 + .35], [s5, s5 + 1.1], [wb, wb + .5]];   // whip, the ghost gliding in from off-frame, the pull-back
  tl.seek(0);
})();
