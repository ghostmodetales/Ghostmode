// Shot plan + per-frame direction for "Don't Sneeze" (In This Town). Machinery kept from the hat-town template:
// the voice is the clock (W(line, word) from words.json), smootherstep glides between camera keys, every hold
// creeps in, flip-kicks on impacts, one white flash on the sneeze. Cast = our R6 characters (r6.ts).
import * as THREE from "three";
import words from "./words.json";
import { smooth } from "./kit";
import { World, YX } from "./world";
import { Char, Expr } from "./chars";

export const FPS = Number(process.env.REMOTION_FPS ?? 30);   // 24 = the owner-approved fallback when 30 fps does not fit 600 s
const WL = words as { w: string; line: number; s: number; e: number }[];
export const TOTAL = Math.round(WL[WL.length - 1].e * FPS) + 40;
const byLine: { w: string; s: number }[][] = [];
for (const w of WL) (byLine[w.line] ||= []).push(w);
export const W = (l: number, i: number) => Math.round(byLine[l][i].s * FPS);

type V = [number, number, number];
type Key = { f: number; p: V; l: V; fov: number };
type Shot = { a: number; name: string; keys: Key[]; creep?: number; yard?: boolean };
const k = (f: number, p: V, l: V, fov: number): Key => ({ f, p, l, fov });
// aim(look point, yaw in degrees around it (0 = camera on +z), distance, rise above the look point, fov)
const aim = (f: number, l: V, yaw: number, d: number, rise: number, fov: number): Key => {
  const r = (yaw * Math.PI) / 180;
  return k(f, [l[0] + Math.sin(r) * d, l[1] + rise, l[2] + Math.cos(r) * d], l, fov);
};
const HIP: V = [-4.2, 3.2, -5.5];               // the kid's hip joint in bed (sitting and lying pivot)
const FACE: V = [-4.0, 5.6, -5.4];              // her face when sitting up
const HOOK: V = [-3.3, 3.9, -4.6];
const GAP: V = [-2.6, 0.8, -3.0];               // the opening under the bed
const Y = (x: number, y: number, z: number): V => [YX + x, y, z];
export const SHOTS: Shot[] = [
  { a: 0, name: "hook", keys: [aim(0, HOOK, 42, 12.5, 0.4, 50), aim(W(1, 0), HOOK, 40, 10.5, 0.2, 48)] },
  { a: W(1, 0) - 2, name: "closest", keys: [k(0, [1.6, 1.2, 3.6], [-3.2, 1.9, -4.6], 46)], creep: 0.004 },
  { a: W(2, 0) - 2, name: "cole", yard: true, keys: [aim(0, Y(7.2, 5.0, -4.0), 4, 17, 1.0, 46), aim(W(3, 0), Y(7.0, 5.0, -4.0), 6, 14, 0.8, 44)] },
  { a: W(3, 0) - 2, name: "family", yard: true, keys: [aim(0, Y(-2.2, 4.4, -11.2), 24, 12, 0.6, 44)], creep: 0.003 },
  { a: W(3, 7) - 2, name: "waves-back", yard: true, keys: [aim(0, Y(9, 6.6, -4.6), -8, 9.5, -0.4, 40), aim(W(4, 0), Y(9, 6.8, -4.6), -6, 8, -0.3, 40)] },
  { a: W(4, 0) - 2, name: "windows", yard: true, keys: [aim(0, Y(-9.2, 5.6, -15), 6, 15, 0.2, 46)], creep: 0.003 },
  { a: W(4, 4) - 2, name: "padlock", yard: true, keys: [aim(0, Y(-2.4, 3.6, -13.3), -14, 6.0, 0.3, 40)], creep: 0.006 },
  { a: W(5, 0) - 2, name: "mom-door", keys: [aim(0, [12.2, 5.9, 6.2], -58, 12, 0.3, 42)], creep: 0.004 },
  { a: W(5, 5) - 2, name: "mom-checks", keys: [k(0, [-2.6, 0.9, -7.2], [-2.6, 2.2, 1.5], 46)], creep: 0.002 },
  { a: W(6, 0) - 2, name: "allergic", keys: [aim(0, FACE, 62, 5.6, 0.3, 42)], creep: 0.004 },
  { a: W(7, 0) - 2, name: "clock-1159", keys: [aim(0, [-9.75, 3.3, -5.4], 24, 4.6, 0.5, 40)], creep: 0.006 },
  { a: W(7, 4) - 2, name: "pills", keys: [aim(0, FACE, 38, 6.0, 0.1, 40)], creep: 0.004 },
  { a: W(8, 0) - 2, name: "forgot", keys: [aim(0, [-4.5, 2.6, -4.2], 32, 21, 7.5, 50)], creep: 0.002 },
  { a: W(9, 0) - 2, name: "clock-300", keys: [aim(0, [-9.65, 3.2, -5.6], 10, 3.2, 0.1, 36)], creep: 0.008 },
  { a: W(9, 3) - 2, name: "eyes-open", keys: [k(0, [-5.0, 9.4, -3.0], [-6.6, 3.6, -5.5], 40)], creep: 0.004 },
  { a: W(10, 0) - 2, name: "sits-up", keys: [aim(0, FACE, 64, 7.0, 0.6, 44)], creep: 0.003 },
  { a: W(10, 6) - 2, name: "alone", keys: [k(0, [11.5, 8.5, 13.5], [-2.5, 3.2, -4.5], 48)], creep: 0.003 },
  { a: W(11, 0) - 2, name: "breathed", keys: [k(0, [-2.6, 0.75, 3.2], [-2.6, 0.8, -5], 40)], creep: 0.004 },
  { a: W(12, 0) - 2, name: "waiting", keys: [k(0, [-2.6, 0.8, 1.2], [-2.6, 0.75, -5], 38), k(W(13, 0), [-2.6, 0.8, -0.6], [-2.6, 0.75, -5], 36)] },
  { a: W(13, 0) - 2, name: "pinch", keys: [aim(0, [-4.0, 5.75, -5.4], 76, 3.9, 0.2, 40)], creep: 0.005 },
  { a: W(14, 0) - 2, name: "sneeze", keys: [aim(0, FACE, 70, 6.0, -1.6, 44)], creep: 0.002 },
  { a: W(15, 0) - 2, name: "under", keys: [k(0, [-2.6, 0.95, 1.6], [-2.6, 0.75, -3.6], 38)], creep: 0.004 },
  { a: W(16, 0) - 2, name: "kid-sits", keys: [aim(0, [-4.0, 5.0, -5.4], 58, 10, 0.4, 44), aim(W(17, 0), [-4.0, 5.75, -5.4], 72, 4.2, 0.2, 42)] },
  { a: W(17, 0) - 2, name: "door-look", keys: [aim(0, FACE, 72, 5.2, 0.3, 42)], creep: 0.004 },
  { a: W(18, 0) - 2, name: "loop", keys: [aim(0, HOOK, 42, 12.5, 0.4, 50), aim(TOTAL, HOOK, 40, 11, 0.2, 48)] },
];
const KICKS = [W(2, 2), W(14, 1), W(11, 5)];
export const FLASH_AT = W(14, 1) - 1;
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
  for (const kf of KICKS) { const d = f - kf; if (d >= 0 && d < 7) kick += (d % 2 ? -1 : 1) * (1 - d / 7) * 0.18; }
  return { p, l: [l[0] + kick, l[1] + kick * 0.6, l[2]] as V, fov, roll: kick * 0.04 };
};

// ---------------- direction helpers (template + R6 bed/floor poses) ----------------
const faceTo = (c: Char, x: number, z: number) => { c.root.rotation.y = Math.atan2(x - c.root.position.x, z - c.root.position.z); };
const place = (c: Char, v: V, look?: [number, number]) => { c.root.visible = true; c.root.position.set(v[0], v[1], v[2]); if (look) faceTo(c, look[0], look[1]); };
const park = (c: Char) => { c.root.position.set(0, -60, 0); c.root.visible = false; };
const blinkAt = (f: number, seed: number) => ((f + Math.floor(seed * 37)) % 67) < 3;
const rest = (c: Char) => {
  c.root.visible = true; c.root.rotation.set(0, 0, 0, "YXZ");
  c.armL.rotation.set(0, 0, 0); c.armR.rotation.set(0, 0, 0); c.head.rotation.set(0, 0, 0); c.hips.rotation.set(0, 0, 0); c.hips.position.set(0, 0, 0); c.legL.rotation.set(0, 0, 0); c.legR.rotation.set(0, 0, 0);
};
const breathe = (c: Char, f: number, seed: number) => { c.hips.position.y += Math.sin(f * 0.09 + seed) * 0.03; c.head.rotation.z += Math.sin(f * 0.05 + seed) * 0.03; };
const ramp = (f: number, a: number, d: number) => smooth((f - a) / d);
/** in bed, pivot at the hip joint: a = 0 sitting up (legs forward under the blanket), a = -PI/2 lying on her back */
const inBed = (c: Char, a: number) => {
  c.root.position.set(...HIP); c.root.rotation.set(a, Math.PI / 2, 0, "YXZ");
  c.hips.position.y = -2; c.legL.rotation.x = c.legR.rotation.x = -Math.PI / 2 - a;
};
/** prone on the floor, head toward +z, face lifted to look out; z = where its head top ends */
const prone = (c: Char, x: number, zHead: number, lift = 1.35) => {
  const s = c.root.scale.x;
  c.root.position.set(x, 0.55 * s, zHead - 5.1 * s); c.root.rotation.set(Math.PI / 2, 0, 0, "YXZ");
  c.head.rotation.x = -lift; c.armL.rotation.x = c.armR.rotation.x = -2.95; c.armL.rotation.z = 0.12; c.armR.rotation.z = -0.12;
};
/** kneeling, leaning forward to look under something */
const kneel = (c: Char, lean: number) => { c.hips.position.y = -1.5; c.legL.rotation.x = c.legR.rotation.x = Math.PI / 2; c.hips.rotation.x = lean; };
// fear pose: both hands clutch the blanket. R6 arms have no elbow, so a hand-to-nose pose always covers the face (QC 2027-01-01)
const nose = (c: Char, t: number) => { c.armL.rotation.x = c.armR.rotation.x = -0.78 * t; c.armL.rotation.z = 0.12 * t; c.armR.rotation.z = -0.12 * t; c.hips.rotation.x = 0.06 * t; }; // hand to nose

export class Director {
  constructor(public w: World) {}

  update(f: number, cam: THREE.PerspectiveCamera) {
    const w = this.w, c = w.cast, si = shotAt(f), S = SHOTS[si], shot = S.name;
    Object.values(c).forEach(rest);

    // ---- camera
    const ca = camAt(f);
    cam.position.set(...ca.p); cam.fov = ca.fov; cam.up.set(0, 1, 0); cam.lookAt(...ca.l);
    cam.rotateZ(ca.roll); cam.updateProjectionMatrix();

    const SWAP = W(14, 1) + 2;                                  // the sneeze: bodies swap
    const yard = !!S.yard;
    const lampOn = f < W(8, 0) - 2;                             // lamp off from "Tonight, I forgot"
    const checking = shot === "mom-checks";
    w.light(yard ? "yard" : "bed", f, lampOn, checking ? new THREE.Vector3(-2.4, 1.6, 0.2) : undefined);
    w.bed.parent!.visible = !yard; w.yard.visible = yard;
    (w.clock.material as THREE.MeshBasicMaterial).map = f < W(8, 0) ? w.clockT.a : f < W(16, 0) ? w.clockT.b : w.clockT.c;
    w.pills.visible = true;

    // ---- the kid (narrator, blue hoodie) / after the swap: the thing wearing her
    const kid = c.kid;
    let ke: Expr = "neutral", kb = true, kEyes = false;
    if (yard) park(kid);
    else if (f < W(8, 0) - 2) {                                  // evening: sitting up in bed
      inBed(kid, 0); breathe(kid, f, 0.4);
      if (shot === "hook") { nose(kid, 1); ke = f < 24 ? "terrified" : "panic"; kid.head.rotation.y = f < W(0, 8) ? -0.35 : -0.1; kb = false; }
      else if (shot === "closest") { nose(kid, 1); ke = "terrified"; kid.head.rotation.x = 0.35; kb = false; }
      else if (shot === "mom-door") { ke = "smile"; kid.head.rotation.y = 0.5; kid.armL.rotation.x = -0.35; }
      else if (shot === "allergic") { ke = "uneasy"; kid.armR.rotation.x = -1.3; kid.armR.rotation.z = -0.2; kid.head.rotation.x = 0.15; }
      else if (shot === "clock-1159" || shot === "pills") {
        const t = ramp(f, W(7, 5) - 4, 8) * (1 - ramp(f, W(7, 8), 6)); nose(kid, 0); kid.armR.rotation.x = -2.3 * t; kid.armR.rotation.z = -0.35 * t;
        ke = f >= W(7, 9) ? "uneasy" : "neutral"; kb = f < W(7, 9); kid.head.rotation.x = f >= W(7, 9) ? -0.08 : 0;
      }
      else if (shot === "mom-checks") { ke = "smile"; }
    } else if (f < W(10, 0) - 2) {                               // asleep, then the itch
      inBed(kid, -Math.PI / 2); ke = f >= W(9, 3) ? "uneasy" : "blink"; kb = false;
      if (f >= W(9, 5)) { kid.head.rotation.y = Math.sin(f * 0.6) * 0.06; }
    } else if (f < SWAP) {                                       // sits up, alone, the breath, the pinch, the sneeze
      const a = -Math.PI / 2 * (1 - ramp(f, W(10, 0), 14));
      inBed(kid, a); breathe(kid, f, 0.4);
      ke = f < W(10, 6) ? "uneasy" : f < W(11, 5) ? "neutral" : "terrified";
      if (shot === "sits-up") kid.head.rotation.y = Math.sin((f - W(10, 0)) * 0.08) * 0.45;
      if (f >= W(11, 5)) { kid.head.rotation.x = 0.35; kb = false; }
      if (f >= W(13, 0)) { nose(kid, ramp(f, W(13, 1) - 3, 5)); ke = f >= W(13, 4) ? "panic" : "terrified"; kb = false; }
      if (f >= W(14, 0)) {                                       // the wind-up and the sneeze
        const d = f - W(14, 1);
        kid.head.rotation.x = d < -3 ? -0.35 * ramp(f, W(14, 0), 5) : d < 3 ? 0.55 : 0.2;
        kid.hips.rotation.x = d >= -3 && d < 3 ? 0.18 : 0; ke = d < -3 ? "scream" : "blank";
      }
    } else {                                                     // the thing in her body
      const up = shot === "kid-sits" ? ramp(f, W(16, 5), 18) : shot === "under" ? 0 : 1;
      inBed(kid, -Math.PI / 2 * (1 - up));
      ke = shot === "under" || shot === "sneeze" ? "blank" : (f >= W(16, 8) - 2 || shot !== "kid-sits") ? "grin" : "neutral"; kb = false;
      if (shot === "sneeze") inBed(kid, -Math.PI / 2 * ramp(f, SWAP, 9));   // the empty body falls back
      if (shot === "door-look") { kid.head.rotation.y = -0.9 * ramp(f, W(17, 0), 10); }
      if (shot === "loop") {
        kid.head.rotation.y = f < TOTAL - 14 ? -0.9 : -0.9 * (1 - ramp(f, TOTAL - 14, 3)) + 0.06;   // 3-frame snap to the lens
        kid.head.rotation.z = f >= TOTAL - 11 ? 0.16 : 0; kEyes = f >= TOTAL - 11;
      }
      if (shot === "kid-sits") kEyes = f >= W(16, 8);
    }
    kid.setFace(ke, false, kb && blinkAt(f, 0.5));
    for (const e of w.kEyes) e.visible = kEyes;
    // the blanket follows her: flat when she sits, a body-shaped hump when she lies down
    const lying = !yard && kid.root.rotation.x < -0.6;
    w.blanket.scale.y = lying ? 2.4 : 1; w.blanket.position.y = lying ? 3.35 : 3.0;

    // ---- the thing under the bed (the Guest's face set). Before the sneeze: it; after: her, in its body
    const th = c.thing;
    let te: Expr = shot === "hook" || shot === "loop" ? "grin" : shot === "waiting" ? "grin" : "void", tEyes = false;
    const thShots = ["hook", "closest", "breathed", "waiting", "pinch", "sneeze", "under", "loop", "kid-sits"];
    if (yard || !thShots.includes(shot)) park(th);
    else {
      let z = -2.6;
      if (shot === "breathed") z = f < W(11, 5) ? -3.6 : -3.6 + 0.4 * ramp(f, W(11, 5), 20);
      if (shot === "waiting") z = -3.2 + 0.7 * ramp(f, W(12, 0), W(13, 0) - W(12, 0));
      if (shot === "pinch" || shot === "sneeze" || shot === "kid-sits") z = -3.0;
      prone(th, -2.6, z, 1.15); th.root.position.y = 0.32;   // the Under-Thing: flat under the frame, head lifted
      th.under!.curl(shot === "waiting" ? ramp(f, W(12, 0), 20) : shot === "breathed" ? 0.3 : 0.6, f);
      if (shot === "breathed" && f >= W(11, 5)) te = "shock";   // it breathes in
      tEyes = f < SWAP ? (shot !== "breathed" || f >= W(11, 5)) : true;
      if (f >= SWAP) { te = "terrified"; tEyes = shot === "loop"; th.head.rotation.z = Math.sin(f * 0.21) * 0.05; }
      if (shot === "breathed" && f >= W(11, 5)) th.hips.position.y += Math.sin((f - W(11, 5)) * 0.15) * 0.05;   // the slow breath
    }
    th.setFace(te, false, false);
    // ---- the sneeze spray (v10 VFX), from her face toward the camera side
    const sa = f - (W(14, 1) - 1);
    if (!yard && sa >= 0 && sa < 14) { w.sprayAt(new THREE.Vector3(-3.4, 5.45, -5.2), new THREE.Vector3(0.75, -0.08, 0.6).normalize(), sa); } else w.sprayAt(new THREE.Vector3(), new THREE.Vector3(1, 0, 0), -1);
    for (const e of w.eyes) e.visible = tEyes;

    // ---- Mom: locks the door, checks under the bed
    const mom = c.mom;
    if (shot === "mom-door") { place(mom, [12.2, 0, 6.2], [0, 2]); mom.armR.rotation.x = -0.55; mom.armR.rotation.z = 0.2; mom.setFace("smile", false, blinkAt(f, 0.2)); mom.head.rotation.z = 0.08; }
    else if (checking) {
      place(mom, [-2.6, 0, 1.8], [-2.6, -8]); kneel(mom, 0.95 + 0.05 * Math.sin(f * 0.1)); mom.head.rotation.x = -0.55;
      mom.armR.rotation.x = -1.6; mom.setFace("neutral", false, blinkAt(f, 0.2));
    } else park(mom);
    w.door.rotation.y = shot === "mom-door" ? -1.1 + 0.9 * ramp(f, W(5, 2), 10) : 0;

    // ---- the Coles' yard: Mr. Cole sneezes beside the scarecrow, the family waves, it waves back
    const cole = c.cole, sc = c.scare, wife = c.wife, girl = c.girl, boy = c.boy;
    if (yard) {
      place(sc, Y(9, 1.5, -4.6)); sc.armL.rotation.z = -1.5; sc.armR.rotation.z = 1.5; sc.head.rotation.z = 0.32; sc.head.rotation.x = 0.18;
      sc.legL.rotation.z = -0.05; sc.legR.rotation.z = 0.05; sc.setFace("hollow", false, false);
      if (shot === "waves-back") { const t = ramp(f, W(3, 8) - 4, 6); sc.armR.rotation.z = 1.5 - 0.35 * t + Math.sin(f * 0.22) * 0.28 * t; sc.head.rotation.y = -0.2 * t; }
      if (shot === "cole") {
        place(cole, Y(5.0, 0, -2.6), [YX + 7.5, 12]); cole.setFace(f < W(2, 2) - 2 ? "neutral" : "shock", false, blinkAt(f, 0.8));
        const d = f - W(2, 2); cole.head.rotation.x = d < -4 ? -0.15 * ramp(f, W(2, 2) - 10, 6) : d < 4 ? 0.5 : 0.1; cole.hips.rotation.x = d >= -4 && d < 4 ? 0.16 : 0;
        if (d >= 4) { cole.head.rotation.x = 0.32; cole.armL.rotation.z = -0.1; cole.setFace("blank", false, false); }   // the body goes empty
      } else park(cole);
      if (shot === "family" || shot === "waves-back") {
        place(wife, Y(-3.4, 0.5, -11.0), [YX + 9, -4.6]); place(girl, Y(-1.0, 0.5, -10.6), [YX + 9, -4.6]);
        for (const [p, s] of [[wife, 0], [girl, 1.7]] as const) { p.armR.rotation.z = 2.5 + Math.sin(f * 0.25 + s) * 0.35; p.setFace("smile", false, blinkAt(f, s)); }
      } else { park(wife); park(girl); }
      if (shot === "windows") {
        place(boy, Y(-11.55, 2.7, -15.6), [YX - 11.55, 10]); boy.setFace("uneasy", false, blinkAt(f, 0.3)); boy.armL.rotation.x = -0.2;
        place(wife, Y(-6.75, 2.7, -15.6), [YX - 6.75, 10]); wife.setFace("neutral", false, blinkAt(f, 0.9)); wife.head.rotation.x = 0.2;
      } else park(boy);
    } else { [cole, sc, wife, girl, boy].forEach(park); }

    w.root.updateMatrixWorld(true);
  }
}
