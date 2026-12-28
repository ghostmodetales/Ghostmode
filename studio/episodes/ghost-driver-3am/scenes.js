/* Ghost Driver at 3 AM (#33): episode choreography on the Ghostmode library. */
(function () {
  gsap.registerPlugin(DrawSVGPlugin, CustomEase);
  const EP = window.EP, TL = EP.TL, END = EP.END, DUR = EP.DUR, $ = GM.$;
  const tl = gsap.timeline({ paused: true });
  window.__timelines = window.__timelines || {};
  window.__timelines.main = tl;
  const SC = ['#s-car', '#s-phone', '#s-mirror'];
  const STRIP = 1400, SPEED = 900;            // outside world slides right at 900 px/s; streetlight every 700 px (0.78 s)

  /* ====================================================== SET 1: car interior, side cutaway (world 1400 x 2000) */
  const r = GM.rng(33);
  let sweeps = ''; for (let k = 0; k < 2; k++) for (let x = 0; x < STRIP; x += 700) sweeps += `<ellipse cx="${x + k * STRIP + 90}" cy="860" rx="300" ry="460" fill="url(#sweepG)"/>`;
  const shell = 'M-300,-300 H1700 V2300 H-300Z M60,1075 L150,560 Q170,540 200,540 L600,540 L600,1075Z M700,540 L1210,548 Q1330,570 1345,1075 L700,1075Z';
  const car = GM.svg(1400, 2000, `
    <defs>
      <linearGradient id="liner" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a2140"/><stop offset="1" stop-color="#3b2f58"/></linearGradient>
      <linearGradient id="door" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5a3c4a"/><stop offset=".25" stop-color="#432b38"/><stop offset="1" stop-color="#1e131c"/></linearGradient>
      <linearGradient id="seat" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3e2c3e"/><stop offset=".5" stop-color="#5e4260"/><stop offset="1" stop-color="#2e2030"/></linearGradient>
      <linearGradient id="glass" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".48" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".12"/><stop offset=".56" stop-color="#fff" stop-opacity="0"/></linearGradient>
      <radialGradient id="sweepG" cx="50%" cy="35%" r="50%"><stop offset="0" stop-color="#ffb35c" stop-opacity=".38"/><stop offset="1" stop-color="#ff7a2c" stop-opacity="0"/></radialGradient>
      <radialGradient id="dome" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#ffe9c2" stop-opacity=".7"/><stop offset="1" stop-color="#ffe9c2" stop-opacity="0"/></radialGradient>
      <radialGradient id="phoneGlow" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#7fe8ff" stop-opacity=".75"/><stop offset="1" stop-color="#7fe8ff" stop-opacity="0"/></radialGradient>
      <radialGradient id="led" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#ff3045"/><stop offset="1" stop-color="#ff3045" stop-opacity="0"/></radialGradient>
    </defs>
    <g id="outside">${GM.nightStrip('ns', STRIP, 500, 1080, 33)}</g>
    <path d="${shell}" fill="url(#liner)" fill-rule="evenodd"/>
    <path d="M60,1075 L150,560 Q170,540 200,540 L600,540 L600,1075Z M700,540 L1210,548 Q1330,570 1345,1075 L700,1075Z" fill="url(#glass)"/>
    <path d="M60,1075 L150,560 Q170,540 200,540 L600,540 L600,1075 M700,1075 L700,540 L1210,548 Q1330,570 1345,1075" fill="none" stroke="#14101f" stroke-width="22"/>
    <ellipse cx="650" cy="470" rx="160" ry="70" fill="url(#dome)"/><rect x="610" y="455" width="80" height="22" rx="10" fill="#ffe9c2"/>
    <g id="mirrorS"><rect x="512" y="520" width="14" height="70" fill="#1a1626"/><rect x="430" y="585" width="180" height="62" rx="20" fill="#14101f"/><rect x="442" y="595" width="156" height="42" rx="14" fill="#3a4466"/>
      <g id="fresh"><line x1="520" y1="647" x2="520" y2="720" stroke="#ddd" stroke-width="3"/><path d="M490,770 C488,730 500,716 520,716 C540,716 552,730 550,770 Q545,780 540,770 Q535,780 530,770 Q525,780 520,770 Q515,780 510,770 Q505,780 500,770 Q495,780 490,770Z" fill="#9fffb5" stroke="#1d6b34" stroke-width="3"/>
        <circle cx="510" cy="740" r="4" fill="#123"/><circle cx="530" cy="740" r="4" fill="#123"/></g></g>
    <g id="dash"><path d="M-300,880 L120,880 Q170,890 175,960 L175,1400 L-300,1400Z" fill="#191422"/><rect x="-30" y="920" width="170" height="74" rx="14" fill="#06121c" stroke="#2a3446" stroke-width="4"/>
      <text id="clock" x="55" y="975" text-anchor="middle" font-family="GMDisplay" font-size="52" fill="#5ff3ff">3:00</text>
      <ellipse cx="55" cy="955" rx="120" ry="70" fill="url(#phoneGlow)" opacity=".35"/></g>
    <g id="wheel"><line x1="110" y1="1150" x2="190" y2="1040" stroke="#14101f" stroke-width="34"/><ellipse cx="205" cy="1000" rx="36" ry="160" fill="none" stroke="#14101f" stroke-width="32"/><ellipse cx="205" cy="1000" rx="36" ry="160" fill="none" stroke="#3a3250" stroke-width="6"/></g>
    <g id="seatF"><path d="M600,830 Q640,810 690,830 L700,1320 L590,1320Z" fill="url(#seat)" stroke="#1b1220" stroke-width="5"/><rect x="606" y="740" width="86" height="110" rx="30" fill="url(#seat)" stroke="#1b1220" stroke-width="5"/></g>
    <g id="seatB"><path d="M1190,860 Q1235,840 1285,860 L1295,1320 L1180,1320Z" fill="url(#seat)" stroke="#1b1220" stroke-width="5"/><rect x="1196" y="770" width="88" height="112" rx="30" fill="url(#seat)" stroke="#1b1220" stroke-width="5"/></g>
    <g id="gdW" transform="translate(400,960) scale(.95)">${GM.ghost('gd', { armX: -205, armY: 45 })}</g>
    <g id="kdW" transform="translate(1010,880)"><g id="kdLean">${GM.kid('kd')}</g></g>
    <ellipse id="kidGlow" cx="930" cy="860" rx="230" ry="200" fill="url(#phoneGlow)" opacity="0" style="mix-blend-mode:screen"/>
    <g id="doors"><rect x="-300" y="1130" width="1000" height="900" fill="url(#door)"/><rect x="660" y="1130" width="1100" height="900" fill="url(#door)"/>
      <rect x="-300" y="1120" width="2000" height="20" fill="#8e8aa6"/><rect x="-300" y="1124" width="2000" height="5" fill="#e8e6ff" opacity=".6"/>
      <line x1="660" y1="1130" x2="660" y2="2000" stroke="#120b12" stroke-width="10"/>
      <path d="M-300,1330 L640,1330 M700,1330 L1700,1330" stroke="#2a1a24" stroke-width="40"/>
      <g id="handle"><rect x="800" y="1196" width="150" height="34" rx="17" fill="#2a2030"/><rect id="lever" x="812" y="1202" width="110" height="22" rx="11" fill="#d8d6ea"/></g>
      <g id="lockpin"><rect id="pin" x="1052" y="1084" width="18" height="40" rx="8" fill="#d8d6ea"/></g>
      <ellipse id="ledGlow" cx="1110" cy="1105" rx="60" ry="60" fill="url(#led)" opacity="0"/><circle id="ledDot" cx="1110" cy="1105" r="9" fill="#5a2a30"/></g>
    <g id="doorhand" opacity="0"><path d="M940,1070 C925,1110 912,1150 903,1185" stroke="#2a73ef" stroke-width="60" stroke-linecap="round" fill="none"/><circle cx="895" cy="1205" r="34" fill="#f2b893" stroke="#2b1a12" stroke-width="4"/></g>
    <g id="lockTag" opacity="0" data-qa="ui" data-qa-name="lock-tag"><rect x="970" y="1160" width="260" height="70" rx="14" fill="#1a0408" stroke="#ff3045" stroke-width="5"/><text x="1100" y="1212" text-anchor="middle" font-family="GMDisplay" font-size="46" fill="#ff3045">CHILD LOCK</text></g>
    <g id="zzz" opacity="0"><text id="z1" x="1060" y="760" font-family="GMDisplay" font-size="54" fill="#bfe8ff">Z</text><text id="z2" x="1100" y="700" font-family="GMDisplay" font-size="70" fill="#bfe8ff">Z</text><text id="z3" x="1150" y="630" font-family="GMDisplay" font-size="90" fill="#bfe8ff">Z</text></g>
    <g id="sweep" style="mix-blend-mode:screen">${sweeps}</g>
    <rect id="sleepDim" x="-300" y="-300" width="2000" height="2600" fill="#0a0620" opacity="0"/>
  `);
  $('#cam-car').innerHTML = car;

  /* ====================================================== SET 2: phone insert (screen coords) */
  let bokeh = ''; for (let i = 0; i < 26; i++) bokeh += `<circle cx="${(r() * 1300 - 100).toFixed(0)}" cy="${(300 + r() * 1400).toFixed(0)}" r="${(30 + r() * 90).toFixed(0)}" fill="${r() < .6 ? '#ff9a3c' : '#5fd8ff'}" opacity="${(.18 + r() * .25).toFixed(2)}"/>`;
  const review = (i) => `<g id="rev${i}" transform="translate(0,${i * 150})"><rect x="350" y="760" width="380" height="130" rx="18" fill="#ffffff" stroke="#ffd0d6" stroke-width="3"/>
      <circle cx="398" cy="806" r="24" fill="${['#c9d7ff', '#ffd9c9', '#d4ffd0'][i]}"/><text x="436" y="802" font-family="GMDisplay" font-size="26" fill="#ffb400">★<tspan fill="#c9c9d6">★★★★</tspan></text>
      <text x="370" y="858" font-family="GMDisplay" font-size="40" fill="#e0142e">STILL IN THE CAR.</text><text x="636" y="802" font-family="GMDisplay" font-size="20" fill="#8a8aa0">3:00 AM</text></g>`;
  const phone = GM.svg(1080, 1920, `
    <defs><filter id="bk" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="22"/></filter>
      <linearGradient id="pbg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#160c2e"/><stop offset="1" stop-color="#2a0f2a"/></linearGradient>
      <radialGradient id="scrGlow" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#9fefff" stop-opacity=".55"/><stop offset="1" stop-color="#9fefff" stop-opacity="0"/></radialGradient>
      <clipPath id="scr"><rect x="338" y="414" width="404" height="812" rx="34"/></clipPath>
      <linearGradient id="lake" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3aa0ff"/><stop offset="1" stop-color="#1060d0"/></linearGradient></defs>
    <rect width="1080" height="1920" fill="url(#pbg)"/>
    <g id="bokeh" filter="url(#bk)">${bokeh}</g>
    <ellipse cx="540" cy="820" rx="520" ry="620" fill="url(#scrGlow)"/>
    <g id="phoneG">
      <rect data-qa="ui" data-qa-name="phone" x="318" y="392" width="444" height="856" rx="54" fill="#0c0c14" stroke="#4a4a66" stroke-width="6"/>
      <rect x="338" y="414" width="404" height="812" rx="34" fill="#f5f6fb"/>
      <g clip-path="url(#scr)">
        <g id="appDriver">
          <rect x="338" y="414" width="404" height="120" fill="#1a1a2e"/><text x="540" y="470" text-anchor="middle" font-family="GMDisplay" font-size="30" fill="#fff">YOUR DRIVER</text>
          <text x="362" y="446" font-family="GMDisplay" font-size="22" fill="#9fe6ff">3:00</text>
          <circle cx="540" cy="610" r="78" fill="#e9f4ff" stroke="#29406a" stroke-width="5"/>
          <path d="M486,660 C482,600 506,560 540,560 C574,560 598,600 594,660 Q585,672 576,660 Q567,672 558,660 Q549,672 540,660 Q531,672 522,660 Q513,672 504,660 Q495,672 486,660Z" fill="#dcefff" stroke="#29406a" stroke-width="4"/>
          <ellipse cx="526" cy="606" rx="8" ry="11" fill="#0b0f24"/><ellipse cx="556" cy="606" rx="8" ry="11" fill="#0b0f24"/>
          <text x="540" y="730" text-anchor="middle" font-family="GMDisplay" font-size="44" fill="#ffb400">★<tspan fill="#c9c9d6">★★★★</tspan> <tspan fill="#1a1a2e">1.0</tspan></text>
          ${review(0)}${review(1)}${review(2)}
        </g>
        <g id="appMap" opacity="0">
          <rect x="338" y="414" width="404" height="812" fill="#e6ece4"/>
          <path d="M338,1000 L742,940 M420,414 L470,1226 M338,700 L742,760 M640,414 L610,1226" stroke="#fff" stroke-width="26"/><path d="M338,1000 L742,940 M420,414 L470,1226 M338,700 L742,760 M640,414 L610,1226" stroke="#cfd6cc" stroke-width="2"/>
          <rect x="350" y="1060" width="90" height="120" rx="12" fill="#bfe3b4"/><rect x="660" y="820" width="70" height="90" rx="12" fill="#bfe3b4"/>
          <path d="M470,470 C560,430 700,470 720,560 C740,640 660,690 580,680 C500,670 430,620 440,560 C445,520 455,490 470,470Z" fill="url(#lake)"/>
          <g id="ripples" opacity="0"><ellipse cx="575" cy="575" rx="40" ry="16" fill="none" stroke="#fff" stroke-width="5"/><ellipse cx="575" cy="575" rx="80" ry="32" fill="none" stroke="#fff" stroke-width="3"/></g>
          <path id="route" d="M455,1180 L462,1010 L600,990 L612,800 L590,700 L575,585" fill="none" stroke="#2b6fff" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/>
          <g id="carIcon"><circle cx="455" cy="1180" r="22" fill="#2b6fff" stroke="#fff" stroke-width="6"/></g>
          <g id="pin" opacity="0"><path d="M575,585 C540,540 545,500 575,498 C605,500 610,540 575,585Z" fill="#ff2d4a" stroke="#fff" stroke-width="5"/><circle cx="575" cy="530" r="11" fill="#fff"/></g>
          <g id="arrived" opacity="0"><rect x="360" y="430" width="360" height="74" rx="18" fill="#ff2d4a"/><text x="540" y="482" text-anchor="middle" font-family="GMDisplay" font-size="44" fill="#fff">ARRIVED</text></g>
          <text x="540" y="1205" text-anchor="middle" font-family="GMDisplay" font-size="26" fill="#3a3a50">ETA 3:03 AM</text>
        </g>
      </g>
      <rect x="490" y="426" width="100" height="22" rx="11" fill="#0c0c14"/>
    </g>
    <g id="thumb"><path d="M250,1210 C300,1120 360,1100 400,1130 C430,1160 400,1210 360,1240 L300,1320 L220,1320Z" fill="#f2b893" stroke="#2b1a12" stroke-width="5"/><path d="M180,1320 C200,1250 260,1230 300,1260 L330,1320Z" fill="#2a73ef"/></g>
    <g id="fingers"><rect x="742" y="900" width="70" height="56" rx="26" fill="#f2b893" stroke="#2b1a12" stroke-width="5"/><rect x="742" y="970" width="74" height="56" rx="26" fill="#f2b893" stroke="#2b1a12" stroke-width="5"/><rect x="742" y="1040" width="70" height="56" rx="26" fill="#f2b893" stroke="#2b1a12" stroke-width="5"/></g>
  `);
  $('#cam-phone').innerHTML = phone;

  /* ====================================================== SET 3: rear-view mirror insert (screen coords) */
  let road = ''; for (let i = 0; i < 8; i++) road += `<rect class="dsh" x="530" y="0" width="20" height="60" fill="#ffd27a"/>`;
  const mirror = GM.svg(1080, 1920, `
    <defs><linearGradient id="msky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#120a30"/><stop offset="1" stop-color="#3a1d5e"/></linearGradient>
      <radialGradient id="msw" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#ffb35c" stop-opacity=".45"/><stop offset="1" stop-color="#ffb35c" stop-opacity="0"/></radialGradient>
      <radialGradient id="hl" cx="50%" cy="100%" r="80%"><stop offset="0" stop-color="#fff2c2" stop-opacity=".55"/><stop offset="1" stop-color="#fff2c2" stop-opacity="0"/></radialGradient>
      <clipPath id="mclip"><rect x="140" y="610" width="800" height="390" rx="60"/></clipPath>
      <linearGradient id="chrome" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e9e9f5"/><stop offset=".5" stop-color="#6c6c84"/><stop offset="1" stop-color="#2a2a3c"/></linearGradient>
      <radialGradient id="geye" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#e6fbff"/><stop offset=".35" stop-color="#7fe8ff"/><stop offset="1" stop-color="#7fe8ff" stop-opacity="0"/></radialGradient></defs>
    <rect width="1080" height="1920" fill="url(#msky)"/>
    <path d="M0,1250 L460,880 L620,880 L1080,1250Z" fill="#1b1a2a"/><path d="M0,1920 L460,880 L620,880 L1080,1920Z" fill="#232236"/>
    <path d="M200,1920 L470,880 L610,880 L880,1920Z" fill="url(#hl)"/>
    <g id="roadDash">${road}</g>
    <rect x="0" y="1380" width="1080" height="540" fill="#120d1a"/><path d="M0,1380 Q540,1320 1080,1380" fill="none" stroke="#2c2440" stroke-width="10"/>
    <rect x="525" y="380" width="30" height="240" fill="#151320"/>
    <g id="mirrorFrame" data-qa="ui" data-qa-name="mirror"><rect x="110" y="580" width="860" height="450" rx="80" fill="url(#chrome)"/><rect x="128" y="598" width="824" height="414" rx="66" fill="#0a0a12"/></g>
    <g clip-path="url(#mclip)">
      <g id="refl">
        <rect x="140" y="610" width="800" height="390" fill="#251a34"/>
        <rect x="140" y="640" width="800" height="200" fill="#2b1f5e"/><g id="mSweep"><ellipse cx="300" cy="720" rx="200" ry="160" fill="url(#msw)"/></g>
        <path d="M180,1000 L200,820 Q540,780 880,820 L900,1000Z" fill="#4a3248"/>
        <g id="mkW" transform="translate(560,880) scale(.85)">${GM.kid('mk')}</g>
        <g id="gEyes" opacity="0"><ellipse cx="430" cy="800" rx="120" ry="120" fill="url(#geye)"/><ellipse cx="650" cy="800" rx="120" ry="120" fill="url(#geye)"/>
          <ellipse cx="430" cy="800" rx="34" ry="48" fill="#0b0f24"/><ellipse cx="650" cy="800" rx="34" ry="48" fill="#0b0f24"/></g>
      </g>
      <g id="reflR" opacity="0" style="mix-blend-mode:screen"><rect x="140" y="610" width="800" height="390" fill="#ff0040" opacity=".25"/></g>
      <rect x="140" y="610" width="800" height="390" fill="url(#chrome)" opacity=".08"/>
      <path d="M220,610 L420,610 L260,1000 L120,1000Z" fill="#fff" opacity=".07"/>
    </g>
    <g id="mfresh"><line x1="300" y1="1030" x2="300" y2="1140" stroke="#ddd" stroke-width="5"/><path d="M250,1230 C247,1170 268,1140 300,1140 C332,1140 353,1170 350,1230 Q342,1246 334,1230 Q326,1246 317,1230 Q309,1246 300,1230 Q292,1246 283,1230 Q275,1246 267,1230 Q258,1246 250,1230Z" fill="#9fffb5" stroke="#1d6b34" stroke-width="4"/>
      <circle cx="286" cy="1180" r="6" fill="#123"/><circle cx="314" cy="1180" r="6" fill="#123"/></g>
  `);
  $('#cam-mirror').innerHTML = mirror;

  GM.buildFX(); GM.buildUI(EP);

  /* ====================================================== CHOREOGRAPHY */
  const n5 = TL.n5, n4 = TL.n4, n3 = TL.n3, n2 = TL.n2, n1 = TL.n1, g1 = TL.g1;
  tl.set({}, {}, DUR);                                  // timeline length = DUR

  // continuous world motion (seek-safe wraps)
  GM.scroll(tl, '#ns-stars', STRIP, 8, DUR); GM.scroll(tl, '#ns-city', STRIP, SPEED * .12, DUR); GM.scroll(tl, '#ns-trees', STRIP, SPEED * .35, DUR);
  GM.scroll(tl, '#ns-poles', STRIP, SPEED, DUR); GM.scroll(tl, '#ns-rail', STRIP, SPEED * 1.3, DUR); GM.scroll(tl, '#ns-dashes', STRIP, SPEED * 1.6, DUR);
  GM.scroll(tl, '#sweep', STRIP, SPEED, DUR);
  tl.fromTo('#cam-car svg', { y: -3 }, { y: 3, duration: .11, repeat: Math.floor(DUR / .11), yoyo: true, ease: 'sine.inOut' }, 0);   // road vibration
  tl.fromTo('#gd-float', { y: -10 }, { y: 10, duration: 1.1, repeat: Math.floor(DUR / 1.1), yoyo: true, ease: 'sine.inOut' }, 0);
  tl.fromTo('#fresh', { rotation: -14 }, { rotation: 14, svgOrigin: '520 647', duration: .9, repeat: Math.floor(DUR / .9), yoyo: true, ease: 'sine.inOut' }, 0);
  tl.fromTo('#mfresh', { rotation: -10 }, { rotation: 10, svgOrigin: '300 1030', duration: .8, repeat: Math.floor(DUR / .8), yoyo: true, ease: 'sine.inOut' }, 0);
  tl.fromTo('#gd-rim', { opacity: .15 }, { opacity: .9, duration: .39, repeat: Math.floor(DUR / .39), yoyo: true, ease: 'sine.inOut' }, 0);
  tl.to('#clock', { opacity: .35, duration: .5, repeat: Math.floor(DUR / .5), yoyo: true, ease: 'steps(1)' }, 0);
  tl.fromTo('#bokeh', { x: -60 }, { x: 60, duration: DUR, ease: 'none' }, 0);
  for (let i = 0; i < 8; i++) tl.fromTo(`#roadDash .dsh:nth-child(${i + 1})`, { y: 880, scaleX: .2, scaleY: .2, transformOrigin: '50% 0%' }, { y: 1920, scaleX: 3, scaleY: 3, duration: 1.0, ease: 'power2.in', repeat: Math.floor(DUR), }, i * .125);
  tl.fromTo('#mSweep', { x: -200 }, { x: 700, duration: .78, repeat: Math.floor(DUR / .78), ease: 'none' }, 0);
  GM.animateFX(tl, DUR); GM.now((t) => { GM.rigKid(t, 'kd'); GM.rigKid(t, 'mk'); });

  // --- SHOT 1 hook (0 - n5): both characters, ghost glances at camera, kid terrified; slow push
  GM.cut(tl, 0, '#s-car', SC);
  // frame-0 state is applied directly (time-0 sets are not rendered by the first seek)
  gsap.set('#s-car', { visibility: 'visible' }); gsap.set('#gd-face', { x: 10 }); gsap.set('#gd-eyeglow', { opacity: .75 });
  GM.now((t) => GM.kidFace(t, 'kd', 0, { eyes: 1.3, pupil: .6, look: [-1, 0], mouth: 'o', worry: 1, sweat: 1, browY: -6 }, .01));
  tl.fromTo('#cam-car', { x: 540 - 707 * .95, y: 810 - 880 * .95, scale: .95, rotation: -1.0 }, { x: 540 - 707 * .99, y: 810 - 878 * .99, scale: .99, rotation: 0, duration: n5, ease: 'power1.out' }, 0);
  tl.to('#gd-face', { x: -38, duration: .6, ease: 'power2.inOut' }, .75);
  tl.to('#gd-eyeglow', { opacity: 0, duration: .5 }, .8);
  GM.shake(tl, '#kd-head', .05, .5, 4);
  GM.kidBlink(tl, 'kd', 1.45);

  // --- SHOT 2 rating wide (n5 - n5+1.5): kid leans to read the driver's phone, cyan glow
  GM.camTo(tl, '#cam-car', n5, 1000, 900, 1.45);
  GM.camTo(tl, '#cam-car', n5 + .01, 990, 900, 1.55, 1.48, 'power1.inOut');
  tl.to('#kdLean', { rotation: -7, transformOrigin: '50% 100%', duration: .5, ease: 'power2.out' }, n5);
  GM.kidFace(tl, 'kd', n5, { eyes: 1.05, look: [-1, .5], mouth: 'neutral', worry: .6, sweat: 0 });
  tl.to('#kidGlow', { opacity: .85, duration: .3 }, n5);
  GM.kidBlink(tl, 'kd', n5 + .9);

  // --- SHOT 3 phone insert (n5+1.5 - n4): the reviews
  const p0 = n5 + 1.5;
  GM.cut(tl, p0, '#s-phone', SC); GM.flash(tl, p0, '#flash', .35, .2); GM.flash(tl, p0, '#leak', .8, .5);
  tl.fromTo('#cam-phone', { x: 0, y: -10, scale: 1, rotation: 0 }, { x: 540 - 540 * 1.02, y: 810 - 820 * 1.02, scale: 1.02, duration: n4 - p0, ease: 'power1.out' }, p0);
  tl.fromTo('#phoneG', { rotation: -4, svgOrigin: '540 820' }, { rotation: -1.5, svgOrigin: '540 820', duration: n4 - p0, ease: 'power1.out' }, p0);
  [0, 1, 2].forEach((i) => { tl.fromTo(`#rev${i}`, { opacity: 0, x: 120 }, { opacity: 1, x: 0, duration: .25, ease: 'back.out(2)' }, n5 + 2.05 + i * .3); });
  tl.fromTo('#appDriver', { y: 0 }, { y: -40, duration: .6, ease: 'power2.inOut' }, n5 + 2.6);

  // --- SHOT 4 map insert (n4 - n4+1.5): route draws into the lake
  GM.cut(tl, n4, '#s-phone', SC);
  tl.set('#appDriver', { opacity: 0 }, n4); tl.set('#appMap', { opacity: 1 }, n4);
  tl.set('#cam-phone', { x: 540 - 540 * 1.03, y: 810 - 820 * 1.03, scale: 1.03, rotation: 0 }, n4);
  tl.to('#cam-phone', { scale: 1.06, x: 540 - 540 * 1.06 - 16, y: 810 - 820 * 1.06, duration: 1.5, ease: 'power2.in' }, n4);
  tl.fromTo('#route', { drawSVG: '0%' }, { drawSVG: '100%', duration: 1.0, ease: 'power1.inOut' }, n4 + .4);
  tl.fromTo('#carIcon', { opacity: 1 }, { opacity: 1, duration: .01 }, n4);
  tl.fromTo('#pin', { opacity: 0, y: -120 }, { opacity: 1, y: 0, duration: .35, ease: 'bounce.out' }, n4 + 1.4);
  tl.fromTo('#ripples', { opacity: 1, scale: .4, svgOrigin: '575 575' }, { opacity: 0, scale: 1.6, svgOrigin: '575 575', duration: .9, ease: 'power2.out' }, n4 + 1.42);
  tl.fromTo('#arrived', { opacity: 0, y: -60 }, { opacity: 1, y: 0, duration: .25, ease: 'back.out(2)' }, n4 + 1.4);
  GM.flash(tl, n4 + 1.4, '#redflash', .9, .5); GM.shake(tl, '#phoneG', n4 + 1.4, .35, 8);

  // --- SHOT 5 reaction (n4+1.5 - n3): extreme close-up, dolly push + tremble
  const rx = n4 + 1.5;
  GM.cut(tl, rx, '#s-car', SC);
  tl.set('#kdLean', { rotation: 0 }, rx); tl.set('#kidGlow', { opacity: .5 }, rx);
  GM.camTo(tl, '#cam-car', rx, 1000, 880, 2.0);
  GM.camTo(tl, '#cam-car', rx + .01, 1000, 880, 2.35, n3 - rx - .02, 'power2.in');
  GM.kidFace(tl, 'kd', rx, { eyes: 1.4, pupil: .5, look: [0, 0], mouth: 'scared', worry: 1, sweat: 1, browY: -8 }, .12);
  GM.shake(tl, '#kd-head', rx + .1, 1.3, 3);
  tl.fromTo('#kd-sweat', { y: 0 }, { y: 60, duration: 1.2, ease: 'power1.in' }, rx + .2);

  // --- SHOT 6 door (n3 - n2): reaches for the handle, pulls twice, the lock pin slams down
  GM.cut(tl, n3, '#s-car', SC);
  tl.set('#kidGlow', { opacity: 0 }, n3);
  GM.camTo(tl, '#cam-car', n3, 960, 1050, 1.3);
  GM.camTo(tl, '#cam-car', n3 + .01, 972, 1050, 1.38, n2 - n3 - .02, 'power1.inOut');
  GM.kidFace(tl, 'kd', n3, { eyes: 1.2, look: [-.8, .8], mouth: 'scared', worry: 1, sweat: 1 });
  tl.fromTo('#doorhand', { opacity: 0, x: 60, y: -80 }, { opacity: 1, x: 0, y: 0, duration: .45, ease: 'power2.out' }, n3 + .35);
  [.95, 1.45].forEach((d) => { tl.to(['#doorhand', '#lever'], { x: 24, duration: .08, yoyo: true, repeat: 1, ease: 'power2.out' }, n3 + d); GM.shake(tl, '#cam-car svg', n3 + d, .2, 6); });
  tl.to('#pin', { y: 32, duration: .08, ease: 'power4.in' }, n3 + 1.72);
  tl.to('#ledDot', { attr: { fill: '#ff3045' }, duration: .05 }, n3 + 1.75);
  tl.to('#ledGlow', { opacity: 1, duration: .1 }, n3 + 1.75);
  tl.to('#ledGlow', { opacity: .55, duration: .3, yoyo: true, repeat: 3 }, n3 + 1.9);
  tl.fromTo('#lockTag', { opacity: 0, scale: .4, svgOrigin: '1100 1195' }, { opacity: 1, scale: 1, svgOrigin: '1100 1195', duration: .22, ease: 'back.out(3)' }, n3 + 1.76);
  GM.flash(tl, n3 + 1.75, '#redflash', .75, .45);
  GM.kidFace(tl, 'kd', n3 + 1.8, { eyes: 1.4, pupil: .5, look: [.6, .2], mouth: 'o', worry: 1, sweat: 1, browY: -8 }, .1);
  tl.to('#lockTag', { opacity: 0, duration: .15 }, n2 - .2);           // gone before the next cut (no caption overlap)
  tl.to('#doorhand', { opacity: 0, duration: .15 }, n2 - .2);

  // --- SHOT 7 mirror (n2 - n1): you are not in the back seat; then the eyes
  GM.cut(tl, n2, '#s-mirror', SC); GM.flash(tl, n2, '#leak', .7, .5);
  tl.fromTo('#cam-mirror', { x: 0, y: 0, scale: 1, rotation: 0 }, { x: 540 - 540 * 1.02, y: 810 - 805 * 1.02, scale: 1.02, duration: n1 - n2, ease: 'power1.inOut' }, n2);
  GM.kidFace(tl, 'mk', n2, { eyes: 1.1, look: [.2, -.4], mouth: 'neutral', worry: .5 }, .01);
  tl.to('#mkW', { opacity: 0, scaleY: 1.6, scaleX: .4, transformOrigin: '50% 100%', duration: .6, ease: 'power3.in' }, n2 + 1.0);
  tl.set('#gEyes', { opacity: 1 }, n2 + 1.6);
  tl.fromTo('#gEyes', { scale: .6, svgOrigin: '540 800' }, { scale: 1, svgOrigin: '540 800', duration: .35, ease: 'back.out(2)' }, n2 + 1.6);
  for (let i = 0; i < 6; i++) { tl.set('#refl', { x: (i % 2 ? -14 : 12), skewX: (i % 2 ? 3 : -4) }, n2 + 1.6 + i * .05); tl.set('#reflR', { opacity: i % 2 ? .9 : 0, x: (i % 2 ? 18 : -10) }, n2 + 1.6 + i * .05); }
  tl.set('#refl', { x: 0, skewX: 0 }, n2 + 1.9); tl.set('#reflR', { opacity: 0 }, n2 + 1.9);
  GM.shake(tl, '#refl', n2 + 1.6, .45, 10); GM.flash(tl, n2 + 1.6, '#flash', .5, .25);

  // --- SHOT 8 sleep (n1 - g1): falls asleep anyway
  GM.cut(tl, n1, '#s-car', SC);
  tl.set(['#lockTag', '#doorhand'], { opacity: 0 }, n1); tl.set('#kidGlow', { opacity: 0 }, n1);
  GM.camTo(tl, '#cam-car', n1, 1000, 890, 1.8);
  GM.camTo(tl, '#cam-car', n1 + .01, 1000, 900, 1.9, g1 - n1 - .02, 'sine.inOut');
  GM.kidFace(tl, 'kd', n1, { eyes: 1, look: [-.3, .2], mouth: 'neutral', worry: .2, lid: .15 });
  GM.kidFace(tl, 'kd', n1 + .4, { eyes: 1, look: [-.3, .4], mouth: 'smile', worry: 0, lid: .6, lidDur: .5 });
  GM.kidFace(tl, 'kd', n1 + 1.0, { eyes: 1, mouth: 'smile', worry: 0, lid: 1, lidDur: .4 });
  tl.to('#kd-head', { rotation: 14, transformOrigin: '50% 90%', duration: .7, ease: 'sine.inOut' }, n1 + .9);
  tl.to('#sleepDim', { opacity: .35, duration: 1.2 }, n1 + .3);
  tl.set('#zzz', { opacity: 1 }, n1 + 1.0);
  ['#z1', '#z2', '#z3'].forEach((z, i) => tl.fromTo(z, { opacity: 0, y: 40 }, { opacity: 1, y: -30, duration: .6, ease: 'power1.out' }, n1 + 1.0 + i * .25));

  // --- SHOT 9 ghost line (g1 - END): wide, the head turns, then snap push into the grin
  GM.cut(tl, g1, '#s-car', SC);
  tl.set('#sleepDim', { opacity: .2 }, g1);
  GM.camTo(tl, '#cam-car', g1, 707, 880, .97);
  tl.to('#gd-face', { x: 10, duration: .9, ease: 'power2.inOut' }, g1 + .1);
  GM.talk(tl, '#gd-mouth', g1, 1.05, 1.4);
  tl.to('#gd-lids', { opacity: 1, duration: .2 }, g1 + .7);
  tl.to('#gd-mouth', { opacity: 0, duration: .05 }, g1 + 1.1);
  tl.fromTo('#gd-grin', { opacity: 0, scale: .3, transformOrigin: '50% 50%' }, { opacity: 1, scale: 1, transformOrigin: '50% 50%', duration: .18, ease: 'back.out(2)' }, g1 + 1.1);
  tl.to('#gd-eyeglow', { opacity: 1, duration: .1 }, g1 + 1.1);
  GM.camTo(tl, '#cam-car', g1 + 1.05, 400, 860, 2.1, .28, 'power4.out');
  GM.flash(tl, g1 + 1.1, '#redflash', 1, .6); GM.shake(tl, '#cam-car svg', g1 + 1.1, .5, 16);
  tl.set('#zzz', { opacity: 0 }, g1 + 1.1);
  GM.kidFace(tl, 'kd', g1 + 1.1, { eyes: 1.4, pupil: .5, mouth: 'o', worry: 1, lid: 0, sweat: 1 }, .08);
  tl.to('#kd-head', { rotation: 0, duration: .15 }, g1 + 1.1);
  tl.to('#cam-car', { scale: '+=0.08', x: '-=32', y: '-=69', duration: END - g1 - 1.35, ease: 'none' }, g1 + 1.35);

  GM.animateUI(tl, EP);
  window.QA_EXEMPT = [[g1 + 1.0, g1 + 1.4]];          // 0.3 s whip-zoom into the ghost: faces cross the frame edge by design
  tl.seek(0);
})();
