// Purpose-built entity models v10 (owner brief 2027-01-01). The reference (Gneef) scares with a DESIGNED monster:
// smooth high-detail mesh, one strong silhouette, glossy black eyes, lit from the front so it reads at phone size.
// Our recoloured R6 avatar ("the Guest" with a black face) read as a costume, so it is replaced, not adjusted.
// Original design (not the reference's doll): "the Under-Thing" - a smooth ash-grey porcelain head 1.5x an R6 head
// with a stitched seam over the crown, huge glossy black almond eyes, no nose but two slits, a long thin mouth that
// opens into a too-wide smile; a thin body and very long arms with four long fingers. Built on the Char pivots
// (hips/head/armL/armR/legL/legR), so every template and R6 pose helper works on it.
import * as THREE from "three";
import { canvasTex } from "./kit";
import { hairGeometry, hairMaterial } from "./hairmesh";

export type EntityKind = "under";
type Face = "hunt" | "breath" | "grin" | "trapped" | "void";

const SKIN = "#e8e0cf";   // v10b: ivory porcelain (grey read as an alien in QC)
const faceTex = new Map<Face, THREE.Texture>();
const paintFace = (f: Face) => {
  if (faceTex.has(f)) return faceTex.get(f)!;
  // equirect-ish texture for a sphere: u = longitude (0.5 = front), v = latitude. Face drawn around u 0.5.
  const t = canvasTex(1024, 512, (g) => {
    g.fillStyle = SKIN; g.fillRect(0, 0, 1024, 512);
    // subtle porcelain shading + darker sunken eye area
    const gr = g.createRadialGradient(512, 230, 20, 512, 230, 260); gr.addColorStop(0, "rgba(255,255,255,0.18)"); gr.addColorStop(1, "rgba(60,50,80,0.18)");
    g.fillStyle = gr; g.fillRect(0, 0, 1024, 512);
    // stitched seam over the crown (top of the texture = crown), running front to back
    // hairline cracks across the porcelain (not a seam: reads as broken, not as a patched sack)
    g.strokeStyle = "#4a3a34"; g.lineWidth = 4;
    for (const c of [[560, 60, [[20, 40], [-10, 45], [25, 40], [5, 30]]], [380, 150, [[-25, 35], [15, 30], [-20, 25]]]] as const) {
      g.beginPath(); let x = c[0] as number, y = c[1] as number; g.moveTo(x, y);
      for (const [dx, dy] of c[2] as readonly (readonly [number, number])[]) { x += dx; y += dy; g.lineTo(x, y); } g.stroke();
    }
    g.strokeStyle = "#5b4f63"; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, 512); g.stroke();
    const eye = (cx: number, tilt: number) => {
      g.save(); g.translate(cx, 250); g.rotate(tilt * 0.2);   // round doll-like eyes (almond read as an alien)
      g.fillStyle = "rgba(70,55,85,0.45)"; g.beginPath(); g.ellipse(0, 6, 60, 60, 0, 0, 7); g.fill();       // sunken socket
      g.fillStyle = "#07060a"; g.beginPath(); g.ellipse(0, 0, 46, f === "trapped" ? 50 : 46, 0, 0, 7); g.fill();
      if (f === "trapped") { g.fillStyle = "#fff"; g.beginPath(); g.arc(0, 4, 9, 0, 7); g.fill(); }           // her tiny pupils inside it
      else { g.fillStyle = "rgba(255,255,255,0.85)"; g.beginPath(); g.ellipse(-18, -14, 12, 8, -0.4, 0, 7); g.fill(); }
      g.restore();
    };
    eye(430, 0.28); eye(594, -0.28);
    g.fillStyle = "#2a2230"; g.fillRect(500, 298, 6, 18); g.fillRect(518, 298, 6, 18);                      // nose slits
    g.strokeStyle = "#1a1420"; g.fillStyle = "#120c16"; g.lineWidth = 7;
    if (f === "hunt" || f === "breath") { // the too-wide stitched smile it always wears
      g.beginPath(); g.moveTo(380, 322); g.quadraticCurveTo(512, 400, 644, 322); g.stroke();
      for (let i = 1; i < 12; i++) { const t = i / 12, x = 380 + 264 * t, y = 322 + 4 * 78 * t * (1 - t) * 0.5 * 2; g.beginPath(); g.moveTo(x - 4, y - 16); g.lineTo(x + 4, y + 16); g.stroke(); }
    }
    if (f === "breath") { g.beginPath(); g.ellipse(512, 365, 24, 30, 0, 0, 7); g.fill(); }
    if (f === "grin" || f === "void") {
      g.beginPath(); g.moveTo(360, 320); g.quadraticCurveTo(512, 440, 664, 320); g.quadraticCurveTo(512, 390, 360, 320); g.fill();
      if (f === "grin") { g.fillStyle = "#eeeae0"; for (let i = 0; i < 13; i++) { const x = 388 + i * 20; g.fillRect(x, 336 + Math.sin((i / 12) * Math.PI) * 30, 12, 16); } }
    }
    if (f === "trapped") {
      g.beginPath(); g.ellipse(512, 362, 46, 38, 0, 0, 7); g.fill();
      g.strokeStyle = "rgba(120,170,230,0.9)"; g.lineWidth = 8; for (const x of [430, 594]) { g.beginPath(); g.moveTo(x, 292); g.lineTo(x + 6, 380); g.stroke(); }
    }
  });
  faceTex.set(f, t); return t;
};

const smooth = (c: string) => new THREE.MeshLambertMaterial({ color: c });

export class Under {
  headMat: THREE.MeshLambertMaterial;
  fingers: THREE.Group[] = [];
  eyePos: THREE.Vector3[] = [new THREE.Vector3(-0.45, 0.78, 0.92), new THREE.Vector3(0.45, 0.78, 0.92)];
  constructor(g: { hips: THREE.Group; head: THREE.Group; armL: THREE.Group; armR: THREE.Group; legL: THREE.Group; legR: THREE.Group }) {
    const sk = smooth(SKIN), dk = smooth("#3b3444");
    // thin torso (ribbed) + shoulders
    const tor = new THREE.Mesh(new THREE.CapsuleGeometry(0.55, 1.5, 6, 16), dk); tor.position.set(0, 3.0, 0); tor.scale.set(1, 1, 0.7); g.hips.add(tor);
    const sh = new THREE.Mesh(new THREE.CapsuleGeometry(0.3, 1.5, 4, 12), dk); sh.rotation.z = Math.PI / 2; sh.position.set(0, 3.85, 0); g.hips.add(sh);
    const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.22, 0.6, 12), sk); neck.position.set(0, 4.1, 0); g.hips.add(neck);
    // head: smooth porcelain sphere, 1.5x an R6 head, face painted (expression = texture swap)
    this.headMat = new THREE.MeshLambertMaterial({ map: paintFace("hunt") });
    const hg = new THREE.SphereGeometry(1.0, 48, 32); hg.rotateY(-Math.PI / 2);   // texture u 0.5 faces +z
    const hd = new THREE.Mesh(hg, this.headMat); hd.scale.set(0.95, 1.1, 0.98); hd.position.set(0, 0.75, 0.05); g.head.add(hd);
    const hr = new THREE.Mesh(hairGeometry({ style: "long", color: "#0d0b10", seed: 21, noFringe: true }), hairMaterial("#0d0b10"));
    hr.scale.set(1.45, 1.6, 1.45); hr.position.set(0, -0.2, -0.22); g.head.add(hr);   // lank black hair, longer than the head
    // very long thin arms, big hands, four long fingers (pivots: template shoulders)
    for (const [arm, s] of [[g.armL, -1], [g.armR, 1]] as const) {
      arm.position.x = 1.05 * s;
      const up = new THREE.Mesh(new THREE.CapsuleGeometry(0.17, 2.6, 4, 12), sk); up.position.y = -1.45; arm.add(up);
      const hand = new THREE.Mesh(new THREE.SphereGeometry(0.3, 16, 12), sk); hand.scale.set(1, 0.7, 0.6); hand.position.y = -3.05; arm.add(hand);
      for (let i = 0; i < 4; i++) {
        const fg = new THREE.Group(); fg.position.set((i - 1.5) * 0.15, -3.2, 0.05); fg.rotation.z = (i - 1.5) * 0.12; fg.rotation.x = 0.35; arm.add(fg); this.fingers.push(fg);
        const f1 = new THREE.Mesh(new THREE.CapsuleGeometry(0.05, 0.7, 3, 8), sk); f1.position.y = -0.38; fg.add(f1);
        const f2 = new THREE.Mesh(new THREE.CapsuleGeometry(0.045, 0.45, 3, 8), sk); f2.position.set(0, -0.82, 0.14); f2.rotation.x = 0.7; fg.add(f2);
      }
    }
    for (const [leg, s] of [[g.legL, -1], [g.legR, 1]] as const) {
      leg.position.x = 0.32 * s;
      const l = new THREE.Mesh(new THREE.CapsuleGeometry(0.2, 1.7, 4, 12), dk); l.position.y = -1.0; leg.add(l);
    }
    for (const o of [g.hips, g.head, g.armL, g.armR, g.legL, g.legR]) o.traverse((m) => { if ((m as THREE.Mesh).isMesh) m.castShadow = true; });
  }
  /** finger creep: 0 = straight, 1 = curled into the floor; phase offsets make them move one after another */
  curl(t: number, f = 0) { this.fingers.forEach((g, i) => { g.rotation.x = 0.35 + 0.9 * t + 0.25 * Math.sin(f * 0.18 + i * 0.9) * t; }); }
  /** template/R6 expression names -> entity faces */
  setFace(e: string) {
    const f: Face = e === "terrified" || e === "panic" || e === "scream" ? "trapped" : e === "grin" || e === "smile" ? "grin" : e === "shock" ? "breath" : e === "void" ? "void" : "hunt";
    const t = paintFace(f);
    if (this.headMat.map !== t) { this.headMat.map = t; this.headMat.needsUpdate = true; }
  }
}
