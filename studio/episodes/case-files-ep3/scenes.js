/* CASE FILES · CASE #3 "Who keeps using his bathroom?" — first episode on the motion + lighting engine v2 (lib/motion.js).
   Opening = an unexpected ACTION on frame 0 (shower curtain ripping open, toilet paper streaming across the lens, the duck
   flying at the camera), not a title card. Clue planted for rewatches: the towel is missing from the rack from frame 0
   (the ghost is wearing it), and the kid's slippers by the tub match the footprints. */
(function () {
  gsap.registerPlugin(DrawSVGPlugin, CustomEase);
  const EP = window.EP, TL = EP.TL, END = EP.END, DUR = EP.DUR, $ = GM.$;
  const tl = gsap.timeline({ paused: true });
  window.__timelines = window.__timelines || {}; window.__timelines.main = tl;
  const SC = ['#s-room'], C = '#cam-r';
  const n1 = TL.n1, n2 = TL.n2, g1 = TL.g1, n3 = TL.n3, n4 = TL.n4, n5 = TL.n5, n6 = TL.n6, g2 = TL.g2;
  const KX = 1400, KY = 1500, KS = 1.15, GX = 1100, GY = 1000, GS = .55;
  const FACE = (y) => y - 523;                       // kid face centre (world) for feet at y
  const brush = (s) => `<g transform="scale(${s || 1})"><rect x="-8" y="-120" width="16" height="140" rx="8" fill="#ff3d5a" stroke="#7a0a1a" stroke-width="4"/>
    <rect x="-14" y="-150" width="28" height="40" rx="8" fill="#fff" stroke="#3a3a6a" stroke-width="4"/><path d="M-12,-150 v-14 M-4,-150 v-16 M4,-150 v-16 M12,-150 v-14" stroke="#7fe8ff" stroke-width="5"/></g>`;
  const towel = `<path d="M-150,-290 Q0,-380 150,-290 Q170,-240 120,-222 Q0,-250 -120,-222 Q-170,-240 -150,-290Z" fill="#7ad04a" stroke="#2a6a1a" stroke-width="7"/>
    <path d="M60,-330 Q140,-400 120,-300" fill="#7ad04a" stroke="#2a6a1a" stroke-width="7"/><path d="M-120,-262 H120" stroke="#fff" stroke-width="10" opacity=".6"/>`;
  const foam = `<g id="gh-foam" opacity="0">${[-70, -40, -10, 20, 50, 80, -55, 35, -20].map((x, i) => `<circle cx="${x}" cy="${-30 + (i > 5 ? 26 : (i % 2) * 10)}" r="${i > 5 ? 20 : 26}" fill="#fff" stroke="#bfe6ff" stroke-width="4"/>`).join('')}</g>`;

  $(C).innerHTML = GM.svg(2200, 1920, `
    ${GM.premiumDefs('r')}${GM.scanDefs('r')}${GM.motionDefs()}
    <defs>${GM.charLightDefs('r', 'night', { keySide: -1, rim: '#9fe6ff', bounce: '#ffb04a', wrap: '#7a6aff', bounceA: .5 })}
      ${GM.charLightDefs('r', 'day', { keySide: 1, rim: '#fff2c8', bounce: '#7fe8de', wrap: '#ffd8a8', wrapA: .25, bounceA: .45 })}
      ${GM.charLightDefs('r', 'mirror', { keySide: 1, rim: '#bff6ff', bounce: '#ff9ad0', wrap: '#9ad8f0', wrapA: .4 })}</defs>
    <g id="bg">${GM.setBathroom('r', { night: true })}
      <g id="slippers"><g transform="translate(860 1452)"><path d="M-56,0 Q-56,-26 0,-26 Q50,-26 56,0Z" fill="#3fb6ff" stroke="#123a6a" stroke-width="5"/></g><g transform="translate(980 1460)"><path d="M-56,0 Q-56,-26 0,-26 Q50,-26 56,0Z" fill="#3fb6ff" stroke="#123a6a" stroke-width="5"/></g></g>
      <ellipse id="powderPatch" cx="1250" cy="1640" rx="480" ry="90" fill="#fbfbff" opacity="0"/>
      <g id="prints" opacity="1"></g>
    </g>
    ${GM.reflect('kdRef', '#kdM', 1500, { opacity: .2, fade: 360 })}
    ${GM.reflect('ghRef', '#ghM', 1404, { opacity: .16, fade: 360 })}
    <g id="powderFx" opacity="0"></g>
    <g id="ghM"><g transform="translate(${GX},${GY}) scale(${GS})"><g id="ghS">${GM.ghostPro('gh', { armL: [-140, 60], armR: [140, 60], shadow: .2 })}</g></g></g>
    <g id="kdM"><g id="kdR" transform="translate(${KX},${KY}) scale(${KS})">${GM.kidPro('kd')}</g></g>
    <g id="tpFly" opacity="0"><path id="tpPath" d="M1930,1040 C1700,1120 1500,1420 1200,1230 S700,1380 300,1150 S-200,1300 -500,1050" stroke="#fff" stroke-width="70" fill="none" stroke-linecap="round"/>
      <path d="M1930,1040 C1700,1120 1500,1420 1200,1230 S700,1380 300,1150 S-200,1300 -500,1050" stroke="#cfd6ff" stroke-width="70" stroke-dasharray="4 60" fill="none" opacity=".7" id="tpPath2"/></g>
    <g id="duckFly" opacity="0"><g transform="translate(760 1000)"><g class="in"><ellipse cx="0" cy="12" rx="52" ry="34" fill="#ffd23f" stroke="#a87a00" stroke-width="6"/><circle cx="28" cy="-24" r="28" fill="#ffd23f" stroke="#a87a00" stroke-width="6"/><path d="M50,-24 l26,6 l-26,8Z" fill="#ff8a2a" stroke="#a84a00" stroke-width="4"/><circle cx="36" cy="-30" r="5" fill="#141a36"/></g></g></g>
    <g id="brushW" opacity="0">${brush(1.2)}</g>
    ${GM.word('wSus', 1100, 640, 'SUSPECT #1', { size: 84, color: '#ffd23f', rot: -8 })}
    ${GM.word('wAah', 700, 620, 'AAAH!', { size: 120, color: '#ff3d5a', rot: 6 })}
    ${GM.lightRig('L', 'night')}
  `);

  /* props on the rigs (rig unchanged, props inserted into hand / float groups) */
  const hy = GM.K.shY + GM.K.U + GM.K.F;
  $('#kd-handB').insertAdjacentHTML('beforeend', `<g id="kTorch" opacity="0"><g transform="translate(${GM.K.shX} ${hy + 4}) rotate(-90)"><rect x="-18" y="-70" width="36" height="100" rx="10" fill="#3a3a6a" stroke="#141a30" stroke-width="5"/><rect x="-26" y="-92" width="52" height="30" rx="8" fill="#ffd23f" stroke="#141a30" stroke-width="5"/></g></g>
    <g id="kPowder" opacity="0"><g transform="translate(${GM.K.shX} ${hy - 6}) rotate(160)"><rect x="-26" y="-60" width="52" height="110" rx="14" fill="#fff" stroke="#3a3a6a" stroke-width="5"/><rect x="-26" y="-20" width="52" height="34" fill="#ff9ad0"/><rect x="-14" y="-78" width="28" height="22" rx="6" fill="#ffd23f" stroke="#3a3a6a" stroke-width="4"/></g></g>
    <g id="kBrush" opacity="0"><g transform="translate(${GM.K.shX - 6} ${hy}) rotate(-70)">${brush(.9)}</g></g>
    <g id="kShoe" opacity="0"><g transform="translate(${GM.K.shX} ${hy + 10})"><path d="M-60,0 Q-60,-30 0,-30 Q56,-30 62,0Z" fill="#3fb6ff" stroke="#123a6a" stroke-width="5"/></g></g>`);
  $('#kd-head').insertAdjacentHTML('beforeend', `<g id="kdFoam" opacity="0">${[-24, 0, 24, -12, 12].map((x, i) => `<circle cx="${x}" cy="${-392 + (i > 2 ? 14 : 0)}" r="12" fill="#fff" stroke="#bfe6ff" stroke-width="3"/>`).join('')}</g>
    <g id="zz" opacity="0" font-family="GMDisplay" font-size="54" fill="#fff" stroke="#0f3a1e" stroke-width="4" paint-order="stroke"><text class="z" x="90" y="-560">Z</text><text class="z" x="130" y="-620" font-size="40">z</text></g>`);
  $('#gh-float').insertAdjacentHTML('beforeend', `<g id="gh-turban" opacity="0">${towel}</g>${foam}<g id="gh-brush" opacity="0"><g transform="translate(250 -10) rotate(20)">${brush(1.4)}</g></g>`);
  // powder particles (deterministic) + footprints in the powder
  const rr = GM.rng(9); $('#powderFx').innerHTML = Array.from({ length: 46 }, () => `<circle cx="${(1140 + rr() * 260).toFixed(0)}" cy="${(1150 + rr() * 120).toFixed(0)}" r="${(6 + rr() * 12).toFixed(0)}" fill="#fff" opacity="${(.5 + rr() * .5).toFixed(2)}"/>`).join('');
  const foot = (x, y, r) => `<g class="fp" opacity="0" transform="translate(${x} ${y}) rotate(${r})"><ellipse rx="34" ry="15" fill="#9aa4d8"/><ellipse cx="-24" rx="12" ry="9" fill="#9aa4d8"/></g>`;
  $('#prints').innerHTML = [[870, 1625, -4], [960, 1660, 4], [1050, 1620, -3], [1140, 1658, 5], [1230, 1618, -4], [1320, 1656, 3], [1410, 1616, -5]].map((a) => foot(...a)).join('');
  GM.ghostPro && $('#r-mirrorIn').insertAdjacentHTML('beforeend', `<use id="mirKid" href="#kdM" opacity="0"/>
    <g id="mgM" opacity="0"><g transform="translate(1170 820) scale(.5)">${GM.ghostPro('mg', { shadow: 0 })}</g></g>`);

  GM.buildFX(); GM.buildPremiumFX(); GM.buildUI(EP);

  const shot = (t) => GM.cut(tl, t, '#s-room', SC);
  const F = (t, type, x, y, o) => GM.frame(tl, C, t, type, x, y, o);
  const kidAt = (t, x, y) => { tl.set('#kdM', { x: x - KX, y: (y || KY) - KY }, t); refAxis(t, y || KY); };
  const ghostAt = (t, x, y, s) => { tl.set('#ghM', { x: x - GX, y: y - GY }, t); tl.set('#ghS', { scale: (s || GS) / GS, transformOrigin: '0px 0px' }, t); };
  const vis = (t, sel, on) => tl.set(sel, { autoAlpha: on ? 1 : 0 }, t);
  // the floor reflection follows the kid's floor line in each shot (mirror about his feet)
  function refAxis(t, y) {
    tl.set('#kdRef use', { attr: { transform: `translate(0 ${2 * y}) scale(1 -1)` } }, t);
    tl.set('#kdRef-g', { attr: { y1: y, y2: y + 360 } }, t); tl.set('#kdRef-m rect', { attr: { y } }, t); tl.set('#kdRef-m', { attr: { y } }, t);
  }
  function ghRef(t, y) {
    tl.set('#ghRef use', { attr: { transform: `translate(0 ${2 * y}) scale(1 -1)` } }, t);
    tl.set('#ghRef-g', { attr: { y1: y, y2: y + 360 } }, t); tl.set('#ghRef-m rect', { attr: { y } }, t); tl.set('#ghRef-m', { attr: { y } }, t);
  }
  tl.set({}, {}, DUR);

  /* secondary motion + multiplane (baked at the end) */
  GM.secKid('kd'); GM.secGhost('gh'); GM.secGhost('mg', { gain: .6 });
  GM.parallax('#fgPlant', 1.9, { screen: 1, cam: C });

  GM.ghostIdle(tl, 'gh', DUR, { amp: 8, per: .9 }); GM.ghostIdle(tl, 'mg', DUR, { amp: 6, per: 1.0 });
  for (let t = 2.2; t < DUR; t += 3.1) GM.kidBlink2(tl, 'kd', t);
  for (let t = 1.0; t < DUR; t += 2.4) GM.ghostBlink(tl, 'gh', t);
  tl.fromTo('#kd-torso', { scaleY: 1 }, { scaleY: 1.012, transformOrigin: '50% 100%', duration: 1.4, repeat: Math.floor(DUR / 1.4), yoyo: true, ease: 'sine.inOut' }, 0);
  GM.flicker(tl, '#r-nlGlow', 0, n5, 3, .42, .6);
  tl.to('#r-towel', { opacity: 0, duration: .01 }, 0);   // clue: the towel is already gone from the rack

  /* ---------------- frame 0: the ACTION (no title-only opening). Curtain mid-rip, paper streaming across the lens,
     the duck flying at the camera, the kid caught with a torch, mid-flinch. */
  gsap.set('#s-room', { visibility: 'visible' }); gsap.set('#ghM', { autoAlpha: 0 }); gsap.set('#r-duck', { opacity: 0 });
  gsap.set('#L-Lamb', { opacity: .3 }); gsap.set('#L-Lkey', { attr: { cx: 1900, cy: 260 } });
  GM.kidLight('kd', 20);
  const flinch = { A: GM.kidArm('A', -230, -470), B: GM.kidArm('B', 190, -400), head: 8, lean: -6, dy: 8 };
  GM.kidPoseNow('kd', flinch); GM.RIG.kd.last = flinch;
  GM.now((t) => { GM.kidFace2(t, 'kd', 0, { mouth: 'shout', eyes: 1.3, pupil: .5, browY: -14 }, { quick: 1 }); });
  gsap.set('#kTorch', { opacity: 1 });
  gsap.set('#r-curtain', { scaleX: .55, transformOrigin: '70px 400px' });
  gsap.set('#tpFly', { opacity: 1 }); gsap.set('#tpPath, #tpPath2', { drawSVG: '0% 38%' });
  gsap.set('#duckFly', { opacity: 1 }); gsap.set('#duckFly .in', { x: 120, y: -80, scale: 1.6, rotation: -30, transformOrigin: '50% 50%' });
  GM.now((t) => GM.camTo(t, C, 0, 1260, 900, 1.3, 0, 0, -5));
  kidAt(0, KX, KY); ghRef(0, 1404);
  GM.charLight(tl, 0, '#kdM', 'r', 'night');
  shot(0); GM.SHOTLOG.push({ t: 0, type: 'low' });

  /* S1 (0 - n2): the bathroom attack. */
  GM.camTo(tl, C, .001, 1300, 900, 1.42, n2 - .03, 'power1.out', -2);
  tl.to('#r-curtain', { scaleX: .2, duration: .3, ease: 'power3.out' }, 0);
  tl.to('#r-curtain', { scaleX: .24, duration: .5, ease: 'elastic.out(1,.4)' }, .3);   // follow-through: the curtain bounces
  tl.to('#tpPath, #tpPath2', { drawSVG: '0% 100%', duration: .55, ease: 'power2.out' }, 0);
  tl.to('#tpFly', { opacity: 0, duration: .25 }, .7);
  tl.to('#r-tp', { rotation: 720, svgOrigin: '1930 1030', duration: .8, ease: 'power2.out' }, 0);
  tl.to('#duckFly .in', { x: 520, y: 380, scale: 6.5, rotation: 50, duration: .45, ease: 'power2.in' }, 0);
  tl.set('#duckFly', { attr: { filter: 'url(#r-fgBlur)' } }, .22); tl.set('#duckFly', { opacity: 0 }, .46);
  GM.take(tl, 'kd', .55, { A: GM.kidArm('A', -150, -300, 1), B: GM.kidArm('B', 230, -420), head: -4, lean: 3 }, { antic: .08, amt: .25 });
  GM.kidFace2(tl, 'kd', .6, 'suspicious');
  GM.kidLook(tl, 'kd', .6, -.6, .15);
  const t1 = GM.take(tl, 'kd', 1.3, Object.assign(GM.KPOSE.shrug(), { head: -7 }), { antic: .1 });
  GM.kidFace2(tl, 'kd', t1, { mouth: 'shout', angry: .7, eyes: 1.1 }); GM.kidLook(tl, 'kd', t1, 0, .1);
  GM.lipsync(tl, 'kd', 'n1', n1, { rest: 'frown' });

  /* S2 (n2 - g1): whip to the suspect at the sink: mugshot medium close-up. */
  shot(n2); kidAt(n2, 3200); ghostAt(n2, 1100, 1000); vis(n2, '#ghM', 1); ghRef(n2, 1404);
  GM.now((t) => GM.ghostFace(t, 'gh', 0, 'neutral', { quick: 1 })); GM.ghostFace(tl, 'gh', n2, 'neutral', { quick: 1 });
  GM.camTo(tl, C, n2, 700, 1000, 1.5, 0, 0, 8);
  GM.camTo(tl, C, n2 + .001, 1100, 990, 1.85, .3, 'power3.inOut', -3);
  GM.camTo(tl, C, n2 + .31, 1100, 994, 1.95, g1 - n2 - .33, 'sine.inOut', -2); GM.SHOTLOG.push({ t: n2, type: 'mcu' });
  GM.ghostFace(tl, 'gh', n2 + .55, 'nervous', { quick: 1 }); GM.gTake(tl, 'gh', n2 + .5, { up: -.6 });
  GM.burst(tl, 'wSus', n2 + .55, 1.0); GM.drama(tl, n2 + .55, { pop: .35, color: '#ffd23f' });
  GM.charLight(tl, n2, '#ghM', 'r', 'mirror');

  /* S3 (g1 - n3): extreme close-up "I don't even have teeth!" -> pull back: foam beard, toothbrush, the missing towel as a turban */
  shot(g1); F(g1, 'ecu', 1100, 960, { dur: 1.0, rot: 3 });
  GM.dofOn(tl, g1, '#bg', 'r');
  GM.ghostFace(tl, 'gh', g1, 'gasp', { quick: 1 }); GM.lipsync(tl, 'gh', 'g1', g1, { rest: 'wobble' });
  GM.ghostArm(tl, 'gh', 'L', g1, -150, 60, 0); GM.ghostArm(tl, 'gh', 'R', g1, 150, 60, 0);
  const rv = g1 + 1.05;
  vis(rv, '#gh-turban', 1); vis(rv, '#gh-foam', 1); vis(rv, '#gh-brush', 1);
  GM.ghostArm(tl, 'gh', 'R', rv, 250, -10, 0);
  GM.camTo(tl, C, rv, 1100, 1010, 1.4, .3, 'power3.out', 0); GM.dofOff(tl, rv, '#bg'); GM.SHOTLOG.push({ t: rv, type: 'ms' });
  GM.ghostFace(tl, 'gh', rv, 'nervous'); GM.gTake(tl, 'gh', rv, { up: .8 });
  tl.to('#gh-brush', { rotation: -14, svgOrigin: '250 -10', duration: .1, yoyo: true, repeat: 3, ease: 'sine.inOut' }, rv + .15);

  /* S4 (n3 - n4): high angle. He sets the trap: baby powder all over the floor. Shot past an out-of-focus plant (multiplane). */
  shot(n3); vis(n3, '#ghM', 0); GM.charLight(tl, n3, '#ghM', 'r', null); kidAt(n3, 1250, 1560);
  F(n3, 'high', 1250, FACE(1560), { dur: n4 - n3 });
  GM.fg(tl, n3, 'fgPlant', 1, 0, n4 - n3);
  vis(n3, '#kTorch', 0); vis(n3, '#kPowder', 1);
  GM.kidPose(tl, 'kd', n3, { A: GM.kidArm('A', -92, -182), B: GM.kidArm('B', 160, -300), head: 6 }, 0);
  GM.kidFace2(tl, 'kd', n3, 'smug', { quick: 1 });
  const sh = GM.take(tl, 'kd', n3 + .35, { A: GM.kidArm('A', -92, -182), B: GM.kidArm('B', 200, -200), head: 14, lean: 6 }, { antic: .1, amt: .4 });
  tl.set('#powderFx', { opacity: 1, y: 0 }, sh); tl.to('#powderFx', { y: 380, opacity: 0, duration: .7, ease: 'power1.in' }, sh + .01);
  tl.to('#powderPatch', { opacity: .92, duration: .5, ease: 'power2.out' }, sh + .2);
  GM.take(tl, 'kd', sh + .35, { A: GM.kidArm('A', -92, -182), B: GM.kidArm('B', 160, -300), head: 4, lean: 0 }, { antic: .06, amt: .3 });
  GM.lipsync(tl, 'kd', 'n3', n3, { rest: 'smirk' });
  tl.set('#L-Ldark', { opacity: .92 }, n4 - .12); GM.fg(tl, n4 - .12, 'fgPlant', 0);

  /* S5a (n4 - n4+1.9): the night clip. HE is sleepwalking into the powder (eyes shut, arms out). The ghost floats behind,
     arms ready. He trips on the duck — the ghost's arms stretch and catch him (physical interaction). */
  const s5 = n4, s5b = n4 + 1.9;
  shot(s5); tl.set('#L-Ldark', { opacity: 0 }, s5); tl.set('#nv', { visibility: 'visible' }, s5);
  tl.set(C, { filter: 'grayscale(1) brightness(1.45) contrast(1.25)' }, s5);
  vis(s5, '#kPowder', 0); vis(s5, '#slippers', 0);
  F(s5, 'ws', 1190, 1080, { z: 1.0, dur: 1.9, rot: -2 });
  const zomb = { A: GM.kidArm('A', -40, -380, -1), B: GM.kidArm('B', 210, -390, 1), head: 10 };
  kidAt(s5, 900, 1640); GM.kidFace2(tl, 'kd', s5, { mouth: 'o', lid: .97 }, { quick: 1 });
  GM.kidWalk(tl, 'kd', s5 + .05, 1.1, 400, { root: '#kdM', x0: 900 - KX, scale: KS, arms: { A: zomb.A, B: zomb.B }, head: 10 });
  tl.set('#kdM', { y: 1640 - KY }, s5);
  tl.set('#zz', { opacity: 1 }, s5); tl.fromTo('#zz .z', { y: 0, opacity: 1 }, { y: -40, opacity: 0, duration: .9, stagger: .3, repeat: 2, immediateRender: false }, s5);
  tl.to('#prints .fp', { opacity: .9, duration: .05, stagger: .16 }, s5 + .15);
  [0, 1, 2, 3, 4].forEach((i) => { tl.set(`#nv .ts span:nth-child(${i + 1})`, { opacity: 1 }, s5 + i * .75); if (i) tl.set(`#nv .ts span:nth-child(${i})`, { opacity: 0 }, s5 + i * .75); });
  tl.to('#nv .rec i', { opacity: 0, duration: .01, repeat: 7, yoyo: true, repeatDelay: .4 }, s5);
  ghostAt(s5, 850, 1120); vis(s5, '#ghM', 1); vis(s5, '#gh-turban', 0); vis(s5, '#gh-foam', 0); vis(s5, '#gh-brush', 0); ghRef(s5, 1640);
  GM.ghostFace(tl, 'gh', s5, 'nervous', { quick: 1 }); GM.ghostArm(tl, 'gh', 'L', s5, -170, 40, 0); GM.ghostArm(tl, 'gh', 'R', s5, 170, 40, 0);
  tl.to('#ghM', { x: 900 - GX, duration: 1.1, ease: 'sine.inOut' }, s5 + .05);
  // the duck on the floor: trip at +1.2
  tl.set('#r-duck', { opacity: 1, x: 700 - 700 + 640, y: 1660 - 1060 }, s5);
  const trip = s5 + 1.2;
  GM.take(tl, 'kd', trip - .05, { A: GM.kidArm('A', -200, -300), B: GM.kidArm('B', 260, -300), head: 22, lean: 16, dy: 10 }, { antic: 0, dur: .14, ease: 'power2.out' });
  tl.to('#r-duck', { rotation: 40, x: '+=60', svgOrigin: '700 1060', duration: .2, ease: 'power2.out' }, trip);
  GM.ghostFace(tl, 'gh', trip, 'shock', { quick: 1 });
  const gwx = 900, gwy = 1120;
  const gl = (wx, wy) => [(wx - gwx) / GS, (wy - gwy) / GS];
  const sA = gl(1300 - 70, FACE(1640) + 170), sB = gl(1300 + 90, FACE(1640) + 170);
  GM.ghostArm(tl, 'gh', 'L', trip + .05, sA[0], sA[1], .12, 'back.out(2)'); GM.ghostArm(tl, 'gh', 'R', trip + .05, sB[0], sB[1], .12, 'back.out(2)');
  GM.take(tl, 'kd', trip + .2, Object.assign({}, zomb, { lean: 2, head: 8 }), { antic: 0, dur: .3, ease: 'elastic.out(1,.5)' });
  GM.ghostFace(tl, 'gh', trip + .3, 'happy');

  /* S5b (s5b - n5): dutch angle, closer: the ghost steers him back to bed by the shoulders, gently. */
  shot(s5b); kidAt(s5b, 1300, 1640); ghostAt(s5b, 1470, 1110);
  F(s5b, 'dutch', 1250, FACE(1640) + 40, { z: 1.3, dur: n5 - s5b });
  GM.kidPose(tl, 'kd', s5b, Object.assign({}, zomb, { lean: -2 }), 0); GM.kidFace2(tl, 'kd', s5b, { mouth: 'smile', lid: .97 }, { quick: 1 });
  const sC = [(1300 + 60 - 1470) / GS, (FACE(1640) + 190 - 1110) / GS];
  GM.ghostArm(tl, 'gh', 'L', s5b, sC[0], sC[1], 0); GM.ghostArm(tl, 'gh', 'R', s5b, 150, 40, 0);
  GM.ghostFace(tl, 'gh', s5b, 'love', { quick: 1 });
  GM.kidWalk(tl, 'kd', s5b + .1, n5 - s5b - .15, -200, { root: '#kdM', x0: 1300 - KX, scale: KS, arms: { A: zomb.A, B: zomb.B }, head: 8 });
  tl.to('#ghM', { x: 1270 - GX, duration: n5 - s5b - .15, ease: 'none' }, s5b + .1);
  tl.set('#kdM', { y: 1640 - KY }, s5b);

  /* S6 (n5 - n6): morning, low angle at floor level: his slipper next to the footprints. A perfect match. */
  shot(n5); tl.set('#nv', { visibility: 'hidden' }, n5); tl.set(C, { filter: 'none' }, n5);
  tl.set('#zz', { opacity: 0 }, n5); vis(n5, '#ghM', 0); vis(n5, '#r-duck', 0);
  tl.set('#r-lampGlow', { opacity: .4 }, n5); tl.set('#r-nlGlow', { opacity: 0 }, n5); tl.set('#r-moonPool', { opacity: 0 }, n5);
  tl.set('#L-Lamb', { opacity: .06, attr: { fill: '#fff6d6' } }, n5); tl.set('#L-Lkey', { opacity: .45, attr: { cx: 1100, cy: 300 } }, n5);
  GM.charLight(tl, n5, '#kdM', 'r', 'day'); GM.kidLight('kd', 160);
  kidAt(n5, 1240, 1600); vis(n5, '#kShoe', 1);
  const crouch = { dy: 60, lean: 18, head: 14, A: GM.kidArm('A', -80, -200), B: GM.kidArm('B', 110, -40, 1),
    legs: { A: GM.kidLeg('A', -80, 0, 60, -1), B: GM.kidLeg('B', 80, 0, 60, 1) } };
  GM.kidPose(tl, 'kd', n5, crouch, 0); GM.kidFace2(tl, 'kd', n5, 'suspicious', { quick: 1 });
  F(n5, 'low', 1260, FACE(1600) + 120, { z: 1.45, dur: n6 - n5 });
  const real = n5 + .7;
  GM.take(tl, 'kd', real, Object.assign({}, crouch, { head: -8, lean: 10, dy: 54 }), { antic: .06, amt: .5 });
  GM.kidFace2(tl, 'kd', real + .06, { mouth: 'o', eyes: 1.35, pupil: .45, browY: -16 }, { quick: 1 });
  GM.lipsync(tl, 'kd', 'n5', n5 + .02, { rest: 'o' });

  /* S7 (n6 - g2): "He was babysitting me?" medium shot; the ghost peeks over the curtain rod, blushing. */
  shot(n6); vis(n6, '#kShoe', 0); kidAt(n6, 770, 1580); GM.kidLight('kd', 160);
  GM.kidPose(tl, 'kd', n6, 'relaxed', 0); GM.kidFace2(tl, 'kd', n6, 'think', { quick: 1 });
  F(n6, 'ms', 600, FACE(1580) + 60, { z: 1.05, dur: g2 - n6 });
  GM.take(tl, 'kd', n6 + .45, Object.assign(GM.KPOSE.hug(), { head: 10 }), { antic: .1 });
  GM.kidFace2(tl, 'kd', n6 + .55, 'love');
  ghostAt(n6, 330, 1000); vis(n6, '#ghM', 1); GM.charLight(tl, n6, '#ghM', 'r', 'day'); ghRef(n6, 1404);
  GM.ghostFace(tl, 'gh', n6, 'love', { quick: 1 }); GM.ghostArm(tl, 'gh', 'L', n6, -150, 200, 0); GM.ghostArm(tl, 'gh', 'R', n6, 150, 200, 0);
  tl.fromTo('#ghM', { x: 280 - GX, autoAlpha: 0 }, { x: 330 - GX, autoAlpha: 1, duration: .35, ease: 'back.out(1.8)', immediateRender: false }, n6 + .15);
  tl.fromTo('#r-curtain', { rotation: 0 }, { rotation: 1.5, svgOrigin: '70 396', duration: .2, yoyo: true, repeat: 3, ease: 'sine.inOut', immediateRender: false }, n6 + .15);
  GM.lipsync(tl, 'kd', 'n6', n6, { rest: 'smile' });

  /* S8 (g2 - END): close-up on the mirror: he's brushing his teeth... in the mirror the ghost is right behind him
     ("You also snore."). Pull back: there's nobody behind him. He jumps, the toothbrush flies, the real ghost catches it. */
  const mg = g2 - .12;
  shot(mg); vis(mg, '#ghM', 0); kidAt(mg, 720, 1560); GM.charLight(tl, mg, '#kdM', 'r', 'mirror');
  vis(mg, '#kBrush', 1); vis(mg, '#kdFoam', 1);
  const brushP = { A: GM.kidArm('A', -92, -182), B: GM.kidArm('B', 20, -400, 1), head: 4 };
  GM.kidPose(tl, 'kd', mg, brushP, 0); GM.kidFace2(tl, 'kd', mg, { mouth: 'flat', lid: .45 }, { quick: 1 });
  for (let i = 0; i < 6; i++) tl.to('#kd-faB', { attr: { transform: `rotate(${(i % 2 ? -1 : 1) * 8 + brushP.B.l} ${GM.K.shX} ${GM.K.shY + GM.K.U})` }, duration: .09, ease: 'sine.inOut' }, mg + i * .1);
  // mirror: the kid's reflection (live <use>) and the ghost that's only in the mirror
  const ms = .62, mfx = 1060, mfy = 720, kf = FACE(1560);
  tl.set('#mirKid', { opacity: 1, attr: { transform: `translate(${(mfx - ms * 720).toFixed(1)} ${(mfy - ms * kf).toFixed(1)}) scale(${ms})` } }, mg);
  tl.set('#mgM', { opacity: 1 }, mg); GM.ghostFace(tl, 'mg', mg, 'smug', { quick: 1 });
  GM.camTo(tl, C, mg, 1100, 720, 2.15, 0, 0, 2); GM.camTo(tl, C, mg + .001, 1110, 724, 2.4, .7, 'power2.out', 1); GM.SHOTLOG.push({ t: mg, type: 'cu' });
  GM.lipsync(tl, 'mg', 'g2', g2, { rest: 'smirk' }); GM.drama(tl, g2, { color: '#7a6aff', pop: .45 });
  tl.fromTo('#mgM', { x: 30 }, { x: 0, duration: .25, ease: 'power3.out', immediateRender: false }, g2);
  const wb = g2 + .7;
  GM.camTo(tl, C, wb, 1000, 1080, 1.0, .28, 'power3.out', 0); GM.SHOTLOG.push({ t: wb, type: 'ws' });
  tl.set('#mgM', { opacity: 0 }, wb + .02);
  GM.kidFace2(tl, 'kd', wb, { mouth: 'shout', eyes: 1.35, pupil: .45, browY: -16 }, { quick: 1 });
  GM.kidJump(tl, 'kd', wb + .02, 170, { root: '#kdM' });
  GM.burst(tl, 'wAah', wb + .1, 1.0);
  vis(wb + .25, '#kBrush', 0);
  tl.set('#brushW', { opacity: 1, x: 760, y: 960, rotation: 0 }, wb + .25);
  tl.to('#brushW', { x: 1230, duration: .55, ease: 'none' }, wb + .25);
  tl.to('#brushW', { y: 700, duration: .25, ease: 'power2.out' }, wb + .25); tl.to('#brushW', { y: 930, duration: .3, ease: 'power2.in' }, wb + .5);
  tl.to('#brushW', { rotation: 540, duration: .55, ease: 'none' }, wb + .25);
  ghostAt(wb + .3, 1330, 1060); vis(wb + .3, '#ghM', 1); vis(wb + .3, '#gh-turban', 0); GM.ghostFace(tl, 'gh', wb + .3, 'smug', { quick: 1 }); ghRef(wb + .3, 1404);
  GM.charLight(tl, wb + .3, '#ghM', 'r', 'mirror');
  tl.fromTo('#ghS', { opacity: 0 }, { opacity: 1, duration: .15, immediateRender: false }, wb + .3);
  GM.ghostArm(tl, 'gh', 'L', wb + .55, -190, -230, .15, 'power2.out'); GM.ghostArm(tl, 'gh', 'R', wb + .3, 170, 40, 0);
  tl.set('#brushW', { opacity: 0 }, wb + .8); tl.set('#gh-brush', { opacity: 1 }, wb + .8);
  GM.gTake(tl, 'gh', wb + .8, { up: -.5 }); GM.ghostFace(tl, 'gh', wb + .85, 'happy');
  GM.kidFace2(tl, 'kd', wb + .95, { mouth: 'flat', lid: .5, angry: .5 }, { quick: 1 });

  GM.bakeMotion(tl, DUR);
  GM.applyBlinks(tl);
  GM.animateUI(tl, EP);
  GM.checkShots();
  window.QA_EXEMPT = [[n2, n2 + .35], [s5, s5 + .6], [wb, wb + .5]];
  tl.seek(0);
})();
