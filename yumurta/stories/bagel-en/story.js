// "What if your best friend of 20 years was secretly a millionaire?" (English remake of the user's Turkish upload, scene
// for scene). Jake asks for $20; you split the bagel. His phone: $202,000,000 and a note "Test. Day 30". You turn angel
// (money before he asks, a whole tray, your bed, the family photo), he says he lost it all in a lawsuit (car not for
// sale, you're back in the photo), you still say "I've got you" -- he said that first, at your door. Day 30: a $10M
// check or him. He leaves half a bagel. That night, your dad's phone: "It's done. Just like we planned."
// Sets (x): SHOP 0, BEDROOM 100, HOME 200 (dining table + photo wall), STREET 300 (the old car), DUBAI 400, DOOR 500.
// Full-screen 2D cards: Jake's phone, dad's phone, the final choice (skip3d, captions redrawn by overlay()).
// Every cue is pinned to a word of voice/words.json: W('word', n) = start of the n-th match.
import * as THREE from 'three';
import { stoneTex, woodTex, painted, flat, rng, D, shade } from '/engine/src/paint.js';
import { Toon, Arm3D, flap, blinkAt } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { Smoke } from '/engine/src/fx.js';
import { groupPhrases, drawCaption } from '/engine/src/captions.js';

export const NAME = 'bagel-en';
export const FPS = 30;
export let DUR = 82;
export const CUES = [];
export const CAPTION = { font: '"Poppins", "Arial Black", sans-serif', size: 60, weight: 800, stroke: .13, shadow: .25, y: .7, mode: 'phrase', maxChars: 22 };

const S = smoother;
const lin = (t, a, b) => Math.max(0, Math.min(1, (t - a) / (b - a)));
const lerp = (a, b, k) => a + (b - a) * k;
const V = (...a) => new THREE.Vector3(...a);
const HDR = (r, g, b) => new THREE.Color().setRGB(r, g, b);
const backOut = x => x <= 0 ? 0 : x >= 1 ? 1 : 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2;

let C, W, GROUPS;
const cast = {}, sets = {}, dyn = {};
const SETX = { shop: 0, bed: 100, home: 200, street: 300, dubai: 400 };
const SH = 0, BD = 100, HM = 200, ST = 300, DB = 400, DR = 500;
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
function awningTex() {
  const [c, g] = cvs(512, 256); for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? '#f6efe2' : '#d8383a'; g.fillRect(i * 64, 0, 64, 256); }
  g.fillStyle = 'rgba(0,0,0,.12)'; g.fillRect(0, 200, 512, 56); return ctex(c, [3, 1]);
}
function stripeTex(base = '#e8c89a', rep = [6, 1.5]) {
  const [c, g] = cvs(512, 512); g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  g.fillStyle = shade(base, .93); for (let x = 0; x < 512; x += 64) g.fillRect(x, 0, 28, 512);
  g.fillStyle = shade(base, .85); for (let x = 14; x < 512; x += 64) g.fillRect(x, 0, 3, 512);
  return ctex(c, rep);
}
function starPaperTex() {
  const [c, g] = cvs(512, 512), base = '#4a5aa8'; g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  const star = (x, y, r) => { g.beginPath(); for (let i = 0; i < 10; i++) { const a = i / 10 * 6.283 - 1.57, rr = i % 2 ? r * .45 : r; g.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); } g.closePath(); g.fill(); };
  g.fillStyle = '#7a8ad8'; for (const [x, y] of [[96, 96], [352, 224], [160, 352], [416, 448], [448, 64], [32, 288]]) star(x, y, 22);
  return ctex(c, [5, 2]);
}
function nightTex() {
  const [c, g] = cvs(512, 640); const gr = g.createLinearGradient(0, 0, 0, 640);
  gr.addColorStop(0, D('#141a50')); gr.addColorStop(1, D('#3a3488')); g.fillStyle = gr; g.fillRect(0, 0, 512, 640);
  const R = rng(9); g.fillStyle = D('#ffffff', .9); for (let i = 0; i < 70; i++) g.fillRect(R() * 512, R() * 420, 3, 3);
  g.fillStyle = D('#fff4c8'); g.beginPath(); g.arc(380, 130, 46, 0, 6.29); g.fill();
  g.fillStyle = D('#221c50'); for (let x = 0; x < 512; x += 90) { const h = 90 + R() * 90; g.fillRect(x, 640 - h, 80, h); }
  g.fillStyle = D('#ffd870'); for (let i = 0; i < 9; i++) g.fillRect(R() * 500, 560 + R() * 60, 12, 14);
  return ctex(c);
}
function quiltTex(base = '#f08a8a') {
  const [c, g] = cvs(512, 512); g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  g.strokeStyle = shade(base, .72); g.lineWidth = 4;
  for (let k = -512; k <= 1024; k += 64) { g.beginPath(); g.moveTo(k, 0); g.lineTo(k + 512, 512); g.stroke(); g.beginPath(); g.moveTo(k, 512); g.lineTo(k + 512, 0); g.stroke(); }
  g.fillStyle = shade(base, 1.25); for (let y = 0; y <= 512; y += 64) for (let x = 0; x <= 512; x += 64) { g.beginPath(); g.arc(x + 32, y, 7, 0, 6.29); g.fill(); }
  return ctex(c, [2, 1]);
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
function skylineTex() {               // Dubai at sunset: a gradient, towers, the tallest one in the middle
  const [c, g] = cvs(1024, 640); const gr = g.createLinearGradient(0, 0, 0, 640);
  gr.addColorStop(0, D('#f6b65a')); gr.addColorStop(.6, D('#f8d79a')); gr.addColorStop(1, D('#fbe8c4')); g.fillStyle = gr; g.fillRect(0, 0, 1024, 640);
  g.fillStyle = D('#ffe9b0'); g.beginPath(); g.arc(780, 330, 70, 0, 6.29); g.fill();
  const R = rng(4); g.fillStyle = D('#8a6a7a');
  for (let x = 0; x < 1024; x += 70) { const h = 140 + R() * 220; g.fillRect(x, 640 - h, 50 + R() * 20, h); }
  g.fillStyle = D('#6a4a5a'); g.beginPath(); g.moveTo(470, 640); g.lineTo(490, 260); g.lineTo(505, 120); g.lineTo(512, 20); g.lineTo(519, 120); g.lineTo(534, 260); g.lineTo(554, 640); g.fill();
  g.fillStyle = D('#ffe08a', .8); for (let i = 0; i < 120; i++) g.fillRect(R() * 1024, 420 + R() * 200, 6, 8);
  return ctex(c);
}
function checkTex() {
  const [c, g] = cvs(640, 280); g.fillStyle = '#e4f2dc'; g.fillRect(0, 0, 640, 280);
  g.strokeStyle = '#7aa87a'; g.lineWidth = 6; g.strokeRect(10, 10, 620, 260);
  g.fillStyle = '#2a4a3a'; g.font = '800 30px Poppins'; g.textAlign = 'left'; g.fillText('PAY TO: YOU', 40, 70);
  g.font = '800 64px Poppins'; g.fillText('$10,000,000', 40, 170);
  g.font = '700 26px Poppins'; g.fillText('— Jake', 420, 240); g.strokeStyle = '#2a4a3a'; g.lineWidth = 3; g.beginPath(); g.moveTo(400, 210); g.lineTo(600, 210); g.stroke();
  return ctex(c);
}

// ---------------------------------------------------------------- props: the bagel, its halves, a tray of bagels
const bagelMat = () => flat('#d8954a');
function bagel(par, r = .075) {
  const g = new THREE.Group(); par.add(g);
  const m = new THREE.Mesh(new THREE.TorusGeometry(r, r * .48, 14, 32), bagelMat()); m.rotation.x = Math.PI / 2; m.scale.z = .8; g.add(m);
  const R = rng(3), seed = flat('#fbf1d8'); for (let i = 0; i < 22; i++) { const a = R() * 6.283, rr = r + (R() - .5) * r * .6; const s = ball(g, .006, Math.cos(a) * rr, r * .4, Math.sin(a) * rr, seed, [1, .5, 1.6]); s.rotation.y = R() * 3; s.userData.noShadow = true; }
  return g;
}
const ICING = ['#ff8ab8', '#6a3a24', '#fbf4e8', '#ffd84a', '#8ad8ff', '#b88aff', '#ff6a5a', '#8af08a'];
function donut(par, r, k) {                    // the window display: glazed doughnuts in every colour, with sprinkles
  const g = new THREE.Group(); par.add(g);
  const d = new THREE.Mesh(new THREE.TorusGeometry(r, r * .48, 14, 32), bagelMat()); d.rotation.x = Math.PI / 2; d.scale.z = .8; g.add(d);
  const ice = new THREE.Mesh(new THREE.TorusGeometry(r * 1.01, r * .44, 12, 32), flat(ICING[k % ICING.length])); ice.rotation.x = Math.PI / 2; ice.scale.z = .55; ice.position.y = r * .14; g.add(ice);
  const R = rng(k + 7), cols = ['#ffffff', '#ff4a6a', '#4ad8ff', '#ffe04a', '#6af06a', '#b86aff'];
  if (k % 3 !== 2) for (let i = 0; i < 16; i++) { const a = R() * 6.283, rr = r + (R() - .5) * r * .55; const sp = box(g, .016, .006, .006, Math.cos(a) * rr, r * .4, Math.sin(a) * rr, new THREE.MeshBasicMaterial({ color: cols[Math.floor(R() * cols.length)] })); sp.rotation.y = R() * 3; sp.userData.noShadow = true; }
  return g;
}
function halfBagel(par, r = .075, side = 1) {
  const g = new THREE.Group(); par.add(g);
  const m = new THREE.Mesh(new THREE.TorusGeometry(r, r * .48, 14, 20, Math.PI), bagelMat()); m.rotation.x = Math.PI / 2; m.rotation.z = side > 0 ? -Math.PI / 2 : Math.PI / 2; m.scale.z = .8; g.add(m);
  return g;
}

// ---------------------------------------------------------------- SHOP (x = 0): the bagel shop, a café table outside
const TBL = V(SH, .74, -.85), TR = .58, YOUSH = V(SH - .68, 0, -1.25), JAKESH = V(SH + .68, 0, -1.25);
function buildShop(scene) {
  const X = SH, g = new THREE.Group(); scene.add(g);
  box(g, 14, .1, 10, X, -.05, 1, painted(stoneTex({ base: '#d8ccbc', seam: '#b4a898', bw: 128, bh: 128, rep: [9, 7] })));
  // the front: green wooden panels below, a big window full of bagels, a door, the striped awning, a sign
  const WZ = -2.6, green = flat('#2f6a4a'), dark = flat('#24523a'), cream = flat('#f4ead8');
  box(g, 14, 4.4, .12, X, 2.2, WZ - .1, painted(stoneTex({ base: '#e8d4b4', seam: '#c8b090', bw: 128, bh: 64, rep: [10, 3] })));
  box(g, 6.2, .9, .14, X, .45, WZ, green); box(g, 6.2, .08, .2, X, .92, WZ + .02, dark);
  const win = glowPlane(g, 3.8, 1.5, X - .8, 1.72, WZ - .02, textTex([], 8, 8, '#f8e8c8', '#000'), 1.05);
  for (let k = 0; k < 3; k++) { const y = 1.12 + k * .48; box(g, 3.8, .04, .3, X - .8, y, WZ + .02, flat('#8a5a34'));
    for (let i = 0; i < 14; i++) { const b = (i + k) % 4 === 3 ? bagel(g, .085) : donut(g, .085, i * 3 + k * 5); b.position.set(X - 2.55 + i * .26 + (k % 2) * .1, y + .06, WZ + .05 + (i % 2) * .05); b.rotation.x = 1.15; } }
  for (const dx of [-2.75, -.8, 1.15]) box(g, .1, 1.6, .16, X + dx, 1.72, WZ + .05, green);
  box(g, 4.0, .1, .16, X - .8, 2.52, WZ + .05, green);
  // the door on the right, with a little window
  box(g, .95, 2.1, .1, X + 2.0, 1.05, WZ + .02, green); glowPlane(g, .6, .7, X + 2.0, 1.55, WZ + .09, textTex([], 8, 8, '#f8e0b0', '#000'), 1.0);
  ball(g, .035, X + 1.65, 1.0, WZ + .1, flat('#e8c040'));
  // the awning
  const aw = new THREE.Mesh(new THREE.PlaneGeometry(6.4, 1.1), new THREE.MeshLambertMaterial({ map: awningTex(), side: THREE.DoubleSide })); aw.position.set(X, 2.85, WZ + .5); aw.rotation.x = -1.0; g.add(aw);
  for (let i = 0; i < 16; i++) { const m = new THREE.Mesh(new THREE.CircleGeometry(.2, 16, 0, Math.PI), new THREE.MeshLambertMaterial({ color: i % 2 ? '#f6efe2' : '#d8383a', side: THREE.DoubleSide })); m.position.set(X - 3.0 + i * .4, 2.53, WZ + .95); m.rotation.z = Math.PI; g.add(m); }
  box(g, 2.6, .5, .08, X, 3.9, WZ, painted(textTex([['BAGELS', 150, 128, '#ffd84a']], 1024, 200, '#24523a', '#fff', 800, '#f4ead8')));
  // dressing: plants in pots, a menu board, wall lamps, a bench
  for (const dx of [-3.25, 3.2]) { cyl(g, .22, .16, .45, X + dx, .22, WZ + .35, flat('#c8643a')); const leaf = flat('#3a9a4a');
    for (let i = 0; i < 10; i++) { const a = i / 10 * 6.283; const m = ball(g, .16, X + dx + Math.cos(a) * .16, .7 + (i % 3) * .14, WZ + .35 + Math.sin(a) * .13, leaf, [.45, 1.1, .12]); m.rotation.set(Math.sin(a) * .6, a, Math.cos(a) * .6); } }
  box(g, .7, 1.0, .05, X + 2.95, 1.4, WZ + .08, flat('#2a2a2a')); box(g, .8, 1.1, .03, X + 2.95, 1.4, WZ + .05, flat('#8a5a34'));
  plane(g, .62, .9, X + 2.95, 1.4, WZ + .11, painted(textTex([['MENU', 60, 70, '#ffd84a'], ['bagel  $2', 34, 160, '#fff'], ['tea  $1', 34, 220, '#fff'], ['tray  $15', 34, 280, '#fff']], 320, 400, '#2a2a2a', '#fff')));
  for (const dx of [-3.0, 1.35]) { box(g, .12, .2, .1, X + dx, 2.3, WZ + .05, flat('#2a2a2a')); lamp(g, new THREE.SphereGeometry(.07, 12, 8), X + dx, 2.25, WZ + .14, HDR(3.2, 2.6, 1.5)); }
  // the café table, two stools, two glasses of tea, the plate
  cyl(g, TR, TR, .05, TBL.x, TBL.y - .025, TBL.z, cream, [0, 0, 0], 40); cyl(g, TR + .01, TR + .01, .02, TBL.x, TBL.y - .055, TBL.z, flat('#c8b89a'), [0, 0, 0], 40); cyl(g, .045, .045, .72, TBL.x, .36, TBL.z, flat('#3a3a40')); cyl(g, .28, .3, .03, TBL.x, .015, TBL.z, flat('#3a3a40'));
  for (const P of [YOUSH, JAKESH]) { cyl(g, .19, .19, .05, P.x, .5, P.z + .05, flat('#8a5a34')); for (const [dx, dz] of [[-.12, -.1], [.12, -.1], [0, .13]]) cyl(g, .016, .016, .5, P.x + dx, .25, P.z + .05 + dz, flat('#5a3a24'), [0, 0, 0], 6); }
  const tea = new THREE.MeshLambertMaterial({ color: '#b8402a', transparent: true, opacity: .9 }), glass = new THREE.MeshLambertMaterial({ color: '#e8f4ff', transparent: true, opacity: .5 });
  for (const dx of [-.36, .36]) { cyl(g, .04, .032, .11, TBL.x + dx, TBL.y + .055, TBL.z + .08, glass, [0, 0, 0], 14); cyl(g, .036, .029, .085, TBL.x + dx, TBL.y + .047, TBL.z + .08, tea, [0, 0, 0], 14); cyl(g, .07, .07, .01, TBL.x + dx, TBL.y + .005, TBL.z + .08, flat('#f4ece0'), [0, 0, 0], 16); }
  cyl(g, .2, .17, .018, TBL.x, TBL.y + .009, TBL.z + .02, flat('#fbf8f0'), [0, 0, 0], 28);
  dyn.bagel = bagel(g, .1); dyn.halves = [halfBagel(g, .1, -1), halfBagel(g, .1, 1)];
  dyn.tray = new THREE.Group(); g.add(dyn.tray); box(dyn.tray, .5, .03, .36, 0, .015, 0, flat('#a86a3a'));
  for (let i = 0; i < 8; i++) { const b = bagel(dyn.tray, .06); b.position.set(-.18 + (i % 4) * .12, .045 + Math.floor(i / 4) * .02, -.08 + Math.floor(i / 4) * .15); }
  dyn.tray.position.set(TBL.x, TBL.y, TBL.z + .02); dyn.tray.scale.setScalar(1.3);
  // Jake's phone on the table (screen glows when it lights up), the check
  dyn.phone = new THREE.Group(); g.add(dyn.phone); dyn.phone.scale.setScalar(1.3); box(dyn.phone, .08, .01, .15, 0, 0, 0, flat('#1a1a22'));
  dyn.phoneScreen = new THREE.Mesh(new THREE.PlaneGeometry(.07, .135), new THREE.MeshBasicMaterial({ color: HDR(1.4, 1.6, 2.0) })); dyn.phoneScreen.rotation.x = -Math.PI / 2; dyn.phoneScreen.position.y = .006; dyn.phoneScreen.layers.set(1); dyn.phone.add(dyn.phoneScreen);
  dyn.phone.position.set(TBL.x + .32, TBL.y + .008, TBL.z - .2); dyn.phone.rotation.y = .3;
  dyn.check = new THREE.Mesh(new THREE.PlaneGeometry(.4, .175), new THREE.MeshLambertMaterial({ map: checkTex(), side: THREE.DoubleSide })); dyn.check.rotation.x = -Math.PI / 2; g.add(dyn.check); dyn.check.userData.noShadow = true;
  dyn.check.position.set(TBL.x - .14, TBL.y + .004, TBL.z + .14); dyn.check.rotation.z = .12;
  rig(scene, 'shop', X, { hemi: ['#fff4e0', '#8a7058', 1.7], key: ['#ffe8c8', 24] });
  sets.shop = { g }; shadows(g);
}

// ---------------------------------------------------------------- BEDROOM (x = 100): night, he gets the bed
const BED = { x0: BD - 1.25, x1: BD + 1.0, z: -1.7, top: .55 };
function buildBed(scene) {
  const X = BD, g = new THREE.Group(); scene.add(g);
  box(g, 12, .1, 10, X, -.05, 1, painted(woodTex({ base: '#9a6a4a', rep: [6, 5] })));
  plane(g, 2.6, 1.3, X + .1, .01, -.4, painted(rugTex('#6a4ab8')), 0).rotation.x = -Math.PI / 2;
  const WZ = -2.3; box(g, 12, 3.4, .1, X, 1.7, WZ - .05, painted(starPaperTex()));
  box(g, 12, .13, .03, X, .065, WZ + .01, flat('#f6efe4')); box(g, 12, .2, 10, X, 3.4, 1, flat('#e8e0f0'));
  // the window with the night, curtains
  box(g, 1.2, 1.1, .06, X + 1.9, 2.0, WZ + .02, flat('#f4ece0')); glowPlane(g, 1.05, .95, X + 1.9, 2.0, WZ + .06, nightTex(), 1.0);
  box(g, .04, .95, .04, X + 1.9, 2.0, WZ + .08, flat('#f4ece0'));
  for (const s of [-1, 1]) box(g, .3, 1.5, .04, X + 1.9 + s * .72, 1.9, WZ + .12, flat('#e8a83a'));
  // the bed: frame, mattress, pillow, the blanket (in front of the lying card)
  const wood = flat('#7a4a2a');
  box(g, BED.x1 - BED.x0, .32, 1.0, (BED.x0 + BED.x1) / 2, .2, BED.z, wood); box(g, .08, 1.0, 1.0, BED.x0 - .04, .5, BED.z, wood);
  box(g, BED.x1 - BED.x0 - .04, .2, .95, (BED.x0 + BED.x1) / 2, .45, BED.z, flat('#f4f0f8'));
  ball(g, .3, BED.x0 + .32, .62, BED.z - .05, flat('#fbf8f0'), [1, .45, .8]);
  box(g, 1.5, .26, .3, BD + .2, .62, BED.z + .38, painted(quiltTex()));
  // the floor bed: a thin mat, a pillow, a blanket
  box(g, 2.1, .06, .7, BD - .05, .03, -.55, flat('#c8c0d8')); ball(g, .18, BD - .95, .1, -.6, flat('#fbf8f0'), [1, .45, .8]);
  box(g, 1.45, .14, .3, BD + .25, .1, -.32, painted(quiltTex('#5ab0a8')));
  // nightstand, lamp, a poster, a shelf
  box(g, .45, .5, .4, BED.x1 + .4, .25, BED.z - .2, wood); cyl(g, .06, .08, .25, BED.x1 + .4, .62, BED.z - .2, flat('#3a3a48'));
  const sh = new THREE.Mesh(new THREE.CylinderGeometry(.1, .17, .2, 20, 1, true), new THREE.MeshLambertMaterial({ color: '#f4e0a8', side: THREE.DoubleSide })); sh.position.set(BED.x1 + .4, .82, BED.z - .2); g.add(sh);
  lamp(g, new THREE.SphereGeometry(.05, 12, 8), BED.x1 + .4, .78, BED.z - .2, HDR(3.2, 2.6, 1.5));
  plane(g, .6, .8, X - 1.5, 1.2, WZ + .02, painted(textTex([['GAME', 64, 90, '#ffd84a'], ['OVER', 64, 170, '#e8483a']], 300, 400, '#2a2a4a', '#fff', 800, '#ffffff')));
  box(g, 1.0, .04, .25, X - 1.5, 1.8, WZ + .12, wood); const R = rng(5); for (let i = 0; i < 9; i++) box(g, .06, .2 + R() * .1, .16, X - 1.9 + i * .09, 1.92, WZ + .12, flat(['#e8483a', '#3a7ad8', '#f4c040', '#3aa87a'][i % 4]));
  const L = rig(scene, 'bed', X, { hemi: ['#b8c8ff', '#3a3060', 1.0], key: ['#c8d4ff', 14], fill: '#8a9aff', rim: '#ffd8a0' });
  { const p = new THREE.PointLight('#ffc880', 2.4, 4, 1.4); p.position.set(BED.x1 + .4, .9, BED.z + .2); L.add(p); }
  sets.bed = { g }; shadows(g);
}

// ---------------------------------------------------------------- HOME (x = 200): the dining table (left), the photo wall (right)
const DT = V(HM - 1.6, .74, -1.25), PH = V(HM + 2.0, 0, -1.75);
function buildHome(scene) {
  const X = HM, g = new THREE.Group(); scene.add(g);
  box(g, 14, .1, 10, X, -.05, 1, painted(woodTex({ base: '#b8865a', rep: [7, 5] })));
  const WZ = -2.4, paper = painted(stripeTex('#e8c89a', [8, 1.5]));
  box(g, 14, 3.4, .1, X, 1.7, WZ - .05, paper); box(g, 14, .2, 10, X, 3.4, 1, flat('#f4ece0'));
  box(g, 14, .13, .03, X, .065, WZ + .01, flat('#f6efe4')); box(g, 14, .1, .1, X, 3.32, WZ + .04, flat('#f6efe4')); box(g, 14, .06, .04, X, .95, WZ + .02, flat('#a8703a'));
  // dining table, chairs, plates, a pot, a pendant lamp, a sideboard with a plant, a window
  const wood = flat('#8a5a34'), dk = flat('#5a3a24');
  box(g, 2.0, .06, .9, DT.x, DT.y - .03, DT.z, wood); for (const dx of [-.92, .92]) for (const dz of [-.38, .38]) box(g, .06, .71, .06, DT.x + dx, .355, DT.z + dz, dk);
  box(g, 2.06, .02, .96, DT.x, DT.y + .005, DT.z, flat('#f4f0e6'));
  for (const dx of [-.7, 0, .7]) { cyl(g, .12, .1, .015, DT.x + dx, DT.y + .02, DT.z + .2, flat('#fbf8f0'), [0, 0, 0], 24); cyl(g, .07, .07, .01, DT.x + dx, DT.y + .03, DT.z + .2, flat('#e8883a'), [0, 0, 0], 20); }
  cyl(g, .16, .14, .16, DT.x, DT.y + .09, DT.z - .15, flat('#c8384a'), [0, 0, 0], 24); cyl(g, .03, .03, .02, DT.x, DT.y + .18, DT.z - .15, flat('#2a2a2a'));
  for (const dx of [-.04, .3]) cyl(g, .03, .025, .12, DT.x + dx + .2, DT.y + .07, DT.z + .25, new THREE.MeshLambertMaterial({ color: '#e8f4ff', transparent: true, opacity: .55 }), [0, 0, 0], 12);
  cyl(g, .006, .006, .7, DT.x, 3.0, DT.z, flat('#2a2a34'), [0, 0, 0], 6);
  const shd = new THREE.Mesh(new THREE.CylinderGeometry(.1, .32, .25, 24, 1, true), new THREE.MeshLambertMaterial({ color: '#f4c040', side: THREE.DoubleSide })); shd.position.set(DT.x, 2.55, DT.z); g.add(shd);
  lamp(g, new THREE.SphereGeometry(.07, 12, 8), DT.x, 2.47, DT.z, HDR(3.4, 2.8, 1.8));
  box(g, 1.2, 1.0, .06, DT.x, 1.95, WZ + .02, flat('#f4ece0')); glowPlane(g, 1.05, .85, DT.x, 1.95, WZ + .06, pictureTex('#bfe4f8', 6), 1.1);
  for (const s of [-1, 1]) box(g, .3, 1.5, .04, DT.x + s * .72, 1.9, WZ + .12, flat('#3a6ab8'));
  box(g, 1.2, .8, .4, X - 3.6, .4, WZ + .25, wood); cyl(g, .12, .1, .22, X - 3.4, .91, WZ + .25, flat('#c8643a'));
  const leaf = flat('#3a9a4a'); for (let i = 0; i < 8; i++) { const a = i / 8 * 6.283; const m = ball(g, .1, X - 3.4 + Math.cos(a) * .1, 1.15 + (i % 3) * .09, WZ + .25 + Math.sin(a) * .08, leaf, [.45, 1.1, .12]); m.rotation.set(Math.sin(a) * .6, a, Math.cos(a) * .6); }
  // the photo wall: frames, a tripod camera to the left
  for (const [dx, y, w, h, s] of [[-.9, 2.25, .5, .4, 2], [.85, 2.3, .45, .55, 3], [0, 2.55, .6, .42, 4]]) { box(g, w + .06, h + .06, .03, PH.x + dx, y, WZ + .02, flat('#a8703a')); plane(g, w, h, PH.x + dx, y, WZ + .04, painted(pictureTex(['#9ad0e8', '#f8c8a8', '#c8b8f8'][s % 3], s))); }
  cyl(g, .1, .1, .5, PH.x + 1.55, .25, WZ + .3, flat('#c8643a')); for (let i = 0; i < 9; i++) { const a = i / 9 * 6.283; const m = ball(g, .14, PH.x + 1.55 + Math.cos(a) * .12, .7 + (i % 3) * .16, WZ + .3 + Math.sin(a) * .1, leaf, [.45, 1.1, .12]); m.rotation.set(Math.sin(a) * .6, a, Math.cos(a) * .6); }
  const tp = new THREE.Group(); g.add(tp); tp.position.set(PH.x - 1.25, 0, -.2);
  for (const a of [0, 2.1, 4.2]) { const l = cyl(tp, .012, .012, 1.3, Math.cos(a) * .15, .62, Math.sin(a) * .15, flat('#2a2a34'), [Math.sin(a) * .12, 0, -Math.cos(a) * .12], 6); }
  box(tp, .22, .15, .12, 0, 1.32, 0, flat('#2a2a34')); cyl(tp, .05, .05, .1, 0, 1.32, .1, flat('#4a4a5a'), [Math.PI / 2, 0, 0], 16);
  const L = rig(scene, 'home', X, { hemi: ['#fff0dc', '#7a5a48', 1.55] });
  { const p = new THREE.PointLight('#ffc880', 2.6, 5, 1.3); p.position.set(DT.x, 2.3, DT.z + .3); L.add(p); }
  spot(L, '#ffe4c0', 18, [PH.x + .3, 3.2, 2.8], [PH.x, .8, -1.6], .8);
  sets.home = { g }; shadows(g);
}

// ---------------------------------------------------------------- STREET (x = 300): the house, the old car for sale
const CAR = V(ST + .7, 0, -1.65);
function buildStreet(scene) {
  const X = ST, g = new THREE.Group(); scene.add(g);
  box(g, 16, .1, 10, X, -.05, 1, painted(stoneTex({ base: '#8a8a92', seam: '#6a6a72', bw: 256, bh: 256, rep: [6, 4] })));
  box(g, 16, .12, 1.8, X, .02, -2.4, painted(stoneTex({ base: '#d8ccbc', seam: '#b4a898', bw: 128, bh: 128, rep: [10, 2] })));
  const WZ = -3.3; box(g, 16, 5, .2, X, 2.5, WZ - .1, painted(stoneTex({ base: '#c8704a', seam: '#9a4a30', bw: 96, bh: 40, rep: [14, 7] })));
  for (const dx of [-3.2, -1.4, 2.6]) { box(g, 1.0, 1.3, .1, X + dx, 2.0, WZ + .02, flat('#f4ece0')); glowPlane(g, .85, 1.15, X + dx, 2.0, WZ + .08, textTex([], 8, 8, '#bfe0f0', '#000'), 1.0);
    box(g, .04, 1.15, .04, X + dx, 2.0, WZ + .1, flat('#f4ece0')); box(g, 1.2, .08, .2, X + dx, 1.32, WZ + .1, flat('#f4ece0'));
    for (let i = 0; i < 4; i++) ball(g, .08, X + dx - .3 + i * .2, 1.42, WZ + .14, flat(['#e8483a', '#f4c040', '#ff8ab0', '#e8483a'][i])); }
  box(g, 1.0, 2.2, .1, X + .6, 1.1, WZ + .02, flat('#3a6a8a')); ball(g, .035, X + .95, 1.05, WZ + .1, flat('#e8c040')); box(g, 1.3, .1, .5, X + .6, .05, WZ + .25, flat('#b8aca0'));
  cyl(g, .05, .07, 3.2, X - 4.2, 1.6, -1.9, flat('#2a2a34'), [0, 0, 0], 10); lamp(g, new THREE.SphereGeometry(.14, 14, 10), X - 4.2, 3.25, -1.9, HDR(2.6, 2.3, 1.6));
  for (const dx of [-2.3, 1.8]) { cyl(g, .2, .15, .4, X + dx, .28, WZ + .4, flat('#c8643a')); const leaf = flat('#3a9a4a'); for (let i = 0; i < 9; i++) { const a = i / 9 * 6.283; const m = ball(g, .14, X + dx + Math.cos(a) * .14, .7 + (i % 3) * .12, WZ + .4 + Math.sin(a) * .1, leaf, [.45, 1.1, .12]); m.rotation.set(Math.sin(a) * .6, a, Math.cos(a) * .6); } }
  // the old boxy sedan (side on), cream paint, chrome bumpers
  const cg = new THREE.Group(); g.add(cg); cg.position.copy(CAR);
  const paint = flat('#efe3c4'), chrome = flat('#d8dce4'), tyre = flat('#1e1e24'), glassM = flat('#9ac4dc');
  box(cg, 2.5, .5, 1.05, 0, .52, 0, paint); box(cg, 1.35, .46, .98, -.1, 1.0, 0, paint);
  box(cg, .6, .36, 1.0, -.38, 1.0, 0, glassM); box(cg, .55, .36, 1.0, .3, 1.0, 0, glassM); box(cg, .08, .4, 1.02, -.04, 1.0, 0, paint);
  for (const s of [-1, 1]) { box(cg, .06, .1, 1.1, s * 1.26, .38, 0, chrome); box(cg, .03, .14, .22, s * 1.255, .58, .32, flat(s > 0 ? '#ffe8a0' : '#e8483a')); box(cg, .03, .14, .22, s * 1.255, .58, -.32, flat(s > 0 ? '#ffe8a0' : '#e8483a')); }
  for (const dx of [-.8, .8]) for (const dz of [-.5, .5]) { cyl(cg, .22, .22, .16, dx, .22, dz, tyre, [Math.PI / 2, 0, 0], 20); cyl(cg, .11, .11, .17, dx, .22, dz, chrome, [Math.PI / 2, 0, 0], 16); }
  box(cg, 2.4, .04, .02, 0, .62, .53, chrome);
  dyn.signFor = textTex([['FOR SALE', 74, 90, '#e8323a'], ['$10,000,000', 44, 170, '#2a1a2c']], 400, 240, '#ffffff', '#000', 800, '#e8323a');
  dyn.signNot = textTex([['NOT', 70, 70, '#2a1a2c'], ['FOR SALE', 74, 160, '#e8323a']], 400, 240, '#ffffff', '#000', 800, '#2a1a2c');
  dyn.sign = plane(cg, .5, .3, .3, 1.0, .51, new THREE.MeshLambertMaterial({ map: dyn.signFor }));
  rig(scene, 'street', X, { hemi: ['#fff6e8', '#8a8070', 1.7], key: ['#fff0d8', 26], fill: '#cfe0ff' });
  sets.street = { g }; shadows(g);
}

// ---------------------------------------------------------------- DUBAI (x = 400): the office with the skyline
function buildDubai(scene) {
  const X = DB, g = new THREE.Group(); scene.add(g);
  box(g, 14, .1, 10, X, -.05, 1, painted(stoneTex({ base: '#efe8dc', seam: '#d8d0c0', bw: 256, bh: 256, rep: [7, 5] })));
  const WZ = -2.7; glowPlane(g, 7.2, 3.2, X, 1.75, WZ, skylineTex(), 1.15);
  for (let i = 0; i <= 6; i++) box(g, .08, 3.4, .1, X - 3.6 + i * 1.2, 1.7, WZ + .05, flat('#3a3a44')); box(g, 7.4, .12, .12, X, .12, WZ + .05, flat('#3a3a44')); box(g, 7.4, .2, 10, X, 3.4, 1, flat('#2a2a30'));
  for (const s of [-1, 1]) plane(g, 10, 3.4, X + s * 3.7, 1.7, 1, flat('#d8c8a8'), -s * Math.PI / 2);
  // the glass table, a gold bowl, a plant, a logo on a stand
  box(g, 2.2, .05, .9, X + .2, .74, -1.0, new THREE.MeshLambertMaterial({ color: '#cfe8f0', transparent: true, opacity: .55 }));
  for (const dx of [-1, 1]) box(g, .05, .72, .8, X + .2 + dx * 1.0, .36, -1.0, flat('#c8a040'));
  cyl(g, .16, .1, .1, X + .2, .82, -1.0, flat('#e8c040'), [0, 0, 0], 24);
  for (const dz of [-.1, .15]) box(g, .3, .01, .22, X - .3, .775, -1.0 + dz, flat('#fbf8f0'));
  cyl(g, .24, .2, .6, X + 2.8, .3, -2.0, flat('#f4ece0')); const leaf = flat('#3a9a4a'); for (let i = 0; i < 12; i++) { const a = i / 12 * 6.283; const m = ball(g, .2, X + 2.8 + Math.cos(a) * .2, .9 + (i % 3) * .2, -2.0 + Math.sin(a) * .16, leaf, [.45, 1.2, .12]); m.rotation.set(Math.sin(a) * .6, a, Math.cos(a) * .6); }
  const L = rig(scene, 'dubai', X, { hemi: ['#fff0d0', '#8a6a48', 1.6], key: ['#ffe0b0', 24], rim: '#ffc870' });
  spot(L, '#ffc870', 16, [X, 2.0, WZ + .3], [X, 1.0, 0], .9, 1024);
  sets.dubai = { g }; shadows(g);
}

// ---------------------------------------------------------------- DOOR (x = 500): night, the night of your breakup
function buildDoor(scene) {
  const X = DR, g = new THREE.Group(); scene.add(g);
  box(g, 12, .1, 10, X, -.05, 1, painted(stoneTex({ base: '#6a6a78', seam: '#4a4a58', bw: 128, bh: 128, rep: [8, 6] })));
  const WZ = -2.1; box(g, 12, 4, .2, X, 2, WZ - .1, painted(stoneTex({ base: '#8a6a60', seam: '#5a443e', bw: 96, bh: 40, rep: [12, 6] })));
  box(g, 1.6, .25, .9, X, .125, WZ + .45, flat('#9a9aa4')); box(g, 1.6, .12, .4, X, .3, WZ + .2, flat('#a8a8b2'));
  box(g, 1.1, 2.3, .08, X, 1.45, WZ + .02, flat('#5a3a2a')); for (const s of [-1, 1]) box(g, .1, 2.4, .14, X + s * .6, 1.5, WZ + .04, flat('#e8e0d0')); box(g, 1.3, .12, .14, X, 2.65, WZ + .04, flat('#e8e0d0'));
  ball(g, .035, X + .38, 1.4, WZ + .1, flat('#e8c040')); box(g, .3, .2, .03, X, 2.2, WZ + .07, painted(textTex([['12', 120, 128, '#2a2a2a']], 256, 200, '#f4ece0', '#000')));
  box(g, .14, .26, .12, X + .95, 2.1, WZ + .06, flat('#2a2a2a')); lamp(g, new THREE.SphereGeometry(.08, 12, 8), X + .95, 2.08, WZ + .14, HDR(3.4, 2.7, 1.5));
  box(g, .3, .4, .14, X - 1.15, 1.2, WZ + .07, flat('#3a5a8a'));
  cyl(g, .18, .14, .38, X - 1.0, .19, WZ + .5, flat('#c8643a')); const leaf = flat('#2a7a3a'); for (let i = 0; i < 8; i++) { const a = i / 8 * 6.283; const m = ball(g, .13, X - 1.0 + Math.cos(a) * .12, .6 + (i % 3) * .11, WZ + .5 + Math.sin(a) * .1, leaf, [.45, 1.1, .12]); m.rotation.set(Math.sin(a) * .6, a, Math.cos(a) * .6); }
  const L = rig(scene, 'door', X, { hemi: ['#8a9ad8', '#2a2440', 1.1], key: ['#aab8ff', 12], fill: '#6a7ad8', rim: '#ffc880' });
  { const p = new THREE.PointLight('#ffb860', 3.2, 4.5, 1.4); p.position.set(X + .95, 2.0, WZ + .5); L.add(p); }
  sets.door = { g }; shadows(g);
}

// ---------------------------------------------------------------- CAST
const KID = { bodyW: 186, limb: 15, collar: true };
export const LOOK = {
  you: { ...KID, cloth: '#f08a2a', hairStyle: 'crop', hairColor: '#2a1a14', height: 1.9, pocket: true, pants: '#3a5078' },
  jake: { ...KID, cloth: '#3a6ab8', hairStyle: 'spiky', hairColor: '#f4c430', height: 1.93, pants: '#2e2e3a' },
  dad: { ...KID, cloth: '#6a7a52', hairStyle: 'crop', hairColor: '#a8a8a8', mustache: '#8a8a8a', height: 1.98, bodyW: 204, buttons: '#e8d8a0', pants: '#6a5440' },
  bro: { ...KID, cloth: '#3aa87a', hairStyle: 'crop', hairColor: '#2a1a14', height: 1.5, bodyW: 170, pants: '#3a5a8a' },
  inv1: { ...KID, cloth: '#2a2a38', hairStyle: 'crop', hairColor: '#1a1414', height: 1.95, tie: '#e8c040', pants: '#2a2a38' },
  inv2: { ...KID, cloth: '#f4f0e6', hairStyle: 'crop', hairColor: '#3a2a24', height: 1.9, tie: '#c8a040', beard: true, pants: '#e4ded0' },
};
const SIT = { you: 'youS', jake: 'jakeS', dad: 'dadS', bro: 'broS' };
const sitY = (seat, k) => seat - .272 * LOOK[k].height;

// ---------------------------------------------------------------- CAMERA (every key pinned to a word)
let T;
function times() {
  T = {
    bro: W('Bro'), grumble: W('grumble') - .2, split: W('And'), goes: W('goes'), phone: W('His'), bal: W('Balance'), note: W('note'), test: W('Test'),
    testing: W("He's"), angel: W('angel'), cut: W('cut'), morn: W('send', 3) - .2, two: W('two'), tray: W("don't") - .2, whole: W('whole'),
    night: W('When'), himbed: W('gets'), floor: W('floor'), dinner: W('dinner') - .25, jake: W('Jake'), act: W('Act'),
    photo: W('Next'), jspot: W('Jake', 2), car: W('Jake', 3), ten: W('ten'),
    dubai: W('Bro', 2), sold: W('sold'), sued: W('sued'), lost: W('lost'), notsale: W('Suddenly'), backCut: W('And', 2), back: W('back'),
    straight: W('keep') - .15, worry: W("Don't", 2),
    day30: W('Day', 3), check: W('pulls'), tenm: W('Ten', 2), speech: W("There's"), saw: W('saw'), half: W('always'), thisMonth: W('month') - .3,
    choice: W('money') - .2, take: W('Take'), choose: W('Choose'), still: W("You'll"),
    splits: W('splits'), walks: W('walks'), table: W('On'), dadph: W('That'), jmsg: W("It's"), would: W('Would'), follow: W('Follow'),
  };
}
function cameraPath() {
  const c = (t, pos, look, fov = 50, o = {}) => ({ t, move: 'cut', pos, look, fov, creep: .3, ...o });
  const wh = (t, pos, look, fov = 50, o = {}) => ({ t, dur: .3, move: 'whip', pos, look, fov, creep: .3, ...o });
  const shopWide = [[SH, 1.5, 3.6], [SH, 1.12, -1.1], 54];
  const youC = [[SH - .42, 1.6, 1.8], [SH - .68, 1.72, -1.25], 46], jakeC = [[SH + .42, 1.6, 1.8], [SH + .68, 1.72, -1.25], 46];
  const tableC = [[SH + .05, 1.45, .75], [SH, .78, -.85], 44];
  const photoW = [[PH.x + .3, 1.5, 3.4], [PH.x + .3, 1.25, -1.7], 54];
  const keys = [
    { t: 0, move: 'cut', pos: jakeC[0], look: jakeC[1], fov: 46, creep: .3 },
    c(T.bro - .05, ...jakeC),
    c(T.grumble - .05, ...youC),
    c(T.split - .05, [SH, 1.45, 1.7], [SH, .95, -1.0], 48, { creep: .4 }),
    c(T.goes - .05, ...shopWide),
    c(T.phone - .05, [SH + .38, 1.15, -.25], [SH + .32, .74, -1.05], 40, { creep: .6 }),
    c(T.testing - .05, [SH - .42, 1.6, 1.8], [SH - .68, 1.8, -1.25], 48, { creep: .5 }),
    wh(T.morn - .05, ...shopWide),
    c(T.tray - .05, ...tableC),
    wh(T.night - .05, [BD - .25, 1.95, 2.9], [BD - .25, .55, -1.1], 56),
    wh(T.dinner - .05, [DT.x, 1.65, 3.3], [DT.x, 1.25, -1.4], 56),
    wh(T.photo - .05, ...photoW),
    c(T.jspot - .05, [PH.x - .1, 1.55, 2.2], [PH.x - .1, 1.45, -1.7], 50, { creep: .5 }),
    wh(T.car - .05, [ST - .35, 1.6, 4.4], [ST - .3, 1.2, -1.3], 56),
    c(T.ten - .05, [ST + .4, 1.3, 1.6], [ST + .7, 1.0, -1.2], 46),
    wh(T.dubai - .05, [DB + .1, 1.6, 3.6], [DB + .1, 1.3, -1.4], 54),
    c(T.sued - .05, [DB - .3, 1.6, 2.0], [DB - .3, 1.75, -1.4], 48, { creep: .5 }),
    wh(T.notsale - .05, [ST - .3, 1.5, 2.7], [ST - .3, 1.15, -1.1], 54),
    wh(T.backCut - .05, ...photoW),
    c(T.straight - .05, [PH.x + .22, 1.55, 2.4], [PH.x + .22, 1.4, -1.7], 52, { creep: .4 }),
    wh(T.day30 - .05, ...shopWide),
    c(T.check - .05, ...jakeC),
    c(T.tenm - .05, [SH + .22, 1.3, .45], [SH + .45, 1.08, -1.05], 40, { creep: .5 }),
    c(T.speech - .05, ...jakeC),
    c(T.saw - .05, ...youC),
    c(T.half - .05, ...tableC),
    c(T.thisMonth - .05, ...jakeC),
    c(T.choice - .05, ...shopWide),
    c(T.take - .05, ...tableC),
    c(T.still - .05, ...youC),
    c(T.splits - .05, ...shopWide),
    c(T.table - .05, [SH + .02, 1.25, .35], [SH - .05, .76, -.8], 38, { creep: .6 }),
  ];
  const cp = new CamPath(keys, { fps: FPS });
  cp.kick(T.split + .25, .2); cp.kick(T.sued + .02, .4); cp.kick(T.notsale + .1, .3); cp.kick(T.take + .1, .25);
  return cp;
}

// ---------------------------------------------------------------- SETUP
export async function setup(ctx) {
  C = ctx; W = wordTimes(ctx.words); times();
  GROUPS = groupPhrases(ctx.words, CAPTION.maxChars);
  DUR = Math.ceil((ctx.words[ctx.words.length - 1].end + 1.4) * FPS) / FPS;
  const { scene } = ctx;
  scene.background = new THREE.Color('#2a3048');
  buildShop(scene); buildBed(scene); buildHome(scene); buildStreet(scene); buildDubai(scene);
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, scene);
  for (const [k, s] of Object.entries(SIT)) cast[s] = new Toon({ ...LOOK[k], body: 'seat' }, scene);
  dyn.armY = new Arm3D(scene, cast.youS); dyn.armJ = new Arm3D(scene, cast.jakeS);
  dyn.sparkle = new Smoke(scene, { color: '#ffe680', maxPoints: 200, H: ctx.H, additive: true });
  dyn.cam = cameraPath();
}

// ---------------------------------------------------------------- PER FRAME
const GRADE = { shop: [1.03, 1.0, .96], bed: [.92, .96, 1.08], home: [1.03, 1.0, .97], street: [1.02, 1.0, .98], dubai: [1.06, 1.0, .92], door: [.9, .95, 1.1] };
const SHADE = { shop: '#e6dce4', bed: '#cfd0ec', home: '#e6dce4', street: '#e4e0e8', dubai: '#ecdcd0', door: '#c8cce8' };
const KEYPOS = { shop: V(SH + 1.2, 3.3, 3.0), bed: V(BD + 1.2, 3.3, 3.0), home: V(HM + 1.2, 3.3, 3.0), street: V(ST + 1.2, 3.3, 3.0), dubai: V(DB + 1.2, 3.3, 3.0), door: V(DR + 1.2, 3.3, 3.0) };
const walkTo = (t, t0, t1, a, b) => { const k = S(lin(t, t0, t1)); return [lerp(a.x, b.x, k), lerp(a.z, b.z, k), t > t0 && t < t1]; };
const FULLCARD = t => t < T.bro - .05 || (t >= T.bal - .05 && t < T.testing - .05) || (t >= T.dadph - .05 && t < T.would - .05) || t >= T.would - .05;

export function frame(t, ctx) {
  const { cam } = ctx;
  if (FULLCARD(t)) { dyn.where = 'card'; return { skip3d: true, bg: '#0e0c18' }; }
  const cp = dyn.cam.apply(cam, t);
  const px = cam.position.x;
  let where = 'shop', best = 1e9; for (const [k, x] of Object.entries(SETX)) { const d = Math.abs(px - x); if (d < best) { best = d; where = k; } }
  for (const k of Object.keys(sets)) sets[k].g.visible = k === where;
  for (const [k, L] of Object.entries(dyn.rigs)) L.visible = k === where;
  ctx.scene.fog = new THREE.Fog('#2a2a34', 30, 80);
  for (const c of Object.values(cast)) { c.hide(); c.mesh.rotation.z = 0; }
  dyn.armY.hide(); dyn.armJ.hide();
  dyn.sparkle.wisps.length = 0;

  const tint = [1, 1, 1].map((v, i) => v / GRADE[where][i]), shadeC = SHADE[where];
  const bl = (seed, ...sw) => blinkAt(t, seed, sw, FPS);
  const keyPos = KEYPOS[where];
  const talk = (a, b) => t >= a && t < b ? flap(ctx.env, t, FPS) : 0;
  const put = (name, x, z, p, { y = 0, scale = 1, pitch = 0, lie = 0 } = {}) => {
    const c = cast[name]; c.show(); c.place(x, y, z, cam, tint, scale, pitch);
    c.draw({ shade: shadeC, lit: -1, rim: RIM, ...p }); c.castFrom(keyPos);
    if (lie) { c.mesh.rotation.z = lie; c.caster.visible = false; c.shadow.visible = false; }
    return c;
  };
  const sit = (k, P, p, seat = .52) => put(SIT[k], P.x, P.z, p, { y: sitY(seat, k) });
  let focus = null;
  const look = { sat: 1.06, lift: [.06, .05, .09], bloom: .5, vignette: .3, tint: GRADE[where], ao: .6, aoRadius: .4 };
  dyn.marks = {};
  const walkP = (on, ph = 0) => on ? { bob: Math.abs(Math.sin(t * 9 + ph)) * 8, armL: [20 + Math.sin(t * 9 + ph) * 16, 10], armR: [20 - Math.sin(t * 9 + ph) * 16, 10] } : {};

  // ================= SHOP: $20, the split, the phone, the angel, the tray; day 30 =================
  if (where === 'shop') {
    const fin = t >= T.day30 - .1;
    // the table: a whole bagel -> your hands split it / the tray / day 30: the check, then Jake splits it and takes his half
    const s0 = fin ? T.splits + .15 : T.split + .45;
    const splitK = S(lin(t, s0, s0 + .5));
    const trayOn = t >= T.tray - .05 && t < T.night;
    dyn.tray.visible = trayOn;
    const bagelOn = !trayOn && (fin || t < T.morn - .05);
    dyn.bagel.visible = bagelOn && splitK <= 0; dyn.bagel.position.set(TBL.x, TBL.y + .025, TBL.z + .02);
    const hp = i => { const s2 = i ? 1 : -1; return V(TBL.x + s2 * (.012 + .13 * splitK), TBL.y + .025 + .06 * Math.sin(Math.PI * splitK), TBL.z + .02); };
    dyn.halves.forEach((h, i) => { h.visible = bagelOn && splitK > 0; h.position.copy(hp(i)); });
    const jakeUp = fin && t >= T.walks - .5;                                  // he stands up and leaves with his half
    if (jakeUp) dyn.halves[1].visible = false;
    // the check: out of Jake's pocket into his hand ("pulls out a check"), on the table at "Take the check"
    dyn.check.visible = fin && t >= T.check;
    // the phone: Jake's, on the table while he is in the bathroom; it lights up
    const jakeAway = !fin && t >= T.goes + .9 && t < T.morn - .05;
    dyn.phone.visible = !fin && t >= T.goes && t < T.morn - .05;
    dyn.phoneScreen.material.color.copy(t >= T.phone ? HDR(2.2, 2.4, 2.8) : HDR(.2, .2, .25));
    // you
    const angel = t >= T.angel - .05 && t < T.morn - .05;
    const youExpr = fin ? (t >= T.splits ? 'worried' : t >= T.choice ? 'worried' : t >= T.check ? 'surprised' : 'neutral') :
      t < T.grumble ? 'neutral' : t < T.split ? 'angry' : t < T.testing ? (t >= T.bal ? 'surprised' : 'neutral') : angel ? 'smile' : t < T.morn ? 'smug' : 'grin';
    const sending = (t >= T.grumble && t < T.split) || (t >= T.morn && t < T.tray);
    const splitting = !fin && t >= T.split && t < T.split + 1.6;                // your hand pulls your half off
    const Y = put('youS', YOUSH.x, YOUSH.z, { expr: youExpr, look: .35, gazeX: .5, blink: bl(2, T.bal, T.check), brow: t >= T.grumble && t < T.split ? .8 : 0,
      mouth: talk(T.worry, T.day30), armR: sending ? [70, 40] : [30, 30], propR: sending ? 'phone' : undefined, noArmR: splitting, armL: [26, 20], sweat: fin && t >= T.choice ? .9 : 0 }, { y: sitY(.52, 'you') });
    if (splitting) dyn.armY.set(1, hp(0).add(V(-.03, .03, .02)), { sag: .08 });
    dyn.marks.you = Y.toWorld(0, 0);
    if (!jakeAway) {
      const jExpr = fin ? (t >= T.splits ? 'neutral' : t >= T.thisMonth && t < T.choice ? 'worried' : t >= T.half && t < T.thisMonth ? 'smile' : 'neutral') :
        t < T.grumble ? 'smile' : t < T.goes ? 'smile' : t < T.tray ? 'surprised' : 'grin';
      const jTalk = talk(T.bro, T.grumble + .2) || talk(T.speech, T.splits);
      const leaving = !fin && t >= T.goes && t < T.goes + .9;
      if (leaving || jakeUp) {                                                 // standing, walking off to the right
        const t0 = leaving ? T.goes : T.walks - .5, t1 = t0 + 1.25;
        const [x, z, w] = walkTo(t, t0, t1, V(JAKESH.x + .1, 0, JAKESH.z + .1), V(SH + 3.4, 0, -.8));
        if (t < t1) {
          const J = put('jake', x, z, { expr: jakeUp ? 'neutral' : 'smile', look: .7, gazeX: .7, blink: bl(4), ...walkP(w), armL: jakeUp ? [60, 60] : undefined, propL: undefined });
          if (jakeUp) { const hw2 = J.toWorld(-60, 420); dyn.halves[1].visible = true; dyn.halves[1].position.copy(hw2); }
        }
      } else {
        const holding = fin && t >= T.check && t < T.take + .5;                // the check in his hand
        const splitJ = fin && t >= T.splits && t < T.walks - .5;               // his hand pulls his half off
        const J = put('jakeS', JAKESH.x, JAKESH.z, { expr: jExpr, look: -.35, gazeX: -.5, blink: bl(4, T.check), mouth: jTalk,
          armL: !fin && t < T.grumble ? [60, 50] : [26, 20], propL: !fin && t < T.grumble ? 'phone' : undefined, noArmL: splitJ || holding,
          armR: [26, 20] }, { y: sitY(.52, 'jake') });
        dyn.marks.jake = J.toWorld(0, 0);
        if (splitJ) dyn.armJ.set(-1, hp(1).add(V(.03, .03, .02)), { sag: .08 });
        if (holding) {
          // held up in front of his chest (the arm is a 3D tube to it), slid onto the table at "Take"
          const up = J.toWorld(-60, 470).add(V(-.12, .02, .28)), k = S(lin(t, T.take, T.take + .5)), dst = V(TBL.x + .08, TBL.y + .006, TBL.z + .22);
          const pos = up.lerp(dst, k);
          dyn.check.position.copy(pos); dyn.check.rotation.set(-Math.PI / 2 * k, 0, .1 - .02 * k);
          dyn.armJ.set(-1, pos.clone().add(V(.15 - .07 * k, -.02, 0)), { sag: .05 });
        } else if (fin && t >= T.take + .5) { dyn.check.position.set(TBL.x + .08, TBL.y + .006, TBL.z + .22); dyn.check.rotation.set(-Math.PI / 2, 0, .12); }
      }
    }
    if (dyn.phone.visible && t >= T.phone) dyn.sparkle.wisps.push({ n: 10, size: .03, alpha: .7, speed: .5, seed: 3, path: (u, tt, i) => { const a = i * 2.4 + tt * 2; return [dyn.phone.position.x + Math.cos(a) * .14, TBL.y + .05 + ((i * .37 + u) % 1) * .28, dyn.phone.position.z + Math.sin(a) * .1]; } });
    focus = (t >= T.split - .05 && t < T.goes) || (t >= T.tray - .05 && t < T.night) || (fin && (t >= T.half - .05 && t < T.thisMonth || t >= T.take - .05 && t < T.still || t >= T.table - .05)) ? V(TBL.x, TBL.y, TBL.z) :
      t >= T.phone - .05 && t < T.testing ? dyn.phone.position.clone() : fin && t >= T.tenm - .05 && t < T.speech ? dyn.check.position.clone() : null;
    if (fin && t >= T.table) { look.vignette = .45; look.sat = .98; }
  }

  // ================= BEDROOM: you on the floor, him in the bed =================
  if (where === 'bed') {
    const L0 = 1.93 * .86;
    put('jake', BED.x1 - .05, BED.z, { expr: t >= T.himbed ? 'smug' : 'smile', look: .2, blink: bl(6), noArmL: true, noArmR: true }, { y: BED.top + .2, lie: Math.PI / 2 });
    put('you', BD + .85, -.55, { expr: 'worried', look: .2, blink: bl(7, T.floor), noArmL: true, noArmR: true }, { y: .2, lie: Math.PI / 2 });
    dyn.marks.jake = cast.jake.toWorld(0, 120); dyn.marks.you = cast.you.toWorld(0, 120);
    look.vignette = .38;
  }

  // ================= HOME: dinner, the family photo, "I've got you" =================
  if (where === 'home') {
    if (t < T.photo - .05) {        // dinner: dad at the end, you in the middle, little brother
      const youTalk = talk(T.jake, T.photo);
      sit('dad', V(DT.x - .82, 0, DT.z - .05), { expr: t >= T.jake + .3 ? 'smug' : 'smile', look: t >= T.act ? .1 : .45, gazeX: t >= T.act ? .1 : .5, blink: bl(8, T.jake + .3), armL: [26, 20], armR: [26, 20] }, .5);
      dyn.marks.dad = cast.dadS.toWorld(0, 0);
      sit('you', V(DT.x, 0, DT.z - .55), { expr: t >= T.act ? 'smug' : 'neutral', look: 0, blink: bl(9), mouth: youTalk, armL: t >= T.act ? [100, 60] : [30, 30], armR: [30, 30] }, .5);
      sit('bro', V(DT.x + .8, 0, DT.z - .05), { expr: t >= T.jake + .3 ? 'surprised' : 'neutral', look: -.45, gazeX: -.5, blink: bl(10, T.jake + .3), armL: [26, 20], armR: [26, 20] }, .45);
      dyn.marks.you = cast.youS.toWorld(0, 0);
      focus = V(DT.x, 1.1, DT.z - .4);
    } else {
      // the photo: dad, the middle spot, little brother; whoever is out stands at the side
      const jakeIn = t < T.back - .05;
      const mid = V(PH.x, 0, PH.z), side = V(PH.x + 1.15, 0, PH.z + .25), lft = V(PH.x - .62, 0, PH.z), rgt = V(PH.x + .55, 0, PH.z);
      const hug = t >= T.straight - .05;
      const wink = jakeIn && t >= T.jspot + .35 && t < T.jspot + 1.0;
      put('dad', lft.x, lft.z, { expr: jakeIn ? 'smug' : 'smile', look: jakeIn ? .5 : .2, gazeX: jakeIn ? .8 : .2, blink: wink ? 0 : bl(11, T.back), wink: wink ? 1 : 0, armR: jakeIn ? [70, -60] : [26, 20], armL: [26, 20] });
      dyn.marks.dad = cast.dad.toWorld(0, 0); dyn.wink = wink;
      put('bro', rgt.x, rgt.z, { expr: 'smile', look: -.2, blink: bl(12), armL: [30, 20], armR: [30, 20] }, { scale: .95 });
      if (!hug) {
        put(jakeIn ? 'jake' : 'you', mid.x, mid.z, { expr: jakeIn ? (t >= T.jspot + .3 ? 'smug' : 'grin') : 'smile', look: jakeIn && t >= T.jspot + .3 && t < T.jspot + 1.2 ? -.5 : 0, gazeX: jakeIn && t >= T.jspot + .3 && t < T.jspot + 1.2 ? -.8 : 0, blink: bl(13, T.back), armL: [30, 20], armR: [30, 20] });
        put(jakeIn ? 'you' : 'jake', side.x, side.z, { expr: jakeIn ? 'worried' : 'neutral', look: -.5, gazeX: -.6, blink: bl(14, T.back), armL: [20, 10], armR: [20, 10], sweat: jakeIn ? .8 : 0 });
        dyn.marks.out = cast[jakeIn ? 'you' : 'jake'].toWorld(0, 0); dyn.marks.mid = cast[jakeIn ? 'jake' : 'you'].toWorld(0, 0);
      } else {
        cast.dad.hide(); cast.bro.hide();
        put('you', mid.x - .15, mid.z + .2, { expr: t >= T.worry ? 'smile' : 'neutral', look: .4, gazeX: .5, blink: bl(15, T.worry), mouth: talk(T.worry, T.day30), armR: [105, 40], armL: [20, 10] });
        put('jake', mid.x + .62, mid.z + .2, { expr: t >= T.worry ? 'smile' : 'worried', look: -.4, gazeX: -.5, blink: bl(16, T.worry), armL: [20, 10], armR: [20, 10] });
        dyn.marks.you = cast.you.toWorld(0, 0); dyn.marks.jake = cast.jake.toWorld(0, 0);
      }
      focus = V(PH.x + .2, 1.3, PH.z);
    }
  }

  // ================= STREET: the old car =================
  if (where === 'street') {
    const notSale = t >= T.notsale + .15;
    dyn.sign.material.map = notSale ? dyn.signNot : dyn.signFor; dyn.sign.material.needsUpdate = true;
    const D0 = V(ST - .95, 0, -.95), J0 = V(ST - .35, 0, -.85), Y0 = V(ST - 1.65, 0, -1.25);
    put('dad', D0.x, D0.z, { expr: notSale ? 'angry' : 'grin', look: notSale ? .3 : .45, gazeX: .5, blink: bl(17, T.notsale), mouth: talk(T.car, T.dubai), armR: notSale ? [20, 10] : [85, -30], armL: notSale ? [40, -70] : [20, 10], brow: notSale ? 1 : 0 });
    put('jake', J0.x + (notSale ? .3 : 0), J0.z, { expr: notSale ? 'worried' : 'smile', look: -.3, gazeX: -.4, blink: bl(18), armL: [20, 10], armR: [20, 10] });
    put('you', Y0.x, Y0.z, { expr: notSale ? 'smug' : 'worried', look: .4, gazeX: .5, blink: bl(19), armL: [20, 10], armR: [20, 10] });
    dyn.marks.car = V(CAR.x + .3, 1.35, CAR.z + .5); dyn.marks.dad = cast.dad.toWorld(0, 0);
    focus = t >= T.ten - .05 && !notSale ? V(CAR.x + .3, 1.0, CAR.z + .5) : V(ST - .6, 1.2, -1.0);
  }

  // ================= DUBAI: he sold his app... and got sued =================
  if (where === 'dubai') {
    const sued = t >= T.sued - .05;
    const shake = Math.sin(t * 13) * 10;
    put('jake', DB - .5, -1.45, { expr: sued ? 'worried' : 'grin', look: .4, gazeX: .5, blink: bl(20, T.sued), mouth: talk(T.dubai, T.notsale), bob: sued ? 0 : Math.abs(Math.sin(t * 6.5)) * 5, armR: sued ? [20, 10] : [75 + shake, 0], armL: sued ? [40, -80] : [20, 10], sweat: sued ? 1 : 0 });
    put('inv1', DB + .35, -1.5, { expr: sued ? 'angry' : 'smile', look: -.4, gazeX: -.5, blink: bl(21), armL: sued ? [100, 0] : [75 + shake, 0], armR: [20, 10], brow: sued ? 1 : 0 });
    put('inv2', DB + 1.05, -1.6, { expr: sued ? 'angry' : 'smile', look: -.4, gazeX: -.5, blink: bl(22), armL: [20, 10], armR: sued ? [130, 10] : [20, 10], propR: sued ? 'clipboard' : undefined, brow: sued ? 1 : 0 });
    dyn.marks.jake = cast.jake.toWorld(0, 0);
    focus = V(DB - .1, 1.3, -1.45);
    if (sued) { look.sat = .9; look.vignette = .42; }
  }

  dyn.sparkle.update(t);
  if (focus) Object.assign(look, { focus: cam.position.distanceTo(focus), coc: 3.0, range: 2.5 });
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
  if (k <= 0) return; const sc = backOut(k); y = Math.max(y, g.canvas.height * .25); x = Math.min(Math.max(x, g.canvas.width * .25), g.canvas.width * .75);
  g.save(); g.translate(x, y); g.scale(sc, sc); g.font = `800 ${size}px "Poppins", sans-serif`; const tw = g.measureText(s).width;
  g.fillStyle = bg; g.strokeStyle = '#140c1c'; g.lineWidth = size * .12; g.beginPath(); g.roundRect(-tw / 2 - size * .6, -size * .78, tw + size * 1.2, size * 1.56, size * .78); g.fill(); g.stroke();
  g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, 0, size * .05); g.restore();
}
function stamp(g, s, x, y, sc, k, col = '#e8323a', w = 600, rot = -.16) {
  if (k <= 0) return; const s2 = 1 + 1.5 * (1 - backOut(Math.min(1, k * 1.6))); g.save(); g.translate(x, y); g.rotate(rot); g.scale(s2, s2); g.globalAlpha = Math.min(1, k * 3);
  g.fillStyle = 'rgba(255,255,255,.85)'; g.fillRect(-w / 2 * sc, -70 * sc, w * sc, 140 * sc);
  g.strokeStyle = col; g.lineWidth = 12 * sc; g.strokeRect(-w / 2 * sc, -70 * sc, w * sc, 140 * sc); g.fillStyle = col; g.font = `800 ${84 * sc}px Poppins`; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillText(s, 0, 6 * sc); g.restore();
}
function arrow(g, x0, y0, x1, y1, sc, k) {
  if (k <= 0) return; const x = lerp(x0, x1, k), y = lerp(y0, y1, k), a = Math.atan2(y1 - y0, x1 - x0);
  g.save(); g.strokeStyle = '#ffd60a'; g.lineWidth = 10 * sc; g.lineCap = 'round'; g.shadowColor = 'rgba(0,0,0,.5)'; g.shadowBlur = 8 * sc;
  g.beginPath(); g.moveTo(x0, y0); g.lineTo(x, y); g.lineTo(x - Math.cos(a - .5) * 34 * sc, y - Math.sin(a - .5) * 34 * sc); g.moveTo(x, y); g.lineTo(x - Math.cos(a + .5) * 34 * sc, y - Math.sin(a + .5) * 34 * sc); g.stroke(); g.restore();
}
function halo(g, x, y, sc, k, t) {
  if (k <= 0) return; g.save(); g.translate(x, y + Math.sin(t * 4) * 6 * sc); g.scale(backOut(k), backOut(k));
  g.shadowColor = '#fff0a0'; g.shadowBlur = 30 * sc; g.strokeStyle = '#ffd60a'; g.lineWidth = 16 * sc; g.beginPath(); g.ellipse(0, 0, 90 * sc, 26 * sc, 0, 0, 6.29); g.stroke();
  g.strokeStyle = '#fff6c8'; g.lineWidth = 6 * sc; g.stroke(); g.restore();
}
const money = n => '$' + Math.round(n).toLocaleString('en-US');
// ---- realistic phone screens (iOS-like, no brand marks): bezel, Dynamic Island, status bar, home indicator
const IF = (w, px) => `${w} ${px}px Inter, "Inter Display", sans-serif`;
function rr(g, x, y, w, h, r) { g.beginPath(); g.roundRect(x, y, w, h, r); }
function statusBar(g, R, sc, time, dark) {
  const c = dark ? '#ffffff' : '#111111', y = R.y + 74 * sc;
  g.fillStyle = c; g.font = IF(600, 34 * sc); g.textBaseline = 'middle'; g.textAlign = 'left'; g.fillText(time, R.x + 78 * sc, y);
  const xr = R.x + R.w - 70 * sc;
  g.strokeStyle = c; g.lineWidth = 2.5 * sc; rr(g, xr - 58 * sc, y - 13 * sc, 50 * sc, 26 * sc, 8 * sc); g.stroke();      // battery
  g.fillRect(xr - 6 * sc, y - 5 * sc, 4 * sc, 10 * sc); rr(g, xr - 54 * sc, y - 9 * sc, 36 * sc, 18 * sc, 5 * sc); g.fill();
  for (let i = 0; i < 3; i++) { g.beginPath(); g.arc(xr - 100 * sc, y + 10 * sc, (8 + i * 8) * sc, -2.36, -.79); g.lineWidth = 4 * sc; g.stroke(); }   // wifi
  for (let i = 0; i < 4; i++) { const h = (8 + i * 6) * sc; rr(g, xr - 170 * sc + i * 11 * sc, y + 12 * sc - h, 7 * sc, h, 2 * sc); g.fill(); }     // signal
}
function phoneFrame(g, Wd, Ht, sc, k, screen = '#f2f2f7', bg = '#0e0c18') {
  const w = 760 * sc, h = 1560 * sc, x = (Wd - w) / 2, y = Ht * .04 + (1 - backOut(k)) * Ht * .5;
  g.fillStyle = bg; g.fillRect(0, 0, Wd, Ht);
  const gr = g.createRadialGradient(Wd / 2, Ht * .4, 50 * sc, Wd / 2, Ht * .4, Ht * .7); gr.addColorStop(0, 'rgba(120,130,200,.35)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, 0, Wd, Ht);
  g.save(); g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 60 * sc; g.shadowOffsetY = 20 * sc;
  const ti = g.createLinearGradient(x, 0, x + w, 0); ti.addColorStop(0, '#8a8c92'); ti.addColorStop(.5, '#d4d6dc'); ti.addColorStop(1, '#7a7c82');
  g.fillStyle = ti; rr(g, x - 14 * sc, y - 14 * sc, w + 28 * sc, h + 28 * sc, 118 * sc); g.fill(); g.restore();
  g.fillStyle = '#050507'; rr(g, x - 4 * sc, y - 4 * sc, w + 8 * sc, h + 8 * sc, 108 * sc); g.fill();
  const R = { x: x + 14 * sc, y: y + 14 * sc, w: w - 28 * sc, h: h - 28 * sc, r: 92 * sc };
  g.save(); rr(g, R.x, R.y, R.w, R.h, R.r); g.clip();
  if (typeof screen === 'string') { g.fillStyle = screen; g.fillRect(R.x, R.y, R.w, R.h); } else screen(R);
  return R;                                     // caller draws the screen, then calls phoneDone()
}
function phoneDone(g, R, sc, dark) {
  g.fillStyle = '#000'; rr(g, R.x + R.w / 2 - 105 * sc, R.y + 40 * sc, 210 * sc, 62 * sc, 31 * sc); g.fill();      // Dynamic Island
  g.fillStyle = dark ? 'rgba(255,255,255,.85)' : 'rgba(0,0,0,.8)'; rr(g, R.x + R.w / 2 - 120 * sc, R.y + R.h - 30 * sc, 240 * sc, 10 * sc, 5 * sc); g.fill();   // home indicator
  g.restore();
}
function bankCard(g, t, Wd, Ht, sc, hook = false) {
  const k = hook ? lin(t, 0, .22) : lin(t, T.bal - .05, T.bal + .25), R = phoneFrame(g, Wd, Ht, sc, k, '#f2f2f7'), L0 = R.x + 56 * sc, Rw = R.w - 112 * sc;
  statusBar(g, R, sc, '1:12', false);
  g.textBaseline = 'alphabetic'; g.textAlign = 'left';
  g.fillStyle = '#6b6b75'; g.font = IF(500, 30 * sc); g.fillText('Good afternoon,', L0, R.y + 190 * sc);
  g.fillStyle = '#111'; g.font = IF(800, 50 * sc); g.fillText('Jake', L0, R.y + 248 * sc);
  g.fillStyle = '#d8b04a'; g.beginPath(); g.arc(R.x + R.w - 100 * sc, R.y + 210 * sc, 40 * sc, 0, 6.29); g.fill(); g.fillStyle = '#fff'; g.font = IF(800, 36 * sc); g.textAlign = 'center'; g.fillText('J', R.x + R.w - 100 * sc, R.y + 223 * sc);
  // the card with the balance
  const cy = R.y + 300 * sc, ch = 360 * sc; const cg = g.createLinearGradient(L0, cy, L0 + Rw, cy + ch); cg.addColorStop(0, '#1b2a6b'); cg.addColorStop(1, '#3a1b6b');
  g.save(); g.shadowColor = 'rgba(20,20,60,.35)'; g.shadowBlur = 30 * sc; g.shadowOffsetY = 12 * sc; g.fillStyle = cg; rr(g, L0, cy, Rw, ch, 36 * sc); g.fill(); g.restore();
  g.fillStyle = 'rgba(255,255,255,.08)'; g.beginPath(); g.arc(L0 + Rw - 60 * sc, cy + 40 * sc, 170 * sc, 0, 6.29); g.fill();
  g.textAlign = 'left'; g.fillStyle = 'rgba(255,255,255,.75)'; g.font = IF(500, 30 * sc); g.fillText('Total balance', L0 + 40 * sc, cy + 80 * sc);
  const n = 202e6 * (hook ? S(lin(t, .1, 1.1)) : S(lin(t, T.bal, W('dollars') + .2)));
  g.fillStyle = '#fff'; g.font = IF(800, 76 * sc); g.fillText(money(n), L0 + 40 * sc, cy + 180 * sc);
  g.fillStyle = '#e8c860'; rr(g, L0 + 40 * sc, cy + 240 * sc, 66 * sc, 50 * sc, 10 * sc); g.fill();
  g.fillStyle = 'rgba(255,255,255,.8)'; g.font = IF(600, 30 * sc); g.fillText('•••• 4821', L0 + 130 * sc, cy + 276 * sc);
  g.fillStyle = '#4ade80'; g.font = IF(700, 28 * sc); g.textAlign = 'right'; g.fillText('▲ +12.4%', L0 + Rw - 40 * sc, cy + 276 * sc);
  // quick actions
  const acts = ['Send', 'Request', 'Pay', 'More'];
  acts.forEach((a, i) => { const x = L0 + Rw * (i + .5) / 4, y = R.y + 760 * sc; g.fillStyle = '#ffffff'; g.beginPath(); g.arc(x, y, 50 * sc, 0, 6.29); g.fill();
    g.strokeStyle = '#2a4adb'; g.lineWidth = 6 * sc; g.lineCap = 'round'; g.beginPath(); if (i === 0) { g.moveTo(x, y + 18 * sc); g.lineTo(x, y - 18 * sc); g.lineTo(x - 14 * sc, y - 4 * sc); g.moveTo(x, y - 18 * sc); g.lineTo(x + 14 * sc, y - 4 * sc); } else if (i === 1) { g.moveTo(x, y - 18 * sc); g.lineTo(x, y + 18 * sc); g.lineTo(x - 14 * sc, y + 4 * sc); g.moveTo(x, y + 18 * sc); g.lineTo(x + 14 * sc, y + 4 * sc); } else if (i === 2) { rr(g, x - 20 * sc, y - 14 * sc, 40 * sc, 28 * sc, 5 * sc); } else { for (const d of [-14, 0, 14]) { g.moveTo(x + d * sc, y); g.arc(x + d * sc, y, 2 * sc, 0, 6.29); } } g.stroke();
    g.fillStyle = '#333'; g.font = IF(600, 26 * sc); g.textAlign = 'center'; g.fillText(a, x, y + 90 * sc); });
  // recent activity (the $20 you sent is in there)
  g.textAlign = 'left'; g.fillStyle = '#111'; g.font = IF(800, 36 * sc); g.fillText('Recent activity', L0, R.y + 960 * sc);
  g.fillStyle = '#fff'; rr(g, L0, R.y + 990 * sc, Rw, 380 * sc, 30 * sc); g.fill();
  [['Your best friend', 'Transfer · today', '+$20.00', '#16a34a', '#f08a2a'], ['Bagel Shop', 'Card · today', '-$4.50', '#111', '#d8954a'], ['Dubai Ventures LLC', 'Wire · Nov 2', '+$200,000,000', '#16a34a', '#c8a040']].forEach(([a, b2, c, col, ic], i) => {
    const y = R.y + (1060 + i * 115) * sc; g.fillStyle = ic; g.beginPath(); g.arc(L0 + 60 * sc, y + 8 * sc, 34 * sc, 0, 6.29); g.fill();
    g.fillStyle = '#111'; g.font = IF(700, 30 * sc); g.textAlign = 'left'; g.fillText(a, L0 + 115 * sc, y); g.fillStyle = '#8a8a94'; g.font = IF(500, 24 * sc); g.fillText(b2, L0 + 115 * sc, y + 36 * sc);
    g.fillStyle = col; g.font = IF(700, 30 * sc); g.textAlign = 'right'; g.fillText(c, L0 + Rw - 30 * sc, y + 10 * sc); });
  // the note: a notification banner drops in from the top
  if (!hook && t >= T.note - .05) {
    const nk = backOut(lin(t, T.note - .05, T.note + .3)), by = R.y + 120 * sc + (nk - 1) * 260 * sc;
    g.save(); g.shadowColor = 'rgba(0,0,0,.25)'; g.shadowBlur = 40 * sc; g.fillStyle = 'rgba(250,250,252,.97)'; rr(g, R.x + 24 * sc, by, R.w - 48 * sc, 210 * sc, 44 * sc); g.fill(); g.restore();
    g.fillStyle = '#ffd60a'; rr(g, R.x + 54 * sc, by + 36 * sc, 70 * sc, 70 * sc, 16 * sc); g.fill(); g.fillStyle = '#fff'; g.fillRect(R.x + 54 * sc, by + 60 * sc, 70 * sc, 46 * sc);
    g.strokeStyle = '#d8d8d8'; g.lineWidth = 2 * sc; for (const yy of [74, 88]) { g.beginPath(); g.moveTo(R.x + 64 * sc, by + yy * sc); g.lineTo(R.x + 114 * sc, by + yy * sc); g.stroke(); }
    g.textAlign = 'left'; g.fillStyle = '#111'; g.font = IF(700, 30 * sc); g.fillText('Notes', R.x + 146 * sc, by + 66 * sc);
    g.fillStyle = '#8a8a94'; g.font = IF(500, 26 * sc); g.textAlign = 'right'; g.fillText('now', R.x + R.w - 64 * sc, by + 66 * sc);
    g.textAlign = 'left'; g.fillStyle = '#111'; g.font = IF(800, 46 * sc);
    if (t >= T.test - .05) g.fillText('TEST.', R.x + 146 * sc, by + 140 * sc);
    if (t >= W('Day') - .05) { g.fillStyle = '#e8323a'; g.fillText('Day 30', R.x + 300 * sc, by + 140 * sc); }
  }
  phoneDone(g, R, sc, false);
}
function dadCard(g, t, Wd, Ht, sc) {
  const k = lin(t, T.dadph - .05, T.dadph + .25);
  const buzz = t < T.jmsg ? Math.sin(t * 90) * 10 * sc * lin(t, T.dadph + .3, T.dadph + .4) : 0;
  g.save(); g.translate(buzz, 0);
  const R = phoneFrame(g, Wd, Ht, sc, k, R => { const w = g.createLinearGradient(0, R.y, 0, R.y + R.h); w.addColorStop(0, '#0b1030'); w.addColorStop(.55, '#26215a'); w.addColorStop(1, '#5a2a5a'); g.fillStyle = w; g.fillRect(R.x, R.y, R.w, R.h);
    g.fillStyle = 'rgba(255,255,255,.7)'; const Rn = rng(4); for (let i = 0; i < 60; i++) g.fillRect(R.x + Rn() * R.w, R.y + Rn() * R.h * .6, 2 * sc, 2 * sc); });
  statusBar(g, R, sc, '', true);
  g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.fillStyle = 'rgba(255,255,255,.9)'; g.font = IF(600, 34 * sc); g.fillText('Thursday, December 3', R.x + R.w / 2, R.y + 230 * sc);
  g.fillStyle = '#fff'; g.font = IF(300, 200 * sc); g.fillText('2:47', R.x + R.w / 2, R.y + 420 * sc);
  if (t >= T.jmsg - .1) {                               // the message notification
    const mk = backOut(lin(t, T.jmsg - .1, T.jmsg + .25)), by = R.y + 720 * sc + (1 - mk) * 120 * sc;
    g.save(); g.globalAlpha = Math.min(1, mk * 1.5); g.fillStyle = 'rgba(235,235,245,.9)'; rr(g, R.x + 30 * sc, by, R.w - 60 * sc, 230 * sc, 44 * sc); g.fill();
    g.fillStyle = '#34c759'; rr(g, R.x + 60 * sc, by + 40 * sc, 76 * sc, 76 * sc, 18 * sc); g.fill();
    g.fillStyle = '#fff'; g.beginPath(); g.ellipse(R.x + 98 * sc, by + 76 * sc, 24 * sc, 19 * sc, 0, 0, 6.29); g.fill(); g.beginPath(); g.moveTo(R.x + 82 * sc, by + 88 * sc); g.lineTo(R.x + 76 * sc, by + 100 * sc); g.lineTo(R.x + 92 * sc, by + 92 * sc); g.fill();
    g.textAlign = 'left'; g.fillStyle = '#111'; g.font = IF(700, 32 * sc); g.fillText('Jake', R.x + 160 * sc, by + 72 * sc);
    g.fillStyle = '#6a6a74'; g.font = IF(500, 26 * sc); g.textAlign = 'right'; g.fillText('now', R.x + R.w - 66 * sc, by + 72 * sc);
    g.textAlign = 'left'; g.fillStyle = '#111'; g.font = IF(500, 32 * sc);
    if (t >= W('done') - .05) g.fillText("It's done.", R.x + 160 * sc, by + 122 * sc);
    if (t >= W('Just') - .05) g.fillText('Just like we planned. 😉', R.x + 160 * sc, by + 170 * sc);
    g.restore();
  } else if (t >= T.dadph + .3) {                       // ringing / buzzing: a pulse
    const p = (t * 2) % 1; g.strokeStyle = `rgba(255,255,255,${.5 * (1 - p)})`; g.lineWidth = 6 * sc; g.beginPath(); g.arc(R.x + R.w / 2, R.y + 900 * sc, (60 + p * 120) * sc, 0, 6.29); g.stroke();
  }
  for (const sx of [-1, 1]) { g.fillStyle = 'rgba(255,255,255,.18)'; g.beginPath(); g.arc(R.x + R.w / 2 + sx * (R.w / 2 - 110 * sc), R.y + R.h - 150 * sc, 52 * sc, 0, 6.29); g.fill(); }
  phoneDone(g, R, sc, true);
  g.textAlign = 'center'; label(g, "DAD'S PHONE", Wd / 2, Ht * .925, 44 * sc * backOut(k), '#ffd60a');
  g.restore();
}
function choiceCard(g, t, Wd, Ht, sc) {
  g.fillStyle = '#14101e'; g.fillRect(0, 0, Wd, Ht);
  const fol = t >= T.follow - .05;
  if (!fol) {
    label(g, 'WOULD YOU TAKE…', Wd / 2, Ht * .1, 70 * sc * backOut(lin(t, T.would - .05, T.would + .2)), '#ffffff');
    const a = backOut(lin(t, W('ten', 3) - .05, W('ten', 3) + .25)), b = backOut(lin(t, W('or', 2) - .05, W('or', 2) + .25));
    if (a > 0) { g.save(); g.translate(Wd * .27, Ht * .35); g.rotate(-.08); g.scale(a, a);
      g.fillStyle = '#e4f2dc'; g.strokeStyle = '#2a1a2c'; g.lineWidth = 8 * sc; g.beginPath(); g.roundRect(-180 * sc, -100 * sc, 360 * sc, 200 * sc, 16 * sc); g.fill(); g.stroke();
      g.fillStyle = '#2a4a3a'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `800 ${46 * sc}px Poppins`; g.fillText('$10,000,000', 0, 0); g.font = `700 ${26 * sc}px Poppins`; g.fillText('PAY TO: YOU', 0, -70 * sc); g.restore();
      label(g, 'THE MONEY', Wd * .27, Ht * .5, 56 * sc * a, '#8af05a'); }
    if (b > 0) { g.save(); g.translate(Wd * .73, Ht * .36); g.scale(b * 1.25, b * 1.25);
      // half a bagel, drawn
      g.fillStyle = '#d8954a'; g.strokeStyle = '#2a1a2c'; g.lineWidth = 9 * sc; g.beginPath(); g.arc(0, 30 * sc, 130 * sc, Math.PI, 0); g.lineTo(55 * sc, 30 * sc); g.arc(0, 30 * sc, 55 * sc, 0, Math.PI, true); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = '#fbf1d8'; const R = rng(2); for (let i = 0; i < 18; i++) { const an = Math.PI + R() * Math.PI, r = 70 + R() * 50; g.beginPath(); g.ellipse(Math.cos(an) * r * sc, 30 * sc + Math.sin(an) * r * sc, 6 * sc, 3 * sc, an, 0, 6.29); g.fill(); }
      g.restore(); label(g, 'YOUR BEST FRIEND', Wd * .73, Ht * .5, 50 * sc * b, '#ffd60a'); label(g, '20 YEARS', Wd * .73, Ht * .5 + 62 * sc, 40 * sc * b, '#ffffff'); }
    if (a > 0 && b > 0) label(g, 'OR', Wd / 2, Ht * .44, 80 * sc * b, '#ffffff');
  } else {
    const k = backOut(lin(t, T.follow - .05, T.follow + .3));
    label(g, 'FOLLOW', Wd / 2, Ht * .3, 130 * sc * k, '#ffd60a'); label(g, 'for a new story every day', Wd / 2, Ht * .3 + 110 * sc, 48 * sc * k, '#ffffff');
  }
}

export function overlay(g, t, ctx) {
  const { W: Wd, H: Ht } = ctx, where = dyn.where, sc = Wd / 1080;
  const pop = (t0, d = .25) => backOut(lin(t, t0, t0 + d));
  const P = n => dyn.marks && dyn.marks[n] && proj(dyn.marks[n], Wd, Ht);
  if (where === 'card') {
    if (t < T.bro) {                                    // THE HOOK: his balance, then rewind to the bagel shop
      g.fillStyle = '#0e0c18'; g.fillRect(0, 0, Wd, Ht);
      g.save(); g.translate(Wd * .11, Ht * .2); g.scale(.78, .78); bankCard(g, t, Wd, Ht, sc, true); g.restore();
      label(g, 'SECRETLY A', Wd / 2, Ht * .07, 70 * sc * pop(.05), '#ffffff');
      label(g, 'MILLIONAIRE?', Wd / 2, Ht * .07 + 96 * sc, 104 * sc * pop(W('millionaire') - .15), '#ffd60a');
      const ring = lin(t, 1.0, 1.4); if (ring > 0) { g.save(); g.strokeStyle = '#8af05a'; g.lineWidth = 10 * sc; g.shadowColor = '#8af05a'; g.shadowBlur = 24 * sc;
        const ry = Ht * .2 + .78 * (Ht * .04 + 14 * sc + 390 * sc), rx = Wd * .11 + .78 * 250 * sc; g.beginPath(); g.roundRect(rx, ry, .78 * 600 * sc * ring, .78 * 130 * sc, 20 * sc); g.stroke(); g.restore(); }
      const rw = lin(t, T.bro - .45, T.bro - .05);
      if (rw > 0) { g.save(); g.globalAlpha = rw * .5; g.fillStyle = '#ffffff'; for (let i = 0; i < 14; i++) g.fillRect(0, ((i * 137 + t * 3000) % Ht), Wd, 6 * sc); g.restore();
        label(g, '◀◀ REWIND', Wd / 2, Ht * .5, 76 * sc * rw, '#ffffff'); }
    } else if (t < T.testing) bankCard(g, t, Wd, Ht, sc);
    else if (t < T.would - .05) dadCard(g, t, Wd, Ht, sc);
    else choiceCard(g, t, Wd, Ht, sc);
    drawCaption(g, GROUPS, t, Wd, Ht, CAPTION);
    return;
  }
  if (where === 'shop') {
    const fin = t >= T.day30 - .1;
    if (!fin) {
      if (t < T.split - .05) { const pj = P('jake'), pu = P('you');
        if (t < T.grumble - .05 && pj) pill(g, '"Send me $20?"', pj[0], pj[1] - 280 * sc, 42 * sc, '#ffffff', '#2a1a2c', lin(t, T.bro, T.bro + .2));
        if (t >= T.grumble && pu) { pill(g, 'SENT $20', pu[0], pu[1] - 280 * sc, 46 * sc, '#ffd60a', '#2a1a2c', lin(t, W('send', 2), W('send', 2) + .2)); label(g, '*sigh*', pu[0] + 150 * sc, pu[1] - 120 * sc, 44 * sc * pop(T.grumble), '#ffffff', 1, .2); } }
      else if (t < T.goes - .05) { if (t >= W('again') - .05) label(g, '…AGAIN', Wd / 2, Ht * .13, 84 * sc * pop(W('again') - .05), '#ffd60a'); }
      else if (t < T.testing) { }
      else if (t < T.morn - .05) { const pu = P('you');
        label(g, 'HE\'S TESTING YOU', Wd / 2, Ht * .12, 74 * sc * pop(T.testing), '#ffffff');
        if (pu) halo(g, pu[0], pu[1] - 200 * sc, sc, lin(t, T.angel - .05, T.angel + .25), t);
        if (t >= T.cut - .1 && pu) pill(g, 'MY CUT: $$$', pu[0], pu[1] + 140 * sc, 44 * sc, '#8af05a', '#14301c', lin(t, T.cut - .1, T.cut + .15)); }
      else if (t < T.tray - .05) { const pu = P('you');
        if (pu) pill(g, 'SENT $200', pu[0], pu[1] - 280 * sc, 46 * sc, '#ffd60a', '#2a1a2c', lin(t, T.two, T.two + .2)); }
      else { if (t >= T.whole - .1) label(g, 'THE WHOLE TRAY', Wd / 2, Ht * .12, 84 * sc * pop(T.whole - .1), '#ffd60a'); }
    } else {
      if (t < T.check - .05) label(g, 'DAY 30', Wd / 2, Ht * .12, 120 * sc * pop(T.day30), '#ffd60a');
      else if (t < T.speech - .05) { if (t >= T.tenm - .05) stamp(g, '$10,000,000', Wd / 2, Ht * .16, sc, lin(t, T.tenm - .05, T.tenm + .3), '#1a9a5a', 700, -.06); }
      else if (t < T.saw - .05) stamp(g, 'NO LAWSUIT', Wd / 2, Ht * .16, sc, lin(t, W('lawsuit') - .05, W('lawsuit') + .3), '#e8323a', 640, -.08);
      else if (t < T.choice) { }
      else if (t < T.take - .05) { const b = W('me', 3) - .05;
        pill(g, 'THE MONEY', Wd * .28, Ht * .26, 50 * sc, '#8af05a', '#14301c', lin(t, T.choice + .2, T.choice + .4)); if (t >= b) { label(g, 'OR', Wd / 2, Ht * .26, 60 * sc * pop(b), '#ffffff'); pill(g, 'ME', Wd * .74, Ht * .26, 50 * sc, '#ffd60a', '#2a1a2c', lin(t, b, b + .2)); } }
      else if (t < T.still - .05) pill(g, 'CHECK = NEVER CALL AGAIN', Wd / 2, Ht * .26, 40 * sc, '#ffffff', '#c8323a', lin(t, T.take, T.take + .2));
      else if (t < T.splits - .05) pill(g, 'STILL SENDING $20', Wd / 2, Ht * .26, 46 * sc, '#ffd60a', '#2a1a2c', lin(t, T.still, T.still + .2));
      else if (t < T.table - .05) { }
      else { label(g, 'A CHECK…', Wd / 2, Ht * .12, 84 * sc * pop(W('check', 3) - .1), '#8af05a'); if (t >= W('half', 3) - .1) label(g, '…AND HALF A BAGEL', Wd / 2, Ht * .12 + 100 * sc, 68 * sc * pop(W('half', 3) - .1), '#ffd60a'); }
    }
  }
  if (where === 'bed') {
    const pu = P('you'), pj = P('jake');
    if (pu && t >= T.floor - .05) pill(g, 'YOU: FLOOR', pu[0], pu[1] - 150 * sc, 42 * sc, '#ffffff', '#2a1a2c', lin(t, T.floor - .05, T.floor + .15));
    if (pj && t >= T.himbed - .05) pill(g, 'HIM: BED', pj[0], pj[1] - 160 * sc, 42 * sc, '#ffd60a', '#2a1a2c', lin(t, T.himbed - .05, T.himbed + .15));
  }
  if (where === 'home') {
    if (t < T.photo - .05) { const pu = P('you');
      if (t >= T.jake - .05 && pu) pill(g, 'JAKE: $202M', pu[0], pu[1] - 290 * sc, 46 * sc, '#8af05a', '#14301c', lin(t, T.jake, T.jake + .2));
      if (t >= T.act - .05) label(g, 'ACT NORMAL.', Wd / 2, Ht * .12, 90 * sc * pop(T.act - .05), '#ffd60a'); }
    else if (t < T.straight - .05) {
      // the camera's viewfinder
      g.save(); g.strokeStyle = '#ffffff'; g.lineWidth = 7 * sc; g.lineCap = 'round'; const m = 70 * sc, l = 90 * sc, y0 = Ht * .08, y1 = Ht * .62;
      for (const [x, y, dx, dy] of [[m, y0, 1, 1], [Wd - m, y0, -1, 1], [m, y1, 1, -1], [Wd - m, y1, -1, -1]]) { g.beginPath(); g.moveTo(x, y + dy * l); g.lineTo(x, y); g.lineTo(x + dx * l, y); g.stroke(); }
      if (Math.floor(t * 2) % 2 === 0) { g.fillStyle = '#ff3a3a'; g.beginPath(); g.arc(m + 40 * sc, y0 + 44 * sc, 12 * sc, 0, 6.29); g.fill(); }
      g.restore();
      const back = t >= T.back - .05, po = P('out'), pm = P('mid');
      label(g, 'FAMILY PHOTO', Wd / 2, Ht * .12, 80 * sc * pop(back ? T.back : T.photo), '#ffffff');
      if (pm && !back && t >= T.jspot - .05) pill(g, 'JAKE', pm[0], pm[1] - 250 * sc, 42 * sc, '#ffd60a', '#2a1a2c', lin(t, T.jspot, T.jspot + .2));
      if (po && !back && t >= T.jspot) pill(g, 'YOU', po[0], po[1] - 250 * sc, 42 * sc, '#ffffff', '#2a1a2c', lin(t, T.jspot + .2, T.jspot + .4));
      const pd = P('dad'); if (dyn.wink && pd) label(g, '😉', pd[0] + 150 * sc, pd[1] - 110 * sc, 64 * sc * pop(T.jspot + .35, .2), '#ffffff');
      if (back && pm) pill(g, 'BACK IN ✓', pm[0], pm[1] - 250 * sc, 42 * sc, '#8af05a', '#14301c', lin(t, W('back'), W('back') + .2));
    }
  }
  if (where === 'street') {
    const notSale = t >= T.notsale - .05;
    if (!notSale && t >= T.ten - .05) label(g, 'FOR JAKE: $10M', Wd / 2, Ht * .12, 76 * sc * pop(T.ten - .05), '#8af05a');
  }
  if (where === 'dubai') {
    if (t < T.sued - .05) { label(g, 'DUBAI', Wd / 2, Ht * .1, 96 * sc * pop(T.dubai), '#ffffff'); if (t >= T.sold) label(g, 'APP SOLD: $200M', Wd / 2, Ht * .1 + 100 * sc, 64 * sc * pop(T.sold), '#8af05a'); }
    else { stamp(g, 'SUED', Wd / 2, Ht * .14, sc, lin(t, T.sued - .05, T.sued + .3), '#e8323a', 440, -.1);
      if (t >= T.lost - .05) { label(g, '$200M', Wd / 2, Ht * .28, 80 * sc * pop(T.lost - .05), '#ffffff'); g.save(); g.strokeStyle = '#e8323a'; g.lineWidth = 12 * sc; const k = lin(t, W('all') - .1, W('all') + .2); g.beginPath(); g.moveTo(Wd / 2 - 150 * sc, Ht * .28); g.lineTo(Wd / 2 - 150 * sc + 300 * sc * k, Ht * .28); g.stroke(); g.restore();
        if (t >= W('all') + .1) label(g, '$0', Wd / 2, Ht * .28 + 100 * sc, 100 * sc * pop(W('all') + .1), '#e8323a'); } }
  }
}
