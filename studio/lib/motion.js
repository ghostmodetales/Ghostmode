/* Ghostmode motion + lighting engine v2 (2026-12-29). ADDITIVE layer on top of actors.js / sets.js / premium.js:
   the mascot, the kid and the brand are unchanged; this makes them MOVE and LIGHT better.
   Load after premium.js:  <script src="lib/motion.js"></script>

   1. Traditional-animation principles
      GM.take(tl,p,t,pose,o)      kid pose change with ANTICIPATION (wind-up opposite the move), a fast main move with
                                  OVERSHOOT and a SETTLE (back.out), plus a body squash on the hit. Use for every big gesture.
      GM.gTake(tl,p,t,o)          the same for the ghost's soft body (stretch on the move, squash on the stop).
      GM.antic(tl,sel,t,dx,dy,o)  anticipation + overshoot for any prop/element moved with x/y (throws, slides, pops).
      GM.secKid(p,o) / GM.secGhost(p,o)  register SECONDARY MOTION, baked by GM.bakeMotion:
          kid  : hair tuft drag + follow-through, wrist drag on both hands, whole-body lean into travel,
                 stretch on fast vertical moves and a squash on landing (spring overshoot), contact shadow that
                 shrinks/fades with height.
          ghost: lean into travel, stretch along the motion, arms trailing (overlapping action), hem squash on stops.
      GM.bakeMotion(tl,DUR,o)     call ONCE after all primary animation (before GM.applyBlinks/animateUI). It steps the
                                  paused timeline at 30 fps, reads the real on-screen joint positions (getCTM), runs a
                                  damped spring per channel (deterministic, seek-safe: written as tl.set keyframes) and
                                  resets the springs at every GM.cut and every teleport (> o.jump px/frame).
   2. Lighting / compositing (Klaus-style passes, all SVG filters, full resolution)
      GM.charLightDefs(p,name,o)  filter = source + light wrap (ambient colour bleeding into the edges) + bounce light from
                                  the floor (bottom edges) + rim light on the side away from the key. Put in the world <defs>.
      GM.charLight(tl,t,sel,p,name)  switch a character to that light setup at t (per shot: warm lamp, cyan TV, moon...).
      GM.contact(p,x,y,w)         two-layer contact shadow (dark core + soft falloff) for props/characters on the floor.
      GM.reflect(id,src,axisY,o)  live floor/mirror reflection of a group (<use>, faded with a mask).
   3. Camera
      GM.frame(tl,C,t,type,x,y,o) shot presets: ews, ws, ms, mcu, cu, ecu, low, high, dutch, ots, insert. Every one drifts.
      GM.parallax(sel,depth,o)    multiplane: a foreground (depth > 1) or background (< 1) layer slides against the camera
                                  move, baked by GM.bakeMotion. Screen-space layers (o.screen) and world layers both work.
      GM.SHOTLOG                  every GM.frame call is logged; GM.checkShots() warns when two consecutive shots share a type.
   Techniques: Disney's 12 principles (anticipation, squash & stretch, follow-through/overlapping action, slow in/out, arcs),
   frame-shifted secondary rigs (Willett et al. 2017, "Secondary Motion for Performed 2D Animation"), Klaus lighting passes
   (key / bounce / ambient / occlusion / rim), offset-alpha rim light (2D Rim Light Faker idea), contact-shadow mattes
   (Petrovic et al. 2000). Spring solver written here (same model as the MIT spring libraries sprung / wobble: mass-stiffness-
   damping), no dependency, no network. */
(function () {
  const GM = window.GM;
  const FPS = 30;
  GM.MOTION = { chans: [], para: [] };
  GM.SHOTLOG = [];

  /* ---------------------------------------------------------------- springs */
  // damped spring follower: y'' = k (x - y) - c y'   (critically damped when c = 2 sqrt(k))
  function spring(k, zeta) { return { k, c: 2 * Math.sqrt(k) * (zeta === undefined ? .45 : zeta), y: 0, v: 0, init: false }; }
  function step(s, x, dt) {
    if (!s.init) { s.y = x; s.v = 0; s.init = true; return s.y; }
    const n = 4, h = dt / n;
    for (let i = 0; i < n; i++) { const a = s.k * (x - s.y) - s.c * s.v; s.v += a * h; s.y += s.v * h; }
    return s.y;
  }
  const clamp = (v, a) => Math.max(-a, Math.min(a, v));
  const pt = (el, x, y) => { const m = el.getCTM(); return m ? new DOMPoint(x, y).matrixTransform(m) : { x: 0, y: 0 }; };
  const ang = (el) => { const m = el.getCTM(); return m ? Math.atan2(m.b, m.a) * 180 / Math.PI : 0; };
  const $ = (s) => document.querySelector(s);

  /* ---------------------------------------------------------------- secondary channels */
  // generic channel: read(state) -> input value; out(y) -> [selector, vars] for tl.set
  GM.channel = function (c) { GM.MOTION.chans.push(Object.assign({ k: 140, zeta: .4, eps: .05 }, c)); };

  GM.secKid = function (p, o) {
    o = o || {}; const K = GM.K, g = o.gain || 1;
    const head = () => $(`#${p}-head`), hip = () => $(`#${p}-hip`);
    // hair tuft: drags behind head travel + head turns, springs back with a wobble
    GM.channel({ name: p + '-tuft', k: 120, zeta: .28,
      read: (S) => { const h = pt(head(), 0, K.headY - 116), a = ang(head()); const r = S.vel(p + 'h', h.x, h.y), w = S.dang(p + 'ha', a);
        return clamp(-(r.vx * .022 + w * .16) * g, 38); },
      out: (y) => [`#${p}-tuft`, { attr: { transform: `rotate(${y.toFixed(2)} 8 ${K.headY - 116})` } }] });
    // wrist drag (overlapping action on the hands)
    for (const s of ['A', 'B']) {
      const x = s === 'A' ? -K.shX : K.shX, wy = K.shY + K.U + K.F - 10;
      GM.channel({ name: p + '-wr' + s, k: 160, zeta: .35,
        read: (S) => clamp(-S.dang(p + 'fa' + s, ang($(`#${p}-fa${s}`))) * .07 * g, 28),
        out: (y) => [`#${p}-hand${s}`, { attr: { transform: `rotate(${y.toFixed(2)} ${x} ${wy})` } }] });
    }
    // body: lean into horizontal travel + stretch on fast vertical moves, squash on the stop (spring overshoot)
    const bodyIn = (S) => { const q = pt(hip(), 0, K.hipY); return S.vel(p + 'b', q.x, q.y); };
    GM.channel({ name: p + '-lean', k: 90, zeta: .5,
      read: (S) => clamp(bodyIn(S).vx * .0045 * g, 7),
      out: (y, all) => [`#${p}-sec`, { attr: { transform: secT(y, all[p + '-st'] || 1) } }], pair: p + '-st' });
    GM.channel({ name: p + '-st', k: 210, zeta: .22, base: 1,
      read: (S) => 1 + Math.min(.16, Math.abs(bodyIn(S).vy) * .00009) * g,
      out: null });
    function secT(rot, sy) { const sx = 1 / Math.sqrt(sy); return `rotate(${rot.toFixed(2)} 0 0) translate(0 0) scale(${sx.toFixed(4)} ${sy.toFixed(4)})`; }
  };

  GM.secGhost = function (p, o) {
    o = o || {}; const g = o.gain || 1, oy = o.originY || 300;
    const anchor = () => $(`#${p}-float`);
    GM.channel({ name: p + '-lean', k: 70, zeta: .45,
      read: (S) => { const a = pt(anchor(), 0, -40); return clamp(S.vel(p + 'g', a.x, a.y).vx * .006 * g, 12); },
      out: (y, all) => { const sy = all[p + '-st'] || 1, sx = 1 / Math.sqrt(sy);
        return [`#${p}-sec`, { attr: { transform: `translate(0 ${oy}) rotate(${y.toFixed(2)}) scale(${sx.toFixed(4)} ${sy.toFixed(4)}) translate(0 ${-oy})` } }]; },
      pair: p + '-st' });
    GM.channel({ name: p + '-st', k: 180, zeta: .25, base: 1,
      read: (S) => { const a = pt(anchor(), 0, -40), v = S.vel(p + 'g2', a.x, a.y); return 1 + Math.min(.14, Math.hypot(v.vx, v.vy) * .00007) * g; },
      out: null });
    // arms trail the travel (overlapping action): rotate each arm group about its shoulder
    for (const [s, sx] of [['L', -1], ['R', 1]]) {
      GM.channel({ name: p + '-arm' + s, k: 110, zeta: .3,
        read: (S) => { const a = pt(anchor(), 0, -40); return clamp(-S.vel(p + 'g3' + s, a.x, a.y).vx * .012 * g, 22); },
        out: (y) => [`#${p}-arm${s}g`, { attr: { transform: `rotate(${y.toFixed(2)} ${sx * 200} -20)` } }] });
    }
  };

  /* ---------------------------------------------------------------- multiplane parallax */
  // depth > 1 = nearer than the subject plane (moves more), < 1 = farther (moves less).
  GM.parallax = function (sel, depth, o) { GM.MOTION.para.push(Object.assign({ sel, depth, cam: '#' + (document.querySelector('.cam') || {}).id }, o || {})); };

  /* ---------------------------------------------------------------- the bake */
  GM.bakeMotion = function (tl, DUR, o) {
    o = o || {}; const jump = o.jump || 140, dt = 1 / FPS, N = Math.ceil(DUR * FPS);
    const chans = GM.MOTION.chans, paras = GM.MOTION.para;
    const springs = {}; chans.forEach((c) => { springs[c.name] = spring(c.k, c.zeta); });
    const prev = {}, prevA = {}; const cuts = (GM.cuts || []).slice().sort((a, b) => a - b);
    let reset = true; const frames = [];
    const S = {
      vel(id, x, y) { const q = prev[id]; prev[id] = { x, y }; if (!q || reset) return { vx: 0, vy: 0 };
        const dx = x - q.x, dy = y - q.y; if (Math.hypot(dx, dy) > jump) return { vx: 0, vy: 0 }; return { vx: dx / dt, vy: dy / dt }; },
      dang(id, a) { const q = prevA[id]; prevA[id] = a; if (q === undefined || reset) return 0; let d = a - q; if (d > 180) d -= 360; if (d < -180) d += 360; if (Math.abs(d) > 70) return 0; return d / dt; },
    };
    let ci = 0; const camRef = {};
    for (let f = 0; f <= N; f++) {
      const t = f * dt; tl.seek(t, false);
      reset = false; while (ci < cuts.length && cuts[ci] <= t + 1e-6) { ci++; reset = true; }
      if (f === 0) reset = true;
      const row = { t, v: {}, p: [] };
      for (const c of chans) {
        const x = c.read(S); const s = springs[c.name]; if (reset) s.init = false;
        row.v[c.name] = step(s, x, dt);
      }
      for (const L of paras) {
        const cam = $(L.cam); const z = gsap.getProperty(cam, 'scale') || 1;
        const cx = (540 - gsap.getProperty(cam, 'x')) / z, cy = (810 - gsap.getProperty(cam, 'y')) / z;
        if (reset || !camRef[L.sel]) camRef[L.sel] = { cx, cy };
        const r = camRef[L.sel], k = L.depth - 1;
        row.p.push(L.screen ? [L.sel, -(cx - r.cx) * z * k * (L.gain || 1), -(cy - r.cy) * z * k * (L.gain || 1)]
                            : [L.sel, -(cx - r.cx) * k, -(cy - r.cy) * k]);
      }
      frames.push(row);
    }
    tl.seek(0, false);
    const last = {};
    for (const row of frames) {
      for (const c of chans) {
        if (!c.out) continue; const y = row.v[c.name];
        const key = c.name, pv = last[key];
        const pair = c.pair ? row.v[c.pair] : 0, pp = last[key + ':p'];
        if (pv !== undefined && Math.abs(pv - y) < c.eps && (!c.pair || Math.abs(pp - pair) < .002)) continue;
        last[key] = y; last[key + ':p'] = pair;
        const [sel, vars] = c.out(y, row.v); tl.set(sel, vars, row.t);
      }
      for (const [sel, x, y] of row.p) {
        const k = sel + ':xy', pv = last[k];
        if (pv && Math.abs(pv[0] - x) < .3 && Math.abs(pv[1] - y) < .3) continue;
        last[k] = [x, y]; tl.set(sel, { x, y }, row.t);
      }
    }
    return frames.length;
  };

  /* ---------------------------------------------------------------- anticipation / overshoot */
  // kid: wind-up (opposite the move) -> fast move with overshoot -> settle, plus a body squash on arrival
  GM.take = function (tl, p, t, pose, o) {
    o = o || {}; const P = typeof pose === 'string' ? GM.KPOSE[pose]() : Object.assign({}, pose);
    const L = (GM.RIG[p] && GM.RIG[p].last) || { dy: 0, lean: 0, head: 0 };
    const a = o.antic === undefined ? .1 : o.antic, mv = o.dur || .16, amt = o.amt === undefined ? .3 : o.amt;
    const opp = (k) => (L[k] || 0) - amt * ((P[k] || 0) - (L[k] || 0));
    const wind = { dy: Math.max(L.dy || 0, P.dy || 0) + (o.crouch === undefined ? 16 : o.crouch), lean: opp('lean'), head: opp('head'), legs: P.legs || L.legs };
    for (const s of ['A', 'B']) { const l = L[s] || { u: 0, l: 0 }, q = P[s] || { u: 0, l: 0 };
      wind[s] = { u: l.u - amt * (q.u - l.u), l: l.l - amt * .6 * (q.l - l.l) }; }
    if (a > 0) GM.kidPose(tl, p, t, wind, a, 'power2.inOut');
    GM.kidPose(tl, p, t + a, P, mv, o.ease || 'back.out(2.2)');
    GM.RIG[p].last = P;
    return t + a + mv;   // contact frame (hit sound / face change)
  };
  // ghost: stretch toward the move, squash on the stop, elastic settle (soft body)
  GM.gTake = function (tl, p, t, o) {
    o = o || {}; const sel = `#${p}-float`, up = o.up === undefined ? 1 : o.up;
    tl.to(sel, { scaleY: .86, scaleX: 1.1, transformOrigin: '50% 90%', duration: .08, ease: 'power2.out' }, t);
    tl.to(sel, { scaleY: 1 + .16 * up, scaleX: 1 - .1 * up, duration: .1, ease: 'power2.in' }, t + .08);
    tl.to(sel, { scaleY: 1, scaleX: 1, duration: .5, ease: 'elastic.out(1,.35)' }, t + .18);
    return t + .18;
  };
  // any element: pull back (anticipation) -> shoot past the target (overshoot) -> settle
  GM.antic = function (tl, sel, t, dx, dy, o) {
    o = o || {}; const a = o.antic || .1, d = o.dur || .28, k = o.amt || .12;
    tl.to(sel, { x: `-=${dx * k}`, y: `-=${dy * k}`, duration: a, ease: 'power2.out' }, t);
    tl.to(sel, { x: `+=${dx * (1 + k)}`, y: `+=${dy * (1 + k)}`, duration: d, ease: o.ease || 'back.out(1.8)' }, t + a);
    return t + a + d * .6;
  };

  /* ---------------------------------------------------------------- lighting passes */
  GM.charLightDefs = function (p, name, o) {
    o = o || {}; const side = o.keySide || 1;   // +1 key light on the right -> rim on the left edge
    const rim = o.rim || '#9ff4ff', bounce = o.bounce || '#ffb070', wrap = o.wrap || '#b48cff';
    const ra = o.rimA === undefined ? 1 : o.rimA, ba = o.bounceA === undefined ? .55 : o.bounceA, wa = o.wrapA === undefined ? .35 : o.wrapA;
    return `<filter id="${p}-cl-${name}" x="-12%" y="-12%" width="124%" height="124%" color-interpolation-filters="sRGB">
      <feMorphology in="SourceAlpha" operator="erode" radius="${o.wrapR || 7}" result="er"/>
      <feComposite in="SourceAlpha" in2="er" operator="out" result="ring"/><feGaussianBlur in="ring" stdDeviation="${o.wrapB || 6}" result="ringB"/>
      <feFlood flood-color="${wrap}" flood-opacity="${wa}"/><feComposite in2="ringB" operator="in"/><feComposite in2="SourceAlpha" operator="in" result="wrapL"/>
      <feOffset in="SourceAlpha" dx="0" dy="${-(o.bounceD || 18)}" result="ob"/><feComposite in="SourceAlpha" in2="ob" operator="out" result="bb"/><feGaussianBlur in="bb" stdDeviation="7" result="bbB"/>
      <feFlood flood-color="${bounce}" flood-opacity="${ba}"/><feComposite in2="bbB" operator="in"/><feComposite in2="SourceAlpha" operator="in" result="bnc"/>
      <feOffset in="SourceAlpha" dx="${side * (o.rimD || 10)}" dy="3" result="or"/><feComposite in="SourceAlpha" in2="or" operator="out" result="rb"/>
      <feFlood flood-color="${rim}" flood-opacity="${ra}"/><feComposite in2="rb" operator="in"/><feGaussianBlur stdDeviation="2.2" result="rimL"/>
      <feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="wrapL"/><feMergeNode in="bnc"/><feMergeNode in="rimL"/></feMerge></filter>`;
  };
  GM.charLight = (tl, t, sel, p, name) => tl.set(sel, { attr: { filter: name ? `url(#${p}-cl-${name})` : 'none' } }, t);
  GM.contact = function (p, x, y, w, o) {
    o = o || {}; return `<g id="${p}" transform="translate(${x} ${y})"><ellipse rx="${w * .62}" ry="${w * .13}" fill="#05020c" opacity="${o.soft || .22}" filter="url(#mo-cblur)"/>
      <ellipse rx="${w * .42}" ry="${w * .07}" fill="#05020c" opacity="${o.core || .5}"/></g>`;
  };
  GM.motionDefs = () => `<defs><filter id="mo-cblur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="10"/></filter>
    <filter id="mo-rblur" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="2.5"/></filter>
    <filter id="mo-smearX" x="-40%" y="-10%" width="180%" height="120%"><feGaussianBlur stdDeviation="22 0" result="s"/><feMerge><feMergeNode in="s"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <filter id="mo-smearY" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="0 22" result="s"/><feMerge><feMergeNode in="s"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>`;
  // live reflection: <use> of src mirrored about y = axisY (floor) or about x = axisX (o.axisX), faded by a mask
  GM.reflect = function (id, src, axisY, o) {
    o = o || {}; const op = o.opacity === undefined ? .22 : o.opacity, fade = o.fade || 320, W = o.w || 2400;
    const tr = o.axisX !== undefined ? `translate(${2 * o.axisX} 0) scale(-1 1)` : `translate(0 ${2 * axisY}) scale(1 -1)`;
    const mask = o.axisX !== undefined ? '' : `<mask id="${id}-m" maskUnits="userSpaceOnUse" x="-200" y="${axisY}" width="${W}" height="${fade}"><linearGradient id="${id}-g" x1="0" y1="${axisY}" x2="0" y2="${axisY + fade}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient><rect x="-200" y="${axisY}" width="${W}" height="${fade}" fill="url(#${id}-g)"/></mask>`;
    return `${mask}<g id="${id}" opacity="${op}" ${mask ? `mask="url(#${id}-m)"` : ''} ${o.clip ? `clip-path="url(#${o.clip})"` : ''} filter="url(#mo-rblur)"><use href="${src}" transform="${tr}"/></g>`;
  };

  /* ---------------------------------------------------------------- camera presets */
  // x,y = the subject's FACE in world coords. Each preset frames it, adds a Dutch angle or height cue, and drifts.
  const PRESET = {
    ews: { z: .9, dy: 260, rot: 0, push: .03 }, ws: { z: 1.05, dy: 230, rot: -2, push: .05 }, ms: { z: 1.4, dy: 140, rot: 2, push: .06 },
    mcu: { z: 1.75, dy: 90, rot: -3, push: .07 }, cu: { z: 2.2, dy: 40, rot: 3, push: .08 }, ecu: { z: 2.9, dy: 10, rot: -4, push: .1 },
    low: { z: 1.35, dy: -40, rot: -6, push: .07 }, high: { z: 1.15, dy: 330, rot: 4, push: .05 }, dutch: { z: 1.5, dy: 100, rot: 9, push: .06 },
    ots: { z: 1.6, dy: 110, rot: -2, push: .06 }, insert: { z: 2.6, dy: 0, rot: 2, push: .08 },
  };
  GM.frame = function (tl, C, t, type, x, y, o) {
    o = o || {}; const P = PRESET[type] || PRESET.ms, z = (o.z || P.z), rot = o.rot === undefined ? P.rot : o.rot;
    const cy = y + (o.dy === undefined ? P.dy : o.dy) / z, dur = o.dur || 2;
    GM.camTo(tl, C, t, x + (o.dx || 0), cy, z, 0, 0, rot);
    GM.camTo(tl, C, t + .001, x + (o.dx || 0) + (o.driftX || 0), cy + (o.driftY || 0), z * (1 + (o.push === undefined ? P.push : o.push)), dur, o.ease || 'sine.inOut', rot * (o.rotEnd === undefined ? .7 : o.rotEnd));
    GM.SHOTLOG.push({ t, type });
  };
  GM.checkShots = function () {
    const L = GM.SHOTLOG.slice().sort((a, b) => a.t - b.t), bad = [];
    for (let i = 1; i < L.length; i++) if (L[i].type === L[i - 1].type) bad.push(`${L[i - 1].t.toFixed(2)}/${L[i].t.toFixed(2)} ${L[i].type}`);
    if (bad.length) console.warn('[shots] same type twice in a row:', bad.join(', '));
    return bad;
  };

  /* ---- v3 cartoon timing + VFX (owner brief 12-29 "less formulaic") ---- */
  // smear frame: a directional motion smear (blur along the move + the sharp drawing on top) for fast moves, 2-4 frames
  GM.smear = function (tl, sel, t, dur, axis) {
    tl.set(sel, { attr: { filter: `url(#mo-smear${axis === 'y' ? 'Y' : 'X'})` } }, t);
    tl.set(sel, { attr: { filter: 'none' } }, t + (dur || .1));
  };
  // impact frame: 2 frames of an inverted, high-contrast picture on contact (anime/cartoon impact), then a white pop
  GM.impact = function (tl, C, t, o) {
    o = o || {};
    tl.set(C, { filter: 'invert(1) grayscale(1) contrast(2.6)' }, t);
    tl.set(C, { filter: 'grayscale(1) contrast(3) brightness(1.6)' }, t + 1 / 30);
    tl.set(C, { filter: o.restore || 'none' }, t + 2 / 30);
    if (GM.flash) GM.flash(tl, t + 2 / 30, o.flash || '#flash', o.peak || .45, .25);
  };
  // double take: look away calm -> beat -> snap back with a big take (eyes pop, squash, anticipation)
  GM.doubleTake = function (tl, p, t, o) {
    o = o || {}; const dir = o.dir || 1;
    GM.kidLook(tl, p, t, .7 * dir, .12); GM.kidFace2(tl, p, t, o.calm || 'neutral', { quick: 1 });
    const t2 = t + (o.beat || .4);
    GM.kidLook(tl, p, t2, 0, .05);
    const c = GM.take(tl, p, t2, o.pose || GM.KPOSE.shock(), { antic: .07, amt: .35 });
    GM.kidFace2(tl, p, t2 + .02, o.face || { mouth: 'shout', eyes: 1.6, pupil: .42, browY: -18 }, { quick: 1 });
    return c;
  };
  // ghost double take (eyes pop via the take squash)
  GM.gDoubleTake = function (tl, p, t, o) {
    o = o || {};
    GM.ghostFace(tl, p, t, o.calm || 'smile', { quick: 1 });
    const t2 = t + (o.beat || .4);
    GM.ghostFace(tl, p, t2, o.face || 'shock', { quick: 1 }); GM.gTake(tl, p, t2, { up: 1 });
    return t2;
  };
})();
