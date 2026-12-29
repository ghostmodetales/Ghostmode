/* Ghostmode studio actors v1 (2026-12-29): full-body characters with a skeleton, IK, planted feet,
   an expression library with staged changes, light-following face shade and audio-driven lip-sync.
   Every joint is an SVG <g> whose transform attribute GSAP tweens as a string ("rotate(a x y)"), which is
   seek-safe and works inside transformed parents. Ground = y 0 in character coords; the root <g id="<p>">
   has NO transform attribute, so GSAP x/y/scale/rotation on it are safe.
   Techniques adapted (re-implemented, not copied) from the MIT cartoon-shorts-kit references: planted feet,
   two-bone IK, face shade opposite the key light, expression transitions (brows first, mouth next, eyes inside a blink). */
(function () {
  const GM = window.GM;
  const R2D = 180 / Math.PI;
  GM.RIG = {};

  /* ---------- two-bone IK. Bone rest direction = straight down (+y). Returns angles in SVG degrees
     (clockwise positive). bend = +1 / -1 chooses the side the middle joint points to (screen x sign). */
  GM.ik2 = function (ox, oy, tx, ty, L1, L2, bend) {
    let dx = tx - ox, dy = ty - oy; let D = Math.hypot(dx, dy); const max = L1 + L2 - .01;
    if (D > max) { dx *= max / D; dy *= max / D; D = max; }
    D = Math.max(D, Math.abs(L1 - L2) + .01);
    const base = Math.atan2(-dx, dy);                       // rotation that points the bone at the target
    const a1 = Math.acos(Math.min(1, Math.max(-1, (L1 * L1 + D * D - L2 * L2) / (2 * L1 * D))));
    const a2 = Math.acos(Math.min(1, Math.max(-1, (L1 * L1 + L2 * L2 - D * D) / (2 * L1 * L2))));
    let best = null;
    for (const s of [1, -1]) {
      const u = base + s * a1, mx = ox - Math.sin(u) * L1;   // middle joint x for this solution
      const sol = { u: u * R2D, l: -s * (Math.PI - a2) * R2D, mx };
      if (!best || (mx - ox) * bend > (best.mx - ox) * bend) best = sol;
    }
    return best;
  };

  /* ====================================================================== THE KID (full body) */
  // proportions (character units, ground y=0): head r 95 at y -455, hips y -200, thigh 100, shin 92, upper arm 84, forearm 78
  const K = { hipY: -200, hipX: 36, L1: 100, L2: 92, shY: -342, shX: 78, U: 84, F: 78, neckY: -362, headY: -455 };
  GM.K = K;
  GM.kidPro = function (p, o) {
    o = o || {};
    const hood = o.hood || ['#3a8bff', '#1747b8'], jeans = o.jeans || ['#3b4a78', '#26304f'];
    const leg = (id, x, bend) => `
      <g id="${p}-th${id}" transform="rotate(0 ${x} ${K.hipY})">
        <path d="M${x - 27},${K.hipY - 8} L${x + 27},${K.hipY - 8} L${x + 22},${K.hipY + K.L1 + 6} L${x - 22},${K.hipY + K.L1 + 6}Z" fill="url(#${p}-jeans)" stroke="#141a30" stroke-width="5" stroke-linejoin="round"/>
        <g id="${p}-sh${id}" transform="rotate(0 ${x} ${K.hipY + K.L1})">
          <path d="M${x - 22},${K.hipY + K.L1 - 4} L${x + 22},${K.hipY + K.L1 - 4} L${x + 19},${-12} L${x - 19},${-12}Z" fill="url(#${p}-jeans)" stroke="#141a30" stroke-width="5" stroke-linejoin="round"/>
          <path d="M${x - 19},${-40} L${x + 19},${-40}" stroke="#1b2340" stroke-width="5" opacity=".5"/>
          <g id="${p}-ft${id}" transform="rotate(0 ${x} -8)">
            <path d="M${x - 26},-22 C${x - 26},-34 ${x + 10},-36 ${x + 22 * bend + (bend > 0 ? 14 : -14)},-20 L${x + (bend > 0 ? 48 : -48)},-6 Q${x + (bend > 0 ? 50 : -50)},6 ${x + (bend > 0 ? 36 : -36)},6 L${x - (bend > 0 ? 30 : -30)},6 Q${x - (bend > 0 ? 34 : -34)},-8 ${x - 26},-22Z" fill="#f4f6ff" stroke="#141a30" stroke-width="5" stroke-linejoin="round"/>
            <path d="M${x - (bend > 0 ? 32 : -32)},2 L${x + (bend > 0 ? 46 : -46)},2" stroke="#ff3d5a" stroke-width="7" stroke-linecap="round"/>
          </g>
        </g>
      </g>`;
    const arm = (id, x) => `
      <g id="${p}-ua${id}" transform="rotate(0 ${x} ${K.shY})">
        <path d="M${x},${K.shY} L${x},${K.shY + K.U}" stroke="#0e2a70" stroke-width="56" stroke-linecap="round"/>
        <path d="M${x},${K.shY} L${x},${K.shY + K.U}" stroke="url(#${p}-sleeve)" stroke-width="46" stroke-linecap="round"/>
        <g id="${p}-fa${id}" transform="rotate(0 ${x} ${K.shY + K.U})">
          <path d="M${x},${K.shY + K.U} L${x},${K.shY + K.U + K.F - 10}" stroke="#0e2a70" stroke-width="50" stroke-linecap="round"/>
          <path d="M${x},${K.shY + K.U} L${x},${K.shY + K.U + K.F - 10}" stroke="url(#${p}-sleeve)" stroke-width="40" stroke-linecap="round"/>
          <path d="M${x - 20},${K.shY + K.U + K.F - 18} L${x + 20},${K.shY + K.U + K.F - 18}" stroke="#2a62d8" stroke-width="10" stroke-linecap="round"/>
          <g id="${p}-hand${id}"><circle cx="${x}" cy="${K.shY + K.U + K.F + 6}" r="24" fill="url(#${p}-skin)" stroke="#2b1a12" stroke-width="4.5"/>
            <path d="M${x + (x < 0 ? 14 : -14)},${K.shY + K.U + K.F - 6} q${x < 0 ? 12 : -12},4 ${x < 0 ? 8 : -8},16" stroke="#c7835e" stroke-width="4" fill="none" stroke-linecap="round"/></g>
        </g>
      </g>`;
    const eye = (id, cx) => `
      <g id="${p}-eye${id}">
        <clipPath id="${p}-eye${id}-clip"><ellipse cx="${cx}" cy="0" rx="24" ry="29"/></clipPath>
        <ellipse cx="${cx}" cy="0" rx="24" ry="29" fill="#fff" stroke="#2b1a12" stroke-width="4.5"/>
        <g clip-path="url(#${p}-eye${id}-clip)">
          <g id="${p}-pup${id}"><circle cx="${cx}" cy="3" r="15" fill="url(#${p}-iris)"/><circle cx="${cx}" cy="3" r="8" fill="#0a0d1c"/><circle cx="${cx - 6}" cy="-4" r="5.5" fill="#fff"/><circle cx="${cx + 5}" cy="9" r="2.5" fill="#fff" opacity=".8"/></g>
          <rect id="${p}-lid${id}" x="${cx - 30}" y="-34" width="60" height="68" fill="url(#${p}-skin)" transform="scale(1 0.001)" transform-origin="${cx} -32"/>
          <ellipse id="${p}-low${id}" cx="${cx}" cy="44" rx="34" ry="22" fill="url(#${p}-skin)"/>
        </g>
        <path d="M${cx - 24},-6 Q${cx},-34 ${cx + 24},-6" stroke="#2b1a12" stroke-width="4.5" fill="none" opacity="0" id="${p}-arc${id}"/>
      </g>`;
    const MY = -398;   // mouth centre y
    const mouths = {
      neutral: `<path d="M-20,${MY} Q0,${MY + 6} 20,${MY - 2}" stroke="#5a1e1e" stroke-width="6" fill="none" stroke-linecap="round"/>`,
      smile: `<path d="M-30,${MY - 6} Q0,${MY + 20} 30,${MY - 6}" stroke="#5a1e1e" stroke-width="6" fill="none" stroke-linecap="round"/>`,
      grin: `<path d="M-38,${MY - 10} Q0,${MY + 40} 38,${MY - 10}Z" fill="#4a1018" stroke="#2b1a12" stroke-width="5" stroke-linejoin="round"/><path d="M-32,${MY - 8} L32,${MY - 8} L28,${MY + 2} L-28,${MY + 2}Z" fill="#fff"/><ellipse cx="0" cy="${MY + 18}" rx="14" ry="7" fill="#ff6f7f"/>`,
      laugh: `<path d="M-44,${MY - 18} Q0,${MY + 62} 44,${MY - 18}Z" fill="#4a1018" stroke="#2b1a12" stroke-width="5" stroke-linejoin="round"/><path d="M-36,${MY - 16} L36,${MY - 16} L32,${MY - 4} L-32,${MY - 4}Z" fill="#fff"/><ellipse cx="0" cy="${MY + 24}" rx="18" ry="10" fill="#ff6f7f"/>`,
      o: `<ellipse cx="0" cy="${MY + 4}" rx="16" ry="21" fill="#4a1018" stroke="#2b1a12" stroke-width="4.5"/><ellipse cx="0" cy="${MY + 15}" rx="9" ry="5" fill="#ff6f7f"/>`,
      shout: `<ellipse cx="0" cy="${MY + 10}" rx="27" ry="34" fill="#4a1018" stroke="#2b1a12" stroke-width="5"/><ellipse cx="0" cy="${MY + 28}" rx="16" ry="9" fill="#ff6f7f"/><path d="M-18,${MY - 18} L18,${MY - 18}" stroke="#fff" stroke-width="7" stroke-linecap="round"/>`,
      scared: `<path d="M-30,${MY + 2} q7.5,-10 15,0 q7.5,10 15,0 q7.5,-10 15,0 q7.5,10 15,0" stroke="#5a1e1e" stroke-width="6" fill="none" stroke-linecap="round"/>`,
      frown: `<path d="M-26,${MY + 10} Q0,${MY - 12} 26,${MY + 10}" stroke="#5a1e1e" stroke-width="6" fill="none" stroke-linecap="round"/>`,
      flat: `<path d="M-24,${MY + 2} L24,${MY + 2}" stroke="#5a1e1e" stroke-width="6" fill="none" stroke-linecap="round"/>`,
      smirk: `<path d="M-22,${MY + 4} Q6,${MY + 8} 28,${MY - 10}" stroke="#5a1e1e" stroke-width="6" fill="none" stroke-linecap="round"/>`,
      a: `<path d="M-22,${MY - 6} Q0,${MY + 26} 22,${MY - 6}Z" fill="#4a1018" stroke="#2b1a12" stroke-width="4.5" stroke-linejoin="round"/><ellipse cx="0" cy="${MY + 10}" rx="9" ry="5" fill="#ff6f7f"/>`,
      e: `<path d="M-26,${MY - 4} Q0,${MY + 12} 26,${MY - 4}Z" fill="#4a1018" stroke="#2b1a12" stroke-width="4.5" stroke-linejoin="round"/><path d="M-20,${MY - 3} L20,${MY - 3}" stroke="#fff" stroke-width="4"/>`,
    };
    GM.RIG[p] = { kind: 'kid', mouths: Object.keys(mouths), mouth: 'neutral' };
    return `
    <g id="${p}">
      <defs>
        <radialGradient id="${p}-skin" cx="38%" cy="32%" r="78%"><stop offset="0" stop-color="#ffe6d2"/><stop offset="1" stop-color="#eeac86"/></radialGradient>
        <radialGradient id="${p}-iris" cx="40%" cy="35%" r="70%"><stop offset="0" stop-color="#6fb0ff"/><stop offset="1" stop-color="#1f56c8"/></radialGradient>
        <linearGradient id="${p}-hair" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b06d36"/><stop offset="1" stop-color="#5a3016"/></linearGradient>
        <linearGradient id="${p}-hood" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${hood[0]}"/><stop offset="1" stop-color="${hood[1]}"/></linearGradient>
        <linearGradient id="${p}-sleeve" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="${hood[0]}"/><stop offset="1" stop-color="${hood[1]}"/></linearGradient>
        <linearGradient id="${p}-jeans" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="${jeans[0]}"/><stop offset="1" stop-color="${jeans[1]}"/></linearGradient>
        <filter id="${p}-blur" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="9"/></filter>
        <clipPath id="${p}-headclip"><circle cx="0" cy="${K.headY}" r="95"/></clipPath>
      </defs>
      <ellipse id="${p}-shadow" cx="0" cy="2" rx="96" ry="17" fill="#000" opacity=".32"/>
      <g id="${p}-sec">
      <g id="${p}-hip" transform="translate(0 0)">
        ${leg('B', K.hipX, 1)}${leg('A', -K.hipX, -1)}
        <g id="${p}-lean" transform="rotate(0 0 ${K.hipY})">
          ${arm('B', K.shX)}
          <g id="${p}-torso">
            <path d="M-92,-196 C-100,-270 -92,-340 -56,-362 L56,-362 C92,-340 100,-270 92,-196 Q0,-180 -92,-196Z" fill="url(#${p}-hood)" stroke="#0e2a70" stroke-width="6" stroke-linejoin="round"/>
            <path d="M-92,-206 Q0,-190 92,-206 L92,-190 Q0,-174 -92,-190Z" fill="#1f56c8" stroke="#0e2a70" stroke-width="4"/>
            <path d="M-50,-262 Q0,-252 50,-262 L46,-222 Q0,-214 -46,-222Z" fill="#2a62d8" stroke="#0e2a70" stroke-width="4"/>
            <path d="M-14,-350 l-6,66 M14,-350 l6,66" stroke="#f4f6ff" stroke-width="6" stroke-linecap="round"/><circle cx="-20" cy="-282" r="7" fill="#f4f6ff"/><circle cx="20" cy="-282" r="7" fill="#f4f6ff"/>
            <path d="M-60,-362 L80,-196" stroke="#2b2b33" stroke-width="16" opacity=".85"/>
            <path id="${p}-tshade" d="M30,-356 C80,-330 92,-260 88,-198 Q60,-192 40,-194 C60,-260 56,-320 30,-356Z" fill="#0e2a70" opacity=".28"/>
          </g>
          <g id="${p}-head" transform="rotate(0 0 ${K.neckY})">
            <path d="M-62,-372 Q0,-330 62,-372 L56,-350 Q0,-318 -56,-350Z" fill="#1747b8" stroke="#0e2a70" stroke-width="5"/>
            <ellipse cx="-95" cy="${K.headY + 6}" rx="16" ry="24" fill="url(#${p}-skin)" stroke="#2b1a12" stroke-width="4.5"/><ellipse cx="95" cy="${K.headY + 6}" rx="16" ry="24" fill="url(#${p}-skin)" stroke="#2b1a12" stroke-width="4.5"/>
            <circle cx="0" cy="${K.headY}" r="95" fill="url(#${p}-skin)" stroke="#2b1a12" stroke-width="5"/>
            <g clip-path="url(#${p}-headclip)"><ellipse id="${p}-fshade" cx="70" cy="${K.headY + 14}" rx="60" ry="112" fill="#c97a58" opacity=".42" filter="url(#${p}-blur)"/></g>
            <rect data-qa="face" data-qa-name="${p}-face" x="-97" y="${K.headY - 100}" width="194" height="196" fill="none"/>
            <g id="${p}-feat">
              <ellipse id="${p}-blushA" cx="-56" cy="${K.headY + 40}" rx="20" ry="11" fill="#ff7f8f" opacity=".45"/><ellipse id="${p}-blushB" cx="56" cy="${K.headY + 40}" rx="20" ry="11" fill="#ff7f8f" opacity=".45"/>
              <g id="${p}-eyes" transform="translate(0 ${K.headY + 2})">${eye('A', -36)}${eye('B', 36)}</g>
              <path id="${p}-browA" d="M-62,${K.headY - 44} Q-38,${K.headY - 56} -14,${K.headY - 46}" stroke="#4a2a14" stroke-width="9" stroke-linecap="round" fill="none"/>
              <path id="${p}-browB" d="M14,${K.headY - 46} Q38,${K.headY - 56} 62,${K.headY - 44}" stroke="#4a2a14" stroke-width="9" stroke-linecap="round" fill="none"/>
              <path d="M-4,${K.headY + 18} q-8,10 4,13" stroke="#b9714f" stroke-width="5" fill="none" stroke-linecap="round"/>
              <g id="${p}-mouths">${Object.entries(mouths).map(([k, v]) => `<g id="${p}-m-${k}" opacity="${k === 'neutral' ? 1 : 0}">${v}</g>`).join('')}</g>
            </g>
            <path id="${p}-hairS" d="M-100,${K.headY - 4} C-108,${K.headY - 92} -40,${K.headY - 128} 14,${K.headY - 118} C78,${K.headY - 110} 112,${K.headY - 62} 100,${K.headY - 6} C86,${K.headY - 40} 64,${K.headY - 62} 34,${K.headY - 64} C14,${K.headY - 44} -26,${K.headY - 46} -46,${K.headY - 62} C-60,${K.headY - 34} -80,${K.headY - 22} -100,${K.headY - 4}Z" fill="url(#${p}-hair)" stroke="#2b1a12" stroke-width="5" stroke-linejoin="round"/>
            <path d="M-58,${K.headY - 94} C-28,${K.headY - 112} 10,${K.headY - 114} 40,${K.headY - 102}" stroke="#e09a5a" stroke-width="9" stroke-linecap="round" fill="none" opacity=".8"/>
            <g id="${p}-tuft" transform="rotate(0 8 ${K.headY - 116})"><path d="M0,${K.headY - 116} l14,-30 l12,32Z" fill="#7a4420" stroke="#2b1a12" stroke-width="4.5" stroke-linejoin="round"/></g>
            <path id="${p}-sweat" opacity="0" d="M92,${K.headY - 60} q14,26 0,34 q-14,-8 0,-34Z" fill="#9fe6ff" stroke="#2b6fa0" stroke-width="3"/>
            <g id="${p}-anger" opacity="0" transform="translate(70 ${K.headY - 80})"><path d="M-14,-4 Q-4,-4 -4,-14 M4,-14 Q4,-4 14,-4 M14,4 Q4,4 4,14 M-4,14 Q-4,4 -14,4" stroke="#ff2d4a" stroke-width="6" fill="none" stroke-linecap="round"/></g>
            <g id="${p}-tears" opacity="0"><path d="M-38,${K.headY + 26} C-44,${K.headY + 60} -36,${K.headY + 90} -44,${K.headY + 120}" stroke="#6fd0ff" stroke-width="12" stroke-linecap="round" fill="none"/><path d="M38,${K.headY + 26} C44,${K.headY + 60} 36,${K.headY + 90} 44,${K.headY + 120}" stroke="#6fd0ff" stroke-width="12" stroke-linecap="round" fill="none"/></g>
          </g>
          ${arm('A', -K.shX)}
        </g>
      </g>
      </g>
    </g>`;
  };

  /* ---------- kid posing. Joint angles go through attr transform strings (seek-safe in nested groups). */
  const rot = (a, x, y) => `rotate(${a.toFixed(2)} ${x} ${y})`;
  function kidJoints(p, P) {          // P: {dy, lean, head, A:{u,l}, B:{u,l}, legs:{A:{u,l,f},B:{...}}}
    const J = [];
    J.push([`#${p}-hip`, `translate(0 ${(P.dy || 0).toFixed(2)})`]);
    J.push([`#${p}-lean`, rot(P.lean || 0, 0, K.hipY)]);
    J.push([`#${p}-head`, rot(P.head || 0, 0, K.neckY)]);
    for (const s of ['A', 'B']) {
      const x = s === 'A' ? -K.shX : K.shX, a = P[s] || { u: 0, l: 0 };
      J.push([`#${p}-ua${s}`, rot(a.u, x, K.shY)]); J.push([`#${p}-fa${s}`, rot(a.l, x, K.shY + K.U)]);
      const hx = s === 'A' ? -K.hipX : K.hipX, g = (P.legs && P.legs[s]) || { u: 0, l: 0, f: 0 };
      J.push([`#${p}-th${s}`, rot(g.u, hx, K.hipY)]); J.push([`#${p}-sh${s}`, rot(g.l, hx, K.hipY + K.L1)]); J.push([`#${p}-ft${s}`, rot(g.f, hx, -8)]);
    }
    return J;
  }
  // arm reach: hand target (character coords, ignoring lean/dy) -> {u,l}
  GM.kidArm = function (side, tx, ty, bend) {
    const x = side === 'A' ? -K.shX : K.shX;
    const s = GM.ik2(x, K.shY, tx, ty - 6, K.U, K.F + 6, bend === undefined ? (side === 'A' ? -1 : 1) : bend);
    return { u: s.u, l: s.l };
  };
  // legs: foot targets (character coords) with hip drop dy -> {u,l,f}; f keeps the sole flat
  GM.kidLeg = function (side, fx, fy, dy, bend) {
    const hx = side === 'A' ? -K.hipX : K.hipX;
    const s = GM.ik2(hx, K.hipY + (dy || 0), fx, fy - 8, K.L1, K.L2, bend === undefined ? 1 : bend);
    return { u: s.u, l: s.l, f: -(s.u + s.l) };
  };
  // named poses (arms by IK targets so hands land where they should)
  GM.KPOSE = {
    stand: () => ({ A: GM.kidArm('A', -96, -176), B: GM.kidArm('B', 96, -176) }),
    relaxed: () => ({ A: GM.kidArm('A', -92, -182), B: GM.kidArm('B', 70, -230), head: 3 }),
    cheer: () => ({ A: GM.kidArm('A', -140, -560), B: GM.kidArm('B', 140, -560), head: -4, dy: -6 }),
    shrug: () => ({ A: GM.kidArm('A', -170, -300, 1), B: GM.kidArm('B', 170, -300, -1), head: 8, lean: 0 }),
    pointR: () => ({ A: GM.kidArm('A', -92, -182), B: GM.kidArm('B', 250, -350), head: -6, lean: 3 }),
    pointL: () => ({ A: GM.kidArm('A', -250, -350), B: GM.kidArm('B', 92, -182), head: 6, lean: -3 }),
    facepalm: () => ({ A: GM.kidArm('A', -92, -182), B: GM.kidArm('B', 20, -440, 1), head: 10, lean: 4 }),
    cower: () => ({ A: GM.kidArm('A', -40, -575, -1), B: GM.kidArm('B', 40, -575, 1), head: 0, dy: 34, lean: 0, crouch: 34 }),
    phone: () => ({ A: GM.kidArm('A', -10, -300, 1), B: GM.kidArm('B', 20, -296, -1), head: 12 }),
    hug: () => ({ A: GM.kidArm('A', 60, -270, 1), B: GM.kidArm('B', 120, -300, 1), head: 8, lean: 5 }),
    handsHips: () => ({ A: GM.kidArm('A', -90, -205, -1), B: GM.kidArm('B', 90, -205, 1), head: -4 }),
    shock: () => ({ A: GM.kidArm('A', -200, -470), B: GM.kidArm('B', 200, -470), head: -6, dy: -4 }),
    think: () => ({ A: GM.kidArm('A', -40, -260, 1), B: GM.kidArm('B', 30, -380, 1), head: 10 }),
    wave: () => ({ A: GM.kidArm('A', -92, -182), B: GM.kidArm('B', 190, -520), head: -5 }),
    reach: (tx, ty) => ({ A: GM.kidArm('A', -92, -182), B: GM.kidArm('B', tx, ty), lean: 4 }),
  };
  // apply a pose (object or name). legs default to standing (feet under hips) with the pose's crouch.
  GM.kidPose = function (tl, p, t, pose, dur, ease) {
    const P = typeof pose === 'string' ? GM.KPOSE[pose]() : Object.assign({}, pose);
    const dy = P.dy || 0;
    if (GM.RIG[p]) GM.RIG[p].last = P;
    if (!P.legs) P.legs = { A: GM.kidLeg('A', -K.hipX - 6, 0, dy, -1), B: GM.kidLeg('B', K.hipX + 6, 0, dy, 1) };
    for (const [sel, tr] of kidJoints(p, P)) {
      if (!dur) tl.set(sel, { attr: { transform: tr } }, t); else tl.to(sel, { attr: { transform: tr }, duration: dur, ease: ease || 'power2.inOut' }, t);
    }
  };
  GM.kidPoseNow = function (p, pose) { GM.now((t) => GM.kidPose(t, p, 0, pose, 0)); };

  /* walk / run with planted feet. The root moves `dist` in x over `dur`; feet are fixed on the ground during stance.
     Samples every frame-ish (step/12) and writes joint keyframes (ease none). Direction from sign of dist. */
  GM.kidWalk = function (tl, p, t0, dur, dist, o) {
    o = o || {}; const run = !!o.run, step = o.step || (run ? .30 : .42), lift = o.lift || (run ? 46 : 26), x0 = o.x0 || 0;
    const dir = Math.sign(dist) || 1, n = Math.max(2, Math.round(dur / (step / 8)));
    const root = o.root || `#${p}`;
    tl.set(root, { x: x0 }, t0); tl.to(root, { x: x0 + dist, duration: dur, ease: 'none' }, t0 + .001);
    const sc = o.scale || 1, v = dist / dur / sc, S = Math.abs(v) * step;   // o.scale: root moves in parent units (e.g. world px of a scaled character)              // stride per step (one foot's travel per stance)
    for (let i = 0; i <= n; i++) {
      const tt = (i / n) * dur, X = v * tt;                      // root displacement
      const ph = (tt / step) % 2;                                // 0..2: A stance 0..1, B stance 1..2
      const footW = (side) => {                                  // world-relative foot x (relative to root start) + lift
        const off = side === 'A' ? 0 : 1, k = Math.floor((tt / step + (side === 'A' ? 0 : 1)) / 2);
        const local = ((tt / step + off) % 2);                   // 0..1 stance, 1..2 swing
        const plant = (k * 2 - off + .5) * S * dir + (side === 'A' ? -K.hipX : K.hipX) * .4;
        if (local < 1) return [plant, 0];
        const s = local - 1, next = plant + 2 * S * dir;
        return [plant + (next - plant) * (.5 - .5 * Math.cos(Math.PI * s)), -lift * Math.sin(Math.PI * s)];
      };
      const bob = -(run ? 14 : 7) * Math.abs(Math.sin(Math.PI * ph)) + (run ? 10 : 4);
      const legs = {};
      for (const s of ['A', 'B']) { const [fx, fy] = footW(s); legs[s] = GM.kidLeg(s, fx - X + (s === 'A' ? -K.hipX : K.hipX) * .6, fy, bob, dir); }
      const sw = Math.sin(Math.PI * ph) * (run ? 70 : 38);
      const P = {
        dy: bob, lean: dir * (run ? 9 : 3), head: -dir * (run ? 4 : 1.5) + Math.sin(Math.PI * ph * 2) * 1.5, legs,
        A: o.arms ? o.arms.A : GM.kidArm('A', -96 + sw * dir * .9, -180 - Math.abs(sw) * .5 - (run ? 30 : 0)),
        B: o.arms ? o.arms.B : GM.kidArm('B', 96 - sw * dir * .9, -180 - Math.abs(sw) * .5 - (run ? 30 : 0)),
      };
      if (o.head !== undefined) P.head = o.head + Math.sin(Math.PI * ph * 2) * 1.5;
      for (const [sel, tr] of kidJoints(p, P)) {
        if (i === 0) tl.set(sel, { attr: { transform: tr } }, t0); else tl.to(sel, { attr: { transform: tr }, duration: dur / n, ease: 'none' }, t0 + (i - 1) / n * dur);
      }
    }
  };

  /* jump: anticipation crouch -> launch -> airborne tuck -> land squash -> settle. h = jump height. */
  GM.kidJump = function (tl, p, t, h, o) {
    o = o || {}; const root = o.root || `#${p}`, dx = o.dx || 0;
    const crouch = { dy: 46, lean: 4, head: 6, A: GM.kidArm('A', -60, -150, -1), B: GM.kidArm('B', 60, -150, 1) };
    const launch = { dy: -10, lean: -2, head: -6, A: GM.kidArm('A', -130, -560), B: GM.kidArm('B', 130, -560) };
    const tuck = { dy: -30, head: -4, A: GM.kidArm('A', -170, -480), B: GM.kidArm('B', 170, -480),
      legs: { A: GM.kidLeg('A', -70, -60, -30, -1), B: GM.kidLeg('B', 70, -60, -30, 1) } };
    GM.kidPose(tl, p, t, crouch, .16, 'power2.out');
    GM.kidPose(tl, p, t + .16, launch, .08, 'power2.in');
    tl.to(root, { y: '-=' + h, x: '+=' + dx / 2, duration: .32, ease: 'power2.out' }, t + .22);
    GM.kidPose(tl, p, t + .28, tuck, .16, 'power1.out');
    tl.to(root, { y: '+=' + h, x: '+=' + dx / 2, duration: .26, ease: 'power2.in' }, t + .54);
    GM.kidPose(tl, p, t + .62, launch, .12, 'power1.in');
    GM.kidPose(tl, p, t + .80, crouch, .06, 'power3.out');
    GM.kidPose(tl, p, t + .92, o.end || 'stand', .3, 'back.out(1.6)');
    const hs = h / (o.scale || 1.15);
    tl.to(`#${p}-shadow`, { y: hs, scale: .55, transformOrigin: '50% 50%', opacity: .14, duration: .32, ease: 'power2.out' }, t + .22);
    tl.to(`#${p}-shadow`, { y: 0, scale: 1, opacity: .32, duration: .26, ease: 'power2.in' }, t + .54);
    return t + .8;   // landing time (sound cue)
  };

  /* ---------- kid faces: expression presets + staged transition (brows -> mouth +2f -> eyes inside a blink) */
  GM.KFACE = {
    neutral: { mouth: 'neutral' },
    happy: { mouth: 'smile', low: .35, browY: -4 },
    joy: { mouth: 'grin', low: .5, browY: -8, arc: 1 },
    laugh: { mouth: 'laugh', arc: 1, browY: -10 },
    shock: { mouth: 'shout', eyes: 1.35, pupil: .55, browY: -16, worry: .4 },
    scared: { mouth: 'scared', eyes: 1.25, pupil: .6, worry: 1, browY: -8, sweat: 1 },
    gasp: { mouth: 'o', eyes: 1.3, pupil: .55, browY: -14 },
    angry: { mouth: 'frown', lid: .35, angry: 1, browY: 6, anger: 1 },
    sad: { mouth: 'frown', worry: 1, lid: .25, look: [0, .6] },
    cry: { mouth: 'frown', worry: 1, lid: .4, tears: 1 },
    smug: { mouth: 'smirk', lid: .45, browY: -2, smug: 1 },
    deadpan: { mouth: 'flat', lid: .55 },
    suspicious: { mouth: 'flat', lid: .5, angry: .5, look: [.8, 0] },
    nervous: { mouth: 'smile', worry: .9, sweat: 1, lid: .15 },
    love: { mouth: 'smile', arc: 1, blush: 1 },
    think: { mouth: 'neutral', look: [.6, -.8], browY: -6, worry: -.3 },
  };
  GM.kidFace2 = function (tl, p, t, name, o) {
    o = o || {}; const f = Object.assign({}, typeof name === 'string' ? GM.KFACE[name] : name, o);
    const quick = o.quick;   // 1-frame change on a word (no blink)
    const tb = t, tm = t + (quick ? 0 : .067), te = t + (quick ? 0 : .05);
    // brows
    const w = f.worry || 0, ang = f.angry || 0, by = f.browY || 0;
    tl.to(`#${p}-browA`, { rotation: 16 * w - 18 * ang + (f.smug ? -8 : 0), y: by, transformOrigin: '100% 50%', duration: .1 }, tb);
    tl.to(`#${p}-browB`, { rotation: -16 * w + 18 * ang + (f.smug ? 12 : 0), y: by + (f.smug ? -6 : 0), transformOrigin: '0% 50%', duration: .1 }, tb);
    // mouth (1 frame)
    GM.RIG[p].mouths.forEach((m) => tl.set(`#${p}-m-${m}`, { opacity: m === (f.mouth || 'neutral') ? 1 : 0 }, tm));
    // eyes: change hidden inside a 4-frame blink unless quick
    const lidA = [`#${p}-lidA`, `#${p}-lidB`];
    if (!quick) { tl.to(lidA, { attr: { transform: 'scale(1 1)' }, duration: .05 }, te - .05); }
    tl.set([`#${p}-eyeA`, `#${p}-eyeB`], { scale: f.eyes || 1, transformOrigin: '50% 50%' }, te + (quick ? 0 : .02));
    tl.set([`#${p}-pupA`, `#${p}-pupB`], { x: (f.look || [0, 0])[0] * 9, y: (f.look || [0, 0])[1] * 9, scale: f.pupil || 1, transformOrigin: '50% 50%' }, te + .02);
    tl.set([`#${p}-lowA`, `#${p}-lowB`], { y: -(f.low || 0) * 30 }, te + .02);
    tl.set([`#${p}-arcA`, `#${p}-arcB`], { opacity: f.arc ? 1 : 0 }, te + .02);
    tl.set([`#${p}-eyeA ellipse`, `#${p}-eyeB ellipse`, `#${p}-pupA`, `#${p}-pupB`], { opacity: f.arc ? 0 : 1 }, te + .02);
    tl.to(lidA, { attr: { transform: `scale(1 ${Math.max(.001, f.lid || 0)})` }, duration: quick ? .01 : .07 }, te + .03);
    // extras
    tl.to(`#${p}-sweat`, { opacity: f.sweat ? 1 : 0, duration: .12 }, tm);
    tl.to(`#${p}-anger`, { opacity: f.anger ? 1 : 0, duration: .1 }, tm - .1 > 0 ? tm - .1 : tm);
    tl.to(`#${p}-tears`, { opacity: f.tears ? 1 : 0, duration: .15 }, tm);
    tl.to([`#${p}-blushA`, `#${p}-blushB`], { opacity: f.blush ? .95 : .45, scale: f.blush ? 1.35 : 1, transformOrigin: '50% 50%', duration: .15 }, tm);
    if (f.mouth) GM.RIG[p].mouth = f.mouth;
    (GM.RIG[p].faces = GM.RIG[p].faces || []).push([t, f.lid || 0]);
    if (!quick) tl.to(`#${p}-head`, { y: -3, duration: .1, yoyo: true, repeat: 1, ease: 'sine.out' }, tb);   // small head bob
  };
  // blinks are only REQUESTED here; GM.applyBlinks(tl) places them after all faces are known, skipping any blink within
  // 0.3 s of a face change and reopening to that face's own lid level (a yoyo blink overlapping a face change froze eyes shut).
  GM.kidBlink2 = function (tl, p, t) { (GM.RIG[p].blinks = GM.RIG[p].blinks || []).push(t); };
  GM.applyBlinks = function (tl) {
    for (const p in GM.RIG) {
      const R = GM.RIG[p], F = (R.faces || []).slice().sort((a, b) => a[0] - b[0]);
      const lids = R.kind === 'kid' ? [`#${p}-lidA`, `#${p}-lidB`] : [`#${p}-blinkL`, `#${p}-blinkR`];
      for (const t of R.blinks || []) {
        if (F.some(([ft]) => Math.abs(ft - t) < .3)) continue;
        let lid = 0; for (const [ft, l] of F) if (ft <= t) lid = l;
        const open = R.kind === 'kid' ? Math.max(.001, lid) : .001;
        tl.to(lids, { attr: { transform: 'scale(1 1)' }, duration: .05, ease: 'none' }, t);
        tl.to(lids, { attr: { transform: `scale(1 ${open})` }, duration: .06, ease: 'none' }, t + .06);
      }
      R.blinks = [];
    }
  };
  // looking around: features slide <= 0.2 D, head tilts
  GM.kidLook = function (tl, p, t, dx, dur) { tl.to(`#${p}-feat`, { x: dx * 20, duration: dur || .15, ease: 'power2.out' }, t); tl.to(`#${p}-pupA, #${p}-pupB`, { x: dx * 8, duration: dur || .15 }, t); };
  // key light direction (degrees, 0 = from the right, 180 = from the left): moves the face shade crescent opposite
  GM.kidLight = function (p, deg) { const a = deg * Math.PI / 180; gsap.set(`#${p}-fshade`, { attr: { cx: -Math.cos(a) * 78, cy: K.headY + 14 + Math.sin(a) * 30 } }); gsap.set(`#${p}-tshade`, { scaleX: Math.cos(a) >= 0 ? -1 : 1, transformOrigin: '0px -270px' }); };

  /* ====================================================================== THE GHOST (on-model upgrade)
     Same silhouette, colours, eyes, glints and blush as GM.ghost; adds two noodle arms, a waving hem, brows,
     a face library, light shade and a ground shadow. Local coords as GM.ghost (head ~ (0,-120), hem y 150-215). */
  const ghostBody = (ph) => {
    const w = (i) => 215 + 14 * Math.sin(ph + i * 1.3);
    return `M-205,150 C-222,-60 -150,-300 0,-300 C150,-300 222,-60 205,150 ` +
      `Q171,${w(0).toFixed(1)} 137,150 Q103,${w(1).toFixed(1)} 68,150 Q34,${w(2).toFixed(1)} 0,150 Q-34,${w(3).toFixed(1)} -68,150 Q-103,${w(4).toFixed(1)} -137,150 Q-171,${w(5).toFixed(1)} -205,150 Z`;
  };
  GM.ghostBody = ghostBody;
  const armD = (side, hx, hy, cx, cy) => { const sx = side * 150, sy = -10; return `M${sx},${sy} Q${cx},${cy} ${hx},${hy}`; };
  GM.ghostArmD = armD;
  GM.ghostPro = function (p, o) {
    o = o || {};
    const aL = o.armL || [-262, 60], aR = o.armR || [262, 60];
    const gm = {
      dot: `<ellipse cx="0" cy="-48" rx="16" ry="9" fill="#141a36"/>`,
      smile: `<path d="M-40,-62 Q0,-18 40,-62" stroke="#141a36" stroke-width="10" fill="none" stroke-linecap="round"/>`,
      happy: `<path d="M-46,-66 Q0,4 46,-66Z" fill="#141a36" stroke="#141a36" stroke-width="6" stroke-linejoin="round"/><ellipse cx="0" cy="-40" rx="20" ry="10" fill="#ff7a9a"/>`,
      o: `<ellipse cx="0" cy="-44" rx="22" ry="28" fill="#141a36"/><ellipse cx="0" cy="-30" rx="12" ry="7" fill="#ff7a9a"/>`,
      scream: `<ellipse cx="0" cy="-38" rx="36" ry="50" fill="#141a36"/><ellipse cx="0" cy="-12" rx="20" ry="12" fill="#ff7a9a"/>`,
      wobble: `<path d="M-34,-44 Q-17,-58 0,-44 Q17,-30 34,-44" stroke="#141a36" stroke-width="9" fill="none" stroke-linecap="round"/>`,
      frown: `<path d="M-30,-36 Q0,-62 30,-36" stroke="#141a36" stroke-width="9" fill="none" stroke-linecap="round"/>`,
      smirk: `<path d="M-26,-50 Q8,-44 32,-66" stroke="#141a36" stroke-width="9" fill="none" stroke-linecap="round"/>`,
      grin: `<path d="M-118,-70 Q0,40 118,-70 Q0,-10 -118,-70Z" fill="#0b0f24"/><path d="M-96,-58 l14,22 l14,-16 l14,24 l14,-20 l14,24 l14,-22 l14,24 l14,-20 l14,22 l14,-18 l14,18 Q0,-12 -96,-58Z" fill="#f4faff"/>`,
      a: `<ellipse cx="0" cy="-46" rx="18" ry="20" fill="#141a36"/>`,
      e: `<ellipse cx="0" cy="-48" rx="24" ry="11" fill="#141a36"/>`,
    };
    GM.RIG[p] = { kind: 'ghost', mouths: Object.keys(gm), mouth: 'dot' };
    const eyeG = (id, cx, gx) => `<g id="${p}-eye${id}"><g class="norm"><ellipse cx="${cx}" cy="-120" rx="30" ry="42" fill="url(#${p}-eye)"/><g id="${p}-pup${id}"><circle cx="${gx}" cy="-136" r="9" fill="#fff"/><circle cx="${gx + 18}" cy="-104" r="4" fill="#fff" opacity=".7"/></g></g>
      <path class="arc" opacity="0" d="M${cx - 30},-112 Q${cx},-158 ${cx + 30},-112" stroke="#141a36" stroke-width="11" fill="none" stroke-linecap="round"/>
      <path class="star" opacity="0" d="M${cx},-162 l11,27 l29,2 l-22,19 l7,28 l-25,-15 l-25,15 l7,-28 l-22,-19 l29,-2Z" fill="#ffd23f" stroke="#141a36" stroke-width="5"/>
      <path class="heart" opacity="0" d="M${cx},-88 C${cx - 50},-118 ${cx - 30},-168 ${cx},-140 C${cx + 30},-168 ${cx + 50},-118 ${cx},-88Z" fill="#ff3d6e" stroke="#141a36" stroke-width="5"/>
      <path class="shut" opacity="0" d="M${cx - 30},-120 L${cx + 30},-120" stroke="#141a36" stroke-width="10" stroke-linecap="round"/></g>`;
    return `
    <g id="${p}">
      <defs>
        <radialGradient id="${p}-bg" cx="40%" cy="30%" r="80%"><stop offset="0" stop-color="#ffffff"/><stop offset=".55" stop-color="#dcefff"/><stop offset="1" stop-color="#8fb8e6"/></radialGradient>
        <radialGradient id="${p}-eye" cx="50%" cy="40%" r="60%"><stop offset="0" stop-color="#2a3360"/><stop offset="1" stop-color="#0b0f24"/></radialGradient>
        <filter id="${p}-soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="18"/></filter>
        <filter id="${p}-sb" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="14"/></filter>
        <clipPath id="${p}-clip"><path id="${p}-clipP" d="${ghostBody(0)}"/></clipPath>
      </defs>
      <ellipse id="${p}-shadow" cx="0" cy="${o.groundY || 330}" rx="170" ry="26" fill="#000" opacity="${o.shadow === undefined ? .22 : o.shadow}"/>
      <g id="${p}-sec">
      <g id="${p}-float">
        <ellipse cx="0" cy="-40" rx="300" ry="340" fill="#7fd6ff" opacity=".2" filter="url(#${p}-soft)"/>
        <g id="${p}-armLg"><path id="${p}-armL" d="${armD(-1, aL[0], aL[1], -240, 0)}" stroke="#29406a" stroke-width="62" stroke-linecap="round" fill="none"/>
          <path id="${p}-armLi" d="${armD(-1, aL[0], aL[1], -240, 0)}" stroke="#e9f5ff" stroke-width="50" stroke-linecap="round" fill="none"/></g>
        <g id="${p}-armRg"><path id="${p}-armR" d="${armD(1, aR[0], aR[1], 240, 0)}" stroke="#29406a" stroke-width="62" stroke-linecap="round" fill="none"/>
          <path id="${p}-armRi" d="${armD(1, aR[0], aR[1], 240, 0)}" stroke="#e9f5ff" stroke-width="50" stroke-linecap="round" fill="none"/></g>
        <path id="${p}-body" d="${ghostBody(0)}" fill="url(#${p}-bg)" stroke="#29406a" stroke-width="7" stroke-linejoin="round"/>
        <g clip-path="url(#${p}-clip)"><ellipse id="${p}-shade" cx="190" cy="-20" rx="120" ry="320" fill="#6f95c8" opacity=".35" filter="url(#${p}-sb)"/>
          <ellipse id="${p}-tint" cx="0" cy="-40" rx="260" ry="300" fill="#ffffff" opacity="0" style="mix-blend-mode:multiply"/></g>
        <path d="M-120,-230 C-90,-275 -30,-290 20,-284" stroke="#ffffff" stroke-width="16" stroke-linecap="round" fill="none" opacity=".85"/>
        <g id="${p}-face">
          <rect data-qa="face" data-qa-name="${p}-face" x="-115" y="-185" width="230" height="170" fill="none"/>
          <g id="${p}-eyes">${eyeG('L', -62, -72)}${eyeG('R', 62, 52)}</g>
          <g id="${p}-lids" opacity="0"><path d="M-100,-150 L-24,-128 L-24,-170 L-100,-170Z M100,-150 L24,-128 L24,-170 L100,-170Z" fill="#dcefff"/></g>
          <rect id="${p}-blinkL" x="-96" y="-166" width="68" height="92" fill="#e6f3ff" transform="scale(1 0.001)" transform-origin="-62 -166"/>
          <rect id="${p}-blinkR" x="28" y="-166" width="68" height="92" fill="#e6f3ff" transform="scale(1 0.001)" transform-origin="62 -166"/>
          <g id="${p}-brows" opacity="0"><path id="${p}-browL" d="M-100,-186 L-30,-194" stroke="#29406a" stroke-width="12" stroke-linecap="round"/><path id="${p}-browR" d="M100,-186 L30,-194" stroke="#29406a" stroke-width="12" stroke-linecap="round"/></g>
          <ellipse id="${p}-blushL" cx="-110" cy="-62" rx="26" ry="12" fill="#ff8fb1" opacity=".35"/><ellipse id="${p}-blushR" cx="110" cy="-62" rx="26" ry="12" fill="#ff8fb1" opacity=".35"/>
          <g id="${p}-mouths">${Object.entries(gm).map(([k, v]) => `<g id="${p}-m-${k}" opacity="${k === 'dot' ? 1 : 0}">${v}</g>`).join('')}</g>
          <g id="${p}-tears" opacity="0"><path d="M-66,-80 C-74,-30 -62,10 -70,60" stroke="#6fd0ff" stroke-width="20" stroke-linecap="round" fill="none"/><path d="M66,-80 C74,-30 62,10 70,60" stroke="#6fd0ff" stroke-width="20" stroke-linecap="round" fill="none"/></g>
          <path id="${p}-sweat" opacity="0" d="M150,-190 q16,30 0,40 q-16,-10 0,-40Z" fill="#9fe6ff" stroke="#2b6fa0" stroke-width="4"/>
        </g>
      </g>
      </g>
    </g>`;
  };
  // ghost idle life: float bob + hem wave (call once per ghost)
  GM.ghostIdle = function (tl, p, DUR, o) {
    o = o || {}; const per = o.per || 1.1, amp = o.amp === undefined ? 12 : o.amp;
    tl.fromTo(`#${p}-float`, { y: -amp }, { y: amp, duration: per, repeat: Math.floor(DUR / per), yoyo: true, ease: 'sine.inOut' }, 0);
    const n = Math.floor(DUR / .35);
    for (let i = 0; i <= n; i++) tl.to([`#${p}-body`, `#${p}-clipP`], { attr: { d: ghostBody(i * 1.1) }, duration: .35, ease: 'sine.inOut' }, i * .35);
    tl.to(`#${p}-shadow`, { scaleX: .9, transformOrigin: '50% 50%', duration: per, repeat: Math.floor(DUR / per), yoyo: true, ease: 'sine.inOut' }, 0);
  };
  // arm to a hand position (ghost local coords); cpt optional control point
  GM.ghostArm = function (tl, p, side, t, hx, hy, dur, ease, cpt) {
    const s = side === 'L' ? -1 : 1, c = cpt || [s * 230 + (hx - s * 230) * .25, (hy - 10) * .2 - 20];
    const d = armD(s, hx, hy, c[0], c[1]);
    const sel = [`#${p}-arm${side}`, `#${p}-arm${side}i`];
    if (!dur) tl.set(sel, { attr: { d } }, t); else tl.to(sel, { attr: { d }, duration: dur, ease: ease || 'power2.inOut' }, t);
  };
  GM.GFACE = {
    neutral: { eye: 'norm', mouth: 'dot' },
    happy: { eye: 'arc', mouth: 'happy', blush: .9 },
    smile: { eye: 'norm', mouth: 'smile' },
    shock: { eye: 'norm', mouth: 'scream', eyes: 1.25, pupil: .6, brows: 'up' },
    gasp: { eye: 'norm', mouth: 'o', eyes: 1.18, brows: 'up' },
    sad: { eye: 'norm', mouth: 'wobble', brows: 'sad', look: [0, 10] },
    cry: { eye: 'shut', mouth: 'wobble', brows: 'sad', tears: 1 },
    angry: { eye: 'norm', mouth: 'frown', brows: 'angry', lids: 1 },
    smug: { eye: 'norm', mouth: 'smirk', lids: 1 },
    love: { eye: 'heart', mouth: 'happy', blush: 1 },
    sparkle: { eye: 'star', mouth: 'happy', blush: 1 },
    sleepy: { eye: 'shut', mouth: 'dot' },
    spooky: { eye: 'norm', mouth: 'grin', glow: 1 },
    nervous: { eye: 'norm', mouth: 'wobble', brows: 'sad', sweat: 1 },
  };
  GM.ghostFace = function (tl, p, t, name, o) {
    o = o || {}; const f = Object.assign({}, typeof name === 'string' ? GM.GFACE[name] : name, o); const quick = o.quick;
    const bl = [`#${p}-blinkL`, `#${p}-blinkR`];
    const te = t + (quick ? 0 : .05);
    // brows first
    const B = { up: [[-8, -18], [8, -18]], sad: [[-14, -6], [14, -6]], angry: [[16, 10], [-16, 10]] }[f.brows];
    tl.to(`#${p}-brows`, { opacity: B ? 1 : 0, duration: .08 }, t);
    if (B) { tl.to(`#${p}-browL`, { rotation: B[0][0], y: B[0][1], transformOrigin: '50% 50%', duration: .1 }, t); tl.to(`#${p}-browR`, { rotation: B[1][0], y: B[1][1], transformOrigin: '50% 50%', duration: .1 }, t); }
    // mouth on the next frames
    GM.RIG[p].mouths.forEach((m) => tl.set(`#${p}-m-${m}`, { opacity: m === (f.mouth || 'dot') ? 1 : 0 }, t + (quick ? 0 : .067)));
    GM.RIG[p].mouth = f.mouth || 'dot';
    (GM.RIG[p].faces = GM.RIG[p].faces || []).push([t, 0]);
    // eyes inside a blink
    if (!quick) tl.to(bl, { attr: { transform: 'scale(1 1)' }, duration: .05 }, t);
    ['norm', 'arc', 'star', 'heart', 'shut'].forEach((k) => tl.set(`#${p}-eyes .${k}`, { opacity: k === (f.eye || 'norm') ? 1 : 0 }, te + .02));
    tl.set([`#${p}-eyeL`, `#${p}-eyeR`], { scale: f.eyes || 1, transformOrigin: '50% 50%' }, te + .02);
    tl.set([`#${p}-pupL`, `#${p}-pupR`], { x: (f.look || [0, 0])[0], y: (f.look || [0, 0])[1], scale: f.pupil || 1, transformOrigin: '50% 50%' }, te + .02);
    if (!quick) tl.to(bl, { attr: { transform: 'scale(1 0.001)' }, duration: .06 }, te + .03);
    tl.to(`#${p}-lids`, { opacity: f.lids ? 1 : 0, duration: .06 }, te);
    tl.to(`#${p}-tears`, { opacity: f.tears ? 1 : 0, duration: .12 }, t);
    tl.to(`#${p}-sweat`, { opacity: f.sweat ? 1 : 0, duration: .12 }, t);
    tl.to([`#${p}-blushL`, `#${p}-blushR`], { opacity: f.blush || .35, scale: f.blush ? 1.3 : 1, transformOrigin: '50% 50%', duration: .12 }, t);
  };
  GM.ghostBlink = function (tl, p, t) { (GM.RIG[p].blinks = GM.RIG[p].blinks || []).push(t); };
  GM.ghostLight = function (p, deg) { const a = deg * Math.PI / 180; gsap.set(`#${p}-shade`, { attr: { cx: -Math.cos(a) * 200, cy: -20 + Math.sin(a) * 60 } }); };
  // squash & stretch on the float group (ghosts are soft; humans hold poses instead, per the kit's acting rules)
  GM.squash = function (tl, sel, t, sy, sx, d, origin) {
    tl.to(sel, { scaleY: sy, scaleX: sx, transformOrigin: origin || '50% 100%', duration: d || .09, ease: 'power2.out' }, t);
    tl.to(sel, { scaleY: 1, scaleX: 1, transformOrigin: origin || '50% 100%', duration: .45, ease: 'elastic.out(1,.4)' }, t + (d || .09));
  };

  /* ====================================================================== LIP-SYNC (audio-driven)
     window.LIP[key] = per-frame mouth levels 0..3 computed from the voice wav (tools/lipsync.py).
     Mouth map per rig: 0 rest, 1 small, 2 open, 3 wide. Returns to the rest mouth at the end. */
  GM.lipsync = function (tl, p, key, t0, o) {
    o = o || {}; const L = (window.LIP || {})[key]; if (!L) return;
    const kid = GM.RIG[p].kind === 'kid';
    const map = o.map || (kid ? ['neutral', 'e', 'a', 'o'] : ['dot', 'e', 'a', 'o']);
    const rest = o.rest || GM.RIG[p].mouth || map[0];
    let last = null;
    for (let i = 0; i < L.length; i++) {
      const m = L[i] === 0 ? (i > 0 && i < L.length - 1 ? map[0] : rest) : map[L[i]];
      if (m === last) continue; last = m;
      GM.RIG[p].mouths.forEach((k) => tl.set(`#${p}-m-${k}`, { opacity: k === m ? 1 : 0 }, t0 + i / 30));
    }
    GM.RIG[p].mouths.forEach((k) => tl.set(`#${p}-m-${k}`, { opacity: k === rest ? 1 : 0 }, t0 + L.length / 30 + .01));
  };
})();
