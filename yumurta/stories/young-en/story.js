// 3 secret advantages of being the youngest (English). Hook: the little one knocks the vase over in the first second, mom
// storms in and glares at the big brother. 01 the test pilot (big brother home at midnight: grounded; your turn: mom's too
// tired, "sure, whatever"), 02 the bodyguard (the cousin steals your couch spot; one yell and big brother walks in), 03 the
// innocent face (something breaks: everyone looks at the oldest; you're "the baby"), and the twist: the vase was you.
// Look: the approved bright reference toon look (REF_LOOK + toonify). Set: LIVING ROOM (x = 500).
import * as THREE from 'three';
import { stoneTex, woodTex, painted, flat, rng, D, shade } from '/engine/src/paint.js';
import { Toon, flap, blinkAt } from '/engine/src/toon.js';
import { toonify, REF_LOOK } from '/engine/src/toonworld.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { Smoke, glow, beam } from '/engine/src/fx.js';

export const NAME = 'young-en';
// the look: polish (the user's standard since Dec 2026: AO, set dressing, rim light, collars) unless --variant=none;
// --variant=3d swaps in the 3D egg-head prototype (comparison only)
const POLISH = true;
export const FPS = 30;
export let DUR = 29;
export const CUES = [];
export let CUTS = [];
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
const SETX = { liv: 500 };
const LV = SETX.liv;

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
  const [c, g] = cvs(512, 512), base = '#bfe3d2'; g.fillStyle = base; g.fillRect(0, 0, 512, 512);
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
  box(g, 12, .1, 10, X, -.05, 1, painted(woodTex({ base: '#c89c6e', rep: [6, 5] })));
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
  const win = plane(g, 1.15, .95, X - .6, 2.2, DOOR.z + .11, new THREE.MeshBasicMaterial({ color: HDR(.95, 1.15, 1.35) })); win.layers.set(1); win.userData.noShadow = true;
  box(g, .04, .95, .04, X - .6, 2.2, DOOR.z + .13, flat('#f4ece0'));
  plane(g, .7, .55, X + 2.2, 2.0, DOOR.z + .07, painted(frameTex()));
  // the couch
  const cm = flat('#6a94d0'), cd = flat(shade('#6a94d0', .82));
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
  if (POLISH) { spot(L, '#fff0dc', 8, [X - .6, 2.5, DOOR.z + .4], [X - 1.2, 1.1, .2], .9, 1024); spot(L, '#c8d8ff', 9, [X - 3.2, 2.6, 3.2], [X - .8, .8, -1.4], .8, 1024); }
  L.add(new THREE.HemisphereLight('#ffffff', '#9a8a80', 2.0));
  spot(L, '#fff4e6', 13, [X + 1.0, 3.2, 2.8], [X - .4, .4, -1.4], .9);
  { const p = new THREE.PointLight('#ffe0b0', 1.2, 7, 1.3); p.position.set(LV - 3.0, 1.6, -1.6); L.add(p); }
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

const IMPP = V(PED.x + .1, 0, PED.z + .5);
// ---------------------------------------------------------------- CAST (boys in trousers, mom in a dress)
const KID = { bodyW: 186, limb: 15, collar: true };
export const LOOK = {
  // the youngest: small, a yellow hoodie with a pocket, spiky brown hair, blue trousers
  kid: { ...KID, cloth: '#f4c430', pocket: true, hairStyle: 'spiky', hairColor: '#6a3a1e', height: 1.32, bodyW: 166, pants: '#3a5aa8', headW: 286 },
  // the big brother: tall, a green varsity jacket with a white stripe collar, dark trousers
  bro: { ...KID, cloth: '#2e9a6a', buttons: '#f4f0e6', hairStyle: 'crop', hairColor: '#2a1a14', height: 2.0, bodyW: 204, pants: '#2a2a3a', headW: 296 },
  // mom: a plum dress with gold buttons, long hair
  mom: { ...KID, body: 'robe', cloth: '#a83a6a', buttons: '#f4d860', hairStyle: 'long', hairColor: '#3a2a24', height: 2.02, bodyW: 200 },
  // the cousin: purple shirt, red cap, ginger hair, brown trousers
  cousin: { ...KID, cloth: '#7a5ae0', hairStyle: 'crop', hairColor: '#d8782a', hat: 'cap', hatColor: '#e8383a', height: 1.5, bodyW: 176, pants: '#5a4030' },
};
const KID0 = V(LV - 1.75, 0, -1.2), BRO0 = V(LV - 1.05, 0, -1.15), MOM0 = V(LV - 2.45, 0, -.5);
const MOMC = V(COUCH.x - .55, 0, -1.05), SPOT = V(COUCH.x + .45, 0, COUCH.z + .46), KIDC = V(COUCH.x + 1.25, 0, -1.05);
const INSIDE = V(DOOR.x + .05, 0, DOOR.z + .25), IN1 = V(DOOR.x - .1, 0, -1.2);

// ---------------------------------------------------------------- CAMERA (every key pinned to a word)
function cameraPath() {
  const wh = (t, pos, look, fov = 56, o = {}) => ({ t, dur: .28, move: 'whip', pos, look, fov, creep: .32, ...o });
  const keys = [
    // HOOK: the little one nudges the vase; crash; mom glares at the big brother
    { t: 0, pos: [PED.x + .8, 1.15, 1.35], look: [PED.x + .35, .95, PED.z + .2], fov: 56, creep: .3 },
    wh(IMP + .38, [LV - 1.65, 1.45, 3.2], [LV - 1.7, 1.05, -1.3], 62, { drift: .03 }),
    // 01 THE TEST PILOT: the big brother in front of the door, the little one peeking behind him
    wh(W('One') - .1, [DOOR.x - .35, 1.15, 1.7], [DOOR.x - .15, 1.2, -1.5], 56, { roll: .05, move: 'cut' }),
    wh(W('Home') - .1, [LV + .25, 1.5, 3.3], [LV + .25, 1.1, -1.4], 60, { drift: .03 }),
    wh(W('Grounded') - .05, [IN1.x - .35, 1.6, .2], [IN1.x, 1.55, IN1.z], 44, { creep: .5 }),
    wh(W('Your', 2) - .1, [LV + .25, 1.5, 3.3], [LV + .25, 1.1, -1.4], 60, { drift: .03 }),
    wh(W('Sure') - .1, [MOMC.x + .45, 1.75, .85], [MOMC.x, 1.68, MOMC.z], 48, { creep: .5 }),
    // 02 THE BODYGUARD: the couch
    wh(W('Two') - .1, [SPOT.x + .75, 1.3, 1.25], [SPOT.x, .72, SPOT.z], 54, { move: 'cut' }),
    wh(W('yell...') - .15, [KIDC.x + .25, .55, -.05], [KIDC.x, 1.0, KIDC.z], 62, { roll: -.06 }),
    wh(W('and') - .1, [LV + .3, 1.5, 3.2], [LV + .3, 1.1, -1.4], 60, { drift: .03 }),
    wh(W('Spot', 2) - .1, [SPOT.x + .6, 1.25, .95], [SPOT.x + .1, .75, SPOT.z], 50, { creep: .5 }),
    // 03 THE INNOCENT FACE: the shards; everyone looks at the oldest; the baby
    wh(W('Three') - .1, [PED.x + .2, 1.05, .9], [PED.x + .05, .2, PED.z + .75], 48, { move: 'cut' }),
    wh(W('Everyone') - .1, [LV - 1.45, 1.5, 3.4], [LV - 1.45, 1.1, -1.2], 62, { drift: .03 }),
    wh(W('You') - .1, [KID0.x + .05, 1.1, .15], [KID0.x, 1.08, KID0.z], 48, { creep: .5 }),
    wh(W("You'd") - .1, [MOM0.x + .45, 1.75, .75], [MOM0.x, 1.68, MOM0.z], 48, { creep: .5 }),
    { t: W('Oh') - .1, dur: 1.2, move: 'glide', pos: [KID0.x + .05, 1.1, -.25], look: [KID0.x, 1.1, KID0.z], fov: 42, creep: .6 },
    { t: W('Send') - .1, dur: .6, move: 'glide', pos: [LV - 1.4, 1.5, 3.0], look: [LV - 1.4, 1.1, -1.2], fov: 58, creep: .3 },
  ];
  CUTS = keys.filter(k => k.move === 'cut').map(k => ({ t: k.t, frames: 5, zoom: .06 }));
  const cp = new CamPath(keys, { fps: FPS });
  cp.kick(IMP + .01, .45); cp.kick(W('Grounded') + .02, .45); cp.kick(W('yell...') + .05, .45); cp.kick(W('Spot', 2) + .02, .35); cp.kick(W('That', 2) + .05, .35);
  return cp;
}

// ---------------------------------------------------------------- SETUP
export async function setup(ctx) {
  C = ctx; W = wordTimes(ctx.words);
  DUR = Math.ceil((ctx.words[ctx.words.length - 1].end + 1.7) * FPS) / FPS;
  const { scene } = ctx;
  scene.background = new THREE.Color('#2a3048');
  buildLiving(scene);
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, scene);
  cast.kidS = new Toon({ ...LOOK.kid, body: 'seat' }, scene); cast.cousinS = new Toon({ ...LOOK.cousin, body: 'seat' }, scene);
  dyn.sparkle = new Smoke(scene, { color: '#ffe680', maxPoints: 200, H: ctx.H, additive: true });
  dyn.water = new Smoke(scene, { color: '#9ad8ff', maxPoints: 80, H: ctx.H });
  dyn.puff = new Smoke(scene, { color: '#ffffff', maxPoints: 120, H: ctx.H });
  dyn.cam = cameraPath();
  toonify(scene);
}

// ---------------------------------------------------------------- PER FRAME
const SHADE = { liv: '#ece2e8' };
const KEYPOS = { liv: V(LV + 1.0, 3.2, 2.8) };
const walkTo = (t, t0, t1, a, b) => { const k = S(lin(t, t0, t1)); return [lerp(a.x, b.x, k), lerp(a.z, b.z, k), t > t0 && t < t1]; };

export function frame(t, ctx) {
  const { cam } = ctx;
  const cp = dyn.cam.apply(cam, t);
  const where = 'liv';
  sets.liv.g.visible = true; for (const L of Object.values(dyn.rigs)) L.visible = true;
  ctx.scene.fog = new THREE.Fog('#2a2a34', 30, 80);
  for (const c of Object.values(cast)) { c.hide(); c.mesh.rotation.z = 0; }
  for (const k of ['sparkle', 'water', 'puff']) dyn[k].wisps.length = 0;
  const bl = (seed, ...sw) => blinkAt(t, seed, sw, FPS);
  const put = (name, x, z, p, { y = 0, scale = 1, pitch = 0 } = {}) => {
    const c = cast[name]; c.show(); c.place(x, y, z, cam, [1, 1, 1], scale, pitch);
    c.draw({ shade: SHADE.liv, lit: -1, rim: { color: '#ffd8a0', a: .75, w: .36 }, ...p }); c.castFrom(KEYPOS.liv); return c;
  };
  const seatY = name => COUCH.seat - .272 * LOOK[name].height + .02;
  const walkP = (on, ph = 0) => on ? { bob: Math.abs(Math.sin(t * 9 + ph)) * 8, armL: [20 + Math.sin(t * 9 + ph) * 16, 10], armR: [20 - Math.sin(t * 9 + ph) * 16, 10] } : {};
  const tiptoe = on => on ? { bob: Math.abs(Math.sin(t * 6)) * 14, armL: [60, 70], armR: [60, 70], lean: 8 } : {};
  const idle = (ph = 0) => ({ bob: Math.abs(Math.sin(t * 2.2 + ph)) * 3 });
  const jumpAt = t0 => { const u = (t - t0) / .4; return u > 0 && u < 1 ? { bob: -Math.sin(Math.PI * u) * 46 } : {}; };
  const poof = (p, t0, size = .3) => { const u = t - t0; if (u < 0 || u > .9) return; dyn.puff.wisps.push({ n: 18, size, alpha: .6 * (1 - u / .9), speed: 0, seed: 4, path: (uu, tt, i) => { const a = i * 2.4, r = .15 + u * .9; return [p.x + Math.cos(a) * r, p.y + Math.sin(a) * r * .7, p.z + .2]; } }); };
  const look = { ...REF_LOOK, inkWidth: 1.45, bloom: .12 };          // less bloom: the white faces were blowing out
  const talk = (a, b) => t >= a && t < b ? flap(C.env, t, FPS) : 0;
  let focus = null; dyn.marks = {};
  const one = W('One') - .1, two = W('Two') - .1, three = W('Three') - .1;

  // the vase: nudged, tips, smashes at IMP; the shards stay on the floor in the hook and in part three
  const top = .9, tip = S(lin(t, .22, .42)), fall = lin(t, .42, IMP);
  dyn.vase.visible = t < IMP;
  if (t < IMP) { const y = fall > 0 ? top - (top - .02) * fall * fall : top; dyn.vase.position.set(PED.x + .1 * fall, y, PED.z + .5 * fall); dyn.vase.rotation.set(tip * .45 + fall * 1.15, 0, -tip * .15 - fall * .4); }
  const shardsOn = t >= IMP && (t < one || t >= three);
  const fly = (o, t2, y0) => { const G = 7, [vx, vy, vz] = o.v, tl = (vy + Math.sqrt(vy * vy + 2 * G * y0)) / G, tt = Math.min(t2, tl);
    o.m.position.set(IMPP.x + vx * tt, Math.max(.012, y0 + vy * tt - G * tt * tt / 2), IMPP.z + vz * tt); return [tt, tt >= tl]; };
  for (const o of dyn.shards) { o.m.visible = shardsOn; if (!shardsOn) continue; const [tt, landed] = fly(o, t >= three ? 9 : t - IMP, .1);
    o.m.rotation.set(landed ? Math.PI / 2 + o.rest[0] * .1 : o.spin[0] * tt, landed ? o.rest[1] : o.spin[1] * tt, landed ? 0 : o.spin[2] * tt); }
  for (const o of dyn.fFlowers) { o.m.visible = shardsOn; if (!shardsOn) continue; const [tt, landed] = fly(o, t >= three ? 9 : t - IMP, .2); o.m.rotation.set(0, o.v[0], landed ? Math.PI / 2 : o.spin[2] * tt); if (landed) o.m.position.y = .03; }
  if (t >= IMP && t < IMP + .5) dyn.water.wisps.push({ n: 26, size: .03, alpha: .9 * (1 - lin(t, IMP + .25, IMP + .5)), speed: 0, seed: 9, path: (u, tt, i) => { const a = i * 2.4, sp = .5 + (i % 5) * .2, k = t - IMP; return [IMPP.x + Math.cos(a) * sp * k, .08 + (1.6 + (i % 3) * .5) * k - 3.5 * k * k, IMPP.z + Math.sin(a) * sp * k * .6]; } });
  dyn.remote.position.set(SIDE.x, .63, SIDE.z); dyn.remote.rotation.set(0, .4, 0);
  let doorK = 0;

  if (t < one) {
    // ================= HOOK =================
    const after = t >= IMP + .1, momIn = t >= IMP + .35;
    put('kid', KID0.x, KID0.z, { expr: t < IMP ? (t > .15 ? 'grin' : 'focused') : after ? 'smile' : 'surprised', look: after ? -.3 : -.5, gazeX: after ? -.6 : -.7, gazeY: after ? -.6 : .3, blink: bl(2, IMP),
      armL: t < .45 ? [lerp(20, 80, lin(t, .05, .22)), 10] : [20, 10], armR: after ? [40, 120] : [20, 10], tilt: after ? Math.sin(t * 5) * 6 : 0 });
    put('bro', BRO0.x, BRO0.z, { expr: momIn ? 'worried' : after ? 'surprised' : 'neutral', look: -.4, gazeX: -.6, blink: bl(4, IMP), sweat: momIn ? .9 : 0, ...jumpAt(IMP + .05), armL: momIn ? [60, 90] : [20, 10], armR: momIn ? [60, 90] : [20, 10] });
    if (momIn) { const [x, z, w] = walkTo(t, IMP + .35, IMP + .9, V(MOM0.x - .8, 0, MOM0.z), MOM0); put('mom', x, z, { expr: 'angry', look: .4, gazeX: .7, blink: bl(6), brow: 1, ...walkP(w), ...(w ? {} : { armL: [40, -70], armR: [40, -70] }) }); }
    dyn.marks.bro = cast.bro.toWorld(0, 0); dyn.marks.kid = cast.kid.toWorld(0, 0);
    focus = t < IMP + .38 ? V(PED.x + .3, .9, PED.z + .3) : V(LV - 1.6, 1.1, -1.2);
  } else if (t < two) {
    // ================= 01 THE TEST PILOT =================
    const night = t >= W('Home') - .1 && t < W('Your', 2) - .1, mine = t >= W('Your', 2) - .1;
    if (t < W('Home') - .1) {                                    // big brother first, the little one peeking from behind him
      put('kid', DOOR.x + .1, -1.75, { expr: 'smile', look: -.2, gazeX: -.4, blink: bl(8), ...idle(1), armL: [60, 40] }, { scale: .98 });
      put('bro', DOOR.x - .3, -1.4, { expr: 'proud', look: .1, blink: bl(9), ...idle(), armL: [40, -70], armR: t >= W('tried') ? [150, -20] : [40, -70] });
      focus = V(DOOR.x - .2, 1.4, -1.5);
    } else if (night) {                                          // home at midnight: he tiptoes in; mom is waiting
      doorK = S(lin(t, W('Home') - .2, W('Home') + .2)) * (1 - S(lin(t, W('Grounded') + .4, W('Grounded') + .8)));
      const [x, z, w] = walkTo(t, W('Home'), W('Grounded') - .1, INSIDE, IN1);
      const caught = t >= W('Grounded') - .1;
      put('bro', x, z, { expr: caught ? 'worried' : 'focused', look: -.4, gazeX: -.6, blink: bl(10, W('Grounded')), sweat: caught ? 1 : 0, ...(caught ? { ...jumpAt(W('Grounded') - .1), armL: [60, 90], armR: [60, 90] } : tiptoe(w)) });
      put('mom', MOMC.x, MOMC.z, { expr: 'angry', look: .5, gazeX: .7, blink: bl(11), brow: 1, armL: [40, -70], armR: caught ? [95, 0] : [40, -70], ...idle() });
      dyn.marks.bro = cast.bro.toWorld(0, 0); focus = caught ? V(IN1.x, 1.55, IN1.z) : V(LV, 1.1, -1.3);
    } else if (mine) {                                           // your turn: mom is too tired to care
      doorK = S(lin(t, W('Your', 2) - .2, W('Your', 2) + .2));
      const [x, z, w] = walkTo(t, W('Your', 2), W('tired') - .1, INSIDE, IN1);
      put('kid', x, z, { expr: t >= W('Sure') ? 'grin' : 'focused', look: -.4, gazeX: -.6, blink: bl(12), ...(w ? tiptoe(true) : t >= W('Sure') ? { armR: [150, -20], ...jumpAt(W('whatever') + .1) } : idle()) });
      put('mom', MOMC.x, MOMC.z, { expr: 'neutral', look: .4, gazeX: .5, lid: .75, blink: bl(13), tilt: -8, armL: [20, 10], armR: t >= W('Sure') ? [70, 40] : [20, 10], bob: Math.sin(t * 1.5) * 3, mouth: talk(W('Sure') - .05, W('whatever') + .8) });
      dyn.marks.mom = cast.mom.toWorld(0, 0); focus = t >= W('Sure') - .1 ? V(MOMC.x, 1.6, MOMC.z) : V(LV, 1.1, -1.3);
    }
  } else if (t < three) {
    // ================= 02 THE BODYGUARD =================
    const yell = t >= W('yell...') - .15, broIn = t >= W('and') - .1, back = t >= W('Spot', 2) - .15;
    if (!back) put('cousinS', SPOT.x, SPOT.z, { expr: broIn ? 'worried' : 'smug', look: .3, gazeX: .5, blink: bl(14), sweat: broIn ? 1 : 0, armL: [40, -70], armR: [40, -70] }, { y: seatY('cousin') });
    else { const k = S(lin(t, W('Spot', 2) - .15, W('Spot', 2) + .35)); put('cousin', lerp(SPOT.x, SPOT.x - 1.3, k), lerp(SPOT.z + .3, -1.0, k), { expr: 'worried', look: -.6, gazeX: -.7, blink: bl(14), sweat: 1, ...jumpAt(W('Spot', 2) - .15), ...(k < 1 ? walkP(true) : {}) }); poof(V(SPOT.x, .9, SPOT.z + .2), W('Spot', 2) - .1, .25); }
    if (!back) put('kid', KIDC.x, KIDC.z, { expr: yell ? 'angry' : 'worried', look: -.4, gazeX: -.6, blink: bl(15), brow: yell ? 1 : 0, mouth: talk(W('yell') + .3, W('and') - .1), ...(yell && t < W('and') ? { armL: [150, -10], armR: [150, -10], bob: Math.abs(Math.sin(t * 20)) * 5 } : { armL: [20, 10], armR: [30, 20] }) });
    else put('kidS', SPOT.x + .1, SPOT.z, { expr: 'smug', look: .2, blink: bl(16), armL: [40, -70], armR: [40, -70], lid: .2 }, { y: seatY('kid') });
    if (broIn) { doorK = S(lin(t, W('and') - .2, W('and') + .2)); const [x, z, w] = walkTo(t, W('and'), W('in.') - .05, INSIDE, V(KIDC.x - .1, 0, -1.4));
      put('bro', x, z, { expr: 'angry', look: -.4, gazeX: -.6, blink: bl(17), brow: 1, ...(w ? walkP(true) : { armL: [40, -70], armR: [40, -70] }) }); }
    dyn.marks.kid = (back ? cast.kidS : cast.kid).toWorld(0, 0);
    focus = t >= W('yell...') - .15 && t < W('and') - .1 ? V(KIDC.x, 1.0, KIDC.z) : V(COUCH.x + .5, .9, COUCH.z + .3);
  } else {
    // ================= 03 THE INNOCENT FACE =================
    const all = t >= W('Everyone') - .1, baby = t >= W('You') - .1, twist = t >= W('Oh') - .1, was = t >= W('That', 2) - .05;
    put('kid', KID0.x, KID0.z, { expr: was ? 'grin' : twist ? 'smug' : baby ? 'smile' : 'neutral', look: twist ? .15 : 0, gazeX: twist ? .4 : 0, gazeY: baby && !twist ? -.6 : 0, lid: twist ? .35 : 0, blink: bl(18), armL: [20, 10], armR: [20, 10], ...idle() });
    put('bro', BRO0.x + .1, BRO0.z, { expr: all ? 'worried' : 'surprised', look: -.3, gazeX: -.5, blink: bl(19), sweat: all ? 1 : 0, armL: all ? [125, 70] : [20, 10], armR: all ? [125, 70] : [20, 10] });
    const sweet = t >= W("You'd") - .1 && t < W('Oh') - .1;
    put('mom', MOM0.x, MOM0.z, sweet ? { expr: 'smile', look: .5, gazeX: .7, blink: bl(20), tilt: 10, armL: [60, 100], armR: [60, 100], mouth: talk(W("You'd") - .05, W('never') + .55) } : { expr: 'angry', look: .5, gazeX: .7, blink: bl(20), brow: 1, armR: all ? [92, 0] : [40, -70], armL: [40, -70] });
    if (all) put('cousin', BRO0.x + .62, BRO0.z + .3, { expr: 'smug', look: -.5, gazeX: -.7, blink: bl(21), armL: [92, 0] });
    if (baby && !twist) { const h = cast.kid.toWorld(0, 0); dyn.sparkle.wisps.push({ n: 16, size: .03, alpha: .9, speed: .5, seed: 5, path: (u, tt, i) => { const a = i * 2.4 + tt * 1.8; return [h.x + Math.cos(a) * .35, h.y + .25 + Math.sin(a) * .2, h.z + .1]; } }); }
    dyn.marks.bro = cast.bro.toWorld(0, 0); dyn.marks.kid = cast.kid.toWorld(0, 0);
    focus = baby ? cast.kid.toWorld(0, 200) : t < W('Everyone') - .1 ? V(PED.x + .05, .2, PED.z + .75) : V(LV - 1.5, 1.1, -1.2);
    if (twist && !was) { look.vignette = .06 + .25 * lin(t, W('Oh'), W('That', 2)); }
  }
  dyn.door.rotation.y = doorK * 1.6;
  for (const k of ['sparkle', 'water', 'puff']) dyn[k].update(t);
  if (focus) Object.assign(look, { focus: cam.position.distanceTo(focus), coc: 3.2, range: 2.5 });
  look.blur = cp.moving > .15 ? 16 : 0;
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
function halo(g, x, y, r, sc, k) { if (k <= 0) return; const s = backOut(k); g.save(); g.translate(x, y); g.scale(s, s);
  g.strokeStyle = '#140c1c'; g.lineWidth = 22 * sc; g.beginPath(); g.ellipse(0, 0, r, r * .28, 0, 0, 6.29); g.stroke();
  g.strokeStyle = '#ffd60a'; g.lineWidth = 13 * sc; g.shadowColor = '#fff2a0'; g.shadowBlur = 30 * sc; g.beginPath(); g.ellipse(0, 0, r, r * .28, 0, 0, 6.29); g.stroke(); g.restore(); }
export function overlay(g, t, ctx) {
  const { W: Wd, H: Ht } = ctx, sc = Wd / 1080;
  const pop = (t0, d = .25) => backOut(lin(t, t0, t0 + d));
  const P = n => dyn.marks[n] && proj(dyn.marks[n], Wd, Ht);
  if (t < W('One') - .1) {
    label(g, 'BEING THE YOUNGEST', Wd / 2, Ht * .08, 76 * sc * pop(0, .3), '#ffffff');
    if (t >= W('3') - .05) { label(g, '3', Wd / 2, Ht * .08 + 125 * sc, 170 * sc * pop(W('3') - .05, .3), '#ffd60a'); label(g, 'SECRET ADVANTAGES', Wd / 2, Ht * .08 + 235 * sc, 70 * sc * pop(W('secret') - .05), '#ffd60a'); }
    const pi = proj(V(IMPP.x, .3, IMPP.z), Wd, Ht); if (pi && t >= IMP - .02 && t < IMP + .3) burst(g, 'CRASH!', pi[0] + 60 * sc, pi[1] - 260 * sc, sc, lin(t, IMP - .02, IMP + .08));
    const pb = P('bro'); if (pb && t >= IMP + .9) pill(g, '"HIM?!"', Math.min(pb[0], Wd - 160 * sc), Ht * .58, 44 * sc, '#ffffff', '#e8323a', lin(t, IMP + .9, IMP + 1.05));
  } else if (t < W('Two') - .1) {
    if (t < W('Home') - .1) title(g, '01', 'THE TEST PILOT', Wd, Ht, lin(t, W('One') - .05, W('One') + .3), sc);
    else if (t < W('Your', 2) - .1) {
      label(g, 'HOME AT MIDNIGHT?', Wd / 2, Ht * .12, 80 * sc * pop(W('Home') - .05), '#ffffff');
      if (t < W('Grounded') - .05) clock(g, Wd / 2, Ht * .12 + 170 * sc, 80 * sc, t, lin(t, W('midnight') - .05, W('midnight') + .2));
      else { const pb = P('bro'); stamp(g, 'GROUNDED', Wd / 2, pb ? Math.max(Ht * .3, pb[1] - 250 * sc) : Ht * .3, sc, lin(t, W('Grounded') - .05, W('Grounded') + .3), '#e8323a', 600);
        if (t >= W('month') - .05) label(g, '1 MONTH', Wd / 2, Ht * .12 + 120 * sc, 76 * sc * pop(W('month') - .05), '#ffd60a'); }
    } else {
      label(g, 'YOUR TURN…', Wd / 2, Ht * .12, 84 * sc * pop(W('Your', 2) - .05), '#ffffff');
      if (t >= W('Sure') - .05) pill(g, '"SURE, WHATEVER."', Wd / 2, Ht * .12 + 130 * sc, 50 * sc, '#ffd60a', '#2a1a2c', lin(t, W('Sure') - .05, W('Sure') + .2));
    }
  } else if (t < W('Three') - .1) {
    if (t < W('Your', 3) - .1) title(g, '02', 'THE BODYGUARD', Wd, Ht, lin(t, W('Two') - .05, W('Two') + .3), sc);
    else if (t < W('One', 2) - .1) { label(g, 'MY SPOT!', Wd / 2, Ht * .12, 92 * sc * pop(W('spot') - .05), '#ffffff'); }
    else if (t < W('and') - .1) { const pk = P('kid'); burst(g, 'HEEEY!', pk ? pk[0] - 60 * sc : Wd * .4, Ht * .2, sc, lin(t, W('yell') + .28, W('yell') + .42), '#ff6a3a'); }
    else if (t < W('Spot', 2) - .1) label(g, 'BIG BROTHER', Wd / 2, Ht * .12, 92 * sc * pop(W('big', 2) - .05), '#ffd60a');
    else stamp(g, 'RETURNED ✓', Wd / 2, Ht * .15, sc, lin(t, W('Spot', 2) - .05, W('Spot', 2) + .3), '#1a9a5a', 640, -.08);
  } else if (t < W('Send') - .1) {
    if (t < W('Everyone') - .1) { title(g, '03', 'THE INNOCENT FACE', Wd, Ht, lin(t, W('Three') - .05, W('Three') + .3), sc);
      if (t >= W('breaks') - .05) label(g, 'SOMETHING BROKE…', Wd / 2, Ht * .6, 66 * sc * pop(W('breaks') - .05), '#ffffff'); }
    else if (t < W('You') - .1) { label(g, 'EVERYONE LOOKS AT…', Wd / 2, Ht * .1, 70 * sc * pop(W('Everyone') - .05), '#ffffff'); const pb = P('bro');
      if (pb) { arrow(g, Wd * .12, Ht * .17, pb[0] - 70 * sc, Ht * .3, sc, lin(t, W('looks'), W('oldest'))); if (t >= W('oldest') - .05) pill(g, 'THE OLDEST', pb[0], Ht * .2, 46 * sc, '#ffd60a', '#2a1a2c', lin(t, W('oldest') - .05, W('oldest') + .2)); } }
    else if (t < W('Oh') - .1) { const pk = proj(cast.kid.toWorld(0, 0).add(V(0, .62, 0)), Wd, Ht);
      if (pk && t < W("You'd") - .1) halo(g, pk[0], Math.max(Ht * .08, pk[1]), 190 * sc, sc, lin(t, W('baby') - .1, W('baby') + .2));
      if (t >= W('baby') - .1 && t < W("You'd") - .1) label(g, '"THE BABY"', Wd / 2, Ht * .5, 92 * sc * pop(W('baby') - .1), '#ffffff');
      if (t >= W('never') - .1) pill(g, "YOU'D NEVER.", Wd / 2, Ht * .12, 58 * sc, '#ffffff', '#2a1a2c', lin(t, W('never') - .1, W('never') + .1)); }
    else if (t < W('That', 2) - .05) label(g, 'THAT BROKEN VASE?', Wd / 2, Ht * .12, 80 * sc * pop(W('broken') - .05), '#ffffff');
    else stamp(g, 'IT WAS YOU.', Wd / 2, Ht * .15, sc, lin(t, W('That', 2) - .05, W('That', 2) + .3), '#e8323a', 660);
  } else { label(g, 'SEND THIS TO', Wd / 2, Ht * .13, 64 * sc * pop(W('Send') - .05), '#ffffff'); label(g, 'THE YOUNGEST', Wd / 2, Ht * .13 + 96 * sc, 92 * sc * pop(W('youngest', 2) - .05, .3), '#ffd60a'); plane2(g, Wd * .8, Ht * .3, 64 * sc, lin(t, W('youngest', 2), W('youngest', 2) + .25)); }
}
