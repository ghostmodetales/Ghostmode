/* CASE FILES · CASE #1 "The Cookie Thief" — format: mystery with first-person narration and a self-incriminating twist.
   Clue planted for rewatches: crumbs on the kid's hoodie from frame 0. */
(function () {
  gsap.registerPlugin(DrawSVGPlugin, CustomEase);
  const EP = window.EP, TL = EP.TL, END = EP.END, DUR = EP.DUR, $ = GM.$;
  const tl = gsap.timeline({ paused: true });
  window.__timelines = window.__timelines || {}; window.__timelines.main = tl;
  const SC = ['#s-kitchen'], C = '#cam-k';
  const n1 = TL.n1, n2 = TL.n2, g1 = TL.g1, n3 = TL.n3, n4 = TL.n4, n5 = TL.n5, n6 = TL.n6, g2 = TL.g2;
  const FONT = 'font-family="GMDisplay"';
  const KX = 820, KS = 1.15, GX = 305, GY = 1060, GS = .55;
  const rng = GM.rng(11);
  let crumbs = ''; for (let i = 0; i < 16; i++) { const x = 1130 - i * 42 - rng() * 14, y = 1418 + Math.sin(i * 1.3) * 18 + rng() * 10; crumbs += `<circle cx="${x.toFixed(0)}" cy="${y.toFixed(0)}" r="${(6 + rng() * 6).toFixed(1)}" fill="#a8642a" stroke="#5a2a08" stroke-width="2"/>`; }

  $(C).innerHTML = GM.svg(2200, 1920, `
    ${GM.setKitchen('k', { night: true, lampOn: false, sky: ['#141a4a', '#3a2a7a'], wall: '#6fb8b0', wall2: '#3f8a84' })}
    <g id="floorCrumbs">${crumbs}</g>
    <g id="phoneT"><rect x="1800" y="1010" width="70" height="128" rx="12" fill="#1a1d2e" stroke="#0a0b14" stroke-width="5" transform="rotate(-8 1835 1138)"/><circle cx="1828" cy="1036" r="9" fill="#ff2d3a" transform="rotate(-8 1835 1138)"/></g>
    <g id="cookie" opacity="0"><circle cx="1560" cy="1128" r="30" fill="#c9843e" stroke="#6a3a10" stroke-width="5"/><circle cx="1550" cy="1120" r="5" fill="#3a1a06"/><circle cx="1572" cy="1134" r="5" fill="#3a1a06"/><circle cx="1556" cy="1140" r="4" fill="#3a1a06"/></g>
    ${GM.lightRig('L', 'night')}
    <g id="spot" opacity="0"><ellipse cx="305" cy="1010" rx="230" ry="300" fill="url(#k-warm)" style="mix-blend-mode:screen"/></g>
    <g id="ghM"><g transform="translate(${GX},${GY}) scale(${GS})"><g id="ghS">${GM.ghostPro('gh', { armL: [-140, 60], armR: [140, 60], shadow: 0 })}</g></g></g>
    <g id="kdM"><g transform="translate(${KX},1400) scale(${KS})">${GM.kidPro('kd')}</g></g>
  `);

  // torch in the kid's right hand: beam points along the forearm, so aiming the arm aims the light
  const hy = GM.K.shY + GM.K.U + GM.K.F + 6;
  $('#kd-handB').insertAdjacentHTML('afterbegin', `<defs><linearGradient id="beamG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff3b0" stop-opacity=".95"/><stop offset="1" stop-color="#ffcf7a" stop-opacity="0"/></linearGradient></defs><g id="torch">
    <path id="beam" d="M${GM.K.shX - 18},${hy + 30} L${GM.K.shX - 150},${hy + 620} L${GM.K.shX + 150},${hy + 620} L${GM.K.shX + 18},${hy + 30}Z" fill="url(#beamG)" opacity=".85" style="mix-blend-mode:screen"/>
    <rect x="${GM.K.shX - 16}" y="${hy - 6}" width="32" height="56" rx="8" fill="#ffd23f" stroke="#7a5a00" stroke-width="5"/><rect x="${GM.K.shX - 20}" y="${hy + 34}" width="40" height="20" rx="6" fill="#fff6c8" stroke="#7a5a00" stroke-width="4"/></g>`);
  // phone held in front of the chest (screen to camera), with the night clip on it
  $('#kd-lean').insertAdjacentHTML('beforeend', `<g id="kphone" opacity="0"><g transform="translate(0 -300) rotate(-6)"><rect x="-62" y="-104" width="124" height="208" rx="18" fill="#1a1d2e" stroke="#0a0b14" stroke-width="6"/>
    <rect x="-52" y="-86" width="104" height="168" rx="6" fill="#2a8a4a"/><circle cx="-36" cy="-70" r="6" fill="#ff2d3a"/>
    <g fill="#0f3a1e"><circle cx="8" cy="-20" r="20"/><path d="M-12,4 L28,4 L30,60 L-14,60Z"/><path d="M-12,10 L-50,0 M28,10 L-20,0" stroke="#0f3a1e" stroke-width="10" stroke-linecap="round"/></g></g></g>`);
  // crumbs on his own hoodie: the clue (visible from frame 0)
  $('#kd-torso').insertAdjacentHTML('beforeend', `<g id="kcrumbs">${[[-40, -300], [30, -262], [-10, -236], [52, -320], [-58, -250]].map(([x, y], i) => `<circle cx="${x}" cy="${y}" r="${5 + (i % 2) * 2}" fill="#a8642a" stroke="#5a2a08" stroke-width="2"/>`).join('')}</g>`);
  $('#kd-head').insertAdjacentHTML('beforeend', `<g id="zz" opacity="0" ${FONT} font-size="54" fill="#fff" stroke="#0f3a1e" stroke-width="4" paint-order="stroke"><text class="z" x="90" y="-560">Z</text><text class="z" x="130" y="-620" font-size="40">z</text></g>
    <circle id="cheekCrumb" cx="48" cy="-418" r="7" fill="#a8642a" stroke="#5a2a08" stroke-width="2"/>`);
  // TOLD YOU sign
  $('#gh-float').insertAdjacentHTML('beforeend', `<g id="gh-sign" opacity="0"><g transform="rotate(-5 0 -420)"><rect x="-210" y="-520" width="420" height="170" rx="18" fill="#fff6d6" stroke="#2b2240" stroke-width="10"/>
    <text x="0" y="-410" text-anchor="middle" ${FONT} font-size="96" fill="#ff3d5a">TOLD YOU</text></g></g>`);

  GM.buildFX(); GM.buildUI(EP);

  const shot = (t) => GM.cut(tl, t, '#s-kitchen', SC);
  const cam = (t, cx, cy, z, rot) => GM.camTo(tl, C, t, cx, cy, z, 0, 0, rot || 0);
  const camGo = (t, cx, cy, z, d, ease, rot) => GM.camTo(tl, C, t + .001, cx, cy, z, d, ease || 'sine.inOut', rot || 0);
  const kidAt = (t, x) => tl.set('#kdM', { x: x - KX }, t);
  const ghostAt = (t, x, y, s) => { tl.set('#ghM', { x: x - GX, y: y - GY }, t); tl.set('#ghS', { scale: s / GS, transformOrigin: '0px 0px' }, t); };
  const vis = (t, sel, on) => tl.set(sel, { autoAlpha: on ? 1 : 0 }, t);
  const ch = (x) => ((x - KX) / KS);       // world x -> kid character coords
  const cy = (y) => ((y - 1400) / KS);
  tl.set({}, {}, DUR);

  GM.ghostIdle(tl, 'gh', DUR, { amp: 8, per: .9 });
  for (let t = 2.4; t < DUR; t += 3.3) GM.kidBlink2(tl, 'kd', t);
  for (let t = 1.2; t < DUR; t += 2.6) GM.ghostBlink(tl, 'gh', t);
  tl.fromTo('#kd-torso', { scaleY: 1 }, { scaleY: 1.012, transformOrigin: '50% 100%', duration: 1.4, repeat: Math.floor(DUR / 1.4), yoyo: true, ease: 'sine.inOut' }, 0);

  /* frame 0 */
  gsap.set('#s-kitchen', { visibility: 'visible' });
  gsap.set('#k-cookies', { opacity: 0 }); gsap.set('#k-jarLid', { x: 120, y: 520, rotation: 70, transformOrigin: '50% 50%' });
  gsap.set('#k-clockH', { rotation: 90, svgOrigin: '0 0' }); gsap.set('#k-clockM', { rotation: -30, svgOrigin: '0 0' });
  gsap.set('#L-Lamb', { opacity: .5 }); gsap.set('#ghM', { autoAlpha: 0 });
  const aimJar = { A: GM.kidArm('A', -96, -200), B: GM.kidArm('B', ch(1200), cy(940)), head: 6, lean: 2 };
  GM.kidPoseNow('kd', aimJar);
  GM.now((t) => { GM.kidFace2(t, 'kd', 0, 'suspicious', { quick: 1 }); GM.kidLook(t, 'kd', 0, .8, .01); });
  GM.kidLight('kd', 0); GM.ghostLight('gh', 180);
  shot(0);

  /* S1 (0 - n1+2.05): torch on the empty jar, crumbs, open lid on the floor */
  const s1b = n1 + 1.6;
  cam(0, 990, 960, 1.0, -2); camGo(0, 1000, 960, 1.12, s1b - .02, 'power1.out', 0);
  tl.fromTo('#beam', { opacity: .35 }, { opacity: .85, duration: .06, repeat: 3, yoyo: true, ease: 'steps(1)' }, 0);
  tl.set('#beam', { opacity: .85 }, .3);
  GM.lipsync(tl, 'kd', 'n1', n1, { rest: 'flat' });
  GM.kidPose(tl, 'kd', .95, Object.assign({}, aimJar, { B: GM.kidArm('B', ch(1000), cy(1420)), head: 10 }), .35, 'power2.inOut');   // torch down to the crumbs
  GM.kidLook(tl, 'kd', .95, .4);

  /* S1b (n1+2.05 - n2): insert, clock hits 3:00 */
  shot(s1b); cam(s1b, 820, 270, 2.6, 3); camGo(s1b, 820, 270, 2.8, n2 - s1b - .02, 'power2.out', 3);
  tl.to('#k-clockM', { rotation: -6, svgOrigin: '0 0', duration: .08, ease: 'power4.out' }, n1 + 2.2);
  tl.to('#k-clockM', { rotation: 0, svgOrigin: '0 0', duration: .08, ease: 'power4.out' }, n1 + 2.7);
  tl.to('#L-Lred', { opacity: .35, duration: .06, yoyo: true, repeat: 1 }, n1 + 2.7);

  /* S2 (n2 - g1): whip along the crumb trail to the fridge; it creaks open; the ghost is inside */
  shot(n2); kidAt(n2, 2600);
  cam(n2, 1050, 1300, 1.3, -4); GM.camTo(tl, C, n2 + .001, 360, 1040, 1.45, .45, 'power3.inOut', 0);
  camGo(n2 + .46, 330, 1020, 1.6, g1 - n2 - .48, 'sine.inOut');
  tl.set('#spot', { opacity: .7 }, n2);
  tl.to('#k-fdoor', { scaleX: .15, svgOrigin: '148 1074', duration: .7, ease: 'power2.inOut' }, n2 + .4);
  vis(n2 + .45, '#ghM', 1);
  GM.now((t) => GM.ghostFace(t, 'gh', 0, 'neutral', { quick: 1 }));
  tl.set('#spot', { opacity: 1 }, n2 + 1.05); tl.set('#L-Lamb', { opacity: .3 }, n2 + 1.05);
  GM.ghostFace(tl, 'gh', n2 + 1.05, 'shock', { quick: 1 }); GM.squash(tl, '#gh-float', n2 + 1.05, .86, 1.12);
  GM.ghostArm(tl, 'gh', 'L', n2 + 1.05, -250, -160, .12, 'power3.out'); GM.ghostArm(tl, 'gh', 'R', n2 + 1.05, 250, -160, .12, 'power3.out');
  GM.CAM.hit(tl, C, n2 + 1.05, [318, 1000], 1.9);

  /* S2b (g1 - n3): close-up "It wasn't me!", arms waving, sweat */
  shot(g1); cam(g1, 305, 990, 2.1, 2); camGo(g1, 305, 985, 2.2, n3 - g1 - .02);
  GM.ghostFace(tl, 'gh', g1, 'nervous'); GM.lipsync(tl, 'gh', 'g1', g1, { rest: 'wobble' });
  for (let i = 0; i < 4; i++) { GM.ghostArm(tl, 'gh', 'L', g1 + i * .22, -240 - (i % 2) * 40, -120 + (i % 2) * 70, .2); GM.ghostArm(tl, 'gh', 'R', g1 + i * .22, 240 + (i % 2) * 40, -50 - (i % 2) * 70, .2); }

  /* S3 (n3 - n3+1.35): kid close-up, squint "That's what they all say." */
  const s3b = n3 + 1.5;
  shot(n3); kidAt(n3, KX); vis(n3, '#ghM', 0); tl.set('#spot', { opacity: 0 }, n3);
  cam(n3, 840, 900, 1.75, -2); camGo(n3, 840, 905, 1.85, s3b - n3 - .02);
  GM.kidPose(tl, 'kd', n3, { A: GM.kidArm('A', -40, -260, 1), B: GM.kidArm('B', 20, -380, 1), head: -8 }, 0);   // chin-stroke
  GM.kidFace2(tl, 'kd', n3, 'smug', { quick: 1 }); GM.kidLook(tl, 'kd', n3, -.5, .01);
  GM.lipsync(tl, 'kd', 'n3', n3, { rest: 'smirk' });
  tl.set('#torch', { autoAlpha: 0 }, n3);

  /* S3b (n3+1.35 - n4): "So I set a trap." places the cookie, phone recording, lights out */
  shot(s3b); kidAt(s3b, 1400); tl.set('#L-Lamb', { opacity: .3 }, s3b);
  cam(s3b, 1610, 1080, 1.15, 2); camGo(s3b, 1630, 1090, 1.24, n4 - s3b - .02);
  GM.kidPose(tl, 'kd', s3b, GM.KPOSE.reach(ch(1560), cy(1080)), 0);
  GM.kidFace2(tl, 'kd', s3b, 'happy', { quick: 1 }); GM.kidLook(tl, 'kd', s3b, .7, .01);
  GM.kidPose(tl, 'kd', s3b + .1, GM.KPOSE.reach(ch(1560), cy(1132)), .15, 'power2.out');
  vis(n3 + 1.85, '#cookie', 1); GM.squash(tl, '#cookie', n3 + 1.85, .8, 1.15, .07);
  GM.kidPose(tl, 'kd', n3 + 2.1, 'pointR', .2, 'back.out(1.6)'); GM.kidFace2(tl, 'kd', n3 + 2.1, 'smug');
  tl.set('#L-Ldark', { opacity: .9 }, n4 - .14);

  /* S4 (n4 - n5): the phone's night-vision footage. Someone sleepwalks in and eats the cookie. */
  shot(n4); kidAt(n4, 2500); tl.set('#L-Ldark', { opacity: 0 }, n4); tl.set('#L-Lamb', { opacity: .2 }, n4);
  tl.set('#nv', { visibility: 'visible' }, n4); tl.set(C, { filter: 'grayscale(1) brightness(1.45) contrast(1.25)' }, n4);
  tl.set('#phoneT', { autoAlpha: 0 }, n4);
  cam(n4, 1560, 1050, 1.05); camGo(n4, 1560, 1050, 1.12, n5 - n4 - .02, 'none');
  [0, 1, 2, 3, 4].forEach((i) => { tl.set(`#nv .ts span:nth-child(${i + 1})`, { opacity: 1 }, n4 + i * .8); if (i) tl.set(`#nv .ts span:nth-child(${i})`, { opacity: 0 }, n4 + i * .8); });
  tl.to('#nv .rec i', { opacity: 0, duration: .01, repeat: 7, yoyo: true, repeatDelay: .4 }, n4);
  const zombie = { A: GM.kidArm('A', -300, -330), B: GM.kidArm('B', -120, -340) };
  GM.kidPose(tl, 'kd', n4, Object.assign({ head: 12 }, zombie), 0);
  GM.kidFace2(tl, 'kd', n4, { mouth: 'neutral', lid: .96 }, { quick: 1 });
  tl.set('#zz', { opacity: 1 }, n4); tl.fromTo('#zz .z', { y: 0, opacity: 1 }, { y: -40, opacity: 0, duration: .9, stagger: .3, repeat: 3 }, n4);
  const wT = n4 + 1.1, wD = 2.0;
  GM.kidWalk(tl, 'kd', wT, wD, 2500 - 1440 > 0 ? -(2500 - 1440) : 0, { root: '#kdM', x0: 2500 - KX, scale: KS, step: .45, lift: 22, arms: zombie, head: 12 });
  GM.kidPose(tl, 'kd', wT + wD + .05, { A: zombie.A, B: GM.kidArm('B', ch(1560) - (1440 - KX) / KS, cy(1130)), head: 14 }, .2);
  tl.set('#cookie', { autoAlpha: 0 }, n4 + 3.35);
  GM.kidPose(tl, 'kd', n4 + 3.35, { A: zombie.A, B: GM.kidArm('B', 30, -400, 1), head: 8 }, .15, 'power2.out');
  GM.kidFace2(tl, 'kd', n4 + 3.45, { mouth: 'e', lid: .96 }, { quick: 1 });
  for (let i = 0; i < 3; i++) GM.kidFace2(tl, 'kd', n4 + 3.6 + i * .15, { mouth: i % 2 ? 'neutral' : 'e', lid: .96 }, { quick: 1 });

  /* S5 (n5 - n6): morning, the kid watches the clip on his phone. "Wait." */
  shot(n5); kidAt(n5, KX); tl.set('#nv', { visibility: 'hidden' }, n5); tl.set(C, { filter: 'none' }, n5);
  tl.set('#zz', { opacity: 0 }, n5); tl.set('#kphone', { opacity: 1 }, n5); tl.set('#phoneT', { autoAlpha: 1 }, n5);
  tl.set('#L-Lamb', { opacity: .1, attr: { fill: '#fff6d6' } }, n5); tl.set('#k-moon', { opacity: 0 }, n5); tl.set('#k-sun', { opacity: 1 }, n5);
  tl.set('#k-sky', { opacity: 1 }, n5); tl.set('#k-cookies', { opacity: 1 }, n5); tl.set('#k-jarLid', { x: 0, y: 0, rotation: 0 }, n5);
  GM.kidPose(tl, 'kd', n5, 'phone', 0); GM.kidFace2(tl, 'kd', n5, { mouth: 'smirk', lid: .3, look: [0, .7] }, { quick: 1 });
  cam(n5, 820, 960, 1.55, -2); camGo(n5, 820, 950, 1.7, n6 - n5 - .02, 'power2.in');
  GM.kidFace2(tl, 'kd', n5 + .05, { mouth: 'flat', look: [0, .8], browY: -10, worry: .3 });
  GM.lipsync(tl, 'kd', 'n5', n5 + .02, { rest: 'flat' });
  GM.kidFace2(tl, 'kd', n5 + .7, { mouth: 'flat', lid: .4, angry: .6, look: [-.4, .7] });

  /* S6 (n6 - g2): snap zoom on his face. "That's me." A crumb falls off his cheek. */
  shot(n6); cam(n6, 820, 880, 2.3, 3); camGo(n6, 820, 880, 2.45, g2 - n6 - .02, 'sine.out', 0);
  GM.kidFace2(tl, 'kd', n6, 'shock', { quick: 1 }); GM.lipsync(tl, 'kd', 'n6', n6, { map: ['shout', 'o', 'shout', 'shout'], rest: 'shout' });
  GM.squash(tl, '#kd-head', n6, 1.06, .95, .08, '50% 100%');
  tl.to('#cheekCrumb', { y: 260, rotation: 200, duration: .5, ease: 'power2.in' }, n6 + .7);

  /* S7 (g2 - END): the ghost pops up behind him with a sign. "Told you." He facepalms. */
  shot(g2); ghostAt(g2, 1110, 1200, .78); vis(g2, '#ghM', 1);
  tl.set('#gh-sign', { opacity: 1 }, g2);
  GM.ghostArm(tl, 'gh', 'L', g2, -190, -400, 0); GM.ghostArm(tl, 'gh', 'R', g2, 190, -400, 0);
  GM.ghostFace(tl, 'gh', g2, 'smug', { quick: 1 }); GM.lipsync(tl, 'gh', 'g2', g2 + .05, { rest: 'smirk' });
  tl.set('#ghM', { y: 1200 - GY + 300 }, g2 + .001); tl.to('#ghM', { y: 1200 - GY - 160, duration: .3, ease: 'back.out(2)' }, g2 + .002);
  GM.kidFace2(tl, 'kd', g2, { mouth: 'shout', eyes: 1.2, pupil: .6, browY: -14 }, { quick: 1 });
  cam(g2, 940, 870, 1.08, -2); camGo(g2, 950, 875, 1.16, END - g2 - .02);
  GM.kidPose(tl, 'kd', g2 + .85, 'facepalm', .1, 'power3.out'); tl.to('#kphone', { y: 400, rotation: 40, opacity: 0, transformOrigin: '50% 50%', duration: .35, ease: 'power2.in' }, g2 + .85);
  GM.kidFace2(tl, 'kd', g2 + .85, { mouth: 'frown', lid: .85 }, { quick: 1 });
  tl.to('#gh-sign', { rotation: 6, transformOrigin: '50% 100%', duration: .25, yoyo: true, repeat: 3, ease: 'sine.inOut' }, g2 + .4);

  GM.applyBlinks(tl);
  GM.animateUI(tl, EP);
  window.QA_EXEMPT = [[n2, n2 + .5], [wT - .5, wT + 1.35]];   // whip-pan + the walk-in entrance from off-frame
  tl.seek(0);
})();
