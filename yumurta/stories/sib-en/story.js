// 3 secret advantages of having a sibling (English), dark-humour style. Hook: he knocks a vase over and points at his sister
// in the first second. 01 the scapegoat (broken vase, missing cookies, one finger point: she's grounded), 02 the human remote
// (the remote is 3 m away; don't get up, just wait: she walks in the door and brings it), 03 the food tester (weird green
// leftovers: she eats first; the next day she's alive: safe), and the twist: she made the same list, about him.
// Sets: LIVING ROOM (x = 500: couch, vase on a pedestal, the door, the remote's side table), KITCHEN (x = 600: the open fridge).
// Every cue is pinned to a word of voice/words.json: W('word', n) = start of the n-th match.
import * as THREE from 'three';
import { stoneTex, woodTex, painted, flat, rng, D, shade } from '/engine/src/paint.js';
import { Toon, flap, blinkAt } from '/engine/src/toon.js';
import { Egg3D } from '/engine/src/toon3d.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { Smoke, glow, beam } from '/engine/src/fx.js';

export const NAME = 'sib-en';
// the look: polish (the user's standard since Dec 2026: AO, set dressing, rim light, collars) unless --variant=none;
// --variant=3d swaps in the 3D egg-head prototype (comparison only)
const VARIANT = new URLSearchParams(location.search).get('variant') || 'polish';
const POLISH = VARIANT !== 'none', TOON3D = VARIANT === '3d';
export const FPS = 30;
export let DUR = 31;
export const CUES = [];
export const CAPTION = { font: '"Poppins", "Arial Black", sans-serif', size: 60, weight: 800, stroke: .13, shadow: .25, y: .7, mode: 'phrase', maxChars: 22 };

const S = smoother;
const ramp = (t, a, b) => S((t - a) / (b - a));
const lin = (t, a, b) => Math.max(0, Math.min(1, (t - a) / (b - a)));
const lerp = (a, b, k) => a + (b - a) * k;
const V = (...a) => new THREE.Vector3(...a);
const HDR = (r, g, b) => new THREE.Color().setRGB(r, g, b);
const backOut = x => x <= 0 ? 0 : x >= 1 ? 1 : 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2;

let C, W;
const cast = {}, sets = {}, dyn = {};
const SETX = { liv: 500, kit: 600 };
const LV = SETX.liv, KT = SETX.kit;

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
function quiltTex() {               // the pink quilt of the original: diamond stitching, a small flower in each diamond
  const [c, g] = cvs(512, 512), base = '#f08a8a'; g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  g.strokeStyle = shade(base, .72); g.lineWidth = 4;
  for (let k = -512; k <= 1024; k += 64) { g.beginPath(); g.moveTo(k, 0); g.lineTo(k + 512, 512); g.stroke(); g.beginPath(); g.moveTo(k, 512); g.lineTo(k + 512, 0); g.stroke(); }
  g.fillStyle = '#ffd0c8'; for (let y = 0; y <= 512; y += 64) for (let x = 0; x <= 512; x += 64) { g.beginPath(); g.arc(x + 32, y, 7, 0, 6.29); g.fill(); }
  g.strokeStyle = '#fbe0d8'; g.lineWidth = 12; g.strokeRect(6, 6, 500, 500);
  return ctex(c);
}
function starPaperTex() {           // bedroom wallpaper: violet with pale stars and dots
  const [c, g] = cvs(512, 512), base = '#6a5ab8'; g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  const star = (x, y, r) => { g.beginPath(); for (let i = 0; i < 10; i++) { const a = i / 10 * 6.283 - 1.57, rr = i % 2 ? r * .45 : r; g.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); } g.closePath(); g.fill(); g.stroke(); };
  g.fillStyle = '#9a8ae0'; g.strokeStyle = shade(base, .7); g.lineWidth = 3;
  for (const [x, y] of [[96, 96], [352, 224], [160, 352], [416, 448], [448, 64], [32, 288]]) star(x, y, 26);
  g.fillStyle = '#8676d4'; const R = rng(5); for (let i = 0; i < 40; i++) { g.beginPath(); g.arc(R() * 512, R() * 512, 4, 0, 6.29); g.fill(); }
  return ctex(c);
}
function nightTex() {               // the window view: night sky, the moon, rooftops
  const [c, g] = cvs(512, 640); const gr = g.createLinearGradient(0, 0, 0, 640);
  gr.addColorStop(0, D('#1a2060')); gr.addColorStop(1, D('#4a3a98')); g.fillStyle = gr; g.fillRect(0, 0, 512, 640);
  const R = rng(9); g.fillStyle = D('#ffffff', .9); for (let i = 0; i < 70; i++) g.fillRect(R() * 512, R() * 420, 3, 3);
  g.fillStyle = D('#2a2458'); for (let x = 0; x < 512; x += 90) { const h = 90 + R() * 90; g.fillRect(x, 640 - h, 80, h); g.beginPath(); g.moveTo(x - 6, 640 - h); g.lineTo(x + 40, 600 - h); g.lineTo(x + 86, 640 - h); g.fill(); }
  g.fillStyle = D('#ffd870'); for (let i = 0; i < 9; i++) g.fillRect(R() * 500, 560 + R() * 60, 12, 14);
  return ctex(c);
}
function rugTex() {
  const [c, g] = cvs(512, 256), base = '#3a9a9a'; g.fillStyle = base; g.fillRect(0, 0, 512, 256);
  g.strokeStyle = '#f4e0a0'; g.lineWidth = 10; g.strokeRect(20, 20, 472, 216); g.lineWidth = 4; g.strokeRect(44, 44, 424, 168);
  g.fillStyle = '#f4e0a0'; for (let x = 80; x < 460; x += 60) { g.beginPath(); g.moveTo(x, 128 - 24); g.lineTo(x + 20, 128); g.lineTo(x, 128 + 24); g.lineTo(x - 20, 128); g.closePath(); g.fill(); }
  return ctex(c);
}
function rulerTex() {               // the height chart: a tall wooden ruler with cm marks and a giraffe
  const [c, g] = cvs(256, 2048), base = '#f4e4b8'; g.fillStyle = base; g.fillRect(0, 0, 256, 2048);
  g.fillStyle = '#e8a83a'; g.fillRect(0, 0, 28, 2048); g.fillRect(228, 0, 28, 2048);
  g.strokeStyle = '#6a4a2a'; g.fillStyle = '#6a4a2a'; g.font = '700 34px Poppins, sans-serif'; g.textAlign = 'left';
  for (let k = 0; k <= 220; k += 2) { const y = 2048 - k / 220 * 2048, l = k % 10 === 0 ? 70 : 34; g.lineWidth = k % 10 === 0 ? 5 : 3; g.beginPath(); g.moveTo(28, y); g.lineTo(28 + l, y); g.stroke(); }
  return ctex(c);
}
function gymWallTex() {             // the gym's lower wall: blue padding panels with light seams
  const [c, g] = cvs(512, 256), base = '#3a68b8'; g.fillStyle = base; g.fillRect(0, 0, 512, 256);
  g.strokeStyle = shade(base, 1.35); g.lineWidth = 4; for (let x = 0; x <= 512; x += 128) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 256); g.stroke(); }
  g.strokeStyle = shade(base, .7); g.lineWidth = 3; for (let x = 4; x <= 512; x += 128) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 256); g.stroke(); }
  return ctex(c, [7, 1]);
}
function brickTex() {               // the upper wall: cream painted block
  return stoneTex({ base: '#dfe6ee', seam: '#b8c4d2', bw: 128, bh: 64, rep: [7, 2] });
}
function bannerTex() {
  const [c, g] = cvs(1024, 192); g.fillStyle = '#e8483a'; g.fillRect(0, 0, 1024, 192);
  g.fillStyle = '#ffd84a'; g.font = '800 104px Poppins, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('PHOTO DAY', 512, 100);
  g.strokeStyle = '#ffffff'; g.lineWidth = 8; g.strokeRect(14, 14, 996, 164);
  return ctex(c);
}
function boardTex(blank = false) {  // the blackboard: the sum nobody wants to solve (blank = wiped clean)
  const [c, g] = cvs(1024, 512); g.fillStyle = '#2f5a48'; g.fillRect(0, 0, 1024, 512); const R = rng(5);
  for (let i = 0; i < 40; i++) { g.fillStyle = 'rgba(255,255,255,.05)'; g.beginPath(); g.ellipse(R() * 1024, R() * 512, 60 + R() * 120, 20 + R() * 40, R() * 3, 0, 6.29); g.fill(); }
  if (!blank) {
  g.fillStyle = '#f4f6ee'; g.font = '700 118px "Comic Sans MS", Poppins, sans-serif'; g.textAlign = 'center'; g.fillText('x² + 3x = ?', 512, 230);
  g.font = '700 60px "Comic Sans MS", Poppins, sans-serif'; g.fillStyle = '#ffe27a'; g.fillText('y = 2x − 7', 300, 380);
  g.strokeStyle = '#f4f6ee'; g.lineWidth = 6; g.beginPath(); g.moveTo(700, 420); g.lineTo(880, 420); g.lineTo(880, 300); g.closePath(); g.stroke();
  } else { g.strokeStyle = 'rgba(255,255,255,.12)'; g.lineWidth = 40; for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(120 + i * 30, 120 + i * 50); g.bezierCurveTo(400, 60 + i * 60, 600, 200 + i * 40, 900, 110 + i * 55); g.stroke(); } }
  g.strokeStyle = '#a8703a'; g.lineWidth = 26; g.strokeRect(13, 13, 998, 486);
  return ctex(c);
}
function posterTex(kind) {
  const [c, g] = cvs(256, 340); g.fillStyle = kind === 'abc' ? '#f4d84a' : '#8ad0e8'; g.fillRect(0, 0, 256, 340);
  g.strokeStyle = '#2a1a2c'; g.lineWidth = 8; g.strokeRect(4, 4, 248, 332); g.fillStyle = '#2a1a2c'; g.font = '800 80px Poppins'; g.textAlign = 'center';
  if (kind === 'abc') { g.fillText('A B', 128, 140); g.fillText('C D', 128, 250); }
  else { g.fillStyle = '#3a8a4a'; g.beginPath(); g.arc(128, 170, 90, 0, 6.29); g.fill(); g.strokeStyle = '#2a1a2c'; g.lineWidth = 6; g.stroke(); g.fillStyle = '#f4f0e0'; g.beginPath(); g.ellipse(100, 140, 36, 22, .4, 0, 6.29); g.fill(); }
  return ctex(c);
}
function classWallTex() {           // classroom: warm yellow upper wall, a green dado band painted below
  const [c, g] = cvs(512, 512), base = '#f0d890'; g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  g.fillStyle = shade(base, .94); for (let x = 0; x < 512; x += 64) g.fillRect(x, 0, 32, 512);
  return ctex(c, [8, 2]);
}

function stripeTex() {               // living-room wallpaper: warm stripes
  const [c, g] = cvs(512, 512), base = '#e8c89a'; g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  g.fillStyle = shade(base, .93); for (let x = 0; x < 512; x += 64) g.fillRect(x, 0, 28, 512);
  g.fillStyle = shade(base, .85); for (let x = 14; x < 512; x += 64) g.fillRect(x, 0, 3, 512);
  return ctex(c, [6, 1.5]);
}
function vaseTex() {                // porcelain: white, cobalt bands, a flower vine and waves
  const [c, g] = cvs(512, 256); g.fillStyle = '#f6f4ee'; g.fillRect(0, 0, 512, 256);
  g.fillStyle = '#2a5ab8'; for (const y of [18, 228]) g.fillRect(0, y, 512, 14); g.fillRect(0, 108, 512, 6);
  g.strokeStyle = '#2a5ab8'; g.lineWidth = 5; g.beginPath(); for (let x = 0; x <= 512; x += 4) g.lineTo(x, 70 + Math.sin(x / 512 * 6.283 * 4) * 22); g.stroke();
  g.fillStyle = '#2a5ab8'; for (let x = 32; x < 512; x += 64) { g.beginPath(); g.arc(x, 70 + Math.sin(x / 512 * 6.283 * 4) * 22, 11, 0, 6.29); g.fill(); }
  g.lineWidth = 4; for (let x = 0; x < 512; x += 32) { g.beginPath(); g.arc(x + 16, 190, 14, Math.PI, 0); g.stroke(); g.beginPath(); g.arc(x + 16, 200, 8, Math.PI, 0); g.stroke(); }
  return ctex(c);
}
function frameTex() {               // a picture on the wall: a family portrait, two egg heads
  const [c, g] = cvs(256, 200); g.fillStyle = '#9ad0e8'; g.fillRect(0, 0, 256, 200); g.fillStyle = '#7ac07a'; g.fillRect(0, 140, 256, 60);
  for (const [x, col] of [[90, '#3aa87a'], [170, '#f4c430']]) { g.fillStyle = col; g.fillRect(x - 26, 110, 52, 70); g.fillStyle = '#ffffff'; g.strokeStyle = '#2a1a2c'; g.lineWidth = 5; g.beginPath(); g.ellipse(x, 85, 30, 34, 0, 0, 6.29); g.fill(); g.stroke(); }
  g.strokeStyle = '#a8703a'; g.lineWidth = 18; g.strokeRect(9, 9, 238, 182); return ctex(c);
}

// ---------------------------------------------------------------- LIVING ROOM (x = 500)
const COUCH = { x: LV - .55, z: -1.72, seat: .5 }, PED = V(LV - 2.15, 0, -1.75), SIDE = V(LV + 1.85, 0, -1.55), DOOR = { x: LV + 1.05, z: -2.4 };
const CJAR = V(LV - .35, .45, -.72);
const IMP = .75;                                   // the vase hits the floor
function buildLiving(scene) {
  const X = LV, g = new THREE.Group(); scene.add(g);
  box(g, 12, .1, 10, X, -.05, 1, painted(woodTex({ base: '#b8865a', rep: [6, 5] })));
  plane(g, 3.0, 1.5, X - .4, .01, -.6, painted(rugTex()), 0).rotation.x = -Math.PI / 2;
  const paper = painted(stripeTex());
  // the back wall with a door opening, side walls, a dado
  const dw = 1.0, dh = 2.1, lw = (DOOR.x - dw / 2) - (X - 6), rw = (X + 6) - (DOOR.x + dw / 2);
  box(g, lw, 3.4, .12, X - 6 + lw / 2, 1.7, DOOR.z, paper); box(g, rw, 3.4, .12, DOOR.x + dw / 2 + rw / 2, 1.7, DOOR.z, paper); box(g, dw, 3.4 - dh, .12, DOOR.x, dh + (3.4 - dh) / 2, DOOR.z, paper);
  for (const s of [-1, 1]) plane(g, 10, 3.4, X + s * 3.6, 1.7, 1, paper, -s * Math.PI / 2);
  box(g, 12, .14, .04, X, .9, DOOR.z + .08, flat('#8a5a34'));
  const fr = flat('#f4ece0'); for (const s of [-1, 1]) box(g, .08, dh, .18, DOOR.x + s * (dw / 2 + .04), dh / 2, DOOR.z, fr); box(g, dw + .16, .08, .18, DOOR.x, dh + .04, DOOR.z, fr);
  // the door (hinged on its left jamb, swung by frame()), the lit hall behind it
  dyn.door = new THREE.Group(); g.add(dyn.door); dyn.door.position.set(DOOR.x - dw / 2, 0, DOOR.z - .02);
  box(dyn.door, dw - .04, dh - .04, .05, (dw - .04) / 2, (dh - .04) / 2, 0, flat('#a86a3a')); ball(dyn.door, .035, dw - .14, 1.0, .05, flat('#e8c040'));
  const hall = plane(g, 3, 3, DOOR.x, 1.5, DOOR.z - 1.2, new THREE.MeshBasicMaterial({ color: HDR(1.15, 1.05, .9) })); hall.layers.set(1); hall.userData.noShadow = true;
  box(g, 12, .2, 10, X, 3.4, 1, flat('#f4ece0'));
  // window and the family portrait
  box(g, 1.3, 1.1, .06, X - .6, 2.2, DOOR.z + .07, flat('#f4ece0'));
  const win = plane(g, 1.15, .95, X - .6, 2.2, DOOR.z + .11, new THREE.MeshBasicMaterial({ color: HDR(1.6, 1.9, 2.3) })); win.layers.set(1); win.userData.noShadow = true;
  box(g, .04, .95, .04, X - .6, 2.2, DOOR.z + .13, flat('#f4ece0'));
  plane(g, .7, .55, X + 2.2, 2.0, DOOR.z + .07, painted(frameTex()));
  // the couch
  const cm = flat('#d8604a'), cd = flat(shade('#d8604a', .8));
  box(g, 2.2, .4, .85, COUCH.x, .22, COUCH.z, cd); box(g, 2.0, .14, .78, COUCH.x, .47, COUCH.z + .02, cm);
  box(g, 2.2, .62, .25, COUCH.x, .78, COUCH.z - .32, cm); for (const s of [-1, 1]) box(g, .22, .62, .85, COUCH.x + s * 1.1, .45, COUCH.z, cd);
  ball(g, .2, COUCH.x - .75, .7, COUCH.z - .12, flat('#f4c040'), [1, .9, .45]);
  // the coffee table and the (empty) cookie jar, crumbs
  box(g, 1.3, .06, .6, CJAR.x - .1, .42, CJAR.z, flat('#8a5a34')); for (const dx of [-.58, .58]) for (const dz of [-.25, .25]) box(g, .05, .4, .05, CJAR.x - .1 + dx, .2, CJAR.z + dz, flat('#5a3a24'));
  cyl(g, .11, .11, .22, CJAR.x, CJAR.y + .11, CJAR.z, new THREE.MeshLambertMaterial({ color: '#dff0ff', transparent: true, opacity: .7 }), [0, 0, 0], 20);
  cyl(g, .115, .115, .04, CJAR.x + .2, CJAR.y + .02, CJAR.z + .05, flat('#e8483a'), [Math.PI / 2, 0, .4], 20);
  for (let i = 0; i < 6; i++) ball(g, .012, CJAR.x - .15 + i * .07, CJAR.y + .01, CJAR.z + .12 + (i % 2) * .05, flat('#c8884a'));
  // the pedestal and the vase (it falls in the hook), the shards
  box(g, .36, .9, .36, PED.x, .45, PED.z, flat('#f4ece0'));
  // a tall porcelain vase (white, blue pattern) with red flowers; on the hit it becomes real curved shards
  const prof = [[0, 0], [.075, 0], [.11, .04], [.14, .13], [.15, .22], [.13, .31], [.085, .39], [.06, .45], [.062, .5], [.08, .54]].map(([r, y]) => new THREE.Vector2(r, y));
  const pm = new THREE.MeshLambertMaterial({ map: vaseTex(), side: THREE.DoubleSide });
  dyn.vase = new THREE.Group(); g.add(dyn.vase);
  dyn.vase.add(new THREE.Mesh(new THREE.LatheGeometry(prof, 40), pm));
  const stem = flat('#3a9a4a'), petal = [flat('#e8323a'), flat('#ff6a8a'), flat('#f4c040')];
  const mkFlower = (par, i) => { const f = new THREE.Group(); par.add(f); cyl(f, .008, .008, .36, 0, .18, 0, stem, [0, 0, 0], 5); ball(f, .055, 0, .38, 0, petal[i % 3], [1, .7, 1]); ball(f, .022, 0, .41, 0, flat('#f4e04a')); return f; };
  dyn.vFlowers = [[-.03, .5, -.25], [.03, .5, .2], [0, .52, 0]].map(([x, y, r], i) => { const f = mkFlower(dyn.vase, i); f.position.set(x, y - .1, 0); f.rotation.z = r; return f; });
  // the shards: patches of the same lathe, each centred so it spins about itself; a precomputed throw each
  const R = rng(7); dyn.shards = [];
  for (let i = 0; i < 14; i++) {
    const j = Math.floor(R() * 7), sub = prof.slice(j, j + 3 + Math.floor(R() * 2));
    const geo = new THREE.LatheGeometry(sub, 3, R() * 6.28, .7 + R() * .9); geo.center();
    const m = new THREE.Mesh(geo, pm); g.add(m); m.visible = false; m.userData.noShadow = true;
    const a = R() * 6.28, sp = .7 + R() * 1.1;
    dyn.shards.push({ m, v: [Math.cos(a) * sp, 1.0 + R() * 1.4, Math.sin(a) * sp * .6 + .25], spin: [(R() - .5) * 24, (R() - .5) * 24, (R() - .5) * 24], rest: [R() * 6.28, R() * 6.28] });
  }
  dyn.fFlowers = [0, 1, 2].map(i => { const f = mkFlower(g, i); f.visible = false; const a = 1.2 + i * 1.3; return { m: f, v: [Math.cos(a) * .9, 1.4 + i * .3, Math.sin(a) * .5 + .3], spin: [0, 0, (i - 1) * 9 + 4] }; });
  // the side table with the remote, far from the couch
  box(g, .5, .05, .45, SIDE.x, .6, SIDE.z, flat('#8a5a34')); box(g, .06, .6, .06, SIDE.x, .3, SIDE.z, flat('#5a3a24')); box(g, .36, .03, .3, SIDE.x, .02, SIDE.z, flat('#5a3a24'));
  dyn.remote = new THREE.Group(); g.add(dyn.remote);
  box(dyn.remote, .07, .03, .2, 0, 0, 0, flat('#2a2a34')); ball(dyn.remote, .014, 0, .02, -.06, new THREE.MeshBasicMaterial({ color: HDR(2.4, .4, .3) }));
  // a floor lamp
  cyl(g, .02, .02, 1.6, LV - 3.0, .8, -1.9, flat('#3a3a48'), [0, 0, 0], 8); const sh = new THREE.Mesh(new THREE.CylinderGeometry(.16, .26, .3, 20, 1, true), new THREE.MeshLambertMaterial({ color: '#f4e0a8', side: THREE.DoubleSide })); sh.position.set(LV - 3.0, 1.65, -1.9); g.add(sh);
  lamp(g, new THREE.SphereGeometry(.07, 12, 8), LV - 3.0, 1.58, -1.9, HDR(3.2, 2.6, 1.5));
  if (POLISH) polishLiving(g);
  const L = rigOf(scene, 'liv');
  if (POLISH) { spot(L, '#ffe2b8', 16, [X - .6, 2.5, DOOR.z + .4], [X - 1.2, 1.1, .2], .9, 1024); spot(L, '#c8d8ff', 9, [X - 3.2, 2.6, 3.2], [X - .8, .8, -1.4], .8, 1024); }
  L.add(new THREE.HemisphereLight('#fff0dc', '#7a5a48', 1.5));
  spot(L, '#ffe4c0', 22, [X + 1.0, 3.2, 2.8], [X - .4, .4, -1.4], .9);
  { const p = new THREE.PointLight('#ffc880', 2.6, 7, 1.3); p.position.set(LV - 3.0, 1.6, -1.6); L.add(p); }
  spot(L, '#cfe0ff', 10, [X - .6, 3.0, -4.0], [X, 0, 0], .8, 1024);
  sets.liv = { g }; shadows(g);
}

function polishLiving(g) {               // set dressing for the polished look: trims, curtains, a bookcase, a plant, a pendant, cushions
  const X = LV, wz = DOOR.z + .06, white = flat('#f6efe4');
  box(g, 12, .13, .03, X, .065, wz + .01, white); box(g, 12, .1, .1, X, 3.32, wz + .04, white);
  for (const s of [-1, 1]) box(g, .03, .13, 10, X + s * 3.57, .065, 1, white);
  // curtains: folded cloth (a plane rippled in depth), a rod
  const fold = (w, h) => { const geo = new THREE.PlaneGeometry(w, h, 24, 1), P = geo.attributes.position; for (let i = 0; i < P.count; i++) P.setZ(i, Math.sin(P.getX(i) / w * Math.PI * 7) * .035); geo.computeVertexNormals(); return geo; };
  const cm = new THREE.MeshLambertMaterial({ color: '#4a6ab8', side: THREE.DoubleSide });
  for (const s of [-1, 1]) { const m = new THREE.Mesh(fold(.42, 2.1), cm); m.position.set(X - .6 + s * .82, 1.86, wz + .1); g.add(m); }
  cyl(g, .015, .015, 2.2, X - .6, 2.92, wz + .1, flat('#a8703a'), [0, 0, Math.PI / 2], 8);
  // a bookcase on the right wall, full of books
  const BX = X + 3.05, bw = .9, bh = 1.9, wood = flat('#7a4a2a');
  box(g, bw, bh, .04, BX, bh / 2, wz + .02, wood); for (const s of [-1, 1]) box(g, .04, bh, .32, BX + s * bw / 2, bh / 2, wz + .17, wood);
  const R = rng(11), cols = ['#e8483a', '#3a7ad8', '#f4c040', '#3aa87a', '#8a6ad8', '#f4ece0', '#e88a3a'];
  for (let k = 0; k < 4; k++) { const y = .05 + k * .46; box(g, bw, .035, .32, BX, y, wz + .17, wood); let x = BX - bw / 2 + .05;
    while (x < BX + bw / 2 - .08) { const w = .035 + R() * .04, h = .24 + R() * .14, lean = R() < .1 ? .25 : 0; box(g, w, h, .22, x + w / 2, y + .02 + h / 2, wz + .18, flat(cols[Math.floor(R() * cols.length)]), [0, 0, lean]); x += w + .006 + lean * .1; } }
  // a plant between the couch and the door
  cyl(g, .16, .12, .32, X + .78, .16, -2.0, flat('#c8643a'), [0, 0, 0], 20); cyl(g, .15, .15, .02, X + .78, .32, -2.0, flat('#4a3020'), [0, 0, 0], 20);
  const leaf = flat('#3a9a4a'); for (let i = 0; i < 9; i++) { const a = i / 9 * 6.283, t = .5 + (i % 3) * .25;
    const m = ball(g, .12, X + .78 + Math.cos(a) * .14, .55 + t * .45, -2.0 + Math.sin(a) * .12, leaf, [.45, 1.1, .12]); m.rotation.set(Math.sin(a) * .6, a, Math.cos(a) * .6); }
  // a pendant lamp over the coffee table
  cyl(g, .006, .006, .55, X - .45, 3.05, -.95, flat('#2a2a34'), [0, 0, 0], 6);
  const sh = new THREE.Mesh(new THREE.CylinderGeometry(.08, .28, .22, 24, 1, true), new THREE.MeshLambertMaterial({ color: '#f4c040', side: THREE.DoubleSide })); sh.position.set(X - .45, 2.68, -.95); g.add(sh);
  lamp(g, new THREE.SphereGeometry(.07, 12, 8), X - .45, 2.6, -.95, HDR(3.4, 2.8, 1.8));
  // cushions on the couch, two more pictures over it
  ball(g, .2, COUCH.x - .72, .72, COUCH.z - .12, flat('#3a9ab8'), [1, .85, .42]).rotation.z = .2; ball(g, .18, COUCH.x + .1, .7, COUCH.z - .15, flat('#f4ece0'), [1, .85, .42]).rotation.z = -.15;
  for (const [dx, w, h] of [[-.4, .45, .55], [.25, .55, .4]]) { box(g, w + .06, h + .06, .03, COUCH.x + dx, 1.75, wz + .02, flat('#a8703a')); plane(g, w, h, COUCH.x + dx, 1.75, wz + .04, painted(frameTex())); }
}

// ---------------------------------------------------------------- KITCHEN (x = 600)
const FRIDGE = V(KT - 1.0, 0, -1.95);
function buildKitchen(scene) {
  const X = KT, g = new THREE.Group(); scene.add(g);
  box(g, 12, .1, 10, X, -.05, 1, painted(stoneTex({ base: '#e8e4dc', seam: '#c4bcb0', bw: 128, bh: 128, rep: [8, 7] })));
  const tile = painted(stoneTex({ base: '#bfe0d8', seam: '#8ab8b0', bw: 64, bh: 64, rep: [12, 4] }));
  plane(g, 12, 3.4, X, 1.7, -2.4, tile); for (const s of [-1, 1]) plane(g, 10, 3.4, X + s * 3.6, 1.7, 1, tile, -s * Math.PI / 2);
  box(g, 12, .2, 10, X, 3.4, 1, flat('#f4f0e6'));
  // the fridge, its door wide open toward us, the light inside
  const fw = flat('#eef2f6');
  box(g, .9, 2.0, .05, FRIDGE.x, 1.0, FRIDGE.z - .35, fw); for (const s of [-1, 1]) box(g, .05, 2.0, .7, FRIDGE.x + s * .43, 1.0, FRIDGE.z, fw); box(g, .9, .05, .7, FRIDGE.x, 1.98, FRIDGE.z, fw); box(g, .9, .05, .7, FRIDGE.x, .02, FRIDGE.z, fw);
  const glowM = new THREE.MeshBasicMaterial({ color: HDR(1.5, 1.6, 1.7) }); const back = plane(g, .8, 1.9, FRIDGE.x, 1.0, FRIDGE.z - .32, glowM); back.layers.set(1); back.userData.noShadow = true;
  for (const y of [.5, 1.0, 1.45]) box(g, .8, .02, .6, FRIDGE.x, y, FRIDGE.z, new THREE.MeshLambertMaterial({ color: '#dff0ff', transparent: true, opacity: .6 }));
  box(g, .06, 2.0, .9, FRIDGE.x + .5, 1.0, FRIDGE.z + .75, fw, [0, -.35, 0]);
  for (const [x, y, c] of [[-.2, 1.08, '#e8483a'], [.15, 1.1, '#f4c040'], [-.1, .58, '#3aa87a'], [.2, 1.53, '#f4f0e6']]) box(g, .16, .14, .14, FRIDGE.x + x, y, FRIDGE.z, flat(c));
  { const p = new THREE.PointLight('#e8f4ff', 2.4, 3, 1.5); p.position.set(FRIDGE.x, 1.1, FRIDGE.z + .1); (dyn.kitLights ||= []).push(p); }
  // the counter, a stove, cabinets
  box(g, 2.4, .9, .62, X + 1.0, .45, -2.08, flat('#7ab0c8')); box(g, 2.46, .05, .66, X + 1.0, .92, -2.08, flat('#e8e0d0'));
  for (const dx of [-.3, .1]) cyl(g, .1, .1, .02, X + 1.0 + dx, .955, -2.05, flat('#2a2a34'), [0, 0, 0], 16);
  box(g, 2.4, .7, .35, X + 1.0, 2.3, -2.2, flat('#7ab0c8'));
  // the green leftovers (in a hand or on the shelf; frame() places it)
  dyn.tub = new THREE.Group(); g.add(dyn.tub);
  cyl(dyn.tub, .1, .085, .12, 0, 0, 0, new THREE.MeshLambertMaterial({ color: '#dff0ff', transparent: true, opacity: .8 }), [0, 0, 0], 20);
  cyl(dyn.tub, .092, .092, .02, 0, .055, 0, new THREE.MeshBasicMaterial({ color: HDR(.7, 1.8, .4) }), [0, 0, 0], 20);
  if (POLISH) {                                   // set dressing: a window, a clock, fridge magnets, fruit, pots, a plant
    const wz = -2.35;
    box(g, 1.2, 1.0, .05, X + 1.0, 2.15, wz, flat('#f4f0e6'));
    const w = plane(g, 1.05, .85, X + 1.0, 2.15, wz + .03, new THREE.MeshBasicMaterial({ color: HDR(1.6, 1.9, 2.3) })); w.layers.set(1); w.userData.noShadow = true;
    box(g, .04, .85, .04, X + 1.0, 2.15, wz + .05, flat('#f4f0e6'));
    box(g, 2.4, .7, .35, X + 1.0, 2.3, -2.2, flat('#7ab0c8')).visible = false;
    cyl(g, .2, .2, .04, X - .05, 2.55, wz + .02, flat('#fbf8f0'), [Math.PI / 2, 0, 0], 24); box(g, .015, .13, .01, X - .05, 2.6, wz + .05, flat('#2a1a2c')); box(g, .1, .015, .01, X - .01, 2.55, wz + .05, flat('#2a1a2c'));
    for (const [dx, y, c] of [[-.25, 1.6, '#e8483a'], [.2, 1.4, '#3a7ad8'], [-.1, 1.25, '#f4c040']]) box(g, .08, .08, .02, FRIDGE.x + .5 + dx * .2, y, FRIDGE.z + .75 + dx, flat(c));
    cyl(g, .2, .12, .1, X + .55, .98, -2.0, flat('#f4ece0'), [0, 0, 0], 20);
    for (const [dx, dz, c, r] of [[-.06, 0, '#e8483a', .07], [.07, .03, '#f4c040', .065], [0, -.06, '#7ac040', .06], [.02, .05, '#e88a3a', .06]]) ball(g, r, X + .55 + dx, 1.06, -2.0 + dz, flat(c));
    cyl(g, .13, .13, .14, X + 1.35, 1.03, -2.05, flat('#c8ccd8'), [0, 0, 0], 20); cyl(g, .015, .015, .2, X + 1.5, 1.08, -2.05, flat('#2a2a34'), [0, 0, Math.PI / 2], 6);
    cyl(g, .1, .08, .2, X + 1.95, 1.05, -2.1, flat('#c8643a'), [0, 0, 0], 16);
    const leaf = flat('#3a9a4a'); for (let i = 0; i < 6; i++) { const a = i / 6 * 6.283; const m = ball(g, .07, X + 1.95 + Math.cos(a) * .07, 1.25 + (i % 2) * .08, -2.1 + Math.sin(a) * .05, leaf, [.45, 1.1, .12]); m.rotation.set(Math.sin(a) * .6, a, Math.cos(a) * .6); }
    for (let i = 0; i < 4; i++) { cyl(g, .008, .008, .25, X + .3 + i * .12, 1.55, -2.32, flat('#8a8a98'), [0, 0, 0], 6); ball(g, .035, X + .3 + i * .12, 1.42, -2.32, flat('#8a8a98'), [1, 1.3, .4]); }
  }
  const L = rigOf(scene, 'kit');
  if (POLISH) spot(L, '#ffe8c8', 12, [X + 1.0, 2.2, -2.2], [X + .3, 1.2, -.6], .9, 1024);
  L.add(new THREE.HemisphereLight('#eef6ff', '#8a8070', 1.5));
  spot(L, '#fff0dc', 22, [X + 1.0, 3.2, 2.6], [X, .4, -1.4], .9);
  for (const p of dyn.kitLights) L.add(p);
  sets.kit = { g }; shadows(g);
}

// ---------------------------------------------------------------- CAST
const KID = { bodyW: 186, limb: 15, collar: false };
export const LOOK = {
  bro: { ...KID, cloth: '#3aa87a', hairStyle: 'crop', hairColor: '#2a1a14', height: 1.95 },
  sis: { ...KID, cloth: '#f4c430', hairStyle: 'bun', hairColor: '#8a5230', height: 1.75 },
  mom: { ...KID, cloth: '#a83a5a', hairStyle: 'long', hairColor: '#3a2a24', height: 2.05, bodyW: 200, buttons: '#f4d860', collar: true },
};
const IMPP = V(PED.x + .1, 0, PED.z + .5);
const BRO0 = V(LV - 1.65, 0, -1.25), SIS0 = V(LV - .95, 0, -1.15), MOM = V(LV - 2.4, 0, -.55);
const BROCOUCH = V(COUCH.x + .55, 0, COUCH.z + .05);
const BROK = V(KT - .15, 0, -.95), SISK = V(KT + .7, 0, -1.0);

// ---------------------------------------------------------------- CAMERA (every key pinned to a word)
function cameraPath() {
  const keys = [
    // HOOK: he knocks the vase over, and points at her
    { t: 0, pos: [PED.x + .75, 1.4, 1.45], look: [PED.x + .4, 1.05, PED.z], fov: 56, creep: .25 },
    { t: IMP + .38, dur: .26, move: 'whip', pos: [LV - 1.5, 1.42, 2.4], look: [LV - 1.45, 1.05, -1.4], fov: 56, creep: .3, drift: .03 },
    // "One: the scapegoat.": the shards on the floor
    { t: W('One') - .1, dur: .34, move: 'whip', pos: [PED.x + .2, 1.05, .9], look: [PED.x + .05, .2, PED.z + .75], fov: 48, creep: .35 },
    // "Missing cookies?": the empty jar
    { t: W('Missing') - .1, dur: .28, move: 'whip', pos: [LV - .3, 1.05, .9], look: [CJAR.x, .55, CJAR.z], fov: 44, creep: .35 },
    // "One finger point... and they're grounded.": wide: mom, him pointing, her
    { t: W('One', 2) - .1, dur: .3, move: 'whip', pos: [LV - 1.65, 1.5, 3.5], look: [LV - 1.65, 1.15, -1.2], fov: 60, creep: .3, drift: .03 },
    // "Two: the human remote.": the remote on its table
    { t: W('Two') - .1, dur: .34, move: 'whip', pos: [SIDE.x - .25, 1.2, .3], look: [SIDE.x, .7, SIDE.z], fov: 44, creep: .35 },
    // "The remote is across the room?": wide: him on the couch, the remote far away
    { t: W('The', 3) - .1, dur: .3, move: 'whip', pos: [LV + .9, 1.5, 3.6], look: [LV + .9, .95, -1.6], fov: 62, creep: .3, drift: .03 },
    // "The solution always walks in the door.": the door
    { t: W('solution') - .1, dur: .3, move: 'whip', pos: [DOOR.x - .2, 1.5, 1.4], look: [DOOR.x, 1.25, DOOR.z], fov: 52, creep: .35 },
    // "Hey... pass me the remote.": wide again for the delivery
    { t: W('Hey') - .1, dur: .3, move: 'whip', pos: [LV + .9, 1.5, 3.6], look: [LV + .9, .95, -1.4], fov: 62, creep: .3, drift: .03 },
    // "Three: the food tester.": the open fridge
    { t: W('Three') - .1, dur: .34, move: 'whip', pos: [FRIDGE.x + .3, 1.3, .9], look: [FRIDGE.x, 1.0, FRIDGE.z], fov: 48, creep: .35 },
    // "Weird leftovers in the fridge?": the two of them
    { t: W('Weird') - .1, dur: .3, move: 'whip', pos: [KT + .25, 1.45, 2.6], look: [KT + .25, 1.2, -1.0], fov: 56, creep: .3, drift: .03 },
    // "Oh, and your sibling?": push in on her
    { t: W('Oh') - .1, dur: .3, move: 'whip', pos: [SISK.x - .05, 1.65, .55], look: [SISK.x, 1.62, SISK.z], fov: 46, creep: .5 },
    { t: W('Send') - .1, dur: .5, move: 'glide', pos: [KT + .25, 1.5, 2.5], look: [KT + .25, 1.25, -1.0], fov: 56, creep: .3 },
  ];
  const cp = new CamPath(keys, { fps: FPS });
  cp.kick(IMP + .01, .45); cp.kick(W('grounded') + .02, .5); cp.kick(W('Safe') + .02, .4); cp.kick(W('you') + .02, .4);
  return cp;
}

// ---------------------------------------------------------------- SETUP
export async function setup(ctx) {
  C = ctx; W = wordTimes(ctx.words);
  DUR = Math.ceil((ctx.words[ctx.words.length - 1].end + 1.7) * FPS) / FPS;
  const { scene } = ctx;
  scene.background = new THREE.Color('#2a3048');
  buildLiving(scene); buildKitchen(scene);
  for (const [k, l] of Object.entries(LOOK)) cast[k] = TOON3D ? new Egg3D(l, scene) : new Toon(POLISH ? { ...l, collar: k !== 'mom' ? true : l.collar, pocket: k === 'sis' || l.pocket } : l, scene);
  dyn.sparkle = new Smoke(scene, { color: '#ffe680', maxPoints: 200, H: ctx.H, additive: true });
  dyn.water = new Smoke(scene, { color: '#9ad8ff', maxPoints: 80, H: ctx.H });
  dyn.goo = new Smoke(scene, { color: '#8af05a', maxPoints: 120, H: ctx.H, additive: true });
  dyn.cam = cameraPath();
}

// ---------------------------------------------------------------- PER FRAME
const FACE = { liv: [1, .99, .97], kit: [1, 1, 1] };
const SHADE = { liv: '#e6dce4', kit: '#e0e4ec' };
const GRADE = { liv: [1.03, 1.0, .97], kit: [1.0, 1.01, 1.02] };
const KEYPOS = { liv: V(LV + 1.0, 3.2, 2.8), kit: V(KT + 1.0, 3.2, 2.6) };
const walkTo = (t, t0, t1, a, b) => { const k = S(lin(t, t0, t1)); return [lerp(a.x, b.x, k), lerp(a.z, b.z, k), t > t0 && t < t1]; };

export function frame(t, ctx) {
  const { cam } = ctx;
  const cp = dyn.cam.apply(cam, t);
  const px = cam.position.x;
  let where = 'liv', best = 1e9; for (const [k, x] of Object.entries(SETX)) { const d = Math.abs(px - x); if (d < best) { best = d; where = k; } }
  for (const k of Object.keys(sets)) sets[k].g.visible = k === where;
  for (const [k, L] of Object.entries(dyn.rigs)) L.visible = k === where;
  ctx.scene.fog = new THREE.Fog('#2a2a34', 30, 80);
  for (const c of Object.values(cast)) { c.hide(); c.mesh.rotation.z = 0; }
  for (const k of ['sparkle', 'goo', 'water']) dyn[k].wisps.length = 0;

  const tint = FACE[where].map((v, i) => v / GRADE[where][i]), shadeC = SHADE[where];
  const bl = (seed, ...sw) => blinkAt(t, seed, sw, FPS);
  const keyPos = KEYPOS[where];
  const put = (name, x, z, p, { y = 0, scale = 1, pitch = 0 } = {}) => {
    const c = cast[name]; c.show(); c.place(x, y, z, cam, tint, scale, pitch);
    c.draw({ shade: shadeC, lit: -1, ...(POLISH && !TOON3D ? { rim: { color: '#ffd8a0', a: .75, w: .36 } } : {}), ...p }); c.castFrom(keyPos); return c;
  };
  let focus = null;
  const look = { sat: 1.15, lift: [.06, .05, .09], bloom: .5, vignette: .3, tint: GRADE[where] };
  dyn.marks = {};
  const walkP = (on, ph = 0) => on ? { bob: Math.abs(Math.sin(t * 9 + ph)) * 8, armL: [20 + Math.sin(t * 9 + ph) * 16, 10], armR: [20 - Math.sin(t * 9 + ph) * 16, 10] } : {};

  // ================= LIVING ROOM: the hook, the scapegoat, the human remote =================
  if (where === 'liv') {
    const step2 = t >= W('Two') - .1;
    // the vase: on the pedestal, knocked at .32, on the floor at .62
    // the vase: nudged at .22, tips, falls toward us, smashes at IMP; then the shards and flowers fly and settle
    const top = .9, tip = S(lin(t, .22, .42)), fall = lin(t, .42, IMP);
    dyn.vase.visible = t < IMP;
    if (t < IMP) { const y = fall > 0 ? top - (top - .02) * fall * fall : top; dyn.vase.position.set(PED.x + .1 * fall, y, PED.z + .5 * fall);
      dyn.vase.rotation.set(tip * .45 + fall * 1.15, 0, -tip * .15 - fall * .4); }
    const fly = (o, t2, y0) => { const G = 7, [vx, vy, vz] = o.v, tl = (vy + Math.sqrt(vy * vy + 2 * G * y0)) / G, tt = Math.min(t2, tl);
      o.m.position.set(IMPP.x + vx * tt, Math.max(.012, y0 + vy * tt - G * tt * tt / 2), IMPP.z + vz * tt); return [tt, tt >= tl]; };
    for (const o of dyn.shards) { o.m.visible = t >= IMP && !step2; if (!o.m.visible) continue;
      const [tt, landed] = fly(o, t - IMP, .1); o.m.rotation.set(landed ? Math.PI / 2 + o.rest[0] * .1 : o.spin[0] * tt, landed ? o.rest[1] : o.spin[1] * tt, landed ? 0 : o.spin[2] * tt); }
    for (const o of dyn.fFlowers) { o.m.visible = t >= IMP && !step2; if (!o.m.visible) continue;
      const [tt, landed] = fly(o, t - IMP, .2); o.m.rotation.set(0, o.v[0], landed ? Math.PI / 2 : o.spin[2] * tt); if (landed) o.m.position.y = .03; }
    if (t >= IMP && t < IMP + .5) dyn.water.wisps.push({ n: 26, size: .03, alpha: .9 * (1 - lin(t, IMP + .25, IMP + .5)), speed: 0, seed: 9, path: (u, tt, i) => { const a = i * 2.4, sp = .5 + (i % 5) * .2, k = t - IMP; return [IMPP.x + Math.cos(a) * sp * k, .08 + (1.6 + (i % 3) * .5) * k - 3.5 * k * k, IMPP.z + Math.sin(a) * sp * k * .6]; } });
    if (!step2) {
      const evid = t >= W('One') - .1 && t < W('One', 2) - .1;
      const pointing = (t >= IMP + .2 && t < W('One') - .1) || t >= W('One', 2) - .1, grounded = t >= W('grounded') - .05, momOn = t >= W('One', 2) - .1;
      put('bro', BRO0.x, BRO0.z, { expr: t < IMP ? (t > .3 ? 'worried' : 'neutral') : t < IMP + .2 ? 'surprised' : (grounded ? 'smug' : pointing ? 'smug' : 'worried'), look: pointing ? .3 : 0, gazeX: pointing ? .6 : 0, blink: bl(2, IMP),
        armR: pointing ? [92, 0] : [20, 10], armL: t < .45 ? [lerp(20, 75, lin(t, .08, .22)), 10] : [20, 10], gazeX: t > .3 && t < IMP + .2 ? -.7 : (pointing ? .6 : 0), gazeY: t > .3 && t < IMP + .2 ? .6 : 0 });
      put('sis', SIS0.x, SIS0.z, { expr: grounded ? 'worried' : t >= IMP ? 'surprised' : 'neutral', look: -.3, gazeX: -.5, blink: bl(4, IMP), brow: grounded ? .8 : 0, sweat: grounded ? 1 : 0, armL: [20, 10], armR: [20, 10] });
      if (momOn) put('mom', MOM.x, MOM.z, { expr: 'angry', look: .3, gazeX: .6, blink: bl(6), armL: [40, -70], armR: [40, -70], brow: 1 });
      dyn.marks.sis = cast.sis.toWorld(0, 0); dyn.marks.bro = cast.bro.toWorld(0, 0);
      dyn.door.rotation.y = 0;
      dyn.remote.position.set(SIDE.x, .63, SIDE.z); dyn.remote.rotation.set(0, .4, 0);
      if (evid) { cast.bro.hide(); cast.sis.hide(); }
      focus = t >= W('One', 2) - .1 ? V(LV - 1.2, 1.2, -1.2) : t >= W('Missing') - .1 ? V(CJAR.x, .6, CJAR.z) : t >= W('One') - .1 ? V(PED.x + .05, .1, PED.z + .75) : V(LV - 1.2, 1.1, -1.3);
    } else {
      // him on the couch; a half-hearted attempt to get up
      const tryUp = t >= W('Don\'t') - .05 && t < W('Just') ? Math.sin(lin(t, W('Don\'t') - .05, W('Just')) * Math.PI) : 0;
      const got = t >= W('remote', 3) + .25;
      const B = put('bro', BROCOUCH.x, BROCOUCH.z, { expr: got ? 'grin' : tryUp > .1 ? 'worried' : 'smug', look: .4, gazeX: .7, blink: bl(8), tilt: -8 + tryUp * 8,
        armL: [20, 10], armR: got ? [70, 20] : t >= W('pass') - .1 ? [75, 0] : [30, 20] }, { y: COUCH.seat - .384 * LOOK.bro.height + .05 + tryUp * .12 });
      // the door opens; she walks in, gets the remote, brings it
      const doorK = S(lin(t, W('solution') - .3, W('solution') + .2)); dyn.door.rotation.y = doorK * 1.6;
      let remoteHeld = 0;
      if (t >= W('solution') - .15) {
        const P0 = V(DOOR.x, 0, DOOR.z - .35), P1 = V(DOOR.x + .1, 0, -1.25), P2 = V(SIDE.x - .4, 0, -1.25), P3 = V(BROCOUCH.x + .7, 0, -1.0);
        let x, z, w = false;
        if (t < W('Hey') - .1) [x, z, w] = walkTo(t, W('solution') - .1, W('door') + .1, P0, P1);
        else if (t < W('pass') - .1) [x, z, w] = walkTo(t, W('Hey') - .1, W('pass') - .2, P1, P2);
        else [x, z, w] = walkTo(t, W('pass') - .1, W('remote', 3), P2, P3);
        const carry = t >= W('pass') - .2 && !got;
        const S2 = put('sis', x, z, { expr: t >= W('Hey') ? 'neutral' : 'smile', look: t >= W('Hey') ? -.4 : 0, gazeX: t >= W('Hey') ? -.6 : 0, blink: bl(9, W('Hey')), ...walkP(w, 1), ...(carry ? { armL: [80, 10] } : {}) });
        const h = S2.hand(-1); if (carry && h) { remoteHeld = 1; dyn.remote.position.set(h.x, h.y, h.z + .05); dyn.remote.rotation.set(0, .3, .3); }
        dyn.marks.sis = S2.toWorld(0, 0);
      }
      if (got) { const h = B.hand(1); if (h) { remoteHeld = 1; dyn.remote.position.set(h.x, h.y, h.z + .05); dyn.remote.rotation.set(0, -.3, -.3); } }
      if (!remoteHeld) { dyn.remote.position.set(SIDE.x, .63, SIDE.z); dyn.remote.rotation.set(0, .4, 0);
        dyn.sparkle.wisps.push({ n: 12, size: .035, alpha: .8, speed: .5, seed: 3, path: (u, tt, i) => { const a = i * 2.4 + tt * 2; return [SIDE.x + Math.cos(a) * (.16 + u * .08), .66 + ((i * .37 + u) % 1) * .35, SIDE.z + Math.sin(a) * .1]; } }); }
      dyn.marks.bro = B.toWorld(0, 0); dyn.marks.remote = dyn.remote.position.clone();
      focus = t >= W('solution') - .1 && t < W('Hey') - .1 ? V(DOOR.x, 1.2, DOOR.z) : t < W('The', 3) - .1 ? V(SIDE.x, .7, SIDE.z) : V(LV + .5, 1.0, -1.4);
    }
  }

  // ================= KITCHEN: the food tester, and the twist =================
  if (where === 'kit') {
    const handed = t >= W('Your') - .05, eating = t >= W('eats') - .1 && t < W('Still') - .1, nextDay = t >= W('Safe') - .15;
    const twist = t >= W('Oh') - .1;
    // him: holds the tub out, steps back, watches; next day he eats it
    const Bk = put('bro', BROK.x - (handed && !nextDay ? .15 : 0), BROK.z, { expr: twist ? 'neutral' : nextDay ? 'grin' : handed ? 'worried' : 'smile', look: twist ? .5 : .3, gazeX: twist ? .7 : .4, blink: bl(12, W('Your')),
      armR: !handed ? [75, 10] : nextDay && !twist ? [60 + Math.sin(t * 10) * 15, -30] : [20, 10], armL: [20, 10], propL: nextDay && !twist ? 'stick' : undefined });
    const Sk = put('sis', SISK.x, SISK.z, { expr: twist ? (t >= W('They') ? 'smug' : 'neutral') : nextDay ? 'grin' : eating ? 'focused' : 'neutral', look: twist ? 0 : -.3, gazeX: twist ? 0 : -.5, blink: bl(14, W('Safe'), W('They')),
      armL: eating ? [60 + Math.sin(t * 12) * 20, -30] : nextDay && !twist ? [150, 20] : [20, 10], armR: handed && !nextDay ? [70, 10] : nextDay && !twist ? [150, 20] : [20, 10], propL: eating ? 'stick' : undefined, bob: eating ? Math.abs(Math.sin(t * 12)) * 4 : 0 });
    let tubAt = null;
    if (t < W('Weird') - .1) tubAt = V(FRIDGE.x, 1.12, FRIDGE.z + .05);
    else if (!handed) { const h = Bk.hand(1); if (h) tubAt = V(h.x, h.y + .04, h.z + .06); }
    else if (!nextDay) { const h = Sk.hand(1); if (h) tubAt = V(h.x, h.y + .04, h.z + .06); }
    else if (!twist) { const h = Bk.hand(1); if (h) tubAt = V(h.x - .05, h.y + .04, h.z + .06); }
    dyn.tub.visible = !!tubAt; if (tubAt) { dyn.tub.position.copy(tubAt);
      dyn.goo.wisps.push({ n: 10, size: .035, alpha: .85, speed: .6, seed: 5, path: (u, tt, i) => [tubAt.x + Math.sin(i * 2.1 + tt * 3) * .06, tubAt.y + .07 + ((i * .37 + u) % 1) * .3, tubAt.z + Math.cos(i * 1.7) * .04] }); }
    dyn.marks.sis = Sk.toWorld(0, 0); dyn.marks.bro = Bk.toWorld(0, 0);
    focus = twist ? V(SISK.x, 1.6, SISK.z) : t < W('Weird') - .1 ? V(FRIDGE.x, 1.1, FRIDGE.z) : V(KT + .3, 1.2, -1.0);
    if (twist) { look.vignette = .3 + .25 * lin(t, W('Oh'), W('They')); look.sat = 1.15 - .2 * lin(t, W('Oh'), W('They')); }
  }

  for (const k of ['sparkle', 'goo', 'water']) dyn[k].update(t);
  if (focus) Object.assign(look, { focus: cam.position.distanceTo(focus), coc: 3.2, range: 2.5 });
  look.blur = cp.moving > .15 ? 16 : 0;
  if (POLISH) { look.ao = .6; look.aoRadius = .4; look.sat = 1.06; }
  dyn.where = where;
  return look;
}

// ---------------------------------------------------------------- 2D overlay
const proj = (p, Wd, Ht) => { if (!p) return null; const v = p.clone().project(C.cam); return v.z > 1 ? null : [(v.x + 1) / 2 * Wd, (1 - v.y) / 2 * Ht]; };
function label(g, s, x, y, size, col, a = 1, rot = 0) {
  if (size <= 0) return;
  g.save(); g.globalAlpha = a; g.translate(x, y); g.rotate(rot); g.font = `800 ${size}px "Poppins", sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.lineJoin = 'round'; g.shadowColor = 'rgba(10,6,20,.6)'; g.shadowBlur = size * .2; g.shadowOffsetY = size * .07; g.strokeStyle = '#140c1c'; g.lineWidth = size * .14; g.strokeText(s, 0, 0); g.shadowColor = 'transparent'; g.fillStyle = col; g.fillText(s, 0, 0); g.restore();
}
function pill(g, s, x, y, size, bg, fg, k = 1) {
  if (k <= 0) return; const sc = backOut(k);
  g.save(); g.translate(x, y); g.scale(sc, sc); g.font = `800 ${size}px "Poppins", sans-serif`; const tw = g.measureText(s).width;
  g.fillStyle = bg; g.strokeStyle = '#140c1c'; g.lineWidth = size * .12; g.beginPath(); g.roundRect(-tw / 2 - size * .6, -size * .78, tw + size * 1.2, size * 1.56, size * .78); g.fill(); g.stroke();
  g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, 0, size * .05); g.restore();
}
function title(g, num, s, Wd, Ht, k, sc) {
  if (k <= 0) return;
  label(g, num, Wd / 2, Ht * .13, 150 * sc * backOut(k), '#ffd60a');
  label(g, s, Wd / 2, Ht * .13 + 128 * sc, 92 * sc * backOut(lin(k, .2, 1)), '#ffffff');
}
function viewfinder(g, Wd, Ht, sc, t, k = 1) {
  if (k <= 0) return; g.save(); g.globalAlpha = k; g.strokeStyle = '#ffffff'; g.lineWidth = 7 * sc; g.lineCap = 'round';
  const m = 70 * sc, l = 90 * sc, y0 = Ht * .08, y1 = Ht * .62;
  for (const [x, y, dx, dy] of [[m, y0, 1, 1], [Wd - m, y0, -1, 1], [m, y1, 1, -1], [Wd - m, y1, -1, -1]]) { g.beginPath(); g.moveTo(x, y + dy * l); g.lineTo(x, y); g.lineTo(x + dx * l, y); g.stroke(); }
  if (Math.floor(t * 2) % 2 === 0) { g.fillStyle = '#ff3a3a'; g.beginPath(); g.arc(m + 40 * sc, y0 + 44 * sc, 12 * sc, 0, 6.29); g.fill(); }
  g.fillStyle = '#ffffff'; g.font = `800 ${34 * sc}px Poppins`; g.textBaseline = 'middle'; g.fillText('REC', m + 62 * sc, y0 + 45 * sc); g.restore();
}
function badge(g, x, y, r, k, top, bottom, sc) {
  if (k <= 0) return; const s = backOut(k); g.save(); g.translate(x, y); g.scale(s, s);
  g.fillStyle = 'rgba(40,24,90,.85)'; g.strokeStyle = '#ffd60a'; g.lineWidth = 8 * sc;
  g.beginPath(); g.moveTo(-r, -r * .8); g.quadraticCurveTo(0, -r * 1.05, r, -r * .8); g.lineTo(r, 0); g.quadraticCurveTo(r * .8, r * .8, 0, r * 1.15); g.quadraticCurveTo(-r * .8, r * .8, -r, 0); g.closePath(); g.fill(); g.stroke();
  g.restore(); label(g, top, x, y - r * .3 * s, r * .62 * s, '#ffd60a'); label(g, bottom, x, y + r * .32 * s, r * .34 * s, '#ffffff');
}
function arrow(g, x0, y0, x1, y1, sc, k) {              // a hand-drawn yellow arrow
  if (k <= 0) return; const x = lerp(x0, x1, k), y = lerp(y0, y1, k), a = Math.atan2(y1 - y0, x1 - x0);
  g.save(); g.strokeStyle = '#ffd60a'; g.lineWidth = 10 * sc; g.lineCap = 'round'; g.shadowColor = 'rgba(0,0,0,.5)'; g.shadowBlur = 8 * sc;
  g.beginPath(); g.moveTo(x0, y0); g.lineTo(x, y); g.lineTo(x - Math.cos(a - .5) * 34 * sc, y - Math.sin(a - .5) * 34 * sc); g.moveTo(x, y); g.lineTo(x - Math.cos(a + .5) * 34 * sc, y - Math.sin(a + .5) * 34 * sc); g.stroke(); g.restore();
}
function plane2(g, x, y, s, k) {
  if (k <= 0) return; const sc = backOut(k); g.save(); g.translate(x, y); g.scale(sc, sc); g.rotate(-.25);
  g.fillStyle = '#ffffff'; g.strokeStyle = '#140c1c'; g.lineWidth = s * .08; g.lineJoin = 'round';
  g.beginPath(); g.moveTo(-s, 0); g.lineTo(s, -s * .7); g.lineTo(s * .2, s * .75); g.lineTo(-s * .05, s * .1); g.closePath(); g.fill(); g.stroke();
  g.fillStyle = '#d8dcec'; g.beginPath(); g.moveTo(-s * .05, s * .1); g.lineTo(s, -s * .7); g.lineTo(-s * .05, s * .55); g.closePath(); g.fill(); g.stroke(); g.restore();
}
function burst(g, s, x, y, sc, k, col = '#ffd60a') { if (k <= 0) return; g.save(); g.translate(x, y); g.scale(backOut(k), backOut(k)); g.fillStyle = col; g.strokeStyle = '#140c1c'; g.lineWidth = 7 * sc;
  g.beginPath(); for (let i = 0; i < 18; i++) { const a = i / 18 * 6.283, r = (i % 2 ? 70 : 140) * sc; g.lineTo(Math.cos(a) * r, Math.sin(a) * r); } g.closePath(); g.fill(); g.stroke(); g.restore();
  label(g, s, x, y, 60 * sc * backOut(k), '#ffffff'); }
function stamp(g, s, x, y, sc, k, col = '#e8323a', w = 600, rot = -.16) {
  if (k <= 0) return; const s2 = 1 + 1.5 * (1 - backOut(Math.min(1, k * 1.6))); g.save(); g.translate(x, y); g.rotate(rot); g.scale(s2, s2); g.globalAlpha = Math.min(1, k * 3);
  g.fillStyle = 'rgba(255,255,255,.85)'; g.fillRect(-w / 2 * sc, -70 * sc, w * sc, 140 * sc);
  g.strokeStyle = col; g.lineWidth = 12 * sc; g.strokeRect(-w / 2 * sc, -70 * sc, w * sc, 140 * sc); g.fillStyle = col; g.font = `800 ${84 * sc}px Poppins`; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillText(s, 0, 6 * sc); g.restore();
}
function clock(g, x, y, r, t, k) { if (k <= 0) return; const s = backOut(k); g.save(); g.translate(x, y); g.scale(s, s);
  g.fillStyle = '#ffffff'; g.strokeStyle = '#140c1c'; g.lineWidth = r * .12; g.beginPath(); g.arc(0, 0, r, 0, 6.29); g.fill(); g.stroke();
  g.lineCap = 'round'; g.lineWidth = r * .1; g.beginPath(); g.moveTo(0, 0); const a = t * 9; g.lineTo(Math.sin(a) * r * .75, -Math.cos(a) * r * .75); g.stroke();
  g.lineWidth = r * .13; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.sin(a / 12) * r * .45, -Math.cos(a / 12) * r * .45); g.stroke(); g.restore(); }
function notebook(g, t, Wd, Ht, sc) {   // her list: the same three, about him
  const t0 = W('They') - .1, t1 = W('Send') - .1, k = backOut(lin(t, t0, t0 + .35)), out = lin(t, t1 - .2, t1);
  if (k <= 0 || out >= 1) return;
  g.save(); g.translate(0, (1 - k) * Ht + out * Ht); g.fillStyle = 'rgba(14,10,24,.4)'; g.fillRect(0, -Ht, Wd, Ht * 3);
  const cx = Wd / 2, cy = Ht * .43, w = 760 * sc, h = 760 * sc;
  g.save(); g.translate(cx, cy); g.rotate(-.05);
  g.fillStyle = '#fbf8ee'; g.strokeStyle = '#2a1a2c'; g.lineWidth = 8 * sc; g.fillRect(-w / 2, -h / 2, w, h); g.strokeRect(-w / 2, -h / 2, w, h);
  g.strokeStyle = '#9ac4e8'; g.lineWidth = 3 * sc; for (let i = 0; i < 9; i++) { g.beginPath(); g.moveTo(-w / 2 + 20 * sc, -h / 2 + 160 * sc + i * 70 * sc); g.lineTo(w / 2 - 20 * sc, -h / 2 + 160 * sc + i * 70 * sc); g.stroke(); }
  g.strokeStyle = '#e88a9a'; g.beginPath(); g.moveTo(-w / 2 + 90 * sc, -h / 2); g.lineTo(-w / 2 + 90 * sc, h / 2); g.stroke();
  g.fillStyle = '#2a1a2c'; for (let i = 0; i < 7; i++) { g.beginPath(); g.arc(-w / 2 + 40 * sc, -h / 2 + 80 * sc + i * 100 * sc, 14 * sc, 0, 6.29); g.fill(); }
  g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillStyle = '#c8326a'; g.font = `700 ${64 * sc}px "Comic Sans MS", Poppins`; g.fillText('MY BROTHER:', -w / 2 + 120 * sc, -h / 2 + 100 * sc);
  const items = ['1. scapegoat', '2. human remote', '3. food tester'], ts = [W('made'), W('same'), W('list')];
  g.font = `700 ${56 * sc}px "Comic Sans MS", Poppins`; g.fillStyle = '#2f5aa8';
  items.forEach((s, i) => { const a = lin(t, ts[i] - .05, ts[i] + .15); if (a <= 0) return; g.globalAlpha = a; g.fillText(s, -w / 2 + 130 * sc, -h / 2 + 260 * sc + i * 140 * sc); g.globalAlpha = 1; });
  if (t >= W('you') - .05) { g.strokeStyle = '#e8323a'; g.lineWidth = 9 * sc; const a = lin(t, W('you') - .05, W('you') + .3); g.beginPath(); g.ellipse(-w / 2 + 300 * sc, -h / 2 + 100 * sc, 230 * sc, 70 * sc, -.05, 0, 6.29 * a); g.stroke(); }
  g.restore(); g.restore();
}
export function overlay(g, t, ctx) {
  const { W: Wd, H: Ht } = ctx, where = dyn.where, sc = Wd / 1080;
  const pop = (t0, d = .25) => backOut(lin(t, t0, t0 + d));
  const P = n => dyn.marks[n] && proj(dyn.marks[n], Wd, Ht);
  if (where === 'liv') {
    if (t < W('One') - .1) {
      label(g, 'HAVING A SIBLING', Wd / 2, Ht * .08, 78 * sc * pop(0, .3), '#ffffff');
      if (t >= W('3') - .05) { label(g, '3', Wd / 2, Ht * .08 + 125 * sc, 170 * sc * pop(W('3') - .05, .3), '#ffd60a'); label(g, 'SECRET ADVANTAGES', Wd / 2, Ht * .08 + 235 * sc, 70 * sc * pop(W('secret') - .05), '#ffd60a'); }
      const ps = P('sis'); const pb0 = P('bro'); if (ps && pb0 && t >= IMP + .5) pill(g, 'IT WAS HER!', (ps[0] + pb0[0]) / 2, ps[1] + 110 * sc, 40 * sc, '#ffffff', '#e8323a', lin(t, IMP + .5, IMP + .65));
      const pi = proj(V(IMPP.x, .3, IMPP.z), Wd, Ht); if (pi && t >= IMP - .02 && t < IMP + .2) burst(g, 'CRASH!', pi[0] + 60 * sc, pi[1] - 260 * sc, sc, lin(t, IMP - .02, IMP + .08));
    } else if (t < W('Two') - .1) {
      if (t < W('Broken') - .1) title(g, '01', 'THE SCAPEGOAT', Wd, Ht, lin(t, W('One') - .05, W('One') + .3), sc);
      else if (t < W('One', 2) - .1) { label(g, 'BROKEN VASE ✓', Wd / 2, Ht * .13, 80 * sc * pop(W('Broken') - .05), '#ffffff'); if (t >= W('Missing') - .05) label(g, 'MISSING COOKIES ✓', Wd / 2, Ht * .13 + 100 * sc, 76 * sc * pop(W('Missing') - .05), '#ffd60a'); }
      else { const ps = P('sis'); if (ps) arrow(g, Wd * .15, Ht * .2, ps[0] - 60 * sc, ps[1] - 200 * sc, sc, lin(t, W('finger') - .05, W('point'))); label(g, 'IT WAS HER.', Wd / 2, Ht * .13, 84 * sc * pop(W('finger') - .05), '#ffffff');
        if (t >= W('grounded') - .05 && ps) stamp(g, 'GROUNDED', Math.min(ps[0], Wd - 300 * sc), ps[1] - 120 * sc, sc, lin(t, W('grounded') - .05, W('grounded') + .3), '#e8323a', 560); }
    } else {
      if (t < W('The', 3) - .1) title(g, '02', 'THE HUMAN REMOTE', Wd, Ht, lin(t, W('Two') - .05, W('Two') + .3), sc);
      else if (t < W('solution') - .1) {
        const pb = P('bro'), pr = P('remote');
        if (pb && pr) { const k = lin(t, W('across') - .1, W('room')); g.save(); g.strokeStyle = '#ffd60a'; g.lineWidth = 7 * sc; g.setLineDash([18 * sc, 12 * sc]); g.beginPath(); g.moveTo(pb[0] + 60 * sc, pb[1]); g.lineTo(lerp(pb[0] + 60 * sc, pr[0] - 20 * sc, k), lerp(pb[1], pr[1] - 30 * sc, k)); g.stroke(); g.restore();
          if (k >= 1) pill(g, '3 METERS', (pb[0] + pr[0]) / 2, (pb[1] + pr[1]) / 2 - 70 * sc, 40 * sc, '#ffd60a', '#2a1a2c', lin(t, W('room'), W('room') + .2)); }
        if (t < W('Just') - .1) label(g, t >= W('up') - .05 ? 'TOO FAR.' : 'THE REMOTE?', Wd / 2, Ht * .13, 90 * sc * pop(t >= W('up') - .05 ? W('up') - .05 : W('The', 3) - .05), t >= W('up') - .05 ? '#ffd60a' : '#ffffff');
        else { label(g, 'JUST WAIT…', Wd / 2, Ht * .13, 90 * sc * pop(W('Just') - .05), '#ffffff'); clock(g, Wd / 2, Ht * .13 + 150 * sc, 70 * sc, t, lin(t, W('wait') - .05, W('wait') + .2)); }
      } else if (t < W('Hey') - .1) { label(g, 'THE SOLUTION', Wd / 2, Ht * .13, 96 * sc * pop(W('solution') - .05), '#ffd60a'); const ps = P('sis'); if (ps && t >= W('walks')) arrow(g, Wd * .82, Ht * .2, ps[0] + 70 * sc, ps[1] - 220 * sc, sc, lin(t, W('walks'), W('door'))); }
      else { const pb = P('bro'); if (pb && t < W('remote', 3) + .25) pill(g, '"PASS ME THE REMOTE."', Wd / 2, Ht * .14, 46 * sc, '#ffffff', '#2a1a2c', lin(t, W('Hey') - .05, W('Hey') + .2));
        if (t >= W('remote', 3) + .25) stamp(g, 'DELIVERED ✓', Wd / 2, Ht * .15, sc, lin(t, W('remote', 3) + .25, W('remote', 3) + .55), '#1a9a5a', 640, -.08); }
    }
  }
  if (where === 'kit') {
    if (t < W('Weird') - .1) title(g, '03', 'THE FOOD TESTER', Wd, Ht, lin(t, W('Three') - .05, W('Three') + .3), sc);
    else if (t < W('Your') - .05) { label(g, 'LEFTOVERS FROM…', Wd / 2, Ht * .13, 70 * sc * pop(W('Weird') - .05), '#ffffff'); label(g, '???', Wd / 2, Ht * .13 + 100 * sc, 100 * sc * pop(W('leftovers') + .1), '#8af05a'); }
    else if (t < W('Still') - .1) { const ps = P('sis'); label(g, 'SIBLING FIRST', Wd / 2, Ht * .13, 90 * sc * pop(W('Your') - .05), '#ffd60a'); if (ps) pill(g, 'TESTER', ps[0], ps[1] - 250 * sc, 40 * sc, '#8af05a', '#2a1a2c', lin(t, W('eats') - .05, W('eats') + .2)); }
    else if (t < W('Oh') - .1) {
      if (t < W('Safe') - .15) { const k = lin(t, W('Still') - .1, W('Still') + .15), o = lin(t, W('Safe') - .35, W('Safe') - .15); g.save(); g.globalAlpha = k * (1 - o); g.fillStyle = '#1a1a3a'; g.fillRect(0, 0, Wd, Ht);
        g.fillStyle = '#ffd23a'; g.beginPath(); g.arc(Wd / 2, Ht * .38, 120 * sc, 0, 6.29); g.fill(); g.restore(); if (k * (1 - o) > .3) label(g, 'THE NEXT DAY…', Wd / 2, Ht * .55, 90 * sc, '#ffffff', k * (1 - o)); }
      else { label(g, 'STILL ALIVE ✓', Wd / 2, Ht * .13, 90 * sc * pop(W('Safe') - .15), '#ffffff'); stamp(g, 'SAFE', Wd / 2, Ht * .26, sc, lin(t, W('Safe') - .05, W('Safe') + .25), '#1a9a5a', 400); }
    }
    else if (t < W('They') - .1) label(g, 'YOUR SIBLING?', Wd / 2, Ht * .13, 90 * sc * pop(W('Oh') - .05), '#ffffff');
    else if (t < W('Send') - .1) { }
    else { label(g, 'SEND THIS TO', Wd / 2, Ht * .13, 64 * sc * pop(W('Send') - .05), '#ffffff'); label(g, 'YOUR SIBLING', Wd / 2, Ht * .13 + 96 * sc, 92 * sc * pop(W('sibling', 4) - .05, .3), '#ffd60a'); plane2(g, Wd * .8, Ht * .3, 64 * sc, lin(t, W('sibling', 4), W('sibling', 4) + .25)); }
    if (t >= W('They') - .1 && t < W('Send') - .1) notebook(g, t, Wd, Ht, sc);
  }
}
