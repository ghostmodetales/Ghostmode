/* 3 AM. A ghost is texting you (#34): bedroom + phone chat, share moment = "leave him on read". */
(function () {
  gsap.registerPlugin(DrawSVGPlugin, CustomEase);
  const EP = window.EP, TL = EP.TL, END = EP.END, DUR = EP.DUR, $ = GM.$;
  const tl = gsap.timeline({ paused: true });
  window.__timelines = window.__timelines || {};
  window.__timelines.main = tl;
  const SC = ['#s-room', '#s-phone'];
  const r = GM.rng(34);

  /* ====================================================== SET 1: bedroom at 3 AM (world = screen, 1080 x 1920) */
  let stars = ''; for (let i = 0; i < 18; i++) stars += `<circle cx="${(770 + r() * 220).toFixed(0)}" cy="${(380 + r() * 240).toFixed(0)}" r="${(1.5 + r() * 2.5).toFixed(1)}" fill="#fff" opacity="${(.4 + r() * .5).toFixed(2)}"/>`;
  let quilt = ''; for (let x = 440; x < 1080; x += 80) for (let y = 1000; y < 1260; y += 80) quilt += `<rect x="${x + 6}" y="${y + 6}" width="68" height="68" rx="10" fill="${((x + y) / 80) % 2 ? '#2fb7a8' : '#ff8a5c'}" opacity=".55"/>`;
  const room = GM.svg(1080, 1920, `
    <defs>
      <linearGradient id="wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#170f33"/><stop offset="1" stop-color="#2d1d57"/></linearGradient>
      <linearGradient id="floorG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#22163e"/><stop offset="1" stop-color="#0d0919"/></linearGradient>
      <linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#bfe0ff" stop-opacity=".32"/><stop offset="1" stop-color="#bfe0ff" stop-opacity="0"/></linearGradient>
      <linearGradient id="wood" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#4a2f52"/><stop offset=".5" stop-color="#6b4675"/><stop offset="1" stop-color="#3b2442"/></linearGradient>
      <linearGradient id="cdoorG" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3d2c5c"/><stop offset="1" stop-color="#2a1e44"/></linearGradient>
      <radialGradient id="pLight" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#7fe8ff" stop-opacity=".8"/><stop offset="1" stop-color="#7fe8ff" stop-opacity="0"/></radialGradient>
      <radialGradient id="cGlow" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#9ff3ff" stop-opacity=".55"/><stop offset="1" stop-color="#9ff3ff" stop-opacity="0"/></radialGradient>
      <radialGradient id="moonG" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#fffbe8"/><stop offset=".6" stop-color="#ffe9a8"/><stop offset="1" stop-color="#ffe9a8" stop-opacity="0"/></radialGradient>
    </defs>
    <rect width="1080" height="1300" fill="url(#wall)"/>
    <rect y="1280" width="1080" height="640" fill="url(#floorG)"/><rect y="1272" width="1080" height="14" fill="#3a2a60"/>
    <ellipse cx="540" cy="1560" rx="440" ry="120" fill="#5a2f6e" opacity=".55"/><ellipse cx="540" cy="1560" rx="380" ry="96" fill="none" stroke="#ff8a5c" stroke-width="8" opacity=".4"/>
    <!-- window + moon (right) -->
    <rect x="760" y="360" width="240" height="280" rx="14" fill="#0b1640"/>${stars}
    <circle id="moon" cx="930" cy="440" r="70" fill="url(#moonG)"/><circle cx="930" cy="440" r="38" fill="#fff6d6"/>
    <path d="M760,500 H1000 M880,360 V640" stroke="#4a3a70" stroke-width="12"/><rect x="760" y="360" width="240" height="280" rx="14" fill="none" stroke="#4a3a70" stroke-width="16"/>
    <path d="M760,640 L1000,640 L1080,1240 L560,1240Z" fill="url(#beam)" opacity=".7"/>
    <!-- poster (original) -->
    <g transform="translate(470,420) rotate(-4)"><rect width="150" height="200" rx="8" fill="#ffd23f"/><path d="M75,40 L105,120 L45,120Z" fill="#ff2d4a"/><circle cx="75" cy="95" r="12" fill="#3fb6ff"/><path d="M55,130 L75,175 L95,130Z" fill="#ff8a5c"/></g>
    <!-- closet (left) -->
    <rect x="40" y="320" width="350" height="970" rx="10" fill="#120b20" stroke="#4a3a70" stroke-width="14"/>
    <rect x="56" y="336" width="318" height="938" fill="#05030b"/>
    <ellipse id="cGlowE" cx="160" cy="700" rx="160" ry="200" fill="url(#cGlow)" opacity=".5"/>
    <g id="gcW" transform="translate(165,780) scale(.55)">${GM.ghost('gc', { armX: 260, armY: 40 })}</g>
    <g id="cdoorR"><rect x="215" y="336" width="160" height="938" fill="url(#cdoorG)" stroke="#120b20" stroke-width="6"/>
      <path d="M232,380 H358 M232,430 H358 M232,480 H358 M232,530 H358 M232,580 H358" stroke="#1d1430" stroke-width="10"/><circle cx="232" cy="820" r="12" fill="#c8b8ff"/></g>
    <g id="cdoorL"><rect x="56" y="336" width="160" height="938" fill="url(#cdoorG)" stroke="#120b20" stroke-width="6"/>
      <path d="M74,380 H198 M74,430 H198 M74,480 H198 M74,530 H198 M74,580 H198" stroke="#1d1430" stroke-width="10"/><circle cx="198" cy="820" r="12" fill="#c8b8ff"/></g>
    <!-- bed (right) -->
    <rect x="520" y="760" width="540" height="160" rx="40" fill="url(#wood)" stroke="#24142c" stroke-width="8"/>
    <rect x="540" y="900" width="530" height="110" rx="20" fill="#e9e4ff"/>
    <ellipse cx="770" cy="925" rx="140" ry="58" fill="#fff" stroke="#c8c0ee" stroke-width="5"/>
    <g id="kdW" transform="translate(720,880) scale(.85)">${GM.kid('kd')}</g>
    <ellipse id="phoneLight" cx="640" cy="900" rx="260" ry="230" fill="url(#pLight)" opacity=".8" style="mix-blend-mode:screen"/>
    <path d="M440,1000 Q750,960 1080,990 L1080,1270 L440,1270Z" fill="#1f8f84" stroke="#0e4b45" stroke-width="7"/>${quilt}
    <path d="M440,1000 Q750,960 1080,990" stroke="#9ff0e4" stroke-width="10" fill="none" opacity=".6"/>
    <!-- phone in hands -->
    <g id="rph" transform="rotate(-8 560 940)">
      <rect x="520" y="868" width="84" height="146" rx="14" fill="#0c0c14" stroke="#4a4a66" stroke-width="4"/>
      <rect id="rphScr" x="526" y="876" width="72" height="130" rx="9" fill="#bff6ff"/>
      <g id="rphMsg"><rect x="532" y="900" width="52" height="22" rx="8" fill="#8a8aa0"/><rect x="532" y="930" width="40" height="22" rx="8" fill="#8a8aa0"/></g>
      <g id="rphNice" opacity="0"><rect x="526" y="876" width="72" height="130" rx="9" fill="#14040a"/><text x="562" y="935" text-anchor="middle" font-family="GMDisplay" font-size="17" fill="#ff3045">NICE</text><text x="562" y="958" text-anchor="middle" font-family="GMDisplay" font-size="17" fill="#ff3045">TRY</text></g>
      <rect id="rphOff" x="526" y="876" width="72" height="130" rx="9" fill="#000" opacity="0"/>
    </g>
    <circle cx="532" cy="1010" r="26" fill="#f2b893" stroke="#2b1a12" stroke-width="4"/><circle cx="596" cy="1002" r="26" fill="#f2b893" stroke="#2b1a12" stroke-width="4"/>
    <!-- bedside ghost (number one) -->
    <g id="gbW" transform="translate(330,830) scale(.78)">${GM.ghost('gb', { armX: 270, armY: 30 })}</g>
    <rect id="roomDim" x="0" y="0" width="1080" height="1920" fill="#05030d" opacity="0"/>
  `);
  $('#cam-room').innerHTML = room;
  // closet POV for the screenshot: screen-fixed louvres over the room
  let slats = ''; for (let y = -20; y < 1920; y += 120) slats += `<rect x="0" y="${y}" width="1080" height="30" fill="#07040e"/><rect x="0" y="${y + 30}" width="1080" height="5" fill="#3a2a60" opacity=".6"/>`;
  $('#s-room').insertAdjacentHTML('beforeend', `<div id="slatsOv" style="position:absolute;inset:0;visibility:hidden">${GM.svg(1080, 1920, `
    <defs><radialGradient id="vig" cx="50%" cy="45%" r="70%"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".85"/></radialGradient></defs>
    ${slats}<rect width="1080" height="1920" fill="url(#vig)"/>
    <path d="M110,420 v-60 h60 M970,420 v-60 h-60 M110,1180 v60 h60 M970,1180 v60 h-60" stroke="#fff" stroke-width="8" fill="none"/>
    <text x="140" y="1225" font-family="GMDisplay" font-size="44" fill="#fff">3:02 AM</text><circle cx="905" cy="1210" r="14" fill="#ff3045"/>`)}</div>`);

  /* ====================================================== SET 2: phone chat insert (screen coords) */
  let bokeh = ''; for (let i = 0; i < 24; i++) bokeh += `<circle cx="${(r() * 1300 - 100).toFixed(0)}" cy="${(300 + r() * 1400).toFixed(0)}" r="${(30 + r() * 90).toFixed(0)}" fill="${r() < .5 ? '#7fe8ff' : '#b18cff'}" opacity="${(.16 + r() * .22).toFixed(2)}"/>`;
  const bub = (id, y, txt, me, w) => {
    w = w || (txt.length * 23 + 56);
    const x = me ? 728 - w : 352;
    return `<g id="${id}" opacity="0"><rect x="${x}" y="${y}" width="${w}" height="88" rx="36" fill="${me ? '#2b7bff' : '#e3e3ee'}"/>
      <text x="${x + w / 2}" y="${y + 60}" text-anchor="middle" font-family="GMDisplay" font-size="44" fill="${me ? '#fff' : '#1a1a2e'}">${txt}</text></g>`;
  };
  const phone = GM.svg(1080, 1920, `
    <defs><filter id="bk" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="22"/></filter>
      <linearGradient id="pbg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#12093a"/><stop offset="1" stop-color="#2a0f3a"/></linearGradient>
      <radialGradient id="scrGlow" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#9fefff" stop-opacity=".55"/><stop offset="1" stop-color="#9fefff" stop-opacity="0"/></radialGradient>
      <clipPath id="scr"><rect x="338" y="414" width="404" height="812" rx="34"/></clipPath></defs>
    <rect width="1080" height="1920" fill="url(#pbg)"/>
    <g id="bokeh" filter="url(#bk)">${bokeh}</g>
    <ellipse cx="540" cy="820" rx="520" ry="620" fill="url(#scrGlow)"/>
    <g id="phoneG">
      <rect data-qa="ui" data-qa-name="phone" x="318" y="392" width="444" height="856" rx="54" fill="#0c0c14" stroke="#4a4a66" stroke-width="6"/>
      <rect x="338" y="414" width="404" height="812" rx="34" fill="#f5f6fb"/>
      <g clip-path="url(#scr)">
        <rect x="338" y="414" width="404" height="130" fill="#1a1a2e"/>
        <text x="362" y="446" font-family="GMDisplay" font-size="22" fill="#9fe6ff">3:00</text>
        <circle cx="400" cy="500" r="30" fill="#e9f4ff" stroke="#29406a" stroke-width="4"/><ellipse cx="391" cy="496" rx="5" ry="7" fill="#0b0f24"/><ellipse cx="409" cy="496" rx="5" ry="7" fill="#0b0f24"/>
        <text id="hdrU" x="446" y="512" font-family="GMDisplay" font-size="36" fill="#fff">UNKNOWN</text>
        <text id="hdrMe" x="446" y="512" font-family="GMDisplay" font-size="36" fill="#ff5a6e" opacity="0">ME (YOU)</text>
        <g id="chatA">${bub('b0', 580, 'u up?', false)}${bub('b1', 700, 'who dis', true)}
          <g id="dots" opacity="0"><rect x="352" y="820" width="150" height="88" rx="36" fill="#e3e3ee"/><circle class="dt" cx="390" cy="864" r="12" fill="#8a8aa0"/><circle class="dt" cx="427" cy="864" r="12" fill="#8a8aa0"/><circle class="dt" cx="464" cy="864" r="12" fill="#8a8aa0"/></g>
          ${bub('b2', 820, 'look left', false)}</g>
        <g id="blockBtn" opacity="0"><rect x="380" y="1110" width="320" height="80" rx="24" fill="#ff2d4a"/><text x="540" y="1164" text-anchor="middle" font-family="GMDisplay" font-size="40" fill="#fff">BLOCK</text></g>
        <g id="toast" opacity="0"><rect x="360" y="900" width="360" height="90" rx="22" fill="#1a0408" stroke="#ff3045" stroke-width="5"/><text x="540" y="962" text-anchor="middle" font-family="GMDisplay" font-size="48" fill="#ff3045">BLOCKED</text></g>
        ${bub('b3', 640, 'open the closet', false, 384)}
        ${bub('b4', 760, 'answer me', false)}
        <text id="readR" x="728" y="900" text-anchor="end" font-family="GMDisplay" font-size="34" fill="#5a5a74" opacity="0">Read 3:03 AM</text>
        <rect id="shutter" x="338" y="414" width="404" height="812" fill="#fff" opacity="0"/>
        <g id="thumbP" opacity="0"><rect x="356" y="980" width="200" height="226" rx="14" fill="#fff"/><rect x="366" y="990" width="180" height="206" rx="8" fill="#1d1436"/>
          <rect x="420" y="1090" width="126" height="70" rx="12" fill="#1f8f84"/><circle cx="470" cy="1072" r="26" fill="#f2b893"/><path d="M444,1066 q26,-30 52,0" fill="#7a4420"/><rect x="438" y="1080" width="16" height="26" rx="4" fill="#7fe8ff"/>
          <path d="M366,1010 H546 M366,1040 H546 M366,1120 H546 M366,1170 H546" stroke="#07040e" stroke-width="16"/></g>
      </g>
      <rect x="490" y="426" width="100" height="22" rx="11" fill="#0c0c14"/>
    </g>
    <g id="thumb"><path d="M250,1210 C300,1120 360,1100 400,1130 C430,1160 400,1210 360,1240 L300,1320 L220,1320Z" fill="#f2b893" stroke="#2b1a12" stroke-width="5"/><path d="M180,1320 C200,1250 260,1230 300,1260 L330,1320Z" fill="#2a73ef"/></g>
    <g id="fingers"><rect x="742" y="900" width="70" height="56" rx="26" fill="#f2b893" stroke="#2b1a12" stroke-width="5"/><rect x="742" y="970" width="74" height="56" rx="26" fill="#f2b893" stroke="#2b1a12" stroke-width="5"/><rect x="742" y="1040" width="70" height="56" rx="26" fill="#f2b893" stroke="#2b1a12" stroke-width="5"/></g>
    <g id="tap" opacity="0"><circle cx="540" cy="1150" r="34" fill="#f2b893" stroke="#2b1a12" stroke-width="5"/></g>
  `);
  $('#cam-phone').innerHTML = phone;

  GM.buildFX(); GM.buildUI(EP);

  /* ====================================================== CHOREOGRAPHY */
  const n5 = TL.n5, n4 = TL.n4, n3 = TL.n3, n2 = TL.n2, n1 = TL.n1, g1 = TL.g1;
  tl.set({}, {}, DUR);
  const P = '#cam-phone', R = '#cam-room';

  // continuous life
  tl.fromTo('#gc-float', { y: -8 }, { y: 8, duration: 1.2, repeat: Math.floor(DUR / 1.2), yoyo: true, ease: 'sine.inOut' }, 0);
  tl.fromTo('#gb-float', { y: -10 }, { y: 10, duration: 1.0, repeat: Math.floor(DUR / 1.0), yoyo: true, ease: 'sine.inOut' }, 0);
  tl.fromTo('#phoneLight', { opacity: .7 }, { opacity: .9, duration: .23, repeat: Math.floor(DUR / .23), yoyo: true, ease: 'sine.inOut' }, 0);
  tl.fromTo('#cGlowE', { opacity: .55 }, { opacity: .85, duration: .7, repeat: Math.floor(DUR / .7), yoyo: true, ease: 'sine.inOut' }, 0);
  tl.fromTo('#bokeh', { x: -60 }, { x: 60, duration: DUR, ease: 'none' }, 0);
  tl.fromTo('#moon', { scale: 1 }, { scale: 1.08, svgOrigin: '930 440', duration: 1.6, repeat: Math.floor(DUR / 1.6), yoyo: true, ease: 'sine.inOut' }, 0);
  GM.animateFX(tl, DUR); GM.now((t) => GM.rigKid(t, 'kd'));

  // frame-0 state
  gsap.set('#s-room', { visibility: 'visible' });
  gsap.set('#gbW', { opacity: 0 }); gsap.set('#gc-eyeglow', { opacity: .9 }); gsap.set('#gc-face', { x: 18 });
  gsap.set('#cdoorL', { scaleX: .38, svgOrigin: '56 800' });
  gsap.set('#b0', { opacity: 1 });
  GM.now((t) => GM.kidFace(t, 'kd', 0, { eyes: 1.25, pupil: .7, look: [-1, .6], mouth: 'o', worry: 1, sweat: 1, browY: -6 }, .01));

  // --- SHOT 1 hook (0 - n5): wide bedroom, the phone buzzes, eyes in the closet gap; slow push
  GM.cut(tl, 0, '#s-room', SC);
  tl.fromTo(R, { x: 540 - 545 * .98, y: 810 - 840 * .98, scale: .98, rotation: -1 }, { x: 540 - 518 * 1.06, y: 810 - 850 * 1.06, scale: 1.06, rotation: 0, duration: n5, ease: 'power1.out' }, 0);
  GM.shake(tl, '#rph', 0, .35, 5);
  GM.flash(tl, 0, '#leak', .6, .5);
  tl.to('#cdoorL', { scaleX: .34, svgOrigin: '56 800', duration: n5, ease: 'sine.inOut' }, 0);
  GM.kidBlink(tl, 'kd', 1.2);
  GM.kidFace(tl, 'kd', 1.5, { eyes: 1.35, pupil: .6, look: [-1, 0], mouth: 'scared', worry: 1, sweat: 1, browY: -8 });

  // --- SHOT 2 chat (n5 - n5+2.3): "who dis" -> typing -> "look left"
  GM.cut(tl, n5, '#s-phone', SC); GM.flash(tl, n5, '#flash', .3, .2);
  tl.fromTo(P, { x: 0, y: -10, scale: 1 }, { x: 540 - 540 * 1.06, y: 810 - 820 * 1.06, scale: 1.06, duration: 2.3, ease: 'power1.out' }, n5);
  tl.fromTo('#phoneG', { rotation: -4, svgOrigin: '540 820' }, { rotation: -1.5, svgOrigin: '540 820', duration: 2.3, ease: 'power1.out' }, n5);
  tl.fromTo('#thumb', { x: 0, y: 0 }, { x: 70, y: -40, duration: .25, yoyo: true, repeat: 1, ease: 'power2.out' }, n5 + .6);
  tl.fromTo('#b1', { opacity: 0, x: 80, scale: .8, svgOrigin: '640 744' }, { opacity: 1, x: 0, scale: 1, svgOrigin: '640 744', duration: .25, ease: 'back.out(2)' }, n5 + .9);
  tl.set('#dots', { opacity: 1 }, n5 + 1.2);
  tl.fromTo('#dots .dt', { y: 0 }, { y: -10, duration: .15, yoyo: true, repeat: 3, stagger: .08, ease: 'sine.inOut' }, n5 + 1.2);
  tl.set('#dots', { opacity: 0 }, n5 + 1.9);
  tl.fromTo('#b2', { opacity: 0, x: -80, scale: .8, svgOrigin: '440 864' }, { opacity: 1, x: 0, scale: 1, svgOrigin: '440 864', duration: .25, ease: 'back.out(2)' }, n5 + 1.9);
  tl.to('#b2 rect', { fill: '#ffd0d6', duration: .2 }, n5 + 2.0);

  // --- SHOT 3 look left (n5+2.3 - n4): the kid's eyes slide to the closet, the door creaks wider
  const s3 = n5 + 2.3;
  GM.cut(tl, s3, '#s-room', SC);
  GM.camTo(tl, R, s3, 425, 880, 1.04);
  GM.camTo(tl, R, s3 + .01, 420, 880, 1.1, n4 - s3 - .02, 'power2.in');
  GM.kidFace(tl, 'kd', s3, { eyes: 1.1, pupil: .8, look: [-1, -.2], mouth: 'neutral', worry: .7, sweat: 0 }, .01);
  GM.kidFace(tl, 'kd', s3 + .3, { eyes: 1.45, pupil: .5, look: [-1, -.2], mouth: 'o', worry: 1, sweat: 1, browY: -8 }, .12);
  tl.to('#cdoorL', { scaleX: .12, svgOrigin: '56 800', duration: .7, ease: 'power2.out' }, n5 + 2.45);
  tl.to('#gc-face', { x: -10, duration: .5, ease: 'power2.inOut' }, n5 + 2.6);
  tl.to('#cGlowE', { opacity: .9, duration: .3 }, n5 + 2.5);
  GM.shake(tl, '#kd-head', s3 + .3, .5, 4);

  // --- SHOT 4 block (n4 - n3): tap BLOCK, toast, then it texts from YOUR number
  GM.cut(tl, n4, '#s-phone', SC); GM.flash(tl, n4, '#flash', .3, .2);
  tl.set(['#b0', '#b1', '#b2'], { opacity: 0 }, n4); tl.set('#b0', { opacity: 1 }, n4);
  tl.set('#blockBtn', { opacity: 1 }, n4);
  tl.fromTo(P, { x: 540 - 540 * 1.02, y: 810 - 820 * 1.02, scale: 1.02 }, { x: 540 - 540 * 1.08, y: 810 - 820 * 1.08, scale: 1.08, duration: n3 - n4, ease: 'power1.in' }, n4);
  tl.fromTo('#tap', { opacity: 0, x: 60, y: 120 }, { opacity: 1, x: 0, y: 0, duration: .3, ease: 'power2.out' }, n4 + .25);
  tl.to('#blockBtn', { scale: .92, svgOrigin: '540 1150', duration: .08, yoyo: true, repeat: 1 }, n4 + .6);
  tl.to('#tap', { opacity: 0, duration: .15 }, n4 + .75);
  tl.set('#blockBtn', { opacity: 0 }, n4 + .7); tl.set('#b0', { opacity: 0 }, n4 + .7);
  tl.fromTo('#toast', { opacity: 0, scale: .5, svgOrigin: '540 945' }, { opacity: 1, scale: 1, svgOrigin: '540 945', duration: .2, ease: 'back.out(3)' }, n4 + .7);
  tl.to('#toast', { opacity: 0, duration: .15 }, n4 + 1.4);
  tl.set('#hdrU', { opacity: 0 }, n4 + 1.5); tl.set('#hdrMe', { opacity: 1 }, n4 + 1.5);
  tl.fromTo('#b3', { opacity: 0, x: -80, scale: .8, svgOrigin: '540 684' }, { opacity: 1, x: 0, scale: 1, svgOrigin: '540 684', duration: .25, ease: 'back.out(2)' }, n4 + 1.55);
  GM.flash(tl, n4 + 1.6, '#redflash', .8, .5); GM.shake(tl, '#phoneG', n4 + 1.6, .35, 8);

  // --- SHOT 5 power (n3 - n2): close on the phone + face; off, then it turns itself back on
  GM.cut(tl, n3, '#s-room', SC);
  tl.set('#cdoorL', { scaleX: .12 }, n3);
  GM.camTo(tl, R, n3, 640, 930, 2.0);
  GM.camTo(tl, R, n3 + .01, 640, 930, 2.12, n2 - n3 - .02, 'power1.inOut');
  GM.kidFace(tl, 'kd', n3, { eyes: 1.2, pupil: .7, look: [-1, .7], mouth: 'scared', worry: 1, sweat: 1 }, .01);
  tl.set('#rphOff', { opacity: 1 }, n3 + .6); tl.set('#phoneLight', { opacity: 0 }, n3 + .6); tl.set('#roomDim', { opacity: .55 }, n3 + .6);
  GM.kidFace(tl, 'kd', n3 + .7, { eyes: 1, pupil: 1, look: [-1, .7], mouth: 'neutral', worry: .3, sweat: 0 });
  tl.set('#rphOff', { opacity: 0 }, n3 + 1.5); tl.set('#rphNice', { opacity: 1 }, n3 + 1.5); tl.set('#roomDim', { opacity: .1 }, n3 + 1.5);
  tl.fromTo('#phoneLight', { opacity: 1 }, { opacity: .85, duration: .3 }, n3 + 1.5);
  GM.flash(tl, n3 + 1.5, '#redflash', .85, .5); GM.shake(tl, '#rph', n3 + 1.5, .4, 6);
  GM.kidFace(tl, 'kd', n3 + 1.55, { eyes: 1.5, pupil: .5, look: [-1, .7], mouth: 'o', worry: 1, sweat: 1, browY: -8 }, .1);
  tl.to('#kd-head', { y: -14, duration: .12, yoyo: true, repeat: 1 }, n3 + 1.55);

  // --- SHOT 6 screenshot (n2 - n2+1.75): shutter, thumbnail, push into it
  GM.cut(tl, n2, '#s-phone', SC);
  tl.set(['#toast', '#b0', '#b1', '#b2', '#dots', '#blockBtn'], { opacity: 0 }, n2); tl.set('#b3', { opacity: 1 }, n2);
  tl.set('#hdrU', { opacity: 0 }, n2); tl.set('#hdrMe', { opacity: 1 }, n2);
  tl.fromTo(P, { x: 540 - 540 * 1.0, y: 810 - 820 * 1.0, scale: 1 }, { x: 540 - 540 * 1.03, y: 810 - 820 * 1.03, scale: 1.03, duration: .9, ease: 'power1.out' }, n2);
  tl.fromTo('#shutter', { opacity: 0 }, { opacity: 1, duration: .05 }, n2 + .75); tl.to('#shutter', { opacity: 0, duration: .25 }, n2 + .8);
  tl.fromTo('#thumbP', { opacity: 0, scale: .4, svgOrigin: '456 1093' }, { opacity: 1, scale: 1, svgOrigin: '456 1093', duration: .25, ease: 'back.out(2)' }, n2 + .85);
  GM.camTo(tl, P, n2 + 1.35, 470, 1080, 1.55, .38, 'power3.in');

  // --- SHOT 7 the photo (n2+1.75 - n1): YOU, seen through the closet louvres
  const s7 = n2 + 1.75;
  GM.cut(tl, s7, '#s-room', SC);
  tl.set('#slatsOv', { visibility: 'visible' }, s7); tl.set('#slatsOv', { visibility: 'hidden' }, n1);
  tl.set(['#rphNice'], { opacity: 0 }, s7); tl.set('#roomDim', { opacity: .15 }, s7);
  GM.kidFace(tl, 'kd', s7, { eyes: 1.05, pupil: 1, look: [-1, .7], mouth: 'neutral', worry: .2, sweat: 0 }, .01);
  GM.camTo(tl, R, s7, 700, 930, 1.3);
  GM.camTo(tl, R, s7 + .01, 700, 925, 1.42, n1 - s7 - .02, 'power1.out');
  GM.flash(tl, s7, '#redflash', .7, .45); GM.shake(tl, '#cam-room svg', s7, .4, 10);

  // --- SHOT 8 leave him on read (n1 - g1)
  GM.cut(tl, n1, '#s-phone', SC);
  tl.set(['#b3', '#thumbP', '#shutter'], { opacity: 0 }, n1); tl.set('#hdrMe', { opacity: 0 }, n1); tl.set('#hdrU', { opacity: 1 }, n1);
  tl.set('#b4', { opacity: 1 }, n1);
  tl.fromTo(P, { x: 540 - 540 * 1.02, y: 810 - 820 * 1.02, scale: 1.02 }, { x: 540 - 560 * 1.08, y: 810 - 820 * 1.08, scale: 1.08, duration: g1 - n1, ease: 'power2.inOut' }, n1);
  tl.fromTo('#readR', { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: .2, ease: 'back.out(2)' }, n1 + 1.05);
  tl.to('#thumb', { x: -80, y: 120, duration: .5, ease: 'power2.in' }, n1 + 1.2);

  // --- SHOT 9 the ghost is AT the bed, offended (g1 - END)
  GM.cut(tl, g1, '#s-room', SC);
  tl.set('#gbW', { opacity: 1 }, g1); tl.set('#gcW', { opacity: 0 }, g1); tl.set('#cGlowE', { opacity: .15 }, g1);
  tl.set(['#rphNice', '#rphOff'], { opacity: 0 }, g1); tl.set('#roomDim', { opacity: 0 }, g1);
  GM.camTo(tl, R, g1, 520, 860, 1.04);
  GM.camTo(tl, R, g1 + .01, 500, 850, 1.16, END - g1 - .02, 'power1.inOut');
  GM.flash(tl, g1, '#flash', .55, .3); GM.shake(tl, '#cam-room svg', g1, .35, 12);
  GM.kidFace(tl, 'kd', g1, { eyes: 1.5, pupil: .5, look: [-1, -.3], mouth: 'o', worry: 1, sweat: 1, browY: -8 }, .06);
  tl.set('#gb-lids', { opacity: 1 }, g1);
  tl.fromTo('#gb-arm', { rotation: -20, svgOrigin: '150 -10' }, { rotation: 0, svgOrigin: '150 -10', duration: .3, ease: 'back.out(2)' }, g1 + .1);
  GM.talk(tl, '#gb-mouth', g1 + .1, 1.1, 1.3);
  tl.to(['#gb-blushL', '#gb-blushR'], { opacity: .95, scale: 1.4, transformOrigin: '50% 50%', duration: .3 }, g1 + .3);
  tl.to('#gb-face', { y: 6, duration: .25, yoyo: true, repeat: 3, ease: 'sine.inOut' }, g1 + .2);
  GM.kidFace(tl, 'kd', g1 + 1.3, { eyes: 1.1, pupil: 1, look: [-1, -.3], mouth: 'smile', worry: .9, sweat: 1, browY: -2 });
  tl.to('#kd-head', { rotation: -6, transformOrigin: '50% 90%', duration: .3, ease: 'back.out(2)' }, g1 + 1.3);
  tl.to('#gb-mouth', { scaleX: .55, scaleY: .6, transformOrigin: '50% 50%', duration: .15 }, g1 + 1.25);
  tl.to('#gbW', { rotation: 4, svgOrigin: '330 830', duration: .25, yoyo: true, repeat: 1 }, g1 + 1.35);

  GM.animateUI(tl, EP);
  window.QA_EXEMPT = [[n2 + 1.35, n2 + 1.75]];          // 0.38 s whip-zoom into the screenshot thumbnail
  tl.seek(0);
})();
