// The Entire History of the OTTOMAN EMPIRE — long-form (16:9, ~17 min) in the egg-head style.
// Structure measured on a successful long-form history video: ~38 % 3D scenes, ~26 % narrator cards, ~24 % satellite
// maps, ~11 % real paintings/photos, a new picture every ~5 s, chapter cards. The flat shots (map, host, real, card) are
// drawn in 2D with no WebGL work (main.js look.skip3d), so only the 3D scenes cost real render time.
// The shot list follows the "# KIND ..." notes of voice/script_src.txt one by one (SH[i] <-> i-th note).
// Sets (x): palace 0, kafes 100, village 200, house 300, camp 400, walls 500, harbor 600, dome 700, garden 800,
// field 900, barracks 1000, station 1100, assembly 1200.
import * as THREE from 'three';
import { stoneTex, woodTex, carpetTex, wallTex, domeTex, ciniTex, frizTex, painted, flat, rng, D, shade } from '/engine/src/paint.js';
import { Toon, blinkAt, flap } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { glow } from '/engine/src/fx.js';
import { kandil, voussoirArch } from '/engine/src/props.js';
import { initFlat, drawHost, drawMap, drawReal, drawCard, txt, PAL, mapView } from './flat.js';

export const NAME = 'ottoman-en';
export const FPS = 24;
export const SIZE = [1920, 1080];
export let DUR = 1002;
export const CUES = [];

const S = smoother;
const lin = (t, a, b) => Math.max(0, Math.min(1, (t - a) / (b - a)));
const ramp = (t, a, b) => S(lin(t, a, b));
const lerp = (a, b, k) => a + (b - a) * k;
const V = (...a) => new THREE.Vector3(...a);
const HDR = (r, g, b) => new THREE.Color().setRGB(r, g, b);
const backOut = x => x <= 0 ? 0 : x >= 1 ? 1 : 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2;
const BASE = '/stories/ottoman-en/';

let C, WORDS, LT;                     // ctx, words, line times [[start, end]]
const cast = {}, sets = {}, dyn = { rigs: {} };
let SHOTS = [], CHAPS = [];

// ---------------------------------------------------------------- 3D helpers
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
const cone = (g, r, h, x, y, z, mat, seg = 24) => { const m = new THREE.Mesh(new THREE.ConeGeometry(r, h, seg), mat); m.position.set(x, y, z); g.add(m); return m; };
const plane = (g, w2, h2, x, y, z, mat, ry = 0) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w2, h2), mat); m.position.set(x, y, z); m.rotation.y = ry; g.add(m); return m; };
const floor = (g, w2, d2, x, z, mat, y = 0) => { const m = plane(g, w2, d2, x, y, z, mat); m.rotation.x = -Math.PI / 2; m.userData.noShadow = true; return m; };
const lampM = (g, geo, x, y, z, col) => { const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: col })); m.position.set(x, y, z); m.layers.set(1); m.userData.noShadow = true; g.add(m); return m; };
const backdrop = (g, w2, h2, x, y, z, tex, gain = 1) => { const m = plane(g, w2, h2, x, y, z, new THREE.MeshBasicMaterial({ map: tex, color: HDR(gain, gain, gain), fog: false })); m.userData.noShadow = true; return m; };
function spot(L, col, k, pos, tgt, ang = .6, size = 2048) {
  const s = new THREE.SpotLight(col, k / 10, 0, ang, .6, 0); s.position.set(...pos); s.target.position.set(...tgt);
  s.castShadow = true; s.shadow.mapSize.set(size, size); s.shadow.bias = -.0004; s.shadow.normalBias = .02; s.shadow.radius = 3; L.add(s); L.add(s.target); return s;
}
const rigOf = (scene, name) => { const L = new THREE.Group(); scene.add(L); dyn.rigs[name] = L; return L; };

function skyTex({ top = '#3a8ee8', bot = '#bfe4ff', clouds = 6, stars = 0, moon = false, sun = null, seed = 3, hills = null, city = null } = {}) {
  const [c, g] = cvs(1024, 512), R = rng(seed);
  const gr = g.createLinearGradient(0, 0, 0, 512); gr.addColorStop(0, D(top)); gr.addColorStop(1, D(bot)); g.fillStyle = gr; g.fillRect(0, 0, 1024, 512);
  for (let i = 0; i < stars; i++) { g.fillStyle = `rgba(255,255,240,${.4 + R() * .6})`; g.beginPath(); g.arc(R() * 1024, R() * 330, R() * 1.6 + .6, 0, 6.29); g.fill(); }
  if (moon) { g.fillStyle = D('#fff4c8'); g.beginPath(); g.arc(780, 100, 34, 0, 6.29); g.fill(); g.fillStyle = D(top); g.beginPath(); g.arc(796, 90, 30, 0, 6.29); g.fill(); }
  if (sun) { const s = g.createRadialGradient(sun[0], sun[1], 0, sun[0], sun[1], 260); s.addColorStop(0, 'rgba(255,246,200,1)'); s.addColorStop(.12, 'rgba(255,214,120,.95)'); s.addColorStop(.4, 'rgba(255,150,80,.35)'); s.addColorStop(1, 'rgba(255,120,80,0)'); g.fillStyle = s; g.fillRect(0, 0, 1024, 512); }
  for (let i = 0; i < clouds; i++) { const x = 60 + R() * 900, y = 50 + R() * 200, s = 26 + R() * 30; g.fillStyle = sun ? 'rgba(255,200,170,.6)' : 'rgba(255,255,255,.92)';
    for (let k = 0; k < 6; k++) { g.beginPath(); g.arc(x + (k - 2.5) * s * .55, y - Math.sin(k / 5 * Math.PI) * s * .5, s * (.5 + Math.sin(k / 5 * Math.PI) * .35), 0, 6.29); g.fill(); } g.fillRect(x - s * 1.6, y - s * .1, s * 3.2, s * .45); }
  if (hills) { g.fillStyle = D(hills); g.beginPath(); g.moveTo(0, 512); for (let x = 0; x <= 1024; x += 16) g.lineTo(x, 420 - 40 * Math.sin(x / 140 + seed) - 20 * Math.sin(x / 47)); g.lineTo(1024, 512); g.fill(); }
  if (city) { g.fillStyle = D(city); for (let x = 0; x < 1024; x += 30 + R() * 30) { const h = 20 + R() * 50; g.fillRect(x, 440 - h, 26 + R() * 20, h + 80); }
    for (const x of [300, 520, 700]) { g.beginPath(); g.arc(x, 400, 46, Math.PI, 0); g.fill(); g.fillRect(x - 60, 400, 120, 80); g.fillRect(x + 70, 300, 10, 120); g.beginPath(); g.moveTo(x + 68, 300); g.lineTo(x + 75, 270); g.lineTo(x + 82, 300); g.fill(); } }
  return ctex(c);
}
function groundTex(base = '#7cae4a', seed = 5, rep = [12, 12], spots = '#000') {
  const [c, g] = cvs(512, 512), R = rng(seed); g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 1400; i++) { g.strokeStyle = shade(base, .82 + R() * .36); g.lineWidth = 2; const x = R() * 512, y = R() * 512; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (R() - .5) * 6, y - 6 - R() * 8); g.stroke(); }
  return ctex(c, rep);
}
function waterTex() { const [c, g] = cvs(512, 512), R = rng(12); g.fillStyle = '#2a6ab0'; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 260; i++) { g.strokeStyle = `rgba(255,255,255,${.12 + R() * .2})`; g.lineWidth = 3; const x = R() * 512, y = R() * 512; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + 12, y - 5, x + 26, y); g.stroke(); }
  return ctex(c, [10, 10]); }
function latticeTex() { const [c, g] = cvs(256, 256); g.fillStyle = '#5a3a24'; g.fillRect(0, 0, 256, 256); g.globalCompositeOperation = 'destination-out';
  for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { g.beginPath(); g.arc(16 + i * 32, 16 + j * 32, 11, 0, 6.29); g.fill(); } const t = ctex(c, [2, 2]); return t; }

// ---------------------------------------------------------------- SETS
const X = { palace: 0, kafes: 100, village: 200, house: 300, camp: 400, walls: 500, harbor: 600, dome: 700, garden: 800, field: 900, barracks: 1000, station: 1100, assembly: 1200 };
function tiledWall(g, X0, w2, h2, z, kind = 'lale', ground = '#f4eee0') {
  const m = new THREE.MeshLambertMaterial({ map: ciniTex({ kind, ground, rep: [w2 / 1.2, h2 / 1.2] }) });
  plane(g, w2, h2, X0, h2 / 2, z, m).userData.noShadow = true;
}
function buildPalace(scene) {
  const x0 = X.palace, g = new THREE.Group(); scene.add(g);
  floor(g, 16, 12, x0, -1, painted(carpetTex({ base: '#a8303a', band: '#d9a441', rep: [3, 3] })));
  tiledWall(g, x0, 16, 6, -4.5, 'lale');
  for (const sx of [-1, 1]) { const w = plane(g, 12, 6, x0 + sx * 6.5, 3, 0, new THREE.MeshLambertMaterial({ map: ciniTex({ kind: 'rumi', ground: '#eef0f4', rep: [8, 4] }) }), -sx * Math.PI / 2); w.userData.noShadow = true; }
  for (const sx of [-4, 0, 4]) { const a = voussoirArch({ span: 2.6, rise: 1.3, thick: .32, depth: .5, n: 13 }); a.position.set(x0 + sx, 2.4, -4.3); g.add(a);
    box(g, 2.6, 2.4, .1, x0 + sx, 1.2, -4.42, flat(sx ? '#2a3a6a' : '#1a2a4a')); }
  for (const sx of [-5.6, -2, 2, 5.6]) { cyl(g, .26, .3, 3.7, x0 + sx, 1.85, -4.0, flat('#efe7d6')); box(g, .7, .2, .7, x0 + sx, 3.75, -4.0, flat('#d9a441')); }
  box(g, 16, .5, .5, x0, 5.2, -4.2, painted(frizTex({ rep: [6, 1] })));
  // the throne: a low platform with a divan and cushions
  box(g, 3.2, .3, 1.6, x0, .15, -3.2, flat('#7a4a2a')); box(g, 2.8, .3, 1.2, x0, .45, -3.3, flat('#2f6a4a')); box(g, 2.8, .7, .25, x0, .8, -3.85, flat('#2a5a3e'));
  for (const sx of [-1, 1]) ball(g, .3, x0 + sx * 1.1, .75, -3.6, flat('#d9a441'), [1, .7, .6]);
  dyn.palLamps = [];
  for (const [lx, lz] of [[-3, -1.2], [3, -1.2], [-3, 1.6], [3, 1.6]]) { const k = kandil({ chain: .6, s: 2.2, light: 3, range: 6, decay: 1.4, halo: .5 }); k.position.set(x0 + lx, 3.6, lz); g.add(k); dyn.palLamps.push(k); }
  // coffins for 1595 (hidden unless needed)
  dyn.coffins = new THREE.Group(); g.add(dyn.coffins);
  for (let i = 0; i < 19; i++) { const s = .55 + (i % 4) * .12; const c = box(dyn.coffins, .5 * s, .3 * s, 1.5 * s, x0 - 4 + (i % 7) * 1.3, .15 * s, -2 + Math.floor(i / 7) * 1.7, flat('#3a5a3a')); box(dyn.coffins, .52 * s, .06 * s, 1.52 * s, c.position.x, .32 * s, c.position.z, flat('#6a8a5a')); }
  dyn.scroll = new THREE.Group(); g.add(dyn.scroll);
  box(dyn.scroll, 1.3, .02, 1.7, 0, 0, 0, new THREE.MeshLambertMaterial({ map: lawTex() })); for (const z of [-.85, .85]) cyl(dyn.scroll, .06, .06, 1.4, 0, .02, z, flat('#c99a5a'), [0, 0, Math.PI / 2], 10);
  const L = rigOf(scene, 'palace');
  dyn.palHemi = new THREE.HemisphereLight('#ffe6c8', '#6a3a3a', 1.2); L.add(dyn.palHemi);
  dyn.palKey = spot(L, '#ffe0b8', 22, [x0 + 3, 5.5, 5], [x0, .5, -1.5], .8);
  dyn.palMoon = spot(L, '#8aa0ff', 0, [x0 - 6, 5, 2], [x0, 0, -2], .9);
  sets.palace = { g }; shadows(g);
}
function lawTex() { const [c, g] = cvs(512, 680); g.fillStyle = '#f1e2bd'; g.fillRect(0, 0, 512, 680); g.fillStyle = '#5a3a2a';
  for (let i = 0; i < 12; i++) { g.fillRect(60, 120 + i * 40, 392 - (i % 3) * 50, 8); } g.fillStyle = '#c8283a'; g.beginPath(); g.arc(256, 600, 34, 0, 6.29); g.fill();
  g.strokeStyle = '#d9a441'; g.lineWidth = 6; g.beginPath(); g.ellipse(256, 66, 120, 34, 0, 0, 6.29); g.stroke(); return ctex(c); }
function buildKafes(scene) {
  const x0 = X.kafes, g = new THREE.Group(); scene.add(g);
  floor(g, 8, 8, x0, 0, painted(carpetTex({ base: '#5a2a3a', band: '#a8843a', rep: [2, 2] })));
  tiledWall(g, x0, 8, 4, -2.4, 'karanfil', '#e8e4ee');
  for (const sx of [-1, 1]) plane(g, 6, 4, x0 + sx * 2.8, 2, .6, new THREE.MeshLambertMaterial({ map: ciniTex({ kind: 'rumi', ground: '#e0dce8', rep: [4, 3] }) }), -sx * Math.PI / 2).userData.noShadow = true;
  // a lattice window high on the back wall (the only daylight) and a locked door on the right wall
  const lat = plane(g, 1.4, 1.0, x0 - 1.2, 2.6, -2.38, new THREE.MeshLambertMaterial({ map: latticeTex(), transparent: true, alphaTest: .5, side: THREE.DoubleSide })); lat.castShadow = true;
  plane(g, 1.4, 1.0, x0 - 1.2, 2.6, -2.5, new THREE.MeshBasicMaterial({ color: HDR(1.6, 1.6, 1.8) }));
  dyn.kDoor = box(g, .08, 2.1, 1.0, x0 + 2.75, 1.05, -.6, flat('#6a3a24')); box(g, .1, .1, .1, x0 + 2.7, 1.05, -.25, flat('#d9a441'));
  box(g, 2.2, .3, .9, x0 - .4, .15, -1.8, flat('#7a4a5a')); box(g, 2.2, .5, .2, x0 - .4, .55, -2.2, flat('#6a3a4a'));
  const k = kandil({ chain: .5, s: 1.8, light: 1.6, range: 4, halo: .4 }); k.position.set(x0 + .8, 3.2, -.6); g.add(k); dyn.kLamp = k;
  const L = rigOf(scene, 'kafes');
  L.add(new THREE.HemisphereLight('#b8b0e0', '#4a3a4a', 1.3));
  spot(L, '#dce6ff', 30, [x0 - 1.6, 4.0, -5.5], [x0 - .2, 0, .6], .5);
  sets.kafes = { g }; shadows(g);
}
function house(g, x, z, s = 1, wall = '#efe2c8', roof = '#b8503a', ry = 0) {
  const h = new THREE.Group(); h.position.set(x, 0, z); h.rotation.y = ry; h.scale.setScalar(s); g.add(h);
  box(h, 2, 1.6, 1.6, 0, .8, 0, flat(wall));
  const r = new THREE.Mesh(new THREE.CylinderGeometry(.01, 1.3, 1, 4, 1), flat(roof)); r.position.y = 2.1; r.rotation.y = Math.PI / 4; r.scale.set(1.15, 1, .95); h.add(r);
  box(h, .5, .9, .05, .3, .45, .81, flat('#6a4a2a')); box(h, .4, .35, .05, -.5, 1.0, .81, flat('#4a6a8a'));
  return h;
}
function tree(g, x, z, s = 1, col = '#5aaa4a') { cyl(g, .1 * s, .14 * s, 1.2 * s, x, .6 * s, z, flat('#7a4a2a'), [0, 0, 0], 8); ball(g, .7 * s, x, 1.6 * s, z, flat(col), [1, 1.1, 1]); }
function buildVillage(scene) {
  const x0 = X.village, g = new THREE.Group(); scene.add(g);
  floor(g, 60, 40, x0, -8, painted(groundTex('#8ab85a', 21, [18, 12])));
  floor(g, 3, 30, x0, -6, flat('#c8a878'), .01);
  backdrop(g, 120, 40, x0, 14, -28, skyTex({ top: '#5aa0e8', bot: '#d8ecff', clouds: 6, seed: 7, hills: '#6a9a5a' }));
  for (const [x, z, s, ry] of [[-4.5, -4, 1, .3], [4.2, -5, 1.1, -.4], [-7, -9, .9, .2], [7.5, -10, 1, -.2], [-2, -12, .9, 0]]) house(g, x0 + x, z, s, '#efe2c8', '#b8503a', ry);
  // a small church with a dome and a cross
  { const ch = new THREE.Group(); ch.position.set(x0 + 1.5, 0, -11); g.add(ch); box(ch, 2.4, 2.2, 2.4, 0, 1.1, 0, flat('#f4ecd8')); ball(ch, .9, 0, 2.3, 0, flat('#4a7ab0'), [1, .9, 1]); box(ch, .08, .7, .08, 0, 3.5, 0, flat('#d9a441')); box(ch, .4, .08, .08, 0, 3.6, 0, flat('#d9a441')); }
  for (const [x, z] of [[-8, -3], [9, -4], [-10, -7], [11, -8], [-3, -16], [5, -15]]) tree(g, x0 + x, z, 1.2);
  const L = rigOf(scene, 'village');
  L.add(new THREE.HemisphereLight('#f4f8ff', '#6a8a5a', 1.5));
  spot(L, '#fff4d8', 30, [x0 + 6, 9, 7], [x0, 0, -3], .9);
  sets.village = { g }; shadows(g);
}
function buildHouse(scene) {
  const x0 = X.house, g = new THREE.Group(); scene.add(g);
  floor(g, 8, 8, x0, 0, painted(woodTex({ base: '#8a5a3a', plank: 64, rep: [4, 4] })));
  const wm = painted(wallTex({ base: '#d8c8a8', frame: '#5a4030', glass: '#2a3a6a', night: true, cols: 2, rep: [2, 1] }));
  plane(g, 8, 3.6, x0, 1.8, -2.4, wm).userData.noShadow = true;
  for (const sx of [-1, 1]) plane(g, 6, 3.6, x0 + sx * 3, 1.8, .6, flat('#cdb894'), -sx * Math.PI / 2).userData.noShadow = true;
  box(g, 1.1, 1.0, .1, x0 + 1.6, 2.0, -2.35, flat('#5a4030')); plane(g, .9, .8, x0 + 1.6, 2.0, -2.29, new THREE.MeshBasicMaterial({ map: skyTex({ top: '#0a1a4a', bot: '#2a3a7a', clouds: 0, stars: 80, moon: true, seed: 3 }) }));
  box(g, 2.6, .25, 1.2, x0 - .8, .12, -1.6, flat('#a8603a')); box(g, 2.4, .12, 1.0, x0 - .8, .3, -1.6, flat('#e8dcc0')); ball(g, .3, x0 - 1.8, .45, -1.7, flat('#f4ecd8'), [1, .5, .7]);
  // the dream: a moon and a tree that grows
  dyn.dMoon = ball(g, .35, x0, 2.6, -1.6, new THREE.MeshBasicMaterial({ color: HDR(2.4, 2.3, 1.8) })); dyn.dMoon.layers.set(1);
  dyn.dTree = new THREE.Group(); g.add(dyn.dTree);
  cyl(dyn.dTree, .12, .2, 2.4, 0, 1.2, 0, flat('#8a5a3a'), [0, 0, 0], 10);
  for (const [x, y, z, r] of [[0, 2.8, 0, 1.2], [-1, 2.4, .2, .9], [1, 2.4, -.2, .9], [0, 3.6, 0, .8], [-1.6, 2.0, 0, .6], [1.6, 2.0, 0, .6]]) ball(dyn.dTree, r, x, y, z, flat('#4aa04a'), [1, .8, 1]);
  const c = kandil({ chain: .2, s: 1.4, light: 2.2, range: 5, halo: .45 }); c.position.set(x0 + 1.2, 1.4, -1.2); g.add(c); box(g, .4, .9, .4, x0 + 1.2, .45, -1.2, flat('#6a4a2a'));
  const L = rigOf(scene, 'house');
  L.add(new THREE.HemisphereLight('#8a90d0', '#2a2030', .9));
  spot(L, '#9ab0ff', 18, [x0 + 2.5, 4, 3], [x0 - .5, 0, -1.5], .7);
  sets.house = { g }; shadows(g);
}
function tent(g, x, z, s = 1, col = '#e8dcc0', stripe = '#b8323a') {
  const t = new THREE.Group(); t.position.set(x, 0, z); t.scale.setScalar(s); g.add(t);
  cyl(t, 1.6, 1.6, 1.4, 0, .7, 0, flat(col), [0, 0, 0], 24); cone(t, 1.75, 1.3, 0, 2.05, 0, flat(stripe), 24); box(t, .7, 1.2, .05, 0, .6, 1.6, flat('#4a2a2a'));
  cyl(t, .03, .03, .9, 0, 3.1, 0, flat('#7a4a2a'), [0, 0, 0], 6); const f = box(t, .5, .3, .02, .26, 3.4, 0, flat('#c8283a')); return t;
}
function buildCamp(scene) {
  const x0 = X.camp, g = new THREE.Group(); scene.add(g);
  dyn.campGround = floor(g, 70, 50, x0, -10, painted(groundTex('#a89a5a', 31, [18, 14])));
  dyn.campSky = backdrop(g, 140, 46, x0, 16, -32, skyTex({ top: '#e8806a', bot: '#fcd8a0', clouds: 5, sun: [700, 380], seed: 11, hills: '#8a6a5a' }));
  dyn.campSkyN = backdrop(g, 140, 46, x0, 16, -31.9, skyTex({ top: '#0a1440', bot: '#3a3a7a', clouds: 0, stars: 120, moon: true, seed: 12, hills: '#2a2a4a' }));
  dyn.campSkyV = backdrop(g, 140, 46, x0, 16, -31.8, skyTex({ top: '#e8806a', bot: '#fcd8a0', clouds: 4, sun: [200, 380], seed: 13, hills: '#8a6a5a', city: '#9a7a7a' }));
  dyn.bigTent = tent(g, x0, -3.2, 1.6, '#f4ecd8', '#2f6a4a');
  for (const [x, z, s] of [[-6, -7, 1], [6, -8, 1.1], [-10, -12, .9], [10, -13, 1], [-3, -15, .8], [4, -17, .9], [-14, -18, .9], [14, -18, .9]]) tent(g, x0 + x, z, s);
  // campfire
  for (let i = 0; i < 6; i++) cyl(g, .05, .05, .8, x0 + 2.2, .08, 1.2, flat('#5a3a24'), [Math.PI / 2, i * .52, 0], 6);
  dyn.fire = lampM(g, new THREE.ConeGeometry(.25, .6, 10), x0 + 2.2, .35, 1.2, HDR(3.6, 1.8, .4)); dyn.fire.layers.set(1);
  dyn.fireL = new THREE.PointLight('#ff9040', 4, 8, 1.3); dyn.fireL.position.set(x0 + 2.2, .8, 1.2); g.add(dyn.fireL);
  dyn.flags = []; for (const sx of [-2.6, 2.6]) { cyl(g, .04, .04, 4, x0 + sx, 2, -1.5, flat('#7a4a2a'), [0, 0, 0], 6); dyn.flags.push(box(g, 1.1, .7, .02, x0 + sx + .56, 3.6, -1.5, flat('#c8283a'))); }
  // tunnels for 1683 (a dark mouth in the ground and a dirt heap)
  dyn.tunnel = new THREE.Group(); g.add(dyn.tunnel); ball(dyn.tunnel, 1.1, x0 - 3, 0, -1, flat('#8a6a4a'), [1, .5, 1]); cyl(dyn.tunnel, .6, .6, .05, x0 - 1.6, .02, -.2, flat('#1a1210'));
  // a writing desk for letters
  dyn.desk = new THREE.Group(); g.add(dyn.desk); box(dyn.desk, 1.4, .5, .7, x0 - 1.2, .25, -.4, flat('#7a4a2a')); box(dyn.desk, .5, .02, .35, x0 - 1.2, .51, -.4, flat('#f1e2bd'));
  dyn.bigCannon = new THREE.Group(); g.add(dyn.bigCannon); cannonMesh(dyn.bigCannon, 1); dyn.bigCannon.position.set(x0 + 3.6, 0, -3.4); dyn.bigCannon.rotation.y = -.4; dyn.bigCannon.scale.setScalar(.45);
  const L = rigOf(scene, 'camp');
  dyn.campHemi = new THREE.HemisphereLight('#ffd8b8', '#6a4a3a', 1.3); L.add(dyn.campHemi);
  dyn.campKey = spot(L, '#ffd0a0', 26, [x0 + 8, 6, 4], [x0, 0, -2], .9);
  sets.camp = { g }; shadows(g);
}
function cannonMesh(g, s = 1) {
  const br = new THREE.MeshLambertMaterial({ color: '#c8943a', emissive: '#3a2208' });
  const b = cyl(g, .55 * s, .7 * s, 8 * s, 0, 1.1 * s, 0, br, [0, 0, Math.PI / 2], 24); cyl(g, .62 * s, .62 * s, .3 * s, 4 * s, 1.1 * s, 0, br, [0, 0, Math.PI / 2], 24);
  cyl(g, .42 * s, .42 * s, .32 * s, 4.02 * s, 1.1 * s, 0, flat('#1a1210'), [0, 0, Math.PI / 2], 20);
  box(g, 7 * s, .5 * s, 1.6 * s, -.4 * s, .3 * s, 0, flat('#7a4a2a')); for (const sx of [-2.5, 2]) for (const sz of [-.8, .8]) cyl(g, .45 * s, .45 * s, .2 * s, sx * s, .45 * s, sz * s, flat('#5a3a24'), [Math.PI / 2, 0, 0], 16);
  return b;
}
function wallRun(g, x, z, len, h, thick, mat, towers = 4, crest = true) {
  box(g, len, h, thick, x, h / 2, z, mat);
  if (crest) for (let i = 0; i < len / .7; i++) box(g, .4, .4, thick, x - len / 2 + .35 + i * .7, h + .2, z, mat);
  for (let i = 0; i < towers; i++) { const tx = x - len / 2 + (i + .5) * len / towers; box(g, 2.2, h + 1.6, thick + 1.4, tx, (h + 1.6) / 2, z, mat); for (let k = 0; k < 3; k++) box(g, .45, .45, thick + 1.4, tx - .8 + k * .8, h + 1.85, z, mat); }
}
function buildWalls(scene) {
  const x0 = X.walls, g = new THREE.Group(); scene.add(g);
  floor(g, 90, 60, x0, 0, painted(groundTex('#9aa85a', 41, [20, 14])));
  backdrop(g, 160, 50, x0, 18, -40, skyTex({ top: '#4a90e0', bot: '#dceeff', clouds: 7, seed: 17 }));
  const st = painted(stoneTex({ base: '#d8c8a8', seam: '#a89878', bw: 128, bh: 64, rep: [12, 3] })), st2 = painted(stoneTex({ base: '#c8b898', seam: '#988868', bw: 128, bh: 64, rep: [12, 3] }));
  dyn.wallOuter = new THREE.Group(); g.add(dyn.wallOuter); wallRun(dyn.wallOuter, x0, -8, 60, 4, 1.2, st, 6);
  wallRun(g, x0, -13, 60, 6.5, 1.6, st2, 6);
  box(g, 60, .6, 3, x0, -.25, -5, flat('#4a7aa8')).userData.noShadow = true;     // the moat
  // breach pieces (rubble) and the dome of the city behind
  dyn.rubble = new THREE.Group(); g.add(dyn.rubble); const R = rng(5);
  for (let i = 0; i < 26; i++) box(dyn.rubble, .4 + R() * .6, .3 + R() * .4, .4 + R() * .6, x0 - 2 + R() * 4, .2 + R() * .3, -6.5 + R() * 2, st, [R(), R(), R()]);
  ball(g, 4, x0 + 6, 6, -26, flat('#b8a890'), [1, .7, 1]); box(g, 8, 6, 8, x0 + 6, 3, -26, flat('#c8b898'));
  for (const sx of [1.5, 10.5]) { cyl(g, .3, .4, 9, x0 + sx, 4.5, -26, flat('#e8dcc8'), [0, 0, 0], 12); cone(g, .5, 1.6, x0 + sx, 9.8, -26, flat('#6a7a8a'), 12); }
  dyn.cannon = new THREE.Group(); g.add(dyn.cannon); cannonMesh(dyn.cannon, .7); dyn.cannon.position.set(x0 - 3, 0, 4); dyn.cannon.rotation.y = Math.PI / 2 + .25;
  dyn.flash = lampM(g, new THREE.SphereGeometry(.8, 12, 8), x0, 1, 0, HDR(4, 3, 1.4)); dyn.flash.visible = false;
  dyn.oxen = new THREE.Group(); g.add(dyn.oxen);
  for (let i = 0; i < 6; i++) { const o = new THREE.Group(); o.position.set(x0 - 8 + (i % 2) * 1.2, 0, 4 - Math.floor(i / 2) * 1.8); dyn.oxen.add(o); box(o, .6, .6, 1.3, 0, .8, 0, flat('#8a5a3a')); box(o, .4, .4, .4, 0, .9, -.8, flat('#7a4a2a')); for (const sx of [-.2, .2]) for (const sz of [-.4, .4]) box(o, .12, .5, .12, sx, .25, sz, flat('#5a3a24')); }
  const L = rigOf(scene, 'walls');
  dyn.wHemi = new THREE.HemisphereLight('#f4f8ff', '#7a8a5a', 1.4); L.add(dyn.wHemi);
  dyn.wKey = spot(L, '#fff0d8', 30, [x0 + 12, 14, 14], [x0, 0, -6], .8, 4096);
  sets.walls = { g }; shadows(g);
}
function shipMesh(g, s = 1, sail = '#f4ecd8', hull = '#8a5a3a') {
  const h = new THREE.Group(); h.scale.setScalar(s); g.add(h);
  const shp = new THREE.Shape(); shp.moveTo(-2.2, .6); shp.lineTo(2.4, .6); shp.lineTo(1.8, -.4); shp.lineTo(-1.8, -.4); shp.closePath();
  const hg = new THREE.ExtrudeGeometry(shp, { depth: 1.1, bevelEnabled: false }); hg.translate(0, 0, -.55); h.add(new THREE.Mesh(hg, flat(hull)));
  for (let i = 0; i < 6; i++) cyl(h, .03, .03, 1.6, -1.6 + i * .65, .2, .6, flat('#6a4a2a'), [Math.PI / 2.6, 0, 0], 5);
  cyl(h, .06, .06, 3.2, 0, 2.2, 0, flat('#6a4a2a'), [0, 0, 0], 8);
  const sl = new THREE.Mesh(new THREE.PlaneGeometry(1.8, 1.6), flat(sail)); sl.position.set(.1, 2.5, .05); sl.material.side = THREE.DoubleSide; h.add(sl);
  box(h, .6, .35, .02, 0, 3.9, 0, flat('#c8283a'));
  return h;
}
function buildHarbor(scene) {
  const x0 = X.harbor, g = new THREE.Group(); scene.add(g);
  dyn.water = floor(g, 120, 80, x0, -20, new THREE.MeshLambertMaterial({ map: waterTex() }), .02);
  dyn.hbSky = backdrop(g, 180, 60, x0, 20, -50, skyTex({ top: '#f0a070', bot: '#ffe8c0', clouds: 5, sun: [512, 420], seed: 21, city: '#8a6a7a' }));
  dyn.hbSkyG = backdrop(g, 180, 60, x0, 20, -49.9, skyTex({ top: '#8a96a8', bot: '#d8dce4', clouds: 9, seed: 22, city: '#6a7080' }));
  // the hill (Galata) with the greased log road and the city wall on the near bank
  const hill = ball(g, 1, x0 + 8, -2, -6, painted(groundTex('#8aa85a', 43, [6, 6])), [10, 5, 7]);
  dyn.logs = new THREE.Group(); g.add(dyn.logs);
  for (let i = 0; i < 26; i++) cyl(dyn.logs, .12, .12, 2.2, x0 + 1 + i * .55, 0, -3 + Math.sin(i / 25 * Math.PI) * 0, flat('#9a6a3a'), [Math.PI / 2, 0, 0], 8);
  dyn.ships = []; for (let i = 0; i < 4; i++) { const s = shipMesh(g, .9); dyn.ships.push(s); }
  dyn.warship = new THREE.Group(); g.add(dyn.warship);
  { box(dyn.warship, 14, 1.6, 2.4, 0, .8, 0, flat('#6a707a')); box(dyn.warship, 4, 1.4, 1.8, -1, 2.2, 0, flat('#8a909a')); cyl(dyn.warship, .4, .4, 2.4, .5, 3.6, 0, flat('#4a4e58'), [0, 0, 0], 12); cyl(dyn.warship, .4, .4, 2.4, -2, 3.6, 0, flat('#4a4e58'), [0, 0, 0], 12);
    for (const sx of [-5, 4.5]) { box(dyn.warship, 1.6, .8, 1.4, sx, 1.9, 0, flat('#5a606a')); cyl(dyn.warship, .12, .12, 2.4, sx + 1.2, 2, 0, flat('#4a4e58'), [0, 0, Math.PI / 2], 8); }
    box(dyn.warship, 1.2, .3, 2.6, 7.2, .4, 0, flat('#6a707a')); }
  dyn.warship.position.set(x0 + 2, 0, -14);
  dyn.boat = new THREE.Group(); g.add(dyn.boat); box(dyn.boat, 2.4, .5, 1.1, 0, .25, 0, flat('#f4f4f0')); dyn.boat.position.set(x0 - 1, 0, -2);
  const st = painted(stoneTex({ base: '#d8c8a8', seam: '#a89878', bw: 128, bh: 64, rep: [6, 2] }));
  dyn.hbWall = new THREE.Group(); g.add(dyn.hbWall); wallRun(dyn.hbWall, x0 - 9, 2.5, 12, 2.4, 1.0, st, 2);
  dyn.chain = new THREE.Group(); g.add(dyn.chain); for (let i = 0; i < 40; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(.18, .05, 6, 12), flat('#4a4a52')); r.position.set(x0 - 18 + i * .45, .2, -9); r.rotation.y = i % 2 ? Math.PI / 2 : 0; dyn.chain.add(r); }
  const L = rigOf(scene, 'harbor');
  dyn.hbHemi = new THREE.HemisphereLight('#ffe4c8', '#5a6a8a', 1.3); L.add(dyn.hbHemi);
  dyn.hbKey = spot(L, '#ffd0a0', 26, [x0 + 14, 12, 10], [x0, 0, -4], .9, 4096);
  sets.harbor = { g }; shadows(g);
}
function buildDome(scene) {
  const x0 = X.dome, g = new THREE.Group(); scene.add(g);
  floor(g, 30, 30, x0, 0, painted(carpetTex({ base: '#b8323a', band: '#d9a441', rep: [5, 5] })));
  const dm = new THREE.Mesh(new THREE.SphereGeometry(10, 48, 24, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshBasicMaterial({ map: domeTex({ w: 2048, h: 768 }), side: THREE.BackSide, color: HDR(.95, .92, .9) }));
  dm.position.set(x0, 8, 0); dm.userData.noShadow = true; g.add(dm);
  const wall = new THREE.Mesh(new THREE.CylinderGeometry(10, 10, 8, 48, 1, true), new THREE.MeshLambertMaterial({ map: ciniTex({ kind: 'lale', ground: '#f4eee0', rep: [16, 4] }), side: THREE.BackSide })); wall.position.set(x0, 4, 0); wall.userData.noShadow = true; g.add(wall);
  for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2; cyl(g, .45, .5, 8, x0 + Math.cos(a) * 8, 4, Math.sin(a) * 8, flat('#8a8a9a'), [0, 0, 0], 16); }
  dyn.domeLamps = []; for (let i = 0; i < 10; i++) { const a = i / 10 * Math.PI * 2; const k = kandil({ chain: 1.2, s: 2.2, light: 1.2, range: 5, halo: .4 }); k.position.set(x0 + Math.cos(a) * 4.5, 4.4, Math.sin(a) * 4.5); g.add(k); dyn.domeLamps.push(k); }
  { const ring = new THREE.Mesh(new THREE.TorusGeometry(4.5, .05, 6, 64), flat('#3a2a24')); ring.rotation.x = Math.PI / 2; ring.position.set(x0, 5.6, 0); g.add(ring); }
  box(g, 2.2, 3.4, .3, x0, 1.7, -9.5, flat('#d9a441')); box(g, 1.6, 2.8, .32, x0, 1.5, -9.48, flat('#2a5a6a'));
  const L = rigOf(scene, 'dome');
  L.add(new THREE.HemisphereLight('#fff0d8', '#6a3a3a', 1.4));
  spot(L, '#fff4dc', 30, [x0 + 5, 14, 3], [x0, 0, 0], .6);
  sets.dome = { g }; shadows(g);
}
function buildGarden(scene) {
  const x0 = X.garden, g = new THREE.Group(); scene.add(g);
  floor(g, 50, 40, x0, -6, painted(groundTex('#4a7a3a', 51, [16, 12])));
  backdrop(g, 120, 40, x0, 14, -30, skyTex({ top: '#0a1440', bot: '#3a3a8a', clouds: 0, stars: 160, moon: true, seed: 31, hills: '#1a2a3a' }));
  // a pavilion (köşk)
  { const k = new THREE.Group(); k.position.set(x0, 0, -7); g.add(k); box(k, 5, .4, 4, 0, .2, 0, flat('#f4ecd8')); for (const sx of [-2.2, 2.2]) for (const sz of [-1.7, 1.7]) cyl(k, .15, .15, 2.6, sx, 1.7, sz, flat('#f4ecd8'), [0, 0, 0], 10);
    const r = new THREE.Mesh(new THREE.ConeGeometry(3.8, 1.6, 4), flat('#3a6a8a')); r.position.y = 3.8; r.rotation.y = Math.PI / 4; k.add(r); box(k, 5.2, .3, 4.2, 0, 3.0, 0, flat('#d9a441')); }
  // tulip beds (instanced)
  const R = rng(9), stem = new THREE.CylinderGeometry(.015, .015, .45, 4), cup = new THREE.SphereGeometry(.07, 8, 6);
  const n = 700, si = new THREE.InstancedMesh(stem, flat('#3a8a3a'), n), ci = new THREE.InstancedMesh(cup, new THREE.MeshLambertMaterial({ color: '#ffffff' }), n), m4 = new THREE.Matrix4();
  const cols = ['#e8384a', '#f0c040', '#e86aa0', '#f4f0f0', '#c8283a', '#9a4ac8'];
  for (let i = 0; i < n; i++) { const x = x0 + (R() - .5) * 16, z = -1 - R() * 5 + (i % 2 ? 4.5 : 0); if (Math.abs(x - x0) < 1.2) continue; m4.makeTranslation(x, .22, z); si.setMatrixAt(i, m4); m4.makeScale(1, 1.4, 1).setPosition(x, .48, z); ci.setMatrixAt(i, m4); ci.setColorAt(i, new THREE.Color(cols[i % cols.length])); }
  g.add(si); g.add(ci);
  // turtles with candles on their backs
  dyn.turtles = []; for (let i = 0; i < 7; i++) { const t = new THREE.Group(); g.add(t); ball(t, .3, 0, .08, 0, flat('#5a8a3a'), [1, .45, 1.2]); ball(t, .09, 0, .1, .38, flat('#8ab05a'));
    cyl(t, .04, .04, .18, 0, .3, 0, flat('#f4ecd8'), [0, 0, 0], 8); const f = lampM(t, new THREE.SphereGeometry(.035, 8, 6), 0, .43, 0, HDR(4, 2.6, 1)); const pl = new THREE.PointLight('#ffb060', .8, 2.2, 1.5); pl.position.y = .5; t.add(pl); dyn.turtles.push(t); }
  dyn.lanterns = []; for (let i = 0; i < 8; i++) { const k = kandil({ chain: .3, s: 2, light: 1.6, range: 5, halo: .5 }); k.position.set(x0 - 7 + i * 2, 2.6 + (i % 2) * .3, -4.2); g.add(k); dyn.lanterns.push(k); }
  const L = rigOf(scene, 'garden');
  L.add(new THREE.HemisphereLight('#8a90e0', '#2a3a2a', .9));
  spot(L, '#aab8ff', 14, [x0 - 6, 8, 6], [x0, 0, -3], .9);
  sets.garden = { g }; shadows(g);
}
function buildField(scene) {
  const x0 = X.field, g = new THREE.Group(); scene.add(g);
  dyn.fGreen = painted(groundTex('#7aa84a', 61, [20, 14])); dyn.fMud = painted(groundTex('#7a5a3a', 62, [20, 14])); dyn.fSand = painted(groundTex('#c8b07a', 63, [20, 14]));
  dyn.fGround = floor(g, 90, 60, x0, -10, dyn.fGreen);
  dyn.fSkyRain = backdrop(g, 160, 50, x0, 18, -40, skyTex({ top: '#5a6070', bot: '#a8acb8', clouds: 12, seed: 71, hills: '#4a5a4a' }));
  dyn.fSkyEve = backdrop(g, 160, 50, x0, 18, -39.9, skyTex({ top: '#e88a5a', bot: '#ffe0a0', clouds: 4, sun: [300, 420], seed: 72, hills: '#6a7a5a', city: '#a08878' }));
  dyn.fSkyDay = backdrop(g, 160, 50, x0, 18, -39.8, skyTex({ top: '#6aa8e8', bot: '#e0f0ff', clouds: 6, seed: 73, hills: '#8a9a6a' }));
  // the hill (Kahlenberg) for the hussars
  dyn.fHill = ball(g, 1, x0 - 6, -3, -14, painted(groundTex('#6a9a3a', 64, [6, 6])), [16, 7, 9]);
  // stuck cannons in the mud
  dyn.mudCannons = new THREE.Group(); g.add(dyn.mudCannons); for (const [x, z, r] of [[-1.5, -1, .3], [2.5, -3, -.2]]) { const c = new THREE.Group(); c.position.set(x0 + x, -.3, z); c.rotation.set(0, r, .12); cannonMesh(c, .4); dyn.mudCannons.add(c); }
  // trenches (1915): two sandbag lines and a dugout
  dyn.trench = new THREE.Group(); g.add(dyn.trench); const R = rng(4);
  for (const z of [-1.2, 1.6]) for (let i = 0; i < 40; i++) ball(dyn.trench, .3, x0 - 10 + i * .5 + R() * .1, .35 + (i % 2) * .15, z, flat('#c8b088'), [1, .5, .7]);
  for (const sx of [-6, 0, 6]) { box(dyn.trench, .1, 1.4, .1, x0 + sx, .7, -1.2, flat('#6a4a2a')); }
  for (let i = 0; i < 12; i++) box(dyn.trench, .3, 1.3, .03, x0 - 10 + i * 1.7, .65, -6 - R() * 3, flat('#5a4a3a'), [0, R(), .3 * (R() - .5)]);
  const L = rigOf(scene, 'field');
  dyn.fHemi = new THREE.HemisphereLight('#f4f8ff', '#7a8a5a', 1.4); L.add(dyn.fHemi);
  dyn.fKey = spot(L, '#fff0d8', 30, [x0 + 12, 14, 14], [x0, 0, -4], .8, 4096);
  sets.field = { g }; shadows(g);
}
function buildBarracks(scene) {
  const x0 = X.barracks, g = new THREE.Group(); scene.add(g);
  floor(g, 60, 40, x0, -6, painted(stoneTex({ base: '#d8ccb0', seam: '#b0a080', bw: 96, bh: 96, rep: [20, 14] })));
  backdrop(g, 140, 46, x0, 16, -32, skyTex({ top: '#5a9ae0', bot: '#e0eeff', clouds: 6, seed: 81 }));
  const wm = painted(wallTex({ base: '#e8dcc0', frame: '#5a4030', glass: '#4a5a7a', cols: 6, rep: [3, 1] }));
  dyn.bFacade = new THREE.Group(); g.add(dyn.bFacade);
  box(dyn.bFacade, 26, 6, 1.5, x0, 3, -9, wm); box(dyn.bFacade, 26.4, .5, 1.9, x0, 6.2, -9, flat('#b8503a'));
  for (let i = 0; i < 7; i++) { const a = voussoirArch({ span: 2.2, rise: 1.1, thick: .25, depth: .4, n: 11 }); a.position.set(x0 - 10.5 + i * 3.5, 1.8, -8.2); dyn.bFacade.add(a); box(dyn.bFacade, 2.2, 1.8, .1, x0 - 10.5 + i * 3.5, .9, -8.25, flat('#3a2a24')); }
  dyn.pots = []; for (let i = 0; i < 4; i++) { const p = new THREE.Group(); p.position.set(x0 - 3 + i * 2, 0, -2); g.add(p); cyl(p, .45, .32, .6, 0, .3, 0, flat('#5a5a6a'), [0, 0, 0], 16); dyn.pots.push(p); }
  dyn.bCannons = new THREE.Group(); g.add(dyn.bCannons); for (const sx of [-4, 4]) { const c = new THREE.Group(); c.position.set(x0 + sx, 0, 5); c.rotation.y = Math.PI / 2 + (sx > 0 ? .3 : -.3); cannonMesh(c, .3); dyn.bCannons.add(c); }
  dyn.bSmoke = []; for (let i = 0; i < 6; i++) dyn.bSmoke.push(ball(g, 1.2, x0 - 8 + i * 3.2, 3, -8, new THREE.MeshLambertMaterial({ color: '#8a8890', transparent: true, opacity: .0 }), [1.4, 1, 1]));
  const L = rigOf(scene, 'barracks');
  L.add(new THREE.HemisphereLight('#f4f8ff', '#8a7a5a', 1.4));
  spot(L, '#fff0d8', 30, [x0 + 10, 12, 10], [x0, 0, -4], .8, 4096);
  sets.barracks = { g }; shadows(g);
}
function buildStation(scene) {
  const x0 = X.station, g = new THREE.Group(); scene.add(g);
  floor(g, 60, 40, x0, -6, painted(groundTex('#8a8070', 91, [16, 12])));
  box(g, 40, .6, 4, x0, .3, 0, painted(stoneTex({ base: '#c8c0b0', seam: '#a09888', bw: 96, bh: 96, rep: [16, 2] })));
  backdrop(g, 140, 46, x0, 16, -32, skyTex({ top: '#9aa0b8', bot: '#e8e0d8', clouds: 10, seed: 92, city: '#8a8898' }));
  for (const z of [-3.2, -4.6]) box(g, 60, .12, .12, x0, .06, z, flat('#6a6a72'));
  dyn.train = new THREE.Group(); g.add(dyn.train);
  for (let i = 0; i < 4; i++) { const cx = 6 - i * 8.2; box(dyn.train, 7.8, 2.6, 2.6, cx, 1.9, -3.9, flat(i ? '#3a4a6a' : '#2a2a32')); box(dyn.train, 8, .2, 2.8, cx, 3.25, -3.9, flat('#2a2a32'));
    if (i) for (let w = 0; w < 5; w++) box(dyn.train, .9, .7, 2.65, cx - 3 + w * 1.5, 2.3, -3.9, new THREE.MeshBasicMaterial({ color: HDR(1.6, 1.3, .8) }));
    for (const wx of [-2.6, 2.6]) for (const wz of [-1.2, 1.2]) cyl(dyn.train, .45, .45, .2, cx + wx, .55, -3.9 + wz, flat('#1a1a20'), [Math.PI / 2, 0, 0], 16); }
  cyl(dyn.train, 1.1, 1.1, 5, 7.5, 2.2, -3.9, flat('#2a2a32'), [0, 0, Math.PI / 2], 20); cyl(dyn.train, .3, .4, 1.2, 9, 3.8, -3.9, flat('#2a2a32'), [0, 0, 0], 12);
  dyn.train.position.x = x0;
  for (const sx of [-8, 0, 8]) { cyl(g, .06, .06, 3.4, x0 + sx, 2.3, 1.5, flat('#2a2a32'), [0, 0, 0], 8); lampM(g, new THREE.SphereGeometry(.18, 10, 8), x0 + sx, 4.0, 1.5, HDR(3, 2.4, 1.2)); }
  box(g, 1.6, 1.2, .9, x0 + 3, 1.2, 1.2, flat('#7a5a3a')); box(g, .9, .6, .6, x0 + 4.1, .9, 1.3, flat('#6a4a2a'));
  const L = rigOf(scene, 'station');
  L.add(new THREE.HemisphereLight('#dce4f4', '#6a6a72', 1.2));
  spot(L, '#f4ecdc', 24, [x0 + 8, 10, 10], [x0, 0, -2], .8);
  sets.station = { g }; shadows(g);
}
function buildAssembly(scene) {
  const x0 = X.assembly, g = new THREE.Group(); scene.add(g);
  floor(g, 16, 14, x0, 0, painted(woodTex({ base: '#9a6a3a', plank: 64, rep: [6, 6] })));
  plane(g, 16, 5, x0, 2.5, -5, flat('#e8dcc0')).userData.noShadow = true;
  for (const sx of [-1, 1]) plane(g, 14, 5, x0 + sx * 8, 2.5, 2, flat('#e0d4b8'), -sx * Math.PI / 2).userData.noShadow = true;
  box(g, 3, 1.2, 1.2, x0, .6, -3.8, flat('#7a4a2a')); box(g, 1.2, 1.4, .8, x0, .7, -2.9, flat('#6a3a24'));
  { const [c, g2] = cvs(300, 200); g2.fillStyle = '#c8283a'; g2.fillRect(0, 0, 300, 200); g2.fillStyle = '#fff'; g2.beginPath(); g2.arc(120, 100, 52, 0, 6.29); g2.fill(); g2.fillStyle = '#c8283a'; g2.beginPath(); g2.arc(138, 100, 42, 0, 6.29); g2.fill(); g2.fillStyle = '#fff'; g2.beginPath(); for (let i = 0; i < 10; i++) { const a = i / 10 * 6.283 - Math.PI / 2, r = i % 2 ? 10 : 24; g2.lineTo(196 + Math.cos(a) * r, 100 + Math.sin(a) * r); } g2.fill();
    plane(g, 2.4, 1.6, x0, 3.4, -4.95, new THREE.MeshBasicMaterial({ map: ctex(c) })); }
  dyn.desks = []; for (let r = 0; r < 3; r++) for (let i = 0; i < 5; i++) dyn.desks.push(box(g, 1.6, .8, .6, x0 - 4.4 + i * 2.2, .4, -.6 + r * 1.8, flat('#8a5a3a')));
  const L = rigOf(scene, 'assembly');
  L.add(new THREE.HemisphereLight('#fff4e0', '#7a5a3a', 1.4));
  spot(L, '#fff0d8', 26, [x0 + 4, 6, 6], [x0, 0, -1], .8);
  sets.assembly = { g }; shadows(g);
}

// ---------------------------------------------------------------- CAST
export const LOOK = {
  narr: { hat: 'fez', cloth: '#2f8f8a', trim: '#e8b23e', sash: '#c8283a', mustache: '#3a2a24', height: 1.7, buttons: '#e8b23e' },
  osman: { hat: 'sarik', cloth: '#8a5a3a', trim: '#d9a441', sash: '#2f6a4a', beard: '#3a2a24', mustache: '#3a2a24', height: 1.74 },
  edebali: { hat: 'sarik-big', beard: '#f0eae2', beardLen: .8, mustache: '#d8d0c6', body: 'robe', cloth: '#e8e0d0', trim: '#4a8a5a', height: 1.66 },
  sultan: { hat: 'sarik-big', body: 'robe', cloth: '#b8323a', trim: '#e8b23e', sash: '#2f6a4a', beard: '#5a3a24', mustache: '#5a3a24', height: 1.76 },
  mehmed: { hat: 'sarik-big', body: 'robe', cloth: '#d9a441', trim: '#b8323a', sash: '#2a5a8a', beard: '#4a2a1a', beardLen: .5, mustache: '#4a2a1a', height: 1.74 },
  suleiman: { hat: 'sarik-big', body: 'robe', cloth: '#2a6a8a', trim: '#e8b23e', sash: '#c8283a', beard: '#7a6a5a', beardLen: .6, mustache: '#6a5a4a', height: 1.8 },
  bayezid: { hat: 'sarik-big', body: 'robe', cloth: '#6a3a8a', trim: '#e8b23e', sash: '#c8283a', beard: '#2a1a14', mustache: '#2a1a14', height: 1.78 },
  prince: { hat: 'sarik', cloth: '#3a7ab8', trim: '#e8b23e', sash: '#c8283a', mustache: '#4a2a1a', height: 1.72 },
  prince2: { hat: 'sarik', cloth: '#4a9a5a', trim: '#e8b23e', sash: '#c8283a', height: 1.7 },
  prince3: { hat: 'sarik', cloth: '#c8643a', trim: '#e8b23e', sash: '#2a5a8a', mustache: '#3a2a1a', height: 1.68 },
  prince4: { hat: 'sarik', cloth: '#8a5ac8', trim: '#e8b23e', sash: '#2f6a4a', height: 1.66 },
  jan: { hat: 'bork', cloth: '#3a5ab0', trim: '#e8b23e', sash: '#c8283a', mustache: '#3a2a1a', height: 1.74 },
  jan2: { hat: 'bork', cloth: '#b8323a', trim: '#e8b23e', sash: '#2a4a8a', mustache: '#5a3a24', height: 1.72 },
  boy: { hat: 'kulah', hatColor: '#6a4a3a', cloth: '#c89a5a', height: 1.25, headW: 250, headH: 236 },
  boy2: { cloth: '#8a9a5a', hair: '#5a3a24', height: 1.2, headW: 246, headH: 232 },
  mom: { cloth: '#7a4a6a', hair: '#3a2a24', hairStyle: 'long', height: 1.56, apron: true },
  official: { hat: 'sarik', body: 'robe', cloth: '#2f6a4a', trim: '#e8b23e', beard: '#3a2a24', mustache: '#3a2a24', height: 1.74 },
  timur: { hat: 'helmet', hatColor: '#9a9aa8', crest: '#2a2a3a', cloth: '#5a4a3a', beard: '#1a1210', mustache: '#1a1210', height: 1.76 },
  orban: { hat: 'kulah', hatColor: '#4a3a3a', cloth: '#6a5a4a', apron: true, beard: '#8a5a3a', mustache: '#8a5a3a', height: 1.72 },
  guard: { hat: 'helmet', hatColor: '#c8b070', crest: '#7a2a8a', cloth: '#6a3a8a', height: 1.72 },
  constantine: { hat: 'crown', body: 'robe', cloth: '#6a2a7a', trim: '#e8b23e', beard: '#8a7a6a', mustache: '#8a7a6a', height: 1.76 },
  hurrem: { hat: 'diadem', cloth: '#c8283a', trim: '#e8b23e', hair: '#c8643a', hairStyle: 'long', body: 'robe', height: 1.62 },
  exec: { hat: 'kulah', hatColor: '#2a2a32', cloth: '#3a3a44', height: 1.82, mustache: '#1a1210' },
  hussar: { hat: 'helmet', hatColor: '#b8b8c8', crest: '#f4f0e8', cloth: '#c8283a', trim: '#e8b23e', mustache: '#5a3a24', height: 1.76 },
  kara: { hat: 'sarik-big', body: 'robe', cloth: '#2f6a4a', trim: '#e8b23e', beard: '#2a1a14', mustache: '#2a1a14', height: 1.76 },
  patrona: { hat: 'kulah', hatColor: '#7a3a2a', cloth: '#8a6a4a', mustache: '#3a2a1a', height: 1.7 },
  mob: { hat: 'kulah', hatColor: '#3a4a6a', cloth: '#6a7a5a', mustache: '#3a2a1a', height: 1.68 },
  mob2: { cloth: '#9a5a3a', hair: '#2a1a14', mustache: '#2a1a14', height: 1.7 },
  mahmud: { hat: 'fez', cloth: '#1a2a4a', buttons: '#e8b23e', beard: '#1a1210', mustache: '#1a1210', height: 1.76 },
  soldier: { hat: 'cap', hatColor: '#8a8a5a', cloth: '#8a8a5a', mustache: '#3a2a1a', height: 1.72 },
  anzac: { hat: 'cap', hatColor: '#a89a6a', cloth: '#a89a6a', height: 1.74 },
  kemal: { hat: 'kalpak', cloth: '#6a6a6a', buttons: '#e8b23e', height: 1.76 },
  deputy: { hat: 'kalpak', cloth: '#4a3a3a', mustache: '#2a1a14', height: 1.72 },
  deputy2: { hat: 'fez', cloth: '#3a3a4a', beard: '#5a4a3a', mustache: '#5a4a3a', height: 1.7 },
  mehmed6: { hat: 'fez', cloth: '#1a1a22', buttons: '#e8b23e', mustache: '#d8d0c6', height: 1.7 },
  caliph: { hat: 'fez', cloth: '#1a1a22', beard: '#e8e2da', mustache: '#e8e2da', height: 1.72 },
  sailor: { hat: 'cap', hatColor: '#f4f4f0', cloth: '#2a3a6a', height: 1.74 },
};
// 3D cast (several copies of the extras)
const CAST = { ...Object.fromEntries(Object.keys(LOOK).filter(k => k !== 'narr').map(k => [k, k])),
  jan3: 'jan', jan4: 'jan2', jan5: 'jan', boy3: 'boy', boy4: 'boy2', mob3: 'mob', mob4: 'mob2', mob5: 'mob', soldier2: 'soldier', anzac2: 'anzac', hussar2: 'hussar', hussar3: 'hussar', guard2: 'guard', deputy3: 'deputy', deputy4: 'deputy2', exec2: 'exec' };

// ---------------------------------------------------------------- SHOTS
// One entry per "# KIND" note of script_src.txt, in order. Each is a function of s = { t0, t1, L(k) -> [start, end] of
// the k-th spoken line of the shot, at(word, n) -> start of the n-th match from t0 on, text(k) }.
// scene: { set, mode, cam: [pos, look, fov], keys: [[t, pos, look, fov, dur]], stage(t, put, s), say: [[k, who]] }
//   (positions are relative to the set's x)
const LL = { // lon, lat
  sogut: [30.18, 40.02], bursa: [29.06, 40.19], nicomedia: [29.92, 40.77], gallipoli: [26.67, 40.41], istanbul: [28.97, 41.01], edirne: [26.56, 41.68],
  ankara: [32.86, 39.93], camurlu: [23.6, 42.3], mohacs: [18.68, 45.99], vienna: [16.37, 48.21], belgrade: [20.46, 44.79], preveza: [20.75, 38.96],
  baghdad: [44.36, 33.31], algiers: [3.06, 36.75], basra: [47.8, 30.5], eregli: [34.05, 37.51], jerusalem: [35.21, 31.77], cairo: [31.24, 30.04],
  mecca: [39.83, 21.42], athens: [23.73, 37.98], sofia: [23.32, 42.7], bucharest: [26.1, 44.43], moscow: [37.62, 55.75], crimea: [34.1, 44.9],
  budapest: [19.04, 47.5], deir: [40.14, 35.33], aleppo: [37.16, 36.2], berlin: [13.4, 52.52], paris: [2.35, 48.86], london: [-.13, 51.5], damascus: [36.29, 33.51] };
const BEYLIKS = [[33.2, 37.2], [29.9, 39.2], [27.9, 39.6], [33.8, 41.4], [27.8, 38.0], [28.4, 37.1], [30.6, 37.8], [35.6, 39.8], [31.4, 38.9], [36.6, 41.0]];
const BCOL = ['rgba(90,160,220,.55)', 'rgba(120,200,120,.55)', 'rgba(220,120,160,.55)', 'rgba(160,120,220,.55)', 'rgba(220,200,90,.55)'];
const narrPose = e => t => ({ expr: e });
function scroll2(t0) { return { type: 'icon', name: 'scroll', x: .62, y: .45, s: 1.6, t: t0 }; }

function makeShots() {
  const sc = (o) => ({ k: 'scene', ...o }), mp = (o) => ({ k: 'map', ...o }), hs = (o) => ({ k: 'host', ...o }), rl = (key, cap, o = {}) => ({ k: 'real', key, cap, ...o });
  return [
    // 0 palace night 1595
    s => sc({ set: 'palace', mode: 'night', cam: [[0, 1.5, 6.5], [0, 1.1, -3], 46],
      keys: [[s.L(1)[0], [3.6, 1.4, 2.4], [-3, 1.2, -1.2], 40, 0, 'cut'], [s.L(3)[0], [.4, 1.3, -.4], [0, 1.15, -3.3], 34, 0, 'cut']],
      stage(t, put) { const late = t >= s.L(1)[0];
        put('sultan', 0, -3.2, { expr: late ? 'focused' : 'neutral', look: 0, armL: [16, 20], armR: [16, 20] }, { y: .3 });
        if (late && t < s.L(3)[0]) { const k = lin(t, s.L(1)[0], s.L(3)[0]); put('exec', -1.2 + k * 2.6, .6 - k * .2, { expr: 'focused', look: .5, propR: 'rope', armR: [40, -30], armL: [14, 10], bob: Math.abs(Math.sin(t * 6)) * 6 }); put('exec2', -2.2 + k * 2.6, 1.1 - k * .2, { expr: 'focused', look: .5, armL: [14, 10], armR: [14, 10], bob: Math.abs(Math.sin(t * 6 + 1)) * 6 }); } },
      labels: [[s.t0 + .3, s.L(1)[0] - .3, 'Istanbul, 1595']] }),
    // 1 map: the empire over three continents
    s => mp({ v: [30, 37, 56], terr: [{ y: '1600', t: s.L(0)[0] + .3, grow: LL.istanbul, d: 1.8 }],
      labels: [{ p: [12, 50], text: 'EUROPE', t: s.L(1)[0] + 1 }, { p: [45, 46], text: 'ASIA', t: s.L(1)[0] + 1.4 }, { p: [18, 28], text: 'AFRICA', t: s.L(1)[0] + 1.8 }] }),
    // 2 ships over the hill (teaser)
    s => sc({ set: 'harbor', mode: 'dusk', cam: [[6, 4.5, 9], [10, 1.8, -3], 50], stage(t, put) { shipsOnHill(t, s.t0, s.t1, put); } }),
    // 3 boys taken (teaser)
    s => sc({ set: 'village', cam: [[0, 1.6, 6.5], [0, 1.1, -1], 46], stage(t, put) { devshirme(t, put, s, true); } }),
    // 4 kafes (teaser)
    s => sc({ set: 'kafes', cam: [[1.4, 1.5, 4.2], [-.6, 1.0, -1.5], 44], stage(t, put) { put('prince3', -.4, -1.7, { expr: 'worried', look: .3, gazeX: .4, armL: [24, 30], armR: [24, 30] }, { y: -.2 }); } }),
    // 5 host: the flower
    s => hs({ pose: narrPose('smile'), el: [{ type: 'icon', name: 'tulip', x: .62, y: .5, s: 2.4, t: s.t0 + .1, wob: .05 }, { type: 'icons', name: 'heart', n: 5, x: .5, dx: .06, y: .22, s: .5, t: s.at('love'), stagger: .08 }] }),
    // 6 host: the question
    s => hs({ el: [{ type: 'fig', look: 'osman', x: .45, y: .78, h: .3, t: s.t0 + .1, name: 'one tiny tribe', out: s.L(1)[0] - .2 }, { type: 'arrow', p: [.52, .55, .66, .5], t: s.at('ruling') - .2, out: s.L(1)[0] - .2 }, { type: 'icon', name: 'globe', x: .76, y: .48, s: 1.6, t: s.at('half'), out: s.L(1)[0] - .2 },
      { type: 'icon', name: 'train', x: .62, y: .52, s: 1.8, t: s.L(1)[0] + .2, out: s.L(2)[0] - .2 }, { type: 'icon', name: 'question', x: .8, y: .4, s: 1, t: s.at('back'), out: s.L(2)[0] - .2 },
      { type: 'stamp', text: 'c. 1300', x: .64, y: .45, size: 170, col: PAL.red, t: s.at('1300') }] }),
    // 7 map: Anatolia in pieces
    s => mp({ v: [33, 39.5, 20], year: 'c. 1300', labels: [{ p: [33, 42.6], text: 'ANATOLIA', t: s.t0 + .4, out: s.L(1)[0] }],
      rings: BEYLIKS.map((p, i) => ({ p, r: .9, fill: BCOL[i % 5], line: '#fff', t: s.L(1)[0] + .6 + i * .12 })).concat([{ p: LL.sogut, r: .45, t: s.L(2)[0] + .3 }]),
      pins: [{ p: LL.sogut, text: 'Söğüt', t: s.L(3)[0] + .3 }], moves: [[s.L(3)[0], [30.2, 40.1, 7], 1.4]] }),
    // 8 map: the Byzantine border
    s => mp({ v: [29, 40.6, 10], terr: [{ polys: null, y: 'byz1300', t: s.L(1)[0], fill: 'rgba(150,90,210,.45)', line: '#e0c8ff', pulse: true }],
      rings: [{ p: LL.sogut, r: .25, t: s.t0 }], pins: [{ p: LL.sogut, text: 'Osman', t: s.t0 + .2 }],
      labels: [{ p: [27.4, 41.3], text: 'BYZANTINE EMPIRE', t: s.L(1)[0] + .5, size: 40 }] }),
    // 9 the dream
    s => sc({ set: 'house', cam: [[.2, 1.5, 4.6], [-.5, 1.0, -1.5], 46], keys: [[s.L(3)[0], [.4, 2.2, 6.4], [-.6, 2.0, -1.5], 54, 1.2]],
      stage(t, put) { dream(t, put, s); } }),
    // 10 dialogue Osman / Edebali
    s => sc({ set: 'house', cam: [[.6, 1.4, 3.6], [-.4, 1.1, -1.4], 42], say: [[0, 'osman'], [1, 'edebali'], [2, 'osman'], [3, 'edebali']],
      stage(t, put) { const sp = speaker(t, s, [[0, 'osman'], [1, 'edebali'], [2, 'osman'], [3, 'edebali']]);
        put('osman', -1.0, -.4, { expr: t > s.L(2)[0] ? 'grin' : 'surprised', look: .4, gazeX: .5, mouth: sp === 'osman' ? flap(C.env, t, 30) : 0, armR: t > s.L(2)[0] ? [70, -60] : [24, 20], armL: [16, 10], blink: blinkAt(t, 4, [], 30) }, { y: -.05 });
        put('edebali', .6, -1.1, { expr: t > s.L(3)[0] ? 'smug' : 'smile', look: -.4, gazeX: -.5, mouth: sp === 'edebali' ? flap(C.env, t, 30) : 0, armL: [16, 10], armR: [40, -30], blink: blinkAt(t, 5, [], 30) }); } }),
    // 11 host: legend
    s => hs({ pose: narrPose('smug'), el: [{ type: 'stamp', text: 'LEGEND', x: .64, y: .42, size: 180, col: PAL.purple, t: s.at('written'), rot: -.12 }, { type: 'text', text: 'written down ~150 years later', x: .64, y: .62, size: 40, t: s.at('later') },
      { type: 'stamp', text: 'BUT IT WORKED', x: .64, y: .78, size: 80, col: PAL.green, t: s.L(1)[0] }] }),
    // 12 map: raids
    s => mp({ v: [29.6, 40.4, 6.5], year: 'c. 1302', rings: [{ p: LL.sogut, r: .3, t: s.t0 }],
      arrows: [[29.4, 40.6], [29.2, 40.0], [30.0, 40.9], [28.9, 40.3]].map((p, i) => ({ pts: [LL.sogut, p], t: s.t0 + .3 + i * .35, d: .8, w: 6, col: '#ffd070' })),
      pins: [{ p: LL.nicomedia, battle: true, text: 'Bapheus', sub: 'near Nicomedia', t: s.L(1)[0] + .5 }] }),
    // 13 host: Osman -> Osmanlı -> Ottoman
    s => hs({ el: [{ type: 'stamp', text: 'OSMAN', x: .6, y: .3, size: 110, col: PAL.ink, t: s.t0 + .2 }, { type: 'arrow', p: [.6, .38, .6, .45], t: s.at('Osmanl') - .3 },
      { type: 'stamp', text: 'OSMANLI', x: .6, y: .53, size: 110, col: PAL.teal, t: s.at('Osmanl') }, { type: 'arrow', p: [.6, .61, .6, .68], t: s.at('twisted') },
      { type: 'stamp', text: 'OTTOMAN', x: .6, y: .77, size: 130, col: PAL.red, t: s.at('Ottomans') }] }),
    // 14 map: Bursa
    s => mp({ v: [29.4, 40.3, 6], year: '1326', rings: [{ p: LL.sogut, r: .3, t: s.t0 }, { p: [29.4, 40.1], r: .7, t: s.L(0)[0] + 1.2 }],
      pins: [{ p: LL.bursa, text: 'BURSA', sub: 'first capital', t: s.at('Bursa') }], moves: [[s.L(2)[0] + .5, [27.5, 40.6, 9], 2.5]],
      el: [{ type: 'stamp', text: '1354', x: .5, y: .18, size: 120, col: PAL.red, t: s.at('1354') }] }),
    // 15 map: Gallipoli
    s => mp({ v: [26.9, 40.4, 5], year: '1354', pins: [{ p: LL.gallipoli, text: 'GALLIPOLI', t: s.at('Gallipoli') }],
      labels: [{ p: [26.4, 41.5], text: 'EUROPE', t: s.t0 + .5, size: 40 }, { p: [27.6, 39.6], text: 'ASIA', t: s.t0 + .8, size: 40 }, { p: [26.2, 40.05], text: 'DARDANELLES', t: s.at('Dardanelles'), size: 26, spacing: 4 }],
      el: [{ type: 'icon', name: 'boom', x: .43, y: .38, s: .6, t: s.at('earthquake'), wob: .2 }] }),
    // 16 walls crumble
    s => sc({ set: 'walls', mode: 'quake', cam: [[0, 2.2, 12], [0, 2.6, -8], 52], stage(t, put) { const k = ramp(t, s.t0 + .2, s.t1 - .3); dyn.wallOuter.position.y = -2.6 * k; dyn.wallOuter.rotation.x = .12 * k; dyn.rubble.visible = true; dyn.shake = .12 * (1 - k * .5); } }),
    // 17 Süleyman Pasha walks in
    s => sc({ set: 'walls', mode: 'after', cam: [[2.5, 1.6, 8], [-.5, 1.3, -6], 46], keys: [[s.L(1)[0], [-3, 1.5, 6], [1, 1.2, -6], 44, 0, 'cut'], [s.L(2)[0], [1.2, 1.4, 1.5], [-.6, 1.25, -2], 40, 0, 'cut']],
      stage(t, put) { dyn.wallOuter.position.y = -2.6; dyn.rubble.visible = true;
        if (t < s.L(2)[0]) { const k = lin(t, s.t0, s.L(2)[0]); put('prince', -.4, -6 + k * 7, { expr: 'proud', look: 0, armL: [16, 10], armR: [30, -20], bob: Math.abs(Math.sin(t * 7)) * 6 }); put('jan', -1.4, -7 + k * 7, { expr: 'smile', look: .2, propR: 'spear', armR: [40, -20], bob: Math.abs(Math.sin(t * 7 + 1)) * 6 }); put('jan2', .8, -7.5 + k * 7, { expr: 'smile', look: -.2, propL: 'spear', armL: [40, -20], bob: Math.abs(Math.sin(t * 7 + 2)) * 6 });
          if (t > s.L(1)[0]) { put('mom', 2.2, -9 + k * 6, { expr: 'smile', look: -.3, armL: [16, 10], armR: [16, 10] }); put('boy', 3, -9 + k * 6, { expr: 'grin', look: -.3, armL: [16, 10], armR: [60, -60] }); } }
        else { put('guard', .8, -1.6, { expr: 'worried', look: -.5, gazeX: -.6, armL: [70, -70], armR: [70, -70], lean: -6 }); put('prince', -.9, -1.8, { expr: 'smug', look: .5, gazeX: .5, armL: [16, 10], armR: [60, -90 + 30 * Math.sin(t * 8)], blink: blinkAt(t, 6, [], 30) }); } } }),
    // 18 host: foot in the door
    s => hs({ pose: narrPose('grin'), el: [{ type: 'icon', name: 'door', x: .64, y: .52, s: 1.6, t: s.t0 }, { type: 'stamp', text: 'EUROPE', x: .64, y: .2, size: 110, col: PAL.blue, t: s.at('Europe') }, { type: 'stamp', text: 'NEVER LEAVING', x: .64, y: .86, size: 70, col: PAL.red, t: s.at('never') }] }),
    // 19 map: the Balkans fill
    s => mp({ v: [25, 42, 16], year: '1400', terr: [{ y: '1400', t: s.t0 + .2, grow: LL.gallipoli, d: 2.2 }] }),
    // 20 host: who holds it?
    s => hs({ pose: narrPose('worried'), el: [{ type: 'icons', name: 'sword', n: 6, x: .5, dx: .07, y: .35, s: .7, t: s.t0 + .2 }, { type: 'stamp', text: 'WHO HOLDS IT ALL?', x: .66, y: .72, size: 80, col: PAL.red, t: s.at('hold') }] }),
    // 21 devshirme
    s => sc({ set: 'village', cam: [[.4, 1.55, 5.8], [0, 1.1, -1.5], 44], keys: [[s.L(2)[0], [-2.2, 1.3, 2.6], [.6, 1.0, -1], 40, 0, 'cut'], [s.L(3)[0], [3, 3, 9], [0, 1, -3], 50, 0, 'cut']], stage(t, put) { devshirme(t, put, s, false); },
      labels: [[s.at('devshirme'), s.at('devshirme') + 3, 'DEVSHIRME — "the collection"']] }),
    // 22 barracks: training
    s => sc({ set: 'barracks', cam: [[0, 2.2, 9], [0, 1.2, -2], 48], keys: [[s.L(2)[0], [1.6, 1.5, 3.6], [-.4, 1.3, -1], 42, 0, 'cut']], stage(t, put) { drill(t, put, s); } }),
    // 23 host: Janissary card
    s => hs({ el: [{ type: 'fig', look: 'jan', x: .48, y: .9, h: .6, t: s.t0, p: { expr: 'proud', propR: 'spear', armR: [40, -20] } }, { type: 'img', key: 'janissary', x: .8, y: .48, h: .62, t: s.t0 + .5, cap: 'Janissary, drawn c. 1480' }, { type: 'stamp', text: 'JANISSARY', x: .5, y: .14, size: 90, col: PAL.blue, t: s.t0 + .2 }] }),
    // 24 (no time on screen)
    null,
    // 25 host: the Thunderbolt
    s => hs({ el: [{ type: 'fig', look: 'bayezid', x: .58, y: .92, h: .62, t: s.t0 + .1, name: 'BAYEZID I', p: { expr: 'proud', armL: [16, 10], armR: [60, -70] }, out: s.L(1)[0] + 1.6 }, { type: 'icon', name: 'bolt', x: .74, y: .3, s: 1.2, t: s.at('Thunderbolt') },
      { type: 'stamp', text: 'FAST', x: .82, y: .55, size: 70, col: PAL.orange, t: s.at('fast'), out: s.L(1)[0] + 1.6 }, { type: 'stamp', text: 'PROUD', x: .82, y: .7, size: 70, col: PAL.purple, t: s.at('proud'), out: s.L(1)[0] + 1.6 },
      { type: 'fig', look: 'timur', x: .66, y: .92, h: .66, t: s.at('scarier') - .3, p: { expr: 'smug', armL: [16, 10], armR: [16, 10] } }, { type: 'icon', name: 'question', x: .78, y: .2, s: .6, t: s.at('scarier') }] }),
    // 26 map: Timur
    s => mp({ v: [46, 40, 40], year: '1400', terr: [{ y: '1400', t: s.t0 }], arrows: [{ pts: [[64.5, 39.6], [55, 38], [45, 39], [38, 39.6]], t: s.t0 + .3, d: 2, w: 10, col: '#ff6a5a' }],
      labels: [{ p: [58, 41.5], text: 'TIMUR', t: s.t0 + .2 }], el: [{ type: 'icons', name: 'skull', n: 3, x: .63, dx: .08, y: .6, s: .5, t: s.at('skulls') }] }),
    // 27 the letters
    s => sc({ set: 'camp', mode: 'day', cam: [[.1, 1.5, 6.0], [-.1, 1.2, 0], 44], stage(t, put) { const sp = speaker(t, s, [[0, 'timur'], [1, 'bayezid'], [2, 'timur']]);
        put('bayezid', -1.1, .6, { expr: sp === 'bayezid' ? 'angry' : 'focused', look: .4, gazeX: .5, mouth: sp === 'bayezid' ? flap(C.env, t, 30) : 0, propR: 'scroll', armR: [70, -40], armL: [16, 10], blink: blinkAt(t, 7, [], 30) });
        put('timur', 1.0, .9, { expr: 'smug', look: -.4, gazeX: -.5, mouth: sp === 'timur' ? flap(C.env, t, 30) : 0, armL: [16, 10], armR: [60, -60], blink: blinkAt(t, 8, [], 30) }); }, say: [[0, 'timur'], [1, 'bayezid'], [2, 'timur']] }),
    // 28 map: Ankara 1402
    s => mp({ v: [33, 40, 10], year: '1402', arrows: [{ pts: [[38, 39.4], [34.5, 39.9]], t: s.t0 + .2, d: 1, w: 10, col: '#ff6a5a' }, { pts: [[28.8, 40.2], [31.4, 40]], t: s.t0 + .2, d: 1, w: 10, col: '#ffd070' }],
      pins: [{ p: LL.ankara, battle: true, text: 'ANKARA', sub: '1402', t: s.L(0)[0] + 1.2 }], el: [{ type: 'stamp', text: 'CAPTURED', x: .5, y: .2, size: 110, col: PAL.red, t: s.at('captured') }] }),
    // 29 real: Bayezid in captivity
    s => rl('bayezid', 'Bayezid I in captivity — Stanisław Chlebowski, 1878'),
    // 30 host: four brothers
    s => hs({ el: [{ type: 'icon', name: 'crown', x: .62, y: .2, s: 1, t: s.t0 + .1 }, ...['prince', 'prince2', 'prince3', 'prince4'].map((k, i) => ({ type: 'fig', look: k, x: .45 + i * .12, y: .92, h: .5, t: s.at('Four') + i * .15, p: { expr: 'angry', look: i < 2 ? .4 : -.4, armR: [60, -60], armL: [16, 10] } }))] }),
    // 31 brothers fight
    s => sc({ set: 'palace', mode: 'day', cam: [[0, 1.5, 5.2], [0, 1.2, -2], 46], stage(t, put) { ['prince', 'prince2', 'prince3', 'prince4'].forEach((k, i) => put(k, -1.8 + i * 1.2, -1.4 + (i % 2) * .3, { expr: 'angry', look: i < 2 ? .5 : -.5, gazeX: i < 2 ? .6 : -.6, armR: [70 + 20 * Math.sin(t * 9 + i), -80], armL: [30, -20], lean: i < 2 ? 5 : -5, bob: Math.abs(Math.sin(t * 8 + i)) * 6 })); } }),
    // 32 map: Çamurlu 1413
    s => mp({ v: [26, 41.5, 13], year: '1413', terr: [{ y: '1400', t: s.t0 + .2 }], pins: [{ p: LL.camurlu, battle: true, text: 'ÇAMURLU', sub: '1413', t: s.t0 + .4 }], el: [{ type: 'fig', look: 'prince', x: .3, y: .9, h: .5, t: s.at('Mehmed'), name: 'MEHMED I', p: { expr: 'proud', armL: [16, 10], armR: [150, 10] } }] }),
    // 33 host: the lesson
    s => hs({ pose: narrPose('focused'), el: [{ type: 'fig', look: 'prince', x: .45, y: .7, h: .36, t: s.L(1)[0] }, { type: 'fig', look: 'prince2', x: .55, y: .7, h: .36, t: s.L(1)[0] + .2 }, { type: 'text', text: '+', x: .62, y: .55, size: 90, t: s.at('one') },
      { type: 'icon', name: 'crown', x: .7, y: .55, s: 1, t: s.at('one') }, { type: 'text', text: '=', x: .77, y: .55, size: 90, t: s.at('war') - .2 }, { type: 'stamp', text: 'WAR', x: .87, y: .55, size: 110, col: PAL.red, t: s.at('war') },
      { type: 'stamp', text: 'REMEMBER THIS', x: .64, y: .2, size: 80, col: PAL.purple, t: s.at('Remember') }] }),
    // 34 map: Constantinople, a hole in the donut
    s => mp({ v: [27, 41, 12], year: '1450', terr: [{ y: '1400', t: s.t0 }], pins: [{ p: LL.istanbul, text: 'CONSTANTINOPLE', t: s.L(1)[0] + .2, col: PAL.purple }],
      rings: [{ p: LL.istanbul, r: .3, fill: 'rgba(150,90,210,.7)', line: '#fff', t: s.L(2)[0] }], moves: [[s.L(3)[0], [28.9, 41.05, 4], 2]], el: [{ type: 'stamp', text: 'THE DONUT HOLE', x: .5, y: .16, size: 70, col: PAL.purple, t: s.at('donut') - .2, out: s.L(3)[0] }] }),
    // 35 the walls
    s => sc({ set: 'walls', cam: [[-8, 3, 10], [0, 3, -10], 50], keys: [[s.t1 - .1, [8, 3, 10], [0, 3, -10], 50, s.t1 - s.t0 - .2]], stage() {}, labels: [[s.t0 + .2, s.t1, 'The Theodosian Walls']] }),
    // 36 real: Mehmed II
    s => rl('mehmed2', 'Mehmed II — Gentile Bellini, 1480', { z1: 1.12, fy: .35 }),
    // 37 Orban pitches the cannon
    s => sc({ set: 'camp', mode: 'day', cam: [[.6, 1.6, 7], [0, 1.2, -1], 46], keys: [[s.L(2)[0], [.3, 1.5, 6.0], [-.1, 1.25, 0], 42, 0, 'cut']], stage(t, put) { const sp = speaker(t, s, [[2, 'orban'], [3, 'mehmed'], [4, 'orban'], [5, 'mehmed']]);
        dyn.bigCannon.visible = true;
        put('mehmed', -1.1, .7, { expr: t > s.L(5)[0] ? 'grin' : t > s.L(3)[0] ? 'focused' : 'neutral', look: .4, gazeX: .6, mouth: sp === 'mehmed' ? flap(C.env, t, 30) : 0, armL: [16, 10], armR: t > s.L(5)[0] ? [80, -70] : [20, 20], blink: blinkAt(t, 9, [], 30) });
        put('orban', .9, .9, { expr: 'grin', look: -.4, gazeX: -.6, mouth: sp === 'orban' ? flap(C.env, t, 30) : 0, propR: 'scroll', armR: [60, -50], armL: [40, -60], blink: blinkAt(t, 10, [], 30) });
        if (t > s.L(2)[0]) put('jan', -2.4, .2, { expr: 'neutral', look: .3, propR: 'spear', armR: [30, -10] }); }, say: [[2, 'orban'], [3, 'mehmed'], [4, 'orban'], [5, 'mehmed']], labels: [[s.at('Orban'), s.at('Orban') + 2.5, 'Orban']] }),
    // 38 the monster cannon and the oxen
    s => sc({ set: 'walls', mode: 'cannon', cam: [[-12, 2.4, 10], [-4, 1.4, 2], 48], keys: [[s.L(2)[0], [-5, 2.6, 9], [0, 2.5, -8], 52, 0, 'cut']], stage(t, put) { cannonScene(t, put, s); } }),
    // 39 the Golden Horn and the chain (drawn diagram)
    s => hs({ narr: false, bg: '#d8e8f0', el: [{ type: 'draw', t: s.t0, fn: (g, t, W, H) => goldenHorn(g, t, W, H, s, 0) }] }),
    // 40 Mehmed looks at the hill
    s => hs({ narr: false, bg: '#d8e8f0', el: [{ type: 'draw', t: s.t0, fn: (g, t, W, H) => goldenHorn(g, t, W, H, s, 1) }] }),
    // 41 ships over the hill
    s => sc({ set: 'harbor', mode: 'dusk', cam: [[4, 3, 8], [10, 2, -3], 46], keys: [[s.L(0)[0] + 3.4, [16, 3, 7], [9, 2, -4], 48, 2.6]], stage(t, put) { shipsOnHill(t, s.t0, s.t1, put); } }),
    // 42 the guards see the ships
    s => sc({ set: 'harbor', mode: 'morning', cam: [[-12.5, 4.0, 6], [-4, 1.5, -12], 44], stage(t, put) { dyn.chain.visible = true; dyn.ships.forEach((sh, i) => { sh.visible = true; sh.position.set(X.harbor - 8 + i * 3, 0, -12 - (i % 2) * 2); sh.rotation.set(0, .3, 0); });
        put('guard', -10, 2.5, { expr: t > s.t0 + 1.4 ? 'surprised' : 'neutral', look: .2, lookY: -.1, gazeX: .5, armL: t > s.t0 + 1.4 ? [140, 20] : [16, 10], armR: t > s.t0 + 1.4 ? [140, 20] : [30, -20], blink: blinkAt(t, 11, [s.t0 + 1.4], 30) }, { y: 2.4 });
        put('guard2', -8.6, 2.5, { expr: t > s.t0 + 1.8 ? 'surprised' : 'neutral', look: .1, gazeX: .4, armL: [16, 10], armR: [80, -80], blink: blinkAt(t, 12, [s.t0 + 1.8], 30) }, { y: 2.4 }); } }),
    // 43 the final assault
    s => sc({ set: 'walls', mode: 'breach', cam: [[3, 1.4, 6], [-1, 2.2, -8], 52], stage(t, put) { dyn.wallOuter.position.y = 0; dyn.rubble.visible = true; assault(t, put, s); }, labels: [[s.at('May') - .2, s.t1, 'May 29, 1453']] }),
    // 44 real: Zonaro
    s => rl('zonaro', 'Mehmed II enters Constantinople — Fausto Zonaro, 1903', { fill: true }),
    // 45 host: Rome is gone
    s => hs({ pose: narrPose('worried'), el: [{ type: 'bar', x: .4, y: .4, w: .5, t: s.t0 + .2, dur: 1.6, col: PAL.purple }, { type: 'text', text: 'ROMAN EMPIRE', x: .65, y: .33, size: 46, t: s.t0 + .2 },
      { type: 'count', to: 1500, x: .65, y: .62, size: 100, post: ' years', t: s.t0 + .4, dur: 1.6 }, { type: 'cross', x: .65, y: .45, r: .14, t: s.at('gone') }] }),
    // 46 into Hagia Sophia
    s => sc({ set: 'dome', cam: [[0, 1.4, 8], [0, 3, -4], 56], keys: [[s.L(1)[0], [.8, 1.5, 2.8], [-.2, 1.5, -.5], 40, 0, 'cut']], stage(t, put) { const k = lin(t, s.t0, s.L(1)[0]);
        put('mehmed', 0, 6 - k * 6.2, { expr: 'proud', look: 0, lookY: -.3, gazeY: -.6, armL: [16, 10], armR: [16, 10], bob: k < 1 ? Math.abs(Math.sin(t * 6)) * 5 : 0 }); put('jan', -1.2, 7.4 - k * 6.2, { expr: 'neutral', look: .1, propR: 'spear', armR: [30, -10], bob: Math.abs(Math.sin(t * 6 + 1)) * 5 }); put('jan2', 1.2, 7.4 - k * 6.2, { expr: 'neutral', look: -.1, propL: 'spear', armL: [30, -10], bob: Math.abs(Math.sin(t * 6 + 2)) * 5 }); },
      labels: [[s.at('Hagia'), s.L(1)[0], 'Hagia Sophia'], [s.at('Fatih'), s.t1, 'FATIH — The Conqueror']] }),
    // 47 map: Istanbul, the capital
    s => mp({ v: [28.9, 41.0, 8], year: '1453', terr: [{ y: '1500', t: s.t0 }], pins: [{ p: LL.istanbul, text: 'ISTANBUL', sub: 'capital', t: s.t0 + .3, size: 50 }] }),
    // 48 host: he remembers 1402
    s => hs({ pose: narrPose('focused'), el: [{ type: 'fig', look: 'mehmed', x: .55, y: .92, h: .58, t: s.t0, p: { expr: 'focused' } }, { type: 'bubble', text: '4 brothers... 11 years of war', x: .74, y: .2, size: 40, t: s.t0 + .4 }] }),
    // 49 the law
    s => sc({ set: 'palace', mode: 'day', cam: [[0, 1.6, 5], [0, 1.1, -2.4], 44], keys: [[s.L(0)[0] + 2, [0, 2.6, -.2], [0, .05, -1.35], 42, 0, 'cut']], stage(t, put) { dyn.scroll.visible = true; dyn.scroll.position.set(X.palace, .06, -1.4);
        if (t < s.L(0)[0] + 2) put('mehmed', 0, -3.2, { expr: 'focused', look: 0, propR: 'pen', armR: [60, -40], armL: [16, 10] }, { y: .3 }); }, quote: [s.at('Whichever'), s.t1, '"...it is acceptable for him to kill his brothers, for the order of the world."'] }),
    // 50 host: permission
    s => hs({ pose: narrPose('surprised'), el: [{ type: 'icon', name: 'scroll', x: .62, y: .45, s: 1.6, t: s.t0 }, { type: 'stamp', text: 'NOT A SUGGESTION', x: .66, y: .2, size: 70, col: PAL.ink, t: s.at('suggestion') }, { type: 'stamp', text: 'PERMISSION', x: .66, y: .82, size: 110, col: PAL.red, t: s.at('permission') }] }),
    // 51 the race for the throne
    s => sc({ set: 'palace', mode: 'night', cam: [[0, 1.6, 6.5], [0, 1.1, -2.5], 48], keys: [[s.L(1)[0], [-3.5, 1.4, 2], [2, 1.1, -2], 46, 0, 'cut'], [s.L(2)[0], [0, 1.5, 4.5], [0, 1.2, -3], 44, 0, 'cut'], [s.L(3)[0], [2.8, 1.3, 1.6], [-2, 1.1, -1], 42, 0, 'cut']],
      stage(t, put) { race(t, put, s); } }),
    // 52 host: nineteen
    s => hs({ pose: narrPose('worried'), el: [{ type: 'count', to: 19, x: .64, y: .22, size: 140, t: s.at('nineteen') - .4, dur: 1.4, label: 'brothers, 1595' }, { type: 'icons', name: 'coffin', n: 19, cols: 10, x: .38, dx: .053, y: .55, dy: .2, s: .5, t: s.at('nineteen'), stagger: .06 }] }),
    // 53 the small coffins
    s => sc({ set: 'palace', mode: 'dusk', cam: [[0, 2.6, 6.5], [0, .4, -1.5], 50], stage(t, put) { dyn.coffins.visible = true;
        put('mom', -2.8, 2.2, { expr: 'worried', look: .3, armL: [120, -150], armR: [120, -150], tilt: 6 }); put('mob2', 3.0, 2.4, { expr: 'worried', look: -.3, armL: [16, 10], armR: [100, -140] }); put('boy2', 2.3, 2.7, { expr: 'worried', look: -.3, armL: [16, 10], armR: [16, 10] }); } }),
    // 54 host: brutal but it worked
    s => hs({ pose: narrPose('focused'), el: [{ type: 'stamp', text: 'BRUTAL', x: .64, y: .25, size: 130, col: PAL.red, t: s.at('brutal') }, { type: 'stamp', text: 'ONE EMPIRE, ONE PIECE', x: .64, y: .5, size: 64, col: PAL.teal, t: s.at('piece') - .3 },
      { type: 'stamp', text: 'THE GREATEST ERA', x: .64, y: .76, size: 90, col: PAL.gold, t: s.at('greatest') }] }),
    // 55 real: Süleyman
    s => rl('suleiman', 'Süleyman the Magnificent — workshop of Titian, c. 1530', { fy: .3 }),
    // 56 map: Mohács
    s => mp({ v: [19.5, 45.5, 11], year: '1526', terr: [{ y: '1500', t: s.t0 }], pins: [{ p: LL.mohacs, battle: true, text: 'MOHÁCS', sub: '1526', t: s.t0 + .4 }],
      el: [{ type: 'stamp', text: '~2 HOURS', x: .32, y: .2, size: 90, col: PAL.red, t: s.at('two') }, { type: 'img', key: 'mohacs', x: .78, y: .5, h: .5, t: s.at('drowned') - .4, cap: 'Mohács — German woodcut, 1526' }] }),
    // 57 map: Vienna 1529
    s => mp({ v: [17.5, 47, 10], year: '1529', terr: [{ y: '1600', t: s.t0 }], arrows: [{ pts: [LL.budapest, [17, 47.9]], t: s.t0 + .2, d: 1.2, w: 9, col: '#ffd070' }], pins: [{ p: LL.vienna, text: 'VIENNA', t: s.at('Vienna') }] }),
    // 58 rain and mud
    s => sc({ set: 'field', mode: 'rain', cam: [[1.5, 1.6, 6.5], [0, .9, -2], 46], keys: [[s.L(1)[0] + .3, [0, 2.4, 10], [0, 1, -6], 52, 0, 'cut']], stage(t, put) { mud(t, put, s); } }),
    // 59 map: Barbarossa and the sea
    s => mp({ v: [17, 37, 26], year: '1538', terr: [{ y: '1600', t: s.t0 }], pins: [{ p: LL.preveza, battle: true, text: 'PREVEZA', sub: '1538', t: s.at('Preveza') }],
      labels: [{ p: [17, 34.5], text: 'MEDITERRANEAN', t: s.at('Mediterranean'), size: 44, spacing: 10 }], el: [{ type: 'img', key: 'barbarossa', x: .22, y: .45, h: .55, t: s.t0 + .3, cap: 'Barbarossa', out: s.L(1)[0] + 1 }] }),
    // 60 map: the peak
    s => mp({ v: [26, 36, 54], year: '1566', terr: [{ y: '1600', t: s.t0, pulse: true }], pins: [{ p: LL.budapest, text: 'Hungary', t: s.at('Hungary') }, { p: LL.baghdad, text: 'Baghdad', t: s.at('Baghdad') }, { p: LL.algiers, text: 'Algeria', t: s.at('Algeria') }, { p: LL.basra, text: 'Persian Gulf', t: s.at('Gulf') - .3 }] }),
    // 61 real: Süleymaniye
    s => rl('suleymaniye', 'The Süleymaniye Mosque, Istanbul — by Mimar Sinan', { fill: true }),
    // 62 host: Hürrem
    s => hs({ el: [{ type: 'fig', look: 'suleiman', x: .5, y: .92, h: .6, t: s.t0, name: 'SÜLEYMAN', p: { expr: 'smile', look: .4, gazeX: .5 } }, { type: 'stamp', text: 'NOT A GENERAL', x: .74, y: .2, size: 64, col: PAL.ink, t: s.at('general') },
      { type: 'fig', look: 'hurrem', x: .74, y: .92, h: .56, t: s.at('Hürrem') - .3, name: 'HÜRREM', p: { expr: 'smug', look: -.4 } }, { type: 'icon', name: 'heart', x: .62, y: .3, s: .8, t: s.at('Hürrem') + .3 }] }),
    // 63 real: Hürrem
    s => rl('hurrem', 'Hürrem Sultan (Roxelana) — follower of Titian, 16th c.', { fy: .3 }),
    // 64 freed and married
    s => sc({ set: 'palace', mode: 'day', cam: [[0, 1.5, 5.6], [0, 1.2, -2], 46], keys: [[s.L(1)[0], [3.2, 1.4, 2.6], [-1, 1.2, -1], 42, 0, 'cut']], stage(t, put) {
        put('suleiman', -.5, -1.6, { expr: 'smile', look: .4, gazeX: .6, armL: [16, 10], armR: [50, -40] }); put('hurrem', .5, -1.5, { expr: 'smile', look: -.4, gazeX: -.6, armL: [50, -40], armR: [16, 10] });
        const sh = t > s.L(1)[0]; put('official', -2.6, -.3, { expr: sh ? 'surprised' : 'neutral', look: .5, armL: sh ? [130, 30] : [16, 10], armR: sh ? [130, 30] : [16, 10], blink: blinkAt(t, 13, [s.L(1)[0]], 30) }); put('kara', 2.6, -.2, { expr: sh ? 'surprised' : 'neutral', look: -.5, armL: [16, 10], armR: sh ? [100, -140] : [16, 10] }); },
      el: [{ type: 'icon', name: 'heart', x: .5, y: .25, s: .7, t: s.at('married') }] }),
    // 65 Prince Mustafa
    s => sc({ set: 'barracks', cam: [[0, 1.6, 7], [0, 1.4, -2], 46], keys: [[s.L(2)[0], [1.2, 1.5, 3.2], [-.2, 1.3, -1], 40, 0, 'cut']], stage(t, put) { const k = t < s.L(2)[0];
        put('prince', 0, -.6, { expr: k ? 'proud' : 'worried', look: 0, armL: [16, 10], armR: k ? [140, 10] : [16, 10] });
        if (k) ['jan', 'jan2', 'jan3', 'jan4', 'jan5'].forEach((n, i) => put(n, -3 + i * 1.5 + (i > 1 ? 1.5 : 0), .8 + (i % 2) * .5, { expr: 'laugh', look: i < 2 ? .5 : -.5, armL: [140 + 10 * Math.sin(t * 9 + i), 20], armR: [140 - 10 * Math.sin(t * 9 + i), 20], bob: Math.abs(Math.sin(t * 9 + i)) * 8 }));
        else put('hurrem', -1.6, -1.4, { expr: 'worried', look: .5, gazeX: .6, armL: [60, -70], armR: [16, 10] }); }, labels: [[s.at('Mustafa') - .2, s.L(2)[0], 'Prince Mustafa']] }),
    // 66 the tent at Ereğli
    s => sc({ set: 'camp', mode: 'dusk', cam: [[3, 1.4, 6], [0, 1.4, -3], 46], stage(t, put) { const k = lin(t, s.t0 + .5, s.t1 - .3);
        put('prince', 1.8 - k * 1.8, 1.8 - k * 3.2, { expr: 'smile', look: -.3, mouth: t > s.L(1)[0] && t < s.L(1)[1] ? flap(C.env, t, 30) : 0, armL: [16, 10], armR: [16, 10], bob: Math.abs(Math.sin(t * 6)) * 5 }); }, say: [[1, 'prince']], labels: [[s.t0 + .3, s.L(1)[0], 'Ereğli, 1553']] }),
    // 67 host: he never walked out
    s => hs({ pose: narrPose('worried'), el: [{ type: 'icon', name: 'door', x: .64, y: .5, s: 1.6, t: s.t0 }, { type: 'dark', t: s.at('never') - .2, dur: .8 }] }),
    // 68 host: who is to blame
    s => hs({ el: [{ type: 'fig', look: 'suleiman', x: .5, y: .92, h: .56, t: s.t0, p: { expr: 'angry', look: .3 } }, { type: 'text', text: '"Mustafa wants my throne"', x: .5, y: .2, size: 40, t: s.at('believing') },
      { type: 'fig', look: 'hurrem', x: .76, y: .92, h: .52, t: s.L(1)[0], p: { expr: 'neutral', look: -.3 } }, { type: 'icon', name: 'question', x: .76, y: .28, s: .8, t: s.at('argue') }] }),
    // 69 host: the peak, and the rot
    s => hs({ pose: narrPose('focused'), el: [{ type: 'bar', x: .4, y: .3, w: .5, v: 1, t: s.t0, dur: .8, col: PAL.gold }, { type: 'text', text: 'GOLDEN AGE', x: .65, y: .24, size: 46, t: s.t0 }, { type: 'icon', name: 'crown', x: .65, y: .6, s: 1.6, t: s.t0 + .3 }, { type: 'stamp', text: 'ROT', x: .78, y: .74, size: 120, col: PAL.green, t: s.at('rot') }] }),
    // 70 Ahmed I spares his brother
    s => sc({ set: 'palace', mode: 'day', cam: [[0, 1.5, 5.6], [0, 1.2, -2], 46], stage(t, put) { const k = t > s.at('kill') + .2;
        put('sultan', -.7, -1.8, { expr: k ? 'smile' : 'focused', look: .4, gazeX: .5, armL: [16, 10], armR: k ? [70, -60] : [16, 10], blink: blinkAt(t, 14, [s.at('kill')], 30) });
        put('prince2', .8, -1.6, { expr: k ? 'grin' : 'worried', look: -.4, gazeX: -.5, armL: [16, 10], armR: [16, 10], blink: blinkAt(t, 15, [s.at('kill')], 30) });
        put('exec', 2.4, -.8, { expr: 'neutral', look: -.4, propR: k ? null : 'rope', armR: k ? [16, 10] : [40, -30], armL: [16, 10] }); }, labels: [[s.t0 + .2, s.t1, 'Ahmed I, 1603']] }),
    // 71 host: problem solved?
    s => hs({ pose: narrPose('smug'), el: [{ type: 'stamp', text: 'PROBLEM SOLVED?', x: .64, y: .35, size: 90, col: PAL.green, t: s.t0 }, { type: 'stamp', text: 'NOT EXACTLY', x: .64, y: .65, size: 100, col: PAL.red, t: s.at('Not') }] }),
    // 72 the Cage
    s => sc({ set: 'kafes', cam: [[2.2, 1.6, 4.2], [-.5, 1.1, -1.5], 46], keys: [[s.L(1)[0], [.2, 1.2, 2.2], [-.6, 1.0, -1.8], 38, 2]], stage(t, put) { put('prince4', -.5, -1.7, { expr: 'worried', look: .2, gazeX: .3, lookY: .2, armL: [16, 10], armR: [16, 10] }, { y: -.15 }); },
      labels: [[s.at('Kafes'), s.t1, 'THE KAFES — "the Cage"']] }),
    // 73 Ibrahim won't come out
    s => sc({ set: 'kafes', cam: [[-1.2, 1.4, 3.8], [1.4, 1.1, -.8], 46], stage(t, put) { const sp = speaker(t, s, [[2, 'official'], [3, 'prince3']]);
        put('prince3', 1.6, -.9, { expr: t > s.L(1)[0] ? 'worried' : 'surprised', look: .5, gazeX: .7, mouth: sp === 'prince3' ? flap(C.env, t, 30) : 0, armL: [100, -120], armR: [70, -60], lean: -8, bob: Math.sin(t * 20) * 2 }); },
      say: [[2, 'door'], [3, 'prince3']], labels: [[s.at('Ibrahim') - .2, s.L(1)[0], 'Ibrahim, 1640']] }),
    // 74 the proof
    s => sc({ set: 'kafes', cam: [[0, 1.5, 3.6], [.6, 1.0, -1.2], 44], stage(t, put) { put('official', 1.8, -.2, { expr: 'neutral', look: -.4, armL: [16, 10], armR: [70, -40] }); put('prince3', .2, -1.2, { expr: 'surprised', look: .4, gazeX: .5, armL: [16, 10], armR: [16, 10], lean: 6 }); } }),
    // 75 host: Ibrahim's reign
    s => hs({ el: [{ type: 'fig', look: 'prince3', x: .55, y: .92, h: .56, t: s.t0, name: 'IBRAHIM', p: { expr: 'worried' } }, { type: 'stamp', text: 'DEPOSED', x: .78, y: .4, size: 90, col: PAL.red, t: s.at('deposed') }] }),
    // 76 host: the Sultanate of Women
    s => hs({ el: [{ type: 'fig', look: 'prince3', x: .48, y: .92, h: .44, t: s.t0, p: { expr: 'worried' } }, { type: 'fig', look: 'hurrem', x: .66, y: .92, h: .62, t: s.at('women'), p: { expr: 'smug', armR: [60, -70] } },
      { type: 'stamp', text: 'SULTANATE OF WOMEN', x: .66, y: .16, size: 76, col: PAL.purple, t: s.at('Sultanate') }] }),
    // 77 real: Kösem (or a card if there is no picture)
    s => rl('kosem', 'Kösem Sultan — European portrait, 17th c.', { fy: .3 }),
    // 78 host: big empire, sick head
    s => hs({ pose: narrPose('focused'), el: [{ type: 'icon', name: 'globe', x: .62, y: .45, s: 1.6, t: s.t0 }, { type: 'stamp', text: 'STILL HUGE', x: .62, y: .16, size: 70, col: PAL.teal, t: s.at('huge') }, { type: 'stamp', text: 'BUT...', x: .82, y: .6, size: 80, col: PAL.red, t: s.at('head') }, { type: 'stamp', text: '1683', x: .64, y: .82, size: 110, col: PAL.red, t: s.at('1683') }] }),
    // 79 map: 1683
    s => mp({ v: [21, 45, 18], year: '1683', terr: [{ y: '1600', t: s.t0 }], arrows: [{ pts: [LL.istanbul, LL.edirne, LL.sofia, LL.belgrade, LL.budapest, [16.8, 48.0]], t: s.t0 + .3, d: 2.6, w: 10, col: '#ffd070' }], pins: [{ p: LL.vienna, text: 'VIENNA', t: s.t0 + 2.6 }],
      el: [{ type: 'fig', look: 'kara', x: .2, y: .9, h: .5, t: s.at('Kara'), name: 'KARA MUSTAFA PASHA', p: { expr: 'smug' } }] }),
    // 80 the siege camp and tunnels
    s => sc({ set: 'camp', mode: 'vienna', cam: [[2, 1.6, 6], [-1.4, .8, -2], 46], stage(t, put) { dyn.tunnel.visible = true; put('jan', -2.4, -1.6, { expr: 'focused', look: .3, propR: 'pickaxe', armR: [100 + 50 * Math.sin(t * 7), -40], armL: [60, -40], lean: 8 }); put('jan2', -.4, -.6, { expr: 'focused', look: -.3, propR: 'pickaxe', armR: [100 + 50 * Math.sin(t * 7 + 1.5), -40], armL: [60, -40], lean: -6 }); } }),
    // 81 host: days away
    s => hs({ pose: narrPose('worried'), el: [{ type: 'bar', x: .42, y: .45, w: .46, v: .94, t: s.t0, dur: 2, col: PAL.red }, { type: 'text', text: 'VIENNA FALLS', x: .65, y: .36, size: 46, t: s.t0 }] }),
    // 82 the hussars
    s => sc({ set: 'field', mode: 'eve', cam: [[-1, 2.4, 3], [-7, 3.6, -8], 50], keys: [[s.L(1)[0], [1, 1.4, 4], [-4, 1.6, -4], 50, 0, 'cut']], stage(t, put) { hussars(t, put, s); }, labels: [[s.at('September') - .2, s.L(1)[0], 'September 12, 1683']] }),
    // 83 real: Battle of Vienna
    s => rl('vienna', 'The Battle of Vienna, 1683', { fill: true }),
    // 84 the camp flees
    s => sc({ set: 'camp', mode: 'vienna', cam: [[0, 1.6, 7], [0, 1.2, -3], 48], keys: [[s.L(1)[0], [.8, 1.5, 4.8], [0, 1.25, 0], 40, 0, 'cut']], stage(t, put) { if (t < s.L(1)[0]) ['jan', 'jan2', 'jan3', 'jan4'].forEach((n, i) => { const k = lin(t, s.t0, s.L(1)[0]); put(n, -3 + i * 1.8 + k * 6, -1 + (i % 2), { expr: 'worried', look: .7, armL: [120, -60], armR: [120, -60], bob: Math.abs(Math.sin(t * 12 + i)) * 10, lean: 10 }); });
        else put('kara', 0, .7, { expr: 'worried', look: 0, lookY: .3, armL: [16, 10], armR: [16, 10] }); }, labels: [[s.L(1)[0], s.t1, 'Belgrade, December 1683']] }),
    // 85 map: losing Hungary
    s => mp({ v: [21, 44, 18], year: '1699', terr: [{ y: '1600', t: s.t0, out: s.t0 + 1.4 }, { y: '1700', t: s.t0 + 1 }], labels: [{ p: [19.5, 47.2], text: 'HUNGARY — LOST', t: s.t0 + 1.4, size: 36, col: '#ffb0a0' }] }),
    // 86 host: a garden party
    s => hs({ pose: narrPose('grin'), el: [{ type: 'stamp', text: 'DISASTER', x: .64, y: .25, size: 90, col: PAL.red, t: s.t0 }, { type: 'stamp', text: 'GARDEN PARTY!', x: .64, y: .5, size: 100, col: PAL.green, t: s.at('garden') }, { type: 'icons', name: 'tulip', n: 6, x: .44, dx: .08, y: .78, s: .5, t: s.at('party') }] }),
    // 87 the Tulip Era
    s => sc({ set: 'garden', cam: [[2, 1.6, 6], [0, .6, -2], 46], keys: [[s.L(1)[0], [.8, .9, 2.6], [-.4, .3, -.6], 40, 0, 'cut']], stage(t, put) { tulips(t, put, s); }, labels: [[s.t0 + .2, s.L(1)[0], 'The Tulip Era, 1718–1730']] }),
    // 88 host: the printing press
    s => hs({ pose: narrPose('smile'), el: [{ type: 'icon', name: 'press', x: .64, y: .48, s: 1.6, t: s.t0 }, { type: 'stamp', text: 'FIRST TURKISH PRINTING PRESS', x: .64, y: .16, size: 56, col: PAL.blue, t: s.at('printing') }] }),
    // 89 Patrona Halil
    s => sc({ set: 'barracks', cam: [[0, 1.5, 4.6], [0, 1.3, -2], 48], stage(t, put) { const k = lin(t, s.t0, s.t1);
        put('patrona', 0, -1 + k * 2, { expr: 'angry', look: 0, propR: 'torch', armR: [150, 10], armL: [60, -80], bob: Math.abs(Math.sin(t * 8)) * 6 }); ['mob', 'mob2', 'mob3', 'mob4', 'mob5'].forEach((n, i) => put(n, -3 + i * 1.5, -2.5 + (i % 2) * .6 + k * 2, { expr: 'angry', look: i < 2 ? .4 : -.4, propR: i % 2 ? 'torch' : null, armR: [130 + 20 * Math.sin(t * 9 + i), 10], armL: [30, -20], bob: Math.abs(Math.sin(t * 8 + i)) * 6 })); },
      labels: [[s.at('Patrona') - .2, s.t1, 'Patrona Halil, 1730']] }),
    // 90 host: the bill
    s => hs({ el: [{ type: 'fig', look: 'kara', x: .5, y: .92, h: .5, t: s.t0, name: 'GRAND VIZIER', out: s.L(1)[0] - .2 }, { type: 'cross', x: .5, y: .6, r: .16, t: s.at('executed') }, { type: 'fig', look: 'sultan', x: .5, y: .92, h: .5, t: s.L(1)[0], name: 'AHMED III', out: s.L(3)[0] - .2 }, { type: 'stamp', text: 'DEPOSED', x: .72, y: .45, size: 90, col: PAL.red, t: s.at('anyway'), out: s.L(3)[0] - .2 },
      { type: 'stamp', text: 'THE PARTY IS OVER', x: .62, y: .5, size: 90, col: PAL.ink, t: s.L(3)[0] }] }),
    // 91 map: Russia pushes south
    s => mp({ v: [34, 45, 30], year: '1700s', terr: [{ y: '1800', t: s.t0 }], arrows: [{ pts: [LL.moscow, [36, 49], LL.crimea], t: s.t0 + .3, d: 1.4, w: 10, col: '#ff5a5a' }, { pts: [[30, 50], [28, 46.5], [27, 44]], t: s.t0 + .8, d: 1.4, w: 10, col: '#ff5a5a' }], labels: [{ p: [38, 53], text: 'RUSSIA', t: s.t0 + .2 }] }),
    // 92 host: the old Janissaries
    s => hs({ el: [{ type: 'fig', look: 'jan', x: .52, y: .92, h: .58, t: s.t0, name: 'JANISSARIES', p: { expr: 'smug', armR: [60, -60] } }, { type: 'icon', name: 'coins', x: .74, y: .3, s: .9, t: s.at('businesses') }, { type: 'icon', name: 'heart', x: .82, y: .5, s: .6, t: s.at('families') },
      { type: 'stamp', text: 'SULTAN OVERTHROWN', x: .72, y: .78, size: 64, col: PAL.red, t: s.at('overthrowing') }] }),
    // 93 real: Mahmud II
    s => rl('mahmud2', 'Sultan Mahmud II'),
    // 94 the pots flipped
    s => sc({ set: 'barracks', cam: [[0, 1.4, 5], [0, .8, -2], 46], stage(t, put) { dyn.pots.forEach((p, i) => { p.visible = true; p.rotation.z = Math.PI * S(lin(t, s.t0 + .3 + i * .2, s.t0 + .7 + i * .2)); p.position.y = .3 * Math.sin(Math.PI * lin(t, s.t0 + .3 + i * .2, s.t0 + .7 + i * .2)) + (p.rotation.z > 1.5 ? .6 : 0); });
        ['jan', 'jan2', 'jan3'].forEach((n, i) => put(n, -2.6 + i * 2.6, -.8, { expr: 'angry', look: 0, armL: [130, 20], armR: [130, 20], bob: Math.abs(Math.sin(t * 9 + i)) * 6 })); }, labels: [[s.t0 + .2, s.t1, 'Istanbul, June 1826']] }),
    // 95 the cannons
    s => sc({ set: 'barracks', mode: 'cannon', cam: [[0, 1.8, 11], [0, 2.4, -6], 52], stage(t, put) { const f = [s.at('cannons') + .1, s.at('cannons') + .9, s.L(1)[0] + .4];
        dyn.bSmoke.forEach((b, i) => { const k = lin(t, f[i % 3], f[i % 3] + 1.5); b.material.opacity = .8 * Math.min(1, k * 3) * (1 - k * .3); b.scale.setScalar(.6 + k * 1.2); });
        dyn.fire3 = f.some(x => t > x && t < x + .12); put('mahmud', 4.8, 4.6, { expr: 'focused', look: -.4, armL: [16, 10], armR: [70, -60] }); } }),
    // 96 host: the Auspicious Incident
    s => hs({ pose: narrPose('smug'), el: [{ type: 'stamp', text: 'THE AUSPICIOUS INCIDENT', x: .64, y: .45, size: 70, col: PAL.gold, t: s.at('Auspicious') }] }),
    // 97 the reforms
    s => sc({ set: 'palace', mode: 'day', cam: [[0, 1.6, 6], [0, 1.2, -2], 48], stage(t, put) { put('deputy2', 0, -2.2, { expr: 'proud', look: 0, propR: 'scroll', armR: [70, -60], armL: [16, 10], mouth: 0 });
        ['official', 'deputy', 'soldier'].forEach((n, i) => put(n, -2.4 + i * 2.4, .4 + (i % 2) * .4, { expr: 'smile', look: i === 0 ? .4 : i === 2 ? -.4 : 0, armL: [16, 10], armR: [16, 10] })); },
      el: [['press', 'schools'], ['scroll', 'laws'], ['sword', 'army'], ['crown', 'parliament'], ['train', 'railways']].map(([name, w], i) => ({ type: 'icon', name, x: .2 + i * .15, y: .16, s: .55, t: s.at(w) })), labels: [[s.t0 + .2, s.t1, 'The Tanzimat reforms, 1839–1876']] }),
    // 98 host: borrowed
    s => hs({ pose: narrPose('worried'), el: [{ type: 'icons', name: 'moneybag', n: 3, x: .5, dx: .14, y: .45, s: .9, t: s.at('borrowed'), stagger: .9 }, { type: 'stamp', text: 'BORROWED', x: .64, y: .8, size: 90, col: PAL.red, t: s.at('borrowed') }] }),
    // 99 host: bankrupt
    s => hs({ pose: narrPose('surprised'), el: [{ type: 'stamp', text: 'BANKRUPT', x: .64, y: .3, size: 140, col: PAL.red, t: s.at('pay') - .2 }, { type: 'card', x: .64, y: .68, w: .3, h: .3, title: 'EUROPEAN BANKERS', icon: 'coins', iy: 30, is: .7, t: s.at('bankers') }] }),
    // 100 map: the Balkans break away
    s => mp({ v: [24, 42.5, 14], year: '1800s', terr: [{ y: '1800', t: s.t0, out: s.t0 + 2.5 }, { y: '1914', t: s.t0 + 2 }], pins: [{ p: LL.athens, text: 'Greece', t: s.at('Greece') }, { p: [20.9, 44.0], text: 'Serbia', t: s.at('Serbia') }, { p: LL.bucharest, text: 'Romania', t: s.at('Romania') }, { p: LL.sofia, text: 'Bulgaria', t: s.at('Bulgaria') }] }),
    // 101 host: the sick man of Europe
    s => hs({ el: [{ type: 'fig', look: 'mahmud', x: .52, y: .92, h: .56, t: s.t0, p: { expr: 'worried', sweat: 1 } }, { type: 'stamp', text: 'THE SICK MAN OF EUROPE', x: .64, y: .16, size: 74, col: PAL.green, t: s.at('sick') }, { type: 'icon', name: 'cake', x: .8, y: .55, s: 1, t: s.at('divide') }] }),
    // 102 map: 1914
    s => mp({ v: [24, 46, 44], year: '1914', terr: [{ y: '1914', t: s.t0 }], labels: [{ p: [12, 51.5], text: 'GERMANY', t: s.at('Germany'), size: 36, col: '#ffe0a0' }, { p: [37, 37], text: 'OTTOMAN EMPIRE', t: s.t0 + .3, size: 34 }, { p: [2, 47], text: 'FRANCE', t: s.t0 + .8, size: 30 }, { p: [40, 54], text: 'RUSSIA', t: s.t0 + .8, size: 30 }],
      arrows: [{ pts: [[13.4, 51], [29, 40.5]], t: s.at('Germany'), d: 1, w: 6, col: '#ffe0a0', dash: [14, 12], noHead: true }] }),
    // 103 map: the Dardanelles, 1915
    s => mp({ v: [26.4, 40.2, 4], year: '1915', terr: [{ y: '1914', t: s.t0 }], arrows: [{ pts: [[25.0, 39.7], [26.1, 40.0], [26.45, 40.2]], t: s.t0 + .3, d: 2, w: 9, col: '#8ac8ff' }], labels: [{ p: [26.5, 40.55], text: 'GALLIPOLI', t: s.t0 + .2, size: 32 }], pins: [{ p: [26.4, 40.1], battle: true, text: '', t: s.at('Istanbul') }] }),
    // 104 the trenches
    s => sc({ set: 'field', mode: 'trench', cam: [[-1, 1.7, 6], [0, .8, 0], 48], keys: [[s.L(1)[0], [1.5, 1.5, 6.2], [0, .8, 0], 46, 3]], stage(t, put) { ['soldier', 'soldier2'].forEach((n, i) => put(n, -1.6 + i * 1.5, -1.9, { expr: 'focused', look: .2, armL: [60, -30], armR: [60, -30] }, { y: -.5 })); ['anzac', 'anzac2'].forEach((n, i) => put(n, 1.0 + i * 1.4, 2.3, { expr: 'worried', look: -.2, armL: [60, -30], armR: [60, -30] }, { y: -.5 })); },
      labels: [[s.at('Yes') - .3, s.L(1)[0] + 2, 'Gallipoli, 1915 — the same Gallipoli']] }),
    // 105 real: Gallipoli
    s => rl('gallipoli', 'Gallipoli, 1915', { fill: true }),
    // 106 real: Mustafa Kemal
    s => rl('kemal1915', 'Mustafa Kemal (later Atatürk)', { fy: .35 }),
    // 107 host: the dark chapter
    s => hs({ pose: narrPose('worried'), bg: '#d8d0c4', el: [{ type: 'text', text: 'the darkest chapter', x: .64, y: .45, size: 60, t: s.t0 + .3 }] }),
    // 108 map: the deportations (serious, no jokes)
    s => mp({ v: [38, 38.5, 16], year: '1915', narr: false, terr: [{ y: '1914', t: s.t0, fill: 'rgba(120,110,110,.45)', line: '#d8d0c8' }],
      arrows: [[[30.5, 39.8], LL.aleppo], [[35.5, 41], LL.aleppo], [[39.7, 41], LL.deir], [[43, 39.6], LL.deir], [[38.3, 38.4], LL.deir]].map((pts, i) => ({ pts, t: s.t0 + .6 + i * .5, d: 3.5, w: 6, col: '#e8e0d8', dash: [10, 10] })),
      labels: [{ p: [40.6, 34.6], text: 'SYRIAN DESERT', t: s.t0 + 3, size: 34 }], el: [{ type: 'text', text: 'The Armenian Genocide, 1915 – 1916', x: .5, y: .1, size: 48, col: '#fff', stroke: PAL.ink, t: s.at('Genocide') - 3 }] }),
    // 109 map: 1918
    s => mp({ v: [37, 32, 26], year: '1918', terr: [{ y: '1914', t: s.t0 }], pins: [{ p: LL.baghdad, text: 'Baghdad', sub: 'British', t: s.at('Baghdad') }, { p: LL.jerusalem, text: 'Jerusalem', sub: 'British', t: s.at('Jerusalem') }], arrows: [{ pts: [LL.mecca, [38.5, 26], [36.5, 30.5]], t: s.at('Arab'), d: 1.2, w: 9, col: '#8ae08a' }] }),
    // 110 map: Sèvres
    s => mp({ v: [33, 39, 20], year: '1920', terr: [{ y: '1914', t: s.t0, out: s.at('gave') }, { y: '1920', t: s.at('gave') }], labels: [{ p: [27, 39.2], text: 'GREECE', t: s.at('gave') + .3, size: 30, col: '#a8d0ff' }, { p: [31, 37.2], text: 'ITALY', t: s.at('gave') + .6, size: 30, col: '#a8ffa8' }, { p: [36.5, 37.3], text: 'FRANCE', t: s.at('gave') + .9, size: 30, col: '#c8c8ff' }, { p: [42.5, 40.2], text: 'ARMENIA', t: s.at('gave') + 1.2, size: 30, col: '#ffc8a8' }, { p: [28.9, 41.4], text: 'ALLIED ZONE', t: s.at('gave') + 1.5, size: 24, col: '#ffffff' }],
      el: [{ type: 'stamp', text: 'TREATY OF SÈVRES', x: .5, y: .14, size: 70, col: PAL.red, t: s.at('Sèvres') }] }),
    // 111 host: carved like a cake
    s => hs({ el: [{ type: 'icon', name: 'cake', x: .62, y: .45, s: 1.8, t: s.t0 }, { type: 'fig', look: 'mehmed6', x: .82, y: .92, h: .5, t: s.at('sultan'), name: 'MEHMED VI', p: t => ({ expr: 'neutral', lookY: Math.sin(t * 6) * .3 }) }, { type: 'bubble', text: 'yes', x: .86, y: .3, size: 44, t: s.at('yes') }] }),
    // 112 Ankara
    s => sc({ set: 'assembly', cam: [[0, 1.8, 6], [0, 1.4, -3], 48], keys: [[s.L(1)[0], [1.6, 1.5, -1.9], [0, 1.6, -3.4], 40, 0, 'cut']], stage(t, put) { put('kemal', 0, -3.5, { expr: 'focused', look: 0, armL: [16, 10], armR: [60 + 20 * Math.sin(t * 3), -60], mouth: 0 }, { y: .6 }); assemblyFolk(t, put, false); },
      labels: [[s.at('Mustafa') - .2, s.t1, 'Mustafa Kemal — Ankara, 1920']] }),
    // 113 map: 1922
    s => mp({ v: [32, 39, 16], year: '1922', terr: [{ y: '1920', t: s.t0, fill: 'rgba(220,60,60,.5)', line: '#ffd0d0', pulse: true }], labels: [{ p: [33, 39.2], text: 'TURKEY', t: s.t0 + .4, size: 50 }], el: [{ type: 'cross', x: .5, y: .2, r: .06, t: s.at('dead') }, { type: 'text', text: 'Sèvres', x: .5, y: .2, size: 44, col: '#fff', stroke: PAL.ink, t: s.t0 + .2 }] }),
    // 114 host: two governments
    s => hs({ narr: false, el: [{ type: 'card', x: .3, y: .5, w: .34, h: .8, title: 'ANKARA', t: s.t0 + .2 }, { type: 'fig', look: 'kemal', x: .3, y: .86, h: .55, t: s.at('Ankara') }, { type: 'card', x: .7, y: .5, w: .34, h: .8, title: 'ISTANBUL', t: s.at('Istanbul') - .3 }, { type: 'fig', look: 'mehmed6', x: .7, y: .86, h: .52, t: s.at('Istanbul') }] }),
    // 115 the vote
    s => sc({ set: 'assembly', cam: [[3, 2.2, 5], [-1, 1.2, -2], 50], stage(t, put) { const up = t > s.at('abolished') - .4; put('kemal', 0, -3.5, { expr: 'proud', look: 0, armL: [16, 10], armR: [16, 10] }, { y: .6 }); assemblyFolk(t, put, up); }, labels: [[s.t0 + .2, s.t1, 'November 1, 1922']] }),
    // 116 the last sultan leaves
    s => sc({ set: 'harbor', mode: 'grey', cam: [[3, 1.6, 6], [-1, 1.4, -6], 46], keys: [[s.L(1)[0] - .5, [0, 3, 12], [0, 2, -12], 50, 0, 'cut']], stage(t, put) { dyn.warship.visible = true; dyn.boat.visible = true; const k = lin(t, s.t0, s.L(1)[0] - .5);
        if (t < s.L(1)[0] - .5) { put('mehmed6', -.5, 1 - k * 2.4, { expr: 'worried', look: 0, armL: [16, 10], armR: [16, 10], bob: Math.abs(Math.sin(t * 5)) * 4 }); put('sailor', 1, .4 - k * 2.2, { expr: 'neutral', look: -.3, armL: [16, 10], armR: [16, 10] }); }
        else { dyn.warship.position.x = X.harbor + 2 - lin(t, s.L(1)[0], s.t1) * 6; } }, labels: [[s.t0 + .2, s.L(1)[0], 'Mehmed VI — November 17, 1922']] }),
    // 117 real: the Assembly
    s => rl('assembly', 'The Grand National Assembly, Ankara', { fill: true }),
    // 118 the train
    s => sc({ set: 'station', cam: [[2, 1.6, 6.5], [-1, 1.4, -2], 46], keys: [[s.L(1)[0], [-2, 1.5, 3.4], [1, 1.4, -1], 42, 0, 'cut'], [s.L(2)[0], [6, 2.6, 12], [-4, 2, -4], 50, 0, 'cut']], stage(t, put) { station(t, put, s); },
      labels: [[s.at('Abdülmecid') - .2, s.L(2)[0], 'Abdülmecid II — March 1924']] }),
    // 119 host: one family
    s => hs({ el: [{ type: 'stamp', text: 'ONE FAMILY', x: .64, y: .25, size: 100, col: PAL.ink, t: s.t0 }, { type: 'count', to: 600, x: .64, y: .5, size: 120, post: ' YEARS', t: s.at('Six') - .2, dur: 1.2 }, { type: 'icon', name: 'tree', x: .64, y: .76, s: 1, t: s.at('tree') }] }),
    // 120 map: 600 years in fifteen seconds
    s => { const ys = ['1400', '1500', '1600', '1700', '1800', '1914', '1920'], tt = ys.map((_, i) => s.t0 + .2 + i * (s.t1 - s.t0 - 1) / ys.length);
      return mp({ v: [28, 38, 54], terr: ys.map((y, i) => ({ y, t: tt[i], d: .5, out: i < ys.length - 1 ? tt[i + 1] + .3 : null, od: .5 })), year: t => { let k = 0; tt.forEach((x, i) => { if (t >= x) k = i; }); return ['1400', '1500', '1600', '1683', '1800', '1914', '1922'][k]; } }); },
    // 121 the empty throne
    s => sc({ set: 'palace', mode: 'day', cam: [[0, 1.4, 7], [0, 1.0, -3], 44], keys: [[s.t1 - .1, [0, 1.1, 1.2], [0, .9, -3.3], 40, s.t1 - s.t0 - .2]], stage() {} }),
    // 122 host: the end
    s => hs({ el: [{ type: 'stamp', text: 'GONE', x: .64, y: .3, size: 130, col: PAL.ink, t: s.at('gone') }, { type: 'img', key: 'suleymaniye', x: .66, y: .6, h: .5, t: s.at('walk') - .2, cap: 'Istanbul' }] }),
  ];
}

// ---------------------------------------------------------------- staging helpers (3D)
function speaker(t, s, map) { for (const [k, who] of map) { const [a, b] = s.L(k); if (t >= a - .05 && t <= b + .1) return who; } return null; }
function shipsOnHill(t, t0, t1, put) {
  dyn.logs.visible = true;
  dyn.ships.forEach((sh, i) => { sh.visible = true; const u = lin(t, t0 - 2 + i * -.6, t1 + 3) ; const x = X.harbor + 1 + (u * 14 - i * 3.2), hx = (x - X.harbor - 8) / 7;
    sh.position.set(x, Math.max(0, 3.2 * (1 - hx * hx)) + .4, -3); sh.rotation.set(0, Math.PI / 2 * 0, -Math.atan(-2 * hx * 3.2 / 7) * .6); });
  ['jan', 'jan2', 'jan3'].forEach((n, i) => { const x = 6 + i * 1.6 + lin(t, t0, t1) * 2.4, hx = (x - 8) / 7; put(n, x, -1.4, { expr: 'focused', look: .6, armL: [70, -20], armR: [70, -20], lean: 14, bob: Math.abs(Math.sin(t * 7 + i)) * 6 }, { y: Math.max(0, 3.2 * (1 - hx * hx)) * .9 }); });
}
function devshirme(t, put, s, teaser) {
  const pick = teaser ? s.t0 + 1.2 : s.L(2)[0] + 1;
  put('official', -.9, -1.0, { expr: 'focused', look: .4, gazeX: .6, propR: 'scroll', armR: [60, -40], armL: [16, 10], blink: blinkAt(t, 16, [], 30) });
  put('jan', -2.0, -1.6, { expr: 'neutral', look: .3, propR: 'spear', armR: [30, -10], armL: [16, 10] });
  const boys = ['boy', 'boy2', 'boy3', 'boy4'];
  boys.forEach((n, i) => { const chosen = i === 1 && t > pick, k = chosen ? lin(t, pick, pick + 1.6) : 0;
    put(n, .4 + i * .7 - k * 1.6, -.9 + (i % 2) * .15 - k * .3, { expr: chosen ? 'worried' : 'neutral', look: -.3, gazeX: -.4, armL: [16, 10], armR: [16, 10], bob: k > 0 && k < 1 ? Math.abs(Math.sin(t * 7)) * 5 : 0, blink: blinkAt(t, 20 + i, [], 30) }); });
  put('mom', 3.4, -.6, { expr: t > pick ? 'worried' : 'neutral', look: -.4, gazeX: -.6, armL: t > pick ? [100, -150] : [16, 10], armR: t > pick ? [80, -60] : [16, 10], blink: blinkAt(t, 24, [pick], 30) });
}
function dream(t, put, s) {
  const lie = put('osman', .3, -1.6, { expr: 'neutral', blink: 1, armL: [16, 10], armR: [16, 10] }, { y: .38, shadow: false }); lie.mesh.rotation.z = Math.PI / 2; lie.caster.visible = false;
  put('edebali', 1.6, -.7, { expr: t > s.L(1)[0] ? 'smile' : 'neutral', look: -.4, gazeX: -.5, armL: [16, 10], armR: [16, 10], blink: blinkAt(t, 30, [], 30) });
  const mk = lin(t, s.L(2)[0], s.L(2)[0] + 2.6); dyn.dMoon.visible = t > s.L(2)[0] - .3;
  dyn.dMoon.position.set(lerp(X.house + 1.6, X.house - .6, S(mk)), lerp(2.3, 1.0, S(mk)) + Math.sin(mk * Math.PI) * .8, lerp(-.7, -1.6, mk)); dyn.dMoon.scale.setScalar(t > s.L(2)[0] + 2.6 ? Math.max(.01, 1 - lin(t, s.L(2)[0] + 2.6, s.L(2)[0] + 3)) : 1);
  const tk = S(lin(t, s.L(3)[0] + .3, s.L(3)[0] + 3)); dyn.dTree.visible = tk > 0; dyn.dTree.position.set(X.house - .6, .5, -1.6); dyn.dTree.scale.setScalar(Math.max(.01, tk * 1.15));
}
function drill(t, put, s) {
  const late = t > s.L(2)[0];
  if (!late) ['jan', 'jan2', 'jan3', 'jan4', 'jan5', 'boy'].forEach((n, i) => { const ph = Math.sin(t * 4 + (i % 3)); put(n, -3.4 + (i % 3) * 3.4 + (i > 2 ? 1.7 : 0), -2 + (i > 2 ? 1.8 : 0), { expr: 'focused', look: 0, propR: 'spear', armR: [40 + 50 * Math.max(0, ph), -30], armL: [30, -20], lean: 5 * ph, blink: blinkAt(t, 40 + i, [], 30) }); });
  else { put('official', -.8, -.8, { expr: 'proud', look: .3, armL: [16, 10], armR: [16, 10] }); put('jan', .9, -.6, { expr: 'smile', look: -.3, propR: 'spear', armR: [30, -10] }); }
  if (t > s.L(1)[0] && t < s.L(2)[0]) put('official', 0, -3.2, { expr: 'proud', look: 0, armL: [16, 10], armR: [16, 10] });
}
function cannonScene(t, put, s) {
  const k = lin(t, s.t0, s.L(2)[0]); dyn.cannon.visible = true; dyn.oxen.visible = true;
  dyn.cannon.position.set(X.walls - 3 + k * 2, 0, 4 - k * 1); dyn.oxen.position.set(k * 2, 0, -k);
  dyn.oxen.children.forEach((o, i) => o.position.y = Math.abs(Math.sin(t * 6 + i)) * .05);
  put('orban', -1.6 + k * 2, 6.4 - k, { expr: 'grin', look: .4, armL: [16, 10], armR: [100, -60] });
  if (t > s.L(2)[0]) { const fire = [s.at('shot') - .1]; dyn.flashOn = fire.some(f => t > f && t < f + .15); dyn.shake = Math.max(0, .25 - (t - fire[0]) * .4) * (t > fire[0] ? 1 : 0); }
}
function assault(t, put, s) {
  ['jan', 'jan2', 'jan3', 'jan4', 'jan5'].forEach((n, i) => { const k = lin(t, s.t0 + i * .2, s.t1); put(n, -3 + i * 1.4, 3 - k * 9, { expr: 'angry', look: 0, propR: i % 2 ? 'spear' : null, armR: [140, 10], armL: [50, -60], bob: Math.abs(Math.sin(t * 10 + i)) * 10, lean: 6 }); });
}
function race(t, put, s) {
  if (t < s.L(1)[0]) put('sultan', 0, -3.2, { expr: 'neutral', look: 0, blink: 1, armL: [16, 10], armR: [16, 10] }, { y: .3 });
  else if (t < s.L(2)[0]) ['prince', 'prince2', 'prince3'].forEach((n, i) => { const k = lin(t, s.L(1)[0], s.L(2)[0]); put(n, -4 + k * 6 - i * 1.2, -1 + i * .6, { expr: 'focused', look: .7, armL: [120, -60], armR: [120, -60], lean: 12, bob: Math.abs(Math.sin(t * 12 + i)) * 10 }); });
  else if (t < s.L(3)[0]) put('prince', 0, -3.2, { expr: 'proud', look: 0, armL: [16, 10], armR: [140, 10] }, { y: .3 });
  else { const k = lin(t, s.L(3)[0], s.t1); put('prince2', -1.6, -1.4, { expr: 'worried', look: .5, gazeX: .7, armL: [100, -120], armR: [16, 10], lean: -6 }); put('exec', 1.6 - k * 1.2, -.6, { expr: 'focused', look: -.5, propR: 'rope', armR: [50, -30], armL: [16, 10] }); put('exec2', 2.4 - k * 1.2, -1.4, { expr: 'focused', look: -.5, armL: [16, 10], armR: [16, 10] }); }
}
function mud(t, put, s) {
  dyn.mudCannons.visible = true; const late = t > s.L(1)[0] + .3;
  if (!late) { put('jan', -2.2, -.6, { expr: 'worried', look: .5, armL: [90, -20], armR: [90, -20], lean: 16, bob: Math.sin(t * 5) * 3 }, { y: -.15 }); put('jan2', -.6, .4, { expr: 'angry', look: .3, armL: [90, -20], armR: [90, -20], lean: 14 }, { y: -.15 }); }
  else ['jan', 'jan2', 'jan3', 'suleiman'].forEach((n, i) => { const k = lin(t, s.L(1)[0], s.t1); put(n, -2 + i * 1.2 + k * 3, 1 - i * .4, { expr: 'worried', look: .7, armL: [16, 10], armR: [16, 10], bob: Math.abs(Math.sin(t * 6 + i)) * 4 }); });
}
function hussars(t, put, s) {
  const ch = t > s.L(1)[0]; ['hussar', 'hussar2', 'hussar3'].forEach((n, i) => { const k = ch ? lin(t, s.L(1)[0] + i * .2, s.t1) : 0;
    const x = -9 + i * 2.6 + k * 8, z = -8 + k * 7 - i * .6, hx = (x + 6) / 16, hz = (z + 14) / 9, y = Math.max(0, 7 * (1 - hx * hx - hz * hz)) - 3;
    put(n, x, z, { expr: ch ? 'angry' : 'proud', look: .4, propR: 'spear', armR: [140, 10], armL: [40, -40], bob: ch ? Math.abs(Math.sin(t * 12 + i)) * 12 : 0, lean: ch ? 10 : 0 }, { y: Math.max(0, y) }); });
}
function tulips(t, put, s) {
  dyn.turtles.forEach((tu, i) => { tu.visible = true; const a = t * .25 + i * .9; tu.position.set(X.garden - 6 + i * 2 + Math.sin(a) * .4, 0, -.4 + Math.cos(a * 1.3) * .5 + (i % 2) * 1.4); tu.rotation.y = Math.sin(a) * .5 + Math.PI / 2; });
  put('sultan', -1.2, -2.6, { expr: 'smile', look: .3, gazeY: .6, armL: [16, 10], armR: [50, -40] }); put('hurrem', .4, -2.8, { expr: 'smile', look: -.2, gazeY: .6, armL: [16, 10], armR: [16, 10] }); put('kara', 1.8, -2.4, { expr: 'grin', look: -.4, armL: [16, 10], armR: [70, -60] });
}
function assemblyFolk(t, put, up) {
  ['deputy', 'deputy2', 'deputy3', 'deputy4', 'official', 'mob2'].forEach((n, i) => put(n, -4.4 + (i % 3) * 4.4 + (i > 2 ? 2.2 : 0), -1.2 + (i > 2 ? 1.8 : 0), { expr: up ? 'proud' : 'focused', look: 0, lookY: -.1, armL: [16, 10], armR: up && t > 0 ? [150, 10] : [16, 10], blink: blinkAt(t, 50 + i, [], 30) }));
}
function station(t, put, s) {
  const dep = t > s.L(2)[0] + 1, k = lin(t, s.L(2)[0] + 1, s.t1);
  dyn.train.position.x = X.station - k * k * 30;
  if (t < s.L(2)[0]) { put('caliph', 0, 1, { expr: 'worried', look: -.2, armL: [16, 10], armR: [16, 10] }, { y: .6 }); put('mom', -1, 1.2, { expr: 'worried', look: .2, armL: [16, 10], armR: [16, 10] }, { y: .6 }); put('boy2', -1.7, 1.3, { expr: 'worried', look: .3, armL: [16, 10], armR: [16, 10] }, { y: .6 }); put('deputy', 2.2, 1.4, { expr: 'neutral', look: -.4, armL: [16, 10], armR: [60, -40] }, { y: .6 }); }
  else put('deputy', 2.2, 1.4, { expr: 'neutral', look: -.3, armL: [16, 10], armR: [16, 10] }, { y: .6 });
}

// ---------------------------------------------------------------- the Golden Horn, drawn (shots 39/40)
function goldenHorn(g, t, W, H, s, part) {
  const u = (x, y) => [x * W, y * H];
  g.fillStyle = '#3a7ab8'; g.fillRect(0, 0, W, H);
  g.fillStyle = '#d8c89a'; g.strokeStyle = PAL.ink; g.lineWidth = 6;
  const land = pts => { g.beginPath(); pts.forEach(([x, y], i) => i ? g.lineTo(...u(x, y)) : g.moveTo(...u(x, y))); g.closePath(); g.fill(); g.stroke(); };
  land([[0, .55], [.18, .5], [.42, .52], [.62, .4], [.9, .33], [1, .3], [1, 1], [0, 1]]);                  // the old city (south)
  land([[.3, 0], [.38, .28], [.55, .3], [.78, .2], [1, .14], [1, 0]]);                                     // Galata (north)
  land([[0, 0], [.22, 0], [.2, .18], [.06, .32], [0, .34]]);                                                // the far shore
  // the city walls along the old city
  g.strokeStyle = '#8a6a4a'; g.lineWidth = 12; g.beginPath(); g.moveTo(...u(.02, .58)); g.lineTo(...u(.18, .53)); g.lineTo(...u(.42, .55)); g.lineTo(...u(.62, .43)); g.lineTo(...u(.9, .36)); g.stroke();
  txt(g, 'CONSTANTINOPLE', ...u(.55, .75), { size: 60, col: PAL.purple, stroke: '#fff', sw: .1 });
  txt(g, 'GALATA', ...u(.72, .1), { size: 40, col: PAL.ink, stroke: null, shadow: false });
  txt(g, 'GOLDEN HORN', ...u(.36, .4), { size: 38, col: '#fff', stroke: PAL.ink, sw: .12 });
  txt(g, 'BOSPHORUS', ...u(.93, .22), { size: 30, col: '#fff', stroke: PAL.ink, sw: .12 });
  // the chain across the mouth
  const ck = part ? 1 : S(lin(t, s.at('chain') - .2, s.at('chain') + .6));
  g.strokeStyle = '#2a2a32'; g.lineWidth = 10; g.setLineDash([16, 8]); g.beginPath(); g.moveTo(...u(.78, .21)); g.lineTo(...u(lerp(.78, .82, ck), lerp(.21, .37, ck))); g.stroke(); g.setLineDash([]);
  // Ottoman ships waiting outside
  for (let i = 0; i < 5; i++) { const [x, y] = u(.9 + (i % 2) * .04, .4 + i * .08); g.save(); g.translate(x, y); g.scale(.4, .4); g.strokeStyle = PAL.ink; g.lineWidth = 7; g.fillStyle = '#9a6a3a'; g.beginPath(); g.moveTo(-90, 0); g.lineTo(90, 0); g.lineTo(64, 40); g.lineTo(-64, 40); g.closePath(); g.fill(); g.stroke(); g.fillStyle = PAL.red; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, -80); g.lineTo(50, -40); g.closePath(); g.fill(); g.stroke(); g.restore(); }
  if (part) {   // the hill and the road over it
    const k = S(lin(t, s.at('hill') - .2, s.at('hill') + .8));
    g.strokeStyle = PAL.red; g.lineWidth = 12; g.setLineDash([22, 14]); g.beginPath(); g.moveTo(...u(.95, .2)); g.quadraticCurveTo(...u(.7, -.02), ...u(lerp(.95, .5, k), lerp(.2, .32, k))); g.stroke(); g.setLineDash([]);
    txt(g, '?!', ...u(.62, .14), { size: 90 * k + 1, col: PAL.red, sw: .1 });
  }
}

// ---------------------------------------------------------------- SETUP
function wordAt(t0, w, n = 1) {
  const norm = x => x.toLowerCase().replace(/[^a-z0-9]/g, ''), q = norm(w); let k = 0;
  for (const x of WORDS) if (x.start >= t0 - .05 && norm(x.word).startsWith(q) && (norm(x.word) === q || q.length >= 5) && ++k === n) return x.start;
  throw new Error('word not found after ' + t0.toFixed(1) + ': ' + w);
}
async function loadImg(src) { return await new Promise((ok) => { const im = new Image(); im.onload = () => ok(im); im.onerror = () => ok(null); im.src = src; }); }

export async function setup(ctx) {
  C = ctx; WORDS = ctx.words;
  DUR = Math.ceil((WORDS[WORDS.length - 1].end + 2.2) * FPS) / FPS;
  const src = await (await fetch(BASE + 'voice/script_src.txt')).text();
  const lines = (await (await fetch(BASE + 'voice/script.txt')).text()).split('\n').filter(l => l.trim());
  CHAPS = await (await fetch(BASE + 'voice/chapters_t.json')).json();
  const terr = await (await fetch(BASE + 'territories.json')).json();
  // line start/end times
  let wi = 0; LT = lines.map(l => { const n = l.split(/\s+/).filter(Boolean).length, a = WORDS[wi].start, b = WORDS[wi + n - 1].end; wi += n; return [a, b]; });
  // shot notes in order, with the index of the line that follows each
  const notes = []; let li = 0;
  for (const l of src.split('\n')) { const m = l.match(/^# (SCENE|MAP|HOST|REAL)\b(.*)/); if (m) { notes.push({ kind: m[1], desc: m[2].trim(), li }); continue; } if (!l.trim() || l.startsWith('#') || l.startsWith('==')) continue; li++; }
  const defs = makeShots();
  if (defs.length !== notes.length) throw new Error(`shot list ${defs.length} != notes ${notes.length}`);
  // images
  const meta = await (await fetch(BASE + 'assets/real/meta.json')).json().catch(() => ({}));
  const img = {}; for (const [k, m] of Object.entries(meta)) { const im = await loadImg(BASE + 'assets/real/' + m.file); if (im) img[k] = im; }
  const base = await loadImg(BASE + 'assets/map/base.jpg');
  for (let i = 0; i < notes.length; i++) {
    const n = notes[i], t0 = n.li < LT.length ? LT[n.li][0] - (i === 0 ? 0 : .12) : DUR, nx = notes[i + 1], t1 = nx ? (nx.li < LT.length ? LT[nx.li][0] - .12 : DUR) : DUR;
    if (!defs[i] || t1 - t0 < .05) continue;
    const s = { t0: i === 0 ? 0 : t0, t1, L: k => LT[n.li + k] || [t1, t1], text: k => lines[n.li + k], at: (w, k = 1) => wordAt(t0, w, k) };
    const sh = defs[i](s); sh.t0 = s.t0; sh.t1 = t1; sh.i = i; sh.desc = n.desc;
    const want = { SCENE: 'scene', MAP: 'map', HOST: 'host', REAL: 'real' }[n.kind];
    if (sh.k !== want && !(want === 'map' && sh.k === 'host') && !(want === 'real' && sh.k === 'map')) throw new Error(`shot ${i} is ${sh.k}, note says ${n.kind}`);
    if (sh.k === 'real' && !img[sh.key]) { Object.assign(sh, { k: 'host', el: [{ type: 'text', text: sh.cap.split(' — ')[0], x: .64, y: .5, size: 60, t: sh.t0 }] }); }
    if (sh.say) sh.say = sh.say.map(([k, who]) => ({ t0: s.L(k)[0], t1: s.L(k)[1] + .25, who, text: lines[n.li + k].replace(/^"|"$/g, '') }));
    SHOTS.push(sh);
  }
  for (let i = 1; i < SHOTS.length; i++) { const a = SHOTS[i - 1], b = SHOTS[i]; if (a.k === 'map' && b.k === 'map') { b.from = mapView(a, a.t1); b.glide = 1.1; } }
  for (const sh of SHOTS) if (sh.terr) for (const L of sh.terr) if (!L.polys && L.y && !terr[L.y]) throw new Error('no territory ' + L.y);
  initFlat({ W: ctx.W, H: ctx.H, env: ctx.env, img, terr, looks: LOOK, base });
  // 3D
  const { scene } = ctx; scene.background = new THREE.Color('#2a3048');
  buildPalace(scene); buildKafes(scene); buildVillage(scene); buildHouse(scene); buildCamp(scene); buildWalls(scene); buildHarbor(scene); buildDome(scene); buildGarden(scene); buildField(scene); buildBarracks(scene); buildStation(scene); buildAssembly(scene);
  for (const [k, l] of Object.entries(CAST)) cast[k] = new Toon(LOOK[l], scene);
  // camera: every scene shot cuts in on its first key
  const keys = [];
  for (const sh of SHOTS) { if (sh.k !== 'scene') continue; const x0 = X[sh.set];
    const [p, l, f] = sh.cam; keys.push({ t: sh.t0, move: 'cut', pos: [p[0] + x0, p[1], p[2]], look: [l[0] + x0, l[1], l[2]], fov: f, creep: .05, drift: .03 });
    for (const [t, p2, l2, f2, d, mv] of sh.keys || []) keys.push({ t: t + (d || 0), dur: d || 1, move: mv || 'glide', pos: [p2[0] + x0, p2[1], p2[2]], look: [l2[0] + x0, l2[1], l2[2]], fov: f2, creep: .05, drift: .03 }); }
  keys.sort((a, b) => a.t - b.t);
  dyn.cam = new CamPath(keys, { fps: FPS, creep: .05, drift: .03 });
  window.__shots = SHOTS.map(s => [s.i, s.k, s.set || s.key || '', +s.t0.toFixed(2), +s.t1.toFixed(2), (s.el || []).filter(e => e.type === 'img').map(e => e.key)]);
}

// ---------------------------------------------------------------- PER FRAME
const GRADE = { palace: [1.04, 1, .96], kafes: [.98, .98, 1.04], village: [1.02, 1.02, .97], house: [.96, .98, 1.06], camp: [1.05, 1, .94], walls: [1.02, 1.01, .98], harbor: [1.04, 1, .96], dome: [1.04, 1.0, .95], garden: [.96, .98, 1.06], field: [1.0, 1.0, 1.0], barracks: [1.02, 1.01, .98], station: [.99, 1, 1.02], assembly: [1.03, 1.0, .96] };
function shotAt(t) { let lo = 0; for (let i = 0; i < SHOTS.length; i++) if (SHOTS[i].t0 <= t) lo = i; return SHOTS[lo]; }
function cardAt(t) { for (const c of CHAPS) if (c.n > 0 && t >= c.t && t < c.t + 1.5) return c; return null; }

export function frame(t, ctx) {
  const card = cardAt(t); dyn.card = card;
  const sh = shotAt(t); dyn.sh = sh;
  if (card || sh.k !== 'scene') return { skip3d: true, bg: '#000', captions: false };
  const { cam } = ctx, where = sh.set;
  dyn.cam.apply(cam, t);
  if (dyn.shake) { cam.position.x += (Math.random() - .5) * dyn.shake; cam.position.y += (Math.random() - .5) * dyn.shake; }
  dyn.shake = 0; dyn.flashOn = false;
  for (const k of Object.keys(sets)) sets[k].g.visible = k === where;
  for (const [k, L] of Object.entries(dyn.rigs)) L.visible = k === where;
  for (const c of Object.values(cast)) { c.hide(); c.mesh.rotation.z = 0; c.mat.opacity = 1; }
  // per-shot defaults of the movable props
  dyn.coffins.visible = false; dyn.scroll.visible = false; dyn.rubble.visible = false; dyn.wallOuter.position.y = 0; dyn.wallOuter.rotation.x = 0;
  dyn.cannon.visible = false; dyn.oxen.visible = false; dyn.bigCannon.visible = false; dyn.tunnel.visible = false; dyn.desk.visible = false;
  dyn.logs.visible = false; dyn.ships.forEach(s => s.visible = false); dyn.warship.visible = false; dyn.boat.visible = false; dyn.chain.visible = false;
  dyn.dMoon.visible = false; dyn.dTree.visible = false; dyn.mudCannons.visible = false; dyn.trench.visible = false; dyn.pots.forEach(p => { p.visible = true; p.rotation.z = 0; p.position.y = 0; });
  dyn.bSmoke.forEach(b => b.material.opacity = 0); dyn.turtles.forEach(x => x.visible = false); dyn.fire3 = false;
  const mode = sh.mode || 'day';
  if (where === 'palace') { const night = mode === 'night', dusk = mode === 'dusk'; dyn.palHemi.intensity = night ? .45 : dusk ? .9 : 1.25; dyn.palHemi.color.set(night ? '#7a80c0' : '#ffe6c8'); dyn.palKey.intensity = night ? .4 : 2.2; dyn.palMoon.intensity = night ? 2.4 : 0; dyn.palLamps.forEach(k => { k.flicker(t); k.light.intensity = night ? 3.5 : 1.2; }); }
  if (where === 'camp') { const n = mode === 'night', d = mode === 'dusk', v = mode === 'vienna'; dyn.campSky.visible = mode === 'day' || d; dyn.campSkyN.visible = n; dyn.campSkyV.visible = v;
    dyn.campHemi.intensity = n ? .5 : d ? 1.0 : 1.35; dyn.campHemi.color.set(n ? '#7a80c0' : d ? '#ffb898' : '#fff0e0'); dyn.campKey.intensity = n ? .3 : d ? 1.8 : 2.6; dyn.campKey.color.set(d || v ? '#ffb880' : '#fff0d8');
    dyn.fire.scale.y = 1 + .2 * Math.sin(t * 23); dyn.fireL.intensity = 3 + Math.sin(t * 17); dyn.flags.forEach((f, i) => f.rotation.y = Math.sin(t * 3 + i) * .3); }
  if (where === 'harbor') { const g2 = mode === 'grey'; dyn.hbSky.visible = !g2; dyn.hbSkyG.visible = g2; dyn.hbHemi.color.set(g2 ? '#c8d0dc' : mode === 'morning' ? '#fff0e0' : '#ffe4c8'); dyn.hbKey.intensity = g2 ? 1.2 : 2.6; dyn.water.material.map.offset.set(t * .01, t * .004); dyn.hbWall.visible = mode === 'morning'; }
  if (where === 'field') { const r = mode === 'rain', e = mode === 'eve', tr = mode === 'trench'; dyn.fSkyRain.visible = r; dyn.fSkyEve.visible = e; dyn.fSkyDay.visible = tr; dyn.fHill.visible = e;
    dyn.fGround.material = r ? dyn.fMud : tr ? dyn.fSand : dyn.fGreen; dyn.trench.visible = tr; dyn.fHemi.intensity = r ? 1.25 : 1.4; dyn.fKey.intensity = r ? 1.4 : e ? 2.2 : 3; dyn.fKey.color.set(e ? '#ffc890' : '#fff0d8'); }
  if (where === 'garden') { dyn.lanterns.forEach(k => k.flicker(t)); }
  if (where === 'kafes') dyn.kLamp.flicker(t);
  if (where === 'dome') dyn.domeLamps.forEach(k => k.flicker(t));
  if (where === 'barracks') dyn.pots.forEach(p => p.visible = false);
  const tint = [1, 1, 1].map((v, i) => v / GRADE[where][i]);
  const x0 = X[where]; dyn.heads = {};
  const put = (name, x, z, p, { y = 0, scale = 1, shadow = true } = {}) => {
    const c = cast[name]; c.show(); c.place(x0 + x, y, z, cam, tint, scale, 0);
    c.draw({ shade: '#e2d8e4', lit: -1, blink: p.blink ?? blinkAt(t, (name.length * 7) % 13 + 1, [], 30), ...p });
    c.castFrom(cam.position); if (!shadow) c.caster.visible = false;
    dyn.heads[name] = c.toWorld(0, 120); dyn.heads[name.replace(/\d+$/, '')] ||= dyn.heads[name];
    return c;
  };
  if (sh.stage) sh.stage(t, put, sh);
  dyn.flash.visible = !!dyn.flashOn; if (dyn.flashOn) dyn.flash.position.set(dyn.cannon.position.x + 3, 1, dyn.cannon.position.z - 3);
  if (dyn.fire3) dyn.shake = .18;
  const look = { sat: 1.1, lift: [.05, .05, .07], bloom: .45, vignette: .26, tint: GRADE[where], captions: false };
  if (dyn.flashOn || dyn.fire3) look.flash = .5;
  return look;
}

// ---------------------------------------------------------------- 2D on top
const proj = p => { if (!p) return null; const v = p.clone().project(C.cam); return v.z > 1 ? null : [(v.x + 1) / 2 * C.W, (1 - v.y) / 2 * C.H]; };
function rain(g, t) { g.save(); g.strokeStyle = 'rgba(210,220,240,.55)'; g.lineWidth = 2.5; const R = rng(Math.floor(t * 24)); g.beginPath();
  for (let i = 0; i < 260; i++) { const x = R() * C.W, y = R() * C.H; g.moveTo(x, y); g.lineTo(x - 10, y + 42); } g.stroke(); g.fillStyle = 'rgba(60,70,90,.12)'; g.fillRect(0, 0, C.W, C.H); g.restore(); }
function bubble(g, text, x, y, k = 1) {
  g.save(); g.translate(x, y); g.scale(k, k); g.font = '800 40px Poppins, sans-serif'; const words = text.split(' '), lines2 = []; let cur = '';
  for (const w of words) { const tr = cur ? cur + ' ' + w : w; if (g.measureText(tr).width > 640 && cur) { lines2.push(cur); cur = w; } else cur = tr; } lines2.push(cur);
  const w = Math.max(...lines2.map(l => g.measureText(l).width)) + 64, h = lines2.length * 52 + 36;
  g.fillStyle = '#fffaf0'; g.strokeStyle = PAL.ink; g.lineWidth = 6; g.beginPath(); g.roundRect(-w / 2, -h, w, h, 28); g.fill(); g.stroke();
  g.beginPath(); g.moveTo(-18, -3); g.lineTo(0, 30); g.lineTo(18, -3); g.fill(); g.stroke();
  lines2.forEach((l, i) => txt(g, l, 0, -h + 44 + i * 52, { size: 40, col: PAL.ink, stroke: null, shadow: false }));
  g.restore();
}
function lowerThird(g, text, a) {
  const H = C.H; g.save(); g.globalAlpha = a; g.font = '800 38px Poppins, sans-serif'; const tw = g.measureText(text).width;
  g.fillStyle = 'rgba(24,16,32,.78)'; g.beginPath(); g.roundRect(48, H - 132, tw + 60, 76, 14); g.fill(); g.fillStyle = PAL.gold; g.fillRect(48, H - 132, 10, 76);
  txt(g, text, 84, H - 94, { size: 38, col: '#fff6e0', stroke: null, align: 'left', shadow: false }); g.restore();
}
export function overlay(g, t, ctx) {
  const card = dyn.card, sh = dyn.sh;
  if (card) { drawCard(g, t, card, card.t, 1.5); return; }
  if (sh.k === 'map') drawMap(g, t, sh);
  else if (sh.k === 'host') drawHost(g, t, sh);
  else if (sh.k === 'real') drawReal(g, t, sh);
  else {
    for (const sy of sh.say || []) if (t >= sy.t0 && t <= sy.t1) { const h = sy.who === 'door' ? null : proj(dyn.heads[sy.who]); const [x, y] = h ? [Math.min(C.W - 380, Math.max(380, h[0])), Math.max(260, h[1] - 150)] : [C.W * .72, C.H * .3]; bubble(g, sy.text, x, y, backOut(lin(t, sy.t0, sy.t0 + .25))); }
    for (const [a, b, text] of sh.labels || []) if (t >= a && t <= b) lowerThird(g, text, lin(t, a, a + .3) * (1 - lin(t, b - .3, b)));
    if (sh.quote && t >= sh.quote[0]) { const a = lin(t, sh.quote[0], sh.quote[0] + .4); g.save(); g.globalAlpha = a; g.fillStyle = 'rgba(24,16,32,.7)'; g.fillRect(0, C.H * .72, C.W, C.H * .2); g.restore();
      const q = sh.quote[2], cut = q.lastIndexOf(' ', q.length / 2 + 6); txt(g, q.slice(0, cut), C.W / 2, C.H * .79, { size: 44, col: '#fff6e0', stroke: null, alpha: a }); txt(g, q.slice(cut + 1), C.W / 2, C.H * .85, { size: 44, col: '#fff6e0', stroke: null, alpha: a }); }
    if (sh.set === 'field' && sh.mode === 'rain') rain(g, t);
    if (sh.el) drawElsScene(g, t, sh.el);
  }
}
import { drawEls as drawElsScene } from './flat.js';
