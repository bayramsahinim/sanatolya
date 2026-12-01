// 3 secret advantages of being left-handed (English) — third in the series after short-en and tall-en, same kids and sets.
// Hook: a class writing, every hand a right hand but one. 01 dinner (the right-handers bump elbows; the lefty in the corner
// seat eats in peace), 02 the mouse (a 2D desk card, top-down: right-handers click with the snack hand so the chips wait;
// the lefty clicks with the right and eats with the left: zero breaks), 03 sports (tennis in the gym: everyone trains against right-handers, a lefty shows up, nobody knows what to do).
// Sets: GYM (0) + a tennis net, CLASS (200), DINNER (400, new). BED (100) and CONCERT (300) are built but not shot.
// Every cue is pinned to a word of voice/words.json: W('word', n) = start of the n-th match.
import * as THREE from 'three';
import { stoneTex, woodTex, painted, flat, rng, D, shade } from '/engine/src/paint.js';
import { Toon, flap, blinkAt } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { Smoke, glow, beam } from '/engine/src/fx.js';

export const NAME = 'left-en';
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
const SETX = { gym: 0, bed: 100, cls: 200, con: 300, din: 400 };
const DN = SETX.din;
const CN = SETX.con;
const GY = SETX.gym, BD = SETX.bed, CL = SETX.cls;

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

// ---------------------------------------------------------------- GYM (x = 0): photo day
const CHART = V(GY - 1.25, 0, -2.9);           // the height chart on the back wall
const PAIR = { tall: V(GY - .55, 0, -2.38), short: V(GY + .12, 0, -2.44) };
const ROW_Z = -2.0, RISER = .5, FRONT = V(GY + .02, 0, -1.05);
const ROWX = [-1.6, -.95, -.32, .32, .95, 1.6];
function buildGym(scene) {
  const X = GY, g = new THREE.Group(); scene.add(g);
  box(g, 16, .1, 12, X, -.05, 1, painted(woodTex({ base: '#e4c896', rep: [10, 6] })));
  // court lines on the floor
  const line = flat('#f4f0e6'); box(g, 12, .005, .07, X, .003, -.2, line); box(g, .07, .005, 4, X + 3.2, .003, -1, line);
  const lower = painted(gymWallTex()), upper = painted(brickTex());
  plane(g, 16, 1.6, X, .8, -3, lower); plane(g, 16, 3.4, X, 3.3, -3, upper);
  box(g, 16, .1, .08, X, 1.62, -2.96, flat('#f4c040'));                          // a yellow rail on top of the padding
  for (const s of [-1, 1]) { plane(g, 12, 1.6, X + s * 6, .8, 1, lower, -s * Math.PI / 2); plane(g, 12, 3.4, X + s * 6, 3.3, 1, upper, -s * Math.PI / 2); }
  // high windows (daylight), the banner, the height chart
  for (const x of [-3.6, -1.2, 1.2, 3.6]) { box(g, 1.7, 1.1, .06, X + x, 3.9, -2.97, flat('#f4f0e6'));
    const w = plane(g, 1.5, .92, X + x, 3.9, -2.93, new THREE.MeshBasicMaterial({ color: HDR(1.6, 1.9, 2.3) })); w.layers.set(1); w.userData.noShadow = true;
    box(g, .05, .92, .05, X + x, 3.9, -2.91, flat('#f4f0e6')); }
  plane(g, 3.2, .6, X + 2.6, 2.75, -2.95, painted(bannerTex()));
  box(g, .5, 2.3, .04, CHART.x, 1.15, CHART.z - .06, flat('#8a5a34'));
  plane(g, .42, 2.2, CHART.x, 1.12, CHART.z - .03, new THREE.MeshLambertMaterial({ map: rulerTex() }));
  // a basketball hoop on the side wall, a ball, a bench
  box(g, 1.2, .8, .06, X + 5.9, 3.0, -1, flat('#f4f0e6'), [0, -Math.PI / 2, 0]);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(.24, .02, 8, 24), flat('#e8603a')); rim.rotation.x = Math.PI / 2; rim.position.set(X + 5.6, 2.75, -1); g.add(rim);
  ball(g, .12, X + 2.6, .12, -2.6, flat('#e8803a'));
  box(g, 3, .08, .4, X - 3.6, .45, -2.6, flat('#b8844a')); for (const s of [-1, 1]) box(g, .08, .45, .35, X - 3.6 + s * 1.3, .22, -2.6, flat('#7a5a3a'));
  // the riser the back row stands on
  box(g, 5.0, RISER, .8, X, RISER / 2, ROW_Z - .05, painted(woodTex({ base: '#b87a48', rep: [4, 1] }))); box(g, 5.0, .04, .82, X, RISER + .02, ROW_Z - .05, flat('#8a5a34'));
  // the photographer's camera on a tripod (in the foreground of the photo shots)
  const tri = new THREE.Group(); g.add(tri); tri.position.set(X + .9, 0, 2.0); dyn.tripod = tri; tri.position.set(X + 1.05, 0, 3.0);
  for (let k = 0; k < 3; k++) { const a = k / 3 * 6.283; cyl(tri, .015, .02, 1.45, Math.cos(a) * .22, .7, Math.sin(a) * .22, flat('#2a2a34'), [Math.sin(a) * .15, 0, -Math.cos(a) * .15], 6); }
  box(tri, .36, .24, .2, 0, 1.5, 0, flat('#2a2a34')); cyl(tri, .08, .09, .2, 0, 1.5, -.18, flat('#3a3a48'), [Math.PI / 2, 0, 0], 16);
  dyn.flashBulb = lamp(tri, new THREE.BoxGeometry(.14, .06, .04), 0, 1.68, -.06, HDR(1.2, 1.2, 1.3));
  // ceiling lamps: the visible warm key
  const bulb = new THREE.SphereGeometry(.18, 16, 10);
  for (const x of [-2.5, 0, 2.5]) { cyl(g, .3, .45, .25, X + x, 4.85, -1.2, flat('#4a4a58'), [0, 0, 0], 16); lamp(g, bulb, X + x, 4.72, -1.2, HDR(3.2, 2.6, 1.5)); }
  box(g, 16, .2, 12, X, 5.1, 1, flat('#c8ccd8'));
  const L = rigOf(scene, 'gym');
  L.add(new THREE.HemisphereLight('#cfe0ff', '#7a6050', 1.05));
  spot(L, '#ffe4b8', 26, [X + .6, 4.7, -.6], [X - .2, 0, -2.0], 1.0);
  for (const x of [-2.5, 2.5]) { const p = new THREE.PointLight('#ffd8a8', 2.6, 9, 1.4); p.position.set(X + x, 4.5, -1.2); L.add(p); }
  spot(L, '#cfe4ff', 10, [X - 1.2, 4.0, -3.6], [X + .5, 0, 1], .7);
  sets.gym = { g }; shadows(g);
}

// ---------------------------------------------------------------- BED (x = 100): the bedroom at night
const BED = { x0: BD - 1.15, x1: BD + 1.15, z: -1.4, d: 1.0, top: .55 };
const SHELF = { x: BD + 2.45, y: 2.32 }, CHAIR = { x: BD + 2.5, z: -1.72 };
function buildBed(scene) {
  const X = BD, g = new THREE.Group(); scene.add(g);
  box(g, 12, .1, 10, X, -.05, 1, painted(woodTex({ base: '#8a6248', rep: [6, 5] })));
  plane(g, 3.4, 1.6, X + .2, .01, -.2, painted(rugTex()), 0).rotation.x = -Math.PI / 2;
  const paper = painted(starPaperTex()); paper.map.repeat.set(5, 2);
  plane(g, 12, 3.6, X, 1.8, -2.3, paper); plane(g, 10, 3.6, X - 3.5, 1.8, 1, paper, Math.PI / 2); plane(g, 10, 3.6, X + 3.5, 1.8, 1, paper, -Math.PI / 2);
  plane(g, 12, .9, X, .45, -2.27, painted(woodTex({ base: '#b88a5a', rep: [8, 1], vertical: true })));
  box(g, 12, .06, .06, X, .92, -2.24, flat('#6a4a30'));
  box(g, 12, .2, 10, X, 3.6, 1, flat('#3a3474'));
  // the window with the moon
  const wx = X + .9, wy = 2.35;
  box(g, 1.3, 1.5, .08, wx, wy, -2.26, flat('#f2ece0'));
  const view = plane(g, 1.1, 1.3, wx, wy, -2.21, new THREE.MeshBasicMaterial({ map: nightTex(), color: HDR(1.1, 1.1, 1.2) })); view.layers.set(1); view.userData.noShadow = true;
  dyn.moon = lamp(g, new THREE.CircleGeometry(.16, 24), wx + .22, wy + .3, -2.2, HDR(2.6, 2.5, 2.0));
  box(g, .05, 1.3, .05, wx, wy, -2.17, flat('#f2ece0')); box(g, 1.1, .05, .05, wx, wy, -2.17, flat('#f2ece0'));
  for (const s of [-1, 1]) box(g, .35, 1.7, .08, wx + s * .78, wy - .05, -2.14, flat('#e86a8a'));
  // the bed: frame, mattress, headboard, pillow
  const wood = flat('#a86a3a'), bx = (BED.x0 + BED.x1) / 2, bl = BED.x1 - BED.x0;
  box(g, bl + .12, .22, BED.d + .1, bx, .3, BED.z, wood);
  dyn.mattress = box(g, bl, .16, BED.d, bx, BED.top - .08, BED.z, flat('#f4f0e8'));
  box(g, .1, 1.15, BED.d + .12, BED.x0 - .06, .58, BED.z, wood); box(g, .1, .75, BED.d + .12, BED.x1 + .06, .38, BED.z, wood);
  ball(g, .07, BED.x0 - .06, 1.18, BED.z - .5, flat('#c88a4a')); ball(g, .07, BED.x0 - .06, 1.18, BED.z + .5, flat('#c88a4a'));
  for (const x of [BED.x0 + .05, BED.x1 - .05]) for (const dz of [-1, 1]) box(g, .08, .2, .08, x, .1, BED.z + dz * .45, wood);
  const pil = ball(g, .3, BED.x0 + .32, BED.top + .1, BED.z - .38, flat('#fbf6ee'), [1, .45, .6]);
  // the quilt: a slab that slides along the bed (its ends follow the story), a lump for the one who vanished
  const qm = painted(quiltTex()); dyn.quiltMat = qm;
  dyn.quilt = box(g, 1, .4, BED.d + .08, bx, BED.top + .2, BED.z + .02, qm);
  dyn.quiltHang = box(g, 1, .5, .04, bx, BED.top - .02, BED.z + BED.d / 2 + .06, qm);
  dyn.lump = ball(g, .5, bx, BED.top + .2, BED.z, qm, [.4, .3, .45]); dyn.lump.visible = false;
  // the tall one's feet, sticking up out of the end of the quilt (striped socks)
  dyn.feet = new THREE.Group(); g.add(dyn.feet); const sock = flat('#f4f0e8'), band = flat('#e8483a');
  for (const [dx, dz, r] of [[-.03, -.12, .12], [.03, .1, -.1]]) { const f = new THREE.Group(); dyn.feet.add(f); f.position.set(dx, 0, dz); f.rotation.z = r;
    ball(f, .5, 0, .2, 0, sock, [.13, .3, .11]); cyl(f, .062, .062, .05, 0, .07, 0, band, [0, 0, 0], 14); }
  // the tent: a square pyramid of quilt, a dark door, the flag
  dyn.tent = new THREE.Group(); g.add(dyn.tent); dyn.tent.position.set(bx - .05, BED.top, BED.z);
  const pyr = new THREE.Mesh(new THREE.ConeGeometry(.62, 1.05, 4, 1), qm); pyr.rotation.y = Math.PI / 4; pyr.position.y = .525; dyn.tent.add(pyr);
  const r = .62 * Math.SQRT1_2, door = new THREE.BufferGeometry();
  door.setAttribute('position', new THREE.Float32BufferAttribute([-.26, .005, r + .012, .26, .005, r + .012, 0, .55, r * (1 - .55 / 1.05) + .012], 3)); door.computeVertexNormals();
  dyn.tentDoor = new THREE.Mesh(door, new THREE.MeshBasicMaterial({ color: '#2a1a3c' })); dyn.tent.add(dyn.tentDoor);
  dyn.flag = new THREE.Group(); dyn.tent.add(dyn.flag); dyn.flag.position.y = 1.0;
  cyl(dyn.flag, .012, .012, .55, 0, .27, 0, flat('#5a4a3a'), [0, 0, 0], 6);
  const fl = plane(dyn.flag, .32, .2, .16, .45, 0, flat('#ffd23a', { side: THREE.DoubleSide })); fl.userData.noShadow = true; dyn.flagCloth = fl;
  dyn.tent.visible = false;
  // the high shelf on the back wall (right of the window), the cookie jar on it, a chair under it
  box(g, .9, .05, .3, SHELF.x, SHELF.y, -2.12, flat('#a86a3a')); for (const s of [-1, 1]) box(g, .04, .18, .25, SHELF.x + s * .38, SHELF.y - .1, -2.14, flat('#8a5a34'));
  dyn.jar = new THREE.Group(); g.add(dyn.jar);
  cyl(dyn.jar, .11, .11, .22, 0, .11, 0, new THREE.MeshLambertMaterial({ color: '#dff0ff', transparent: true, opacity: .75 }), [0, 0, 0], 20);
  cyl(dyn.jar, .115, .115, .04, 0, .24, 0, flat('#e8483a'), [0, 0, 0], 20); ball(dyn.jar, .03, 0, .27, 0, flat('#e8483a'));
  for (const [x, y] of [[-.04, .06], [.04, .08], [0, .14]]) cyl(dyn.jar, .045, .045, .018, x, y, .03, flat('#c8884a'), [Math.PI / 2, 0, 0], 14);
  dyn.jar.position.set(SHELF.x, SHELF.y + .025, -2.1);
  { const ch = flat('#5ab8a8'); box(g, .46, .05, .44, CHAIR.x, .45, CHAIR.z, ch); box(g, .46, .5, .05, CHAIR.x, .72, CHAIR.z - .2, ch);
    for (const dx of [-.19, .19]) for (const dz of [-.18, .18]) box(g, .04, .45, .04, CHAIR.x + dx, .22, CHAIR.z + dz, flat('#3a7a6a')); }
  // nightstand and the bedside lamp (the warm key), a teddy on the floor
  box(g, .55, .55, .45, BED.x0 - .55, .28, BED.z - .1, flat('#b8844a')); box(g, .5, .04, .4, BED.x0 - .55, .38, BED.z + .13, flat('#8a5a34'));
  cyl(g, .1, .12, .3, BED.x0 - .55, .7, BED.z - .1, flat('#5ab8a8'), [0, 0, 0], 16);
  const shadeM = new THREE.Mesh(new THREE.CylinderGeometry(.14, .24, .26, 20, 1, true), new THREE.MeshLambertMaterial({ color: '#f4e0a8', side: THREE.DoubleSide })); shadeM.position.set(BED.x0 - .55, .98, BED.z - .1); g.add(shadeM);
  lamp(g, new THREE.SphereGeometry(.07, 12, 8), BED.x0 - .55, .92, BED.z - .1, HDR(3.4, 2.6, 1.4));
  const L = rigOf(scene, 'bed');
  L.add(new THREE.HemisphereLight('#a4a8f0', '#4a3a58', 2.0));
  spot(L, '#ffcf88', 48, [BED.x0 - .55, 1.1, BED.z + .2], [BD + .4, 0, BED.z + .3], 1.25);
  { const p = new THREE.PointLight('#ffc880', 3.2, 6, 1.3); p.position.set(BED.x0 - .55, .95, BED.z); L.add(p); }
  spot(L, '#ffd8c0', 22, [BD + 1.2, 2.4, 2.6], [BD, .5, BED.z], .6, 1024);
  spot(L, '#b8c4ff', 14, [wx + 1.5, 3.2, -4.5], [BD - .2, 0, BED.z + .4], .7);
  sets.bed = { g }; shadows(g);
  dyn.tentDoor.castShadow = false;
}

// ---------------------------------------------------------------- CLASS (x = 200): the classroom
const COLS = [-1.3, 0, 1.3], ROWS = [-.6, -1.8, -3.0];
const SEATS = { tall: [0, 0], short: [1, 0], k1: [0, -1], k2: [0, 1], k3: [1, -1], k4: [1, 1], k5: [2, -1], k6: [2, 1] };   // [row, col]
const seatPos = ([r, c]) => V(CL + COLS[c + 1], 0, ROWS[r]);
const TEACH = V(CL + 1.2, 0, 1.2), FRONTZ = 3.4;
function buildClass(scene) {
  const X = CL, g = new THREE.Group(); scene.add(g);
  box(g, 12, .1, 14, X, -.05, 0, painted(stoneTex({ base: '#c8d0d8', seam: '#a8b4c0', bw: 128, bh: 128, rep: [8, 9] })));
  const wall = painted(classWallTex()), dado = painted(woodTex({ base: '#4a9a7a', rep: [8, 1], vertical: true }));
  for (const [w2, x, z, ry] of [[8, X, -4.4, 0], [8, X, FRONTZ, Math.PI], [9, X - 3.3, -.5, Math.PI / 2], [9, X + 3.3, -.5, -Math.PI / 2]]) {
    plane(g, w2, 3.6, x, 1.8, z, wall, ry);
    const d = plane(g, w2, 1.0, x + (ry === Math.PI / 2 ? .03 : ry === -Math.PI / 2 ? -.03 : 0), .5, z + (ry === 0 ? .03 : ry === Math.PI ? -.03 : 0), dado, ry); d.userData.noShadow = true;
  }
  box(g, 8, .2, 14, X, 3.6, 0, flat('#f4f0e6'));
  // the blackboard on the front wall (faces the class, -z)
  box(g, 2.7, 1.45, .06, X - .2, 1.85, FRONTZ - .04, flat('#a8703a'));
  dyn.boardTex = [boardTex(), boardTex(true)]; dyn.boardMat = painted(dyn.boardTex[0]); plane(g, 2.5, 1.25, X - .2, 1.85, FRONTZ - .08, dyn.boardMat, Math.PI);
  box(g, 2.5, .05, .1, X - .2, 1.2, FRONTZ - .1, flat('#8a5a34'));
  // windows on the left wall (daylight: the cool key), posters at the back, a clock
  for (const z of [-2.6, -.4, 1.8]) { box(g, .06, 1.5, 1.4, X - 3.27, 2.0, z, flat('#f4f0e6'));
    const w = plane(g, 1.25, 1.3, X - 3.22, 2.0, z, new THREE.MeshBasicMaterial({ color: HDR(1.7, 2.0, 2.4) }), Math.PI / 2); w.layers.set(1); w.userData.noShadow = true;
    box(g, .04, 1.3, .05, X - 3.2, 2.0, z, flat('#f4f0e6')); }
  plane(g, .7, .93, X - 1.2, 2.1, -4.36, painted(posterTex('abc'))); plane(g, .7, .93, X + 1.2, 2.1, -4.36, painted(posterTex('globe')));
  cyl(g, .25, .25, .05, X, 2.9, -4.36, flat('#fbf8f0'), [Math.PI / 2, 0, 0], 24);
  // desks: a top on legs, a chair behind each
  const top = flat('#d8a868'), leg = flat('#5a6a7a');
  for (const r of ROWS) for (const c of COLS) {
    box(g, .9, .05, .52, X + c, .74, r + .42, top); box(g, .86, .3, .03, X + c, .55, r + .67, flat('#c89858'));
    for (const dx of [-.4, .4]) for (const dz of [.2, .64]) box(g, .04, .72, .04, X + c + dx, .36, r + dz, leg);
    box(g, .44, .04, .4, X + c, .45, r - .05, flat('#4a8ac8')); box(g, .44, .4, .04, X + c, .68, r - .28, flat('#4a8ac8'));
    for (const dx of [-.19, .19]) for (const dz of [-.22, .12]) box(g, .03, .45, .03, X + c + dx, .22, r + dz - .05, leg);
  }
  // books on some desks
  for (const [c, r, col] of [[-1.3, -.6, '#e8483a'], [1.3, -1.8, '#3a8ae8'], [0, -3.0, '#f4c040']]) box(g, .26, .05, .2, X + c + .15, .79, r + .4, flat(col), [0, .3, 0]);
  // ceiling lamps
  const bulb = new THREE.BoxGeometry(1.4, .06, .22);
  for (const z of [-2.4, .2]) lamp(g, bulb, X, 3.47, z, HDR(2.6, 2.5, 2.1));
  // the searching spotlight: a light and a visible cone, aimed every frame
  const L = rigOf(scene, 'cls');
  dyn.clsHemi = new THREE.HemisphereLight('#dce8ff', '#8a7a6a', 1.7); L.add(dyn.clsHemi);
  dyn.clsWin = spot(L, '#d8e8ff', 22, [X - 6, 3.6, -.6], [X + .5, 0, -1.2], .8);
  dyn.clsLamps = []; for (const z of [-2.4, .2]) { const p = new THREE.PointLight('#ffe0b0', 3.4, 9, 1.2); p.position.set(X, 3.3, z); L.add(p); dyn.clsLamps.push(p); }
  dyn.searchL = spot(L, '#fff0c0', 0, [X, 3.45, .8], [X, 0, -1.2], .16, 1024);
  dyn.searchCone = beam(scene, [0, .5, 0], [0, -.5, 0], { r0: .06, r1: .6, color: '#fff0c0', strength: .9 }); dyn.searchCone.visible = false;
  sets.cls = { g }; shadows(g);
}

// ---------------------------------------------------------------- CONCERT (x = 300): a stage, beams, the crowd
const CROWD = [['k1', -1.2, -1.7], ['k2', -.5, -1.55], ['k3', .1, -1.25], ['k4', .75, -1.6], ['k5', 1.4, -1.75], ['k6', -1.6, -1.15]];
function screenTex() {
  const [c, g] = cvs(1024, 512), gr = g.createLinearGradient(0, 0, 1024, 512); gr.addColorStop(0, '#ff3a8a'); gr.addColorStop(.5, '#7a3aff'); gr.addColorStop(1, '#2ad8ff');
  g.fillStyle = gr; g.fillRect(0, 0, 1024, 512); g.fillStyle = 'rgba(0,0,0,.25)'; for (let y = 0; y < 512; y += 8) g.fillRect(0, y, 1024, 3);
  g.fillStyle = '#ffffff'; g.font = '800 220px Poppins, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('LIVE', 512, 270); return ctex(c);
}
function buildCon(scene) {
  const X = CN, g = new THREE.Group(); scene.add(g);
  box(g, 16, .1, 14, X, -.05, 0, flat('#2a2236'));
  const wall = flat('#1a1428'); plane(g, 16, 7, X, 3.5, -5.6, wall); for (const s of [-1, 1]) plane(g, 14, 7, X + s * 6, 3.5, 0, wall, -s * Math.PI / 2);
  box(g, 16, .2, 14, X, 6.5, 0, flat('#120e1c'));
  // the stage, its lip, the screen, the truss
  box(g, 6, .8, 2.4, X, .4, -4.4, flat('#3a2e48')); box(g, 6, .08, .1, X, .8, -3.2, flat('#ffd23a'));
  dyn.screenMat = new THREE.MeshBasicMaterial({ map: screenTex() }); const sc = plane(g, 5, 2.4, X, 2.8, -5.5, dyn.screenMat); sc.layers.set(1); sc.userData.noShadow = true;
  box(g, 6.4, .12, .12, X, 4.6, -4.2, flat('#5a5a68')); for (const s of [-1, 1]) box(g, .12, 4.6, .12, X + s * 3.1, 2.3, -4.2, flat('#5a5a68'));
  // speakers
  for (const s of [-1, 1]) { box(g, .7, 1.4, .6, X + s * 2.6, 1.5, -4.0, flat('#1a1a22')); for (const y of [1.2, 1.8]) cyl(g, .2, .2, .02, X + s * 2.6, y, -3.69, flat('#3a3a48'), [Math.PI / 2, 0, 0], 20); }
  // light beams from the truss, swung every frame
  const cols = ['#ff4aa8', '#4ad8ff', '#ffd23a', '#9a6aff'];
  dyn.beams = cols.map((c, i) => { const piv = new THREE.Group(); g.add(piv); piv.position.set(X - 2.4 + i * 1.6, 4.5, -4.2);
    const b = beam(scene, [0, 0, 0], [0, -4.6, 0], { r0: .05, r1: .7, color: c, strength: .7 }); scene.remove(b); piv.add(b); return piv; });
  const L = rigOf(scene, 'con');
  L.add(new THREE.HemisphereLight('#a890ff', '#2a1a3a', 1.4));
  spot(L, '#ffb8e8', 30, [X - 2, 4.4, -3.6], [X, 0, -1.4], .9); spot(L, '#9ad8ff', 26, [X + 2, 4.4, -3.6], [X + .5, 0, -1.0], .9);
  spot(L, '#fff0d8', 22, [X, 3.5, 3.5], [X, 1, -2], .7);
  sets.con = { g }; shadows(g);
}

// ---------------------------------------------------------------- DINNER (x = 400): a long table, the kids along the far side
const TABLE = { z: -.75, y: .76 }, DINERS = [['k1', -1.6], ['k2', -.8], ['k3', 0], ['k4', .8], ['lefty', 1.6]], DINZ = -1.3;   // facing us: his left hand is on screen-right, so his corner is the right end
function dinWallTex() { const [c, g] = cvs(512, 512); g.fillStyle = '#f2c88a'; g.fillRect(0, 0, 512, 512); g.fillStyle = '#e8b878'; for (let x = 0; x < 512; x += 64) g.fillRect(x, 0, 24, 512); return ctex(c, [6, 2]); }
function buildDin(scene) {
  const X = DN, g = new THREE.Group(); scene.add(g);
  box(g, 12, .1, 10, X, -.05, 0, painted(woodTex({ base: '#9a6a48', rep: [6, 5] })));
  const wall = painted(dinWallTex()); plane(g, 12, 3.6, X, 1.8, -2.6, wall); for (const s of [-1, 1]) plane(g, 10, 3.6, X + s * 4, 1.8, 0, wall, -s * Math.PI / 2);
  plane(g, 12, .9, X, .45, -2.57, painted(woodTex({ base: '#7a4a2a', rep: [8, 1], vertical: true })));
  box(g, 12, .2, 10, X, 3.6, 0, flat('#f8f0e0'));
  // a framed picture and a window
  box(g, .9, .7, .05, X - 1.4, 2.2, -2.55, flat('#8a5a34')); plane(g, .76, .56, X - 1.4, 2.2, -2.52, flat('#7ab8d8'));
  box(g, 1.2, 1.2, .06, X + 1.4, 2.1, -2.56, flat('#f4f0e6')); const w = plane(g, 1.05, 1.05, X + 1.4, 2.1, -2.52, new THREE.MeshBasicMaterial({ color: HDR(1.2, 1.4, 1.7) })); w.layers.set(1);
  // the table: top, cloth, legs; plates, food, cups
  box(g, 4.6, .06, 1.0, X, TABLE.y, TABLE.z, flat('#a8703a'));
  box(g, 4.7, .02, 1.1, X, TABLE.y + .04, TABLE.z, flat('#fbf6ee')); box(g, 4.7, .3, .02, X, TABLE.y - .1, TABLE.z + .55, flat('#fbf6ee'));
  for (const dx of [-2.1, 2.1]) for (const dz of [-.4, .4]) box(g, .08, TABLE.y, .08, X + dx, TABLE.y / 2, TABLE.z + dz, flat('#7a4a2a'));
  for (const [, x] of DINERS) { cyl(g, .17, .17, .02, X + x, TABLE.y + .06, TABLE.z - .15, flat('#ffffff'), [0, 0, 0], 24); ball(g, .07, X + x, TABLE.y + .1, TABLE.z - .15, flat(['#e8a040', '#6ab04a', '#d85a3a'][Math.abs(Math.round(x * 3)) % 3]), [1, .5, 1]);
    cyl(g, .045, .04, .12, X + x + .28, TABLE.y + .12, TABLE.z - .05, flat('#9ad0f0'), [0, 0, 0], 12); }
  // a pendant lamp over the table
  cyl(g, .01, .01, 1.2, X, 3.0, TABLE.z, flat('#2a2a34')); cyl(g, .12, .4, .3, X, 2.3, TABLE.z, flat('#e8604a'), [0, 0, 0], 20); lamp(g, new THREE.SphereGeometry(.1, 12, 8), X, 2.2, TABLE.z, HDR(3.4, 2.8, 1.8));
  const L = rigOf(scene, 'din');
  L.add(new THREE.HemisphereLight('#fff0dc', '#8a6a5a', 1.6));
  spot(L, '#ffe0b8', 30, [X, 2.2, TABLE.z + .1], [X, 0, TABLE.z], 1.2);
  spot(L, '#fff4e8', 20, [X + 1.5, 3.2, 3.5], [X, .8, -1], .7);
  sets.din = { g }; shadows(g);
}
// the tennis net in the gym (added to the gym set in setup)
function buildNet() {
  const g = sets.gym.g;
  box(g, .03, .9, 3.4, GY, .45, -1.1, new THREE.MeshLambertMaterial({ color: '#2a2a34', transparent: true, opacity: .55 }));
  box(g, .05, .07, 3.4, GY, .9, -1.1, flat('#f4f0e6')); for (const z of [-2.8, .6]) cyl(g, .03, .03, .95, GY, .47, z, flat('#5a5a68'), [0, 0, 0], 8);
  box(g, 6, .005, .06, GY, .004, .6, flat('#f4f0e6'));
  dyn.ball = ball(g, .07, GY, 1, -1, flat('#d8f04a')); dyn.ball.visible = false;
}
// ---------------------------------------------------------------- CAST
const KID = { bodyW: 186, limb: 15, collar: false };
export const LOOK = {
  lefty: { ...KID, cloth: '#e8508a', hairStyle: 'crop', hairColor: '#2a1a14', height: 1.95 },
  tall: { ...KID, cloth: '#4a7ad8', hairStyle: 'crop', hairColor: '#6a4028', height: 2.15, bodyW: 176 },
  short: { ...KID, cloth: '#f4c430', hairStyle: 'bun', hairColor: '#8a5230', height: 1.3, bodyW: 200, headW: 296, headH: 270, pocket: true },
  k1: { ...KID, cloth: '#3aa87a', hairStyle: 'crop', hairColor: '#2a1a14', height: 2.02 },
  k2: { ...KID, cloth: '#8a6ad8', hairStyle: 'long', hairColor: '#3a2418', height: 2.06 },
  k3: { ...KID, cloth: '#9a9aaa', hairStyle: 'wild', hairColor: '#4a2a1a', height: 1.98 },
  k4: { ...KID, cloth: '#3a9ab8', hairStyle: 'crop', hairColor: '#c89048', height: 2.1 },
  k5: { ...KID, cloth: '#d86a5a', hairStyle: 'crop', hairColor: '#2a1a14', height: 2.0 },
  k6: { ...KID, cloth: '#e8984a', hairStyle: 'crop', hairColor: '#5a3a24', height: 1.7 },
  teacher: { ...KID, cloth: '#a83a5a', hairStyle: 'bun', hairColor: '#3a2a24', height: 1.8, bodyW: 200, buttons: '#f4d860', collar: true },
};
// class seating: the lefty front-centre, everyone else around
const LSEATS = { lefty: [0, 0], k1: [0, -1], k2: [0, 1], k3: [1, -1], short: [1, 0], k4: [1, 1], k5: [2, -1], tall: [2, 0], k6: [2, 1] };
const COURT = { L: V(GY - 1.25, 0, -1.0), R: V(GY + 1.25, 0, -1.0) };

// ---------------------------------------------------------------- CAMERA (every key pinned to a word)
function cameraPath() {
  const keys = [
    // HOOK — the class from the board: everyone writing with the right hand, one with the left
    { t: 0, pos: [CL - .1, 1.75, 3.0], look: [CL, 1.05, -1.9], fov: 58, creep: .3, drift: .03 },
    { t: W('secret') - .1, dur: .26, move: 'whip', pos: [CL + .1, 1.4, 1.5], look: [CL, 1.15, -.6], fov: 46, creep: .35 },
    // "One: dinner.": the table
    { t: W('One') - .1, dur: .34, move: 'whip', pos: [DN, 1.8, 4.6], look: [DN, 1.05, DINZ], fov: 64, creep: .3, drift: .03 },
    // "Right-handed people bump elbows all night.": the four right-handers
    { t: W('Right-handed') - .1, dur: .3, move: 'whip', pos: [DN - .7, 1.4, 1.9], look: [DN - .75, 1.15, DINZ], fov: 50, creep: .3 },
    // "Lefties? They take the corner seat... and eat in peace.": the corner
    { t: W('Lefties') - .1, dur: .3, move: 'whip', pos: [DN + 1.45, 1.3, 1.35], look: [DN + 1.6, 1.1, DINZ], fov: 46, creep: .3 },
    { t: W('eat') - .2, dur: .6, move: 'glide', pos: [DN + 1.55, 1.25, 1.05], look: [DN + 1.6, 1.1, DINZ], fov: 46, creep: .35 },
    // "Two: the mouse.": the class again (the desk card plays over it)
    { t: W('Two') - .1, dur: .34, move: 'whip', pos: [CL + .5, 1.5, 1.8], look: [CL + .5, 1.0, -.6], fov: 50, creep: .3 },
    // "Three: sports.": the gym, a tennis court
    { t: W('Three') - .1, dur: .34, move: 'whip', pos: [GY + .7, 1.7, 4.2], look: [GY, 1.1, -1.0], fov: 58, creep: .3, drift: .03 },
    // "Everyone trains against right-handers.": the opponent, confident
    { t: W('Everyone') - .1, dur: .3, move: 'whip', pos: [GY + 1.0, 1.45, 1.4], look: [GY + 1.25, 1.2, -1.0], fov: 48, creep: .3 },
    // "So when a lefty shows up...": the lefty walks on court
    { t: W('So', 2) - .1, dur: .3, move: 'whip', pos: [GY - 1.0, 1.45, 1.4], look: [GY - 1.25, 1.2, -1.0], fov: 48, creep: .3 },
    // "nobody knows what to do.": wide, the ball flies past
    { t: W('nobody') - .12, dur: .28, move: 'whip', pos: [GY + .7, 1.6, 4.2], look: [GY, 1.1, -1.0], fov: 58, creep: .3 },
    // "Send this to your left-handed friend."
    { t: W('Send') - .1, dur: .3, move: 'whip', pos: [GY - 1.05, 1.5, 1.2], look: [GY - 1.2, 1.25, -1.0], fov: 46, creep: .35, drift: .04 },
  ];
  const cp = new CamPath(keys, { fps: FPS });
  cp.kick(W('bump') + .02, .5); cp.kick(W('peace') + .02, .3); cp.kick(W('Zero') + .02, .6); cp.kick(W('nobody') + .25, .5);
  return cp;
}

// ---------------------------------------------------------------- SETUP
export async function setup(ctx) {
  C = ctx; W = wordTimes(ctx.words);
  DUR = Math.ceil((ctx.words[ctx.words.length - 1].end + 1.7) * FPS) / FPS;
  const { scene } = ctx;
  scene.background = new THREE.Color('#2a3048');
  buildGym(scene); buildBed(scene); buildClass(scene); buildCon(scene); buildDin(scene); buildNet();
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, scene);
  dyn.flash = glow(scene, [0, 0, 0], '#ffffff', .6, 1); dyn.flash.visible = false;
  dyn.sparkle = new Smoke(scene, { color: '#ffe680', maxPoints: 200, H: ctx.H, additive: true });
  dyn.zzz = new Smoke(scene, { color: '#f4f6ee', maxPoints: 160, H: ctx.H });
  dyn.cam = cameraPath();
}

// ---------------------------------------------------------------- PER FRAME
const FACE = { gym: [1, .99, .97], bed: [.98, .98, 1], cls: [1, .99, .97], con: [1, .98, 1], din: [1, .99, .97] };
const SHADE = { gym: '#e6dce8', bed: '#d8d4f0', cls: '#e6dce4', con: '#d8c8f0', din: '#ecdcd8' };
const GRADE = { gym: [1.03, 1.0, .97], bed: [.97, .98, 1.05], cls: [1.02, 1.0, .98], con: [1.02, .97, 1.06], din: [1.04, 1.0, .96] };
const KEYPOS = { gym: V(GY + .6, 4.7, -.6), bed: V(BED.x0 - .55, 1.1, BED.z + .2), cls: V(CL - 6, 3.6, -.6), con: V(CN, 4.0, -4.2), din: V(DN, 2.2, TABLE.z + .1) };
const WRITE = [40, -70];                 // an arm bent down to the desk, writing

export function frame(t, ctx) {
  const { cam } = ctx;
  const cp = dyn.cam.apply(cam, t);
  const px = cam.position.x;
  let where = 'gym', best = 1e9; for (const [k, x] of Object.entries(SETX)) { const d = Math.abs(px - x); if (d < best) { best = d; where = k; } }
  for (const k of Object.keys(sets)) sets[k].g.visible = k === where;
  for (const [k, L] of Object.entries(dyn.rigs)) L.visible = k === where;
  ctx.scene.fog = new THREE.Fog('#2a2a34', 30, 80);
  for (const c of Object.values(cast)) { c.hide(); c.mesh.rotation.z = 0; }
  for (const k of ['sparkle', 'zzz']) dyn[k].wisps.length = 0;
  dyn.flash.visible = false; dyn.searchCone.visible = false; dyn.searchL.intensity = 0;

  const tint = FACE[where].map((v, i) => v / GRADE[where][i]), shadeC = SHADE[where];
  const bl = (seed, ...sw) => blinkAt(t, seed, sw, FPS);
  const keyPos = KEYPOS[where];
  const put = (name, x, z, p, { y = 0, scale = 1, pitch = 0 } = {}) => {
    const c = cast[name]; c.show(); c.place(x, y, z, cam, tint, scale, pitch);
    c.draw({ shade: shadeC, lit: -1, ...p }); c.castFrom(keyPos); return c;
  };
  const seatY = n => .45 - .384 * LOOK[n].height;
  let focus = null, flash = 0;
  const look = { sat: 1.15, lift: [.06, .05, .09], bloom: .5, vignette: .3, tint: GRADE[where] };
  dyn.marks = {};

  // ================= CLASS (the hook; the tests) =================
  if (where === 'cls') {
    dyn.clsHemi.intensity = 1.7; dyn.clsWin.intensity = 2.2; for (const p of dyn.clsLamps) p.intensity = 3.4;
    const wr = Math.sin(t * 14) * 6, hook = t < W('One');
    for (const [n, seat] of Object.entries(LSEATS)) {
      const P = seatPos(seat), lefty = n === 'lefty';
      // facing us, a character's right hand is on screen-left (armL), the left hand on screen-right (armR). The hook: hands up
      const up = hook ? S(lin(t, .1 + (n.charCodeAt(1) % 4) * .06, .4 + (n.charCodeAt(1) % 4) * .06)) : 0;
      let p = { expr: hook ? 'smile' : ['focused', 'neutral', 'focused'][n.charCodeAt(1) % 3], look: 0, gazeY: hook ? 0 : .6, lookY: hook ? 0 : .3, blink: bl(n.charCodeAt(1) + 3),
        armL: hook ? [lerp(18, 160, up), lerp(30, -20, up)] : [WRITE[0] + wr, WRITE[1]], armR: [18, 30] };
      if (lefty) p = { expr: hook && t >= W('secret') - .1 ? 'smug' : hook ? 'smile' : 'focused', look: 0, gazeY: hook ? 0 : .6, lookY: hook ? 0 : .3, blink: bl(2, W('secret')),
        armR: hook ? [lerp(18, 160, up), lerp(30, -20, up)] : [WRITE[0] - wr, WRITE[1]], armL: [18, 30] };
      put(n, P.x, P.z, p, { y: seatY(n) });
    }
    dyn.marks.lefty = cast.lefty.toWorld(0, 40);
    focus = hook ? (t >= W('secret') - .1 ? seatPos(LSEATS.lefty).setY(1.1) : null) : seatPos(LSEATS.lefty).setY(1.1);
  }

  // ================= DINNER =================
  if (where === 'din') {
    const bump = t >= W('bump') - .05 && t < W('Lefties') - .1;
    for (const [n, x] of DINERS) {
      const lefty = n === 'lefty', ph = n.charCodeAt(1);
      let p;
      if (lefty) { const bliss = t >= W('eat') - .1;
        p = { expr: bliss ? 'smile' : 'neutral', look: -.1, blink: bliss ? 1 : bl(1), armR: [80 + Math.sin(t * 5) * 15, -40], armL: [16, 20], propR: 'stick' }; }
      else { const jab = Math.sin(t * 9 + ph) * 18;
        p = { expr: bump ? (ph % 2 ? 'angry' : 'worried') : 'neutral', look: (ph % 2 ? .3 : -.3), blink: bl(ph, W('bump')), armL: [90 + jab, -40], armR: [16, 20], propL: 'stick',
          bob: bump ? Math.abs(Math.sin(t * 20 + ph)) * 10 : 0, tilt: bump ? Math.sin(t * 17 + ph) * 6 : 0, sweat: bump ? 1 : 0 }; }
      const c = put(n, DN + x, DINZ, p, { y: seatY(n) + .16 });
      dyn.marks[n] = c.hand(lefty ? 1 : -1);
    }
    if (t >= W('eat') - .1) dyn.sparkle.wisps.push({ n: 16, size: .04, alpha: .8, speed: .4, seed: 4, path: (u, tt, i) => { const a = i * 2.4 + tt * 1.5; return [DN + 1.6 + Math.cos(a) * (.45 + u * .1), .9 + ((i * .37 + u) % 1) * 1.0, DINZ + .2]; } });
    focus = t >= W('Lefties') - .1 ? V(DN + 1.6, 1.1, DINZ) : t >= W('Right-handed') - .1 ? V(DN - .8, 1.1, DINZ) : V(DN, 1.1, DINZ);
  }

  // ================= GYM (tennis) =================
  if (where === 'gym') {
    dyn.tripod.visible = false;
    const lIn = S(lin(t, W('So', 2) - .1, W('lefty') + .3)), shot = lin(t, W('nobody') - .05, W('nobody') + .45), lost = t >= W('nobody') + .2;
    // the opponent: practising forehands, sure of himself; then lost
    put('k3', COURT.R.x, COURT.R.z, { expr: lost ? 'surprised' : t >= W('So', 2) - .1 ? 'worried' : 'smug', look: -.4, gazeX: lost ? .6 : -.5, blink: bl(8, W('nobody')),
      armL: lost ? [100, 40] : [60 + Math.sin(t * 6) * 40, -20], armR: lost ? [100, 40] : [16, 10], propL: 'racket', brow: lost ? 1 : 0, sweat: t >= W('So', 2) ? 1 : 0, bob: lost ? 0 : Math.abs(Math.sin(t * 6)) * 5 });
    // the lefty walks on court, racket in the left hand; swings on "nobody"; waves on "Send"
    if (t >= W('So', 2) - .1) {
      const send = t >= W('Send') - .1, swing = shot > 0 && shot < 1;
      put('lefty', lerp(COURT.L.x - 1.4, COURT.L.x, lIn), COURT.L.z, { expr: send ? 'grin' : 'smug', look: send ? 0 : .4, gazeX: send ? 0 : .5, blink: bl(9, W('Send')),
        armR: send ? [150 + Math.sin(t * 12) * 18, 20] : swing ? [lerp(40, 150, shot), 10] : [60, -10], armL: [16, 10], propR: 'racket', bob: lIn > 0 && lIn < 1 ? Math.abs(Math.sin(t * 14)) * 10 : 0 });
    }
    dyn.ball.visible = shot > 0 && shot < 1;
    if (dyn.ball.visible) dyn.ball.position.set(lerp(COURT.L.x + .3, COURT.R.x + 1.6, shot), 1.3 + Math.sin(shot * Math.PI) * .4, lerp(COURT.L.z, COURT.R.z + .4, shot));
    focus = t >= W('Send') - .1 ? V(COURT.L.x, 1.2, COURT.L.z) : t >= W('So', 2) - .1 && t < W('nobody') - .12 ? V(COURT.L.x, 1.2, COURT.L.z) : t >= W('Everyone') - .1 && t < W('So', 2) - .1 ? V(COURT.R.x, 1.2, COURT.R.z) : null;
  }

  for (const k of ['sparkle', 'zzz']) dyn[k].update(t);
  if (focus) Object.assign(look, { focus: cam.position.distanceTo(focus), coc: 3.2, range: 2.5 });
  look.blur = cp.moving > .15 ? 16 : 0;
  if (t >= W('Right-handers') - .15 && t < W('Three') - .1) { look.blur = 10; }
  look.flash = flash;
  dyn.where = where;
  return look;
}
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
function arm(g, sx, sy, hx, hy, w, col, sc) {           // a sleeve from the card's bottom edge to a dark toon hand
  g.save(); g.lineCap = 'round'; g.strokeStyle = '#2a1a2c'; g.lineWidth = w + 16 * sc; g.beginPath(); g.moveTo(sx, sy); g.quadraticCurveTo(sx, (sy + hy) / 2, hx, hy + 40 * sc); g.stroke();
  g.strokeStyle = col; g.lineWidth = w; g.stroke(); g.fillStyle = '#2a1a2c'; g.beginPath(); g.ellipse(hx, hy, 62 * sc, 56 * sc, 0, 0, 6.29); g.fill(); g.restore();
}
function chips(g, x, y, sc, sad = 0, open = 0) {      // a red chip bag; sad = a frown and a sweat drop
  g.save(); g.translate(x, y); g.fillStyle = '#e8323a'; g.strokeStyle = '#2a1a2c'; g.lineWidth = 7 * sc; g.lineJoin = 'round';
  g.beginPath(); g.moveTo(-110 * sc, -140 * sc); for (let i = 0; i <= 8; i++) g.lineTo(-110 * sc + i * 27.5 * sc, (-140 - (i % 2) * 14) * sc); g.lineTo(100 * sc, 150 * sc); g.quadraticCurveTo(0, 170 * sc, -100 * sc, 150 * sc); g.closePath(); g.fill(); g.stroke();
  g.fillStyle = '#ffd60a'; g.beginPath(); g.ellipse(0, -10 * sc, 78 * sc, 50 * sc, 0, 0, 6.29); g.fill(); g.stroke();
  g.fillStyle = '#e8323a'; g.font = `800 ${38 * sc}px Poppins`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('CHIPS', 0, -8 * sc);
  if (open > 0) { g.fillStyle = '#f2c14e'; for (let i = 0; i < 5; i++) { g.beginPath(); g.ellipse((-70 + i * 35) * sc, (-150 - (i % 2) * 18) * sc, 24 * sc, 16 * sc, i, 0, 6.29); g.fill(); g.stroke(); } }
  if (sad > 0) { g.globalAlpha = sad; g.fillStyle = '#2a1a2c'; for (const dx of [-30, 30]) { g.beginPath(); g.arc(dx * sc, 70 * sc, 9 * sc, 0, 6.29); g.fill(); }
    g.lineWidth = 6 * sc; g.lineCap = 'round'; g.beginPath(); g.arc(0, 118 * sc, 26 * sc, 3.6, 5.8); g.stroke();
    g.fillStyle = '#9fd4ff'; g.beginPath(); g.ellipse(80 * sc, 30 * sc, 12 * sc, 18 * sc, 0, 0, 6.29); g.fill(); g.stroke(); }
  g.restore();
}
function mouseCard(g, t, Wd, Ht, sc) {               // "the mouse": a gaming desk seen from above, the player at the bottom edge
  const t0 = W('Right-handers') - .15, t1 = W('Three') - .1, tL = W('Lefties', 2) - .1;
  const k = backOut(lin(t, t0, t0 + .35)), out = lin(t, t1 - .25, t1);
  if (k <= 0 || out >= 1) return;
  const L = t >= tL, flip = L ? backOut(lin(t, tL, tL + .3)) : 1;
  g.save(); g.translate(0, (1 - k) * Ht + out * Ht);
  g.fillStyle = 'rgba(14,10,24,.45)'; g.fillRect(0, -Ht, Wd, Ht * 3);
  const cx = Wd / 2, cy = Ht * .47, dw = 940 * sc, dh = 1000 * sc;
  g.save(); g.translate(cx, cy); g.scale(1, flip); g.translate(-cx, -cy);
  g.fillStyle = L ? '#b98a5e' : '#8c6a4c'; g.strokeStyle = '#2a1a2c'; g.lineWidth = 8 * sc; g.beginPath(); g.roundRect(cx - dw / 2, cy - dh / 2, dw, dh, 30 * sc); g.fill(); g.stroke();
  // the monitor (seen from the front, at the far edge) with a little runner game
  const mx = cx - 360 * sc, my = cy - dh / 2 + 40 * sc, mw = 720 * sc, mh = 330 * sc;
  g.fillStyle = '#1c1830'; g.beginPath(); g.roundRect(mx, my, mw, mh, 18 * sc); g.fill(); g.stroke();
  g.save(); g.beginPath(); g.rect(mx + 18 * sc, my + 18 * sc, mw - 36 * sc, mh - 36 * sc); g.clip();
  g.fillStyle = L ? '#2b6f4a' : '#2a3f7a'; g.fillRect(mx, my, mw, mh);
  g.fillStyle = '#5fd07a'; g.fillRect(mx, my + mh - 70 * sc, mw, 60 * sc);
  for (let i = 0; i < 6; i++) { const x = mx + ((i * 170 - t * 260) % (mw + 100) + mw + 100) % (mw + 100) - 50 * sc; g.fillStyle = '#ffd60a'; g.beginPath(); g.arc(x, my + mh - 130 * sc - (i % 2) * 40 * sc, 16 * sc, 0, 6.29); g.fill(); }
  const jy = Math.abs(Math.sin(t * 5)) * 60 * sc; g.fillStyle = '#e8508a'; g.strokeStyle = '#140c1c'; g.lineWidth = 5 * sc; g.beginPath(); g.roundRect(mx + 140 * sc, my + mh - 130 * sc - jy, 50 * sc, 60 * sc, 12 * sc); g.fill(); g.stroke();
  g.fillStyle = '#ffffff'; g.font = `800 ${34 * sc}px Poppins`; g.textAlign = 'left'; g.textBaseline = 'middle';
  g.fillText('SCORE ' + String(Math.floor(Math.max(0, t - t0) * (L ? 900 : 300)) * 10).padStart(5, '0'), mx + 40 * sc, my + 50 * sc);
  g.restore();
  // the keyboard
  g.fillStyle = '#d8dcec'; g.strokeStyle = '#2a1a2c'; g.lineWidth = 6 * sc; const kx = cx - 330 * sc, ky = cy - 60 * sc;
  g.beginPath(); g.roundRect(kx, ky, 470 * sc, 150 * sc, 14 * sc); g.fill(); g.stroke();
  g.fillStyle = '#9aa0b8'; for (let r = 0; r < 3; r++) for (let c = 0; c < 9; c++) g.fillRect(kx + 22 * sc + c * 49 * sc, ky + 18 * sc + r * 42 * sc, 38 * sc, 30 * sc);
  // the mouse on the right
  const click = Math.max(0, Math.sin(t * 22)) * 6 * sc, ox = cx + 290 * sc, oy = cy + 40 * sc;
  g.fillStyle = '#f4f4f8'; g.beginPath(); g.ellipse(ox, oy, 56 * sc, 84 * sc, 0, 0, 6.29); g.fill(); g.stroke(); g.beginPath(); g.moveTo(ox, oy - 84 * sc); g.lineTo(ox, oy - 20 * sc); g.stroke();
  const bot = cy + dh / 2 + 140 * sc;
  if (!L) {
    // right-hander: one hand, on the mouse; the chips sit to the right, untouched
    const wait = S(lin(t, W('so') - .1, W('wait')));
    chips(g, cx + 60 * sc, cy + 300 * sc, sc * .9, wait);
    arm(g, cx + 340 * sc, bot, ox + Math.sin(t * 9) * 8 * sc, oy + 30 * sc - click, 110 * sc, '#5b8def', sc);
    arm(g, cx - 300 * sc, bot, cx - 250 * sc, cy + 300 * sc, 110 * sc, '#5b8def', sc);       // the other hand: idle on the desk
    if (wait > 0) pill(g, '⏳ WAITING...', cx + 60 * sc, cy + 130 * sc, 40 * sc, '#ffffff', '#2a1a2c', wait);
  } else {
    // the lefty: right hand on the mouse, left hand in the chips, nonstop
    const eat = t >= W('chips', 2) - .2, cyc = eat ? .5 - .5 * Math.cos((t - W('chips', 2)) * 7) : 0;
    const bx = cx - 290 * sc, by = cy + 300 * sc;
    chips(g, bx, by, sc * .9, 0, 1);
    arm(g, cx + 340 * sc, bot, ox + Math.sin(t * 9) * 8 * sc, oy + 30 * sc - click, 110 * sc, '#e8508a', sc);
    arm(g, cx - 130 * sc, bot, lerp(bx + 10 * sc, cx - 150 * sc, cyc), lerp(by - 120 * sc, cy + dh / 2 + 60 * sc, cyc), 110 * sc, '#e8508a', sc);
    if (eat) { g.fillStyle = '#f2c14e'; g.strokeStyle = '#2a1a2c'; g.lineWidth = 4 * sc; for (let i = 0; i < 6; i++) { const u = (t * 1.7 + i / 6) % 1; g.beginPath(); g.arc(bx + (i - 2.5) * 40 * sc, by - 150 * sc + u * 380 * sc, 9 * sc, 0, 6.29); g.fill(); g.stroke(); } }
  }
  g.restore();
  // labels above the card
  if (!L) label(g, 'RIGHT-HANDER', cx, Ht * .11, 84 * sc * backOut(lin(t, t0, t0 + .3)), '#ffffff');
  else label(g, 'LEFTY', cx, Ht * .11, 110 * sc * backOut(lin(t, tL, tL + .3)), '#e8508a');
  // "Zero breaks." — a red stamp
  const st = lin(t, W('Zero') - .05, W('Zero') + .25);
  if (st > 0) { const s2 = 1 + 1.5 * (1 - backOut(Math.min(1, st * 1.6))); g.save(); g.translate(cx, cy - 10 * sc); g.rotate(-.14); g.scale(s2, s2); g.globalAlpha = Math.min(1, st * 3);
    g.fillStyle = 'rgba(255,255,255,.85)'; g.fillRect(-320 * sc, -80 * sc, 640 * sc, 160 * sc);
    g.strokeStyle = '#e8323a'; g.lineWidth = 14 * sc; g.strokeRect(-320 * sc, -80 * sc, 640 * sc, 160 * sc); g.fillStyle = '#e8323a'; g.font = `800 ${92 * sc}px Poppins`; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText('BREAKS: 0', 0, 6 * sc); g.restore(); }
  g.restore();
}
function bumpMark(g, x, y, sc, k) { if (k <= 0) return; g.save(); g.translate(x, y); g.scale(backOut(k), backOut(k)); g.fillStyle = '#ffd60a'; g.strokeStyle = '#140c1c'; g.lineWidth = 6 * sc;
  g.beginPath(); for (let i = 0; i < 16; i++) { const a = i / 16 * 6.283, r = (i % 2 ? 34 : 70) * sc; g.lineTo(Math.cos(a) * r, Math.sin(a) * r); } g.closePath(); g.fill(); g.stroke(); g.restore();
  label(g, 'BUMP', x, y, 34 * sc * backOut(k), '#ffffff'); }
export function overlay(g, t, ctx) {
  const { W: Wd, H: Ht } = ctx, where = dyn.where, sc = Wd / 1080;
  const pop = (t0, d = .25) => backOut(lin(t, t0, t0 + d));
  // HOOK
  if (where === 'cls' && t < W('One')) {
    label(g, 'BEING LEFT-HANDED', Wd / 2, Ht * .08, 76 * sc * pop(0, .3), '#ffffff');
    if (t >= W('3') - .05) { label(g, '3', Wd / 2, Ht * .08 + 120 * sc, 170 * sc * pop(W('3') - .05, .3), '#ffd60a'); label(g, 'SECRET ADVANTAGES', Wd / 2, Ht * .08 + 230 * sc, 70 * sc * pop(W('secret') - .05), '#ffd60a'); }
    const p = proj(dyn.marks.lefty, Wd, Ht);
    if (p && t >= .35 && t < W('secret') - .1) { arrow(g, Wd * .2, Ht * .38, p[0] - 70 * sc, p[1] - 40 * sc, sc, lin(t, .35, .65)); pill(g, 'LEFTY ✍', Wd * .2, Ht * .36, 40 * sc, '#e8508a', '#ffffff', lin(t, .35, .6)); }
  }
  // DINNER
  if (where === 'din') {
    if (t < W('Right-handed') - .1) title(g, '01', 'DINNER', Wd, Ht, lin(t, W('One') - .05, W('One') + .3), sc);
    else if (t < W('Lefties') - .1) {
      label(g, 'RIGHT-HANDERS', Wd / 2, Ht * .14, 84 * sc * pop(W('Right-handed') - .05), '#ffffff');
      if (t >= W('bump') - .05) for (const [n, i] of [['k2', 0], ['k3', 1], ['k4', 2]]) { const h = dyn.marks[n]; const p = h && proj(h, Wd, Ht); if (p) bumpMark(g, p[0] - 40 * sc, p[1] - 30 * sc, sc, lin(t, W('bump') - .05 + i * .22, W('bump') + .15 + i * .22) * (Math.sin(t * 9 + i) > -.3 ? 1 : .85)); }
    } else { label(g, 'CORNER SEAT', Wd / 2, Ht * .14, 90 * sc * pop(W('corner') - .1), '#ffd60a'); if (t >= W('eat') - .1) label(g, 'PEACE ☮', Wd / 2, Ht * .14 + 110 * sc, 90 * sc * pop(W('peace') - .1), '#ffffff'); }
  }
  // TESTS
  if (where === 'cls' && t >= W('One')) {
    if (t < W('Right-handers') - .15) badge(g, Wd / 2, Ht * .24, 180 * sc, lin(t, W('Two') - .05, W('Two') + .3), '02', 'MOUSE', sc);
    mouseCard(g, t, Wd, Ht, sc);
  }
  // SPORTS
  if (where === 'gym') {
    if (t < W('Everyone') - .1) title(g, '03', 'SPORTS', Wd, Ht, lin(t, W('Three') - .05, W('Three') + .3), sc);
    else if (t < W('So', 2) - .1) { label(g, 'TRAINED FOR:', Wd / 2, Ht * .13, 64 * sc * pop(W('trains') - .1), '#ffffff'); label(g, 'RIGHT-HANDERS ✓', Wd / 2, Ht * .13 + 96 * sc, 80 * sc * pop(W('right-handers', 2) - .1), '#ffd60a'); }
    else if (t < W('nobody') - .12) label(g, 'A LEFTY?!', Wd / 2, Ht * .14, 120 * sc * pop(W('lefty') - .1, .3), '#e8508a');
    else if (t < W('Send') - .1) { label(g, '? ? ?', Wd / 2, Ht * .14, 140 * sc * pop(W('nobody') + .1, .3), '#ffffff'); if (t >= W('do') - .05) pill(g, '15 – 0', Wd / 2, Ht * .14 + 140 * sc, 60 * sc, '#e8508a', '#ffffff', lin(t, W('do') - .05, W('do') + .2)); }
    else {
      label(g, 'SEND THIS TO YOUR', Wd / 2, Ht * .13, 64 * sc * pop(W('Send') - .05), '#ffffff');
      label(g, 'LEFT-HANDED FRIEND', Wd / 2, Ht * .13 + 96 * sc, 84 * sc * pop(W('left-handed', 2) - .05, .3), '#ffd60a');
      plane2(g, Wd * .8, Ht * .3, 64 * sc, lin(t, W('friend') - .05, W('friend') + .25));
    }
  }
}
