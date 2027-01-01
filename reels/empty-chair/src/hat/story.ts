// Shot plan + per-frame direction for "The Empty Chair". Machinery kept from the hat-town template: the voice is the
// clock (W(line, word) from words.json), smootherstep glides between camera keys, every hold creeps in, flip-kicks
// on impacts, one white flash on the reveal. Only the shots and the acting are new.
import * as THREE from "three";
import words from "./words.json";
import { smooth } from "./kit";
import { World, Chair, Mood } from "./world";
import { Char, Expr } from "./chars";

export const FPS = 30;
export const TOTAL = 1290;
const byLine: { w: string; s: number }[][] = [];
for (const w of words as { w: string; line: number; s: number }[]) (byLine[w.line] ||= []).push(w);
export const W = (l: number, i: number) => Math.round(byLine[l][i].s * FPS);

type V = [number, number, number];
type Key = { f: number; p: V; l: V; fov: number };
type Shot = { a: number; name: string; keys: Key[]; creep?: number; room?: number };
const k = (f: number, p: V, l: V, fov: number): Key => ({ f, p, l, fov });
const MX = -60, PX = 60; // the Millers' and the Parks' rooms

// aim(look point, yaw in degrees around it (0 = camera on +z), distance, rise above the look point, fov)
const aim = (f: number, l: V, yaw: number, d: number, rise: number, fov: number): Key => {
  const r = (yaw * Math.PI) / 180;
  return k(f, [l[0] + Math.sin(r) * d, l[1] + rise, l[2] + Math.cos(r) * d], l, fov);
};
const HOOK: V = [5.0, 4.3, -0.1];
const MOMLAP: V = [4.85, 5.5, 0], MOMSIT: V = [5.0, 4.6, 0];
export const SHOTS: Shot[] = [
  { a: 0, name: "hook-chair", keys: [aim(0, HOOK, 84, 11, 3.2, 50), aim(W(1, 0), HOOK, 84, 9.8, 2.8, 48)] },
  { a: W(1, 0) - 2, name: "family-eyes-down", keys: [k(0, [6.5, 5.5, 0.8], [-2.85, 4.5, -1.65], 54)], creep: 0.003 }, // the empty chair's point of view
  { a: W(2, 0) - 2, name: "clock", keys: [aim(0, [-1.2, 6.9, -6.1], 0, 5, 0, 40)], creep: 0.006 },
  { a: W(2, 3) - 2, name: "chair-slides", keys: [aim(0, [6.8, 3.8, 0], -32, 11.5, 0.8, 46)], creep: 0.003 },
  { a: W(3, 0) - 2, name: "millers", room: MX, keys: [aim(0, [MX + 2.6, 3.6, -0.3], 80, 13, 4.5, 50), aim(W(3, 5), [MX + 2.6, 3.8, -0.3], 78, 11, 3.6, 48)] },
  { a: W(3, 5) - 2, name: "parks", room: PX, keys: [aim(0, [PX + 2.4, 3.6, -0.6], 58, 9, 3.0, 44)], creep: 0.004 },
  { a: W(4, 0) - 2, name: "mom-sets-plates", keys: [aim(0, [3.0, 4.0, -1.6], 28, 12, 2.6, 48), aim(W(4, 8), [3.0, 4.2, -1.6], 30, 10.5, 2.2, 46)] },
  { a: W(4, 8) - 2, name: "dad-never", keys: [aim(0, [-5.1, 4.6, 0], 58, 6.5, 0.6, 40)], creep: 0.004 },
  { a: W(5, 0) - 2, name: "power-out", keys: [aim(0, [-1.2, 5.4, -1.2], 14, 12, -0.2, 50)], creep: 0.003 },
  { a: W(6, 0) - 2, name: "mom-in-dark", keys: [aim(0, [5.4, 4.2, -2.0], 62, 13, 4.6, 50), aim(W(6, 9), [5.4, 4.4, -0.8], 66, 11, 3.6, 48)] },
  { a: W(7, 0) - 2, name: "candles", keys: [aim(0, [0, 3.9, 0.1], 12, 5.5, 1.6, 42)], creep: 0.005 },
  { a: W(8, 0) - 2, name: "mom-cold", keys: [aim(0, MOMSIT, -78, 6.2, 0.5, 40)], creep: 0.005 },
  { a: W(9, 0) - 2, name: "dad-get-up", keys: [aim(0, [-5.2, 4.6, 0.5], 122, 7.8, 1.4, 44)], creep: 0.004 },
  { a: W(10, 0) - 2, name: "holding-down", keys: [aim(0, [4.85, 4.7, 0], -60, 8.5, 0.8, 46)], creep: 0.004 },
  { a: W(11, 0) - 2, name: "her-face", keys: [aim(0, MOMLAP, -90, 7.5, 0.3, 40), aim(W(12, 0), MOMLAP, -90, 5.6, 0.3, 40)] },
  { a: W(12, 0) - 2, name: "crying", keys: [aim(0, MOMLAP, -125, 6, 0.2, 42)], creep: 0.004 },
  { a: W(13, 0) - 2, name: "whisper", keys: [aim(0, [4.85, 5.0, 0], -68, 6.5, 2.6, 44)], creep: 0.004 },
  { a: W(14, 0) - 2, name: "chair-low", keys: [aim(0, [5.0, 4.8, 0], 22, 11, -1.0, 46)], creep: 0.003 },
  { a: W(15, 0) - 2, name: "reveal-mine", keys: [aim(0, [4.9, 5.2, 0.8], -84, 10.5, 1.9, 46), aim(W(16, 0), [4.9, 5.2, 0.8], -84, 9.0, 1.6, 44)] },
  { a: W(16, 0) - 2, name: "photo", keys: [aim(0, [16.7, 5.6, -3.2], -90, 5, 0, 40)], creep: 0.006 },
  { a: W(16, 6) - 2, name: "kid-lens", keys: [aim(0, [13.0, 4.7, -2.0], -62, 7.5, 0.5, 44)], creep: 0.004 },
  { a: W(17, 0) - 2, name: "morning-dad", keys: [aim(0, [-5.1, 4.4, 0], 52, 7.8, 1.6, 46)], creep: 0.003 },
  { a: W(18, 0) - 2, name: "two-chairs", keys: [aim(0, HOOK, 84, 11, 3.2, 58), aim(TOTAL, HOOK, 84, 10.2, 2.8, 54)] },
];
const KICKS = [W(3, 4), W(9, 2), W(15, 0)];
export const FLASH_AT = W(15, 0) - 2;
export const shotAt = (f: number) => { let i = 0; while (i + 1 < SHOTS.length && SHOTS[i + 1].a <= f) i++; return i; };

const lerp3 = (a: V, b: V, t: number): V => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
export const camAt = (f: number) => {
  const s = SHOTS[shotAt(f)], K = s.keys.map((q, i) => (i === 0 ? { ...q, f: s.a } : q));
  let p = K[0].p, l = K[0].l, fov = K[0].fov;
  for (let i = 0; i + 1 < K.length; i++) {
    if (f >= K[i].f) {
      const t = smooth((f - K[i].f) / Math.max(1, K[i + 1].f - K[i].f));
      p = lerp3(K[i].p, K[i + 1].p, t); l = lerp3(K[i].l, K[i + 1].l, t); fov = K[i].fov + (K[i + 1].fov - K[i].fov) * t;
    }
  }
  const c = (s.creep ?? 0.0012) * (f - s.a);
  p = lerp3(p, l, Math.min(0.35, c));
  let kick = 0;
  for (const kf of KICKS) { const d = f - kf; if (d >= 0 && d < 7) kick += (d % 2 ? -1 : 1) * (1 - d / 7) * 0.22; }
  return { p, l: [l[0] + kick, l[1] + kick * 0.6, l[2]] as V, fov, roll: kick * 0.04 };
};

// ---------------- direction helpers (template) ----------------
const faceTo = (c: Char, x: number, z: number) => { c.root.rotation.y = Math.atan2(x - c.root.position.x, z - c.root.position.z); };
const place = (c: Char, v: V, look?: [number, number]) => { c.root.position.set(v[0], v[1], v[2]); if (look) faceTo(c, look[0], look[1]); };
const park = (c: Char) => c.root.position.set(0, -60, 0);
const talking = (f: number, wins: [number, number][]) => wins.some(([a, b]) => f >= a && f < b) && ((f >> 2) & 1) === 0;
const blinkAt = (f: number, seed: number) => ((f + Math.floor(seed * 37)) % 67) < 3;
const rest = (c: Char) => { c.armL.rotation.set(0, 0, 0); c.armR.rotation.set(0, 0, 0); c.head.rotation.set(0, 0, 0); c.hips.rotation.set(0, 0, 0); c.hips.position.set(0, 0, 0); c.legL.rotation.set(0, 0, 0); c.legR.rotation.set(0, 0, 0); };
const breathe = (c: Char, f: number, seed: number) => { c.hips.position.y += Math.sin(f * 0.09 + seed) * 0.03; };
const ramp = (f: number, a: number, d: number) => smooth((f - a) / d);

// new: sitting (R6 style, legs straight forward, no knees), chair pull-out, eating, walking
const dirOf = (ch: Chair) => new THREE.Vector3(Math.sin(ch.face), 0, Math.cos(ch.face));
const chairOut = (ch: Chair, d: number, f = 0) => {
  const v = dirOf(ch).multiplyScalar(-d);
  ch.g.position.copy(ch.home).add(v);
  ch.g.rotation.z = 0; ch.g.rotation.x = 0;
  if (d > 0.05 && d < 1.15) ch.g.position.y = Math.abs(Math.sin(f * 1.3)) * 0.04; // judder while it drags
};
const sit = (c: Char, ch: Chair, back = 0.1, up = 0, side = 0) => {
  const d = dirOf(ch), s = new THREE.Vector3(d.z, 0, -d.x);
  c.root.position.copy(ch.g.position).add(ch.g.parent!.position).addScaledVector(d, -back).addScaledVector(s, side); c.root.position.y = up;
  c.root.rotation.y = ch.face;
  c.legL.rotation.x = c.legR.rotation.x = -Math.PI / 2;
};
const eat = (c: Char, f: number, seed: number) => { c.armR.rotation.x = -1.0 + Math.max(0, Math.sin(f * 0.16 + seed)) * -0.35; c.armL.rotation.x = -0.9; c.head.rotation.x = 0.18; };
const walk = (c: Char, f: number, pts: V[], a: number, b: number) => {
  const t = Math.min(1, Math.max(0, (f - a) / (b - a))) * (pts.length - 1), i = Math.min(pts.length - 2, Math.floor(t));
  const p = lerp3(pts[i], pts[i + 1], t - i);
  place(c, p, [pts[i + 1][0], pts[i + 1][2]]);
  if (f < b) { const sw = Math.sin(f * 0.32) * 0.4; c.legL.rotation.x = sw; c.legR.rotation.x = -sw; c.hips.position.y = Math.abs(Math.cos(f * 0.32)) * 0.06; }
};

export class Director {
  constructor(public w: World) {
    w.ours.chairs[3].g.visible = false; w.ours.plates[3].g.visible = false;
    [w.millers, w.parks].forEach((r) => { r.chairs[3].g.visible = false; r.plates[3].g.visible = false; r.candles.forEach((c) => (c.g.visible = false)); });
  }

  update(f: number, cam: THREE.PerspectiveCamera) {
    const w = this.w, c = w.cast, si = shotAt(f), S = SHOTS[si], shot = S.name, O = w.ours;
    Object.values(c).forEach(rest);

    // ---- camera
    const ca = camAt(f);
    cam.position.set(...ca.p); cam.fov = ca.fov; cam.up.set(0, 1, 0); cam.lookAt(...ca.l);
    cam.rotateZ(ca.roll); cam.updateProjectionMatrix();

    // ---- light: evening -> power cut (flicker) -> dark -> candles -> morning
    const OUT = W(5, 5), LIT = W(7, 1), MORN = W(17, 0) - 2;
    let mood: Mood = f < OUT ? "evening" : f < LIT ? "dark" : f < MORN ? "candle" : "morning";
    if (f >= OUT - 7 && f < OUT && [1, 0, 1, 0, 0, 1, 0][f - (OUT - 7)] === 1) mood = "dark";
    w.light(mood, S.room ?? 0, f, Math.sin(f * 0.9) + Math.sin(f * 2.3) * 0.5);
    O.candles.forEach((cd, i) => {
      const on = mood === "candle" && f >= LIT + i * 4;
      cd.flame.visible = on;
      if (on) { const s = f - (LIT + i * 4) < 4 ? [0.3, 1.4, 1.15, 1][f - (LIT + i * 4)] : 1 + Math.sin(f * 0.8 + i) * 0.08; cd.flame.scale.set(s, s * (1.1 + Math.sin(f * 1.7 + i) * 0.1), s); }
    });
    w.shrine.flame.visible = mood === "candle" || mood === "morning"; w.shrine.light.visible = false;

    // ---- chairs: ours creeps out on the rule, drags out at seven, is empty again in the morning (+ Mom's)
    let out2 = 0.25 * ramp(f, 0, 40) + 0.35 * ramp(f, W(0, 8), 10);
    if (f >= W(2, 6) - 2) out2 = 0.6 + 0.9 * ramp(f, W(2, 6) - 2, 14);
    if (f >= W(4, 0) - 2) out2 = 0.9;
    if (f >= W(6, 9) - 4) out2 = 0.25;
    if (f >= MORN) out2 = 1.2;
    chairOut(O.chairs[2], out2, f);
    chairOut(O.chairs[0], f >= W(9, 0) && f < MORN ? 1.6 : 0.2, f);
    chairOut(O.chairs[1], f >= MORN ? 0.8 + 0.5 * ramp(f, TOTAL - 16, 8) : 0.2, f);
    chairOut(w.millers.chairs[2], f >= W(3, 4) - 3 ? 1.4 * ramp(f, W(3, 4) - 3, 10) : 0.15, f);
    chairOut(w.millers.chairs[0], 0.2); chairOut(w.millers.chairs[1], 0.2);
    chairOut(w.parks.chairs[0], 0.2); chairOut(w.parks.chairs[1], 0.2); chairOut(w.parks.chairs[2], 0.9);
    const lick = f >= W(3, 11);
    w.parks.plates[2].food.visible = !lick;
    w.parks.plates[2].g.rotation.y = lick && f < W(3, 11) + 8 ? Math.sin(f * 2.2) * 0.12 : 0;

    // ---- plates: three plates (ours) until the morning, then one
    O.plates[2].g.visible = f < W(4, 6) - 2 || f >= W(4, 6) + 4 ? f < MORN : false;
    O.plates[1].g.visible = f < MORN; O.plates[2].food.visible = true;
    O.plates[0].g.visible = f < MORN || f >= W(17, 3) + 2;

    // ---- Dad
    const dad = c.dad;
    if (f < W(9, 0)) {
      sit(dad, O.chairs[0]); eat(dad, f, 0.4);
      let de: Expr = "neutral";
      if (shot === "family-eyes-down") { dad.head.rotation.x = 0.32; de = "bored"; }
      if (shot === "dad-never") { const g = f >= W(4, 9) && f < W(4, 12); dad.head.rotation.y = g ? -0.45 : 0; de = g ? "worried" : "neutral"; dad.armR.rotation.x = -0.9; }
      if (f >= OUT) { de = "worried"; dad.head.rotation.x = 0; dad.armR.rotation.x = -0.6; }
      dad.setFace(de, false, blinkAt(f, 0.3));
    } else if (f < MORN) {
      const up = ramp(f, W(9, 0) - 2, 5);
      place(dad, [-5.9 + up * 0.5, 0, 0.5], [4.6, 0]);
      dad.armL.rotation.x = dad.armR.rotation.x = -1.35 * up; dad.armL.rotation.z = -0.15; dad.armR.rotation.z = 0.15;
      dad.hips.rotation.x = f >= W(9, 2) && f < W(9, 2) + 8 ? 0.12 : 0.04;
      dad.setFace("scared", talking(f, [[W(9, 0), W(9, 3) + 10]]), false);
    } else {
      sit(dad, O.chairs[0]); dad.head.rotation.x = 0.28;
      dad.armR.rotation.x = f >= W(17, 2) && f < W(17, 5) + 6 ? -1.25 : -0.7; dad.armL.rotation.x = -0.5;
      dad.setFace("sad", false, blinkAt(f, 0.3));
    }
    breathe(dad, f, 1);

    // ---- Mom (alive)
    const mom = c.mom;
    const SIT = W(6, 9), HOLD = W(10, 2);
    let me: Expr = "neutral";
    if (f < W(4, 0) - 2 || (f >= W(4, 8) - 2 && f < W(6, 0) - 2)) {
      sit(mom, O.chairs[1]); eat(mom, f, 2.1);
      if (shot === "family-eyes-down") { mom.head.rotation.x = 0.34; me = "bored"; }
      if (f >= OUT) { me = "nervous"; mom.head.rotation.x = 0; }
    } else if (f < W(4, 8) - 2) {
      place(mom, [2.9, 0, -2.7], [3.6, 0]); // setting the third plate at the empty place
      const hand = f >= W(4, 4) && f < W(4, 7) + 6;
      mom.armR.rotation.x = hand ? -1.4 : -0.3; mom.armL.rotation.x = hand ? -1.3 : -0.2; mom.head.rotation.x = 0.2; me = "neutral";
    } else if (f < SIT) {
      walk(mom, f, [[2.6, 0, -5.0], [7.6, 0, -3.4], [7.6, 0, 0]], W(6, 0) - 2, SIT - 6);
      mom.armL.rotation.x = mom.armR.rotation.x = -1.3; me = "nervous"; // feeling for the chair in the dark
      if (f >= SIT - 6) { const t = ramp(f, SIT - 6, 6); mom.root.position.set(7.6 - t * 2.35, 0, 0); mom.root.rotation.y = -Math.PI / 2; }
    } else if (f < MORN) {
      sit(mom, O.chairs[2], -0.2, f >= HOLD ? 1.0 : 0.0);
      if (f < HOLD) mom.root.position.y = 0;
      me = f < W(8, 2) ? "nervous" : f < W(12, 0) - 2 ? "blank" : "cry";
      if (shot === "dad-get-up" || shot === "holding-down") { me = "scared"; const s = f >= HOLD ? Math.sin(f * 1.9) * 0.05 : 0; mom.hips.rotation.z = s; mom.armL.rotation.x = -1.0 + s * 4; mom.armR.rotation.x = -1.1 - s * 4; }
      if (shot === "her-face") me = "blank";
      if (shot === "crying" || shot === "whisper") { mom.head.rotation.x = shot === "whisper" ? 0.38 : 0.1; mom.armL.rotation.x = mom.armR.rotation.x = -0.55; mom.armL.rotation.z = 0.35; mom.armR.rotation.z = -0.35; }
      if (shot === "chair-low" || shot === "reveal-mine") { me = "cry"; mom.head.rotation.x = 0.3; mom.armL.rotation.x = mom.armR.rotation.x = -0.25; }
      if (shot === "reveal-mine") mom.root.position.add(new THREE.Vector3(0, 0, -0.75));
      if (shot === "photo" || shot === "kid-lens") park(mom);
    } else park(mom);
    const momBlinks = me !== "blank" && me !== "cry";
    mom.setFace(me, talking(f, [[W(13, 0), W(13, 1)], [W(13, 3), W(13, 5) + 10]]), momBlinks && blinkAt(f, 0.7));
    if (mom.root.position.y > -10) breathe(mom, f, 2);

    // ---- Mom (after): pale, same clothes, standing behind the second empty chair
    const mg = c.momG;
    if (f >= W(18, 0) - 2) {
      place(mg, [7.2, 0, 1.0], [16, 1]);
      const snap = f >= TOTAL - 14 ? Math.min(1, (f - (TOTAL - 14)) / 3) : 0;
      mg.head.rotation.z = 0.18 * snap; mg.head.rotation.y = 0.25 * snap;
      mg.setFace(snap > 0 ? "blank" : "sad", false, false);
    } else park(mg);

    // ---- the kid (narrator, blue GhostModeTales hoodie). Always near the empty chair: the clue for the rewatch.
    const kid = c.kid;
    let ke: Expr = "sad", kb = true;
    if (f < W(5, 0) - 2 && S.room === undefined) {
      place(kid, [7.9, 0, -1.2]); faceTo(kid, 16, 1);
      kid.armL.rotation.x = kid.armR.rotation.x = -0.9; // hands on the back of the chair
      if (shot === "chair-slides" || f >= W(2, 6) - 4 && f < W(3, 0)) { place(kid, [O.chairs[2].g.position.x + 1.9, 0, 0], [0, 0]); kid.armL.rotation.x = kid.armR.rotation.x = -1.2; kid.head.rotation.y = 0.5; ke = "neutral"; }
      if (shot === "hook-chair") { place(kid, [7.9, 0, -1.2]); faceTo(kid, 16, 1); kid.armR.rotation.x = -0.35; kid.head.rotation.y = f < W(0, 8) ? 0.55 : 0; ke = f < W(0, 8) ? "sad" : "neutral"; }
      if (shot === "mom-sets-plates") { place(kid, [7.4, 0, -3.6], [2.9, -2.7]); kid.armL.rotation.x = kid.armR.rotation.x = 0; ke = "smile"; }
    } else if (f >= HOLD && f < W(16, 0) - 2 && shot !== "chair-low") {
      sit(kid, O.chairs[2], 0.1);
      kid.armL.rotation.x = kid.armR.rotation.x = -1.35; kid.armL.rotation.z = -0.55; kid.armR.rotation.z = 0.55; // arms around her
      if (shot === "reveal-mine") {
        const t = ramp(f, FLASH_AT, 8);
        kid.hips.rotation.z = -0.34 * t; kid.root.position.z += 0.9 * t; kid.head.rotation.z = -0.15 * t; kid.head.rotation.y = 0.55 * t;
        ke = f >= W(15, 3) ? "cry" : "sad"; kb = false;
      } else ke = "sad";
    } else if (shot === "kid-lens") {
      place(kid, [13.0, 0, -2.0], [6.4, 1.5]);
      kid.head.rotation.y = f < W(16, 7) ? -0.6 * (1 - ramp(f, W(16, 6), 6)) : 0; ke = f >= W(16, 8) ? "blank" : "sad"; kb = false;
    } else if (shot === "two-chairs") {
      place(kid, [8.5, 0, -0.9], [16, 1]); ke = "blank"; kb = false;
    } else park(kid);
    kid.setFace(ke, false, kb && blinkAt(f, 0.5));
    if (kid.root.position.y > -10) breathe(kid, f, 3);

    // ---- neighbours
    const nb = (a: Char, b: Char, r: typeof w.millers, scared: boolean, seed: number) => {
      sit(a, r.chairs[0]); sit(b, r.chairs[1]);
      if (!scared) { eat(a, f, seed); eat(b, f, seed + 1); a.setFace("neutral", false, blinkAt(f, seed)); b.setFace("neutral", false, blinkAt(f, seed + 0.3)); return; }
      for (const p of [a, b]) { faceTo(p, r.chairs[2].g.position.x, r.chairs[2].g.position.z); p.legL.rotation.x = p.legR.rotation.x = -Math.PI / 2; p.armL.rotation.x = p.armR.rotation.x = -0.5; p.hips.rotation.x = -0.08; }
      a.setFace("scared", false, false); b.setFace("shocked", false, false);
    };
    if (shot === "millers") { nb(c.m1, c.m2, w.millers, f >= W(3, 4) - 2, 0.2); } else { park(c.m1); park(c.m2); }
    if (shot === "parks") { nb(c.p1, c.p2, w.parks, f >= W(3, 11) - 1, 0.6); } else { park(c.p1); park(c.p2); }

    // perf: only the room in shot is drawn (the others are 60 units away and never visible in the same frame)
    const rx = S.room ?? 0; O.g.visible = rx === 0; w.millers.g.visible = rx === -60; w.parks.g.visible = rx === 60;
    w.root.updateMatrixWorld(true);
  }
}
