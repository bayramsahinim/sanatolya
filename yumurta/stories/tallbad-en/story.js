// 3 secret DISADVANTAGES of being tall (English) — the flip side of tall-en, same kids and sets.
// Hook: the tall kid walks into a door frame (BONK) in the first second. 01 doors (short people walk right through; tall
// people: bonk, every single time — a counter), 02 the top shelf (everyone needs something from up there: he is the family
// ladder), 03 concerts (everyone behind him: "can you move? I can't see!" — so he watches from the very back), the call to share.
// Sets: HALL (x = 400, new): a school hallway, lockers, a doorway with a MIND YOUR HEAD sign, a lit room behind it;
// BED (x = 100: the shelf and the cookie jar), CONCERT (x = 300: now with a back wall and an EXIT sign).
// Every cue is pinned to a word of voice/words.json: W('word', n) = start of the n-th match.
import * as THREE from 'three';
import { stoneTex, woodTex, painted, flat, rng, D, shade } from '/engine/src/paint.js';
import { Toon, flap, blinkAt } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { Smoke, glow, beam } from '/engine/src/fx.js';

export const NAME = 'tallbad-en';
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
const SETX = { gym: 0, bed: 100, cls: 200, con: 300, hall: 400 };
const HL = SETX.hall;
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
  plane(g, 16, 7, X, 3.5, 4.2, wall, Math.PI);                                        // the back wall (he ends up against it)
  { const [c, cg] = cvs(256, 96); cg.fillStyle = '#1aa85a'; cg.fillRect(0, 0, 256, 96); cg.fillStyle = '#ffffff'; cg.font = '800 64px Poppins, sans-serif'; cg.textAlign = 'center'; cg.textBaseline = 'middle'; cg.fillText('EXIT', 128, 52);
    const ex = plane(g, .6, .22, X + .9, 2.9, 4.15, new THREE.MeshBasicMaterial({ map: ctex(c), color: HDR(1.6, 1.6, 1.6) }), Math.PI); ex.layers.set(1); ex.userData.noShadow = true; }
  const L = rigOf(scene, 'con');
  { const p = new THREE.PointLight('#c8b8ff', 3.0, 7, 1.3); p.position.set(X, 3.0, 2.6); L.add(p); }
  L.add(new THREE.HemisphereLight('#a890ff', '#2a1a3a', 1.4));
  spot(L, '#ffb8e8', 30, [X - 2, 4.4, -3.6], [X, 0, -1.4], .9); spot(L, '#9ad8ff', 26, [X + 2, 4.4, -3.6], [X + .5, 0, -1.0], .9);
  spot(L, '#fff0d8', 22, [X, 3.5, 3.5], [X, 1, -2], .7);
  sets.con = { g }; shadows(g);
}


// ---------------------------------------------------------------- HALL (x = 400): the hallway and the doorway
const DZ = -1.0, DW = 1.1, DH = 1.95;          // the door wall's plane, the opening's width and height
function signTex() {
  const [c, g] = cvs(512, 128); g.fillStyle = '#ffd23a'; g.fillRect(0, 0, 512, 128); g.strokeStyle = '#2a1a2c'; g.lineWidth = 10; g.strokeRect(5, 5, 502, 118);
  g.fillStyle = '#2a1a2c'; g.font = '800 58px Poppins, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('MIND YOUR HEAD', 256, 68); return ctex(c);
}
function buildHall(scene) {
  const X = HL, g = new THREE.Group(); scene.add(g);
  box(g, 14, .1, 12, X, -.05, 0, painted(stoneTex({ base: '#d8dce4', seam: '#b0b8c8', bw: 128, bh: 128, rep: [9, 8] })));
  const wallM = flat('#d8c48a'), dadoM = flat('#4a9a7a'), side = 6 - DW / 2;
  // the door wall: left, right and the lintel above the opening; a green dado band in front
  for (const s of [-1, 1]) { box(g, side, 3.6, .2, X + s * (DW / 2 + side / 2), 1.8, DZ, wallM); box(g, side, .9, .02, X + s * (DW / 2 + side / 2), .45, DZ + .11, dadoM); }
  box(g, DW, 3.6 - DH, .2, X, DH + (3.6 - DH) / 2, DZ, wallM);
  // the frame: two jambs and a header, the sign on the lintel
  const fr = flat('#8a5a34');
  for (const s of [-1, 1]) box(g, .09, DH, .28, X + s * (DW / 2 + .045), DH / 2, DZ, fr);
  box(g, DW + .18, .1, .28, X, DH + .05, DZ, fr);
  plane(g, .95, .24, X, DH + .3, DZ + .115, painted(signTex()));
  // the open door, swung into the room
  box(g, .05, DH - .05, DW - .1, X + DW / 2 - .02, (DH - .05) / 2, DZ - .62, flat('#b8844a')); ball(g, .035, X + DW / 2 - .08, 1.0, DZ - 1.05, flat('#e8c040'));
  // lockers on both sides
  const LC = ['#3a7ad8', '#3a7ad8', '#e8483a', '#3a7ad8'];
  for (const s of [-1, 1]) for (let i = 0; i < 4; i++) { const x = X + s * (DW / 2 + .55 + i * .52), c = s > 0 ? ['#e8483a', '#f4c040', '#e8483a', '#3aa87a'][i] : LC[i];
    box(g, .5, 1.9, .42, x, .95, DZ + .32, flat(c)); box(g, .04, 1.86, .43, x - .25, .95, DZ + .32, flat(shade(c, .7)));
    for (let k = 0; k < 3; k++) box(g, .26, .025, .02, x, 1.6 + k * .06, DZ + .54, flat(shade(c, .6)));
    box(g, .03, .12, .03, x + .17, 1.0, DZ + .55, flat('#c8ccd8')); }
  plane(g, .6, .8, X + 1.75, 2.6, DZ + .11, painted(posterTex('globe'))); plane(g, .6, .8, X - 1.75, 2.6, DZ + .11, painted(posterTex('abc')));
  // the room behind: a back wall with a window, a ceiling, a warm lamp
  plane(g, 8, 3.6, X, 1.8, DZ - 3.2, painted(classWallTex())); box(g, 8, .9, .02, X, .45, DZ - 3.18, dadoM);
  const w = plane(g, 1.2, 1.0, X - .3, 2.0, DZ - 3.17, new THREE.MeshBasicMaterial({ color: HDR(1.7, 2.0, 2.4) })); w.layers.set(1); w.userData.noShadow = true;
  box(g, 14, .2, 12, X, 3.7, 0, flat('#f4f0e6'));
  const bulb = new THREE.BoxGeometry(1.2, .05, .2); for (const z of [1.2, DZ - 1.8]) lamp(g, bulb, X, 3.57, z, HDR(2.6, 2.5, 2.1));
  const L = rigOf(scene, 'hall');
  L.add(new THREE.HemisphereLight('#e4ecff', '#8a7a6a', 1.1));
  spot(L, '#fff0d8', 16, [X + 1.0, 3.4, 2.6], [X, .8, DZ], .9);
  { const p = new THREE.PointLight('#ffe0b0', 3.4, 7, 1.3); p.position.set(X, 3.0, DZ - 1.7); L.add(p); }
  { const p = new THREE.PointLight('#ffe8c8', 2.4, 8, 1.3); p.position.set(X, 3.2, 1.2); L.add(p); }
  sets.hall = { g }; shadows(g);
}

// ---------------------------------------------------------------- CAST
const KID = { bodyW: 186, limb: 15, collar: false };
export const LOOK = {
  tall: { ...KID, cloth: '#4a7ad8', hairStyle: 'crop', hairColor: '#6a4028', height: 2.15, bodyW: 176 },
  short: { ...KID, cloth: '#f4c430', hairStyle: 'bun', hairColor: '#8a5230', height: 1.3, bodyW: 200, headW: 296, headH: 270, pocket: true },
  k1: { ...KID, cloth: '#3aa87a', hairStyle: 'crop', hairColor: '#2a1a14', height: 2.02 },
  k2: { ...KID, cloth: '#8a6ad8', hairStyle: 'long', hairColor: '#3a2418', height: 2.06 },
  k3: { ...KID, cloth: '#9a9aaa', hairStyle: 'crop', hairColor: '#4a2a1a', height: 1.98 },
  k4: { ...KID, cloth: '#3a9ab8', hairStyle: 'crop', hairColor: '#c89048', height: 2.1 },
  k5: { ...KID, cloth: '#d86a5a', hairStyle: 'crop', hairColor: '#2a1a14', height: 2.0 },
  k6: { ...KID, cloth: '#e8984a', hairStyle: 'crop', hairColor: '#5a3a24', height: 1.7 },
  mom: { ...KID, cloth: '#a83a5a', hairStyle: 'bun', hairColor: '#3a2a24', height: 1.8, bodyW: 200, buttons: '#f4d860', collar: true },
  singer: { ...KID, cloth: '#e8508a', hairStyle: 'wild', hairColor: '#2a1a14', height: 1.8 },
};
// the shelf queue: everyone who needs something from up there
const QUEUE = [['short', BD + 1.4, -.55], ['mom', BD + .78, -.5], ['k6', BD + .15, -.6]];
const TALLSPOT = V(CHAIR.x - .62, 0, CHAIR.z + .25);
// concert: the crowd right behind him (they can't see), and later all of them up front without him
const BEHIND = [['k1', -1.0, .15], ['k2', -.35, .3], ['k3', .35, .25], ['k4', 1.0, .1], ['k5', -.65, .8], ['k6', .7, .85], ['short', .02, .75]];
const FRONT2 = [['k1', -1.2, -1.7], ['k2', -.5, -1.55], ['k3', .1, -1.25], ['k4', .75, -1.6], ['k5', 1.4, -1.75], ['k6', -1.6, -1.15], ['short', .4, -.95]];
const BACKZ = 3.55;

// the bonks: when his forehead meets the frame
let BONKS = [];

// ---------------------------------------------------------------- CAMERA (every key pinned to a word)
function cameraPath() {
  const keys = [
    // HOOK: the doorway, the sign; he walks straight into the frame
    { t: 0, pos: [HL + .15, 1.6, DZ + 3.4], look: [HL, 1.75, DZ - .5], fov: 56, creep: .3, drift: .03 },
    { t: W('secret') - .1, dur: .26, move: 'whip', pos: [HL + .1, 1.7, DZ + 2.7], look: [HL, 1.85, DZ - .4], fov: 50, creep: .35 },
    // "One: doors.": the doorway, wide
    { t: W('One') - .1, dur: .34, move: 'whip', pos: [HL - .4, 1.5, DZ + 3.6], look: [HL, 1.6, DZ - .5], fov: 58, creep: .3, drift: .04 },
    // "Tall people? Bonk.": close on the frame
    { t: W('Tall', 2) - .1, dur: .3, move: 'whip', pos: [HL + .2, 1.7, DZ + 2.8], look: [HL, 1.85, DZ - .3], fov: 50, creep: .35 },
    // "Two: the top shelf.": up at the shelf
    { t: W('Two') - .1, dur: .34, move: 'whip', pos: [SHELF.x - .35, 1.5, .4], look: [SHELF.x, 2.15, -2.1], fov: 46, creep: .35 },
    // "Everyone needs something from up there...": the queue
    { t: W('Everyone') - .1, dur: .3, move: 'whip', pos: [BD + 1.3, 1.5, 2.5], look: [BD + 1.45, 1.35, -1.4], fov: 56, creep: .3, drift: .03 },
    // "Congrats. You're the family ladder.": close on him, arm up
    { t: W('Congrats') - .1, dur: .3, move: 'whip', pos: [TALLSPOT.x - .3, 1.8, 1.4], look: [TALLSPOT.x, 1.85, TALLSPOT.z], fov: 46, creep: .35 },
    // "Three: concerts.": from the back of the hall: him, right in the middle, in front of everyone
    { t: W('Three') - .1, dur: .34, move: 'whip', pos: [CN + .2, 2.3, 2.6], look: [CN, 1.6, -4.5], fov: 54, creep: .3, drift: .04 },
    // "Everyone behind you:": from the stage: his face, and the crowd right behind him
    { t: W('Everyone', 2) - .1, dur: .3, move: 'whip', pos: [CN + .3, 1.85, -3.3], look: [CN, 1.55, 0], fov: 50, creep: .35 },
    // "So you watch the show...": from the stage, wide: the crowd up front, him alone at the back wall
    { t: W('So') - .1, dur: .34, move: 'whip', pos: [CN + .3, 2.3, -3.3], look: [CN, 1.3, 2.5], fov: 60, creep: .3, drift: .03 },
    { t: W('very') - .1, dur: .9, move: 'glide', pos: [CN + .1, 2.0, -.4], look: [CN, 1.6, BACKZ], fov: 46, creep: .35 },
    // "Send this to your tallest friend.": push in, he waves
    { t: W('Send') - .1, dur: .5, move: 'glide', pos: [CN + .15, 1.95, 1.6], look: [CN, 1.9, BACKZ], fov: 40, creep: .35, drift: .03 },
  ];
  const cp = new CamPath(keys, { fps: FPS });
  for (const b of BONKS) cp.kick(b + .01, .5);
  cp.kick(W('ladder') + .02, .4); cp.kick(W('see') + .02, .4); cp.kick(W('back') + .02, .4);
  return cp;
}

// ---------------------------------------------------------------- SETUP
export async function setup(ctx) {
  C = ctx; W = wordTimes(ctx.words);
  DUR = Math.ceil((ctx.words[ctx.words.length - 1].end + 1.7) * FPS) / FPS;
  BONKS = [.6, W('Bonk'), W('Every'), W('Single'), W('Time')];
  const { scene } = ctx;
  scene.background = new THREE.Color('#2a3048');
  buildGym(scene); buildBed(scene); buildClass(scene); buildCon(scene); buildHall(scene);
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, scene);
  dyn.flash = glow(scene, [0, 0, 0], '#ffffff', .6, 1); dyn.flash.visible = false;
  dyn.sparkle = new Smoke(scene, { color: '#ffe680', maxPoints: 200, H: ctx.H, additive: true });
  dyn.zzz = new Smoke(scene, { color: '#f4f6ee', maxPoints: 160, H: ctx.H });
  dyn.cam = cameraPath();
}

// ---------------------------------------------------------------- PER FRAME
const FACE = { gym: [1, .99, .97], bed: [.98, .98, 1], cls: [1, .99, .97], con: [1, .98, 1], hall: [1, .99, .97] };
const SHADE = { gym: '#e6dce8', bed: '#d8d4f0', cls: '#e6dce4', con: '#d8c8f0', hall: '#e6dce4' };
const GRADE = { gym: [1.03, 1.0, .97], bed: [.97, .98, 1.05], cls: [1.02, 1.0, .98], con: [1.02, .97, 1.06], hall: [1.02, 1.0, .98] };
const KEYPOS = { gym: V(GY + .6, 4.7, -.6), bed: V(BED.x0 - .55, 1.1, BED.z + .2), cls: V(CL - 6, 3.6, -.6), con: V(CN, 4.0, -4.2), hall: V(HL + 1.0, 3.4, 2.6) };

// where he is in the doorway: walking up, the bonk, knocked back, dazed
function bonkPose(t, list) {
  let i = -1; for (let k = 0; k < list.length; k++) if (t >= list[k] - .5) i = k;
  if (i < 0) return { z: DZ - 1.6, walk: 1, after: -1 };
  const b = list[i], prevB = i > 0 ? list[i - 1] : -9, gap = b - prevB, appr = Math.min(.5, gap - .2);
  const start = gap < 1.5 ? DZ - .36 : DZ - 1.3;
  if (t < b) { const k = S(lin(t, b - appr, b)); return { z: lerp(start, DZ - .07, k), walk: 1, after: -1 }; }
  const a = t - b; return { z: DZ - .07 - .29 * Math.min(1, a / .12), walk: 0, after: a, n: i };
}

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
  let focus = null, flash = 0;
  const look = { sat: 1.15, lift: [.06, .05, .09], bloom: .5, vignette: .3, tint: GRADE[where] };
  dyn.marks = {};

  // ================= HALL: the hook and "doors" =================
  if (where === 'hall') {
    const hook = t < W('One');
    const shortOn = t >= W('Short') - .1 && t < W('Tall', 2) - .1;
    if (shortOn) {
      // she strolls right through, grinning, toward us
      const k = lin(t, W('Short') - .1, W('Tall', 2) - .1);
      put('short', HL - .05, lerp(DZ - 1.4, DZ + 1.3, k), { expr: 'grin', look: .1, blink: bl(3), armL: [20 + Math.sin(t * 9) * 14, 10], armR: [20 - Math.sin(t * 9) * 14, 10], bob: Math.abs(Math.sin(t * 9)) * 8 });
    }
    if (hook || t >= W('Tall', 2) - .1) {
      const list = hook ? [BONKS[0]] : BONKS.slice(1), P = bonkPose(t, list);
      const dazed = P.after >= 0, a = P.after;
      const tilt = dazed ? -10 - 16 * Math.exp(-a * 4) * Math.cos(a * 22) : 0;
      put('tall', HL + .02, P.z, { expr: dazed ? (a < .5 ? 'surprised' : 'worried') : (hook ? 'smile' : 'neutral'), look: 0, gazeY: dazed ? -.4 : 0, blink: bl(1, ...list), brow: dazed ? .8 : 0,
        armL: dazed && a < .6 ? [120, 60] : [20 + (P.walk ? Math.sin(t * 9) * 16 : 0), 10], armR: [20 - (P.walk ? Math.sin(t * 9) * 16 : 0), 10], tilt, bob: P.walk ? Math.abs(Math.sin(t * 9)) * 8 : 0 }, { scale: 1.03 });
      dyn.marks.head = V(HL, DH + .1, DZ + .12);
      if (dazed && a < 1.6) dyn.sparkle.wisps.push({ n: 10, size: .05, alpha: .9, speed: .3, seed: 7, path: (u, tt, i) => { const ang = i * .63 + tt * 5; return [HL + Math.cos(ang) * .34, DH - .25 + Math.sin(ang * 2) * .04, DZ + .25 + Math.sin(ang) * .12]; } });
      dyn.bonkN = dazed ? P.n + (hook ? 0 : 1) : (hook ? 0 : (P.n ?? -1) + 0);
      dyn.bonkAfter = a;
    }
    focus = V(HL, 1.6, DZ);
  }

  // ================= BED: the top shelf (he is the family ladder) =================
  if (where === 'bed') {
    dyn.tent.visible = false; dyn.feet.visible = false; dyn.lump.visible = false;
    const bx = (BED.x0 + BED.x1) / 2; dyn.quilt.visible = dyn.quiltHang.visible = true;
    dyn.quilt.scale.x = dyn.quiltHang.scale.x = BED.x1 - BED.x0 - .04; dyn.quilt.position.x = dyn.quiltHang.position.x = bx;
    const q = t >= W('Everyone') - .1, called = t >= W('call') - .05, cong = t >= W('Congrats') - .1;
    if (q) QUEUE.forEach(([n, x, z], i) => {
      const ask = t >= W('Everyone') + i * .25 && !cong, pt = ask ? [150 + Math.sin(t * 7 + i) * 8, 30] : [20, 10];
      put(n, x, z, { expr: cong ? 'grin' : called ? 'smile' : 'neutral', look: .45, gazeX: .7, gazeY: -.5, lookY: .2, blink: bl(10 + i), armR: pt, armL: [20, 10], bob: ask ? Math.abs(Math.sin(t * 6 + i)) * 5 : 0 }, { scale: n === 'k6' ? .85 : 1 });
      dyn.marks[n] = cast[n].toWorld(0, 0);
    });
    // him: under the shelf, sighing; on "Congrats" he reaches the jar down
    let jarInHand = false;
    const r = ramp(t, W('Congrats') - .1, W('Congrats') + .3), down = ramp(t, W('ladder') + .1, W('ladder') + .5);
    const T = put('tall', TALLSPOT.x, TALLSPOT.z, { expr: cong ? 'worried' : called ? 'worried' : 'neutral', look: called ? -.3 : 0, gazeX: called ? -.4 : 0, gazeY: lerp(cong ? .8 : 0, 0, down), blink: bl(5, W('call')),
      armR: [lerp(lerp(14, 162, r), 70, down), 0], armL: [14, 10], brow: called ? .6 : 0 });
    const h = T.hand(1);
    if (h && r > .9) { jarInHand = true; dyn.jar.position.set(h.x, h.y - .12, h.z + .05); }
    if (!jarInHand) dyn.jar.position.set(SHELF.x, SHELF.y + .025, -2.1);
    dyn.marks.tall = T.toWorld(0, 0);
    if (t >= W('Two') - .1 && t < W('Everyone') - .1) dyn.sparkle.wisps.push({ n: 14, size: .04, alpha: .8, speed: .5, seed: 6, path: (u, tt, i) => { const a = i * 2.4 + tt * 2; return [SHELF.x + Math.cos(a) * (.2 + u * .1), SHELF.y + .05 + ((i * .37 + u) % 1) * .4, -2.0]; } });
    focus = cong ? V(TALLSPOT.x, 1.8, TALLSPOT.z) : q ? V(BD + 1.3, 1.3, -.8) : V(SHELF.x, SHELF.y, -2.1);
  }

  // ================= CONCERT =================
  if (where === 'con') {
    dyn.beams.forEach((b, i) => { const a = Math.sin(t * (1.1 + i * .3) + i * 2) * .5; b.rotation.z = a; b.rotation.x = .25 + Math.sin(t * .9 + i) * .15; });
    dyn.screenMat.color.copy(HDR(1.2 + .5 * Math.abs(Math.sin(t * 4.2)), 1.2, 1.4));
    const backOf = z => cam.position.z > z;
    put('singer', CN - 1.4, -4.5, { expr: 'grin', look: 0, back: false, blink: bl(30), armR: [150 + Math.sin(t * 8) * 15, 20], armL: [40 + Math.sin(t * 8) * 20, 30], propR: 'stick', bob: Math.abs(Math.sin(t * 8)) * 8 }, { y: .8 });
    const exiled = t >= W('So') - .1, send = t >= W('Send') - .1;
    if (!exiled) {
      // him in the middle, the crowd stuck behind him: craning, hopping, angry
      const mad = t >= W('Everyone', 2) - .1;
      put('tall', CN, -.6, { expr: mad ? 'worried' : 'grin', look: mad ? -.2 : 0, back: backOf(-.6), blink: bl(51, W('move')), armL: mad ? [20, 10] : [160, 10], armR: mad ? [20, 10] : [150, 20], bob: mad ? 0 : Math.abs(Math.sin(t * 6)) * 6, brow: mad ? .6 : 0 });
      for (const [n, x, z] of BEHIND) { const ph = n.charCodeAt(1) * 1.7;
        put(n, CN + x, z, { expr: mad ? (ph % 2 > 1 ? 'angry' : 'worried') : 'smile', look: x * -.2, back: backOf(z), blink: bl(40 + n.charCodeAt(1)), armL: mad ? [150 + Math.sin(t * 7 + ph) * 15, 30] : [20, 10], armR: [20, 10], bob: Math.abs(Math.sin(t * 7 + ph)) * (mad ? 14 : 5), brow: mad ? .7 : 0 }, { scale: n === 'short' ? 1 : .8 });
        dyn.marks[n] = cast[n].toWorld(0, 0); }
      dyn.marks.tall = cast.tall.toWorld(0, 40);
    } else {
      // the crowd up front, happy; him alone at the back wall, under the EXIT sign
      for (const [n, x, z] of FRONT2) { const ph = n.charCodeAt(1) * 1.7, up = Math.sin(t * 3 + ph) > .3;
        put(n, CN + x, z, { expr: 'grin', look: 0, back: backOf(z), blink: bl(40 + n.charCodeAt(1)), armL: up ? [160, 10] : [20, 10], armR: up ? [150, 20] : [20, 10], bob: Math.abs(Math.sin(t * 6 + ph)) * 8 }, { scale: n === 'short' ? 1 : .8 }); }
      put('tall', CN + .1, BACKZ, { expr: send ? 'grin' : 'worried', look: 0, back: backOf(BACKZ), blink: bl(52, W('Send')), armL: [20, 10], armR: send ? [150 + Math.sin(t * 12) * 18, 20] : [20, 10], brow: send ? 0 : .5 });
      dyn.marks.tall = cast.tall.toWorld(0, 40);
      focus = t >= W('very') - .1 ? V(CN + .1, 1.9, BACKZ) : null;
    }
    if (!exiled && t >= W('Everyone', 2) - .1) focus = V(CN, 1.8, -.6);
    look.bloom = .8; look.vignette = .38;
  }

  for (const k of ['sparkle', 'zzz']) dyn[k].update(t);
  if (focus) Object.assign(look, { focus: cam.position.distanceTo(focus), coc: 3.2, range: 2.5 });
  look.blur = cp.moving > .15 ? 16 : 0;
  look.flash = flash;
  dyn.where = where;
  return look;
}

// ---------------------------------------------------------------- 2D overlay (labels, tags, badges, icons)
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
  g.beginPath(); for (let i = 0; i < 18; i++) { const a = i / 18 * 6.283, r = (i % 2 ? 62 : 120) * sc; g.lineTo(Math.cos(a) * r, Math.sin(a) * r); } g.closePath(); g.fill(); g.stroke(); g.restore();
  label(g, s, x, y, 54 * sc * backOut(k), '#ffffff'); }
function ladder(g, x, y, sc, k) { if (k <= 0) return; g.save(); g.translate(x, y); g.scale(backOut(k), backOut(k)); g.rotate(.12); g.lineCap = 'round';
  for (const [w, c] of [[22 * sc, '#140c1c'], [12 * sc, '#f4c040']]) { g.strokeStyle = c; g.lineWidth = w; g.beginPath(); g.moveTo(-50 * sc, -150 * sc); g.lineTo(-50 * sc, 150 * sc); g.moveTo(50 * sc, -150 * sc); g.lineTo(50 * sc, 150 * sc);
    for (let i = 0; i < 5; i++) { const yy = -120 * sc + i * 60 * sc; g.moveTo(-50 * sc, yy); g.lineTo(50 * sc, yy); } g.stroke(); } g.restore(); }
export function overlay(g, t, ctx) {
  const { W: Wd, H: Ht } = ctx, where = dyn.where, sc = Wd / 1080;
  const pop = (t0, d = .25) => backOut(lin(t, t0, t0 + d));
  // HALL: the hook and the doors
  if (where === 'hall') {
    const hook = t < W('One');
    if (hook) {
      label(g, 'BEING TALL', Wd / 2, Ht * .08, 84 * sc * pop(0, .3), '#ffffff');
      if (t >= W('3') - .05) { label(g, '3', Wd / 2, Ht * .08 + 125 * sc, 170 * sc * pop(W('3') - .05, .3), '#ffd60a'); label(g, 'SECRET DISADVANTAGES', Wd / 2, Ht * .08 + 235 * sc, 66 * sc * pop(W('secret') - .05), '#ff6a5a'); }
    } else if (t < W('Short') - .1) title(g, '01', 'DOORS', Wd, Ht, lin(t, W('One') - .05, W('One') + .3), sc);
    else if (t < W('Tall', 2) - .1) { label(g, 'SHORT PEOPLE:', Wd / 2, Ht * .13, 70 * sc * pop(W('Short') - .05), '#ffffff'); if (t >= W('walk') - .05) label(g, 'WALK RIGHT THROUGH ✓', Wd / 2, Ht * .13 + 100 * sc, 72 * sc * pop(W('walk') - .05), '#ffd60a'); }
    else { label(g, 'TALL PEOPLE:', Wd / 2, Ht * .13, 70 * sc * pop(W('Tall', 2) - .05), '#ffffff'); }
    // the BONK burst at each hit, and the counter
    const p = dyn.marks.head && proj(dyn.marks.head, Wd, Ht);
    const list = hook ? [BONKS[0]] : t >= W('Tall', 2) - .1 ? BONKS.slice(1) : [];
    for (const b of list) if (t >= b - .02 && t < b + .55 && p) burst(g, 'BONK!', p[0] + 150 * sc, p[1] - 60 * sc, sc, lin(t, b - .02, b + .12) * (t > b + .4 ? 1 - lin(t, b + .4, b + .55) : 1));
    if (!hook && t >= W('Bonk') - .02) { const n = BONKS.slice(1).filter(b => t >= b - .02).length; pill(g, `BONK ×${n}`, Wd / 2, Ht * .13 + 110 * sc, 64 * sc, '#e8323a', '#ffffff', lin(t, W('Bonk') - .02, W('Bonk') + .2)); }
  }
  // BED: the top shelf
  if (where === 'bed') {
    if (t < W('Everyone') - .1) title(g, '02', 'TOP SHELF', Wd, Ht, lin(t, W('Two') - .05, W('Two') + .3), sc);
    else if (t < W('Congrats') - .1) {
      QUEUE.forEach(([n], i) => { const p = dyn.marks[n] && proj(dyn.marks[n], Wd, Ht); const t0 = W('Everyone') + i * .3;
        if (p && t >= t0 && t < W('call') - .05) pill(g, ['CAN YOU GET THAT?', 'THE BIG POT?', 'MY BALL!'][i], p[0], p[1] - (230 + i * 70) * sc, 40 * sc, '#ffffff', '#2a1a2c', lin(t, t0, t0 + .2)); });
      if (t >= W('call') - .05) { label(g, 'HEY, TALL ONE!', Wd / 2, Ht * .14, 96 * sc * pop(W('call') - .05, .3), '#ffd60a'); }
    } else {
      label(g, 'CONGRATS…', Wd / 2, Ht * .12, 80 * sc * pop(W('Congrats') - .05), '#ffffff');
      if (t >= W('family') - .1) { label(g, 'THE FAMILY LADDER', Wd / 2, Ht * .12 + 100 * sc, 84 * sc * pop(W('family') - .1, .3), '#ffd60a'); ladder(g, Wd * .2, Ht * .38, sc, lin(t, W('ladder') - .05, W('ladder') + .25)); }
    }
  }
  // CONCERT
  if (where === 'con') {
    if (t < W('Everyone', 2) - .1) title(g, '03', 'CONCERTS', Wd, Ht, lin(t, W('Three') - .05, W('Three') + .3), sc);
    else if (t < W('So') - .1) {
      label(g, 'EVERYONE BEHIND YOU:', Wd / 2, Ht * .12, 66 * sc * pop(W('behind') - .1), '#ffffff');
      const pa = dyn.marks.k2 && proj(dyn.marks.k2, Wd, Ht), pb = dyn.marks.k4 && proj(dyn.marks.k4, Wd, Ht);
      if (pa && t >= W('Can') - .05) pill(g, 'CAN YOU MOVE?!', Wd * .3, Ht * .24, 46 * sc, '#ffffff', '#e8323a', lin(t, W('Can') - .05, W('Can') + .2));
      if (pb && t >= W('I') - .05) pill(g, "I CAN'T SEE!", Wd * .7, Ht * .31, 46 * sc, '#ffffff', '#e8323a', lin(t, W('I') - .05, W('I') + .2));
    }
    else if (t < W('Send') - .1) { label(g, 'YOUR SPOT:', Wd / 2, Ht * .12, 66 * sc * pop(W('watch') - .1), '#ffffff'); if (t >= W('very') - .1) label(g, 'THE VERY BACK', Wd / 2, Ht * .12 + 96 * sc, 92 * sc * pop(W('very') - .1, .3), '#ffd60a');
      const p = dyn.marks.tall && proj(dyn.marks.tall, Wd, Ht); if (p && t >= W('from', 2) - .1) arrow(g, Wd * .2, Ht * .3, p[0] - 80 * sc, p[1] - 20 * sc, sc, lin(t, W('from', 2) - .1, W('from', 2) + .2)); }
    else {
      label(g, 'SEND THIS TO YOUR', Wd / 2, Ht * .13, 64 * sc * pop(W('Send') - .05), '#ffffff');
      label(g, 'TALLEST FRIEND', Wd / 2, Ht * .13 + 96 * sc, 92 * sc * pop(W('tallest') - .05, .3), '#ffd60a');
      plane2(g, Wd * .8, Ht * .3, 64 * sc, lin(t, W('friend') - .05, W('friend') + .25));
    }
  }
}
