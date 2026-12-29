/* GHOST ROOMMATE · EP 1 "The Cake" — format: dialogue sitcom (two characters, lip-sync, physical payoff).
   Built on lib/actors.js (full-body kid with IK, on-model ghost with arms + face library) and lib/sets.js (kitchen). */
(function () {
  gsap.registerPlugin(DrawSVGPlugin, CustomEase);
  const EP = window.EP, TL = EP.TL, END = EP.END, DUR = EP.DUR, $ = GM.$;
  const tl = gsap.timeline({ paused: true });
  window.__timelines = window.__timelines || {}; window.__timelines.main = tl;
  const SC = ['#s-kitchen'], C = '#cam-k';
  const k1 = TL.k1, g1 = TL.g1, k2 = TL.k2, g2 = TL.g2, g3 = TL.g3, k3 = TL.k3, g4 = TL.g4, k4 = TL.k4, g5 = TL.g5;
  const FONT = 'font-family="GMDisplay"';

  /* ---------------- art */
  const GX = 305, GY = 1060, GS = .55;       // ghost inside the fridge
  const G2 = [620, 1010, .86];                // ghost out in the kitchen
  $(C).innerHTML = GM.svg(2200, 1920, `
    ${GM.setKitchen('k', { cake: false, wall: '#8fd8cf', wall2: '#58b6ad' })}
    <g id="kdM"><g transform="translate(900,1400) scale(1.15)">${GM.kidPro('kd')}</g></g>
    <g id="ghM"><g transform="translate(${GX},${GY}) scale(${GS})"><g id="ghS">${GM.ghostPro('gh', { armL: [-120, 70], armR: [120, 70], groundY: 380, shadow: 0 })}</g></g></g>
    <g id="wind" opacity="0">${[0, 1, 2, 3].map((i) => `<path class="wl" d="M${880},${880 + i * 26} C${800},${870 + i * 30} ${740},${900 + i * 20} ${660 - i * 20},${880 + i * 34}" stroke="#ffffff" stroke-width="${10 - i}" fill="none" stroke-linecap="round" opacity=".9"/>`).join('')}</g>
    <g id="wcake" opacity="0"><g id="wcakeIn">${''}</g></g>
    <g id="stars" opacity="0">${[0, 1, 2].map((i) => `<path class="st" d="M0,-16 l5,11 l12,1 l-9,8 l3,12 l-11,-6 l-11,6 l3,-12 l-9,-8 l12,-1Z" transform="translate(${300 + Math.cos(i * 2.1) * 80},${830 + Math.sin(i * 2.1) * 20}) scale(1.4)" fill="#ffd23f" stroke="#7a5a00" stroke-width="2"/>`).join('')}</g>
    ${GM.lightRig('L', 'evening')}
  `);

  // props attached to the ghost (inside its float group so they bob with it): old cake with a bite, new lopsided cake
  const cakeOld = `<g id="gh-cakeOld"><ellipse cx="0" cy="150" rx="150" ry="26" fill="#fff" stroke="#5a6a8a" stroke-width="6"/>
    <path d="M-110,140 L-110,40 Q0,14 110,40 L110,140Z" fill="#ffb3d1" stroke="#8a2a5a" stroke-width="7"/>
    <path d="M30,40 L110,40 L110,140 L60,140 Q40,100 70,80 Q30,70 30,40Z" fill="#7a3a1a" stroke="#4a1a0a" stroke-width="6"/>
    <ellipse cx="-30" cy="38" rx="80" ry="18" fill="#fff0f6" stroke="#8a2a5a" stroke-width="6"/>
    <circle cx="-120" cy="100" r="30" fill="#f4faff" stroke="#29406a" stroke-width="5"/><circle cx="120" cy="100" r="30" fill="#f4faff" stroke="#29406a" stroke-width="5"/></g>`;
  const cakeNew = `<g id="gh-cakeNew" opacity="0"><ellipse cx="0" cy="160" rx="160" ry="28" fill="#fff" stroke="#5a6a8a" stroke-width="6"/>
    <path d="M-120,150 L-104,40 Q0,0 112,58 L120,150Z" fill="#9be15d" stroke="#2a5a12" stroke-width="7"/>
    <path d="M-104,50 Q-60,80 -30,40 Q0,74 30,46 Q60,80 106,62" fill="none" stroke="#fff" stroke-width="12" stroke-linecap="round"/>
    <text x="4" y="122" text-anchor="middle" ${FONT} font-size="40" fill="#ff3d6e" stroke="#fff" stroke-width="3" paint-order="stroke" transform="rotate(6 0 110)">HAPY BIRFDAY</text>
    ${[-50, 0, 50].map((x, i) => `<rect x="${x - 7}" y="${-30 + i * 8}" width="14" height="60" rx="5" fill="#3fe0ff" stroke="#1a4a7a" stroke-width="4"/>
      <g class="fl" opacity="0"><ellipse cx="${x}" cy="${-46 + i * 8}" rx="40" ry="40" fill="#ffb13b" opacity=".35"/><path d="M${x},${-74 + i * 8} q13,18 0,28 q-13,-10 0,-28Z" fill="#ffd23f" stroke="#ff7a1e" stroke-width="3"/></g>`).join('')}
    <circle cx="-130" cy="110" r="30" fill="#f4faff" stroke="#29406a" stroke-width="5"/><circle cx="130" cy="110" r="30" fill="#f4faff" stroke="#29406a" stroke-width="5"/></g>`;
  const xray = `<g id="gh-xray" opacity="0"><path d="${GM.ghostBody(0)}" fill="#1a4fa8" opacity=".92" stroke="#7ff6ff" stroke-width="12"/>
    <path d="M-150,40 Q0,0 150,40" stroke="#5ff0ff" stroke-width="3" opacity=".4" fill="none"/><path d="M-170,100 Q0,60 170,100" stroke="#5ff0ff" stroke-width="3" opacity=".4" fill="none"/>
    <g id="gh-xcake" transform="rotate(-14 0 60)"><path d="M-70,110 L-70,30 L80,10 L80,90Z" fill="#ffb3d1" stroke="#fff" stroke-width="6"/><path d="M-70,30 L80,10" stroke="#fff" stroke-width="14"/></g>
    ${[[-90, -10], [60, -30], [110, 120], [-120, 140], [20, 150]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="12" fill="#ffb3d1" stroke="#fff" stroke-width="3"/>`).join('')}
    <text x="0" y="230" text-anchor="middle" ${FONT} font-size="44" fill="#5ff0ff" letter-spacing="6">X-RAY</text></g>`;
  $('#gh-float').insertAdjacentHTML('beforeend', cakeOld + cakeNew);
  $('#gh-body').insertAdjacentHTML('afterend', xray);
  $('#gh-face').insertAdjacentHTML('beforeend', `<g id="gh-frost"><ellipse cx="82" cy="-66" rx="30" ry="20" fill="#ffb3d1" stroke="#8a2a5a" stroke-width="4"/><ellipse cx="-36" cy="-24" rx="18" ry="12" fill="#ffb3d1" stroke="#8a2a5a" stroke-width="4"/></g>
    <g id="gh-cheeks" opacity="0"><path d="M-150,-90 C-215,-80 -215,10 -150,18" fill="none" stroke="#29406a" stroke-width="7" stroke-linecap="round"/><path d="M150,-90 C215,-80 215,10 150,18" fill="none" stroke="#29406a" stroke-width="7" stroke-linecap="round"/><ellipse cx="-118" cy="-40" rx="40" ry="30" fill="#ffb3cc" opacity=".8"/><ellipse cx="118" cy="-40" rx="40" ry="30" fill="#ffb3cc" opacity=".8"/></g>
    <g id="gh-crumbs">${[[-20, -20], [10, -10], [30, -24], [-6, 0], [22, 4]].map(([x, y], i) => `<circle class="cr" cx="${x}" cy="${y}" r="${7 + (i % 2) * 3}" fill="#7a3a1a"/>`).join('')}</g>`);
  // the cake that stays in the air when the ghost is blown away (world copy of cakeNew at the ghost's hands)
  $('#wcakeIn').innerHTML = cakeNew.replace('id="gh-cakeNew" opacity="0"', 'id="cakeW"').replace(/class="fl" opacity="0"/g, 'class="flw" opacity="1"');
  gsap.set('#wcakeIn', { attr: { transform: `translate(${G2[0]},${G2[1]}) scale(${G2[2]})` } });

  GM.buildFX(); GM.buildUI(EP);

  /* ---------------- helpers */
  const shot = (t) => GM.cut(tl, t, '#s-kitchen', SC);
  const cam = (t, cx, cy, z, rot) => GM.camTo(tl, C, t, cx, cy, z, 0, 0, rot || 0);
  const camGo = (t, cx, cy, z, d, ease, rot) => GM.camTo(tl, C, t + .001, cx, cy, z, d, ease || 'sine.inOut', rot || 0);
  const ghostAt = (t, x, y, s, d, ease) => {            // move ghost (world) via the outer group, scale via ghS
    const v = { x: x - GX, y: y - GY }; if (!d) tl.set('#ghM', v, t); else tl.to('#ghM', Object.assign(v, { duration: d, ease: ease || 'power2.inOut' }), t);
    const sv = { scale: s / GS, transformOrigin: '0px 0px' }; if (!d) tl.set('#ghS', sv, t); else tl.to('#ghS', Object.assign(sv, { duration: d, ease: ease || 'power2.inOut' }), t);
  };
  const kidAt = (t, x) => tl.set('#kdM', { x: x - 900 }, t);
  const vis = (t, sel, on) => tl.set(sel, { autoAlpha: on ? 1 : 0 }, t);
  tl.set({}, {}, DUR);

  /* ---------------- life */
  GM.ghostIdle(tl, 'gh', DUR, { amp: 8, per: .9 });
  tl.fromTo('#k-fglow', { opacity: .75 }, { opacity: 1, duration: .3, repeat: Math.floor(DUR / .3), yoyo: true }, 0);
  tl.fromTo('#k-steam', { y: 0, opacity: .7 }, { y: -40, opacity: 0, duration: 1.2, repeat: Math.floor(DUR / 1.2) }, 0);
  tl.to('#k-clockM', { rotation: 360 * 2, svgOrigin: '820 250', duration: DUR, ease: 'none' }, 0);
  tl.fromTo('#k-lamp', { rotation: -1.5 }, { rotation: 1.5, svgOrigin: '1180 0', duration: 1.6, repeat: Math.floor(DUR / 1.6), yoyo: true, ease: 'sine.inOut' }, 0);
  for (let t = 2.2; t < DUR; t += 3.1) { GM.kidBlink2(tl, 'kd', t); }
  for (let t = 1.4; t < DUR; t += 2.7) { GM.ghostBlink(tl, 'gh', t); }
  // idle breathing on the kid (torso only, < 1 px/f: the listener stays still)
  tl.fromTo('#kd-torso', { scaleY: 1 }, { scaleY: 1.012, transformOrigin: '50% 100%', duration: 1.4, repeat: Math.floor(DUR / 1.4), yoyo: true, ease: 'sine.inOut' }, 0);

  /* ---------------- frame 0 state */
  gsap.set('#s-kitchen', { visibility: 'visible' });
  GM.kidPoseNow('kd', 'shock'); gsap.set('#kdM', { x: -40 });
  GM.now((t) => { GM.kidFace2(t, 'kd', 0, 'shock', { quick: 1 }); GM.ghostFace(t, 'gh', 0, 'gasp', { quick: 1 }); GM.kidLook(t, 'kd', 0, -.7, .01); });
  GM.kidLight('kd', 60); GM.ghostLight('gh', 200);
  gsap.set('#gh-cheeks', { opacity: 1 }); gsap.set('#k-fdoor', { scaleX: .62, svgOrigin: '148 1074' });
  shot(0);

  /* S1 (0 - g1) HOOK: fridge door swings open on the ghost mid-bite; the kid is already shouting */
  cam(0, 620, 1010, 1.0); camGo(0, 612, 1000, 1.1, g1 - .02, 'power1.out');
  tl.to('#k-fdoor', { scaleX: .12, svgOrigin: '148 1074', duration: .32, ease: 'power3.out' }, 0);
  tl.fromTo('#ghS', { rotation: -4 }, { rotation: 0, transformOrigin: '50% 50%', duration: .5, ease: 'elastic.out(1,.4)' }, 0);
  tl.fromTo('#gh-crumbs .cr', { y: 0, opacity: 1 }, { y: 160, opacity: 0, duration: .7, stagger: .08, ease: 'power2.in', repeat: 1 }, 0);
  GM.lipsync(tl, 'kd', 'k1', k1, { map: ['o', 'a', 'shout', 'shout'], rest: 'shout' });
  tl.fromTo('#kd', { y: 0 }, { y: -14, duration: .12, yoyo: true, repeat: 1, ease: 'power2.out' }, .05);

  /* S2 (g1 - k2) CLOSE-UP: cheeks stuffed, "Mm-mm. No." head shake, crumbs fly */
  shot(g1); cam(g1, 305, 1000, 2.0, 2); camGo(g1, 300, 995, 2.12, k2 - g1 - .02, 'sine.inOut', 0);
  GM.ghostFace(tl, 'gh', g1, { eye: 'norm', mouth: 'dot', lids: 1, brows: 'angry' });
  for (let i = 0; i < 4; i++) tl.to('#gh-face', { x: i % 2 ? 16 : -16, duration: .11, ease: 'sine.inOut' }, g1 + .35 + i * .11);
  tl.to('#gh-face', { x: 0, duration: .1 }, g1 + .8);
  tl.fromTo('#gh-crumbs .cr', { x: 0, y: 0, opacity: 1 }, { x: (i) => (i % 2 ? 90 : -90), y: -40, opacity: 0, duration: .45, stagger: .03, ease: 'power2.out' }, g1 + .4);
  GM.lipsync(tl, 'gh', 'g1', g1, { map: ['dot', 'dot', 'e', 'e'] });

  /* S3 (k2 - g2) TWO-SHOT, new angle: the kid points; the ghost licks the frosting off, smug */
  shot(k2); kidAt(k2, 980); cam(k2, 662, 1080, 1.0, 2); camGo(k2, 665, 1075, 1.04, g2 - k2 - .02, 'sine.inOut', 1);
  GM.kidPose(tl, 'kd', k2, 'pointL', .14, 'power3.out');
  GM.kidFace2(tl, 'kd', k2, 'suspicious'); GM.kidLook(tl, 'kd', k2, -.8);
  GM.lipsync(tl, 'kd', 'k2', k2 + .05, { rest: 'flat' });
  GM.ghostFace(tl, 'gh', k2 + .3, { eye: 'norm', mouth: 'dot', look: [12, 0] });
  tl.set('#gh-cheeks', { opacity: 0 }, k2 + 1.2);
  tl.to('#gh-frost ellipse', { scale: 0, transformOrigin: '50% 50%', duration: .12, stagger: .08, ease: 'power3.in' }, k2 + 1.45);
  GM.ghostFace(tl, 'gh', k2 + 1.5, 'smug');

  /* S4 (g2 - g2+2.2) the ghost floats out, arms crossed: "I'm a ghost. Food goes right through me." */
  const s5 = g2 + 2.2;
  shot(g2); tl.set('#gh-cakeOld', { autoAlpha: 0 }, g2); tl.set('#k-fdoor', { scaleX: 1 }, g2);
  ghostAt(g2, G2[0] - 140, G2[1] + 20, G2[2]); ghostAt(g2 + .02, G2[0], G2[1], G2[2], .55, 'back.out(1.4)');
  GM.ghostArm(tl, 'gh', 'L', g2, -200, 80, 0); GM.ghostArm(tl, 'gh', 'R', g2, 200, 80, 0); GM.ghostArm(tl, 'gh', 'L', g2 + .55, -270, -90, .25, 'back.out(2)'); GM.ghostArm(tl, 'gh', 'R', g2 + .55, 270, -90, .25, 'back.out(2)');
  GM.kidPose(tl, 'kd', g2, 'handsHips', 0); GM.kidFace2(tl, 'kd', g2, 'deadpan', { quick: 1 });
  cam(g2, 720, 1020, 1.04); camGo(g2, 728, 1012, 1.12, s5 - g2 - .02, 'sine.inOut');
  GM.ghostFace(tl, 'gh', g2 + .1, 'smug');
  GM.lipsync(tl, 'gh', 'g2', g2, { rest: 'smirk' });
  tl.to('#ghS', { rotation: -6, transformOrigin: '50% 50%', duration: .4, ease: 'power2.out' }, g2 + .6);
  tl.to('#ghS', { rotation: 0, duration: .4, ease: 'power2.inOut' }, g2 + 1.6);

  /* S5 (g2+2.2 - g3) X-RAY: the cake is right there, floating inside him */
  shot(s5); kidAt(s5, 1150); cam(s5, 640, 1060, 1.5); camGo(s5, 640, 1050, 1.58, g3 - s5 - .02, 'power1.out');
  tl.set('#gh-xray', { opacity: 1 }, s5); tl.set('#L-Lamb', { opacity: .38, attr: { fill: '#2a3aa8' } }, s5);
  tl.fromTo('#gh-xcake', { y: 0 }, { y: -14, duration: .5, yoyo: true, repeat: 2, ease: 'sine.inOut' }, s5);
  GM.ghostFace(tl, 'gh', s5 + .5, { eye: 'norm', mouth: 'dot', look: [0, 16], sweat: 1 });
  tl.to('#gh-face', { y: 10, duration: .3 }, s5 + .5);

  /* S6 (g3 - k3) ghost close-up, nervous: "Okay. It doesn't." (shrinks) */
  shot(g3); tl.set('#gh-xray', { opacity: 0 }, g3); tl.set('#L-Ldark', { opacity: 0 }, g3); tl.set('#L-Lamb', { opacity: .16, attr: { fill: '#ff9a3c' } }, g3);
  tl.set('#gh-face', { y: 0 }, g3); vis(g3, '#kdM', 0);
  cam(g3, 640, 960, 1.86, -2); camGo(g3, 640, 966, 1.98, k3 - g3 - .02, 'sine.inOut', 0);
  GM.ghostFace(tl, 'gh', g3, 'nervous');
  GM.lipsync(tl, 'gh', 'g3', g3, { rest: 'wobble', map: ['wobble', 'e', 'a', 'a'] });
  tl.to('#ghS', { scale: (G2[2] / GS) * .86, transformOrigin: '0px 0px', duration: .5, ease: 'power2.inOut' }, g3 + .2);
  GM.ghostArm(tl, 'gh', 'L', g3 + .1, -40, 20, .3); GM.ghostArm(tl, 'gh', 'R', g3 + .1, 40, 20, .3);

  /* S7 (k3 - g4) kid close-up, sad: "It was my birthday cake." */
  shot(k3); vis(k3, '#kdM', 1); kidAt(k3, 960); vis(k3, '#ghM', 0);
  tl.set('#ghS', { scale: G2[2] / GS }, k3);
  cam(k3, 920, 880, 1.6, 2); camGo(k3, 925, 885, 1.68, g4 - k3 - .02, 'sine.inOut', 1);
  GM.kidPose(tl, 'kd', k3, { A: GM.kidArm('A', -88, -168), B: GM.kidArm('B', 88, -168), head: 10, lean: 3, dy: 6 }, 0);
  GM.kidFace2(tl, 'kd', k3, 'sad', { quick: 1 }); GM.kidFace2(tl, 'kd', k3 + .55, 'cry');
  GM.lipsync(tl, 'kd', 'k3', k3, { rest: 'frown' });
  tl.set('#L-Lamb', { opacity: .34, attr: { fill: '#4a3aa8' } }, k3);

  /* S8 (g4 - k4) "I know. So I made you a new one!" whoosh -> lopsided cake, candles light themselves */
  shot(g4); vis(g4, '#ghM', 1); kidAt(g4, 1010); tl.set('#L-Lamb', { opacity: .16, attr: { fill: '#ff9a3c' } }, g4);
  GM.kidPose(tl, 'kd', g4, { A: GM.kidArm('A', -88, -168), B: GM.kidArm('B', 88, -168), head: 6, dy: 4 }, 0);
  GM.kidFace2(tl, 'kd', g4, 'sad', { quick: 1 }); tl.set('#kd-tears', { opacity: 1 }, g4); GM.kidLook(tl, 'kd', g4, -.7, .01);
  cam(g4, 790, 1010, 1.04); camGo(g4, 784, 1004, 1.1, k4 - g4 - .02, 'sine.inOut');
  GM.ghostFace(tl, 'gh', g4, 'smile'); GM.lipsync(tl, 'gh', 'g4', g4, { rest: 'happy' });
  GM.ghostArm(tl, 'gh', 'L', g4, -40, 30, 0); GM.ghostArm(tl, 'gh', 'R', g4, 40, 30, 0);
  ghostAt(g4 + .45, G2[0] - 520, G2[1], G2[2], .14, 'power3.in');           // whoosh off-screen left
  tl.set('#gh-cakeNew', { opacity: 1 }, g4 + .62);
  GM.ghostArm(tl, 'gh', 'L', g4 + .62, -130, 110, 0); GM.ghostArm(tl, 'gh', 'R', g4 + .62, 130, 110, 0);
  ghostAt(g4 + .62, G2[0], G2[1], G2[2], .22, 'back.out(1.6)');
  GM.squash(tl, '#gh-float', g4 + .84, .9, 1.08);
  GM.ghostFace(tl, 'gh', g4 + .9, 'happy');
  [0, 1, 2].forEach((i) => tl.fromTo(`#gh-cakeNew .fl:nth-of-type(${i + 1})`, { opacity: 0, scale: .2, transformOrigin: '50% 100%' }, { opacity: 1, scale: 1, duration: .18, ease: 'back.out(3)' }, g4 + 1.75 + i * .2));
  tl.to('#gh-cakeNew .fl', { opacity: 0, duration: .01 }, g4); // keep hidden until lit (seek-safe)
  [0, 1, 2].forEach((i) => tl.set(`#gh-cakeNew .fl:nth-of-type(${i + 1})`, { opacity: 1 }, g4 + 1.93 + i * .2));
  GM.kidFace2(tl, 'kd', g4 + 1.0, 'gasp'); tl.set('#kd-tears', { opacity: 0 }, g4 + 1.05);

  /* S9 (k4 - k4+1.87) kid melts: "Aww. Okay, that's sweet." */
  const s10 = k4 + 1.87;
  shot(k4); vis(k4, '#ghM', 0);
  cam(k4, 990, 900, 1.5, -2); camGo(k4, 990, 905, 1.6, s10 - k4 - .02, 'sine.inOut', 0);
  GM.kidPose(tl, 'kd', k4, { A: GM.kidArm('A', -20, -300, 1), B: GM.kidArm('B', 20, -300, -1), head: -6, dy: 0 }, .2, 'power2.out');
  GM.kidFace2(tl, 'kd', k4, 'love');
  GM.lipsync(tl, 'kd', 'k4', k4 + .05, { rest: 'smile' });
  GM.kidFace2(tl, 'kd', k4 + 1.55, { mouth: 'o', eyes: 1, lid: .2 });
  tl.to('#kd-lean', { attr: { transform: `rotate(-6 0 ${GM.K.hipY})` }, duration: .3, ease: 'power2.out' }, k4 + 1.6);   // inhale

  /* S10 (k4+1.87 - END) the blow: candles out... and the ghost, who weighs nothing, is blown into the fridge */
  const blow = k4 + 2.1, hitT = k4 + 2.52;
  shot(s10); vis(s10, '#ghM', 1);
  cam(s10, 790, 1010, 1.0); camGo(s10, 784, 1005, 1.04, blow - s10, 'sine.inOut');
  GM.ghostFace(tl, 'gh', s10, 'happy', { quick: 1 });
  tl.set('#kd-lean', { attr: { transform: `rotate(-6 0 ${GM.K.hipY})` } }, s10);
  tl.to('#kd-lean', { attr: { transform: `rotate(7 0 ${GM.K.hipY})` }, duration: .1, ease: 'power3.out' }, blow);
  GM.kidFace2(tl, 'kd', blow, { mouth: 'o', eyes: 1, lid: .55 }, { quick: 1 });
  tl.set('#wind', { opacity: 1 }, blow);
  tl.fromTo('#wind .wl', { drawSVG: '0% 0%' }, { drawSVG: '0% 100%', duration: .16, stagger: .03, ease: 'power2.out' }, blow);
  tl.to('#wind .wl', { drawSVG: '100% 100%', duration: .2, stagger: .03 }, blow + .2);
  // world cake stays in the air (flames out), ghost flies left
  tl.set('#wcake', { opacity: 1 }, blow); tl.set('#gh-cakeNew', { opacity: 0 }, blow);
  tl.to('#wcake .flw', { opacity: 0, duration: .08, stagger: .03 }, blow + .02);
  GM.ghostFace(tl, 'gh', blow, 'shock', { quick: 1 });
  tl.to('#ghM', { x: 300 - GX, y: 980 - GY, duration: hitT - blow, ease: 'power2.in' }, blow);
  tl.to('#ghS', { rotation: -540, transformOrigin: '50% 50%', duration: hitT - blow, ease: 'power1.in' }, blow);
  GM.camTo(tl, C, blow + .02, 330, 1000, 1.4, .36, 'power3.inOut');
  // the cake drops into the kid's hands (kid is off-screen right after the whip; it lands with a plop sound in the next beat)
  tl.to('#wcake', { y: 170, duration: .3, ease: 'power2.in' }, blow + .25);
  // splat on the fridge door: flatten, slide, magnets fall, dizzy stars
  tl.set('#ghS', { rotation: 0 }, hitT);
  tl.set('#gh-float', { scaleX: .55, scaleY: 1.25, transformOrigin: '0% 50%' }, hitT); tl.to('#gh-float', { scaleX: 1, scaleY: 1, transformOrigin: '0% 50%', duration: .6, ease: 'elastic.out(1,.35)' }, hitT + .01);
  GM.shake(tl, '#cam-k svg', hitT, .3, 10);
  GM.ghostFace(tl, 'gh', hitT, { eye: 'shut', mouth: 'wobble', brows: 'sad' }, { quick: 1 });
  tl.to('#ghM', { y: 1130 - GY, duration: END - hitT - .3, ease: 'power1.in' }, hitT + .3);
  [1, 2, 3].forEach((i) => tl.to(`#k-mag${i}`, { y: 1400 - 860 - i * 30, rotation: i % 2 ? 90 : -70, transformOrigin: '50% 50%', duration: .45, ease: 'power2.in' }, hitT + .05 + i * .12));
  tl.set('#stars', { opacity: 1 }, hitT + .25);
  tl.to('#stars', { rotation: 360, svgOrigin: '300 830', duration: 1.2, repeat: 1, ease: 'none' }, hitT + .25);
  GM.ghostFace(tl, 'gh', g5 - .1, { eye: 'arc', mouth: 'happy', blush: 1 });
  GM.lipsync(tl, 'gh', 'g5', g5, { rest: 'happy' });
  tl.to('#stars', { y: 150, duration: END - hitT - .3, ease: 'power1.in' }, hitT + .3);

  GM.applyBlinks(tl);
  GM.animateUI(tl, EP);
  window.QA_EXEMPT = [[g4 + .4, g4 + .9], [blow, hitT + .1]];
  tl.seek(0);
})();
