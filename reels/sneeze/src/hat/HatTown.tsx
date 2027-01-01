// "The Hat Town": 42 s vertical short. One three.js world posed per frame by the Director (story.ts).
import React, { useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { World, SKY_HOR } from "./world";
import { Director, FLASH_AT } from "./story";
import { loadCast } from "./r6";

const CAST = ["kid", "mom", "rman", "rwoman", "rgirl", "rboy"];
let ready = false;
loadCast(CAST, () => { ready = true; });

const Inner: React.FC = () => {
  const f = useCurrentFrame();
  const { camera, scene, gl } = useThree();
  const dir = useMemo(() => {
    gl.toneMapping = THREE.NeutralToneMapping;
    gl.shadowMap.type = THREE.PCFSoftShadowMap;
    scene.fog = new THREE.Fog(SKY_HOR, 70, 320);
    const d = new Director(new World());
    // APPROVED SOFT FACIAL LIGHTING (CLAUDE.md, locked 2026-12-31): camera-riding shadowless soft key 0xfff4e8 x1.1,
    // offset +1.2 up / -0.8 right / -1.0 back (metres; x 1/0.254 studs), aimed 4 m ahead; ambient floor 1.25
    const fill = new THREE.DirectionalLight(0xfff4e8, 1.1); fill.castShadow = false;
    d.w.root.add(fill); d.w.root.add(fill.target);
    (d as any).fill = fill;
    return d;
  }, [gl, scene]);
  dir.update(f, camera as THREE.PerspectiveCamera);
  const fill = (dir as any).fill as THREE.DirectionalLight, S = 1 / 0.254;
  camera.updateMatrixWorld(true);   // v10 fix: the key used last frame's camera (wrong light on every cut and in stills)
  const m = camera.matrixWorld, fw = new THREE.Vector3(), up = new THREE.Vector3(), rt = new THREE.Vector3();
  m.extractBasis(rt, up, fw); fw.negate();
  fill.position.copy(camera.position).addScaledVector(up, 1.2 * S).addScaledVector(rt, -0.8 * S).addScaledVector(fw, -1.0 * S);
  fill.target.position.copy(camera.position).addScaledVector(fw, 4 * S);
  dir.w.hemi.intensity = Math.max(dir.w.hemi.intensity, 1.25);
  return <primitive object={dir.w.root} dispose={null} />;
};

export const HatTown: React.FC = () => {
  const f = useCurrentFrame();
  if (!ready) return <AbsoluteFill style={{ background: SKY_HOR }} />;
  const flash = f >= FLASH_AT && f < FLASH_AT + 4 ? [0.9, 0.65, 0.4, 0.15][f - FLASH_AT] : 0;
  return (
    <AbsoluteFill style={{ background: SKY_HOR }}>
      <ThreeCanvas width={1080} height={1920} dpr={typeof window !== "undefined" ? window.devicePixelRatio : 1} shadows gl={{ antialias: true, preserveDrawingBuffer: true }} camera={{ fov: 50, near: 0.2, far: 1500 }}>
        <Inner />
      </ThreeCanvas>
      {flash > 0 && <AbsoluteFill style={{ background: "#ffffff", opacity: flash }} />}
    </AbsoluteFill>
  );
};
