// Faceted game hair v10 (owner brief 2027-01-01: match the reference hair, Gneef "Never Be Caught Awake At Night").
// Measured on the reference frames: hair is a chunky low-poly mesh in ONE saturated colour, flat-shaded facets,
// volume ~20-30 % wider than the head, big pointed locks (fringe over the brow line, side flicks, back locks), no
// strand texture. Replaces the strand-textured gamehair export in the reels engine. Deterministic (seeded).
// Head space (R6 export): x +-0.6, y -0.08..1.08, z +-0.6, face on +z.
import * as THREE from "three";

export type HairStyle = "messy" | "bob" | "short" | "long" | "bun" | "spiky" | "curly";
export type HairSpec = { style: HairStyle; color: string; seed?: number; clip?: string; noFringe?: boolean };

const rng = (s: number) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };

/** one pointed lock: a 5-sided pyramid from a base ring (on the cap surface) to a tip */
const lock = (pos: number[], base: THREE.Vector3, tip: THREE.Vector3, w: number, t: number, twist: number) => {
  const dir = new THREE.Vector3().subVectors(tip, base).normalize();
  const side = new THREE.Vector3().crossVectors(dir, new THREE.Vector3(0, 1, 0.001)).normalize();
  if (side.lengthSq() < 0.1) side.set(1, 0, 0);
  const up = new THREE.Vector3().crossVectors(side, dir).normalize();
  side.applyAxisAngle(dir, twist); up.applyAxisAngle(dir, twist);
  const ring: THREE.Vector3[] = [];
  for (let i = 0; i < 5; i++) {
    const a = (i / 5) * Math.PI * 2;
    ring.push(base.clone().addScaledVector(side, Math.cos(a) * w).addScaledVector(up, Math.sin(a) * t));
  }
  // a mid ring gives the lock a fat belly like a modelled hair piece
  const mid = base.clone().lerp(tip, 0.45);
  const mring = ring.map((p) => p.clone().sub(base).multiplyScalar(0.72).add(mid));
  const tri = (a: THREE.Vector3, b: THREE.Vector3, c: THREE.Vector3) => pos.push(a.x, a.y, a.z, b.x, b.y, b.z, c.x, c.y, c.z);
  for (let i = 0; i < 5; i++) {
    const j = (i + 1) % 5;
    tri(ring[i], ring[j], mring[j]); tri(ring[i], mring[j], mring[i]);
    tri(mring[i], mring[j], tip);
    tri(base, ring[j], ring[i]);
  }
};

/** the cap: a low-poly ellipsoid shell over the skull, cut at the hairline (flat-shaded facets) */
const cap = (pos: number[], r: number[], y0: number, cut: (th: number, ph: number) => boolean) => {
  const W = 12, H = 7;
  const P = (i: number, j: number) => {
    const th = (i / W) * Math.PI * 2, ph = (j / H) * Math.PI * 0.62;
    return new THREE.Vector3(Math.sin(ph) * Math.sin(th) * r[0], y0 + Math.cos(ph) * r[1], Math.sin(ph) * Math.cos(th) * r[2]);
  };
  for (let i = 0; i < W; i++) for (let j = 0; j < H; j++) {
    const th = ((i + 0.5) / W) * Math.PI * 2, ph = ((j + 0.5) / H) * Math.PI * 0.62;
    if (cut(th, ph)) continue;
    const a = P(i, j), b = P(i + 1, j), c = P(i + 1, j + 1), d = P(i, j + 1);
    pos.push(a.x, a.y, a.z, d.x, d.y, d.z, c.x, c.y, c.z, a.x, a.y, a.z, c.x, c.y, c.z, b.x, b.y, b.z);
  }
};

const geoCache = new Map<string, THREE.BufferGeometry>();
export const hairGeometry = (h: HairSpec) => {
  const key = `${h.style}|${h.seed ?? 1}|${h.noFringe ? 1 : 0}`;
  if (geoCache.has(key)) return geoCache.get(key)!;
  const R = rng((h.seed ?? 1) * 9973 + 17);
  const pos: number[] = [];
  const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
  // face opening: front (theta ~ 0) below the fringe line stays open
  // cap coverage (QC 2027-01-01: a low cap crossed the cheeks in 3/4 views): crown only at the front/sides,
  // down to the nape at the back. ph is measured from the crown (rad), th = 0 is the face direction.
  const front = (th: number, ph: number) => ph > (Math.cos(th) > 0.3 ? 0.62 : Math.cos(th) > -0.35 ? 1.0 : 1.9);
  cap(pos, [0.72, 0.5, 0.72], 0.66, front);
  const ring = (n: number, y: number, r: number, from: number, to: number, f: (a: number, i: number) => void) => {
    for (let i = 0; i < n; i++) f(from + (to - from) * (n === 1 ? 0.5 : i / (n - 1)), i);
  };
  const S = h.style;
  // fringe (front, over the brow line): 5-7 big locks pointing down/out
  const fr = S === "bun" || S === "long" ? 4 : S === "short" ? 5 : 6;
  if (!h.noFringe) ring(fr, 1.05, 0.7, -0.62, 0.62, (a, i) => {
    const x = Math.sin(a) * 0.62, z = Math.cos(a) * 0.62;
    const len = (S === "short" ? 0.18 : 0.24) + R() * 0.08;   // tips stop at the brow line (eyes stay clear)
    const sweep = S === "messy" || S === "spiky" ? (R() - 0.5) * 0.5 : 0.18 * Math.sign(x);
    lock(pos, V(x * 0.8, 1.05, z * 0.75), V(x * 1.05 + sweep, 1.02 - len, z + 0.14), 0.16 + R() * 0.04, 0.08, R() * 0.6);
  });
  // sides + back: longer locks hanging down, flicking outward at the tips
  const hang = S === "long" ? 1.35 : S === "bob" ? 0.78 : S === "curly" ? 0.7 : S === "bun" ? 0.42 : 0.5;
  ring(S === "short" || S === "spiky" ? 9 : 12, 0.98, 0.72, 1.2, Math.PI * 2 - 1.2, (a, i) => {
    const x = Math.sin(a), z = Math.cos(a);
    const len = hang * (0.85 + R() * 0.3);
    const flick = S === "messy" || S === "bob" ? 0.22 : 0.14;
    lock(pos, V(x * 0.62, 0.98, z * 0.62), V(x * (0.72 + flick), 0.98 - len, z * (0.72 + flick) - 0.05), 0.2 + R() * 0.05, 0.1, R() * 0.5);
  });
  // crown: a few chunky locks over the top (messy/spiky point up, others lie back)
  const crownN = S === "spiky" ? 7 : S === "messy" ? 5 : 3;
  ring(crownN, 1.14, 0.3, 0, Math.PI * 2 * (1 - 1 / crownN), (a) => {
    const x = Math.sin(a) * 0.3, z = Math.cos(a) * 0.3 - 0.05;
    const upr = S === "spiky" ? 0.4 : S === "messy" ? 0.14 : 0.06;
    lock(pos, V(x, 1.12, z), V(x * 1.9 + (R() - 0.5) * 0.2, 1.16 + upr, z * 1.9 - 0.25), 0.2, 0.09, R());
  });
  if (S === "bun") { // bun on the back of the head
    const g = new THREE.IcosahedronGeometry(0.34, 0).toNonIndexed(); g.translate(0, 1.05, -0.72);
    pos.push(...(g.getAttribute("position").array as Float32Array));
  }
  if (S === "curly") for (let i = 0; i < 14; i++) { // clustered puffs
    const a = R() * Math.PI * 2, y = 0.55 + R() * 0.65, r = 0.7;
    const g = new THREE.IcosahedronGeometry(0.2 + R() * 0.08, 0).toNonIndexed(); g.translate(Math.sin(a) * r, y, Math.cos(a) * r * (Math.cos(a) > 0.5 ? 0.3 : 1));
    pos.push(...(g.getAttribute("position").array as Float32Array));
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  geo.computeVertexNormals(); // non-indexed -> per-face normals = faceted look
  geo.computeBoundingSphere();
  geoCache.set(key, geo);
  return geo;
};

const matCache = new Map<string, THREE.Material>();
export const hairMaterial = (c: string) => {
  if (!matCache.has(c)) matCache.set(c, new THREE.MeshLambertMaterial({ color: c, flatShading: true, side: THREE.DoubleSide }));
  return matCache.get(c)!;
};

export const addHair = (head: THREE.Object3D, h: HairSpec) => {
  const m = new THREE.Mesh(hairGeometry(h), hairMaterial(h.color));
  m.castShadow = false; head.add(m);
  if (h.clip) { // hair clip (brand detail of the narrator)
    const clip = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.12, 0.1), new THREE.MeshLambertMaterial({ color: h.clip }));
    clip.position.set(-0.42, 0.98, 0.58); clip.rotation.set(0.35, 0.3, 0.5); head.add(clip);
  }
  return m;
};
