// "Don't Sneeze" (In This Town, ghostmode horror on the roblox-reels engine + our R6 cast). Places, not shots:
// the bedroom (x = 0) and the Coles' farm yard (x = YX). Game look: soft Lambert surfaces with our tiling game
// maps (kit.gmat), no ink outlines; the approved soft facial lighting = ambient floor + camera-riding soft key
// (HatTown.tsx). Night palette, one practical lamp, moonlight.
import * as THREE from "three";
import { box, toon, canvasTex, geo, gmat, INK } from "./kit";
import { Char, Look } from "./chars";
import { HairSpec } from "./hairmesh";

export const SKY_TOP = "#04050d", SKY_HOR = "#15183a";   // v10: reference night = near-black navy sky
export const YX = 100;

const skyMat = new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false,
  uniforms: { top: { value: new THREE.Color(SKY_TOP) }, hor: { value: new THREE.Color(SKY_HOR) } },
  vertexShader: "varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }",
  fragmentShader: "uniform vec3 top; uniform vec3 hor; varying vec3 vP; void main(){ float h = clamp(vP.y*1.6+0.02,0.0,1.0); gl_FragColor = vec4(mix(hor, top, pow(h,0.8)),1.0); }",
});
const sky = () => { const s = new THREE.Mesh(new THREE.SphereGeometry(900, 32, 16), skyMat); s.renderOrder = -10; return s; };
const glow = (c: string) => new THREE.MeshBasicMaterial({ color: c });
const quad = (parent: THREE.Object3D, w: number, h: number, mat: THREE.Material, x: number, y: number, z: number, ry = 0) => {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat); m.position.set(x, y, z); m.rotation.y = ry; parent.add(m); return m;
};

const clockTex = (t: string) => canvasTex(256, 128, (g) => {
  g.fillStyle = "#111318"; g.fillRect(0, 0, 256, 128);
  g.fillStyle = "#ff3b30"; g.font = "900 84px \"DejaVu Sans Mono\", monospace"; g.textAlign = "center"; g.textBaseline = "middle";
  g.fillText(t, 128, 68);
});
const posterTex = (kind: number) => canvasTex(256, 360, (g) => {
  const bg = ["#3f6fd1", "#d9534f", "#2e8b57"][kind]; g.fillStyle = bg; g.fillRect(0, 0, 256, 360);
  g.fillStyle = "#ffffff";
  if (kind === 0) { // Boo the ghost (our mascot)
    g.beginPath(); g.moveTo(58, 300); g.lineTo(58, 150); g.arc(128, 150, 70, Math.PI, 0); g.lineTo(198, 300);
    for (let i = 0; i < 5; i++) g.lineTo(198 - (i + 0.5) * 28, i % 2 ? 300 : 276); g.closePath(); g.fill();
    g.fillStyle = "#15131a"; g.beginPath(); g.ellipse(104, 160, 12, 18, 0, 0, 7); g.ellipse(152, 160, 12, 18, 0, 0, 7); g.fill();
    g.fillStyle = "#ff9fb2"; g.beginPath(); g.ellipse(88, 196, 12, 7, 0, 0, 7); g.ellipse(168, 196, 12, 7, 0, 0, 7); g.fill();
  } else if (kind === 1) { g.font = "900 64px DejaVu Sans"; g.textAlign = "center"; g.fillText("ROCKET", 128, 90); g.fillRect(108, 130, 40, 150); g.beginPath(); g.moveTo(98, 140); g.lineTo(128, 96); g.lineTo(158, 140); g.fill(); }
  else { for (let i = 0; i < 6; i++) { g.beginPath(); g.arc(50 + (i % 3) * 78, 110 + Math.floor(i / 3) * 120, 30, 0, 7); g.fill(); } }
});
const dotTex = () => canvasTex(64, 64, (g) => { const r = g.createRadialGradient(32, 32, 2, 32, 32, 30); r.addColorStop(0, "rgba(255,255,255,1)"); r.addColorStop(0.6, "rgba(235,245,255,0.8)"); r.addColorStop(1, "rgba(235,245,255,0)"); g.fillStyle = r; g.fillRect(0, 0, 64, 64); });
const ruleTex = () => canvasTex(520, 400, (g) => {
  g.fillStyle = "#f3ecd8"; g.fillRect(0, 0, 520, 400); g.strokeStyle = "#8a1c1c"; g.lineWidth = 14; g.strokeRect(10, 10, 500, 380);
  g.textAlign = "center"; g.fillStyle = "#8a1c1c"; g.font = "900 46px DejaVu Sans"; g.fillText("TOWN LAW", 260, 80);
  g.fillStyle = "#221a14"; g.font = "700 34px DejaVu Sans";
  ["SLEEP ALONE", "LOCK YOUR DOOR", "NO SNEEZING", "AFTER MIDNIGHT"].forEach((t, i) => g.fillText(t, 260, 150 + i * 60));
});
const sign = (text: string, bg: string, fg: string) => canvasTex(512, 160, (g) => {
  g.fillStyle = bg; g.fillRect(0, 0, 512, 160); g.fillStyle = fg; g.font = "900 64px DejaVu Sans"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(text, 256, 84);
});

export class World {
  root = new THREE.Group();
  hemi: THREE.HemisphereLight;
  moon: THREE.DirectionalLight;
  lamp: THREE.PointLight; lampShade: THREE.Mesh;
  cast: Record<string, Char> = {};
  bed: THREE.Group; yard: THREE.Group;
  clock: THREE.Mesh; clockT: Record<string, THREE.Texture>;
  pills: THREE.Group; door: THREE.Group; torch: THREE.PointLight; chair!: THREE.Group;
  eyes: THREE.Mesh[] = []; eyeMat = glow("#fff36b");
  sEyes: THREE.Mesh[] = []; kEyes: THREE.Mesh[] = [];
  constructor() {
    const R = this.root;
    R.add(sky());
    this.hemi = new THREE.HemisphereLight("#b9a8ff", "#4b3c6e", 1.25);   // v10 Roblox night: violet ambient (reference) R.add(this.hemi);
    this.moon = new THREE.DirectionalLight("#a79cff", 1.2);
    this.moon.castShadow = true; this.moon.shadow.mapSize.set(1024, 1024);
    const sc = this.moon.shadow.camera; sc.left = -18; sc.right = 18; sc.top = 18; sc.bottom = -18; sc.near = 1; sc.far = 80;
    this.moon.shadow.bias = -0.0008; this.moon.shadow.normalBias = 0.04;
    R.add(this.moon); R.add(this.moon.target);

    // ---------------- bedroom (x 0): walls x +-14, back z -8, front z 16, ceiling 10.5
    const B = new THREE.Group(); R.add(B);
    const fl = new THREE.Mesh(new THREE.PlaneGeometry(28, 24), gmat("#8a4a2c", "woodgrain", 5, 7)); fl.rotation.x = -Math.PI / 2; fl.position.z = 4; fl.receiveShadow = true; B.add(fl);
    const wall = gmat("#e6ad97", "plastic", 1, 1);   // v10: flat pastel smooth-plastic walls (reference), no noisy paint map
    box(B, 28, 10.5, 0.4, wall, 0, 5.25, -8.2); box(B, 0.4, 10.5, 24, wall, -14.2, 5.25, 4); box(B, 0.4, 10.5, 24, wall, 14.2, 5.25, 4);
    box(B, 28, 10.5, 0.4, wall, 0, 5.25, 16.2); box(B, 28, 0.3, 24, toon("#d9dbe6"), 0, 10.6, 4);
    box(B, 28, 0.5, 0.2, toon("#eef0f6"), 0, 0.25, -7.95); box(B, 0.2, 0.5, 24, toon("#eef0f6"), -13.95, 0.25, 4); box(B, 0.2, 0.5, 24, toon("#eef0f6"), 13.95, 0.25, 4);
    // window (back wall, right of the bed): moonlit glass, frame, curtains
    box(B, 5.2, 4.8, 0.3, toon("#eef0f6"), 4.2, 6.0, -7.95);
    quad(B, 4.6, 4.2, glow("#35508f"), 4.2, 6.0, -7.78);
    box(B, 0.16, 4.2, 0.14, toon("#eef0f6"), 4.2, 6.0, -7.7); box(B, 4.6, 0.16, 0.14, toon("#eef0f6"), 4.2, 6.0, -7.7);
    box(B, 1.2, 6.4, 0.3, toon("#3e4f8a"), 1.2, 5.9, -7.6); box(B, 1.2, 6.4, 0.3, toon("#3e4f8a"), 7.2, 5.9, -7.6);
    // bed: x -7.8..-0.2, z -7.7..-3.3, gap under it 1.7 high (the thing lives there)
    const bed = new THREE.Group(); bed.position.set(-4, 0, -5.5); B.add(bed); this.bed = bed;
    const wood = gmat("#6e2f1c", "woodgrain", 1, 1);   // v10: dark reddish grained wood (reference bed frames)
    for (const [x, z] of [[-3.7, -2.1], [3.7, -2.1], [-3.7, 2.1], [3.7, 2.1]]) box(bed, 0.4, 1.8, 0.4, wood, x, 0.9, z);
    box(bed, 7.8, 0.45, 4.6, wood, 0, 1.95, 0);
    box(bed, 7.5, 0.55, 4.3, gmat("#e9e4f4", "fabric", 6, 1), 0, 2.45, 0);                  // mattress, top y 2.72
    box(bed, 0.45, 5.6, 4.6, wood, -3.95, 2.8, 0); box(bed, 0.45, 3.2, 4.6, wood, 3.95, 1.6, 0);
    box(bed, 1.6, 0.6, 3.0, gmat("#ece8f6", "fabric", 2, 1), -3.0, 3.0, 0);               // pillow
    this.blanket = box(bed, 4.9, 0.5, 4.5, gmat("#2f55c8", "fabric", 4, 4), 1.15, 3.0, 0);
    box(bed, 4.9, 1.2, 0.12, gmat("#2f55c8", "fabric", 4, 1), 1.15, 2.4, 2.3);  // blanket drape over the front edge
    quad(bed, 7.4, 1.7, glow("#07080c"), 0, 0.85, -1.9);                    // darkness under the bed (back)
    // Boo plush (the narrator's ghost toy) on the pillow
    const boo = new THREE.Mesh(new THREE.SphereGeometry(0.55, 20, 14), toon("#f7f7fb")); boo.scale.set(1, 1.2, 0.9); boo.position.set(-3.2, 3.75, -1.3); bed.add(boo);
    for (const x of [-0.17, 0.17]) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.08, 8, 6), toon("#15131a")); e.position.set(-3.2 + x, 3.85, -0.82); bed.add(e); }
    // nightstand left of the headboard: lamp, digital clock, pill bottle
    const ns = new THREE.Group(); ns.position.set(-10.2, 0, -6.2); B.add(ns);
    box(ns, 2.6, 2.8, 2.4, wood, 0, 1.4, 0); box(ns, 2.2, 0.6, 0.1, toon("#6b4328"), 0, 1.9, 1.22);
    box(ns, 0.9, 0.2, 0.9, toon("#d8d2c4"), -0.6, 2.9, -0.3); box(ns, 0.16, 1.2, 0.16, toon("#d8d2c4"), -0.6, 3.6, -0.3);
    this.lampShade = box(ns, 1.3, 0.9, 1.3, toon("#ffd990", 0.8), -0.6, 4.55, -0.3);
    this.clockT = { a: clockTex("11:59"), b: clockTex("3:00"), c: clockTex("3:01") };
    const ck = new THREE.Group(); ck.position.set(0.55, 3.2, 0.6); ns.add(ck);
    box(ck, 1.3, 0.75, 0.5, toon("#2a2d36"), 0, 0, 0);
    this.clock = quad(ck, 1.15, 0.58, new THREE.MeshBasicMaterial({ map: this.clockT.a }), 0, 0, 0.26);
    this.pills = new THREE.Group(); this.pills.position.set(-0.2, 2.8, 0.75); ns.add(this.pills);
    box(this.pills, 0.32, 0.55, 0.32, toon("#e89a2c"), 0, 0.28, 0); box(this.pills, 0.36, 0.14, 0.36, toon("#f4f4f4"), 0, 0.62, 0);
    box(this.pills, 0.14, 0.06, 0.14, toon("#f4f4f4"), 0.5, 0.03, 0.1); box(this.pills, 0.14, 0.06, 0.14, toon("#f4f4f4"), 0.72, 0.03, -0.05);
    box(ns, 0.8, 0.5, 0.7, toon("#8fc4e8"), 0.75, 2.95, -0.55);                // tissue box
    this.lamp = new THREE.PointLight("#ffc77a", 14, 26, 1.7); this.lamp.position.set(-10.8, 5.6, -5.2); B.add(this.lamp);
    // door (right wall, z 6): frame + leaf hinged at z 4.2
    box(B, 0.5, 7.6, 0.4, toon("#eef0f6"), 13.9, 3.8, 3.8); box(B, 0.5, 7.6, 0.4, toon("#eef0f6"), 13.9, 3.8, 8.2); box(B, 0.5, 0.4, 4.8, toon("#eef0f6"), 13.9, 7.6, 6);
    quad(B, 4.0, 7.4, glow("#20222c"), 14.15, 3.7, 6, -Math.PI / 2);          // dark hallway behind the door
    this.door = new THREE.Group(); this.door.position.set(13.75, 0, 4.15); B.add(this.door);
    box(this.door, 0.25, 7.3, 3.9, gmat("#b0683f", "woodgrain", 1, 2), 0, 3.65, 1.95);
    // v10 world-building (reference: the town's posted law): the rule card on the inside of her door
    quad(this.door, 2.6, 2.0, new THREE.MeshLambertMaterial({ map: ruleTex() }), -0.14, 5.0, 1.95, -Math.PI / 2);
    box(this.door, 0.35, 0.35, 0.35, toon("#c9a24a"), -0.2, 3.5, 3.4);
    this.torch = new THREE.PointLight("#fff2c4", 0, 14, 1.6); B.add(this.torch);
    // dressing: rug, desk + chair, posters, toy box, shelf with books
    const rug = new THREE.Mesh(new THREE.CircleGeometry(4.2, 40), toon("#c8506a")); rug.rotation.x = -Math.PI / 2; rug.position.set(1.5, 0.03, 2.5); rug.receiveShadow = true; B.add(rug);
    const rug2 = new THREE.Mesh(new THREE.RingGeometry(3.1, 3.5, 40), toon("#f0c36a")); rug2.rotation.x = -Math.PI / 2; rug2.position.set(1.5, 0.04, 2.5); B.add(rug2);
    box(B, 5.2, 0.3, 2.6, wood, 9.8, 3.4, -6.4); box(B, 0.3, 3.3, 2.4, wood, 7.4, 1.65, -6.4); box(B, 0.3, 3.3, 2.4, wood, 12.2, 1.65, -6.4);
    box(B, 1.6, 1.2, 0.2, toon("#2a2d36"), 10.4, 4.2, -7.3); box(B, 1.0, 0.1, 0.6, toon("#e1e1e1"), 9.2, 3.6, -6.2);
    box(B, 2.0, 0.25, 2.0, toon("#b33a3a"), 9.6, 2.2, -4.4); box(B, 2.0, 2.2, 0.25, toon("#b33a3a"), 9.6, 3.3, -5.3);
    quad(B, 2.2, 3.1, new THREE.MeshLambertMaterial({ map: posterTex(0) }), -2.4, 6.8, -7.98);
    quad(B, 2.2, 3.1, new THREE.MeshLambertMaterial({ map: posterTex(1) }), 9.8, 6.6, -7.98);
    quad(B, 2.2, 3.1, new THREE.MeshLambertMaterial({ map: posterTex(2) }), -13.98, 6.4, 2, Math.PI / 2);
    box(B, 3.6, 2.2, 2.2, toon("#e0a43a"), -11.2, 1.1, 5.5); box(B, 3.7, 0.3, 2.3, toon("#c4872a"), -11.2, 2.3, 5.5);
    box(B, 0.9, 0.9, 0.9, toon("#e04b4b"), -12.2, 2.9, 5.2); box(B, 0.8, 0.8, 0.8, toon("#4bb4e0"), -10.9, 2.85, 5.8);
    box(B, 4.4, 0.25, 1.2, wood, -11.6, 6.4, -1); [["#d9534f", 0.5], ["#4a7bd1", 0.6], ["#3aa35b", 0.45], ["#f0c36a", 0.55]].forEach(([c, w], i) => box(B, w as number, 1.5, 1.0, toon(c as string), -13.2 + i * 0.72, 7.28, -1));

    // sequel: Mom's armchair at the foot of the bed, facing her daughter (seat top = Mom's seated hip height 2*0.3/0.254)
    const ch = new THREE.Group(); ch.position.set(3.0, 0, -5.0); ch.rotation.y = -Math.PI / 2; B.add(ch); this.chair = ch;
    const uph = gmat("#7a3f8c", "fabric", 2, 2), cw = gmat("#5a2616", "woodgrain", 1, 1);
    for (const [x, z] of [[-1.05, -1.05], [1.05, -1.05], [-1.05, 1.05], [1.05, 1.05]]) box(ch, 0.28, 2.0, 0.28, cw, x, 1.0, z);
    box(ch, 2.5, 0.36, 2.5, uph, 0, 2.18, 0.05);
    box(ch, 2.5, 3.4, 0.45, uph, 0, 3.9, -1.15);
    for (const x of [-1.3, 1.3]) box(ch, 0.35, 0.9, 2.3, uph, x, 2.75, 0.05);
    // ---------------- the Coles' yard (x YX): field, fence, scarecrow pole, farmhouse with two lit windows, porch
    const Y = new THREE.Group(); Y.position.x = YX; R.add(Y); this.yard = Y;
    const gr = new THREE.Mesh(new THREE.PlaneGeometry(120, 90), gmat("#4f8a3a", "grass", 30, 22)); gr.rotation.x = -Math.PI / 2; gr.position.z = 10; gr.receiveShadow = true; Y.add(gr);
    for (let i = 0; i < 7; i++) { const row = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 40), gmat("#6b5235", "bark", 1, 14)); row.rotation.x = -Math.PI / 2; row.position.set(6 + i * 3.4, 0.02, -2); row.receiveShadow = true; Y.add(row); }
    const fw = gmat("#9c7650", "planks", 1, 1);
    for (let i = 0; i < 12; i++) box(Y, 0.35, 3.0, 0.35, fw, -14 + i * 3.2, 1.5, 7);
    box(Y, 36, 0.3, 0.2, fw, 3.6, 2.4, 7); box(Y, 36, 0.3, 0.2, fw, 3.6, 1.3, 7);
    // scarecrow pole + crossbar (the scarecrow itself is a character, c.scare)
    box(Y, 0.4, 7.0, 0.4, gmat("#7a5a3a", "bark", 1, 3), 9, 3.5, -5.3); box(Y, 6.6, 0.35, 0.35, gmat("#7a5a3a", "bark", 2, 1), 9, 6.2, -5.3);
    // farmhouse (faces +z), front wall z -14, windows at x -9 and -3, door at x 3
    const H = new THREE.Group(); H.position.set(-6, 0, -14); Y.add(H);
    const sid = gmat("#c9cfd8", "siding", 4, 3);
    box(H, 18, 2.6, 0.5, sid, 0, 1.3, 0); box(H, 18, 2.6, 0.5, sid, 0, 9.7, 0);
    for (const [x, w] of [[-8.0, 2], [-3.0, 2.2], [1.5, 2.2], [6.8, 4.4]] as const) box(H, w, 5.8, 0.5, sid, x, 5.5, 0);
    box(H, 18, 11, 10, sid, 0, 5.5, -7.6);
    const roof = gmat("#6a3b33", "shingle", 5, 2);
    const r1 = box(H, 19.5, 0.5, 7.6, roof, 0, 12.6, -1.9); r1.rotation.x = -0.52;
    box(H, 19.5, 0.5, 7.6, roof, 0, 12.6, -8.7).rotation.x = 0.52;
    for (const [i, x] of [[0, -5.5], [1, -0.75]] as const) {
      const room = new THREE.Group(); room.position.set(x, 5.5, -1.2); H.add(room);
      quad(room, 3.4, 5.8, glow(i ? "#ffca7a" : "#ffb86a"), 0, 0, -1.0); box(room, 3.4, 0.2, 3, toon("#8a6a4a"), 0, -2.9, 0);
      box(H, 3.4, 0.25, 0.7, toon("#f2efe8"), x, 2.55, 0.3); box(H, 0.2, 5.8, 0.6, toon("#f2efe8"), x, 5.5, 0.2);
    }
    box(H, 2.4, 5.6, 0.3, gmat("#7b3b2e", "planks", 1, 2), 3.6, 2.8, 0.3);         // door
    // chain across the door + brass padlock (readable at phone size)
    for (let i = 0; i < 9; i++) { const l = box(H, 0.34, 0.2, 0.08, toon("#a9aeb8"), 2.2 + i * 0.34, 3.4 + Math.sin(i * 0.7) * 0.05, 0.62); l.rotation.z = i % 2 ? 0.25 : -0.25; }
    box(H, 0.9, 0.8, 0.35, toon("#c99a2e"), 3.6, 2.85, 0.72); const sh = new THREE.Mesh(new THREE.TorusGeometry(0.3, 0.08, 8, 16, Math.PI), toon("#b9bec8")); sh.position.set(3.6, 3.25, 0.72); H.add(sh);
    box(H, 0.14, 0.26, 0.05, toon("#2a2212"), 3.6, 2.78, 0.9);
    box(H, 2.4, 0.75, 0.12, new THREE.MeshBasicMaterial({ map: sign("LOCKED", "#f1ead6", "#9b1c1c") }), 3.6, 4.5, 0.5);
    box(H, 18, 0.5, 5, gmat("#8a6240", "planks", 4, 2), 0, 0.25, 2.5);           // porch deck
    for (const x of [-8.6, 8.6]) box(H, 0.45, 9.0, 0.45, toon("#f2efe8"), x, 4.5, 4.7);
    box(H, 18.4, 0.5, 5.4, roof, 0, 9.2, 2.6);                                     // porch roof above the window tops
    const pl = new THREE.PointLight("#ffbf70", 10, 18, 1.8); pl.position.set(3.6, 8.6, 3); H.add(pl);
    // trees behind
    for (const [x, z, s] of [[-28, -20, 1.2], [24, -26, 1.4], [32, -8, 1.0], [-22, 2, 0.9]] as const) {
      box(Y, 0.9 * s, 6 * s, 0.9 * s, gmat("#5a4030", "bark", 1, 2), x, 3 * s, z);
      const cr = new THREE.Mesh(new THREE.IcosahedronGeometry(4 * s, 0), gmat("#2f6b3a", "leaves", 2, 2)); cr.position.set(x, 8 * s, z); Y.add(cr);
    }

    // ---------------- cast: our R6 characters (public/r6)
    const L = (o: Partial<Look>): Look => ({ skin: "#e8b48f", shirt: "#7d8a99", pants: "#3d4352", hair: "#3b2a20", hat: "#a07c5b", ...o });
    const c = this.cast;
    // v10: faceted game hair (hairmesh.ts) on every R6 character; the entity is a purpose-built model (entity.ts)
    const mk = (k: string, r6: string, s: number, hair: HairSpec, tint?: string) => { c[k] = new Char(L({ r6, tint, hairMesh: hair }), 0); c[k].root.scale.setScalar(s); };
    mk("kid", "kid", 1, { style: "messy", color: "#6e3517", seed: 3, clip: "#e0283a" });   // the narrator: blue GhostModeTales hoodie
    mk("mom", "mom", 0.3 / 0.254, { style: "bun", color: "#3b2216", seed: 5 });
    mk("cole", "rman", 0.31 / 0.254, { style: "short", color: "#1e1714", seed: 7 });
    mk("scare", "rman", 0.31 / 0.254, { style: "short", color: "#1e1714", seed: 7 }, "#d9b26a");   // the scarecrow = Mr. Cole's body, stuffed with straw
    mk("wife", "rwoman", 0.29 / 0.254, { style: "long", color: "#e2b24c", seed: 9 });
    mk("girl", "rgirl", 0.25 / 0.254, { style: "bob", color: "#1c1517", seed: 11 });
    mk("boy", "rboy", 0.23 / 0.254, { style: "curly", color: "#2a1c14", seed: 13 });
    c.thing = new Char(L({ entity: "under" }), 0); c.thing.root.scale.setScalar(0.8);   // the Under-Thing
    Object.values(c).forEach((ch) => R.add(ch.root));
    // the thing's eyes (emissive, inside its void face) and the scarecrow's straw hat
    for (const [arr, ch, y] of [[this.sEyes, c.scare, 0.62], [this.kEyes, c.kid, 0.62]] as const) for (const x of [-0.24, 0.24]) {
      const e = new THREE.Mesh(new THREE.SphereGeometry(0.1, 10, 8), this.eyeMat); e.position.set(x, y, 0.6); ch.head.add(e); arr.push(e);
    }
    for (const p of c.thing.under!.eyePos) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.09, 10, 8), this.eyeMat); e.position.copy(p); c.thing.head.add(e); this.eyes.push(e); }
    const hat = new THREE.Group(); hat.position.y = 1.15; c.scare.head.add(hat);
    const brim = new THREE.Mesh(new THREE.CylinderGeometry(1.35, 1.45, 0.12, 24), gmat("#c9a45a", "bark", 1, 1)); hat.add(brim);
    const crown = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.72, 0.8, 20), gmat("#c9a45a", "bark", 1, 1)); crown.position.y = 0.4; hat.add(crown);
    for (const [x, y, z, r] of [[-0.75, -2.1, 0.2, 0.5], [0.8, -2.0, -0.1, -0.4], [0, -0.1, 0.55, 0.1]] as const) { const st = box(c.scare.hips, 0.12, 0.7, 0.12, toon("#e4c36f"), x, 2 + y + 0.1, z); st.rotation.z = r; }
  }
  blanket: THREE.Mesh;
  /** v10 VFX: the sneeze spray (deterministic burst of droplets from the face) */
  spray: THREE.Points = (() => {
    const n = 90, g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(new Float32Array(n * 3), 3));
    const p = new THREE.Points(g, new THREE.PointsMaterial({ color: "#eef6ff", size: 0.09, map: dotTex(), alphaTest: 0.3, transparent: true, opacity: 0.9, depthWrite: false }));
    p.frustumCulled = false; p.visible = false; this.root.add(p); return p;
  })();
  sprayAt(o: THREE.Vector3, dir: THREE.Vector3, age: number) {
    const a = this.spray.geometry.getAttribute("position") as THREE.BufferAttribute, n = a.count;
    this.spray.visible = age >= 0 && age < 14;
    if (!this.spray.visible) return;
    const side = new THREE.Vector3().crossVectors(dir, new THREE.Vector3(0, 1, 0)).normalize();
    for (let i = 0; i < n; i++) {
      const r1 = ((i * 7919) % 97) / 97, r2 = ((i * 104729) % 89) / 89, r3 = ((i * 1299709) % 83) / 83;
      const sp = 0.35 + r1 * 0.55, t = age;
      const v = dir.clone().multiplyScalar(sp * t).addScaledVector(side, (r2 - 0.5) * 0.6 * t).add(new THREE.Vector3(0, (r3 - 0.5) * 0.5 * t - 0.012 * t * t, 0));
      a.setXYZ(i, o.x + v.x, o.y + v.y, o.z + v.z);
    }
    a.needsUpdate = true; (this.spray.material as THREE.PointsMaterial).opacity = 0.95 * (1 - age / 14);
  }

  light(place: "bed" | "yard", f: number, lampOn: boolean, torchAt?: THREE.Vector3) {
    const ox = place === "yard" ? YX : 0;
    this.moon.position.set(ox + 10, 16, -14); this.moon.target.position.set(ox, 1, 0);
    this.moon.intensity = place === "yard" ? 1.5 : 0.9;
    this.lamp.visible = lampOn; this.lamp.intensity = lampOn ? 14 : 0;
    (this.lampShade.material as THREE.MeshLambertMaterial).emissiveIntensity = lampOn ? 0.8 : 0.05;
    this.torch.visible = !!torchAt; if (torchAt) { this.torch.position.copy(torchAt); this.torch.intensity = 10; }
    this.hemi.color.set(place === "yard" ? "#aea2ff" : "#b9a8ff");
  }
}
