// Shot plan + per-frame direction for "Don't Sneeze 2: Closest" (In This Town sequel, v10 baseline). Machinery kept from the hat-town template:
// the voice is the clock (W(line, word) from words.json), smootherstep glides between camera keys, every hold
// creeps in, flip-kicks on impacts, one white flash on the sneeze. Cast = our R6 characters (r6.ts).
import * as THREE from "three";
import words from "./words.json";
import { smooth } from "./kit";
import { World, YX } from "./world";
import { Char, Expr } from "./chars";

export const FPS = Number(process.env.REMOTION_FPS ?? 30);   // 24 = the owner-approved fallback when 30 fps does not fit 600 s
const WL = words as { w: string; line: number; s: number; e: number }[];
export const TOTAL = Math.round(WL[WL.length - 1].e * FPS) + Number(process.env.REMOTION_TAIL ?? 70);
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
const FACE: V = [-4.0, 5.6, -5.4];              // her face when sitting up (she faces +x, toward the chair)
const HOOK: V = [-3.3, 3.9, -4.6];
const UNDER: V = [-2.6, 0.75, -3.6];            // the thing's face in the gap under the bed
const MOMF: V = [2.55, 5.5, -5.0];              // Mom's face, asleep in the chair (she faces -x)
const CHAIRU: V = [3.0, 0.85, -3.5];            // the thing's face under Mom's chair
const FLOOR: V = [-2.5, 0.7, -1.1];             // her face on the floor after the pull
const Y = (x: number, y: number, z: number): V => [YX + x, y, z];
export const SHOTS: Shot[] = [
  { a: 0, name: "hook", keys: [aim(0, [-3.2, 3.0, -4.4], 30, 8.6, 0.2, 54), aim(W(1, 0), [-3.2, 3.0, -4.4], 32, 10.0, 0.2, 52)] },
  { a: W(1, 0) - 2, name: "me", keys: [k(0, [-2.6, 0.95, 1.2], UNDER, 38)], creep: 0.005 },
  { a: W(2, 0) - 2, name: "two-floors", keys: [k(0, [4.0, 6.2, 6.5], [-3.6, 2.2, -4.8], 52), k(W(3, 0), [3.2, 5.6, 5.2], [-3.6, 2.2, -4.8], 50)] },
  { a: W(3, 0) - 2, name: "smiles", keys: [aim(0, [-3.4, 5.3, -4.8], 104, 10.5, 1.0, 44)], creep: 0.003 },
  { a: W(4, 0) - 2, name: "sick", keys: [aim(0, [0.9, 5.35, -3.5], -60, 4.6, 0.1, 40)], creep: 0.004 },
  { a: W(5, 0) - 2, name: "chair-wide", keys: [k(0, [0.5, 8.0, 11.5], [0.8, 3.3, -5.0], 52)], creep: 0.003 },
  { a: W(6, 0) - 2, name: "closest", keys: [aim(0, MOMF, -58, 4.4, 0.2, 40)], creep: 0.006 },
  { a: W(7, 0) - 2, name: "clock-300", keys: [aim(0, [-9.65, 3.2, -5.6], 10, 3.2, 0.1, 36)], creep: 0.008 },
  { a: W(7, 3) - 2, name: "sits-up", keys: [aim(0, FACE, 62, 7.5, 0.6, 44)], creep: 0.003 },
  { a: W(8, 0) - 2, name: "sniff", keys: [aim(0, FACE, 96, 4.4, 0.1, 40)], creep: 0.005 },
  { a: W(9, 0) - 2, name: "cant-scream", keys: [k(0, [-2.6, 0.95, 1.6], UNDER, 38)], creep: 0.004 },
  { a: W(10, 0) - 2, name: "arms", keys: [k(0, [2.2, 1.0, 3.4], [-2.6, 1.7, -3.0], 46)], creep: 0.004 },
  { a: W(11, 0) - 2, name: "pull", keys: [k(0, [7.5, 5.2, 6.5], [-2.2, 2.0, -3.8], 46)], creep: 0.002 },
  { a: W(12, 0) - 2, name: "sneeze", keys: [aim(0, [-2.6, 0.7, -1.9], 70, 3.6, 5.2, 52)], creep: 0.003 },
  { a: W(13, 0) - 2, name: "me-again", keys: [aim(0, [-2.6, 0.7, -1.7], 74, 3.0, 4.2, 48)], creep: 0.005 },
  { a: W(14, 0) - 2, name: "never-woke", keys: [k(0, [-6.5, 4.4, 3.5], [2.6, 3.4, -4.9], 46)], creep: 0.003 },
  { a: W(15, 0) - 2, name: "empty", keys: [k(0, [-2.6, 0.9, -7.1], [-2.6, 2.4, 1.5], 46)], creep: 0.003 },
  { a: W(16, 0) - 2, name: "under-chair", keys: [aim(0, CHAIRU, 8, 8.0, 0.9, 44), aim(W(17, 0), CHAIRU, 6, 6.2, 0.6, 42)] },
  { a: W(17, 0) - 2, name: "voice", keys: [aim(0, CHAIRU, 4, 3.6, 0.15, 38)], creep: 0.006 },
  { a: W(18, 0) - 2, name: "cold", keys: [aim(0, [3.0, 3.0, -4.5], -38, 10.5, 0.5, 46), aim(TOTAL, [3.0, 3.2, -4.6], -36, 8.8, 0.4, 44)] },
];
const KICKS = [W(0, 9), W(11, 6), W(12, 1), W(16, 7)];
export const FLASH_AT = W(12, 1) - 1;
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

    const SWAP = W(12, 1) + 2;                                   // the sneeze: bodies swap back
    const PULL = W(11, 6) - 3;                                   // "pulled": her body is dragged off the bed
    const lampOn = f >= W(3, 0) - 2 && f < W(7, 0) - 2;          // morning/evening lines lit, the night is dark
    w.light("bed", f, lampOn);
    w.bed.parent!.visible = true; w.yard.visible = false;
    (w.clock.material as THREE.MeshBasicMaterial).map = f < SWAP ? w.clockT.b : w.clockT.c;
    w.pills.visible = true;

    // ---- the girl's body: the thing wears it until the sneeze, then she is back inside it
    const kid = c.kid;
    let ke: Expr = "grin", kb = false, kEyes = false;
    const floorPose = (a: number) => { inBed(kid, a); kid.root.position.set(0.1, 0.55, -1.0); };
    if (f < W(3, 0) - 2) {                                       // night, the hook: it sits up grinning / lies still
      if (shot === "two-floors") { inBed(kid, 0); ke = "grin"; kid.head.rotation.y = 0.75; kid.head.rotation.x = 0.12; }
      else {
        inBed(kid, 0); breathe(kid, f, 0.4);
        kid.head.rotation.y = f < 4 ? -0.9 : -0.9 * (1 - ramp(f, 4, 3)) + 0.55;   // 3-frame snap toward the lens on f0
        kid.head.rotation.z = f >= 7 ? 0.16 : 0; kEyes = true;
      }
    } else if (f < W(7, 0) - 2) {                                // daytime act: it plays her
      if (shot === "chair-wide" || shot === "closest") { inBed(kid, -Math.PI / 2); ke = "blink"; }
      else { inBed(kid, 0); breathe(kid, f, 0.4); ke = shot === "sick" ? "uneasy" : "smile"; kb = true; kid.head.rotation.y = shot === "smiles" ? 0.12 : 0.45; }
      if (shot === "smiles" && f >= W(3, 6) - 2) { ke = "grin"; kb = false; }
    } else if (f < PULL) {                                       // 3 A.M.: it sits up and sniffs toward Mom
      const a = -Math.PI / 2 * (1 - ramp(f, W(7, 5) - 4, 12));
      inBed(kid, shot === "clock-300" ? -Math.PI / 2 : a); breathe(kid, f, 0.4); kEyes = f >= W(7, 6);
      if (f >= W(8, 0) - 2) {                                    // the sniffing: small upward jerks, leaning toward the chair
        const ph = (f - W(8, 0)) % 9; kid.head.rotation.x = -0.18 - (ph < 3 ? 0.12 * (ph / 3) : 0.12 * (1 - (ph - 3) / 6)); kid.hips.rotation.x = 0.16;
        kid.head.rotation.y = 0.06; if (f >= W(8, 6) - 2) ke = "shock";
      }
      if (shot === "arms" || shot === "cant-scream") { inBed(kid, 0); kid.hips.rotation.x = 0.16; }
    } else if (f < SWAP) {                                       // dragged off the bed onto the floor in front of it
      const t = ramp(f, PULL, 9);
      inBed(kid, -Math.PI / 2 * t);
      kid.root.position.set(HIP[0] + (0.1 - HIP[0]) * t, HIP[1] + (0.55 - HIP[1]) * t + Math.sin(Math.PI * t) * 0.8, HIP[2] + (-1.0 - HIP[2]) * t);
      ke = t < 0.5 ? "shock" : "grin"; kEyes = true;
      if (f >= W(12, 0) - 2) {                                   // the wind-up and the sneeze, lying on the floor
        floorPose(-Math.PI / 2); const d = f - W(12, 1);
        kid.head.rotation.x = d < -3 ? -0.3 * ramp(f, W(12, 0) - 2, 5) : 0.45; ke = d < -3 ? "scream" : "blank"; kEyes = d < -3;
      }
    } else {                                                     // her again
      if (shot === "sneeze" || shot === "me-again") {
        floorPose(-Math.PI / 2); kid.head.rotation.x = 0.3 * (1 - ramp(f, SWAP, 8)); ke = f < SWAP + 6 ? "blank" : shot === "me-again" ? "cry" : "terrified"; kb = f >= SWAP + 6;
        kid.head.rotation.y = 0;
      } else if (shot === "never-woke") { floorPose(-Math.PI / 2 * (1 - ramp(f, W(14, 0), 12))); ke = "scared"; kid.head.rotation.y = 0.2; kb = true; }
      else if (shot === "empty") { place(kid, [-2.6, 0, 0.3], [-2.6, -9]); kneel(kid, 1.05); kid.head.rotation.x = -1.2; kid.armL.rotation.x = kid.armR.rotation.x = -1.2; ke = f >= W(15, 5) - 2 ? "terrified" : "scared"; kb = false; }
      else park(kid);
    }
    kid.setFace(ke, false, kb && blinkAt(f, 0.5));
    for (const e of w.kEyes) e.visible = kEyes && kid.root.visible;
    const lying = kid.root.visible && kid.root.position.y > 2 && kid.root.rotation.x < -0.6;
    w.blanket.scale.y = lying ? 2.4 : 1; w.blanket.position.y = lying ? 3.35 : 3.0;

    // ---- the Under-Thing: her (trapped face) until the sneeze; then the thing again, and it moves under Mom's chair
    const th = c.thing;
    let te: Expr = "terrified", tEyes = false;
    const bedShots = ["hook", "me", "two-floors", "cant-scream", "arms", "pull", "sneeze", "me-again"];
    const chairShots = ["under-chair", "voice", "cold"];
    if (bedShots.includes(shot) && !(f >= SWAP && shot === "me-again" && f > W(13, 3))) {
      prone(th, -2.6, -2.9, 1.15); th.root.position.y = 0.32;
      th.under!.curl(shot === "arms" || shot === "pull" ? ramp(f, W(10, 2), 14) : 0.5, f);
      th.head.rotation.z = Math.sin(f * 0.21) * 0.05;
      if (shot === "cant-scream") { th.head.rotation.y = Math.sin(f * 0.55) * 0.22; te = "terrified"; }
      if (shot === "arms" || shot === "pull") {                  // the long arm rises out of the gap toward her ankle
        const t = shot === "arms" ? ramp(f, W(10, 2), 12) : 1 - ramp(f, PULL + 4, 8);
        th.armR.rotation.x = -2.95 - 0.75 * t; th.armR.rotation.z = -0.12 + 0.25 * t;
      }
      if (f >= SWAP) { te = f < SWAP + 6 ? "shock" : "grin"; tEyes = f >= SWAP + 6; }
    } else if (chairShots.includes(shot)) {
      prone(th, 3.0, -3.3, 1.2); th.root.position.y = 0.3;
      th.under!.curl(0.4 + 0.2 * Math.sin(f * 0.05), f);
      te = shot === "voice" ? "shock" : "grin"; tEyes = true;      // "shock" = its open breathing mouth: the whisper
      if (shot === "voice") th.head.rotation.z = 0.14 + Math.sin(f * 0.12) * 0.03;
      if (shot === "cold") tEyes = f < TOTAL - 22 || f >= TOTAL - 14;   // a slow blink before the last beat
    } else park(th);
    th.setFace(te, false, false);
    for (const e of w.eyes) e.visible = tEyes && th.root.visible;
    // ---- the sneeze spray, from her face on the floor, up toward the lens side
    const sa = f - (W(12, 1) - 1);
    if (sa >= 0 && sa < 14) w.sprayAt(new THREE.Vector3(-2.5, 1.0, -1.0), new THREE.Vector3(0.1, 0.9, 0.45).normalize(), sa); else w.sprayAt(new THREE.Vector3(), new THREE.Vector3(1, 0, 0), -1);

    // ---- Mom: by the bed in the morning, then asleep in the chair (seated R6: legs forward at the hip)
    const mom = c.mom;
    const seated = () => { place(mom, [3.0, 0, -5.0], [-4, -5.0]); mom.legL.rotation.x = mom.legR.rotation.x = -Math.PI / 2; };
    if (shot === "smiles" || shot === "sick") {
      place(mom, [1.2, 0, -3.4], [-4, -5.4]); mom.setFace(shot === "sick" ? "uneasy" : "smile", false, shot !== "sick" && blinkAt(f, 0.2)); mom.head.rotation.z = 0.08;
      if (shot === "sick") { const t = ramp(f, W(4, 1), 8); mom.armR.rotation.x = -1.45 * t; mom.head.rotation.x = 0.12; }
    } else if (["chair-wide", "closest", "sits-up", "sniff", "pull", "never-woke", "under-chair", "cold"].includes(shot)) {
      seated(); mom.head.rotation.x = 0.42; mom.head.rotation.z = 0.16; mom.armL.rotation.x = mom.armR.rotation.x = -0.75; mom.armL.rotation.z = 0.1; mom.armR.rotation.z = -0.1;
      mom.hips.position.y += Math.sin(f * 0.07) * 0.04; mom.setFace("blink", false, false);
      if (shot === "cold") {                                     // a sniffle on "cold", then the pre-sneeze breath in the last beat
        const d = f - W(18, 4); if (d >= 0 && d < 6) mom.head.rotation.x = 0.42 - 0.12 * Math.sin((d / 6) * Math.PI);
        const e = f - (TOTAL - 16); if (e >= 0) { const t = ramp(f, TOTAL - 16, 10); mom.head.rotation.x = 0.42 - 0.62 * t; mom.hips.rotation.x = -0.08 * t; mom.setFace(t > 0.5 ? "uneasy" : "blink", false, t <= 0.5); }
      }
    } else park(mom);
    w.chair.visible = f >= W(5, 0) - 2;
    w.door.rotation.y = 0;
    for (const k2 of ["cole", "scare", "wife", "girl", "boy"]) park(c[k2]);

    w.root.updateMatrixWorld(true);
  }
}
