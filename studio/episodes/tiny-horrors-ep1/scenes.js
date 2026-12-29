/* TINY HORRORS · #1 "Something is under his bed" — short cinematic horror-comedy (format 5). Moonlight + lamp + torch,
   suspense first, then two reversals: the thing under the bed is the ghost, hiding FROM something; the thing in the closet
   is a tiny kitten... which floats up through the door — and they don't have a kitten. No night vision, no narration
   over unrelated shots; the kid only lip-syncs when he's on screen. */
(function () {
  gsap.registerPlugin(DrawSVGPlugin, CustomEase);
  const EP = window.EP, TL = EP.TL, END = EP.END, DUR = EP.DUR, $ = GM.$;
  const tl = gsap.timeline({ paused: true });
  window.__timelines = window.__timelines || {}; window.__timelines.main = tl;
  const SC = ['#s-room'], C = '#cam-r';
  const n1 = TL.n1, n2 = TL.n2, g1 = TL.g1, n3 = TL.n3, n4 = TL.n4, n5 = TL.n5;
  const KX = 900, KY = 1095, KS = 1.15, GX = 760, GY = 1338, GS = .38;
  const FACE = (y) => y - 523;
  const kitten = (id, ghosty) => `<g id="${id}"><g class="in">
    <path d="M-40,40 Q-48,-10 -10,-14 L10,-14 Q48,-10 40,40Z" fill="${ghosty ? '#e8f0ff' : '#cfd2e8'}" stroke="#3a3a6a" stroke-width="5"/>
    <path class="tail" d="M36,30 Q80,20 70,-30" stroke="#3a3a6a" stroke-width="16" fill="none" stroke-linecap="round"/><path d="M36,30 Q80,20 70,-30" stroke="${ghosty ? '#e8f0ff' : '#cfd2e8'}" stroke-width="9" fill="none" stroke-linecap="round"/>
    <circle cx="0" cy="-44" r="40" fill="${ghosty ? '#e8f0ff' : '#cfd2e8'}" stroke="#3a3a6a" stroke-width="5"/>
    <path d="M-34,-66 L-30,-104 L-8,-80Z M34,-66 L30,-104 L8,-80Z" fill="${ghosty ? '#e8f0ff' : '#cfd2e8'}" stroke="#3a3a6a" stroke-width="5" stroke-linejoin="round"/>
    <path d="M-28,-74 L-27,-94 L-15,-80Z M28,-74 L27,-94 L15,-80Z" fill="#ffb0c8"/>
    <g class="eyes"><ellipse cx="-15" cy="-46" rx="11" ry="14" fill="#141a36"/><ellipse cx="15" cy="-46" rx="11" ry="14" fill="#141a36"/><circle cx="-11" cy="-51" r="4" fill="#fff"/><circle cx="19" cy="-51" r="4" fill="#fff"/></g>
    <path d="M-6,-28 q6,6 12,0" stroke="#3a3a6a" stroke-width="4" fill="none" stroke-linecap="round"/><ellipse cx="0" cy="-33" rx="4" ry="3" fill="#ff8aa8"/>
    <ellipse cx="-24" cy="-32" rx="8" ry="5" fill="#ff9ac0" opacity=".6"/><ellipse cx="24" cy="-32" rx="8" ry="5" fill="#ff9ac0" opacity=".6"/></g></g>`;

  $(C).innerHTML = GM.svg(2200, 1920, `
    ${GM.premiumDefs('r')}${GM.motionDefs()}
    <defs>${GM.charLightDefs('r', 'moon', { keySide: 1, rim: '#bfe8ff', bounce: '#ffb070', wrap: '#7a8aff', wrapA: .38, bounceA: .45 })}
      ${GM.charLightDefs('r', 'torch', { keySide: -1, rim: '#ffe0a0', bounce: '#ffcf7a', wrap: '#ffd890', wrapA: .35, bounceA: .5 })}
      <linearGradient id="beamG" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#fff2b0" stop-opacity=".9"/><stop offset="1" stop-color="#fff2b0" stop-opacity="0"/></linearGradient>
      <radialGradient id="spotG" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#fff6c8" stop-opacity=".75"/><stop offset="1" stop-color="#fff6c8" stop-opacity="0"/></radialGradient></defs>
    <g id="bg">${GM.setBedroom('r', { night: true })}</g>
    <g id="arm" opacity="1"><path id="armO" d="M520,1330 C720,1300 820,1400 1010,1290" stroke="#3a3a6a" stroke-width="44" fill="none" stroke-linecap="round"/>
      <path id="armI" d="M520,1330 C720,1300 820,1400 1010,1290" stroke="#f4f6ff" stroke-width="30" fill="none" stroke-linecap="round"/>
      <g id="armHand" opacity="0"><circle cx="1010" cy="1290" r="34" fill="#f4f6ff" stroke="#3a3a6a" stroke-width="6"/><path d="M1000,1262 l18,-24 M1030,1272 l26,-12 M1036,1300 l26,6" stroke="#3a3a6a" stroke-width="10" stroke-linecap="round"/></g></g>
    <g id="ghM"><g id="ghT" transform="translate(${GX},${GY}) scale(${GS})"><g id="ghS">${GM.ghostPro('gh', { armL: [-140, 60], armR: [140, 60], shadow: .15 })}</g></g></g>
    ${GM.reflect('kdRef', '#kdM', 1400, { opacity: .1, fade: 260 })}
    <g id="kdM"><g id="kdR" transform="translate(${KX},${KY}) scale(${KS})">${GM.kidPro('kd')}</g></g>
    <path id="beam" d="M1180,1290 L380,1230 L380,1400 Z" fill="url(#beamG)" opacity="0" style="mix-blend-mode:screen"/>
    <ellipse id="spot" cx="760" cy="1325" rx="200" ry="110" fill="url(#spotG)" opacity="0" style="mix-blend-mode:screen"/>
    <g id="kitW" opacity="0"><g transform="translate(1840 1395) scale(1.25)">${kitten('kit')}</g></g>
    <g id="kitG" opacity="0"><g transform="translate(1700 1395) scale(1.25)">${kitten('kitg', 1)}</g></g>
    ${GM.lightRig('L', 'night')}
  `);
  // props: torch in his right hand, teddy in the ghost's arms, kid's knees for the crouch
  const hy = GM.K.shY + GM.K.U + GM.K.F;
  $('#kd-handB').insertAdjacentHTML('beforeend', `<g id="kTorch" opacity="0"><g transform="translate(${GM.K.shX} ${hy + 4}) rotate(-90)"><rect x="-18" y="-70" width="36" height="100" rx="10" fill="#3a3a6a" stroke="#141a30" stroke-width="5"/><rect x="-26" y="-92" width="52" height="30" rx="8" fill="#ffd23f" stroke="#141a30" stroke-width="5"/></g></g>`);
  $('#gh-float').insertAdjacentHTML('beforeend', `<g id="gh-teddy" opacity="0" transform="translate(0 40) scale(2.4)"><circle cx="0" cy="0" r="40" fill="#c8823e" stroke="#5a3010" stroke-width="5"/><circle cx="-30" cy="-32" r="16" fill="#c8823e" stroke="#5a3010" stroke-width="5"/><circle cx="30" cy="-32" r="16" fill="#c8823e" stroke="#5a3010" stroke-width="5"/>
    <circle cx="-13" cy="-6" r="5" fill="#141a36"/><circle cx="13" cy="-6" r="5" fill="#141a36"/><ellipse cx="0" cy="10" rx="13" ry="9" fill="#f2c27a"/></g>
    <g id="gh-sweat" opacity="0"><path d="M150,-170 q16,22 0,34 q-16,-12 0,-34Z" fill="#bfe6ff" stroke="#3a6a9a" stroke-width="4"/></g>`);
  GM.buildFX(); GM.buildPremiumFX(); GM.buildUI(EP);

  const shot = (t) => GM.cut(tl, t, '#s-room', SC);
  const F = (t, type, x, y, o) => GM.frame(tl, C, t, type, x, y, o);
  const vis = (t, sel, on) => tl.set(sel, { autoAlpha: on ? 1 : 0 }, t);
  const kidAt = (t, x, y) => tl.set('#kdM', { x: x - KX, y: y - KY }, t);
  const ghostAt = (t, x, y, s) => { tl.set('#ghM', { x: x - GX, y: y - GY }, t); tl.set('#ghT', { attr: { transform: `translate(${GX},${GY}) scale(${s || GS})` } }, t); };
  const refAt = (t, y) => { tl.set('#kdRef use', { attr: { transform: `translate(0 ${2 * y}) scale(1 -1)` } }, t); tl.set('#kdRef-g', { attr: { y1: y, y2: y + 260 } }, t); tl.set('#kdRef-m rect', { attr: { y } }, t); tl.set('#kdRef-m', { attr: { y } }, t); };
  const crouch = { dy: 60, lean: -16, head: -12, A: GM.kidArm('A', -120, -230), B: GM.kidArm('B', -150, -120, 1),
    legs: { A: GM.kidLeg('A', -80, 0, 60, -1), B: GM.kidLeg('B', 80, 0, 60, 1) } };
  tl.set({}, {}, DUR);

  GM.secKid('kd'); GM.secGhost('gh');
  GM.ghostIdle(tl, 'gh', DUR, { amp: 5, per: .8 });
  for (let t = 2.8; t < DUR; t += 3.0) GM.kidBlink2(tl, 'kd', t);
  for (let t = 1.6; t < DUR; t += 2.3) GM.ghostBlink(tl, 'gh', t);
  tl.fromTo('#kd-torso', { scaleY: 1 }, { scaleY: 1.016, transformOrigin: '50% 100%', duration: .7, repeat: Math.floor(DUR / .7), yoyo: true, ease: 'sine.inOut' }, 0);  // fast nervous breathing
  GM.charLight(tl, 0, '#kdM', 'r', 'moon'); GM.charLight(tl, 0, '#ghM', 'r', 'moon');
  GM.kidLight('kd', 40);
  GM.flicker(tl, '#r-lampGlow', 0, DUR, 7, .42, .58);
  tl.to('#kit .tail, #kitg .tail', { rotation: 14, svgOrigin: '36 30', duration: .4, repeat: Math.floor(DUR / .4), yoyo: true, ease: 'sine.inOut' }, 0);

  /* ---- frame 0: the kid is MID-LEAP onto the bed, a white noodle arm snapping out from under it, grabbing at his foot ---- */
  gsap.set('#s-room', { visibility: 'visible' }); gsap.set('#ghM', { autoAlpha: 0 });
  const leap = { A: GM.kidArm('A', -220, -480), B: GM.kidArm('B', 210, -500), head: -8, dy: -10,
    legs: { A: GM.kidLeg('A', -110, -70, 0, -1), B: GM.kidLeg('B', 40, -150, 0, 1) } };
  GM.kidPoseNow('kd', leap); GM.RIG.kd.last = leap;
  gsap.set('#kdM', { x: 1060 - KX, y: 1065 - KY, rotation: -8, svgOrigin: `${KX} ${KY}` });
  gsap.set('#armO, #armI', { drawSVG: '0% 92%' }); gsap.set('#armHand', { opacity: 1 });
  GM.now((t) => { GM.kidFace2(t, 'kd', 0, { mouth: 'shout', eyes: 1.5, pupil: .42, browY: -18, look: [-.5, .8] }, { quick: 1 }); GM.camTo(t, C, 0, 950, 815, 1.06, 0, 0, -5); });
  gsap.set('#kdRef', { opacity: 0 });
  shot(0); GM.SHOTLOG.push({ t: 0, type: 'low' });

  /* S0 (0 - n2): he lands on the bed (squash), the arm snaps back under. "Something is under my bed." */
  GM.camTo(tl, C, .001, 935, 790, 1.08, n2 - .03, 'power1.out', -2);
  tl.to('#kdM', { x: 0, y: 0, rotation: 0, duration: .34, ease: 'power2.in' }, 0);
  tl.to('#armO, #armI', { drawSVG: '0% 0%', duration: .3, ease: 'power3.in' }, .3); tl.set('#armHand', { opacity: 0 }, .3);
  GM.smear(tl, '#arm', .3, .25, 'x');
  const land = .35;
  GM.kidPose(tl, 'kd', land, Object.assign(GM.KPOSE.cower(), { crouch: 40 }), .1, 'power2.out');
  GM.squash(tl, '#kd-sec', land, .9, 1.08, .14);
  GM.kidFace2(tl, 'kd', land + .1, 'scared');
  GM.kidPose(tl, 'kd', land + .75, { A: GM.kidArm('A', -40, -330, 1), B: GM.kidArm('B', 60, -330, -1), head: 10, lean: 4 }, .3);
  GM.kidLook(tl, 'kd', land + .8, -.4, .2);
  GM.lipsync(tl, 'kd', 'n1', n1 + .02, { rest: 'o' });

  /* S1 (n2 - g1): high angle. On the floor, torch in hand, he peers into the dark gap. "Okay. I'm checking." Click. */
  shot(n2); kidAt(n2, 1340, 1400); refAt(n2, 1400); tl.set('#kdRef', { opacity: 1 }, n2); vis(n2, '#kTorch', 1);
  F(n2, 'high', 1150, 990, { z: 1.2, dy: 140, dur: g1 - n2, rot: 4 });
  GM.kidPose(tl, 'kd', n2, crouch, 0); GM.kidFace2(tl, 'kd', n2, 'nervous', { quick: 1 }); GM.kidLook(tl, 'kd', n2, -.7, .01);
  GM.lipsync(tl, 'kd', 'n2', n2 + .02, { rest: 'frown' });
  const ck = n2 + 1.05;
  tl.set('#beam', { opacity: .85 }, ck); tl.fromTo('#beam', { scaleX: .2, transformOrigin: '1180px 1290px' }, { scaleX: 1, duration: .2, ease: 'power2.out', immediateRender: false }, ck);
  GM.charLight(tl, ck, '#kdM', 'r', 'torch');

  /* S2 (g1 - n3): close-up under the bed: in the torch spot the GHOST, hugging the teddy, shaking. "Shh! It's in the closet!" */
  shot(g1); ghostAt(g1, 760, 1362, .3); vis(g1, '#ghM', 1); vis(g1, '#gh-teddy', 1); vis(g1, '#r-teddy', 0);
  F(g1, 'cu', 790, 1310, { z: 2.5, dy: 0, dur: n3 - g1, rot: -2 });
  tl.set('#spot', { opacity: 1 }, g1); tl.set('#beam', { opacity: .7 }, g1);
  GM.charLight(tl, g1, '#ghM', 'r', 'torch');
  GM.ghostFace(tl, 'gh', g1, 'scared' in (GM.GFACE || {}) ? 'scared' : 'nervous', { quick: 1 });
  GM.ghostArm(tl, 'gh', 'L', g1, -40, 60, 0); GM.ghostArm(tl, 'gh', 'R', g1, 40, 60, 0);
  for (let i = 0; i < 10; i++) tl.to('#gh-sec', { x: i % 2 ? -4 : 4, duration: .05, ease: 'none' }, g1 + i * .1);
  vis(g1 + .2, '#gh-sweat', 1); tl.fromTo('#gh-sweat', { y: 0 }, { y: 40, duration: .6, ease: 'power1.in', immediateRender: false }, g1 + .2);
  GM.lipsync(tl, 'gh', 'g1', g1 + .03, { rest: 'wobble' });
  GM.ghostArm(tl, 'gh', 'R', g1 + .8, 240, -120, .2, 'back.out(1.6)');   // points at the closet

  /* S3 (n3 - n4-0.5): wide, slow push toward the closet. "What is?" The door creaks open... two glowing eyes. */
  const s3 = n3, ey = n3 + 1.6;
  shot(s3); tl.set('#spot', { opacity: 0 }, s3); tl.set('#beam', { opacity: 0 }, s3); vis(s3, '#gh-teddy', 0); vis(s3, '#gh-sweat', 0);
  F(s3, 'ws', 1560, 1050, { z: 1.0, dy: 120, push: .16, dur: n4 - .5 - s3, ease: 'power1.in', rot: 0 });
  kidAt(s3, 1330, 1400); GM.kidPose(tl, 'kd', s3, Object.assign({}, crouch, { head: 6, lean: 6, B: GM.kidArm('B', 120, -150, -1) }), 0);
  GM.kidFace2(tl, 'kd', s3, { mouth: 'o', eyes: 1.2, look: [.8, -.1] }, { quick: 1 });
  GM.charLight(tl, s3, '#kdM', 'r', 'moon');
  ghostAt(s3, 1245, 1250, .42); GM.ghostFace(tl, 'gh', s3, 'nervous', { quick: 1 }); GM.charLight(tl, s3, '#ghM', 'r', 'moon');
  GM.ghostArm(tl, 'gh', 'L', s3, -150, 40, 0); GM.ghostArm(tl, 'gh', 'R', s3, 200, 20, 0);
  tl.fromTo('#ghM', { y: 1340 - GY }, { y: 1250 - GY, duration: .4, ease: 'power2.out', immediateRender: false }, s3 + .1);
  GM.lipsync(tl, 'kd', 'n3', s3 + .02, { rest: 'o' });
  tl.to('#r-closet', { scaleX: .35, svgOrigin: '2060 975', duration: 1.1, ease: 'power1.inOut' }, n3 + .55);
  tl.set('#r-eyes', { opacity: 1 }, ey); tl.fromTo('#r-eyes', { scale: .5, svgOrigin: '1840 1250' }, { scale: 1, duration: .2, ease: 'back.out(2)', immediateRender: false }, ey);
  GM.kidFace2(tl, 'kd', ey + .05, { mouth: 'shout', eyes: 1.55, pupil: .4, browY: -18, look: [.8, 0] }, { quick: 1 });
  GM.take(tl, 'kd', ey + .05, Object.assign({}, crouch, { A: GM.kidArm('A', -60, -470, -1), B: GM.kidArm('B', 60, -470, 1), head: 4, lean: 0 }), { antic: .06 });
  GM.ghostFace(tl, 'gh', ey + .05, 'shock', { quick: 1 }); GM.gTake(tl, 'gh', ey + .05, { up: 1.2 });
  GM.drama(tl, n3 + 2.1, { color: '#d8ff5a', pop: .35 });

  /* S4 (n4-0.5 - n4+1.35): low angle at floor level: out steps... a tiny kitten. Mew. "Oh. It's just a kitten." */
  const s4 = n4 - .5;
  shot(s4); tl.set('#r-eyes', { opacity: 0 }, s4); vis(s4, '#kitW', 1);
  F(s4, 'low', 1760, 1300, { z: 1.9, dy: -40, dur: n4 + 1.35 - s4 });
  tl.fromTo('#kitW', { x: 0 }, { x: -140, duration: 1.2, ease: 'power1.out', immediateRender: false }, s4 + .05);
  for (let i = 0; i < 6; i++) tl.to('#kit .in', { y: i % 2 ? 0 : -8, duration: .1, ease: 'sine.inOut' }, s4 + .05 + i * .2);
  tl.to('#kit .eyes', { scaleY: .1, transformOrigin: '50% 50%', duration: .06, yoyo: true, repeat: 1 }, s4 + .9);

  /* S5 (n4+1.35 - END): wide two-shot, relieved... the kitten floats up and drifts THROUGH the closet door.
     The ghost faints flat. "We don't have a kitten." */
  const s5 = n4 + 1.35, fl = s5 + .15;
  shot(s5); vis(s5, '#kitW', 0); vis(s5, '#kitG', 1);
  F(s5, 'ms', 1420, 1060, { z: 1.12, dy: 80, dur: DUR - s5 });
  kidAt(s5, 1260, 1400); GM.kidPose(tl, 'kd', s5, GM.KPOSE.relaxed(), 0); GM.kidFace2(tl, 'kd', s5, 'happy', { quick: 1 });
  ghostAt(s5, 1135, 1230, .42); GM.ghostFace(tl, 'gh', s5, 'love', { quick: 1 });
  GM.ghostArm(tl, 'gh', 'L', s5, -150, 60, 0); GM.ghostArm(tl, 'gh', 'R', s5, 150, 60, 0);
  tl.fromTo('#kitg .in', { y: 0, opacity: 1 }, { y: -260, x: 110, opacity: .55, duration: 1.1, ease: 'sine.inOut', immediateRender: false }, fl);
  tl.to('#kitg .in', { x: 260, opacity: 0, duration: .5, ease: 'power1.in' }, fl + 1.0);
  GM.kidLook(tl, 'kd', fl + .1, .8, .2); GM.kidFace2(tl, 'kd', fl + .25, { mouth: 'o', eyes: 1.25, look: [.8, -.6] }, { quick: 1 });
  GM.ghostFace(tl, 'gh', fl + .25, 'shock', { quick: 1 });
  const fa = n5 - .1;
  tl.to('#gh-float', { scaleY: .25, scaleX: 1.5, transformOrigin: '50% 90%', duration: .3, ease: 'power2.in' }, fa);
  tl.to('#ghM', { y: 1330 - GY, duration: .3, ease: 'power2.in' }, fa);
  GM.ghostFace(tl, 'gh', fa, 'sleepy', { quick: 1 });
  GM.kidLook(tl, 'kd', n5, 0, .12); GM.kidFace2(tl, 'kd', n5, { mouth: 'flat', lid: .55 }, { quick: 1 });
  GM.lipsync(tl, 'kd', 'n5', n5 + .02, { rest: 'flat' });
  GM.take(tl, 'kd', n5 + .9, { A: GM.kidArm('A', -92, -182), B: GM.kidArm('B', -160, -330), head: 8, lean: -3 }, { antic: .07 });   // points at the door

  GM.bakeMotion(tl, DUR);
  GM.applyBlinks(tl);
  GM.animateUI(tl, EP);
  GM.checkShots();
  window.QA_EXEMPT = [[0, .45]];
  tl.seek(0);
})();
