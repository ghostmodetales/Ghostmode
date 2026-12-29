/* GHOST PROBLEMS · #2 "Hide and seek with a ghost" — absurd ghost/human interaction (format 4) with a fourth-wall twist.
   The ghost is terrible at hiding: (1) pancaked under the rug (a ghost-shaped bump with eyes), peeled off the floor like a
   sticker; (2) pretending to be the lampshade, still glowing after the lamp is switched off; (3) he vanishes... because he
   is hiding on the viewer's side of the screen, face squashed against the glass: "Shh. Don't tell him." Then the kid's
   face slams against the glass too: "Found you." Bright warm daytime living room, no narration, no night vision. */
(function () {
  gsap.registerPlugin(DrawSVGPlugin, CustomEase);
  const EP = window.EP, TL = EP.TL, END = EP.END, DUR = EP.DUR, $ = GM.$;
  const tl = gsap.timeline({ paused: true });
  window.__timelines = window.__timelines || {}; window.__timelines.main = tl;
  const SC = ['#s-room'], C = '#cam-r';
  const n1 = TL.n1, n2 = TL.n2, n3 = TL.n3, n4 = TL.n4, g1 = TL.g1, n5 = TL.n5;
  const KX = 1150, KY = 1440, KS = 1.15, GX = 1150, GY = 1300, GS = .55;
  const FACE = (y) => (y || KY) - 523;
  const eyes = `<g><ellipse cx="-26" cy="0" rx="15" ry="20" fill="#141a36"/><ellipse cx="26" cy="0" rx="15" ry="20" fill="#141a36"/><circle cx="-21" cy="-7" r="5" fill="#fff"/><circle cx="31" cy="-7" r="5" fill="#fff"/></g>`;

  $(C).innerHTML = GM.svg(2200, 1920, `
    ${GM.premiumDefs('r')}${GM.motionDefs()}
    <defs>${GM.charLightDefs('r', 'sun', { keySide: -1, rim: '#fff2c0', bounce: '#7fc8ff', wrap: '#ffe0a0', wrapA: .3, bounceA: .4 })}
      <linearGradient id="glassG" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".45" stop-color="#fff" stop-opacity=".0"/>
        <stop offset=".5" stop-color="#fff" stop-opacity=".34"/><stop offset=".56" stop-color="#fff" stop-opacity="0"/><stop offset=".62" stop-color="#fff" stop-opacity=".12"/><stop offset=".66" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>
    <g id="bg">${GM.setLivingRoom('r', { lampOn: false, wall: '#ffb35a', wall2: '#ff8a4a' })}${GM.detailLiving('r', {})}
      <g id="hump" opacity="0"><path d="M980,1520 Q980,1440 1080,1432 Q1180,1440 1180,1520Z" fill="#3fb6ff" stroke="#1a4a7a" stroke-width="7"/>
        <g id="humpEyes" transform="translate(1080 1515) scale(.7)">${eyes}</g></g>
      <path id="rugFlap" d="M760,1520 Q900,1380 1180,1400 Q1400,1420 1520,1520 Q1150,1560 760,1520Z" fill="#2a8ad8" stroke="#1a4a7a" stroke-width="7" opacity="0"/>
    </g>
    ${GM.reflect('kdRef', '#kdM', KY, { opacity: .12, fade: 260 })}
    <g id="kdHide"><g id="kdM"><g id="kdR" transform="translate(${KX},${KY}) scale(${KS})">${GM.kidPro('kd')}</g></g></g>
    <g id="ghM"><g id="ghT" transform="translate(${GX},${GY}) scale(${GS})"><g id="ghS">${GM.ghostPro('gh', { armL: [-140, 60], armR: [140, 60], shadow: .2 })}</g></g></g>
    <use id="kdTop" href="#kdM" opacity="0"/>
    <g id="pancake" opacity="0"><g transform="translate(1080 1500)"><g class="in"><ellipse cx="0" cy="0" rx="150" ry="26" fill="#f4f6ff" stroke="#3a3a6a" stroke-width="6"/>
      <g transform="translate(0 -4) scale(.55 .3)">${eyes}</g></g></g></g>
    <g id="glass" opacity="0"><rect x="-200" y="-200" width="2600" height="2400" fill="url(#glassG)"/>
      <ellipse id="smudgeG" cx="820" cy="1000" rx="230" ry="200" fill="#fff" opacity=".07"/><ellipse id="smudgeK" cx="1320" cy="1000" rx="230" ry="220" fill="#fff" opacity="0"/></g>
    ${GM.word('wPeel', 760, 1120, 'SHLUUUP!', { size: 90, color: '#ffd23f', rot: -6 })}
    ${GM.word('wClick', 700, 600, 'CLICK.', { size: 80, color: '#fff', rot: 6 })}
    ${GM.word('wBonk', 1380, 700, 'SMOOSH!', { size: 110, color: '#ff3d5a', rot: 8 })}
    ${GM.lightRig('L', 'day')}
    <use id="ghLit" href="#ghM" opacity="0" style="filter:drop-shadow(0 0 26px #fff6c0) drop-shadow(0 0 70px #ffe9a0)"/>
  `);
  GM.buildFX(); GM.buildPremiumFX(); GM.buildUI(EP);

  const shot = (t) => GM.cut(tl, t, '#s-room', SC);
  const F = (t, type, x, y, o) => GM.frame(tl, C, t, type, x, y, o);
  const vis = (t, sel, on) => tl.set(sel, { autoAlpha: on ? 1 : 0 }, t);
  const kidAt = (t, x, y) => tl.set('#kdM', { x: x - KX, y: (y || KY) - KY }, t);
  const ghostAt = (t, x, y, s) => { tl.set('#ghM', { x: x - GX, y: y - GY }, t); tl.set('#ghT', { attr: { transform: `translate(${GX},${GY}) scale(${s || GS})` } }, t); };
  tl.set({}, {}, DUR);

  GM.secKid('kd'); GM.secGhost('gh');
  GM.ghostIdle(tl, 'gh', DUR, { amp: 7, per: .9 });
  for (let t = 2.6; t < DUR; t += 3.2) GM.kidBlink2(tl, 'kd', t);
  for (let t = 1.4; t < DUR; t += 2.5) GM.ghostBlink(tl, 'gh', t);
  tl.fromTo('#kd-torso', { scaleY: 1 }, { scaleY: 1.012, transformOrigin: '50% 100%', duration: 1.4, repeat: Math.floor(DUR / 1.4), yoyo: true, ease: 'sine.inOut' }, 0);
  GM.charLight(tl, 0, '#kdM', 'r', 'sun'); GM.charLight(tl, 0, '#ghM', 'r', 'sun');
  GM.kidLight('kd', 30);
  tl.to('#r-rays', { opacity: .75, duration: .01 }, 0);
  for (let i = 0; i < 5; i++) tl.to('#humpEyes', { scaleY: i % 2 ? .7 : .08, transformOrigin: '50% 50%', duration: .06 }, n1 + .9 + i * .06);

  /* ---- frame 0: the ghost, flattened into a pancake, is SLIDING across the floor at the lens and under the rug;
     the kid counts at the bookshelf, hands over his eyes ---- */
  gsap.set('#s-room', { visibility: 'visible' }); gsap.set('#ghM', { x: 1320 - GX, y: 1400 - GY }); gsap.set('#gh-float', { scaleY: .5, scaleX: 1.45, rotation: -8, transformOrigin: '50% 90%' });
  const count = { A: GM.kidArm('A', -36, -468, -1), B: GM.kidArm('B', 36, -468, 1), head: 6, lean: 2 };
  GM.kidPoseNow('kd', count); GM.RIG.kd.last = count;
  GM.now((t) => { GM.kidFace2(t, 'kd', 0, { mouth: 'grin', lid: .97 }, { quick: 1 }); GM.camTo(t, C, 0, 960, 1080, 1.22, 0, 0, 5); });
  gsap.set('#kdM', { x: 760 - KX });
  shot(0); GM.SHOTLOG.push({ t: 0, type: 'low' });

  /* S0 (0 - n2): low angle at floor level. The pancake ghost skids under the rug -> a ghost-shaped bump. Kid: "Ready or not!" */
  GM.camTo(tl, C, .001, 980, 1070, 1.18, n2 - .03, 'power1.inOut', 3);
  tl.to('#ghM', { x: 1080 - GX, y: 1420 - GY, duration: .45, ease: 'power3.out' }, 0);
  tl.to('#gh-float', { scaleY: .12, scaleX: 1.75, rotation: 0, duration: .45, ease: 'power2.in' }, 0);
  GM.ghostFace(tl, 'gh', 0, 'happy', { quick: 1 }); GM.smear(tl, '#gh-sec', 0, .3, 'x');
  tl.set('#ghM', { autoAlpha: 0 }, .48); tl.set('#hump', { opacity: 1 }, .48);
  tl.fromTo('#hump', { scaleY: .3, transformOrigin: '1080px 1520px' }, { scaleY: 1, duration: .35, ease: 'elastic.out(1,.45)', immediateRender: false }, .48);
  GM.lipsync(tl, 'kd', 'n1', n1, { rest: 'grin' });
  const spin = n1 + 1.55;
  GM.take(tl, 'kd', spin, Object.assign(GM.KPOSE.cheer(), { head: -6 }), { antic: .1 });
  GM.kidFace2(tl, 'kd', spin + .05, 'smug', { quick: 1 });

  /* S1 (n2 - n3): high angle. He lifts the rug: the ghost is a flat pancake. "Found you." He peels him off the floor. */
  shot(n2); F(n2, 'high', 1180, 986, { z: 1.2, dy: 160, push: 0, dur: n3 - n2 });
  kidAt(n2, 1330); GM.kidPose(tl, 'kd', n2, GM.KPOSE.handsHips(), 0); GM.kidFace2(tl, 'kd', n2, 'deadpan', { quick: 1 });
  vis(n2, '#hump', 0); vis(n2, '#rugFlap', 1); ghostAt(n2, 1080, 1420); vis(n2, '#ghM', 1); tl.set('#gh-float', { scaleY: .14, scaleX: 1.75, rotation: 0, transformOrigin: '50% 90%' }, n2); GM.ghostFace(tl, 'gh', n2, 'nervous', { quick: 1 });
  GM.ghostArm(tl, 'gh', 'L', n2, -150, 60, 0); GM.ghostArm(tl, 'gh', 'R', n2, 150, 60, 0);
  tl.fromTo('#rugFlap', { scaleY: .2, transformOrigin: '1140px 1520px' }, { scaleY: 1, duration: .25, ease: 'back.out(2)', immediateRender: false }, n2 + .02);
  GM.lipsync(tl, 'kd', 'n2', n2 + .05, { rest: 'flat' });
  const pl = n2 + .75;
  GM.take(tl, 'kd', pl - .15, GM.KPOSE.reach((1080 - 1330) / KS, (1490 - KY) / KS), { antic: .08 });
  tl.to('#gh-float', { scaleY: 1.9, scaleX: .62, duration: .38, ease: 'power2.in' }, pl);
  GM.burst(tl, 'wPeel', pl + .05, .8);
  const bo = n2 + 1.15;
  tl.to('#gh-float', { scaleY: 1, scaleX: 1, duration: .5, ease: 'elastic.out(1.1,.35)' }, bo);
  tl.to('#ghM', { y: 1290 - GY, duration: .3, ease: 'back.out(2)' }, bo);
  GM.ghostFace(tl, 'gh', bo, 'shock', { quick: 1 });
  GM.kidPose(tl, 'kd', bo + .05, GM.KPOSE.handsHips(), .2);

  /* S2 (n3 - n3+1.95): medium close-up up at the floor lamp: the ghost IS the lampshade. "Found you. Again."
     Click: the lamp goes off... the ghost keeps glowing. */
  const s2 = n3;
  shot(s2); vis(s2, '#rugFlap', 0); ghostAt(s2, 522, 700, .42); vis(s2, '#r-lamp', 1);
  tl.set('#r-lamp path, #r-lamp ellipse:not(:first-child)', { opacity: 0 }, s2);
  F(s2, 'mcu', 640, 830, { z: 1.45, dy: 0, dur: 1.95, rot: -3 });
  kidAt(s2, 770); GM.kidPose(tl, 'kd', s2, GM.KPOSE.handsHips(), 0); GM.kidFace2(tl, 'kd', s2, { mouth: 'flat', lid: .5, look: [-.6, -.8] }, { quick: 1 });
  GM.ghostFace(tl, 'gh', s2, 'smile', { quick: 1 }); GM.ghostArm(tl, 'gh', 'L', s2, -120, 120, 0); GM.ghostArm(tl, 'gh', 'R', s2, 120, 120, 0);
  tl.set('#r-lampGlow', { opacity: .8 }, s2);
  GM.lipsync(tl, 'kd', 'n3', s2 + .03, { rest: 'flat' });
  const ck = n3 + 1.25;
  GM.take(tl, 'kd', ck - .12, GM.KPOSE.reach((560 - 770) / KS, (1080 - KY) / KS), { antic: .07, amt: .3 });
  GM.burst(tl, 'wClick', ck, .6);
  tl.set('#L-Ldark', { opacity: .72 }, ck); tl.set('#r-lampGlow', { opacity: 0 }, ck);
  tl.set('#ghLit', { opacity: 1 }, ck + .15);
  GM.ghostFace(tl, 'gh', ck + .15, 'nervous', { quick: 1 });
  GM.kidFace2(tl, 'kd', ck + .3, { mouth: 'flat', lid: .5, angry: .3 }, { quick: 1 });

  /* S3a (n3+1.95 - n4): wide, whip pan. Round 3: he searches — throws the cushion, rips the curtain. Nothing. */
  const s3 = n3 + 1.95;
  shot(s3); tl.set('#ghLit', { opacity: 0 }, s3); vis(s3, '#ghM', 0); tl.set('#L-Ldark', { opacity: 0 }, s3); tl.set('#r-lampGlow', { opacity: 0 }, s3);
  tl.set('#r-lamp path, #r-lamp ellipse', { opacity: 1 }, s3);
  F(s3, 'ws', 1500, 1120, { z: 1.08, dur: n4 - s3, rot: -2 });
  GM.camTo(tl, C, s3, 1100, 1120, 1.08, 0, 0, 6); GM.camTo(tl, C, s3 + .001, 1500, 1120, 1.1, .3, 'power3.out', -2);
  kidAt(s3, 1395); GM.kidPose(tl, 'kd', s3, GM.KPOSE.reach(120, -300), 0); GM.kidFace2(tl, 'kd', s3, 'suspicious', { quick: 1 });
  tl.to('#r-cushionA', { x: -260, y: -420, rotation: -200, duration: .55, ease: 'power2.out', svgOrigin: '1500 1180' }, s3 + .5);
  GM.take(tl, 'kd', s3 + .45, { A: GM.kidArm('A', -92, -182), B: GM.kidArm('B', 170, -520), head: -8, lean: 4 }, { antic: .08 });
  GM.kidFace2(tl, 'kd', s3 + 1.1, 'nervous', { quick: 1 });

  /* S3b (n4 - g1): close-up, worried. "Okay... you win?" */
  shot(n4); F(n4, 'cu', 1420, FACE(), { z: 2.0, dur: g1 - n4 });
  GM.kidPose(tl, 'kd', n4, GM.KPOSE.shrug(), 0); GM.kidFace2(tl, 'kd', n4, 'sad', { quick: 1 });
  GM.lipsync(tl, 'kd', 'n4', n4 + .02, { rest: 'frown' });
  GM.kidLook(tl, 'kd', n4 + .3, -.6, .2); GM.kidLook(tl, 'kd', n4 + .9, .6, .2);

  /* S4 (g1 - n5): the twist: he is hiding on OUR side of the screen, face squashed on the glass. "Shh. Don't tell him."
     The room is behind him, the kid small and searching in the background. */
  shot(g1); GM.camTo(tl, C, g1, 1100, 1000, 1.0, 0, 0, 0); GM.camTo(tl, C, g1 + .001, 1100, 1000, 1.03, n5 - g1 - .02, 'sine.inOut', 0);
  GM.SHOTLOG.push({ t: g1, type: 'ots' });
  GM.dofOn(tl, g1, '#bg', 'r'); kidAt(g1, 1370); GM.kidPose(tl, 'kd', g1, GM.KPOSE.think(), 0); GM.kidFace2(tl, 'kd', g1, 'think', { quick: 1 });
  ghostAt(g1, 930, 1240, 1.45); vis(g1, '#ghM', 1); vis(g1, '#glass', 1);
  tl.set('#gh-float', { scaleX: 1.14, scaleY: .92, transformOrigin: '50% 50%' }, g1);
  tl.fromTo('#ghM', { y: 1240 - GY + 40 }, { y: 1240 - GY, duration: .2, ease: 'power3.out', immediateRender: false }, g1);
  GM.ghostFace(tl, 'gh', g1, 'smug', { quick: 1 }); GM.ghostArm(tl, 'gh', 'L', g1, -150, 60, 0);
  GM.ghostArm(tl, 'gh', 'R', g1, 150, 60, 0); GM.ghostArm(tl, 'gh', 'R', g1 + .15, 20, -60, .2, 'back.out(1.6)');   // finger to his lips
  GM.lipsync(tl, 'gh', 'g1', g1 + .05, { rest: 'smirk' });
  GM.kidWalk(tl, 'kd', g1 + .4, 1.2, -180, { root: '#kdM', x0: 1370 - KX, scale: KS, arms: { A: GM.kidArm('A', -40, -260, 1), B: GM.kidArm('B', 30, -380, 1) } });

  /* S5 (n5 - END): SMOOSH. The kid's face slams onto the glass next to his: "Found you." */
  shot(n5); GM.camTo(tl, C, n5, 1100, 1000, 1.03, 0, 0, 0); GM.SHOTLOG.push({ t: n5, type: 'cu' });
  tl.set('#kdR', { attr: { transform: `translate(1305,1957) scale(1.7)` } }, n5); kidAt(n5, KX, KY);
  tl.set('#kdRef', { opacity: 0 }, n5); vis(n5, '#kdHide', 0); vis(n5, '#kdTop', 1);
  GM.kidPose(tl, 'kd', n5, { A: GM.kidArm('A', -150, -470, 1), B: GM.kidArm('B', 150, -470, -1), head: -4 }, 0);
  tl.fromTo('#kdM', { y: 520 }, { y: 0, duration: .12, ease: 'power3.in', immediateRender: false }, n5 - .07);
  tl.set('#kd-head', { scaleX: 1.12, scaleY: .93, transformOrigin: '50% 50%' }, n5 + .05);
  GM.impact(tl, C, n5 + .05); GM.burst(tl, 'wBonk', n5 + .08, .8); tl.set('#smudgeK', { opacity: .08 }, n5 + .05);
  GM.kidFace2(tl, 'kd', n5 + .05, { mouth: 'grin', eyes: 1.2, look: [-.8, 0] }, { quick: 1 });
  GM.lipsync(tl, 'kd', 'n5', n5 + .1, { rest: 'grin' });
  GM.ghostFace(tl, 'gh', n5 + .05, 'shock', { quick: 1 }); GM.gTake(tl, 'gh', n5 + .05, { up: .5 });
  GM.ghostFace(tl, 'gh', n5 + .6, 'nervous', { quick: 1 });

  GM.bakeMotion(tl, DUR);
  GM.applyBlinks(tl);
  GM.animateUI(tl, EP);
  GM.checkShots();
  window.QA_EXEMPT = [[0, .5], [s3, s3 + .35], [n5 - .1, n5 + .2]];
  tl.seek(0);
})();
