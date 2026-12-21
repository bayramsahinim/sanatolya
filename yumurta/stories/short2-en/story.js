// 3 MORE secret advantages of being short (English) — the sequel to short-en (130K views), same two kids.
// Hook: the bus. He is folded up in the front seat, knees at his chin; she sleeps stretched out across two seats.
// 01 the bus (fold like a lawn chair / full bed mode), 02 hide and seek (his head sticks out over the curtain rod; she
// is in the laundry basket, never found), 03 bunk beds (he sits up and bonks his head on the top bunk; she sits up with
// room to spare), and the call to share. Only the caption is text on screen; the rest is graphics.
// Sets: BUS (x = 0), ROOM (x = 100, hide and seek), BUNK (x = 200). Every cue is pinned to a word of voice/words.json.
import * as THREE from 'three';
import { stoneTex, woodTex, painted, flat, rng, D, shade } from '/engine/src/paint.js';
import { Toon, blinkAt } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { Smoke, glow } from '/engine/src/fx.js';

export const NAME = 'short2-en';
export const FPS = 30;
export let DUR = 25;
export const CUES = [];
export const CAPTION = { font: '"Poppins", "Arial Black", sans-serif', size: 60, weight: 800, stroke: .13, shadow: .25, y: .7, mode: 'phrase', maxChars: 22 };

const S = smoother;
const ramp = (t, a, b) => S((t - a) / (b - a));
const lin = (t, a, b) => Math.max(0, Math.min(1, (t - a) / (b - a)));
const lerp = (a, b, k) => a + (b - a) * k;
const V = (...a) => new THREE.Vector3(...a);
const HDR = (r, g, b) => new THREE.Color().setRGB(r, g, b);

let C, W;
const cast = {}, sets = {}, dyn = {};
const SETX = { bus: 0, room: 100, bunk: 200 };
const BU = SETX.bus, RM = SETX.room, BK = SETX.bunk;

function wordTimes(words) {
  const norm = s => s.toLowerCase().replace(/[^a-z0-9]/g, '');
  return (w, n = 1) => { let k = 0; for (const x of words) if (norm(x.word) === norm(w) && ++k === n) return x.start; throw new Error('word not found: ' + w + ' #' + n); };
}
function shadows(g) {
  g.traverse(o => {
    if (!o.isMesh || o.isInstancedMesh) return;
    if (o.material.isMeshLambertMaterial) o.receiveShadow = true;
    if (/Box|Cylinder|Extrude|Lathe|Torus|Sphere|Cone/.test(o.geometry.type) && !o.userData.noShadow) o.castShadow = true;
  });
}
function cvs(w2, h2) { const c = document.createElement('canvas'); c.width = w2; c.height = h2; return [c, c.getContext('2d')]; }
function ctex(c, rep = [1, 1]) { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); return t; }
const box = (g, sx, sy, sz, x, y, z, mat, r = [0, 0, 0]) => { const m = new THREE.Mesh(new THREE.BoxGeometry(sx, sy, sz), mat); m.position.set(x, y, z); m.rotation.set(...r); g.add(m); return m; };
const cyl = (g, r0, r1, h, x, y, z, mat, r = [0, 0, 0], seg = 20) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(r0, r1, h, seg), mat); m.position.set(x, y, z); m.rotation.set(...r); g.add(m); return m; };
const ball = (g, r, x, y, z, mat, s = [1, 1, 1]) => { const m = new THREE.Mesh(new THREE.SphereGeometry(r, 24, 16), mat); m.position.set(x, y, z); m.scale.set(...s); g.add(m); return m; };
const plane = (g, w2, h2, x, y, z, mat, ry = 0) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w2, h2), mat); m.position.set(x, y, z); m.rotation.y = ry; g.add(m); return m; };
const lamp = (g, geo, x, y, z, col) => { const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: col })); m.position.set(x, y, z); m.layers.set(1); m.userData.noShadow = true; g.add(m); return m; };
function spot(L, col, k, pos, tgt, ang = .6, size = 2048) {
  const s = new THREE.SpotLight(col, k / 10, 0, ang, .6, 0); s.position.set(...pos); s.target.position.set(...tgt);
  s.castShadow = true; s.shadow.mapSize.set(size, size); s.shadow.bias = -.0004; s.shadow.normalBias = .02; s.shadow.radius = 3; L.add(s); L.add(s.target); return s;
}
const rigOf = (scene, name) => { const L = new THREE.Group(); scene.add(L); (dyn.rigs ||= {})[name] = L; return L; };

// ---------------------------------------------------------------- painted textures
function sceneryTex() {             // what rolls past the bus windows: sky, clouds, green hills, trees, little houses
  const [c, g] = cvs(2048, 512); const gr = g.createLinearGradient(0, 0, 0, 512); gr.addColorStop(0, '#6ac4f4'); gr.addColorStop(.6, '#bfe8ff'); g.fillStyle = gr; g.fillRect(0, 0, 2048, 512);
  const R = rng(4); g.fillStyle = '#ffffff'; for (let i = 0; i < 9; i++) { const x = R() * 2048, y = 50 + R() * 110; for (let k = 0; k < 4; k++) { g.beginPath(); g.arc(x + k * 34, y + (k % 2) * 10, 30, 0, 6.29); g.fill(); } }
  g.fillStyle = '#7ac85a'; g.beginPath(); g.moveTo(0, 512); for (let x = 0; x <= 2048; x += 32) g.lineTo(x, 300 + Math.sin(x / 180) * 40 + Math.sin(x / 70) * 12); g.lineTo(2048, 512); g.fill();
  for (let i = 0; i < 14; i++) { const x = R() * 2048, y = 330 + R() * 60; g.fillStyle = '#7a5a3a'; g.fillRect(x - 6, y, 12, 50); g.fillStyle = ['#3a9a4a', '#4aaa5a', '#2a8a4a'][i % 3]; g.beginPath(); g.arc(x, y, 38, 0, 6.29); g.fill(); }
  for (let i = 0; i < 6; i++) { const x = 150 + i * 330 + R() * 80, y = 360; g.fillStyle = ['#f4d890', '#f0a8a0', '#a8d0f0'][i % 3]; g.fillRect(x, y, 90, 70); g.fillStyle = '#d8503a'; g.beginPath(); g.moveTo(x - 12, y); g.lineTo(x + 45, y - 44); g.lineTo(x + 102, y); g.fill(); g.fillStyle = '#5a3a2a'; g.fillRect(x + 35, y + 30, 22, 40); }
  g.fillStyle = '#8a8a90'; g.fillRect(0, 470, 2048, 42);
  return ctex(c);
}
function seatTex() {                // the bus seats: blue moquette with little coloured confetti
  const [c, g] = cvs(256, 256), base = '#3a5ab8'; g.fillStyle = base; g.fillRect(0, 0, 256, 256);
  const R = rng(3); for (let i = 0; i < 120; i++) { g.fillStyle = ['#f4c040', '#e8484a', '#5ad0e8', '#ffffff'][i % 4]; g.fillRect(R() * 256, R() * 256, 8, 3); }
  return ctex(c, [2, 2]);
}
function curtainTex() {             // a pink curtain: soft vertical folds and a small dot print
  const [c, g] = cvs(512, 512), base = '#f08aa8'; g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  for (let x = 0; x < 512; x += 64) { const gr = g.createLinearGradient(x, 0, x + 64, 0); gr.addColorStop(0, shade(base, .78)); gr.addColorStop(.5, shade(base, 1.12)); gr.addColorStop(1, shade(base, .78)); g.fillStyle = gr; g.fillRect(x, 0, 64, 512); }
  g.fillStyle = 'rgba(255,255,255,.55)'; for (let y = 16; y < 512; y += 40) for (let x = (y / 40 % 2) * 20 + 10; x < 512; x += 40) { g.beginPath(); g.arc(x, y, 5, 0, 6.29); g.fill(); }
  return ctex(c);
}
function wickerTex() {
  const [c, g] = cvs(256, 256), base = '#d8a860'; g.fillStyle = base; g.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 256; y += 16) for (let x = 0; x < 256; x += 32) { const o = (y / 16 % 2) * 16; g.fillStyle = shade(base, 1.12); g.fillRect(x + o, y + 2, 26, 11); g.strokeStyle = shade(base, .6); g.lineWidth = 2; g.strokeRect(x + o, y + 2, 26, 11); }
  return ctex(c, [4, 2]);
}
function wallpaperTex(base, dot) {
  const [c, g] = cvs(256, 256); g.fillStyle = base; g.fillRect(0, 0, 256, 256);
  g.fillStyle = dot; for (let y = 0; y < 256; y += 64) for (let x = (y / 64 % 2) * 32; x < 256; x += 64) { g.beginPath(); g.arc(x + 16, y + 16, 7, 0, 6.29); g.fill(); }
  return ctex(c, [10, 4]);
}
function quiltTex(base) {
  const [c, g] = cvs(256, 256); g.fillStyle = base; g.fillRect(0, 0, 256, 256);
  g.strokeStyle = shade(base, .75); g.lineWidth = 4; for (let k = -256; k <= 512; k += 64) { g.beginPath(); g.moveTo(k, 0); g.lineTo(k + 256, 256); g.stroke(); g.beginPath(); g.moveTo(k, 256); g.lineTo(k + 256, 0); g.stroke(); }
  g.fillStyle = 'rgba(255,255,255,.6)'; for (let y = 0; y <= 256; y += 64) for (let x = 0; x <= 256; x += 64) { g.beginPath(); g.arc(x + 32, y, 6, 0, 6.29); g.fill(); }
  return ctex(c, [2, 1]);
}
function pictureTex(kind) {
  const [c, g] = cvs(256, 200); g.fillStyle = kind ? '#bfe4f4' : '#f8e0a8'; g.fillRect(0, 0, 256, 200);
  if (kind) { g.fillStyle = '#4a9a5a'; g.beginPath(); g.moveTo(0, 200); g.lineTo(90, 90); g.lineTo(170, 200); g.fill(); g.fillStyle = '#6ab86a'; g.beginPath(); g.moveTo(90, 200); g.lineTo(190, 110); g.lineTo(256, 200); g.fill(); g.fillStyle = '#ffd23a'; g.beginPath(); g.arc(200, 50, 26, 0, 6.29); g.fill(); }
  else { g.fillStyle = '#e8483a'; g.beginPath(); g.arc(90, 100, 44, 0, 6.29); g.fill(); g.fillStyle = '#3a8ae8'; g.fillRect(140, 60, 70, 80); }
  g.strokeStyle = '#6a4a2a'; g.lineWidth = 16; g.strokeRect(0, 0, 256, 200); return ctex(c);
}

// ---------------------------------------------------------------- BUS (x = 0): the front of the bus, looking back
// Seats face the camera (+z). He sits in the right front seat behind the driver's partition; she lies across the left
// front double seat. The scenery rolls past the windows.
const SEAT_TOP = .55;
const TALLSEAT = V(BU + .52, 0, -.1), SHORTSEAT = V(BU - .72, 0, -.1);
function seatRow(g, x, z, mat) {      // a double seat facing +z: cushion, back, frame
  box(g, 1.0, .14, .48, x, SEAT_TOP - .07, z, mat); box(g, 1.0, .72, .12, x, SEAT_TOP + .3, z - .26, mat, [-.08, 0, 0]);
  box(g, 1.02, .05, .14, x, SEAT_TOP + .68, z - .29, flat('#d8d8e0'));
  box(g, .9, .4, .06, x, .2, z, flat('#5a5a68'));
}
function buildBus(scene) {
  const X = BU, g = new THREE.Group(); scene.add(g);
  box(g, 3.2, .1, 10, X, -.05, -2.5, flat('#5a6a7a'));
  box(g, .7, .012, 10, X, .006, -2.5, flat('#e8c04a'));                       // the yellow aisle strip
  const lower = flat('#f2ead8'), upper = flat('#f2ead8');
  dyn.scenery = sceneryTex(); dyn.scenery.repeat.set(1, 1);
  for (const s of [-1, 1]) {
    plane(g, 10, 1.0, X + s * 1.5, .5, -2.5, lower, -s * Math.PI / 2);
    plane(g, 10, .7, X + s * 1.5, 2.15, -2.5, upper, -s * Math.PI / 2);
    const out = plane(g, 10, .9, X + s * 1.55, 1.45, -2.5, new THREE.MeshBasicMaterial({ map: dyn.scenery, color: HDR(1.15, 1.15, 1.15) }), -s * Math.PI / 2); out.layers.set(1); out.userData.noShadow = true;
    for (let z = .6; z > -7; z -= 1.1) box(g, .06, .95, .08, X + s * 1.47, 1.45, z, flat('#c8ccd4'));      // the window pillars
    box(g, .1, .06, 10, X + s * 1.45, 1.0, -2.5, flat('#c8ccd4')); box(g, .1, .06, 10, X + s * 1.45, 1.92, -2.5, flat('#c8ccd4'));
  }
  box(g, 3.2, .1, 10, X, 2.5, -2.5, flat('#e8e4dc'));
  for (let z = .2; z > -6; z -= 1.4) lamp(g, new THREE.BoxGeometry(.5, .04, .9), X, 2.44, z, HDR(2.4, 2.3, 2.0));
  // the rows of seats, both sides
  const mat = painted(seatTex());
  for (let k = 0; k < 6; k++) for (const s of [-1, 1]) seatRow(g, X + s * .78, -.1 - k * .95, mat);
  // the yellow grab poles and the rail along the ceiling
  for (const [x, z] of [[-.32, .4], [.32, -1.05], [-.32, -2.0], [.32, -3.0]]) cyl(g, .025, .025, 2.45, X + x, 1.22, z, flat('#f4c430'), [0, 0, 0], 10);
  for (const s of [-1, 1]) cyl(g, .02, .02, 10, X + s * .5, 2.2, -2.5, flat('#f4c430'), [Math.PI / 2, 0, 0], 8);
  // the driver's partition in front of his seat: his knees jam against it
  box(g, 1.0, .84, .06, X + .78, .42, .32, flat('#8a9ab0')); box(g, 1.02, .06, .1, X + .78, .86, .32, flat('#f4c430'));
  // a STOP button and a little poster on the partition back, a bag on the floor
  box(g, .1, .1, .04, X + .5, .7, .35, flat('#e8483a'));
  box(g, .32, .26, .22, X - .2, .13, -1.2, flat('#e8984a'));
  const L = rigOf(scene, 'bus');
  L.add(new THREE.HemisphereLight('#fff4e0', '#7a6a5a', 1.6));
  spot(L, '#fff0d8', 22, [X + .3, 2.35, 1.6], [X, .5, -.5], .95);
  spot(L, '#d8ecff', 14, [X - 2.2, 1.6, -.6], [X + .5, .6, -.4], .8, 1024);
  for (const z of [.2, -1.2]) { const p = new THREE.PointLight('#fff0d8', 2.0, 6, 1.3); p.position.set(X, 2.3, z); L.add(p); }
  sets.bus = { g }; shadows(g);
}

// ---------------------------------------------------------------- ROOM (x = 100): hide and seek
const CURT = { x: RM - .9, z: -2.15, rod: 1.55, w: 1.1 }, HIDER = V(RM - .9, 0, -2.32);
const BASKET = V(RM + 1.0, 0, -1.55), BR = .32, BH = .58;
function buildRoom(scene) {
  const X = RM, g = new THREE.Group(); scene.add(g);
  box(g, 10, .1, 9, X, -.05, 0, painted(woodTex({ base: '#c8945a', rep: [6, 5] })));
  const paper = painted(wallpaperTex('#9ad4c0', '#c4ecdc'));
  plane(g, 10, 3.2, X, 1.6, -2.5, paper); plane(g, 9, 3.2, X - 3, 1.6, 0, paper, Math.PI / 2); plane(g, 9, 3.2, X + 3, 1.6, 0, paper, -Math.PI / 2);
  box(g, 10, .14, .05, X, .07, -2.47, flat('#f4f0e6'));
  box(g, 10, .2, 9, X, 3.2, 0, flat('#f4f0e6'));
  // the window behind the curtain, the rod, two curtain panels drawn shut
  const view = plane(g, 1.0, .95, CURT.x, 1.0, -2.46, new THREE.MeshBasicMaterial({ color: HDR(1.6, 1.9, 2.2) })); view.layers.set(1); view.userData.noShadow = true;
  box(g, 1.1, 1.05, .04, CURT.x, 1.0, -2.48, flat('#f4f0e6'));
  cyl(g, .025, .025, CURT.w + .3, CURT.x, CURT.rod, CURT.z, flat('#8a5a34'), [0, 0, Math.PI / 2], 10);
  for (const s of [-1, 1]) ball(g, .045, CURT.x + s * (CURT.w / 2 + .15), CURT.rod, CURT.z, flat('#8a5a34'));
  const cm = new THREE.MeshLambertMaterial({ map: curtainTex(), side: THREE.DoubleSide });
  for (const s of [-1, 1]) { const p = plane(g, CURT.w / 2 + .04, CURT.rod - .14, CURT.x + s * CURT.w / 4, (CURT.rod + .14) / 2, CURT.z + s * .005, cm); p.userData.noShadow = true; }
  // the laundry basket (wicker) with a lid that lifts, a sock hanging over the edge
  const wk = painted(wickerTex());
  const bs = new THREE.Mesh(new THREE.CylinderGeometry(BR, BR * .88, BH, 28, 1, true), new THREE.MeshLambertMaterial({ map: wk.map, side: THREE.DoubleSide })); bs.position.set(BASKET.x, BH / 2, BASKET.z); g.add(bs);
  cyl(g, BR * .88, BR * .88, .02, BASKET.x, .01, BASKET.z, flat('#a87840'), [0, 0, 0], 28);
  const rimR = new THREE.Mesh(new THREE.TorusGeometry(BR, .025, 8, 28), flat('#b8884a')); rimR.rotation.x = Math.PI / 2; rimR.position.set(BASKET.x, BH, BASKET.z); g.add(rimR);
  dyn.lid = new THREE.Group(); g.add(dyn.lid); dyn.lid.position.set(BASKET.x, BH + .02, BASKET.z);
  cyl(dyn.lid, BR + .03, BR + .03, .05, 0, 0, 0, wk, [0, 0, 0], 28); ball(dyn.lid, .05, 0, .05, 0, flat('#8a5a34'));
  dyn.sock = box(g, .08, .2, .03, BASKET.x + .2, BH - .05, BASKET.z + .26, flat('#e8483a'), [0, 0, .3]);
  // a sofa, a lamp, a plant, pictures, a rug
  const sof = flat('#e8984a'); box(g, 1.8, .45, .8, X + .2, .3, -2.05, sof); box(g, 1.8, .55, .2, X + .2, .7, -2.4, sof); for (const s of [-1, 1]) box(g, .2, .6, .8, X + .2 + s * .95, .4, -2.05, shade ? flat('#d8803a') : sof);
  ball(g, .2, X - .2, .62, -2.05, flat('#f4d84a'), [1, .7, .5]); ball(g, .2, X + .6, .62, -2.05, flat('#5ab8e8'), [1, .7, .5]);
  plane(g, .6, .46, X + .2, 1.75, -2.46, new THREE.MeshLambertMaterial({ map: pictureTex(1) })); plane(g, .4, .32, X + 1.0, 1.65, -2.46, new THREE.MeshLambertMaterial({ map: pictureTex(0) }));
  cyl(g, .18, .14, .34, X - 2.0, .17, -1.9, flat('#d8603a'), [0, 0, 0], 16); ball(g, .34, X - 2.0, .7, -1.9, flat('#4a9a5a'), [1, 1.4, 1]);
  cyl(g, .02, .02, 1.5, X + 1.8, .75, -2.2, flat('#3a3a40'), [0, 0, 0], 6); cyl(g, .16, .24, .26, X + 1.8, 1.55, -2.2, flat('#f4e0a8'), [0, 0, 0], 16);
  { const r = new THREE.Mesh(new THREE.CircleGeometry(1.2, 40), flat('#f4c8a0')); r.rotation.x = -Math.PI / 2; r.scale.set(1.4, .7, 1); r.position.set(X + .1, .006, -.9); r.userData.noShadow = true; g.add(r); }
  const L = rigOf(scene, 'room');
  L.add(new THREE.HemisphereLight('#fff8ec', '#9a7a60', 1.7));
  spot(L, '#fff0d8', 24, [X + 1.4, 2.9, 2.6], [X, .5, -1.6], .95);
  spot(L, '#d8ecff', 12, [X - 2.6, 2.4, 1.8], [X, .8, -1.8], .8, 1024);
  sets.room = { g }; shadows(g);
}

// ---------------------------------------------------------------- BUNK (x = 200): two bunk beds, morning
const MAT_TOP = .52;
const BUNKS = { tall: { x: BK - 1.15, w: 2.2 }, short: { x: BK + 1.15, w: 2.2 } }, BUNK_Z = -1.55, BUNK_D = .95;
function bunkBed(g, x, w, quilt, pillowCol) {
  const wood = flat('#c07a48'), grp = new THREE.Group(); g.add(grp);
  for (const dx of [-w / 2, w / 2]) for (const dz of [-BUNK_D / 2, BUNK_D / 2]) box(grp, .08, 2.2, .08, x + dx, 1.1, BUNK_Z + dz, wood);
  box(grp, w, .16, BUNK_D, x, MAT_TOP - .2, BUNK_Z, wood); box(grp, w - .04, .14, BUNK_D - .04, x, MAT_TOP - .07, BUNK_Z, flat('#f6f2ea'));
  const up = new THREE.Group(); grp.add(up);                                   // the top bunk: moved up and down in frame() to sit just over his head
  box(up, w + .04, .16, BUNK_D + .04, x, .08, BUNK_Z, wood); box(up, w - .04, .14, BUNK_D - .04, x, .22, BUNK_Z, flat('#f6f2ea'));
  box(up, w, .05, .04, x, .42, BUNK_Z + BUNK_D / 2, wood); box(up, w, .05, .04, x, .32, BUNK_Z + BUNK_D / 2, wood);
  box(up, w - .2, .12, BUNK_D - .1, x + .1, .34, BUNK_Z, painted(quiltTex(shade(quilt, .9))));
  for (const k of [0, 1, 2]) box(grp, .5, .04, .04, x + w / 2 - .3, .9 + k * .35, BUNK_Z + BUNK_D / 2 + .06, wood);        // the ladder rungs
  for (const s of [-1, 1]) box(grp, .04, 1.4, .04, x + w / 2 - .3 + s * .25, 1.2, BUNK_Z + BUNK_D / 2 + .06, wood);
  ball(grp, .26, x - w / 2 + .3, MAT_TOP + .08, BUNK_Z - .22, flat(pillowCol), [1, .4, .6]);
  const q = box(grp, w * .62, .14, BUNK_D + .06, x + w * .17, MAT_TOP + .07, BUNK_Z + .02, painted(quiltTex(quilt)));     // the blanket over the legs
  return { up, q };
}
function buildBunk(scene) {
  const X = BK, g = new THREE.Group(); scene.add(g);
  box(g, 10, .1, 9, X, -.05, 0, painted(woodTex({ base: '#b8865a', rep: [6, 5] })));
  const paper = painted(wallpaperTex('#f4d890', '#fbe8b8'));
  plane(g, 10, 3.6, X, 1.8, -2.2, paper); plane(g, 9, 3.6, X - 3.4, 1.8, 0, paper, Math.PI / 2); plane(g, 9, 3.6, X + 3.4, 1.8, 0, paper, -Math.PI / 2);
  box(g, 10, .2, 9, X, 3.6, 0, flat('#f8f4ec'));
  // the window between the beds, morning sun, a curtain each side
  const view = plane(g, .8, 1.0, X, 2.0, -2.17, new THREE.MeshBasicMaterial({ color: HDR(1.8, 1.9, 2.0) })); view.layers.set(1); view.userData.noShadow = true;
  box(g, .9, 1.1, .04, X, 2.0, -2.19, flat('#ffffff')); for (const s of [-1, 1]) box(g, .22, 1.3, .05, X + s * .55, 2.0, -2.14, flat('#6ab8e8'));
  dyn.bunkT = bunkBed(g, BUNKS.tall.x, BUNKS.tall.w, '#5a8ae8', '#e8f0ff');
  dyn.bunkS = bunkBed(g, BUNKS.short.x, BUNKS.short.w, '#f08a8a', '#fff0e8');
  // a rug, a toy box, an alarm clock on a stool
  { const r = new THREE.Mesh(new THREE.CircleGeometry(1.0, 40), flat('#8ad0b0')); r.rotation.x = -Math.PI / 2; r.scale.set(1.3, .6, 1); r.position.set(X, .006, -.4); r.userData.noShadow = true; g.add(r); }
  box(g, .5, .35, .35, X - .05, .18, -1.85, flat('#e8483a')); box(g, .52, .05, .37, X - .05, .37, -1.85, flat('#f4c430'));
  cyl(g, .09, .09, .06, X + .05, .48, -1.85, flat('#5ab8e8'), [Math.PI / 2, 0, 0], 20);
  const L = rigOf(scene, 'bunk');
  L.add(new THREE.HemisphereLight('#fff6e4', '#9a7a5a', 1.7));
  spot(L, '#ffe8c0', 24, [X + .2, 3.2, 2.8], [X, .6, -1.5], 1.0);
  spot(L, '#fff2d0', 12, [X, 2.2, -3.5], [X, .5, -.5], .9, 1024);
  sets.bunk = { g }; shadows(g);
}

// ---------------------------------------------------------------- CAST
const KID = { bodyW: 186, limb: 15, collar: false };
export const LOOK = {
  tall: { ...KID, cloth: '#4a7ad8', hairStyle: 'crop', hairColor: '#6a4028', height: 2.15, bodyW: 176, pants: '#c8a070' },
  tallS: { ...KID, cloth: '#4a7ad8', hairStyle: 'crop', hairColor: '#6a4028', height: 2.15, bodyW: 176, pants: '#c8a070', body: 'seat' },
  short: { ...KID, cloth: '#f4c430', hairStyle: 'bun', hairColor: '#8a5230', height: 1.3, bodyW: 200, headW: 296, headH: 270, pocket: true },
  seek: { ...KID, cloth: '#3aa87a', hairStyle: 'crop', hairColor: '#2a1a14', height: 1.62, pants: '#5a4a3a' },
};
const hipH = (name, sc = 1) => (1000 - 648) * cast[name].px * sc;          // how high the hip sits over the soles (m)

// ---------------------------------------------------------------- CAMERA (every key pinned to a word)
function cameraPath() {
  const keys = [
    // HOOK — "Being short has 3 more secret advantages.": the bus, both of them at once: him folded up, her asleep
    { t: 0, pos: [BU - .18, 1.6, 3.3], look: [BU - .18, .95, -.3], fov: 62, creep: .3, drift: .04 },
    // on "3" in on her, sleeping like a queen; on "secret" across to him, knees at his chin
    { t: W('3') - .06, dur: .35, move: 'whip', pos: [BU - .85, 1.3, 1.45], look: [BU - .9, .72, -.1], fov: 48, creep: .35 },
    { t: W('secret') - .08, dur: .3, move: 'whip', pos: [BU + .45, 1.55, 2.2], look: [BU + .52, 1.2, -.1], fov: 48, creep: .35 },
    // "One: the bus.": wide again, the scenery rolling past
    { t: W('One') - .1, dur: .34, move: 'whip', pos: [BU, 1.75, 2.9], look: [BU, 1.1, -1.2], fov: 56, creep: .35, drift: .05 },
    // "Tall people fold like a lawn chair.": tight on him
    { t: W('Tall') - .1, dur: .3, move: 'whip', pos: [BU + .5, 1.5, 2.05], look: [BU + .52, 1.18, -.1], fov: 48, creep: .4 },
    // "Short people? Full bed mode.": on her, stretched out, snoring
    { t: W('Short', 2) - .1, dur: .3, move: 'whip', pos: [BU - .85, 1.25, 1.35], look: [BU - .9, .74, -.1], fov: 50, creep: .35, drift: .03 },
    // "Two: hide and seek.": the living room, the seeker counting
    { t: W('Two') - .1, dur: .34, move: 'whip', pos: [RM, 1.5, 3.0], look: [RM, 1.1, -1.6], fov: 54, creep: .35, drift: .05 },
    // "Tall people hide behind the curtain...": the curtain, his shoes under it
    { t: W('Tall', 2) - .1, dur: .3, move: 'whip', pos: [CURT.x + .25, 1.25, .6], look: [CURT.x, 1.15, -2.2], fov: 50, creep: .35 },
    // "...but their head sticks out.": up to his head poking over the rod
    { t: W('but') - .1, dur: .4, move: 'whip', pos: [CURT.x + .15, 1.8, .4], look: [CURT.x, 1.75, -2.3], fov: 46, creep: .35 },
    // "Short people fit in the laundry basket.": on the basket, the lid lifts, her eyes
    { t: W('Short', 3) - .1, dur: .3, move: 'whip', pos: [BASKET.x - .15, 1.0, -.35], look: [BASKET.x, .55, -1.55], fov: 44, creep: .35 },
    // "Times found: zero.": wide, the seeker searching everywhere but the basket
    { t: W('Times') - .1, dur: .3, move: 'whip', pos: [RM + .5, 1.4, 1.9], look: [RM + .5, .95, -1.6], fov: 52, creep: .35, drift: .03 },
    // "Three: bunk beds.": the bedroom, two bunk beds, both asleep
    { t: W('Three') - .1, dur: .34, move: 'whip', pos: [BK, 1.6, 4.6], look: [BK, 1.1, -1.5], fov: 58, creep: .35, drift: .05 },
    // "Tall people wake up... and bonk.": on him
    { t: W('Tall', 3) - .1, dur: .3, move: 'whip', pos: [BUNKS.tall.x - .55, 1.1, .75], look: [BUNKS.tall.x - .6, .85, -1.55], fov: 56, creep: .35 },
    { t: W('and', 2) - .05, dur: .3, move: 'glide', pos: [BUNKS.tall.x - .25, 1.45, .8], look: [BUNKS.tall.x - .3, 1.45, -1.55], fov: 56, creep: .35 },
    // "Short people? Not even a scratch.": on her, all that room over her head
    { t: W('Short', 4) - .1, dur: .3, move: 'whip', pos: [BUNKS.short.x - .25, 1.3, .75], look: [BUNKS.short.x - .3, 1.25, -1.55], fov: 56, creep: .35 },
    // "Send this to your shortest friend.": both beds, she waves, he rubs his head
    { t: W('Send') - .1, dur: .4, move: 'glide', pos: [BK + .2, 1.45, 3.9], look: [BK + .2, 1.1, -1.5], fov: 56, creep: .4, drift: .04 },
  ];
  const cp = new CamPath(keys, { fps: FPS });
  cp.kick(W('fold') + .05, .35); cp.kick(W('head') + .02, .4); cp.kick(W('zero') + .02, .4); cp.kick(W('bonk') + .02, .8);
  return cp;
}

// ---------------------------------------------------------------- SETUP
export async function setup(ctx) {
  C = ctx; W = wordTimes(ctx.words);
  DUR = Math.ceil((ctx.words[ctx.words.length - 1].end + 1.7) * FPS) / FPS;
  const { scene } = ctx;
  scene.background = new THREE.Color('#2a3048');
  buildBus(scene); buildRoom(scene); buildBunk(scene);
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, scene);
  dyn.sparkle = new Smoke(scene, { color: '#ffe680', maxPoints: 200, H: ctx.H, additive: true });
  dyn.zzz = new Smoke(scene, { color: '#f4f6ee', maxPoints: 160, H: ctx.H });
  // the top bunks sit just over his head when he sits up (so he bonks) — the same furniture over her, with room to spare
  const sitY = MAT_TOP + .02 - hipH('tall'), headTop = sitY + (1000 - 66) * cast.tall.px;
  for (const b of [dyn.bunkT, dyn.bunkS]) b.up.position.y = headTop - .02;
  dyn.cam = cameraPath();
}

// ---------------------------------------------------------------- PER FRAME
const GRADE = { bus: [1.02, 1.0, .98], room: [1.02, 1.0, .98], bunk: [1.03, 1.0, .97] };
const SHADE = { bus: '#e2dcec', room: '#dce4e6', bunk: '#e8dcd8' };
const KEYPOS = { bus: V(BU + .3, 2.35, 1.6), room: V(RM + 1.4, 2.9, 2.6), bunk: V(BK + .2, 3.2, 2.8) };

export function frame(t, ctx) {
  const { cam } = ctx;
  const cp = dyn.cam.apply(cam, t);
  const px = cam.position.x;
  let where = 'bus', best = 1e9; for (const [k, x] of Object.entries(SETX)) { const d = Math.abs(px - x); if (d < best) { best = d; where = k; } }
  for (const k of Object.keys(sets)) sets[k].g.visible = k === where;
  for (const [k, L] of Object.entries(dyn.rigs)) L.visible = k === where;
  ctx.scene.fog = new THREE.Fog('#2a2a34', 30, 80);
  for (const c of Object.values(cast)) { c.hide(); c.mesh.rotation.z = 0; }
  for (const k of ['sparkle', 'zzz']) dyn[k].wisps.length = 0;

  const tint = GRADE[where].map(v => 1 / v), shadeC = SHADE[where];
  const bl = (seed, ...sw) => blinkAt(t, seed, sw, FPS);
  const keyPos = KEYPOS[where];
  const put = (name, x, z, p, { y = 0, scale = 1, roll = 0, flat: noCast = false } = {}) => {
    const c = cast[name]; c.show(); c.place(x, y, z, cam, tint, scale);
    c.draw({ shade: shadeC, lit: -1, ...p }); c.castFrom(keyPos);
    if (roll) { c.mesh.rotation.y = 0; c.mesh.rotation.z = roll; }
    if (noCast || roll) { c.shadow.visible = false; c.caster.visible = false; }
    return c;
  };
  // lie a card down (roll, radians) or sit it up, turning it about the hip, which stays at (hx, hy)
  const putHip = (name, hx, hy, z, roll, p, scale = 1) => {
    const h = hipH(name, scale), o = V(hx + h * Math.sin(roll), hy - h * Math.cos(roll), z);
    return put(name, o.x, o.z, p, { y: o.y, scale, roll: roll || 1e-6, flat: true });
  };
  let focus = null;
  const look = { sat: 1.15, lift: [.06, .05, .09], bloom: .45, vignette: .28, tint: GRADE[where] };

  // ================= BUS =================
  if (where === 'bus') {
    dyn.scenery.offset.x = (t * .22) % 1;
    const bump = Math.abs(Math.sin(t * 9)) * (Math.sin(t * 2.3) > .4 ? 1 : .25);
    // him: folded in the front seat, the partition at his knees; on "fold" he squeezes in even tighter
    const squeeze = ramp(t, W('fold') - .1, W('fold') + .25), hook = t < W('One') - .1;
    put('tallS', TALLSEAT.x, TALLSEAT.z, { expr: t >= W('chair') ? 'worried' : hook && t > W('secret') - .1 ? 'worried' : 'focused', look: -.15, gazeX: -.4, gazeY: .2, blink: bl(1, W('fold')),
      knees: lerp(.78, 1, squeeze), armL: [40, 100], armR: [40, 100], bob: bump * 5, brow: .5, sweat: t > W('chair') ? 1 : 0 }, { flat: true });
    // her: asleep across the double seat, a smile, zzz; on "Full bed mode" she stretches and turns over, happy
    const stretch = ramp(t, W('Full') - .05, W('Full') + .3) * (1 - ramp(t, W('mode') + .3, W('mode') + .7));
    putHip('short', SHORTSEAT.x + .12, SEAT_TOP + .17, SHORTSEAT.z, Math.PI / 2, { expr: 'smile', look: 0, blink: 1, armL: [lerp(20, 170, stretch), 10], armR: [lerp(20, 170, stretch), 10], bob: bump * 2 }, .82);
    dyn.zzz.wisps.push({ n: 6, size: .07, alpha: .9, speed: .35, seed: 2, path: (u) => [SHORTSEAT.x - .25 + u * .25, SEAT_TOP + .4 + u * .55, SHORTSEAT.z + .1] });
    if (t >= W('mode') - .1 && t < W('Two') - .1 || (t >= W('3') && t < W('secret') - .1)) dyn.sparkle.wisps.push({ n: 14, size: .04, alpha: .8, speed: .5, seed: 5, path: (u, tt, i) => { const a = i * 2.4 + tt * 2; return [SHORTSEAT.x + Math.cos(a) * (.5 + u * .1), SEAT_TOP + .2 + ((i * .37 + u) % 1) * .6, SHORTSEAT.z + Math.sin(a) * .15 + .1]; } });
    focus = cam.position.x > BU + .2 ? V(TALLSEAT.x, 1.4, TALLSEAT.z) : cam.position.x < BU - .2 ? V(SHORTSEAT.x, .75, SHORTSEAT.z) : null;
  }

  // ================= ROOM: hide and seek =================
  if (where === 'room') {
    // the seeker: counts with his hands on his eyes (until "Tall"), then turns and finds the head over the curtain
    // ("but their head sticks out": he points), then searches the room ("Times found: zero": he shrugs, lost)
    const tT = W('Tall', 2), tBut = W('but'), tS = W('Short', 3), tTimes = W('Times');
    let sx = RM + .15, sz = -.7, sp;
    if (t < tT - .1) sp = { expr: 'focused', look: 0, blink: 1, armL: [125, 140], armR: [125, 140] };
    else if (t < tS - .1) { const pt = t >= tBut - .05; sp = { expr: pt ? 'grin' : 'focused', look: -.7, gazeX: -.8, gazeY: .5, blink: bl(7), armR: pt ? [150, 20] : [20, 10], armL: [20, 10], flip: true }; }
    else { const wk = lin(t, tS, tTimes + 1.2), shrug = t >= W('zero') - .1; sx = RM + lerp(-.9, .1, wk); sz = -.55;
      const s2 = Math.sin(t * 5); sp = { expr: shrug ? 'worried' : 'focused', look: shrug ? 0 : s2 * .6, gazeX: shrug ? 0 : s2 * .8, blink: bl(8, W('zero')), armL: shrug ? [70, -90] : [20, 10], armR: shrug ? [70, -90] : [20, 10], bob: shrug ? 0 : Math.abs(Math.sin(t * 9)) * 8, brow: shrug ? .6 : 0 }; }
    put('seek', sx, sz, sp);
    // him: behind the curtain, only the head over the rod (and the shoes under it); he looks around, sure he's hidden
    const peek = Math.sin(t * 2.2);
    put('tall', HIDER.x, HIDER.z, { expr: t >= tBut + .2 ? 'surprised' : 'smug', look: peek * .4, gazeX: peek * .6, blink: bl(9, tBut + .2), armL: [14, 10], armR: [14, 10] }, { flat: true });
    // her: inside the basket; the lid lifts a crack on "fit" (her eyes), shuts, and lifts again on "zero" (a grin)
    const lidUp = Math.max(ramp(t, W('fit') - .05, W('fit') + .25) * (1 - ramp(t, W('basket') + .35, W('basket') + .6)), ramp(t, W('zero') - .05, W('zero') + .25));
    dyn.lid.position.y = BH + .02 + lidUp * .2; dyn.lid.rotation.z = lidUp * .12;
    put('short', BASKET.x, BASKET.z, { expr: t >= W('zero') - .1 ? 'grin' : 'smug', look: .2, gazeX: .6, blink: bl(10, W('zero')), armL: [14, 10], armR: [14, 10] }, { y: lerp(-.92, -.6, lidUp), flat: true });
    if (t >= W('zero')) dyn.sparkle.wisps.push({ n: 12, size: .04, alpha: .8, speed: .5, seed: 6, path: (u, tt, i) => { const a = i * 2.4 + tt * 2; return [BASKET.x + Math.cos(a) * (.4 + u * .1), .4 + ((i * .37 + u) % 1) * .6, BASKET.z + Math.sin(a) * .2]; } });
    focus = cam.position.y > 1.7 ? V(HIDER.x, 1.85, HIDER.z) : cam.position.x > RM + .7 && cam.position.z < 0 ? V(BASKET.x, .6, BASKET.z) : null;
  }

  // ================= BUNK: bunk beds =================
  if (where === 'bunk') {
    const tWake = W('wake'), tAnd = W('and', 2), tBonk = W('bonk');
    // him: asleep, eyes open on "wake up", springs up on "and" — bonk on the top bunk — then rubs his head
    const up = ramp(t, tAnd - .02, tBonk + .02), hit = t >= tBonk;
    const rub = hit && t >= tBonk + .35;
    const T = putHip('tall', BUNKS.tall.x - BUNKS.tall.w / 2 + 1.3, MAT_TOP + .02, BUNK_Z + .06, (Math.PI / 2) * (1 - up) - (hit ? .06 * Math.exp(-(t - tBonk) * 6) * Math.sin((t - tBonk) * 40) : 0),
      { expr: hit ? 'worried' : t >= tWake ? 'neutral' : 'smile', look: 0, blink: t < tWake ? 1 : bl(11, tBonk), armL: [14, 10], armR: rub ? [165 + Math.sin(t * 14) * 8, 120] : [14, 10], brow: hit ? .7 : 0 });
    dyn.headT = T.toWorld(0, 70);
    if (t < tWake) dyn.zzz.wisps.push({ n: 5, size: .06, alpha: .9, speed: .35, seed: 3, path: (u) => [BUNKS.tall.x - .8 + u * .2, MAT_TOP + .4 + u * .5, BUNK_Z + .2] });
    // her: asleep until "Short people?", sits up, stretches both arms high (still nowhere near the top bunk), grins
    const sup = ramp(t, W('Short', 4) - .05, W('Short', 4) + .3), str = ramp(t, W('Not') - .1, W('Not') + .3);
    const wave = t >= W('Send') - .05;
    putHip('short', BUNKS.short.x - BUNKS.short.w / 2 + .75, MAT_TOP + .02, BUNK_Z + .06, (Math.PI / 2) * (1 - sup),
      { expr: sup < .5 ? 'smile' : t >= W('scratch') ? 'grin' : 'smug', look: wave ? 0 : .2, blink: sup < .5 ? 1 : bl(12, W('scratch')),
        armL: wave ? [150 + Math.sin(t * 12) * 18, 20] : [lerp(20, 172, str), lerp(10, 0, str)], armR: wave ? [20, 10] : [lerp(20, 172, str), lerp(10, 0, str)] }, 1);
    if (sup < .5) dyn.zzz.wisps.push({ n: 5, size: .05, alpha: .9, speed: .35, seed: 4, path: (u) => [BUNKS.short.x - .6 + u * .2, MAT_TOP + .3 + u * .5, BUNK_Z + .2] });
    if (t >= W('scratch') - .05) dyn.sparkle.wisps.push({ n: 12, size: .04, alpha: .8, speed: .5, seed: 7, path: (u, tt, i) => { const a = i * 2.4 + tt * 2; return [BUNKS.short.x - .3 + Math.cos(a) * (.45 + u * .1), MAT_TOP + .3 + ((i * .37 + u) % 1) * .9, BUNK_Z + Math.sin(a) * .2 + .2]; } });
    focus = cam.position.x < BK - .5 ? V(BUNKS.tall.x - .3, 1.2, BUNK_Z) : cam.position.x > BK + .5 ? V(BUNKS.short.x - .3, .9, BUNK_Z) : null;
  }

  for (const k of ['sparkle', 'zzz']) dyn[k].update(t);
  if (focus) Object.assign(look, { focus: cam.position.distanceTo(focus), coc: 3.0, range: 2.5 });
  look.blur = cp.moving > .15 ? 16 : 0;
  dyn.where = where;
  return look;
}

// ---------------------------------------------------------------- 2D overlay: graphics only (the bonk)
// Only the caption at the bottom is text on screen (the user, Dec 2026). On "bonk": a yellow burst at his head, then
// little stars circling it and a red bump.
export function overlay(g, t, ctx) {
  if (dyn.where !== 'bunk' || !dyn.headT || t < W('bonk')) return;
  const { W: Wd, H: Ht } = ctx, sc = Wd / 1080;
  const v = dyn.headT.clone().project(C.cam); if (v.z > 1) return;
  const x = (v.x + 1) / 2 * Wd, y = (1 - v.y) / 2 * Ht, d = t - W('bonk');
  if (d < .35) {                                   // the burst
    const k = d / .35, r = (60 + 120 * k) * sc;
    g.save(); g.globalAlpha = 1 - k; g.fillStyle = '#ffe24a'; g.strokeStyle = '#2a1a2c'; g.lineWidth = 6 * sc; g.beginPath();
    for (let i = 0; i < 20; i++) { const a = i / 20 * 6.283, rr = i % 2 ? r * .5 : r; g.lineTo(x + Math.cos(a) * rr, y - 20 * sc + Math.sin(a) * rr * .7); }
    g.closePath(); g.fill(); g.stroke(); g.restore();
  }
  // the bump
  const bk = Math.min(1, d / .25), br = 26 * sc * bk;
  if (br > 0) { g.save(); g.fillStyle = '#ff7a8a'; g.strokeStyle = '#2a1a2c'; g.lineWidth = 5 * sc; g.beginPath(); g.ellipse(x + 10 * sc, y + 6 * sc, br * 1.1, br, 0, Math.PI, 0); g.closePath(); g.fill(); g.stroke(); g.restore(); }
  // stars circling
  for (let i = 0; i < 4; i++) { const a = d * 5 + i * 1.571, sx = x + Math.cos(a) * 95 * sc, sy = y - 30 * sc + Math.sin(a) * 26 * sc, r = 20 * sc;
    g.save(); g.fillStyle = '#ffd23a'; g.strokeStyle = '#2a1a2c'; g.lineWidth = 4 * sc; g.beginPath();
    for (let k = 0; k < 10; k++) { const b = k / 10 * 6.283 - 1.57, rr = k % 2 ? r * .45 : r; g.lineTo(sx + Math.cos(b) * rr, sy + Math.sin(b) * rr); } g.closePath(); g.fill(); g.stroke(); g.restore(); }
}
