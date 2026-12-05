// Being buff has 3 secret advantages (English). A cut on every phrase (the user, Dec 2026: "her seste fotoğraf, çok akıcı").
// Hook: he opens a pickle jar and the jar explodes. 01 the human jar opener (the whole building queues at his door),
// 02 the free moving truck (the couch in one hand, the fridge in the other), 03 nobody argues (a line cutter walks to the
// back), reversal: one weakness, a tiny spider; he screams on the table and his little sister takes it outside.
// Look: the approved bright reference toon look (REF_LOOK + toonify). Sets: KITCHEN + HALL (x 0), STREET (x 100), STORE (x 200).
import * as THREE from 'three';
import { stoneTex, woodTex, painted, flat, rng, D, shade } from '/engine/src/paint.js';
import { Toon, flap, blinkAt } from '/engine/src/toon.js';
import { toonify, REF_LOOK } from '/engine/src/toonworld.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { Smoke } from '/engine/src/fx.js';

export const NAME = 'buff-en';
export const FPS = 30;
export let DUR = 42;
export const CUES = [];
export let CUTS = [];
export const CAPTION = { font: '"Poppins", "Arial Black", sans-serif', size: 60, weight: 800, stroke: .13, shadow: .25, y: .7, mode: 'phrase', maxChars: 22 };

const S = smoother;
const lin = (t, a, b) => Math.max(0, Math.min(1, (t - a) / (b - a)));
const lerp = (a, b, k) => a + (b - a) * k;
const V = (...a) => new THREE.Vector3(...a);
const HDR = (r, g, b) => new THREE.Color().setRGB(r, g, b);
const backOut = x => x <= 0 ? 0 : x >= 1 ? 1 : 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2;

let C, W, T;
const cast = {}, sets = {}, dyn = {};
const KX = 0, SX = 100, GX = 200;
const RIM = { color: '#ffd8a0', a: .75, w: .36 };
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
const glowPlane = (g, w2, h2, x, y, z, map, k = 1.25, ry = 0) => { const m = plane(g, w2, h2, x, y, z, new THREE.MeshBasicMaterial({ map, color: HDR(k, k, k) }), ry); m.layers.set(1); m.userData.noShadow = true; return m; };
function spot(L, col, k, pos, tgt, ang = .6, size = 2048) {
  const s = new THREE.SpotLight(col, k / 10, 0, ang, .6, 0); s.position.set(...pos); s.target.position.set(...tgt);
  s.castShadow = true; s.shadow.mapSize.set(size, size); s.shadow.bias = -.0004; s.shadow.normalBias = .02; s.shadow.radius = 3; L.add(s); L.add(s.target); return s;
}
const rigOf = (scene, name) => { const L = new THREE.Group(); scene.add(L); (dyn.rigs ||= {})[name] = L; return L; };
function rig(scene, name, X, { hemi = ['#fff0dc', '#7a5a48', 1.5], key = ['#ffe4c0', 22], fill = '#cfe0ff', rim = '#ffe2b8' } = {}) {
  const L = rigOf(scene, name); L.add(new THREE.HemisphereLight(...hemi));
  spot(L, key[0], key[1], [X + 1.2, 3.3, 3.0], [X - .2, .5, -1.4], .9);
  spot(L, fill, 9, [X - 3.0, 2.6, 3.0], [X, .8, -1.4], .8, 1024);
  spot(L, rim, 14, [X - .5, 2.8, -1.0], [X + .3, 1.2, .5], .9, 1024);          // the back / rim light of the polished look
  return L;
}

// ---------------------------------------------------------------- painted textures
function textTex(lines, w, h, bg, fg, font = 800, border = null) {
  const [c, g] = cvs(w, h); g.fillStyle = bg; g.fillRect(0, 0, w, h);
  if (border) { g.strokeStyle = border; g.lineWidth = h * .06; g.strokeRect(h * .05, h * .05, w - h * .1, h - h * .1); }
  g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle';
  lines.forEach(([s, size, y, col], i) => { g.fillStyle = col || fg; g.font = `${font} ${size}px Poppins, sans-serif`; g.fillText(s, w / 2, y); });
  return ctex(c);
}
function rugTex(base = '#3a9a9a') {
  const [c, g] = cvs(512, 256); g.fillStyle = base; g.fillRect(0, 0, 512, 256);
  g.strokeStyle = '#f4e0a0'; g.lineWidth = 10; g.strokeRect(20, 20, 472, 216); g.lineWidth = 4; g.strokeRect(44, 44, 424, 168);
  g.fillStyle = '#f4e0a0'; for (let x = 80; x < 460; x += 60) { g.beginPath(); g.moveTo(x, 104); g.lineTo(x + 20, 128); g.lineTo(x, 152); g.lineTo(x - 20, 128); g.closePath(); g.fill(); }
  return ctex(c);
}
function pictureTex(sky = '#9ad0e8', seed = 1) {
  const [c, g] = cvs(256, 200); g.fillStyle = sky; g.fillRect(0, 0, 256, 200); g.fillStyle = '#7ac07a'; g.fillRect(0, 130, 256, 70);
  const R = rng(seed); g.fillStyle = '#4a9a5a'; for (let i = 0; i < 3; i++) { g.beginPath(); g.arc(40 + R() * 180, 130, 30 + R() * 20, Math.PI, 0); g.fill(); }
  g.fillStyle = '#fff4c8'; g.beginPath(); g.arc(200, 50, 20, 0, 6.29); g.fill();
  g.strokeStyle = '#a8703a'; g.lineWidth = 18; g.strokeRect(9, 9, 238, 182); return ctex(c);
}

function tileTex(a = '#f4ecd8', b = '#7ac8c0', rep = [8, 6]) {      // a checker floor
  const [c, g] = cvs(256, 256); g.fillStyle = a; g.fillRect(0, 0, 256, 256); g.fillStyle = b; g.fillRect(0, 0, 128, 128); g.fillRect(128, 128, 128, 128);
  g.strokeStyle = 'rgba(0,0,0,.08)'; g.lineWidth = 3; g.strokeRect(0, 0, 256, 256); return ctex(c, rep);
}
function backsplashTex() {
  const [c, g] = cvs(256, 128); g.fillStyle = '#ffffff'; g.fillRect(0, 0, 256, 128); g.strokeStyle = '#cfe4e4'; g.lineWidth = 4;
  for (let y = 0; y <= 128; y += 32) { g.beginPath(); g.moveTo(0, y); g.lineTo(256, y); g.stroke(); }
  for (let y = 0; y < 128; y += 32) for (let x = (y / 32) % 2 ? 32 : 0; x <= 256; x += 64) { g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + 32); g.stroke(); }
  return ctex(c, [8, 1]);
}
function shelfTex(seed = 3) {                                   // a supermarket shelf face: rows of colourful packs
  const [c, g] = cvs(512, 512); g.fillStyle = '#f4f4f0'; g.fillRect(0, 0, 512, 512); const R = rng(seed);
  const cols = ['#e8483a', '#f4c040', '#3a9ae8', '#3ab87a', '#ff8ab0', '#8a6ad8', '#ff9a3a', '#ffffff'];
  for (let r = 0; r < 4; r++) { const y0 = r * 128; g.fillStyle = '#c8ccd4'; g.fillRect(0, y0 + 112, 512, 16); let x = 6;
    while (x < 500) { const w = 26 + R() * 34, h = 60 + R() * 44; g.fillStyle = cols[Math.floor(R() * cols.length)]; g.fillRect(x, y0 + 112 - h, w, h);
      g.fillStyle = 'rgba(255,255,255,.55)'; g.fillRect(x + 4, y0 + 112 - h + 10, w - 8, 10); g.strokeStyle = 'rgba(0,0,0,.25)'; g.lineWidth = 2; g.strokeRect(x, y0 + 112 - h, w, h); x += w + 4; } }
  return ctex(c);
}
function brickTex() { return painted(stoneTex({ base: '#efe2c8', seam: '#d4c4a4', bw: 128, bh: 48, rep: [12, 6] })); }

// ---------------------------------------------------------------- KITCHEN (x 0): yellow walls, mint cabinets; the door to the hall
const DOOR = { x: KX + 1.55, z: -2.4 };
const TABLE = V(KX - .35, .76, -.55);
const HALL = [V(DOOR.x, 0, -3.0), V(DOOR.x + .1, 0, -3.75), V(DOOR.x - .1, 0, -4.5), V(DOOR.x + .05, 0, -5.25)];
function buildKitchen(scene) {
  const X = KX, g = new THREE.Group(); scene.add(g);
  box(g, 12, .1, 10, X, -.05, 1, painted(tileTex()));
  const wall = flat('#f8e8b4'), trim = flat('#fbf6ea');
  const dw = 1.0, dh = 2.15, lw = (DOOR.x - dw / 2) - (X - 6), rw = (X + 6) - (DOOR.x + dw / 2);
  box(g, lw, 3.4, .12, X - 6 + lw / 2, 1.7, DOOR.z, wall); box(g, rw, 3.4, .12, DOOR.x + dw / 2 + rw / 2, 1.7, DOOR.z, wall); box(g, dw, 3.4 - dh, .12, DOOR.x, dh + (3.4 - dh) / 2, DOOR.z, wall);
  for (const s of [-1, 1]) plane(g, 10, 3.4, X + s * 3.9, 1.7, 1, wall, -s * Math.PI / 2);
  box(g, 12, .2, 10, X, 3.4, 1, flat('#fbf6ea'));
  for (const s of [-1, 1]) box(g, .08, dh, .18, DOOR.x + s * (dw / 2 + .04), dh / 2, DOOR.z, trim); box(g, dw + .16, .08, .18, DOOR.x, dh + .04, DOOR.z, trim);
  dyn.door = new THREE.Group(); g.add(dyn.door); dyn.door.position.set(DOOR.x + dw / 2, 0, DOOR.z - .02);
  box(dyn.door, dw - .04, dh - .04, .05, -(dw - .04) / 2, (dh - .04) / 2, 0, flat('#4a8ad0')); ball(dyn.door, .035, -(dw - .14), 1.0, .05, flat('#e8c040'));
  // the hall behind the door: a lit corridor with a runner, where the neighbours queue
  box(g, 2.0, .1, 4.2, DOOR.x, -.04, DOOR.z - 2.1, flat('#c8a07a')); box(g, .7, .01, 4.0, DOOR.x, .02, DOOR.z - 2.1, flat('#c8383a'));
  for (const s of [-1, 1]) box(g, .1, 3.0, 4.2, DOOR.x + s * 1.0, 1.5, DOOR.z - 2.1, flat('#d8e8f4'));
  box(g, 2.0, 3.0, .1, DOOR.x, 1.5, DOOR.z - 4.2, flat('#c8dcec')); box(g, 2.0, .1, 4.2, DOOR.x, 3.0, DOOR.z - 2.1, flat('#f4f4f4'));
  for (const dz of [-1.2, -3.0]) lamp(g, new THREE.SphereGeometry(.1, 12, 8), DOOR.x, 2.9, DOOR.z + dz, HDR(3, 2.8, 2.4));
  // counters, sink, window, upper cabinets, the fridge
  const mint = flat('#6ac4aa'), top = flat('#fbf8f2');
  box(g, 4.2, .9, .62, X - 1.3, .45, DOOR.z + .32, mint); box(g, 4.3, .05, .68, X - 1.3, .925, DOOR.z + .34, top);
  for (let i = 0; i < 6; i++) { box(g, .62, .78, .02, X - 3.0 + i * .68, .45, DOOR.z + .64, flat(shade('#6ac4aa', 1.06))); box(g, .14, .03, .03, X - 3.0 + i * .68, .76, DOOR.z + .66, flat('#e8c040')); }
  plane(g, 4.3, .6, X - 1.3, 1.25, DOOR.z + .07, painted(backsplashTex()));
  box(g, .6, .06, .4, X - 1.6, .94, DOOR.z + .32, flat('#c8d0dc')); cyl(g, .02, .02, .35, X - 1.6, 1.1, DOOR.z + .14, flat('#c8d0dc'), [0, 0, 0], 8);
  box(g, 1.3, 1.0, .06, X - 1.6, 2.05, DOOR.z + .07, trim); glowPlane(g, 1.15, .86, X - 1.6, 2.05, DOOR.z + .11, textTex([], 8, 8, '#bfe6ff', '#000'), 1.0); box(g, .04, .86, .04, X - 1.6, 2.05, DOOR.z + .13, trim);
  for (let i = 0; i < 3; i++) { cyl(g, .07, .05, .12, X - 2.0 + i * .4, 1.62, DOOR.z + .2, flat('#e8643a'), [0, 0, 0], 12); ball(g, .1, X - 2.0 + i * .4, 1.76, DOOR.z + .2, flat('#3a9a4a'), [1, .8, 1]); }
  box(g, 1.3, .1, .2, X - 1.6, 1.56, DOOR.z + .17, trim);
  for (const dx of [-2.95, -.35]) { box(g, 1.0, .8, .36, X + dx, 2.4, DOOR.z + .2, mint); box(g, .03, .7, .02, X + dx, 2.4, DOOR.z + .39, flat(shade('#6ac4aa', .8))); }
  const fr = flat('#eef4fa'); box(g, .85, 2.0, .7, X - 3.4, 1.0, DOOR.z + .38, fr); box(g, .85, .02, .02, X - 3.4, 1.35, DOOR.z + .74, flat('#b8c4d0')); box(g, .04, .5, .05, X - 3.08, 1.65, DOOR.z + .76, flat('#9aa8b8')); box(g, .04, .4, .05, X - 3.08, 1.0, DOOR.z + .76, flat('#9aa8b8'));
  for (const [dx, dy, col] of [[-.2, 1.75, '#ff8ab0'], [.15, 1.6, '#f4c040'], [-.1, 1.2, '#3a9ae8']]) box(g, .14, .14, .02, X - 3.4 + dx, dy, DOOR.z + .74, flat(col));
  // a jar shelf on the wall right of the door, a clock, a picture, a pendant
  box(g, 1.0, .04, .22, DOOR.x + 1.15, 1.6, DOOR.z + .12, flat('#a8703a'));
  for (let i = 0; i < 4; i++) { const m = cyl(g, .07, .07, .17, DOOR.x + .78 + i * .25, 1.71, DOOR.z + .14, new THREE.MeshLambertMaterial({ color: ['#6aa84a', '#c8304a', '#c88a3a', '#f4c040'][i] }), [0, 0, 0], 14); cyl(g, .075, .075, .04, m.position.x, 1.81, m.position.z, flat('#e8483a'), [0, 0, 0], 14); }
  cyl(g, .22, .22, .04, DOOR.x + 1.15, 2.3, DOOR.z + .08, flat('#fbf8f2'), [Math.PI / 2, 0, 0], 28); cyl(g, .24, .24, .03, DOOR.x + 1.15, 2.3, DOOR.z + .07, flat('#e8483a'), [Math.PI / 2, 0, 0], 28);
  box(g, .02, .14, .02, DOOR.x + 1.15, 2.35, DOOR.z + .12, flat('#2a2a34')); box(g, .1, .02, .02, DOOR.x + 1.2, 2.3, DOOR.z + .12, flat('#2a2a34'));
  plane(g, .6, .46, X + .45, 2.0, DOOR.z + .07, painted(pictureTex('#ffd0a0', 4)));
  // the round table, two chairs, a fruit bowl
  cyl(g, .62, .62, .05, TABLE.x, TABLE.y - .025, TABLE.z, flat('#d8b07a'), [0, 0, 0], 40); cyl(g, .06, .06, .72, TABLE.x, .36, TABLE.z, flat('#8a5a34')); cyl(g, .3, .32, .03, TABLE.x, .015, TABLE.z, flat('#8a5a34'));
  for (const dx of [.85]) { box(g, .42, .05, .42, TABLE.x + dx, .47, TABLE.z - .1, flat('#3a9ae8')); box(g, .42, .5, .05, TABLE.x + dx, .72, TABLE.z - .3, flat('#3a9ae8')); for (const [a, b] of [[-.18, -.18], [.18, -.18], [-.18, .18], [.18, .18]]) box(g, .04, .47, .04, TABLE.x + dx + a, .235, TABLE.z - .1 + b, flat('#2a6ab8')); }
  cyl(g, .16, .1, .08, TABLE.x + .25, TABLE.y + .04, TABLE.z + .1, flat('#3a9ae8'), [0, 0, 0], 20);
  for (const [dx, col] of [[-.05, '#e8483a'], [.06, '#f4c040'], [0, '#ff9a3a']]) ball(g, .055, TABLE.x + .25 + dx, TABLE.y + .1, TABLE.z + .1 + dx, flat(col));
  // the pickle jar (in his hand, then exploding), the flying pickles
  dyn.jar = new THREE.Group(); g.add(dyn.jar);
  cyl(dyn.jar, .075, .075, .19, 0, 0, 0, new THREE.MeshLambertMaterial({ color: '#cfeaff', transparent: true, opacity: .55 }), [0, 0, 0], 18);
  cyl(dyn.jar, .065, .065, .15, 0, -.015, 0, flat('#7ab84a'), [0, 0, 0], 14); cyl(dyn.jar, .08, .08, .05, 0, .11, 0, flat('#e8483a'), [0, 0, 0], 18);
  dyn.pickles = []; const R = rng(5);
  for (let i = 0; i < 7; i++) { const m = new THREE.Group(); g.add(m); const b = ball(m, .03, 0, 0, 0, flat(i % 2 ? '#6aa84a' : '#7ab84a'), [1, 2.4, 1]); m.visible = false;
    const a = R() * 6.28; dyn.pickles.push({ m, v: [Math.cos(a) * (.8 + R() * .8), 1.6 + R() * 1.6, Math.sin(a) * .6 + .5], spin: [(R() - .5) * 18, (R() - .5) * 18, (R() - .5) * 18] }); }
  // the tiny spider (on the floor), drawn small and leggy
  dyn.spider = new THREE.Group(); g.add(dyn.spider); const blk = flat('#1e1a26');
  ball(dyn.spider, .03, 0, .04, 0, blk); ball(dyn.spider, .02, 0, .045, .035, blk);
  for (const s of [-1, 1]) for (let k = 0; k < 4; k++) { const leg = cyl(dyn.spider, .004, .004, .09, s * .045, .03, -.03 + k * .025, blk, [0, 0, s * 1.0], 5); leg.rotation.y = (k - 1.5) * .4 * s; }
  for (const s of [-1, 1]) ball(dyn.spider, .006, s * .008, .055, .052, flat('#ffffff'));
  dyn.spider.position.set(TABLE.x + .9, 0, TABLE.z + .55); dyn.spider.scale.setScalar(1.4);
  rig(scene, 'kit', X, { hemi: ['#fff8ec', '#9a8a70', 1.85], key: ['#fff2e0', 18], fill: '#d8e6ff' });
  sets.kit = { g }; shadows(g);
}

// ---------------------------------------------------------------- STREET (x 100): cream stone house, the moving truck
const TRUCK = V(SX + 1.9, 0, -2.0), COUCH = V(SX - 2.2, 0, -1.1), FRIDGE = V(SX - 3.25, 0, -1.45);
function buildStreet(scene) {
  const X = SX, g = new THREE.Group(); scene.add(g);
  box(g, 16, .1, 10, X, -.05, 1, painted(stoneTex({ base: '#9a9aa2', seam: '#7a7a82', bw: 256, bh: 256, rep: [6, 4] })));
  box(g, 16, .12, 2.2, X, .02, -2.3, painted(stoneTex({ base: '#e4d8c4', seam: '#c4b4a0', bw: 128, bh: 128, rep: [10, 2] })));
  const WZ = -3.4; box(g, 16, 6, .2, X, 3.0, WZ - .1, brickTex());
  for (const dx of [-3.4, -1.6, .2]) for (const y of [1.6, 3.6]) { box(g, .9, 1.2, .1, X + dx, y, WZ + .02, flat('#fbf6ea')); glowPlane(g, .76, 1.06, X + dx, y, WZ + .08, textTex([], 8, 8, '#bfe0f0', '#000'), 1.0);
    box(g, .04, 1.06, .04, X + dx, y, WZ + .1, flat('#fbf6ea')); box(g, 1.1, .08, .2, X + dx, y - .64, WZ + .1, flat('#fbf6ea'));
    for (let i = 0; i < 4; i++) ball(g, .07, X + dx - .3 + i * .2, y - .55, WZ + .15, flat(['#e8483a', '#f4c040', '#ff8ab0', '#8a6ad8'][i])); }
  box(g, 1.1, 2.3, .1, X - 2.5, 1.15, WZ + .02, flat('#3a8ab8')); box(g, 1.4, .1, .6, X - 2.5, .06, WZ + .3, flat('#c4b8a8')); ball(g, .04, X - 2.1, 1.1, WZ + .1, flat('#e8c040'));
  // a tree, a lamp post
  cyl(g, .1, .14, 2.2, X - 4.3, 1.1, -2.2, flat('#7a4a2a'), [0, 0, 0], 10); for (const [dx, dy, r] of [[0, 2.6, .8], [-.4, 2.3, .55], [.45, 2.35, .6]]) ball(g, r, X - 4.3 + dx, dy, -2.2, flat('#4aa85a'), [1, .85, .8]);
  cyl(g, .05, .07, 3.2, X + .4, 1.6, -1.6, flat('#2a2a34'), [0, 0, 0], 10); lamp(g, new THREE.SphereGeometry(.14, 14, 10), X + .4, 3.25, -1.6, HDR(2.2, 2.0, 1.6));
  // the moving truck, side on: a blue cab, a white box with an orange stripe and a big sign
  const tg = new THREE.Group(); g.add(tg); tg.position.copy(TRUCK);
  const white = flat('#f6f4ee'), blue = flat('#3a7ad8'), tyre = flat('#1e1e24'), chrome = flat('#d8dce4');
  box(tg, 3.2, 2.0, 1.6, -.2, 1.35, 0, white); box(tg, 3.2, .3, 1.62, -.2, .9, 0, flat('#ff8a3a'));
  plane(tg, 2.6, .9, -.2, 1.75, .81, painted(textTex([['MOVING', 150, 120, '#ff7a2a'], ['DAY!', 90, 220, '#3a7ad8']], 640, 280, '#f6f4ee', '#000', 800)));
  box(tg, 1.1, 1.3, 1.5, 1.95, .95, 0, blue); box(tg, .5, .55, 1.52, 2.15, 1.35, 0, flat('#9ac4dc')); box(tg, .06, .2, 1.4, 2.52, .6, 0, chrome);
  for (const dx of [-1.3, .2, 1.9]) for (const dz of [-.7, .7]) { cyl(tg, .3, .3, .2, dx, .3, dz, tyre, [Math.PI / 2, 0, 0], 20); cyl(tg, .14, .14, .21, dx, .3, dz, chrome, [Math.PI / 2, 0, 0], 16); }
  // boxes on the pavement
  const card = flat('#d8a86a'), tape = flat('#b88a4a');
  for (const [dx, dz, s, y] of [[-.4, -.2, .5, 0], [.15, -.3, .42, 0], [-.15, -.25, .38, .5], [3.6, -.5, .5, 0]]) { box(g, s, s, s, X + dx, y + s / 2, -2.0 + dz, card); box(g, s * 1.01, .04, s * .2, X + dx, y + s, -2.0 + dz, tape); }
  // the couch and the fridge he lifts
  dyn.couch = new THREE.Group(); g.add(dyn.couch); const cm = flat('#4ab88a'), cd = flat(shade('#4ab88a', .8));
  box(dyn.couch, 1.7, .36, .7, 0, .22, 0, cd); box(dyn.couch, 1.55, .14, .64, 0, .45, .03, cm); box(dyn.couch, 1.7, .5, .2, 0, .66, -.26, cm);
  for (const s of [-1, 1]) box(dyn.couch, .18, .52, .7, s * .85, .4, 0, cd); ball(dyn.couch, .15, -.5, .6, -.1, flat('#f4c040'), [1, .9, .45]);
  dyn.fridge = new THREE.Group(); g.add(dyn.fridge); box(dyn.fridge, .7, 1.7, .62, 0, .85, 0, flat('#eef4fa')); box(dyn.fridge, .7, .02, .02, 0, 1.15, .32, flat('#b8c4d0'));
  box(dyn.fridge, .04, .4, .05, .27, 1.45, .33, flat('#9aa8b8')); box(dyn.fridge, .04, .35, .05, .27, .85, .33, flat('#9aa8b8'));
  rig(scene, 'street', X, { hemi: ['#fff8ee', '#8a8070', 1.9], key: ['#fff2e0', 19], fill: '#d8e6ff' });
  sets.street = { g }; shadows(g);
}

// ---------------------------------------------------------------- STORE (x 200): teal walls, shelves, the checkout
const TILL = V(GX + 1.6, 0, -1.9);
const QUEUE = { front: V(GX + .95, 0, -1.25), buff: V(GX + .2, 0, -1.2), b1: V(GX - .55, 0, -1.15), b2: V(GX - 1.3, 0, -1.1), back: V(GX - 2.1, 0, -1.05) };
function buildStore(scene) {
  const X = GX, g = new THREE.Group(); scene.add(g);
  box(g, 14, .1, 10, X, -.05, 1, painted(tileTex('#d8d2c8', '#a8c4c0', [10, 7])));
  box(g, 14, 3.6, .12, X, 1.8, -3.0, flat('#4ab0a8')); for (const s of [-1, 1]) plane(g, 10, 3.6, X + s * 4.2, 1.8, 1, flat('#4ab0a8'), -s * Math.PI / 2);
  box(g, 14, .2, 10, X, 3.6, 1, flat('#f4f4f4'));
  for (const dx of [-2.6, 0, 2.6]) for (const dz of [-1.4, .4]) glowPlane(g, 1.2, .3, X + dx, 3.49, dz, textTex([], 8, 8, '#ffffff', '#000'), 1.25).rotation.x = Math.PI / 2;
  // wall shelves full of packs, a sign
  for (const [dx, seed] of [[-2.6, 3], [-.6, 7]]) { box(g, 1.9, 2.2, .4, X + dx, 1.1, -2.75, flat('#d8dce4')); plane(g, 1.8, 2.1, X + dx, 1.1, -2.54, painted(shelfTex(seed))); }
  box(g, 2.6, .5, .08, X + 1.6, 2.9, -2.92, painted(textTex([['CHECKOUT', 120, 110, '#ffffff']], 800, 200, '#e8483a', '#fff', 800)));
  // the checkout: a counter with a belt, a till, a candy rack
  box(g, 1.6, .9, .7, X + 1.6, .45, -1.55, flat('#f4f4f0')); box(g, 1.5, .03, .5, X + 1.6, .915, -1.55, flat('#2a2a34'));
  box(g, .4, .3, .3, X + 2.1, 1.07, -1.7, flat('#3a3a48')); box(g, .3, .2, .03, X + 2.1, 1.3, -1.6, flat('#9ad8ff'));
  box(g, .5, 1.0, .3, X + .6, .5, -1.9, flat('#e8483a')); for (let i = 0; i < 8; i++) box(g, .1, .14, .04, X + .45 + (i % 4) * .1, .65 + Math.floor(i / 4) * .25, -1.74, flat(['#f4c040', '#ff8ab0', '#3a9ae8', '#3ab87a'][i % 4]));
  for (const [dx, col] of [[-.1, '#e8483a'], [.15, '#f4c040'], [.35, '#3ab87a']]) box(g, .18, .12, .14, X + 1.4 + dx, .99, -1.5, flat(col));
  // a pyramid of oranges, a plant
  for (let r = 0; r < 3; r++) for (let i = 0; i < 3 - r; i++) for (let j = 0; j < 3 - r; j++) ball(g, .09, X + 3.2 + (i - (2 - r) / 2) * .18, .62 + r * .15, -2.0 + (j - (2 - r) / 2) * .18, flat('#ff9a3a'));
  box(g, .7, .5, .7, X + 3.2, .25, -2.0, flat('#a8703a'));
  rig(scene, 'store', X, { hemi: ['#ffffff', '#8a9a98', 1.9], key: ['#fff6ea', 18], fill: '#d8e6ff' });
  sets.store = { g }; shadows(g);
}

// ---------------------------------------------------------------- CAST (men in trousers, women in dresses)
const KID = { bodyW: 186, limb: 15, collar: true };
export const LOOK = {
  // the buff guy: a red tank top over a V-shaped torso, thick white arms, a short crop, navy trousers
  buff: { ...KID, buff: true, collar: false, cloth: '#e8483a', bodyW: 236, height: 2.2, headW: 246, hairStyle: 'crop', hairColor: '#2a1a14', pants: '#2a3a6a' },
  friend: { ...KID, cloth: '#3a9ae8', pocket: true, hairStyle: 'wild', hairColor: '#c8783a', glasses: true, pants: '#4a4038', height: 1.95 },
  granny: { ...KID, body: 'robe', cloth: '#b88ad8', scarf: '#f4c040', hairStyle: 'bun', hairColor: '#d8d8e4', glasses: true, height: 1.72 },
  kidn: { ...KID, cloth: '#f4c040', hairStyle: 'crop', hairColor: '#6a3a1e', hat: 'cap', hatColor: '#3a7ad8', height: 1.3, bodyW: 166, pants: '#3a5aa8' },
  woman: { ...KID, body: 'robe', cloth: '#2aa890', buttons: '#f4f0e6', hairStyle: 'long', hairColor: '#8a3a2a', height: 1.95 },
  man: { ...KID, cloth: '#7a5a8a', vest: '#f4c040', mustache: true, hairStyle: 'crop', hairColor: '#3a2a24', pants: '#2a2a34', height: 1.95 },
  cutter: { ...KID, cloth: '#5a4ae0', lapels: true, tie: '#f4c040', glasses: true, hairStyle: 'crop', hairColor: '#1a1a1a', pants: '#2a2a34', height: 1.92 },
  cashier: { ...KID, body: 'robe', cloth: '#e8483a', apron: true, hairStyle: 'bun', hairColor: '#3a2a24', height: 1.9 },
  shopA: { ...KID, cloth: '#3ab87a', hat: 'flatcap', hatColor: '#5a4a3a', hairStyle: 'crop', hairColor: '#8a5a2a', pants: '#4a4a5a', height: 1.9 },
  shopB: { ...KID, body: 'robe', cloth: '#ff8ab0', hairStyle: 'long', hairColor: '#2a1a14', height: 1.85 },
  sister: { ...KID, body: 'robe', cloth: '#ff7aa8', buttons: '#ffffff', hairStyle: 'long', hairColor: '#6a3a1e', height: 1.22, bodyW: 160 },
};
const BK = V(KX - 2.1, 0, -1.45), BD = V(DOOR.x - .8, 0, -1.55), BT = V(KX + 1.0, 0, -1.75), BS = V(SX - 1.0, 0, -.95), FR = V(SX - .2, 0, -1.25);
const POSE = {
  flex: { armL: [90, 95], armR: [90, 95], flex: 1 },
  cross: { armL: [12, -125], armR: [18, -120] },
  jar: { armL: [28, -100], armR: [30, -95], propR: 'jar', jarFill: '#6aa84a', jarLid: '#e8483a' },
  lift1: { armR: [172, 0], armL: [20, 10] },
  lift2: { armR: [168, 0], armL: [168, 0] },
  phone: { armR: [28, -168], propR: 'phone', armL: [20, 10] },
  point: { armR: [92, 0] },
  shrug: { armL: [60, 100], armR: [60, 100] },
};

// ---------------------------------------------------------------- SHOTS: a cut on every phrase
let SHOTS;
function shots() {
  const B = V(BK.x, 0, BK.z), Q = QUEUE;
  return [
    ['hook', 0, 'kit', [B.x + .35, 1.0, B.z + 1.9], [B.x + .1, 1.55, B.z], 50],
    ['insert', W('jar') - .05, 'kit', [B.x + .3, 1.35, B.z + 1.25], [B.x + .2, 1.3, B.z], 34],
    ['boom', W('and') - .05, 'kit', [B.x + .6, 1.35, B.z + 3.0], [B.x + .2, 1.25, B.z], 56],
    ['flex', W('Being') - .05, 'kit', [B.x + .3, .75, B.z + 2.5], [B.x, 1.55, B.z], 56],
    ['one', W('One') - .05, 'kit', [DOOR.x - .5, 1.45, 2.6], [DOOR.x - .4, 1.2, -2.0], 62],
    ['every', W('Every') - .05, 'kit', [DOOR.x - .25, 1.55, .3], [DOOR.x, 1.3, -3.8], 50],
    ['ends', W('ends') - .05, 'kit', [DOOR.x + .75, .55, -1.15], [DOOR.x, 1.45, -3.5], 60],
    ['pickles', W('Pickles') - .05, 'kit', [DOOR.x + .2, 1.25, -1.0], [DOOR.x, 1.05, -3.0], 50],
    ['jam', W('Jam') - .05, 'kit', [DOOR.x - .2, .95, -1.2], [DOOR.x, .75, -3.0], 50],
    ['pb', W('Peanut') - .05, 'kit', [DOOR.x + .25, 1.4, -.95], [DOOR.x, 1.2, -3.0], 50],
    ['tool', W("You're") - .05, 'kit', [BT.x + .2, 1.5, 1.7], [BT.x, 1.35, BT.z], 50],
    ['two', W('Two') - .05, 'street', [SX + .5, 1.6, 4.8], [SX + .7, 1.3, -1.6], 62],
    ['friend', W('Your', 2) - .05, 'street', [FR.x + .3, 1.45, .55], [FR.x, 1.35, FR.z], 46],
    ['guess', W('Guess') - .05, 'kit', [BK.x + .25, 1.8, .35], [BK.x, 1.78, BK.z], 44],
    ['couch', W('couch') - .2, 'street', [COUCH.x + 1.0, 1.3, 2.3], [COUCH.x + .65, .85, COUCH.z], 58],
    ['onehand', W('One', 2) - .05, 'street', [BS.x + .5, .45, BS.z + 3.1], [BS.x, 1.9, BS.z], 62],
    ['fridge', W('fridge') - .17, 'street', [FRIDGE.x + .9, 1.35, 2.0], [FRIDGE.x + .6, 1.0, FRIDGE.z], 56],
    ['other', W('Other') - .05, 'street', [BS.x + .2, 1.0, BS.z + 4.6], [BS.x - .3, 1.95, BS.z], 64],
    ['three', W('Three') - .05, 'store', [GX - .2, 1.7, 3.8], [GX + .1, 1.2, -1.6], 60],
    ['cuts', W('Someone') - .05, 'store', [GX + .55, 1.4, 1.7], [GX + .55, 1.2, -1.2], 54],
    ['youjust', W('You') - .05, 'store', [Q.buff.x + .1, 1.9, .25], [Q.buff.x, 1.88, Q.buff.z], 40],
    ['cross', W('cross') - .05, 'store', [Q.buff.x + .7, .7, Q.buff.z + 2.3], [Q.buff.x + .4, 1.55, Q.buff.z], 58],
    ['walks', W('He', 2) - .05, 'store', [GX - .4, 1.5, 3.1], [GX - .4, 1.1, -1.2], 62],
    ['quietly', W('Quietly') - .05, 'store', [Q.back.x + .25, 1.5, .4], [Q.back.x, 1.45, Q.back.z], 46],
    ['but', W('But') - .05, 'kit', [BT.x + .25, 1.3, 2.4], [BT.x, 1.45, BT.z], 56],
    ['spider', W('A', 3) - .05, 'kit', [TABLE.x + 1.0, .2, TABLE.z + 1.05], [TABLE.x + .9, .06, TABLE.z + .55], 40],
    ['table', W("You're", 2) - .05, 'kit', [TABLE.x + .4, 1.45, 3.3], [TABLE.x, 1.65, TABLE.z], 60],
    ['scream', W('Screaming') - .05, 'kit', [TABLE.x + .12, 2.55, 1.15], [TABLE.x, 2.6, TABLE.z], 42],
    ['sister', W('And', 2) - .05, 'kit', [KX + .3, 1.5, 3.5], [KX + .25, 1.35, -1.0], 62],
    ['takes', W('takes') - .05, 'kit', [KX + 1.0, 1.0, 1.7], [DOOR.x - .4, 1.0, -1.6], 56],
    ['send', W('Send') - .05, 'kit', [KX + 1.2, 1.5, 3.0], [KX + 1.25, 1.3, -1.3], 58],
  ].map(([name, t, set, pos, look, fov]) => ({ name, t: Math.max(0, t), set, pos, look, fov }));
}
const shotAt = t => { let s = SHOTS[0]; for (const x of SHOTS) if (x.t <= t) s = x; return s; };
function cameraPath() {
  const keys = [];
  for (const s of SHOTS) {
    keys.push({ t: s.t, pos: s.pos, look: s.look, fov: s.fov, move: s.t > 0 ? 'cut' : undefined, creep: .45, drift: .05 });
    if (s.name === 'but') { const x = BT.x; keys.push({ t: W('weakness') + .1, dur: .5, move: 'glide', pos: [x + .1, 1.85, .25], look: [x, 1.82, BT.z], fov: 42, creep: .3, drift: 0 }); }
  }
  CUTS = SHOTS.filter(s => s.t > 0).map(s => ({ t: s.t, frames: 5, zoom: .06 }));
  const cp = new CamPath(keys, { fps: FPS });
  for (const t of [T.boom, W('One', 2) + .1, W('Other') + .1, W('cross') + .1, W('Screaming')]) cp.kick(t, .5);
  return cp;
}

// ---------------------------------------------------------------- SETUP
export async function setup(ctx) {
  C = ctx; W = wordTimes(ctx.words);
  DUR = Math.ceil((ctx.words[ctx.words.length - 1].end + 1.6) * FPS) / FPS;
  T = { boom: W('exploded') };
  SHOTS = shots();
  const { scene } = ctx;
  scene.background = new THREE.Color('#bfe6ff');
  buildKitchen(scene); buildStreet(scene); buildStore(scene);
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, scene);
  dyn.dust = new Smoke(scene, { color: '#e8f6ff', maxPoints: 200, H: ctx.H, additive: true });
  dyn.juice = new Smoke(scene, { color: '#c8e070', maxPoints: 90, H: ctx.H });
  dyn.puff = new Smoke(scene, { color: '#ffffff', maxPoints: 120, H: ctx.H });
  dyn.sweat = new Smoke(scene, { color: '#9ad8ff', maxPoints: 40, H: ctx.H });
  dyn.cam = cameraPath();
  toonify(scene);
}

// ---------------------------------------------------------------- PER FRAME
const SHADE = { kit: '#ece4e0', street: '#e6e4ec', store: '#e2eaea' };
const KEYPOS = { kit: V(KX + 1.2, 3.3, 3.0), street: V(SX + 1.2, 3.3, 3.0), store: V(GX + 1.2, 3.3, 3.0) };
const walkTo = (t, t0, t1, a, b) => { const k = S(lin(t, t0, t1)); return [lerp(a.x, b.x, k), lerp(a.z, b.z, k), t > t0 && t < t1]; };

export function frame(t, ctx) {
  const { cam } = ctx;
  const cp = dyn.cam.apply(cam, t);
  const sh = shotAt(t), where = sh.set;
  for (const [k, s] of Object.entries(sets)) s.g.visible = k === where;
  for (const [k, L] of Object.entries(dyn.rigs)) L.visible = k === where;
  ctx.scene.fog = new THREE.Fog('#bfe6ff', 30, 80);
  for (const c of Object.values(cast)) { c.hide(); c.mesh.rotation.z = 0; }
  for (const k of ['dust', 'juice', 'puff', 'sweat']) dyn[k].wisps.length = 0;
  const bl = (seed, ...sw) => blinkAt(t, seed, sw, FPS);
  const put = (name, x, z, p, { y = 0, scale = 1 } = {}) => {
    const c = cast[name]; c.show(); c.place(x, y, z, cam, [1, 1, 1], scale, 0);
    c.draw({ shade: SHADE[where], lit: -1, rim: RIM, ...p }); c.castFrom(KEYPOS[where]); return c;
  };
  const idle = (ph = 0) => ({ bob: Math.abs(Math.sin(t * 2.2 + ph)) * 3 });
  const walkP = (on, ph = 0) => on ? { bob: Math.abs(Math.sin(t * 9 + ph)) * 8, armL: [20 + Math.sin(t * 9 + ph) * 16, 10], armR: [20 - Math.sin(t * 9 + ph) * 16, 10] } : {};
  const jumpAt = (t0, h = 46) => { const u = (t - t0) / .4; return u > 0 && u < 1 ? { bob: -Math.sin(Math.PI * u) * h } : {}; };
  const shake = (a = 1) => ({ tilt: Math.sin(t * 60) * 2.5 * a, bob: Math.sin(t * 47) * 3 * a });
  const poof = (p, t0, size = .3, sm = dyn.puff, n = 18) => { const u = t - t0; if (u < 0 || u > .9) return; sm.wisps.push({ n, size, alpha: .6 * (1 - u / .9), speed: 0, seed: 4, path: (uu, tt, i) => { const a = i * 2.4, r = .15 + u * .9; return [p.x + Math.cos(a) * r, p.y + Math.sin(a) * r * .7, p.z + .2]; } }); };
  const sweatOn = (c, k = 1) => { const h = c.toWorld(60, 180); dyn.sweat.wisps.push({ n: 3, size: .025 * k, alpha: .9, speed: 0, seed: 2, path: (u, tt, i) => { const ph = (tt * 1.4 + i / 3) % 1; return [h.x + .12 + i * .03, h.y + .1 - ph * .3, h.z + .1]; } }); };
  const look = { ...REF_LOOK, inkWidth: 1.45, bloom: .12 };
  const talk = (a, b) => t >= a && t < b ? flap(C.env, t, FPS) : 0;
  let focus = null; dyn.marks = {}; dyn.shot = sh.name;
  // props default
  dyn.jar.visible = false; for (const o of dyn.pickles) o.m.visible = false;
  dyn.spider.visible = where === 'kit' && t >= W('But') - .05 && t < W('takes') - .05;
  dyn.door.rotation.y = 0;
  dyn.couch.position.copy(COUCH); dyn.couch.rotation.set(0, 0, 0); dyn.fridge.position.copy(FRIDGE); dyn.fridge.rotation.set(0, 0, 0);
  const lift = (obj, hand, off = .05, k = 1) => { if (!hand) return; obj.position.set(hand.x, hand.y + off, hand.z - .05); obj.rotation.z = Math.sin(t * 3) * .04; };
  const N = sh.name;

  if (where === 'kit') {
    const neighbours = [['granny', { jarFill: '#6aa84a', jarLabel: 'PICKLES' }], ['kidn', { jarFill: '#c8304a', jarLid: '#f4c040', jarLabel: 'JAM' }], ['woman', { jarFill: '#c88a3a', jarLid: '#3a7ad8', jarLabel: 'PEANUT' }], ['man', { jarFill: '#f4c040', jarLid: '#3ab87a', jarLabel: 'HONEY' }]];
    if (['hook', 'insert', 'boom', 'flex', 'guess'].includes(N)) {
      const boom = t >= T.boom;
      let p;
      if (N === 'guess') p = { expr: t >= W('call') ? 'proud' : 'surprised', ...POSE.phone, look: .2, blink: bl(3), ...idle(), ...jumpAt(W('Guess') + .05, 20) };
      else if (N === 'flex') p = { expr: 'proud', ...POSE.flex, look: .1, blink: bl(4), ...idle(), bob: Math.abs(Math.sin(t * 6)) * 6 };
      else if (!boom) p = { expr: 'focused', brow: 1, ...POSE.jar, look: -.1, blink: bl(1), sweat: .6, ...shake(t > .5 ? 1.4 : .7) };
      else p = { expr: 'surprised', armL: [60, 100], armR: [60, 100], look: -.2, blink: bl(2, T.boom), ...jumpAt(T.boom, 30) };
      const c = put('buff', BK.x, BK.z, p);
      dyn.marks.buff = c.toWorld(0, 0); dyn.marks.head = c.toWorld(0, 200);
      if (!boom || N === 'flex' || N === 'guess') {}
      const hp = c.hand(1) || V(BK.x, 1.3, BK.z); dyn.marks.hand = hp;
      if (boom && N !== 'guess') {
        const P0 = N === 'flex' ? null : V(BK.x + .1, 1.3, BK.z + .15), u = t - T.boom;
        if (u < .8 && P0) dyn.dust.wisps.push({ n: 40, size: .02, alpha: 1 - u / .8, speed: 0, seed: 7, path: (uu, tt, i) => { const a = i * 2.4, b = (i % 7) * .9, sp = .6 + (i % 5) * .35; return [P0.x + Math.cos(a) * Math.cos(b) * sp * u, P0.y + Math.sin(b) * sp * u - 2 * u * u, P0.z + Math.sin(a) * sp * u * .6]; } });
        if (u < .5 && P0) poof(P0, T.boom, .22, dyn.juice, 14);
        for (const o of dyn.pickles) { o.m.visible = true; const G = 7, tt = Math.min(u, 3), [vx, vy, vz] = o.v, y = 1.3 + vy * tt - G * tt * tt / 2;
          o.m.position.set(BK.x + .1 + vx * tt, Math.max(.03, y), BK.z + .15 + vz * tt); o.m.rotation.set(y > .03 ? o.spin[0] * tt : Math.PI / 2, o.spin[1] * tt, y > .03 ? o.spin[2] * tt : 0); }
      }
      focus = V(BK.x, 1.4, BK.z);
    } else if (['one', 'every', 'ends', 'pickles', 'jam', 'pb'].includes(N)) {
      dyn.door.rotation.y = N === 'one' ? -1.5 * S(lin(t, W('opener') - .1, W('opener') + .3)) : -1.5;
      const front = { pickles: 0, jam: 1, pb: 2 }[N];
      const order = front === undefined ? [0, 1, 2, 3] : [front, ...[0, 1, 2, 3].filter(i => i !== front)];
      if (N !== 'one' || t >= W('opener')) order.forEach((ni, slot) => { const [who, jp] = neighbours[ni], P = HALL[slot];
        const handing = slot === 0 && front !== undefined;
        put(who, P.x + (slot % 2 ? .15 : -.1), P.z, { expr: handing ? 'smile' : 'neutral', look: .1, blink: bl(10 + ni), ...idle(ni), armR: handing ? [45, -105] : [40, -60], propR: 'jar', ...jp, ...(handing ? jumpAt(sh.t + .05, 24) : {}) }); });
      if (!['pickles', 'jam', 'pb'].includes(N)) { const c = put('buff', BD.x, BD.z, { expr: N === 'one' ? 'proud' : 'surprised', look: .4, gazeX: .5, blink: bl(5), ...(N === 'one' ? POSE.flex : { armL: [20, 10], armR: [20, 10] }), ...idle() }); dyn.marks.buff = c.toWorld(0, 0); }
      focus = N === 'one' ? V(DOOR.x - .4, 1.3, -1.6) : HALL[0].clone().setY(1.2);
    } else if (N === 'tool') {
      const c = put('buff', BT.x, BT.z, { expr: 'neutral', look: 0, lid: .5, blink: bl(6), armL: [40, 70], armR: [40, 70], ...idle(), tilt: -4 });
      dyn.marks.buff = c.toWorld(0, 0); dyn.marks.head = c.toWorld(0, 200); focus = V(BT.x, 1.3, BT.z);
    } else if (['but', 'spider', 'table', 'scream', 'sister', 'takes', 'send'].includes(N)) {
      const onTable = ['table', 'scream', 'sister', 'takes'].includes(N);
      const sisIn = ['sister', 'takes', 'send'].includes(N);
      if (N === 'but') { const weak = t >= W('weakness') - .1; put('buff', BT.x, BT.z, { expr: weak ? 'worried' : 'proud', ...(weak ? { armL: [30, 20], armR: [30, 20] } : POSE.flex), look: .1, blink: bl(7), ...idle(), sweat: weak ? .7 : 0 }); focus = V(BT.x, 1.6, BT.z); }
      else if (N === 'spider') { focus = dyn.spider.position.clone(); dyn.spider.position.y = 0; dyn.spider.rotation.y = Math.sin(t * 4) * .3; }
      else if (onTable) {
        const scared = { expr: 'surprised', armL: [150, 30], armR: [150, 30], look: .4, gazeX: .6, gazeY: .8, blink: bl(8), ...shake(N === 'scream' ? 1.8 : 1), sweat: 1, mouth: N === 'scream' ? .9 + Math.sin(t * 30) * .1 : 0 };
        const c = put('buff', TABLE.x, TABLE.z - .05, N === 'takes' ? { ...scared, expr: 'worried', armL: [80, 90], armR: [60, 40], mouth: 0 } : scared, { y: TABLE.y });
        dyn.marks.buff = c.toWorld(0, 0); dyn.marks.head = c.toWorld(0, 200); if (N === 'table') jumpAt(sh.t, 40);
        focus = V(TABLE.x, 1.9, TABLE.z);
      }
      if (sisIn) {
        const SP = dyn.spider.position;
        if (N === 'sister') { const [x, z, w] = walkTo(t, W('And', 2), W('takes') - .25, V(DOOR.x, 0, -2.0), V(SP.x + .25, 0, SP.z - .2));
          put('sister', x, z, { expr: 'neutral', lid: .45, look: -.3, blink: bl(9), ...walkP(w), ...(w ? {} : { armR: [60, -40], propR: 'jar', jarLid: '#3ab87a' }) }); }
        else if (N === 'takes') { const [x, z, w] = walkTo(t, W('takes') + .1, W('outside') + .5, V(SP.x + .25, 0, SP.z - .2), V(DOOR.x, 0, -2.2));
          put('sister', x, z, { expr: 'smile', look: .4, gazeX: .5, blink: bl(9), ...walkP(w), armR: [80, -30], propR: 'jar', jarSpider: true, jarLid: '#3ab87a' }); dyn.spider.visible = false; dyn.door.rotation.y = -1.4; }
        else { put('sister', KX + 1.65, -1.15, { expr: 'smug', look: -.3, gazeX: -.5, blink: bl(9), armL: [40, -60], armR: [40, -60], ...idle() });
          put('buff', KX + .95, -1.5, { expr: 'worried', look: .3, gazeX: .5, blink: bl(8), ...POSE.flex, flex: .3, sweat: .8, ...idle(1) }); }
        if (N === 'sister') focus = V(KX + .7, .9, -1.0);
        if (N === 'takes') focus = cast.sister.toWorld(0, 100);
        if (N === 'send') focus = V(KX + 1.25, 1.3, -1.3);
      }
    }
  } else if (where === 'street') {
    const holdC = ['onehand', 'fridge', 'other'].includes(N), holdF = N === 'other';
    if (N === 'two' || N === 'friend' || N === 'couch' || N === 'fridge' || N === 'other') {
      const pointing = N === 'couch' || N === 'fridge';
      const fp = N === 'friend' ? V(FR.x, 0, FR.z) : N === 'other' ? V(BS.x + 1.3, 0, BS.z - .2) : N === 'fridge' ? V(FRIDGE.x + 1.0, 0, FRIDGE.z + .2) : N === 'couch' ? V(COUCH.x + 1.25, 0, -1.3) : V(SX + .4, 0, -1.4);
      put('friend', fp.x, fp.z, { expr: N === 'other' ? 'surprised' : N === 'friend' ? 'smile' : 'neutral', look: pointing ? -.5 : .2, gazeX: pointing ? -.7 : .2, blink: bl(12),
        ...(pointing ? { armR: [92, 0], flip: true } : N === 'other' ? { armL: [150, 30], armR: [150, 30], ...jumpAt(W('Other') + .1, 30) } : N === 'friend' ? { armR: [150, -20], ...jumpAt(sh.t + .05, 20) } : { armL: [40, -60], armR: [40, -60] }), ...idle(1) });
    }
    if (holdC || N === 'two') {
      const c = put('buff', BS.x, BS.z, holdF ? { expr: 'proud', ...POSE.lift2, look: .2, blink: bl(13), ...idle() } : holdC ? { expr: N === 'onehand' ? 'proud' : 'smile', ...POSE.lift1, look: .3, blink: bl(13), ...idle() } : { expr: 'smile', armL: [40, -60], armR: [40, -60], blink: bl(13), ...idle() });
      if (holdC) { lift(dyn.couch, c.hand(1), .02); dyn.couch.position.x -= .1; }
      if (holdF) { const h = c.hand(-1); if (h) { dyn.fridge.position.set(h.x - .05, h.y - .02, h.z - .05); dyn.fridge.rotation.z = .08 + Math.sin(t * 3 + 1) * .04; } }
      if (N === 'onehand') poof(V(COUCH.x, .3, COUCH.z), W('One', 2) + .05, .25);
      dyn.marks.buff = c.toWorld(0, 0);
    }
    focus = N === 'friend' ? V(FR.x, 1.3, FR.z) : N === 'couch' ? V(COUCH.x, .6, COUCH.z) : N === 'fridge' ? V(FRIDGE.x, 1.0, FRIDGE.z) : V(BS.x, 1.6, BS.z);
  } else if (where === 'store') {
    const Q = QUEUE, scared = ['cross', 'walks', 'quietly'].includes(N);
    put('cashier', TILL.x, TILL.z, { expr: N === 'cross' ? 'smile' : 'neutral', look: -.4, gazeX: -.5, blink: bl(20), armL: [40, -60], armR: [50, -40], ...idle(2) });
    // the queue: the buff guy, two shoppers behind him; the cutter steps in front, then walks to the back
    const crossed = ['cross', 'walks', 'quietly'].includes(N);
    const cb = put('buff', Q.buff.x, Q.buff.z, N === 'youjust' ? { expr: 'neutral', lid: .55, brow: 1, look: .3, gazeX: .5, blink: bl(21), armL: [20, 10], armR: [20, 10] }
      : crossed ? { expr: 'focused', brow: 1, lid: .4, ...POSE.cross, look: .3, gazeX: .6, blink: bl(21), flex: .5 } : { expr: N === 'cuts' && t > W('line') ? 'surprised' : 'neutral', look: .3, gazeX: .4, blink: bl(21), armL: [20, 10], armR: [30, -40], ...idle() });
    dyn.marks.buff = cb.toWorld(0, 0); dyn.marks.head = cb.toWorld(0, 200);
    put('shopA', Q.b1.x, Q.b1.z, { expr: N === 'cuts' ? 'angry' : 'neutral', look: .3, blink: bl(22), armL: [30, -40], ...idle(1) });
    put('shopB', Q.b2.x, Q.b2.z, { expr: N === 'cuts' ? 'surprised' : N === 'walks' ? 'smile' : 'neutral', look: .3, blink: bl(23), ...idle(2) });
    if (N === 'cuts') { const [x, z, w] = walkTo(t, W('Someone') + .05, W('line') + .1, V(GX - 1.0, 0, -.2), Q.front); put('cutter', x, z, { expr: 'smug', look: -.3, blink: bl(24), ...walkP(w), ...(w ? {} : { armL: [40, -60], armR: [40, -60] }) }); dyn.marks.cutter = cast.cutter.toWorld(0, 0); }
    else if (N === 'youjust' || N === 'cross') put('cutter', Q.front.x, Q.front.z, { expr: N === 'cross' ? 'worried' : 'smug', look: -.5, gazeX: -.6, blink: bl(24), sweat: N === 'cross' ? 1 : 0, armL: [40, -60], armR: [40, -60], ...(N === 'cross' ? jumpAt(W('arms') + .05, 22) : {}) }, { scale: N === 'cross' ? .97 : 1 });
    else if (N === 'walks' || N === 'quietly') { const [x, z, w] = N === 'walks' ? walkTo(t, W('walks') - .1, W('Quietly') - .1, V(Q.front.x, 0, Q.front.z + .35), Q.back) : [Q.back.x, Q.back.z, false];
      const c = put('cutter', x, z + (N === 'walks' ? .35 : 0), { expr: 'worried', look: .3, gazeX: .4, blink: bl(24), sweat: 1, ...walkP(w), ...(w ? {} : { armL: [20, 10], armR: [20, 10] }) }, { scale: N === 'quietly' ? .96 : 1 }); dyn.marks.cutter = c.toWorld(0, 0); }
    focus = N === 'quietly' ? V(Q.back.x, 1.4, Q.back.z) : N === 'youjust' || N === 'cross' ? V(Q.buff.x, 1.6, Q.buff.z) : V(GX + .4, 1.2, -1.2);
  }
  for (const k of ['dust', 'juice', 'puff', 'sweat']) dyn[k].update(t);
  if (focus) Object.assign(look, { focus: cam.position.distanceTo(focus), coc: 3.0, range: 2.5 });
  look.blur = cp.moving > .15 ? 16 : 0;
  if (N === 'but' && t >= W('weakness') - .1) look.vignette = .3;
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
function tag(g, x, y, sc, k, t) {                 // a shop price tag on a string: "BUFF 3000 / jar opener / $0"
  if (k <= 0) return; const s = backOut(k); g.save(); g.translate(x, y); g.rotate(-.12 + Math.sin(t * 3) * .05); g.scale(s, s);
  g.strokeStyle = '#140c1c'; g.lineWidth = 5 * sc; g.beginPath(); g.moveTo(-120 * sc, -230 * sc); g.lineTo(0, -95 * sc); g.stroke();
  g.fillStyle = '#ffd60a'; g.lineWidth = 8 * sc; g.beginPath(); g.moveTo(-200 * sc, -90 * sc); g.lineTo(170 * sc, -90 * sc); g.lineTo(230 * sc, 0); g.lineTo(170 * sc, 90 * sc); g.lineTo(-200 * sc, 90 * sc); g.closePath(); g.fill(); g.stroke();
  g.fillStyle = '#140c1c'; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.font = `800 ${56 * sc}px Poppins`; g.fillText('JAR OPENER', 0, -32 * sc); g.font = `800 ${40 * sc}px Poppins`; g.fillStyle = '#e8323a'; g.fillText('3000 PRO MAX', 0, 30 * sc); g.restore();
}
function ring(g, x, y, r, sc, k, col = '#e8323a') { if (k <= 0) return; g.save(); g.strokeStyle = col; g.lineWidth = 10 * sc; g.lineCap = 'round'; g.beginPath(); g.ellipse(x, y, r * 1.15, r, -.1, -1.4, -1.4 + 6.4 * k); g.stroke(); g.restore(); }
function phoneRing(g, x, y, sc, t, k) { if (k <= 0) return; for (let i = 0; i < 3; i++) { const ph = (t * 2 + i / 3) % 1; g.save(); g.globalAlpha = (1 - ph) * k; g.strokeStyle = '#ffd60a'; g.lineWidth = 8 * sc; g.beginPath(); g.arc(x, y, (40 + ph * 120) * sc, -1.1, -.2); g.stroke(); g.restore(); } }
export function overlay(g, t, ctx) {
  const { W: Wd, H: Ht } = ctx, sc = Wd / 1080, N = dyn.shot;
  const pop = (t0, d = .25) => backOut(lin(t, t0, t0 + d));
  const P = n => dyn.marks[n] && proj(dyn.marks[n], Wd, Ht);
  const st = SHOTS.find(s => s.name === N).t;
  switch (N) {
    case 'hook': case 'insert': label(g, 'PICKLE JAR', Wd / 2, Ht * .12, 92 * sc * pop(st), '#ffffff'); if (N === 'hook') label(g, 'vs.', Wd / 2, Ht * .12 + 90 * sc, 60 * sc * pop(.4), '#ffd60a'); if (N === 'insert') { label(g, 'vs.', Wd / 2, Ht * .12 + 90 * sc, 60 * sc, '#ffd60a'); label(g, 'MUSCLES', Wd / 2, Ht * .12 + 185 * sc, 110 * sc * pop(st), '#ffd60a'); } break;
    case 'boom': if (t >= T.boom - .02) { burst(g, 'BOOM!', Wd * .5, Ht * .3, sc * 1.4, lin(t, T.boom - .02, T.boom + .1), '#ff6a3a'); } else label(g, 'OPEN IT…', Wd / 2, Ht * .12, 90 * sc * pop(st), '#ffffff'); break;
    case 'flex': label(g, 'BEING BUFF', Wd / 2, Ht * .09, 92 * sc * pop(st), '#ffffff'); if (t >= W('3') - .05) { label(g, '3', Wd / 2, Ht * .09 + 135 * sc, 180 * sc * pop(W('3') - .05, .3), '#ffd60a'); label(g, 'SECRET ADVANTAGES', Wd / 2, Ht * .09 + 250 * sc, 72 * sc * pop(W('secret') - .05), '#ffd60a'); } break;
    case 'one': title(g, '01', 'THE HUMAN JAR OPENER', Wd, Ht, lin(t, st, st + .3), sc); break;
    case 'every': label(g, 'EVERY JAR', Wd / 2, Ht * .12, 96 * sc * pop(st), '#ffffff'); label(g, 'IN THE BUILDING', Wd / 2, Ht * .12 + 100 * sc, 70 * sc * pop(W('building') - .05), '#ffd60a'); break;
    case 'ends': label(g, 'YOUR DOOR', Wd / 2, Ht * .12, 96 * sc * pop(W('door') - .05), '#ffd60a'); break;
    case 'pickles': case 'jam': case 'pb': { const s = { pickles: ['PICKLES ✓', '#8af05a'], jam: ['JAM ✓', '#ff6a8a'], pb: ['PEANUT BUTTER ✓', '#ffb85a'] }[N]; pill(g, s[0], Wd / 2, Ht * .13, 60 * sc, s[1], '#140c1c', lin(t, st, st + .2)); burst(g, 'POP!', Wd * .78, Ht * .3, sc * .8, lin(t, st + .25, st + .35), '#ffffff'); break; }
    case 'tool': { const ph = P('head'); tag(g, ph ? ph[0] + 210 * sc : Wd * .7, ph ? ph[1] + 330 * sc : Ht * .4, sc, lin(t, W('kitchen') - .1, W('kitchen') + .15), t); label(g, 'KITCHEN TOOL', Wd / 2, Ht * .12, 90 * sc * pop(W('kitchen') - .1), '#ffffff'); break; }
    case 'two': title(g, '02', 'THE FREE MOVING TRUCK', Wd, Ht, lin(t, st, st + .3), sc); break;
    case 'friend': pill(g, '"I\'M MOVING!"', Wd / 2, Ht * .14, 56 * sc, '#ffffff', '#140c1c', lin(t, st + .05, st + .25)); break;
    case 'guess': { phoneRing(g, Wd * .68, Ht * .3, sc, t, 1); label(g, 'RING RING', Wd / 2, Ht * .12, 92 * sc * pop(st), '#ffd60a'); break; }
    case 'couch': label(g, 'THE COUCH?', Wd / 2, Ht * .12, 96 * sc * pop(st), '#ffffff'); break;
    case 'onehand': pill(g, 'ONE HAND ☝', Wd / 2, Ht * .12, 64 * sc, '#ffd60a', '#140c1c', lin(t, st, st + .2)); break;
    case 'fridge': label(g, 'THE FRIDGE?', Wd / 2, Ht * .12, 96 * sc * pop(st), '#ffffff'); break;
    case 'other': pill(g, 'OTHER HAND ✌', Wd / 2, Ht * .12, 64 * sc, '#ffd60a', '#140c1c', lin(t, st, st + .2)); break;
    case 'three': title(g, '03', 'NOBODY ARGUES', Wd, Ht, lin(t, st, st + .3), sc); break;
    case 'cuts': { const pc = P('cutter'); if (pc && t >= W('cuts') - .05) { arrow(g, pc[0] + 260 * sc, pc[1] - 520 * sc, pc[0] + 60 * sc, pc[1] - 390 * sc, sc, lin(t, W('cuts'), W('line'))); pill(g, 'LINE CUTTER', pc[0] + 170 * sc, pc[1] - 600 * sc, 46 * sc, '#e8323a', '#ffffff', lin(t, W('cuts') - .05, W('cuts') + .15)); } break; }
    case 'youjust': label(g, '…', Wd / 2, Ht * .12, 160 * sc * pop(st), '#ffffff'); break;
    case 'cross': stamp(g, 'ARMS CROSSED', Wd / 2, Ht * .14, sc, lin(t, W('arms') - .05, W('arms') + .3), '#e8323a', 720, -.08); break;
    case 'walks': label(g, 'BACK OF THE LINE →', Wd / 2, Ht * .12, 70 * sc * pop(W('back') - .1), '#ffd60a'); break;
    case 'quietly': label(g, 'quietly…', Wd / 2, Ht * .14, 64 * sc * pop(st), '#ffffff'); break;
    case 'but': if (t >= W('weakness') - .1) stamp(g, 'ONE WEAKNESS', Wd / 2, Ht * .14, sc, lin(t, W('weakness') - .1, W('weakness') + .25), '#e8323a', 740, -.06); else label(g, 'BUT…', Wd / 2, Ht * .12, 110 * sc * pop(st), '#ffffff'); break;
    case 'spider': { const ps = proj(dyn.spider.position.clone().setY(.05), Wd, Ht); if (ps) { ring(g, ps[0], ps[1], 150 * sc, sc, lin(t, W('tiny') - .05, W('spider') + .1)); } label(g, 'A TINY SPIDER', Wd / 2, Ht * .12, 92 * sc * pop(W('tiny') - .05), '#ffffff'); break; }
    case 'table': label(g, 'ON THE TABLE', Wd / 2, Ht * .12, 90 * sc * pop(st), '#ffffff'); break;
    case 'scream': burst(g, 'AAAAH!', Wd * .5, Ht * .18, sc * 1.4, lin(t, st, st + .1), '#ff6a3a'); break;
    case 'sister': label(g, 'LITTLE SISTER', Wd / 2, Ht * .12, 92 * sc * pop(W('sister') - .05), '#ffd60a'); break;
    case 'takes': stamp(g, 'SISTER 1 : 0 BUFF', Wd / 2, Ht * .14, sc, lin(t, W('outside') - .05, W('outside') + .3), '#1a9a5a', 820, -.06); break;
    case 'send': label(g, 'SEND THIS TO', Wd / 2, Ht * .12, 64 * sc * pop(st), '#ffffff'); label(g, 'YOUR STRONGEST FRIEND', Wd / 2, Ht * .12 + 96 * sc, 80 * sc * pop(W('strongest') - .05, .3), '#ffd60a'); plane2(g, Wd * .84, Ht * .3, 64 * sc, lin(t, W('friend', 2), W('friend', 2) + .25)); break;
  }
}
