/* GHOST ROOMMATE · EP 2 "The toaster only pops when you look away" — relatable everyday comedy (format 2).
   Rule of three: (1) he looks away -> POP, the toast flies at the lens; (2) the ghost holds his eyes open -> sneeze -> POP,
   the toast smacks the ghost (impact frame); (3) nobody looks -> POP, a perfect catch... twist: the ghost's face is burnt
   into the toast, and the toast WINKS. Warm evening kitchen, no narration over other shots, no night vision. */
(function () {
  gsap.registerPlugin(DrawSVGPlugin, CustomEase);
  const EP = window.EP, TL = EP.TL, END = EP.END, DUR = EP.DUR, $ = GM.$;
  const tl = gsap.timeline({ paused: true });
  window.__timelines = window.__timelines || {}; window.__timelines.main = tl;
  const SC = ['#s-room'], C = '#cam-r';
  const n1 = TL.n1, n2 = TL.n2, g1 = TL.g1, n3 = TL.n3, n4 = TL.n4, g2 = TL.g2;
  const KX = 1380, KY = 1400, KS = 1.15, GX = 1130, GY = 860, GS = .55;
  const FACE = KY - 523;
  const toast = (id, s, face) => `<g id="${id}"><g class="in" transform="scale(${s || 1})">
    <path d="M-62,-58 Q-74,-92 -36,-96 Q0,-118 36,-96 Q74,-92 62,-58 L58,62 Q0,72 -58,62Z" fill="#c9823a" stroke="#6a3a10" stroke-width="7"/>
    <path d="M-48,-52 Q-56,-80 -28,-82 Q0,-98 28,-82 Q56,-80 48,-52 L46,50 Q0,58 -46,50Z" fill="#f2c27a"/>
    ${face ? `<path d="M-34,40 Q-38,-50 0,-56 Q38,-50 34,40 l-11,-10 l-11,10 l-12,-10 l-12,10 l-11,-10Z" fill="#8a4a16" opacity=".85"/>
      <g class="eL"><ellipse cx="-14" cy="-14" rx="8" ry="11" fill="#3a1a06"/></g><g class="eR"><ellipse cx="14" cy="-14" rx="8" ry="11" fill="#3a1a06"/></g>
      <ellipse cx="0" cy="10" rx="5" ry="6" fill="#3a1a06"/>` : ''}</g></g>`;

  $(C).innerHTML = GM.svg(2200, 1920, `
    ${GM.premiumDefs('r')}${GM.motionDefs()}
    <defs>${GM.charLightDefs('r', 'eve', { keySide: 1, rim: '#ffe2a8', bounce: '#ff9a5a', wrap: '#ffcf8a', wrapA: .3, bounceA: .45 })}
      ${GM.charLightDefs('r', 'cool', { keySide: -1, rim: '#bfe6ff', bounce: '#ffb070', wrap: '#9ad8f0', wrapA: .3 })}</defs>
    <g id="bg">${GM.setKitchen('r')}
      <g id="tFloor" opacity="0">${toast('tF', .9)}</g>
      <path id="tSweat" d="M0,-18 Q12,0 0,10 Q-12,0 0,-18Z" fill="#bfe6ff" stroke="#3a6a9a" stroke-width="4" opacity="0" transform="translate(1076 930)"/>
    </g>
    ${GM.reflect('kdRef', '#kdM', 1400, { opacity: .14, fade: 300 })}
    <g id="kdM"><g id="kdR" transform="translate(${KX},${KY}) scale(${KS})">${GM.kidPro('kd')}</g></g>
    <g id="ghM"><g transform="translate(${GX},${GY}) scale(${GS})"><g id="ghS">${GM.ghostPro('gh', { armL: [-140, 60], armR: [140, 60], shadow: .0 })}</g></g></g>
    <g id="tFly1" opacity="0"><g transform="translate(960 905)">${toast('t1', 1)}</g></g>
    <g id="tFly2" opacity="0"><g transform="translate(1030 905)">${toast('t2', 1)}</g></g>
    <g id="tFly3" opacity="0"><g transform="translate(960 905)">${toast('t3', 1, 1)}</g></g>
    <g id="tBig" opacity="0"><g transform="translate(${KX} ${KY - 262 * KS})">${toast('tB', 1.2, 1)}</g></g>
    ${GM.word('wAchoo', 900, 640, 'ACHOO!', { size: 96, color: '#bfe6ff', rot: -8 })}
    ${GM.word('wBonk', 1240, 600, 'BONK!', { size: 120, color: '#ffd23f', rot: 7 })}
    ${GM.word('wAah', 1060, 560, 'AAAH!', { size: 130, color: '#ff3d5a', rot: -5 })}
    ${GM.lightRig('L', 'evening')}
  `);
  // toast stuck on the ghost's face (inside the float group so it squashes with him)
  $('#gh-float').insertAdjacentHTML('beforeend', `<g id="gh-toast" opacity="0" transform="translate(0 -120) rotate(10) scale(1.5)">${toast('gT', 1).replace('id="gT"', '')}</g>`);
  GM.buildFX(); GM.buildPremiumFX(); GM.buildUI(EP);

  const shot = (t) => GM.cut(tl, t, '#s-room', SC);
  const F = (t, type, x, y, o) => GM.frame(tl, C, t, type, x, y, o);
  const vis = (t, sel, on) => tl.set(sel, { autoAlpha: on ? 1 : 0 }, t);
  const kidAt = (t, x) => tl.set('#kdM', { x: x - KX }, t);
  const ghostAt = (t, x, y) => tl.set('#ghM', { x: x - GX, y: y - GY }, t);
  const gl = (wx, wy, gx, gy) => [(wx - gx) / GS, (wy - gy) / GS];
  tl.set({}, {}, DUR);

  GM.secKid('kd'); GM.secGhost('gh');
  GM.ghostIdle(tl, 'gh', DUR, { amp: 7, per: .95 });
  for (let t = 2.4; t < DUR; t += 3.3) GM.kidBlink2(tl, 'kd', t);
  for (let t = 1.2; t < DUR; t += 2.6) GM.ghostBlink(tl, 'gh', t);
  tl.fromTo('#kd-torso', { scaleY: 1 }, { scaleY: 1.012, transformOrigin: '50% 100%', duration: 1.4, repeat: Math.floor(DUR / 1.4), yoyo: true, ease: 'sine.inOut' }, 0);
  tl.to('#r-steam', { y: -12, opacity: .5, duration: 1.2, repeat: Math.floor(DUR / 1.2), yoyo: true, ease: 'sine.inOut' }, 0);
  GM.charLight(tl, 0, '#kdM', 'r', 'eve'); GM.charLight(tl, 0, '#ghM', 'r', 'eve');
  GM.kidLight('kd', -20);

  /* ---- frame 0: the toast is ALREADY launching at the lens while he's looking away (low angle from the counter) ---- */
  gsap.set('#s-room', { visibility: 'visible' }); gsap.set('#ghM', { autoAlpha: 0 });
  gsap.set('#r-toastA, #r-toastB', { y: 64 });           // both slots down (the flying slices are separate props)
  gsap.set('#r-lever', { y: 30 });
  const away = { A: GM.kidArm('A', -96, -176), B: GM.kidArm('B', 120, -250), head: -8, lean: -2 };
  GM.kidPoseNow('kd', away); GM.RIG.kd.last = away;
  GM.now((t) => { GM.kidFace2(t, 'kd', 0, 'happy', { quick: 1 }); GM.kidLook(t, 'kd', 0, .8, .01); GM.camTo(t, C, 0, 1220, 900, 1.45, 0, 0, -6); });
  gsap.set('#tFly1', { opacity: 1 }); gsap.set('#tFly1 .in', { y: -40, scale: 1.2, rotation: -12, transformOrigin: '50% 50%' });
  shot(0); GM.SHOTLOG.push({ t: 0, type: 'low' });

  /* S1 (0 - n2): POP. The toast rockets at the camera; he snaps back too late (double take); the slice lands on the floor. */
  GM.camTo(tl, C, .001, 1250, 905, 1.6, n2 - .03, 'power1.out', -3);
  tl.to('#r-lever', { y: 0, duration: .08 }, 0);
  tl.to('#tFly1 .in', { x: -260, y: -560, scale: 5.2, rotation: -70, duration: .42, ease: 'power2.in' }, 0);
  GM.smear(tl, '#tFly1', 0, .4, 'y'); tl.set('#tFly1', { opacity: 0 }, .42);
  const dt = GM.doubleTake(tl, 'kd', .02, { beat: .22, calm: 'happy', dir: .8, pose: { A: GM.kidArm('A', -210, -460), B: GM.kidArm('B', 200, -470), head: -6, dy: -6 } });
  tl.set('#tFloor', { opacity: 1, x: 620, y: 1440, rotation: 0 }, .6); tl.fromTo('#tFloor', { y: 1380 }, { y: 1440, duration: .08, ease: 'power2.in', immediateRender: false }, .55);
  GM.kidFace2(tl, 'kd', dt + .55, { mouth: 'frown', lid: .55, angry: .4 });
  GM.take(tl, 'kd', 1.15, { A: GM.kidArm('A', -92, -182), B: GM.kidArm('B', -180, -330), head: 10, lean: -6 }, { antic: .08 });  // points at the toaster
  GM.lipsync(tl, 'kd', 'n1', n1, { rest: 'frown' });

  /* S2 (n2 - g1): extreme close-up, eyes narrowing. "Not today." */
  shot(n2); F(n2, 'ecu', KX, FACE - 20, { z: 2.35, dur: g1 - n2, rot: 2 });
  GM.kidPose(tl, 'kd', n2, { A: GM.kidArm('A', -92, -182), B: GM.kidArm('B', 92, -182), head: -3, lean: -3 }, 0);
  GM.kidFace2(tl, 'kd', n2, { mouth: 'flat', lid: .45, angry: .8, look: [-.7, .1] }, { quick: 1 });
  GM.lipsync(tl, 'kd', 'n2', n2, { rest: 'flat' });

  /* S3 (g1 - g1+1.7): two-shot. The ghost floats in and holds his eyelids open with both noodle hands. */
  const s3 = g1;
  shot(s3); F(s3, 'ms', 1270, 900, { z: 1.55, dur: 1.7, rot: -2 });
  ghostAt(s3, 1130, 860); vis(s3, '#ghM', 1);
  tl.fromTo('#ghM', { x: 1030 - GX, autoAlpha: 0 }, { x: 0, autoAlpha: 1, duration: .35, ease: 'back.out(1.6)', immediateRender: false }, s3 + .001);
  GM.ghostFace(tl, 'gh', s3, 'happy', { quick: 1 }); GM.lipsync(tl, 'gh', 'g1', s3 + .05, { rest: 'smile' });
  const [eLx, eLy] = gl(KX - 40, FACE - 22, 1130, 860), [eRx, eRy] = gl(KX + 44, FACE - 22, 1130, 860);
  GM.ghostArm(tl, 'gh', 'L', s3, -150, 60, 0); GM.ghostArm(tl, 'gh', 'R', s3, 150, 60, 0);
  GM.ghostArm(tl, 'gh', 'R', s3 + .45, eLx, eLy - 30, .22, 'back.out(1.8)'); GM.ghostArm(tl, 'gh', 'L', s3 + .5, -160, -60, .2);
  GM.ghostArm(tl, 'gh', 'R', s3 + .72, eLx + 8, eLy - 46, .12);
  GM.kidPose(tl, 'kd', s3, { A: GM.kidArm('A', -92, -182), B: GM.kidArm('B', 92, -182), head: -3 }, 0);
  GM.kidFace2(tl, 'kd', s3 + .7, { mouth: 'flat', eyes: 1.6, pupil: .38, browY: -20, look: [-.8, .1] }, { quick: 1 });
  GM.squash(tl, '#kd-head', s3 + .72, 1.08, .95, .12);
  void eRx; void eRy;

  /* S4 (g1+1.7 - n3): high angle over the toaster (foreground). Staring contest; the toaster SWEATS; the ghost sneezes,
     lets go, he blinks... POP, the slice smacks the ghost in the face. */
  const s4 = g1 + 1.7, sn = g1 + 2.2, pp = g1 + 2.48, hit = g1 + 2.66;
  shot(s4); F(s4, 'high', 1230, 900, { z: 1.4, dy: 120, dur: n3 - s4, rot: 3 });
  GM.ghostArm(tl, 'gh', 'R', s4, eLx + 8, eLy - 46, 0);
  GM.kidFace2(tl, 'kd', s4, { mouth: 'flat', eyes: 1.6, pupil: .38, browY: -20, look: [-.8, .3] }, { quick: 1 });
  GM.ghostFace(tl, 'gh', s4, 'neutral', { quick: 1 });
  for (let i = 0; i < 6; i++) tl.to('#r-toaster, #r-lever', { x: i % 2 ? -4 : 4, duration: .05, ease: 'none' }, s4 + .05 + i * .08);
  tl.to('#r-toaster, #r-lever', { x: 0, duration: .05 }, s4 + .55);
  tl.set('#tSweat', { opacity: 1 }, s4 + .1); tl.fromTo('#tSweat', { y: 0 }, { y: 70, duration: .5, ease: 'power1.in', immediateRender: false }, s4 + .1); tl.set('#tSweat', { opacity: 0 }, s4 + .62);
  GM.ghostFace(tl, 'gh', sn - .25, 'gasp', { quick: 1 }); GM.gTake(tl, 'gh', sn, { up: -1 });
  GM.burst(tl, 'wAchoo', sn, .7);
  GM.ghostArm(tl, 'gh', 'R', sn, 160, -40, .12, 'power3.out'); GM.ghostArm(tl, 'gh', 'L', sn, -170, -40, .12, 'power3.out');
  GM.kidFace2(tl, 'kd', sn + .1, { mouth: 'flat', lid: .97 }, { quick: 1 });
  GM.kidFace2(tl, 'kd', pp + .02, { mouth: 'o', eyes: 1.3, pupil: .5, look: [-.6, -.4] }, { quick: 1 });
  tl.set('#tFly2', { opacity: 1 }, pp); tl.set('#r-lever', { y: 30 }, pp - .3); tl.to('#r-lever', { y: 0, duration: .06 }, pp);
  tl.fromTo('#tFly2 .in', { x: 0, y: 0, rotation: 0 }, { x: 100, y: -160, rotation: 200, duration: hit - pp, ease: 'power1.out', immediateRender: false }, pp);
  GM.smear(tl, '#tFly2', pp, hit - pp, 'y');
  tl.set('#tFly2', { opacity: 0 }, hit); vis(hit, '#gh-toast', 1);
  GM.impact(tl, C, hit); GM.gTake(tl, 'gh', hit, { up: -1.2 }); GM.burst(tl, 'wBonk', hit + .03, .8);
  GM.ghostFace(tl, 'gh', hit, 'sad', { quick: 1 });
  tl.to('#ghM', { x: '+=-30', duration: .12, ease: 'power2.out', yoyo: true, repeat: 1 }, hit);
  GM.doubleTake(tl, 'kd', hit + .05, { beat: .18, calm: { mouth: 'o', eyes: 1.2 }, dir: -.6, pose: { A: GM.kidArm('A', -150, -300, 1), B: GM.kidArm('B', 160, -300, -1), head: 6 }, face: 'shock' });

  /* S5 (n3 - n3+2.0): dutch two-shot. The ghost peels the toast off. "Okay. New plan. Nobody looks." Both cover their eyes. */
  const s5 = n3;
  shot(s5); F(s5, 'dutch', 1260, 890, { z: 1.45, dur: 2.0 });
  GM.charLight(tl, s5, '#kdM', 'r', 'cool'); GM.charLight(tl, s5, '#ghM', 'r', 'cool');
  GM.ghostFace(tl, 'gh', s5, 'sad', { quick: 1 });
  GM.ghostArm(tl, 'gh', 'R', s5, 40, -150, 0); GM.ghostArm(tl, 'gh', 'L', s5, -150, 60, 0);
  tl.to('#gh-toast', { y: 140, rotation: 60, opacity: 0, duration: .3, ease: 'power2.in' }, s5 + .1);
  GM.ghostArm(tl, 'gh', 'R', s5 + .1, 160, 90, .25);
  GM.kidPose(tl, 'kd', s5, GM.KPOSE.think(), 0); GM.kidFace2(tl, 'kd', s5, 'think', { quick: 1 });
  GM.lipsync(tl, 'kd', 'n3', s5 + .02, { rest: 'smirk' });
  const cover = { A: GM.kidArm('A', -36, -468, -1), B: GM.kidArm('B', 36, -468, 1), head: 4, dy: 4 };
  const cv = GM.take(tl, 'kd', s5 + 1.25, cover, { antic: .08 });
  GM.kidFace2(tl, 'kd', cv, { mouth: 'grin', lid: .97 }, { quick: 1 });
  GM.ghostArm(tl, 'gh', 'L', s5 + 1.3, -40, -150, .16, 'back.out(1.6)'); GM.ghostArm(tl, 'gh', 'R', s5 + 1.3, 40, -150, .16, 'back.out(1.6)');
  GM.ghostFace(tl, 'gh', s5 + 1.35, 'smile', { quick: 1 });

  /* S6 (n3+2.0 - g2): low angle. POP. He peeks through his fingers; the slice arcs down into his hands. "Yes!" */
  const s6 = n3 + 2.0;
  shot(s6); F(s6, 'low', 1230, 940, { z: 1.35, dur: g2 - s6 });
  GM.kidPose(tl, 'kd', s6, cover, 0); GM.kidFace2(tl, 'kd', s6, { mouth: 'grin', lid: .97 }, { quick: 1 });
  GM.ghostArm(tl, 'gh', 'L', s6, -40, -150, 0); GM.ghostArm(tl, 'gh', 'R', s6, 40, -150, 0);
  tl.set('#r-lever', { y: 30 }, s6 - .02); tl.to('#r-lever', { y: 0, duration: .06 }, s6);
  tl.set('#tFly3', { opacity: 1 }, s6);
  const ct = n4 - .08, hx = KX - 960, hy = KY - 262 * KS - 905;
  tl.fromTo('#tFly3 .in', { x: 0, y: 0, rotation: 0 }, { x: hx, duration: ct - s6, ease: 'none', immediateRender: false }, s6);
  tl.fromTo('#tFly3 .in', { y: 0 }, { y: -420, duration: (ct - s6) * .5, ease: 'power2.out', immediateRender: false }, s6);
  tl.to('#tFly3 .in', { y: hy, duration: (ct - s6) * .5, ease: 'power2.in' }, s6 + (ct - s6) * .5);
  tl.to('#tFly3 .in', { rotation: 360, duration: ct - s6, ease: 'none' }, s6);
  GM.kidPose(tl, 'kd', s6 + .35, { A: GM.kidArm('A', -36, -468, -1), B: GM.kidArm('B', 90, -300), head: -6 }, .14);
  GM.kidFace2(tl, 'kd', s6 + .4, { mouth: 'o', eyes: 1.25, look: [-.4, -.7] }, { quick: 1 });
  const hold = { A: GM.kidArm('A', -40, -262, 1), B: GM.kidArm('B', 40, -262, -1), head: 8 };
  GM.take(tl, 'kd', ct - .12, hold, { antic: .05, amt: .2 });
  tl.set('#tFly3', { opacity: 0 }, ct); vis(ct, '#tBig', 1);
  GM.kidFace2(tl, 'kd', ct + .04, 'joy', { quick: 1 }); GM.squash(tl, '#kd-head', ct, 1.06, .96, .12);
  GM.lipsync(tl, 'kd', 'n4', n4, { rest: 'grin' });
  GM.ghostArm(tl, 'gh', 'L', ct, -170, -120, .16); GM.ghostArm(tl, 'gh', 'R', ct, 170, -120, .16); GM.ghostFace(tl, 'gh', ct, 'happy', { quick: 1 });

  /* S7 (g2 - END): insert on the toast: the ghost's face is burnt into it. "Aww, it's me!" ... the toast WINKS.
     Pull back: they both scream, he throws it, it lands on the ghost's head. */
  shot(g2); F(g2, 'insert', KX - 50, KY - 262 * KS - 120, { z: 1.9, dur: 1.2, rot: -2 });
  GM.kidPose(tl, 'kd', g2, hold, 0); GM.kidFace2(tl, 'kd', g2, 'happy', { quick: 1 });
  ghostAt(g2, 1185, 860); GM.ghostFace(tl, 'gh', g2, 'love', { quick: 1 });
  GM.ghostArm(tl, 'gh', 'L', g2, -150, 60, 0); GM.ghostArm(tl, 'gh', 'R', g2, 150, 60, 0);
  GM.lipsync(tl, 'gh', 'g2', g2, { rest: 'smile' });
  const wk = g2 + 1.15;
  tl.to('#tB .eL', { scaleY: .1, transformOrigin: '50% 50%', duration: .07, yoyo: true, repeat: 1 }, wk);
  const pb = wk + .2;
  GM.camTo(tl, C, pb, 1240, 880, 1.15, .25, 'power3.out', 0); GM.SHOTLOG.push({ t: pb, type: 'ws' });
  GM.kidFace2(tl, 'kd', pb, { mouth: 'shout', eyes: 1.5, pupil: .42, browY: -18 }, { quick: 1 });
  GM.ghostFace(tl, 'gh', pb, 'shock', { quick: 1 }); GM.gTake(tl, 'gh', pb, { up: 1.2 });
  GM.burst(tl, 'wAah', pb + .03, .9);
  GM.take(tl, 'kd', pb + .05, GM.KPOSE.shock(), { antic: .05, amt: .3 });
  vis(pb + .1, '#tBig', 0);
  tl.set('#tFly3', { opacity: 1 }, pb + .1); tl.set('#tFly3 .in', { x: hx, y: hy, rotation: 0 }, pb + .1);
  tl.to('#tFly3 .in', { x: 1170 - 960, duration: .45, ease: 'none' }, pb + .1);
  tl.to('#tFly3 .in', { y: hy - 360, duration: .22, ease: 'power2.out' }, pb + .1); tl.to('#tFly3 .in', { y: 860 - 905 - 150, duration: .23, ease: 'power2.in' }, pb + .32);
  tl.to('#tFly3 .in', { rotation: -540, duration: .45, ease: 'none' }, pb + .1);
  tl.to('#tFly3 .in', { rotation: -548, duration: .3, ease: 'elastic.out(1,.4)' }, pb + .56);
  GM.gTake(tl, 'gh', pb + .55, { up: -.6 }); GM.ghostFace(tl, 'gh', pb + .6, 'nervous', { quick: 1 });

  GM.bakeMotion(tl, DUR);
  GM.applyBlinks(tl);
  GM.animateUI(tl, EP);
  GM.checkShots();
  window.QA_EXEMPT = [[0, .5], [pb, pb + .35]];
  tl.seek(0);
})();
