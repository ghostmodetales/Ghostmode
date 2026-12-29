/* GHOST PROBLEMS · #1 "The Vacuum" — format: silent physical slapstick (no dialogue, music + SFX + comic sound words).
   Works in every language; one escalating chain: suck in -> bag -> poof -> sneeze -> role swap. */
(function () {
  gsap.registerPlugin(DrawSVGPlugin, CustomEase);
  const EP = window.EP, TL = EP.TL, END = EP.END, DUR = EP.DUR, $ = GM.$;
  const tl = gsap.timeline({ paused: true });
  window.__timelines = window.__timelines || {}; window.__timelines.main = tl;
  const SC = ['#s-room'], C = '#cam-r';
  const [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11] = ['b1', 'b2', 'b3', 'b4', 'b5', 'b6', 'b7', 'b8', 'b9', 'b10', 'b11'].map((k) => TL[k]);
  const KX = 1175, KS = 1.15, GX = 650, GY = 1080, GS = .62;
  const ch = (x) => (x - KX) / KS, cy = (y) => (y - 1400) / KS;
  // ghost stretch transform about its head (0,-120): rotate a, scale sx/sy
  const T = (a, sx, sy) => `rotate(${a} 0 -120) translate(0 -120) scale(${sx} ${sy}) translate(0 120)`;
  // world point -> ghost-local point under T(a,sx,sy) (for placing the hands on the lamp pole)
  const inv = (x, y, a, sx, sy) => { let px = (x - GX) / GS, py = (y - GY) / GS + 120; const r = -a * Math.PI / 180, c = Math.cos(r), s = Math.sin(r); [px, py] = [px * c - py * s, px * s + py * c]; return [px / sx, py / sy - 120]; };
  const rng = GM.rng(5);

  const vac = `<g id="vac"><g id="vacS">
      <path d="M1048,1330 L1062,1080" stroke="#5a6a8a" stroke-width="22" stroke-linecap="round"/>
      <path d="M1030,1066 L1095,1060" stroke="#2b2240" stroke-width="30" stroke-linecap="round"/>
      <g id="bag"><path d="M985,1110 C980,1085 1120,1085 1115,1110 L1120,1280 C1120,1305 985,1305 985,1280Z" fill="#3fe0ff" stroke="#1a5a7a" stroke-width="7"/>
        <path d="M1000,1125 L1100,1125" stroke="#fff" stroke-width="6" opacity=".5"/>
        <path id="zip" d="M1050,1110 L1050,1290" stroke="#2b2240" stroke-width="7" stroke-dasharray="10 8"/>
        <g id="bagFace" opacity="0"><ellipse cx="1030" cy="1170" rx="13" ry="20" fill="#1a3a5a"/><ellipse cx="1072" cy="1170" rx="13" ry="20" fill="#1a3a5a"/><ellipse cx="1050" cy="1230" rx="16" ry="24" fill="#1a3a5a"/>
          <path d="M1000,1140 Q1050,1120 1100,1140" stroke="#1a5a7a" stroke-width="5" fill="none"/></g></g>
      <path d="M870,1340 Q870,1310 900,1310 L1080,1310 Q1110,1310 1110,1340 L1110,1380 L870,1380Z" fill="#ff3d5a" stroke="#7a1a2a" stroke-width="7"/>
      <rect x="860" y="1372" width="80" height="22" rx="8" fill="#2b2240"/><circle cx="1080" cy="1388" r="16" fill="#2b2240"/>
      <path d="M900,1330 H1090" stroke="#fff" stroke-width="6" opacity=".6"/></g></g>`;
  let dust = ''; for (let i = 0; i < 22; i++) { const a = i / 22 * Math.PI * 2, r = 40 + rng() * 40; dust += `<circle class="d" cx="${(1050 + Math.cos(a) * r).toFixed(0)}" cy="${(1150 + Math.sin(a) * r * .7).toFixed(0)}" r="${(40 + rng() * 50).toFixed(0)}" fill="${i % 3 ? '#b8b4c4' : '#d8d4e0'}" stroke="#6a6680" stroke-width="5"/>`; }
  let spray = ''; for (let i = 0; i < 18; i++) spray += `<circle class="sp" cx="${(900 + rng() * 60).toFixed(0)}" cy="${(880 + rng() * 120).toFixed(0)}" r="${(10 + rng() * 22).toFixed(0)}" fill="#b8b4c4" stroke="#6a6680" stroke-width="3"/>`;
  let notes = ''; for (let i = 0; i < 3; i++) notes += `<path class="nt" d="M0,0 v-46 l26,-8 v42" transform="translate(${1290 + i * 50},${720 - i * 30})" stroke="#2b2240" stroke-width="7" fill="none"/><circle class="nt" cx="${1286 + i * 50}" cy="${722 - i * 30}" r="11" fill="#2b2240"/>`;

  $(C).innerHTML = GM.svg(2200, 1920, `
    ${GM.setLivingRoom('r')}
    ${GM.lightRig('L', 'day')}
    <g id="kdM"><g transform="translate(${KX},1400) scale(${KS})">${GM.kidPro('kd')}</g></g>
    ${vac}
    <g id="ghM"><g transform="translate(${GX},${GY}) scale(${GS})"><g id="ghT" transform="${T(0, 1, 1)}">${GM.ghostPro('gh', { shadow: 0 })}</g></g></g>
    <g id="dust" opacity="0">${dust}</g>
    <g id="spray" opacity="0">${spray}</g>
    <g id="notes" opacity="0">${notes}</g>
    ${GM.word('wVr', 760, 1240, 'VRRRR', { size: 90, bg: '#3fe0ff', color: '#fff', rot: -8 })}
    ${GM.word('wSl', 760, 1180, 'SHLURP!', { size: 110, rot: -10 })}
    ${GM.word('wMm', 1140, 1340, 'MMPH!', { size: 72, bg: '#ffd23f', color: '#fff', rot: 8 })}
    ${GM.word('wPf', 1060, 860, 'POOF!', { size: 130, bg: '#b8b4c4', color: '#fff', rot: -6 })}
    ${GM.word('wAh', 860, 720, 'AH...', { size: 90, bg: '#fff6d6', color: '#ff3d5a', rot: -4 })}
    ${GM.word('wCh', 1010, 700, 'ACHOO!', { size: 130, rot: 6 })}
  `);
  // headphones on the kid (inside the head, so they follow every head turn)
  const HY = GM.K.headY;
  $('#kd-head').insertAdjacentHTML('beforeend', `<g id="kphones"><path d="M-104,${HY + 6} C-110,${HY - 150} 110,${HY - 150} 104,${HY + 6}" stroke="#2b2240" stroke-width="18" fill="none"/>
    <rect x="-128" y="${HY - 30}" width="48" height="80" rx="20" fill="#ff3d5a" stroke="#2b2240" stroke-width="6"/><rect x="80" y="${HY - 30}" width="48" height="80" rx="20" fill="#ff3d5a" stroke="#2b2240" stroke-width="6"/></g>`);
  $('#kd-head').insertAdjacentHTML('beforeend', `<g id="kdustHair" opacity="0"><ellipse cx="30" cy="${HY - 110}" rx="60" ry="26" fill="#b8b4c4" stroke="#6a6680" stroke-width="4"/><circle id="bunny" cx="-40" cy="${HY - 104}" r="22" fill="#d8d4e0" stroke="#6a6680" stroke-width="4"/></g>`);
  // ghost extras: dust coat, sock, headphones
  $('#gh-body').insertAdjacentHTML('afterend', `<path id="gh-coat" d="${GM.ghostBody(0)}" fill="#9e9aac" opacity="0" stroke="#5a5670" stroke-width="7"/>
    <g id="gh-specks" opacity="0">${[[-120, -60], [90, -200], [140, 40], [-60, 110], [30, -10], [-150, -180]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="16" fill="#7a7690"/>`).join('')}</g>`);
  $('#gh-float').insertAdjacentHTML('beforeend', `<g id="gh-sock" opacity="0"><path d="M-40,-300 L30,-320 L42,-250 Q90,-236 86,-200 L-6,-196 Q-30,-240 -40,-300Z" fill="#fff" stroke="#2b2240" stroke-width="7"/><path d="M-40,-286 L32,-306" stroke="#ff3d5a" stroke-width="12"/></g>
    <g id="gh-phones" opacity="0"><path d="M-190,-120 C-200,-360 200,-360 190,-120" stroke="#2b2240" stroke-width="24" fill="none"/><rect x="-232" y="-170" width="70" height="120" rx="28" fill="#ff3d5a" stroke="#2b2240" stroke-width="8"/><rect x="162" y="-170" width="70" height="120" rx="28" fill="#ff3d5a" stroke="#2b2240" stroke-width="8"/></g>`);

  GM.buildFX(); GM.buildUI(EP);
  const shot = (t) => GM.cut(tl, t, '#s-room', SC);
  const cam = (t, cx, cy_, z, rot) => GM.camTo(tl, C, t, cx, cy_, z, 0, 0, rot || 0);
  const camGo = (t, cx, cy_, z, d, ease, rot) => GM.camTo(tl, C, t + .001, cx, cy_, z, d, ease || 'sine.inOut', rot || 0);
  const ghT = (t, a, sx, sy, d, ease) => d ? tl.to('#ghT', { attr: { transform: T(a, sx, sy) }, duration: d, ease: ease || 'power2.inOut' }, t) : tl.set('#ghT', { attr: { transform: T(a, sx, sy) } }, t);
  tl.set({}, {}, DUR);

  GM.ghostIdle(tl, 'gh', DUR, { amp: 6, per: .8 });
  for (let t = 2.6; t < DUR; t += 3.4) GM.kidBlink2(tl, 'kd', t);
  for (let t = 1.3; t < DUR; t += 2.9) GM.ghostBlink(tl, 'gh', t);
  // vacuum motor shake while it runs
  tl.fromTo('#vacS', { x: -2 }, { x: 2, duration: .04, repeat: Math.floor((b6 + .4) / .04), yoyo: true, ease: 'none' }, 0);
  tl.set('#vacS', { x: 0 }, b6 + .45);

  /* kid bopping to music with eyes closed (a beat every 0.25 s) */
  const handle = GM.kidArm('A', ch(1058), cy(1072));
  const bop = (t0, t1) => { let i = 0; for (let t = t0; t < t1 - .2; t += .25, i++) GM.kidPose(tl, 'kd', t, { A: handle, B: GM.kidArm('B', 96, -200 - (i % 2) * 30), head: i % 2 ? 7 : -7, dy: i % 2 ? 6 : 0, lean: i % 2 ? 2 : -2 }, .22, 'sine.inOut'); };

  /* frame 0 */
  gsap.set('#s-room', { visibility: 'visible' });
  const A0 = -35, SX0 = .72, SY0 = 2.27;
  gsap.set('#ghT', { attr: { transform: T(A0, SX0, SY0) } });
  const hL = inv(522, 930, A0, SX0, SY0), hR = inv(522, 1040, A0, SX0, SY0);
  GM.now((t) => {
    GM.ghostArm(t, 'gh', 'L', 0, hL[0], hL[1], 0); GM.ghostArm(t, 'gh', 'R', 0, hR[0], hR[1], 0);
    GM.ghostFace(t, 'gh', 0, 'shock', { quick: 1 }); GM.kidFace2(t, 'kd', 0, { mouth: 'smile', arc: 1, low: .4 }, { quick: 1 });
  });
  gsap.set('#r-lamp', { rotation: 7, svgOrigin: '520 1400' });
  GM.kidPoseNow('kd', { A: handle, B: GM.kidArm('B', 96, -200), head: -7 });
  GM.kidLight('kd', 160); GM.ghostLight('gh', 20);
  GM.now((t) => GM.camTo(t, C, 0, 900, 1090, .96, 0, 0, 2));
  shot(0);

  /* B1 wide: the ghost is being sucked in, clinging to the bending lamp; the kid bops, oblivious */
  cam(0, 900, 1090, .96, 2); camGo(0, 895, 1075, 1.0, b2 - .02, 'power1.out', 0);
  bop(0, b2);
  for (let i = 0; i < 6; i++) ghT(i * .3, A0 + (i % 2 ? -3 : 3), SX0 - (i % 2) * .05, SY0 + (i % 2) * .12, .3, 'sine.inOut');
  tl.to('#r-lamp', { rotation: 10, svgOrigin: '520 1400', duration: .15, repeat: 11, yoyo: true, ease: 'sine.inOut' }, 0);
  GM.burst(tl, 'wVr', .35, 1.4);
  tl.set('#notes', { opacity: 1 }, 0); tl.fromTo('#notes .nt', { y: 0, opacity: 1 }, { y: -60, opacity: 0, duration: .8, stagger: .12, repeat: 2 }, 0);
  tl.set('#notes', { opacity: 0 }, b2);

  /* B2 ghost close-up: silent scream, fingers slipping off the pole one arm at a time */
  shot(b2); cam(b2, 610, 1020, 2.0, -16); camGo(b2, 615, 1025, 2.15, b3 - b2 - .02, 'sine.inOut', -18);
  GM.ghostFace(tl, 'gh', b2, { eye: 'norm', mouth: 'scream', eyes: 1.35, pupil: .5, brows: 'sad' });
  tl.to('#gh-sweat', { opacity: 1, duration: .1 }, b2);
  const sl = inv(600, 990, A0, SX0, SY0);
  GM.ghostArm(tl, 'gh', 'L', b2 + .6, sl[0], sl[1], .12, 'power3.in');
  GM.ghostArm(tl, 'gh', 'R', b2 + 1.2, sl[0] + 30, sl[1] + 60, .12, 'power3.in');
  for (let i = 0; i < 5; i++) ghT(b2 + i * .3, A0 - 4 - (i % 2) * 3, SX0 - .06, SY0 + .25 + (i % 2) * .1, .3, 'sine.inOut');

  /* B3 medium: SHLURP into the nozzle; the lamp springs back */
  shot(b3); tl.set('#kdM', { autoAlpha: 0 }, b3); tl.set('#kdM', { autoAlpha: 1 }, b4); cam(b3, 800, 1200, 1.22, 3); camGo(b3, 820, 1220, 1.3, b4 - b3 - .02);
  GM.ghostArm(tl, 'gh', 'L', b3, 120, 80, 0); GM.ghostArm(tl, 'gh', 'R', b3, 160, 120, 0);
  GM.ghostFace(tl, 'gh', b3, { eye: 'norm', mouth: 'scream', eyes: 1.4, pupil: .45 }, { quick: 1 });
  ghT(b3 + .3, A0, .28, 2.8, .2, 'power2.in');
  tl.to('#ghM', { x: 920 - GX, y: 1385 - (GY - 120 * GS), duration: .36, ease: 'power3.in' }, b3 + .3);
  ghT(b3 + .5, A0, .05, .2, .16, 'power3.in');
  tl.set('#ghM', { autoAlpha: 0 }, b3 + .66);
  tl.to('#r-lamp', { rotation: 0, svgOrigin: '520 1400', duration: 1.0, ease: 'elastic.out(1.2,.25)' }, b3 + .35);
  GM.burst(tl, 'wSl', b3 + .3, 1.0);
  GM.squash(tl, '#vacS', b3 + .66, .92, 1.06, .07);

  /* B4 kid close-up: still bopping, blissful, music notes */
  shot(b4); cam(b4, 1200, 880, 1.8, 3); camGo(b4, 1205, 885, 1.9, b5 - b4 - .02, 'sine.inOut', 2);
  bop(b4, b5); tl.set('#notes', { opacity: 1 }, b4); tl.fromTo('#notes .nt', { y: 0, opacity: 1 }, { y: -60, opacity: 0, duration: .7, stagger: .12, repeat: 1, immediateRender: false }, b4);
  tl.set('#notes', { opacity: 0 }, b5);

  /* B5 insert: the bag balloons into a ghost shape, face pressed against the fabric */
  shot(b5); tl.set('#kdM', { autoAlpha: 0 }, b5); tl.set('#kdM', { autoAlpha: 1 }, b6); cam(b5, 1050, 1190, 2.2, -3); camGo(b5, 1050, 1195, 2.32, b6 - b5 - .02);
  tl.set('#bagFace', { opacity: 1 }, b5);
  tl.fromTo('#bag', { scaleX: 1, scaleY: 1 }, { scaleX: 1.55, scaleY: 1.22, transformOrigin: '50% 100%', duration: .3, ease: 'back.out(2)', immediateRender: false }, b5 + .05);
  for (let i = 0; i < 4; i++) tl.to('#bag', { scaleX: 1.55 + (i % 2 ? .12 : -.08), scaleY: 1.22 + (i % 2 ? -.06 : .08), transformOrigin: '50% 100%', duration: .2, ease: 'sine.inOut' }, b5 + .4 + i * .28);
  GM.burst(tl, 'wMm', b5 + .3, 1.1);

  /* B6 medium: vacuum sputters and dies, headphones off, double take */
  shot(b6); cam(b6, 1130, 1060, 1.35, 2); camGo(b6, 1130, 1050, 1.42, b7 - b6 - .02);
  GM.kidPose(tl, 'kd', b6, { A: handle, B: GM.kidArm('B', 96, -200), head: 0 }, 0);
  GM.kidFace2(tl, 'kd', b6, { mouth: 'smile', arc: 1, low: .4 }, { quick: 1 });
  GM.kidPose(tl, 'kd', b6 + .45, { A: handle, B: GM.kidArm('B', 110, -470, 1), head: 4 }, .15, 'power2.out');
  tl.to('#kphones', { y: -90, opacity: 0, duration: .18, ease: 'power2.in' }, b6 + .5);   // lifted off and gone
  GM.kidFace2(tl, 'kd', b6 + .6, { mouth: 'neutral', look: [-.6, .8] });
  GM.kidPose(tl, 'kd', b6 + .65, { A: handle, B: GM.kidArm('B', 96, -200), head: 8 }, .2);
  GM.kidFace2(tl, 'kd', b6 + 1.0, 'shock', { quick: 1 }); GM.squash(tl, '#kd-head', b6 + 1.0, 1.08, .94, .07, '50% 100%');
  GM.kidPose(tl, 'kd', b6 + 1.0, { A: handle, B: GM.kidArm('B', 200, -470), head: -6, dy: -8 }, .08, 'power3.out');
  tl.set('#bag', { scaleX: 1.6, scaleY: 1.2, transformOrigin: '50% 100%' }, b6);

  /* B7 he unzips the bag; it trembles */
  shot(b7); cam(b7, 1100, 1120, 1.5, -2); camGo(b7, 1095, 1130, 1.6, b8 - b7 - .02, 'power1.in');
  GM.kidPose(tl, 'kd', b7, { A: GM.kidArm('A', ch(1090), cy(1075)), B: GM.kidArm('B', 96, -210), head: 12, lean: -3, dy: 10 }, 0);
  GM.kidFace2(tl, 'kd', b7, { mouth: 'flat', worry: .8, look: [-.5, .8], sweat: 1 }, { quick: 1 });
  GM.kidPose(tl, 'kd', b7 + .6, { A: GM.kidArm('A', ch(1080), cy(1250)), B: GM.kidArm('B', 96, -210), head: 14, lean: -4, dy: 14 }, .35, 'power1.inOut');
  tl.fromTo('#zip', { drawSVG: '0% 100%' }, { drawSVG: '100% 100%', duration: .35, ease: 'power1.inOut', immediateRender: false }, b7 + .6);
  tl.to('#bag', { x: 4, duration: .05, repeat: 13, yoyo: true, ease: 'none' }, b7 + .9);

  /* B8 wide: POOF. Dust cloud, the ghost pops out grey with a sock on its head */
  shot(b8); cam(b8, 1010, 1060, 1.0, 2); camGo(b8, 1010, 1060, 1.08, b9 - b8 - .02, 'power2.out');
  tl.set('#bag', { scaleX: 1, scaleY: 1, x: 0 }, b8); tl.set('#bagFace', { opacity: 0 }, b8);
  tl.set('#dust', { opacity: 1 }, b8);
  tl.fromTo('#dust .d', { scale: .2, x: 0, y: 0, opacity: 1, transformOrigin: '50% 50%' }, { scale: 1.6, x: (i) => Math.cos(i) * 200, y: (i) => Math.sin(i * 1.7) * 140 - 60, opacity: 0, duration: 1.2, ease: 'power3.out', immediateRender: false }, b8);
  tl.set('#ghM', { autoAlpha: 1, x: 860 - GX }, b8); ghT(b8, 0, 1, 1);
  tl.set(['#gh-coat', '#gh-specks', '#gh-sock'], { opacity: 1 }, b8);
  tl.set(['#gh-blinkL', '#gh-blinkR'], { attr: { fill: '#9e9aac' } }, b8); tl.set(['#gh-blinkL', '#gh-blinkR'], { attr: { fill: '#e6f3ff' } }, b10 + .05);
  GM.ghostArm(tl, 'gh', 'L', b8, -250, 40, 0); GM.ghostArm(tl, 'gh', 'R', b8, 250, 40, 0);
  tl.set('#ghM', { y: 300 }, b8 + .001); tl.to('#ghM', { y: 0, duration: .3, ease: 'back.out(2.2)' }, b8 + .002);
  GM.squash(tl, '#gh-float', b8 + .3, .8, 1.15);
  GM.ghostFace(tl, 'gh', b8, { eye: 'norm', mouth: 'dot', eyes: .8 }, { quick: 1 });
  GM.kidFace2(tl, 'kd', b8, 'shock', { quick: 1 }); GM.kidPose(tl, 'kd', b8, 'shock', .1, 'power3.out');
  GM.burst(tl, 'wPf', b8 + .05, 1.0); GM.shake(tl, '#cam-r svg', b8, .3, 8);

  /* B9 ghost close-up: deadpan... AH... AH... (inhales, puffs up) */
  shot(b9); tl.set('#kdM', { autoAlpha: 0 }, b9); tl.set('#kdM', { autoAlpha: 1 }, b10); cam(b9, 860, 930, 2.0, 2); camGo(b9, 860, 940, 2.15, b10 - b9 - .02, 'power1.in');
  GM.ghostFace(tl, 'gh', b9, { eye: 'norm', mouth: 'dot', eyes: .85, look: [0, 6] }, { quick: 1 });
  GM.ghostFace(tl, 'gh', b9 + .35, { eye: 'norm', mouth: 'o', eyes: .9, brows: 'up' });
  tl.to('#gh-float', { scaleX: 1.08, scaleY: 1.1, transformOrigin: '50% 100%', duration: .5, ease: 'sine.out' }, b9 + .35);
  GM.ghostFace(tl, 'gh', b9 + 1.0, { eye: 'shut', mouth: 'o', brows: 'up' });
  tl.to('#gh-float', { scaleX: 1.15, scaleY: 1.22, rotation: -6, transformOrigin: '50% 100%', duration: .6, ease: 'sine.out' }, b9 + 1.0);
  GM.burst(tl, 'wAh', b9 + .35, 1.3);

  /* B10 wide: ACHOO! all the dust blows onto the kid; the ghost comes out clean */
  shot(b10); cam(b10, 1060, 1000, 1.06, -2); camGo(b10, 1070, 1000, 1.14, b11 - b10 - .02, 'power2.out');
  tl.set('#gh-float', { scaleX: 1, scaleY: 1, rotation: 0 }, b10);
  GM.squash(tl, '#gh-float', b10, 1.15, .82, .08);
  tl.to('#ghT', { attr: { transform: T(14, 1, 1) }, duration: .08, ease: 'power3.out' }, b10);
  tl.to('#ghT', { attr: { transform: T(0, 1, 1) }, duration: .5, ease: 'elastic.out(1,.4)' }, b10 + .1);
  GM.ghostFace(tl, 'gh', b10, { eye: 'shut', mouth: 'scream' }, { quick: 1 });
  tl.set(['#gh-coat', '#gh-specks'], { opacity: 0 }, b10 + .05);
  tl.to('#gh-sock', { x: 600, y: -300, rotation: 400, transformOrigin: '50% 50%', duration: .6, ease: 'power2.out' }, b10 + .02);
  tl.set('#gh-sock', { opacity: 0 }, b10 + .62);
  tl.set('#spray', { opacity: 1 }, b10);
  tl.fromTo('#spray .sp', { x: 0, y: 0, opacity: 1, scale: .4, transformOrigin: '50% 50%' }, { x: (i) => 280 + (i % 6) * 30, y: (i) => -60 + (i % 5) * 30, scale: 1.4, opacity: 0, duration: .45, ease: 'power2.out', stagger: .01, immediateRender: false }, b10);
  tl.set('#kdM', { filter: 'grayscale(.85) brightness(.82)' }, b10 + .12); tl.set('#kdustHair', { opacity: 1 }, b10 + .12);
  tl.to('#kd-tuft', { attr: { transform: `rotate(60 8 ${GM.K.headY - 116})` }, duration: .1 }, b10 + .12);
  tl.to('#kd-hairS', { x: 18, duration: .1 }, b10 + .12);
  GM.kidFace2(tl, 'kd', b10 + .12, { mouth: 'flat', lid: .5 }, { quick: 1 });
  GM.kidPose(tl, 'kd', b10 + .12, { A: GM.kidArm('A', -96, -180), B: GM.kidArm('B', 96, -180), head: 6, lean: 6, dy: 4 }, .08, 'power3.out');
  GM.burst(tl, 'wCh', b10 + .02, 1.1); GM.shake(tl, '#cam-r svg', b10, .25, 7);
  GM.ghostFace(tl, 'gh', b10 + .7, { eye: 'norm', mouth: 'smile', blush: .8 });

  /* B11 two-shot: the ghost wears the headphones and bops; the dusty kid stares. One blink. A dust bunny falls. */
  shot(b11); cam(b11, 1030, 960, 1.25, 2); camGo(b11, 1035, 965, 1.32, END - b11 - .02);
  tl.set('#gh-phones', { opacity: 1 }, b11);
  GM.ghostFace(tl, 'gh', b11, 'happy', { quick: 1 });
  for (let t = b11, i = 0; t < END - .2; t += .25, i++) tl.to('#ghT', { attr: { transform: T(i % 2 ? 7 : -7, 1, 1) }, duration: .22, ease: 'sine.inOut' }, t);
  GM.ghostArm(tl, 'gh', 'L', b11, -240, -120, 0); GM.ghostArm(tl, 'gh', 'R', b11, 240, -120, 0);
  for (let t = b11, i = 0; t < END - .2; t += .25, i++) { GM.ghostArm(tl, 'gh', 'L', t, -240, i % 2 ? -150 : -90, .2); GM.ghostArm(tl, 'gh', 'R', t, 240, i % 2 ? -90 : -150, .2); }
  tl.set('#notes', { opacity: 1, x: -360, y: 120 }, b11); tl.fromTo('#notes .nt', { y: 0, opacity: 1 }, { y: -60, opacity: 0, duration: .7, stagger: .12, repeat: 2, immediateRender: false }, b11);
  GM.kidFace2(tl, 'kd', b11, { mouth: 'flat', lid: .55 }, { quick: 1 });
  GM.kidPose(tl, 'kd', b11, { A: GM.kidArm('A', -96, -180), B: GM.kidArm('B', 96, -180), head: 4 }, 0);
  tl.to(['#kd-lidA', '#kd-lidB'], { attr: { transform: 'scale(1 1)' }, duration: .06 }, b11 + 1.2);
  tl.to(['#kd-lidA', '#kd-lidB'], { attr: { transform: 'scale(1 0.55)' }, duration: .08 }, b11 + 1.28);
  tl.to('#bunny', { y: 330, x: 30, duration: .5, ease: 'power2.in' }, b11 + 1.6);

  GM.applyBlinks(tl);
  GM.animateUI(tl, EP);
  window.QA_EXEMPT = [[b3 + .25, b3 + .7]];
  tl.seek(0);
})();
