// "The Empty Chair" (ghostmode horror adaptation of the hat-town template). Same painted-toon kit (kit.ts), same
// 6-block cast (chars.ts), same sky dome; the town square is replaced by three dining rooms ("places, not shots"):
// ours (x = 0), the Millers' (x = -60) and the Parks' (x = +60). Lighting has five moods the Director blends.
import * as THREE from "three";
import { box, toon, sign, canvasTex, geo, ink, rng, INK } from "./kit";
import { Char, Look } from "./chars";

export const SKY_TOP = "#1d2b52", SKY_HOR = "#3c4f7e";

const skyMat = new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false,
  uniforms: { top: { value: new THREE.Color(SKY_TOP) }, hor: { value: new THREE.Color(SKY_HOR) } },
  vertexShader: "varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }",
  fragmentShader: "uniform vec3 top; uniform vec3 hor; varying vec3 vP; void main(){ float h = clamp(vP.y*1.6+0.02,0.0,1.0); gl_FragColor = vec4(mix(hor, top, pow(h,0.8)),1.0); }",
});
const sky = () => { const s = new THREE.Mesh(new THREE.SphereGeometry(900, 32, 16), skyMat); s.renderOrder = -10; return s; };

const plankTex = (base: string) => {
  const t = canvasTex(512, 512, (g) => {
    const c = new THREE.Color(base); const r = rng(11);
    for (let i = 0; i < 8; i++) {
      const k = 0.9 + r() * 0.18; g.fillStyle = "#" + c.clone().multiplyScalar(k).getHexString();
      g.fillRect(0, i * 64, 512, 64);
      g.fillStyle = "rgba(40,22,10,0.55)"; g.fillRect(0, i * 64 + 61, 512, 3);
      const off = r() * 400; g.fillRect(off, i * 64, 3, 64);
    }
  });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(4, 4);
  return t;
};
const wallTex = (base: string, stripe: string) => {
  const t = canvasTex(256, 256, (g) => {
    g.fillStyle = base; g.fillRect(0, 0, 256, 256);
    g.fillStyle = stripe; for (let i = 0; i < 8; i++) g.fillRect(i * 32 + 12, 0, 8, 256);
  });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(6, 3);
  return t;
};
const texMat = (t: THREE.Texture) => new THREE.MeshToonMaterial({ map: t, gradientMap: (toon("#fff") as THREE.MeshToonMaterial).gradientMap });

const clockTex = (h: number, m: number) => canvasTex(256, 256, (g) => {
  g.fillStyle = "#6b4a2b"; g.fillRect(0, 0, 256, 256);
  g.fillStyle = "#fbf6e8"; g.strokeStyle = INK; g.lineWidth = 12;
  g.beginPath(); g.arc(128, 128, 110, 0, Math.PI * 2); g.fill(); g.stroke();
  g.lineWidth = 8;
  for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI * 2; g.beginPath(); g.moveTo(128 + Math.sin(a) * 84, 128 - Math.cos(a) * 84); g.lineTo(128 + Math.sin(a) * 98, 128 - Math.cos(a) * 98); g.stroke(); }
  const ha = ((h % 12) + m / 60) / 12 * Math.PI * 2, ma = (m / 60) * Math.PI * 2;
  g.lineWidth = 13; g.beginPath(); g.moveTo(128, 128); g.lineTo(128 + Math.sin(ha) * 52, 128 - Math.cos(ha) * 52); g.stroke();
  g.lineWidth = 8; g.beginPath(); g.moveTo(128, 128); g.lineTo(128 + Math.sin(ma) * 80, 128 - Math.cos(ma) * 80); g.stroke();
  g.fillStyle = INK; g.beginPath(); g.arc(128, 128, 10, 0, Math.PI * 2); g.fill();
});
const photoTex = () => canvasTex(256, 320, (g) => {
  g.fillStyle = "#e9dfc8"; g.fillRect(0, 0, 256, 320);
  g.fillStyle = "#9cc3e6"; g.fillRect(20, 20, 216, 250);
  g.fillStyle = "#e8b48f"; g.fillRect(88, 60, 80, 80);                 // the kid's blocky head
  g.fillStyle = "#4a2f20"; g.fillRect(84, 52, 88, 18);
  g.fillStyle = INK; g.fillRect(106, 88, 10, 16); g.fillRect(140, 88, 10, 16); g.fillRect(112, 118, 32, 6);
  g.fillStyle = "#2f6fd6"; g.fillRect(60, 140, 136, 130);               // blue hoodie
  g.fillStyle = "#f2f2f2"; g.font = "900 26px DejaVu Sans"; g.textAlign = "center"; g.fillText("AGE 7", 128, 300);
  g.fillStyle = INK; g.beginPath(); g.moveTo(256, 0); g.lineTo(196, 0); g.lineTo(256, 60); g.closePath(); g.fill(); // mourning ribbon
});

export type Chair = { g: THREE.Group; home: THREE.Vector3; face: number };
const chair = (root: THREE.Object3D, x: number, z: number, face: number, wood = "#8a5a35"): Chair => {
  const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = face; root.add(g);
  for (const [lx, lz] of [[-0.95, -0.85], [0.95, -0.85], [-0.95, 0.85], [0.95, 0.85]]) box(g, 0.25, 1.4, 0.25, wood, lx, 0.7, lz, 0.03);
  box(g, 2.2, 0.25, 2.0, wood, 0, 1.38, 0, 0.035);
  box(g, 2.2, 2.9, 0.25, wood, 0, 2.95, -0.9, 0.035);
  box(g, 1.5, 0.35, 0.27, "#5e3b22", 0, 3.9, -0.9, false);
  return { g, home: new THREE.Vector3(x, 0, z), face };
};
export type Plate = { g: THREE.Group; food: THREE.Group };
const plate = (root: THREE.Object3D, x: number, z: number, food = true): Plate => {
  const g = new THREE.Group(); g.position.set(x, 3.05, z); root.add(g);
  box(g, 1.5, 0.1, 1.5, "#f4f1ea", 0, 0, 0, 0.025);
  const f = new THREE.Group(); g.add(f);
  box(f, 0.7, 0.28, 0.5, "#9a5a34", -0.2, 0.18, -0.1, 0.025); // roast
  box(f, 0.4, 0.22, 0.4, "#6fb048", 0.35, 0.16, 0.25, 0.025); // greens
  box(f, 0.45, 0.2, 0.35, "#f0d27a", 0.3, 0.15, -0.3, 0.025); // potato
  f.visible = food;
  box(g, 0.1, 0.06, 0.9, "#c9cfd6", -0.95, 0, 0, false); box(g, 0.1, 0.06, 0.9, "#c9cfd6", 0.95, 0, 0, false); // cutlery
  return { g, food: f };
};
export type Candle = { g: THREE.Group; flame: THREE.Mesh; light: THREE.PointLight };
const candle = (root: THREE.Object3D, x: number, z: number, h = 1.0): Candle => {
  const g = new THREE.Group(); g.position.set(x, 3.0, z); root.add(g);
  box(g, 0.55, 0.15, 0.55, "#c9a24a", 0, 0.075, 0, 0.02);
  box(g, 0.28, h, 0.28, "#f6efd9", 0, 0.15 + h / 2, 0, 0.02);
  const flame = new THREE.Mesh(geo(0.2, 0.36, 0.2), toon("#ffc64a", 1.6));
  flame.position.y = 0.15 + h + 0.22; g.add(flame);
  const light = new THREE.PointLight("#ffb457", 0, 14, 1.6); light.position.y = 0.15 + h + 1.8; g.add(light);
  return { g, flame, light };
};

export type Room = { g: THREE.Group; x: number; chairs: Chair[]; plates: Plate[]; candles: Candle[]; lamp: THREE.Mesh; win: THREE.Mesh };
const room = (root: THREE.Object3D, x: number, wall: string, stripe: string, floor: string, withClock: boolean): Room => {
  const g = new THREE.Group(); g.position.x = x; root.add(g);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(34, 26), texMat(plankTex(floor)));
  fl.rotation.x = -Math.PI / 2; fl.position.z = 6; fl.receiveShadow = true; g.add(fl);
  const wm = texMat(wallTex(wall, stripe));
  box(g, 34, 11, 0.5, wm, 0, 5.5, -6.5, 0.05);            // back wall
  box(g, 0.5, 11, 26, wm, -17, 5.5, 6, 0.05);            // left
  box(g, 0.5, 11, 26, wm, 17, 5.5, 6, 0.05);             // right
  box(g, 34, 11, 0.5, wm, 0, 5.5, 19, 0.05);              // front (behind the lens)
  box(g, 34, 0.4, 0.3, "#5e3b22", 0, 0.2, -6.2, false);   // skirting
  box(g, 34, 0.3, 0.3, "#f1e6cf", 0, 7.4, -6.2, false);   // picture rail
  // window (back wall, right): frame + glass whose colour follows the mood
  box(g, 4.6, 4.2, 0.3, "#f1e6cf", 5.2, 5.6, -6.15, 0.04);
  const win = new THREE.Mesh(geo(3.9, 3.5, 0.1), new THREE.MeshBasicMaterial({ color: "#2b3f73" }));
  win.position.set(5.2, 5.6, -5.98); g.add(win);
  box(g, 0.15, 3.5, 0.14, "#f1e6cf", 5.2, 5.6, -5.9, false); box(g, 3.9, 0.15, 0.14, "#f1e6cf", 5.2, 5.6, -5.9, false);
  box(g, 1.0, 5.6, 0.3, "#8d2f3a", 2.5, 5.4, -5.9, 0.03); box(g, 1.0, 5.6, 0.3, "#8d2f3a", 7.9, 5.4, -5.9, 0.03); // curtains
  // table (long axis along x) and tablecloth
  box(g, 8.6, 0.3, 4.6, "#7a4b2a", 0, 2.85, 0, 0.05);
  box(g, 8.8, 0.08, 4.8, "#efe6d2", 0, 3.02, 0, false);
  for (const [lx, lz] of [[-3.9, -1.9], [3.9, -1.9], [-3.9, 1.9], [3.9, 1.9]]) box(g, 0.4, 2.7, 0.4, "#6b3f22", lx, 1.35, lz, 0.03);
  // ceiling + pendant lamp
  box(g, 34, 0.4, 26, "#d8ccb4", 0, 11.2, 6, false);
  box(g, 0.1, 3.2, 0.1, INK, 0, 9.6, 0, false);
  const lamp = new THREE.Mesh(geo(1.6, 0.9, 1.6), toon("#ffe0a0", 0.9)); lamp.position.set(0, 7.7, 0); ink(lamp, 1.6, 0.9, 1.6, 0.04); g.add(lamp);
  // sideboard + frames
  box(g, 5, 2.4, 1.4, "#6b3f22", -5.5, 1.2, -5.6, 0.04);
  box(g, 1.2, 1.5, 0.15, "#c9a24a", -7.0, 6.2, -6.2, 0.03); box(g, 1.6, 1.2, 0.15, "#c9a24a", -4.6, 6.0, -6.2, 0.03);
  box(g, 14, 0.06, 9, "#7a2f35", 0, 0.03, 0, false); box(g, 13, 0.07, 8, "#a8463f", 0, 0.035, 0, false); // rug
  box(g, 1.4, 6, 4, "#6b3f22", 16.0, 3, 6, 0.04); box(g, 1.2, 0.2, 3.6, "#c9a24a", 15.9, 6.1, 6, false);        // tall cabinet
  box(g, 1.6, 1.6, 1.6, "#8a5a35", -14.5, 0.8, -4.6, 0.04); box(g, 2.4, 2.6, 2.4, "#4f8a45", -14.5, 3.0, -4.6, 0.05); // plant
  box(g, 2.2, 1.6, 0.15, "#c9a24a", -12.0, 6.2, -6.2, 0.03); box(g, 1.4, 1.8, 0.15, "#c9a24a", 11.5, 6.0, -6.2, 0.03);
  const chairs = [chair(g, -5.0, 0, Math.PI / 2), chair(g, -0.6, -3.2, 0), chair(g, 5.0, 0, -Math.PI / 2), chair(g, 1.6, -3.2, 0)];
  const plates = [plate(g, -3.2, 0), plate(g, -0.6, -1.4), plate(g, 3.2, 0, true), plate(g, 1.6, -1.4)];
  const candles = [candle(g, -1.4, 0.3, 1.0), candle(g, 0, -0.2, 1.3), candle(g, 1.4, 0.3, 0.8)];
  if (withClock) {
    const cm = new THREE.MeshBasicMaterial({ map: clockTex(7, 0) });
    const ck = new THREE.Mesh(geo(2.4, 2.4, 0.3), [toon("#6b4a2b"), toon("#6b4a2b"), toon("#6b4a2b"), toon("#6b4a2b"), cm, toon("#6b4a2b")]);
    ck.position.set(-1.2, 6.9, -6.1); ink(ck, 2.4, 2.4, 0.3, 0.05); g.add(ck);
  }
  return { g, x, chairs, plates, candles, lamp, win };
};

export type Mood = "evening" | "dark" | "candle" | "morning";

export class World {
  root = new THREE.Group();
  sun: THREE.DirectionalLight;
  hemi: THREE.HemisphereLight;
  moon: THREE.DirectionalLight;
  cast: Record<string, Char> = {};
  ours: Room; millers: Room; parks: Room;
  photo: THREE.Mesh; shrine: Candle;
  constructor() {
    const R = this.root;
    R.add(sky());
    this.hemi = new THREE.HemisphereLight("#fff1dc", "#6b5440", 1.2); R.add(this.hemi);
    this.sun = new THREE.DirectionalLight("#ffe2b0", 2.2);
    this.sun.castShadow = true; this.sun.shadow.mapSize.set(2048, 2048);
    const sc = this.sun.shadow.camera; sc.left = -20; sc.right = 20; sc.top = 20; sc.bottom = -20; sc.near = 1; sc.far = 60;
    this.sun.shadow.bias = -0.0008; this.sun.shadow.normalBias = 0.04;
    R.add(this.sun); R.add(this.sun.target);
    this.moon = new THREE.DirectionalLight("#8fb1ff", 0); this.moon.position.set(6, 9, -5); R.add(this.moon); R.add(this.moon.target);

    this.ours = room(R, 0, "#e7cf9e", "#dcc08a", "#a9743f", true);
    this.millers = room(R, -60, "#b9c7a7", "#aab995", "#8d6a45", false);
    this.parks = room(R, 60, "#d9b3b8", "#cfa2a8", "#9a6b3c", false);
    // memorial corner in our room (right wall): the kid's photo, black ribbon, small candle
    this.photo = new THREE.Mesh(geo(1.9, 2.4, 0.12), [toon("#c9a24a"), toon("#c9a24a"), toon("#c9a24a"), toon("#c9a24a"), new THREE.MeshBasicMaterial({ map: photoTex() }), toon("#c9a24a")]);
    this.photo.position.set(16.68, 5.6, -3.2); this.photo.rotation.y = -Math.PI / 2; ink(this.photo, 1.9, 2.4, 0.12, 0.04); this.ours.g.add(this.photo);
    box(this.ours.g, 1.2, 0.2, 3.4, "#6b3f22", 16.15, 3.9, -3.2, 0.03);
    this.shrine = candle(this.ours.g, 16.15, -2.2, 0.7); this.shrine.g.position.y = 4.0;

    const L = (o: Partial<Look>): Look => ({ skin: "#e8b48f", shirt: "#7d8a99", pants: "#3d4352", hair: "#3b2a20", hat: "#a07c5b", ...o });
    const c = this.cast;
    c.kid = new Char(L({ skin: "#e8b48f", shirt: "#2f6fd6", hoodie: "#2f6fd6", pants: "#2b2f3a", hair: "#4a2f20", hairStyle: "short" }), 0);
    c.mom = new Char(L({ skin: "#f0c7a2", shirt: "#8d3b4a", pants: "#3d3340", hair: "#6b3a1e", hairStyle: "pony" }), 0);
    c.dad = new Char(L({ skin: "#d9a07c", shirt: "#4f7a5a", pants: "#34394a", hair: "#2a1d16", hairStyle: "short" }), 0);
    c.momG = new Char(L({ skin: "#cdd6df", shirt: "#6f4a5a", pants: "#3d3340", hair: "#5a4034", hairStyle: "pony" }), 0); // Mom, after
    c.m1 = new Char(L({ skin: "#f1c6a6", shirt: "#a99a7a", pants: "#4a3f35", hair: "#c9a35a", hairStyle: "short" }), 0);
    c.m2 = new Char(L({ skin: "#f1c6a6", shirt: "#7a8fa0", pants: "#3d4352", hair: "#c9a35a", hairStyle: "pony" }), 0);
    c.p1 = new Char(L({ skin: "#8d5a3b", shirt: "#c0a070", pants: "#2f3a56", hair: "#151515", hairStyle: "short" }), 0);
    c.p2 = new Char(L({ skin: "#8d5a3b", shirt: "#9a86a8", pants: "#2f3a56", hair: "#151515", hairStyle: "pony" }), 0);
    Object.values(c).forEach((ch) => R.add(ch.root));
  }

  /** a = 0..1 blend weights are handled by the Director; this sets one mood for the active room */
  light(m: Mood, rx: number, f: number, flick = 0) {
    const sk = skyMat.uniforms;
    const day = m === "morning";
    sk.top.value.set(day ? "#4f8fe0" : "#141d3c"); sk.hor.value.set(day ? "#cfe3f7" : "#34457a");
    this.sun.position.set(rx + 4, 10.5, 6); this.sun.target.position.set(rx, 2, -1);
    this.moon.position.set(rx + 6, 9, -5); this.moon.target.position.set(rx - 1, 2, 1);
    const lit = m === "evening";
    [this.ours, this.millers, this.parks].forEach((r) => {
      (r.lamp.material as THREE.MeshToonMaterial).emissiveIntensity = lit ? 0.9 : 0;
      (r.win.material as THREE.MeshBasicMaterial).color.set(day ? "#dff0ff" : m === "evening" ? "#27396b" : "#3a5392");
    });
    if (m === "evening") { this.hemi.intensity = 1.25; this.hemi.color.set("#fff1dc"); this.sun.intensity = 2.2; this.sun.color.set("#ffe2b0"); this.moon.intensity = 0; }
    if (m === "dark") { this.hemi.intensity = 0.55; this.hemi.color.set("#9db4ff"); this.sun.intensity = 0.35; this.sun.color.set("#8fb1ff"); this.moon.intensity = 1.3; }
    if (m === "candle") { this.hemi.intensity = 0.62; this.hemi.color.set("#b7b4e6"); this.sun.intensity = 0.55 + flick * 0.12; this.sun.color.set("#ffb066"); this.moon.intensity = 0.9; }
    if (m === "morning") { this.hemi.intensity = 1.45; this.hemi.color.set("#f4f7ff"); this.sun.intensity = 2.4; this.sun.color.set("#fff6e6"); this.moon.intensity = 0; }
    // perf (software GL): one shared candle light instead of three, lights that are off are removed from the shader
    const cOn = m === "candle";
    this.ours.candles.forEach((c, i) => { c.light.visible = cOn && i === 1; c.light.intensity = cOn && i === 1 ? 9 + Math.sin(f * 0.7) * 1.2 : 0; });
    [this.millers, this.parks].forEach((r) => r.candles.forEach((c) => (c.light.visible = false)));
    this.moon.visible = this.moon.intensity > 0;
  }
}
