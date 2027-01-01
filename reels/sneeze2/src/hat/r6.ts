// R6 cast for the reels engine (owner brief 2027-01-01): our own Ghostmode R6 characters (horror3d/lib/blockrig.py
// body, gamehair.py layered hair, paint.py clothing + classic face decals) exported by horror3d/itt/fast/export_r6.py
// into public/r6/. Replaces the template's square-head block characters; the template's Char API, poses and camera
// stay the same. Soft game lighting (no toon ramp, no ink outline): Lambert + the camera-riding soft key in HatTown.
import * as THREE from "three";
import { staticFile, delayRender, continueRender } from "remotion";
import { gameTexReady } from "./kit";

type Part = { part: string; name: string; mat: string; off: number; count: number; face: boolean };
type Cast = { char: string; stride: number; parts: Part[]; mats: Record<string, { kind: string; color: number[]; tex: string | null }>; body: string; faces: string[]; buf: ArrayBuffer };

const CAST = new Map<string, Cast>();
const TEX = new Map<string, THREE.Texture>();
const loader = new THREE.TextureLoader();
const texP = (f: string) => new Promise<THREE.Texture>((res, rej) => {
  if (TEX.has(f)) return res(TEX.get(f)!);
  loader.load(staticFile("r6/" + f), (t) => {
    t.colorSpace = THREE.SRGBColorSpace; t.flipY = false; t.anisotropy = 8;
    TEX.set(f, t); res(t);
  }, undefined, rej);
});
export const tex = (f: string) => TEX.get(f)!;

/** load every character's mesh + all its textures (bodies, every face decal, hair strands) before frame 0 */
export const MATS = ["planks", "floor", "paint", "brick", "siding", "shingle", "grass", "slabs", "bark", "leaves", "asphalt", "fabric", "woodgrain", "plastic"];
const matP = (cat: string) => new Promise<void>((res, rej) => loader.load(staticFile(`mat/${cat}.png`), (t) => {
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; gameTexReady(t, cat); res();
}, undefined, rej));
export const loadCast = (chars: string[], onDone: () => void) => {
  const h = delayRender("r6 cast");
  Promise.all([...MATS.map(matP), ...chars.map(async (c) => {
    const js = await (await fetch(staticFile(`r6/${c}.json`))).json();
    js.buf = await (await fetch(staticFile(`r6/${c}.bin`))).arrayBuffer();
    CAST.set(c, js);
    const files = [js.body, ...js.faces.map((e: string) => `${c}_face_${e}.png`),
      ...Object.values(js.mats).map((m: any) => m.tex).filter(Boolean)];
    await Promise.all(files.map(texP));
  })]).then(() => { onDone(); continueRender(h); });
  return h;
};
export const castReady = (c: string) => CAST.has(c);

const geoCache = new Map<string, THREE.BufferGeometry>();
const geoOf = (c: Cast, p: Part) => {
  const k = `${c.char}|${p.off}`;
  if (!geoCache.has(k)) {
    const a = new Float32Array(c.buf, p.off, p.count * c.stride);
    const ib = new THREE.InterleavedBuffer(a, c.stride);
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.InterleavedBufferAttribute(ib, 3, 0));
    g.setAttribute("normal", new THREE.InterleavedBufferAttribute(ib, 3, 3));
    g.setAttribute("uv", new THREE.InterleavedBufferAttribute(ib, 2, 6));
    g.setAttribute("uv1", new THREE.InterleavedBufferAttribute(ib, 2, 8));
    g.computeBoundingSphere();
    geoCache.set(k, g);
  }
  return geoCache.get(k)!;
};

/** body material: the painted clothing/skin texture, with the face decal blended over it through uv1 (same shader
 *  trick as horror3d/itt/fast/player.html) */
const bodyMat = (c: Cast, faceU: { value: THREE.Texture }, tint?: string) => {
  const m = new THREE.MeshLambertMaterial({ map: tex(c.body) });
  if (tint) m.color.set(tint);
  m.onBeforeCompile = (s) => {
    s.uniforms.faceMap = faceU;
    s.vertexShader = "attribute vec2 uv1;\nvarying vec2 vFaceUv;\n" + s.vertexShader.replace("#include <uv_vertex>", "#include <uv_vertex>\nvFaceUv = uv1;");
    s.fragmentShader = "uniform sampler2D faceMap;\nvarying vec2 vFaceUv;\n" + s.fragmentShader.replace("#include <map_fragment>",
      "#include <map_fragment>\nif (vFaceUv.x >= 0.0 && vFaceUv.x <= 1.0 && vFaceUv.y >= 0.0 && vFaceUv.y <= 1.0) { vec4 fc = texture2D(faceMap, vFaceUv); diffuseColor.rgb = mix(diffuseColor.rgb, fc.rgb, fc.a); }");
  };
  m.customProgramCacheKey = () => "r6body";
  return m;
};
const hairMats = new Map<string, THREE.Material>();
const hairMat = (f: string | null, col: number[]) => {
  const k = f ?? col.join(",");
  if (!hairMats.has(k)) hairMats.set(k, f ? new THREE.MeshLambertMaterial({ map: tex(f) }) : new THREE.MeshLambertMaterial({ color: new THREE.Color().setRGB(col[0], col[1], col[2]) }));
  return hairMats.get(k)!;
};

export type R6Rig = { faceU: { value: THREE.Texture }; char: string; faces: Set<string> };
/** hang the character's parts on the template pivots; returns the face uniform */
export const buildR6 = (char: string, groups: Record<string, THREE.Object3D>, tint?: string, noHair = false): R6Rig => {
  const c = CAST.get(char);
  if (!c) throw new Error("r6 cast not loaded: " + char);
  const faceU = { value: tex(`${char}_face_neutral.png`) };
  const bm = bodyMat(c, faceU, tint);
  for (const p of c.parts) {
    const md = c.mats[p.mat];
    if (noHair && md.kind !== "body") continue;   // v10: faceted hair mesh (hairmesh.ts) replaces the strand hair
    const mat = md.kind === "body" ? bm : hairMat(md.tex, md.color);
    const m = new THREE.Mesh(geoOf(c, p), mat);
    // perf (software GL): hair pieces are ~90 % of the triangles; they stay out of the shadow pass
    m.castShadow = md.kind === "body"; m.receiveShadow = md.kind === "body" && p.part !== "head";
    groups[p.part].add(m);
  }
  return { faceU, char, faces: new Set(c.faces) };
};
