// toonworld.js — the reference look (Dec 2026, measured on the user's reference Shorts: mean brightness 0.56-0.72,
// flat cel shading, a thick dark outline on every object, bright cheerful colours, no vignette, no contact shadows).
//   toonify(scene): every Lambert material in the world becomes a MeshToonMaterial with a 3-step ramp
//                   (shadow / mid / lit), keeping its colour and texture. Call it at the end of setup().
//   REF_LOOK: the post settings that go with it; spread it into the look you return from frame().
import * as THREE from 'three';

function ramp(steps) {
  const d = new Uint8Array(steps.length * 4);
  steps.forEach((v, i) => { const c = Math.round(v * 255); d.set([c, c, c, 255], i * 4); });
  const t = new THREE.DataTexture(d, steps.length, 1, THREE.RGBAFormat);
  t.minFilter = t.magFilter = THREE.NearestFilter; t.generateMipmaps = false; t.needsUpdate = true; return t;
}
export function toonify(scene, { steps = [.62, .84, 1], skip = () => false } = {}) {
  const grad = ramp(steps), cache = new Map();
  scene.traverse(o => {
    if (!o.isMesh || skip(o)) return;
    const m = o.material; if (!m || !m.isMeshLambertMaterial) return;
    if (!cache.has(m)) {
      const t = new THREE.MeshToonMaterial({ color: m.color, map: m.map, gradientMap: grad, transparent: m.transparent, opacity: m.opacity, side: m.side });
      cache.set(m, t);
    }
    o.material = cache.get(m);
  });
  return cache.size;
}
export const REF_LOOK = { sat: 1.14, lift: [.02, .02, .03], bloom: .35, vignette: .06, contrast: 1.03, ao: 0, ink: 1.0, tint: [1, 1, 1] };
