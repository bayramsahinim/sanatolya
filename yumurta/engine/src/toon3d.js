// toon3d.js — a real 3D egg-head (prototype), a drop-in for Toon: show/hide/place/draw/castFrom/hand/toWorld.
// Toon-shaded (3 tones), on layer 0 so the world ink pass outlines it like the sets. Same look keys as Toon
// (cloth, hairStyle, hairColor, height); same pose keys (expr, look, armL/armR [deg from down, bend], tilt, bob).
import * as THREE from 'three';

let GRAD = null;
function gradient() {
  if (GRAD) return GRAD;
  const d = new Uint8Array([90, 90, 90, 255, 175, 175, 175, 255, 255, 255, 255, 255]);
  GRAD = new THREE.DataTexture(d, 3, 1, THREE.RGBAFormat); GRAD.minFilter = GRAD.magFilter = THREE.NearestFilter; GRAD.needsUpdate = true;
  return GRAD;
}
const toon = c => new THREE.MeshToonMaterial({ color: c, gradientMap: gradient() });
const HULL = new THREE.MeshBasicMaterial({ color: '#1a1418', side: THREE.BackSide });
const INK = '#1a1418';

export class Egg3D {
  constructor(L, scene) {
    this.L = L; const s = (L.height || 1.95) / 1.8; this.s = s;
    const g = this.mesh = new THREE.Group(); scene.add(g);
    const root = this.root = new THREE.Group(); g.add(root); root.scale.setScalar(s);
    const ink = new THREE.MeshBasicMaterial({ color: INK }), skin = toon('#ffffff'), cloth = toon(L.cloth || '#4a7ad8'), hair = toon(L.hairColor || '#3a2a24');
    const add = (par, geo, mat, x, y, z, sc) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); if (sc) m.scale.set(...sc); m.castShadow = true; par.add(m); return m; };
    const hull = (m, k = .022) => { const h = new THREE.Mesh(m.geometry, HULL); h.scale.setScalar(1 + k / .2); m.add(h); return m; };   // the bold toon outline
    // legs and feet
    for (const sx of [-1, 1]) { add(root, new THREE.CylinderGeometry(.02, .02, .62, 8), ink, sx * .07, .31, 0); add(root, new THREE.SphereGeometry(.045, 12, 8), ink, sx * .07, .03, .03, [1, .6, 1.5]); }
    // body: a pill
    this.body = new THREE.Group(); root.add(this.body); this.body.position.y = .6;
    hull(add(this.body, new THREE.CapsuleGeometry(.16, .3, 8, 20), cloth, 0, .3, 0, [1, 1, .72]), .016);
    // arms on shoulder pivots
    this.arms = [-1, 1].map(sx => { const p = new THREE.Group(); this.body.add(p); p.position.set(sx * .15, .5, 0);
      add(p, new THREE.CylinderGeometry(.018, .018, .44, 8), ink, 0, -.22, 0); const h = add(p, new THREE.SphereGeometry(.05, 14, 10), ink, 0, -.45, 0); p.userData.hand = h; return p; });
    // head
    this.head = new THREE.Group(); this.body.add(this.head); this.head.position.y = .86;
    const HS = [1.08, .94, .92]; this.HS = HS; this.R = .3;
    hull(add(this.head, new THREE.SphereGeometry(this.R, 40, 28), skin, 0, 0, 0, HS), .012);
    const st = L.hairStyle || 'crop';
    const cap = add(this.head, new THREE.SphereGeometry(this.R * 1.03, 40, 16, 0, Math.PI * 2, 0, st === 'long' ? 1.25 : 1.0), hair, 0, .005, 0, HS);
    cap.rotation.x = .22; hull(cap, .01);
    if (st === 'bun') hull(add(this.head, new THREE.SphereGeometry(.1, 18, 12), hair, 0, .31, -.04), .02);
    if (st === 'long') add(this.head, new THREE.CapsuleGeometry(.2, .3, 6, 16), hair, 0, -.18, -.14, [1.35, 1, .5]);
    // face parts: placed on the head's surface
    const on = (dx, dy) => { const v = new THREE.Vector3(dx, dy, Math.sqrt(Math.max(0, 1 - dx * dx - dy * dy))); return new THREE.Vector3(v.x * this.R * HS[0], v.y * this.R * HS[1], v.z * this.R * HS[2]); };
    this.on = on;
    this.eyes = [-1, 1].map(sx => { const p = on(sx * .32, .12); const e = add(this.head, new THREE.SphereGeometry(.045, 16, 12), ink, p.x, p.y, p.z, [.85, 1.1, .35]);
      const hl = add(e, new THREE.SphereGeometry(.014, 8, 6), new THREE.MeshBasicMaterial({ color: '#ffffff' }), .015, .02, .03); hl.castShadow = false; return e; });
    this.brows = [-1, 1].map(sx => { const p = on(sx * .32, .34); return add(this.head, new THREE.BoxGeometry(.1, .018, .02), ink, p.x, p.y, p.z); });
    const mp = on(0, -.22);
    this.smile = add(this.head, new THREE.TorusGeometry(.06, .011, 6, 20, Math.PI), ink, mp.x, mp.y + .03, mp.z); this.smile.rotation.z = Math.PI;
    this.oMouth = add(this.head, new THREE.SphereGeometry(.035, 14, 10), new THREE.MeshBasicMaterial({ color: '#2a0a10' }), mp.x, mp.y, mp.z, [1, 1.2, .4]);
    this.flat = add(this.head, new THREE.BoxGeometry(.09, .014, .02), ink, mp.x, mp.y, mp.z);
    g.traverse(o => { o.layers.set(0); });
    this.hands = null; g.visible = false;
  }
  show() { this.mesh.visible = true; }
  hide() { this.mesh.visible = false; }
  place(x, y, z, cam, tint, scale = 1, pitch = 0) {
    this.mesh.position.set(x, y, z); this.mesh.scale.setScalar(scale);
    this.yaw = Math.atan2(cam.position.x - x, cam.position.z - z) * .8; this.mesh.rotation.set(0, this.yaw, 0);
  }
  draw(p = {}) {
    const deg = Math.PI / 180, e = p.expr || 'neutral';
    const [aL, aR] = [p.armL || [20, 10], p.armR || [20, 10]];
    this.arms[0].rotation.z = -aL[0] * deg; this.arms[1].rotation.z = aR[0] * deg;
    this.arms[0].rotation.x = this.arms[1].rotation.x = 0;
    this.body.rotation.z = -(p.tilt || 0) * deg * .6; this.body.position.y = .6 + (p.bob || 0) * .002;
    this.head.rotation.y = (p.look || 0) * .5; this.head.rotation.x = -(p.lookY || 0) * .3;
    const half = /smug|focused|angry/.test(e), big = /surprised/.test(e);
    for (const ey of this.eyes) ey.scale.set(big ? 1.1 : .85, half ? .55 : big ? 1.35 : 1.1, .35);
    const bt = e === 'angry' ? .35 : /worried|surprised/.test(e) ? -.3 : e === 'smug' ? .12 : 0;
    this.brows.forEach((b, i) => { b.rotation.z = (i ? -1 : 1) * bt; b.position.y = this.on(0, .34).y + (big ? .03 : 0); });
    this.smile.visible = /smile|grin|smug|neutral|focused/.test(e) && e !== 'neutral' && e !== 'focused';
    this.smile.rotation.z = Math.PI; this.smile.scale.setScalar(e === 'grin' ? 1.3 : e === 'smug' ? .8 : 1);
    this.oMouth.visible = big; this.flat.visible = /neutral|focused|worried|angry/.test(e);
    this.flat.rotation.z = e === 'worried' ? .2 : 0;
    this.mesh.updateMatrixWorld(true);
  }
  castFrom() {}
  hand(side) { const h = this.arms[side < 0 ? 0 : 1].userData.hand; return h.getWorldPosition(new THREE.Vector3()); }
  toWorld(dx = 0, dy = 0) { return this.head.getWorldPosition(new THREE.Vector3()).add(new THREE.Vector3(0, -dy * .002, 0)); }
}
