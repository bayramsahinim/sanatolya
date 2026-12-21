// 3 MORE secret advantages of being short (English) — the sequel to short-en (130K views), same two kids.
// v2 (the user, Dec 2026: the bus item cut, bunk beds made item 1, a new item 3, and the visual faults fixed).
// Hook: bunk beds — he sits up and bonks his head on the top bunk on "3". 01 bunk beds (he bonks again; she sits up
// with room to spare), 02 hide and seek (his head and shoulders over the curtain rod; she is in the laundry basket,
// never found), 03 kids' prices (the cinema box office: over the high counter the cashier sees only her bun).
// Only the caption is text on screen; the rest is graphics. Sets: ROOM (x = 100), BUNK (x = 200), CINEMA (x = 300).
import * as THREE from 'three';
import { stoneTex, woodTex, painted, flat, rng, D, shade } from '/engine/src/paint.js';
import { Toon, blinkAt } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { Smoke, glow } from '/engine/src/fx.js';

export const NAME = 'short2-en';
export const FPS = 30;
export let DUR = 25;
export const CUES = [];
export const CAPTION = { font: '"Poppins", "Arial Black", sans-serif', size: 60, weight: 800, stroke: .13, shadow: .25, y: .7, mode: 'phrase', maxChars: 22,
  hl: { short: '#ffd23a', shortest: '#ffd23a', bonk: '#ff4a4a', zero: '#5ee05a', full: '#ff4a4a', price: '#ff4a4a', "kid's": '#5ee05a', ticket: '#5ee05a', popcorn: '#ffd23a', subscribe: '#ff4a4a' } };

const S = smoother;
const ramp = (t, a, b) => S((t - a) / (b - a));
const lin = (t, a, b) => Math.max(0, Math.min(1, (t - a) / (b - a)));
const lerp = (a, b, k) => a + (b - a) * k;
const V = (...a) => new THREE.Vector3(...a);
const HDR = (r, g, b) => new THREE.Color().setRGB(r, g, b);

let C, W;
const cast = {}, sets = {}, dyn = {};
const SETX = { room: 100, bunk: 200, cin: 300 };
const RM = SETX.room, BK = SETX.bunk, CI = SETX.cin;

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

function posterTex(kind) {          // cinema posters: pictures only, no words
  const [c, g] = cvs(256, 380); const bg = ['#2a3a8a', '#8a2a5a', '#1a6a5a'][kind]; g.fillStyle = bg; g.fillRect(0, 0, 256, 380);
  if (kind === 0) { g.fillStyle = '#ffffff'; for (let i = 0; i < 30; i++) g.fillRect((i * 97) % 256, (i * 61) % 380, 3, 3);       // a rocket
    g.fillStyle = '#e8e8f0'; g.beginPath(); g.moveTo(128, 70); g.quadraticCurveTo(180, 150, 160, 260); g.lineTo(96, 260); g.quadraticCurveTo(76, 150, 128, 70); g.fill();
    g.fillStyle = '#e8483a'; g.beginPath(); g.arc(128, 170, 20, 0, 6.29); g.fill(); g.fillStyle = '#ffb43a'; g.beginPath(); g.moveTo(100, 260); g.lineTo(128, 330); g.lineTo(156, 260); g.fill(); }
  else if (kind === 1) { g.fillStyle = '#ff6a9a'; g.beginPath(); g.moveTo(128, 300); g.bezierCurveTo(10, 200, 60, 70, 128, 140); g.bezierCurveTo(196, 70, 246, 200, 128, 300); g.fill(); }
  else { g.fillStyle = '#ffd23a'; g.beginPath(); g.arc(128, 150, 70, 0, 6.29); g.fill(); g.fillStyle = '#2a1a2c'; g.beginPath(); g.arc(104, 135, 10, 0, 6.29); g.arc(152, 135, 10, 0, 6.29); g.fill();
    g.strokeStyle = '#2a1a2c'; g.lineWidth = 8; g.beginPath(); g.arc(128, 160, 34, .3, 2.84); g.stroke(); }
  g.strokeStyle = '#ffd23a'; g.lineWidth = 12; g.strokeRect(0, 0, 256, 380); return ctex(c);
}
function carpetTex() {
  const [c, g] = cvs(256, 256), base = '#8a2a3a'; g.fillStyle = base; g.fillRect(0, 0, 256, 256);
  g.fillStyle = '#f4c040'; for (let y = 0; y < 256; y += 64) for (let x = (y / 64 % 2) * 32; x < 256; x += 64) { g.beginPath(); g.arc(x + 16, y + 16, 6, 0, 6.29); g.fill(); }
  g.strokeStyle = '#5ab8c8'; g.lineWidth = 4; for (let y = 0; y < 256; y += 64) for (let x = (y / 64 % 2) * 32; x < 256; x += 64) { g.beginPath(); g.arc(x + 48, y + 48, 12, 0, 6.29); g.stroke(); }
  return ctex(c, [8, 6]);
}

// ---------------------------------------------------------------- ROOM (x = 100): hide and seek
// The rod is low (1.35 m): his head AND shoulders stick out over the curtain. No shadows on the curtain (it is lit flat).
const CURT = { x: RM - .9, z: -2.15, rod: 1.35, w: 1.1 }, HIDER = V(RM - .9, 0, -2.32);
const BASKET = V(RM + 1.0, 0, -1.55), BR = .32, BH = .58;
function buildRoom(scene) {
  const X = RM, g = new THREE.Group(); scene.add(g);
  box(g, 10, .1, 9, X, -.05, 0, painted(woodTex({ base: '#c8945a', rep: [6, 5] })));
  const paper = painted(wallpaperTex('#9ad4c0', '#c4ecdc'));
  plane(g, 10, 3.2, X, 1.6, -2.5, paper); plane(g, 9, 3.2, X - 3, 1.6, 0, paper, Math.PI / 2); plane(g, 9, 3.2, X + 3, 1.6, 0, paper, -Math.PI / 2);
  box(g, 10, .14, .05, X, .07, -2.47, flat('#f4f0e6'));
  box(g, 10, .2, 9, X, 3.2, 0, flat('#f4f0e6'));
  // a tall floor-length window set in a shallow alcove (two side walls and a header); a cafe-curtain rod is fixed
  // between the alcove walls at 1.35 m, so the curtain hangs from something real and he stands between it and the glass
  const AW = CURT.w + .12, AX = CURT.x, wallZ = -2.5, AD = .42, az = wallZ + AD / 2;
  for (const s of [-1, 1]) { box(g, .1, 3.2, AD, AX + s * (AW / 2 + .05), 1.6, az, paper); box(g, .1, 3.2, .02, AX + s * (AW / 2 + .05), 1.6, wallZ + AD + .001, flat('#f4f0e6')); }
  box(g, AW + .2, .7, AD, AX, 2.85, az, paper); box(g, AW + .2, .04, .02, AX, 2.5, wallZ + AD + .001, flat('#f4f0e6'));
  const sky = (() => { const [c, gg] = cvs(128, 256); const gr = gg.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, '#7cc4f4'); gr.addColorStop(1, '#d8f0ff'); gg.fillStyle = gr; gg.fillRect(0, 0, 128, 256);
    gg.fillStyle = '#ffffff'; for (const [x, y, r] of [[30, 50, 16], [48, 44, 20], [68, 52, 14], [90, 120, 12], [104, 114, 16]]) { gg.beginPath(); gg.arc(x, y, r, 0, 6.29); gg.fill(); }
    gg.fillStyle = '#6ab86a'; gg.fillRect(0, 200, 128, 56); return ctex(c); })();
  const gl = plane(g, AW, 2.4, AX, 1.3, wallZ + .005, new THREE.MeshBasicMaterial({ map: sky, color: HDR(1.05, 1.05, 1.05) })); gl.userData.noShadow = true;
  const trim = flat('#ffffff');
  box(g, AW, .06, .05, AX, 2.47, wallZ + .02, trim); box(g, AW, .06, .05, AX, .1, wallZ + .02, trim); box(g, .05, 2.4, .05, AX, 1.3, wallZ + .02, trim);
  for (const s of [-1, 1]) box(g, .06, 2.4, .05, AX + s * (AW / 2 - .03), 1.3, wallZ + .02, trim);
  box(g, AW, .04, .05, AX, 1.85, wallZ + .02, trim);
  cyl(g, .022, .022, AW, AX, CURT.rod, CURT.z, flat('#8a5a34'), [0, 0, Math.PI / 2], 10);
  for (const s of [-1, 1]) cyl(g, .045, .045, .02, AX + s * (AW / 2 - .01), CURT.rod, CURT.z, flat('#6a4224'), [0, 0, Math.PI / 2], 14);   // the rod's end plates on the alcove walls
  const cm = new THREE.MeshBasicMaterial({ map: curtainTex(), side: THREE.DoubleSide, color: HDR(.95, .95, .95) });
  for (const s of [-1, 1]) { const p = plane(g, CURT.w / 2 + .04, CURT.rod - .2, CURT.x + s * CURT.w / 4, (CURT.rod + .14) / 2 - .03, CURT.z + s * .005, cm); p.userData.noShadow = true; }
  for (let k = 0; k < 9; k++) { const r = new THREE.Mesh(new THREE.TorusGeometry(.03, .007, 6, 14), flat('#6a4224')); r.position.set(CURT.x - CURT.w / 2 + .03 + k * (CURT.w - .06) / 8, CURT.rod - .02, CURT.z); g.add(r); }
  // the laundry basket (wicker) with a lid that lifts
  const wk = painted(wickerTex());
  const bs = new THREE.Mesh(new THREE.CylinderGeometry(BR, BR * .88, BH, 28, 1, true), new THREE.MeshLambertMaterial({ map: wk.map, side: THREE.DoubleSide })); bs.position.set(BASKET.x, BH / 2, BASKET.z); g.add(bs);
  cyl(g, BR * .88, BR * .88, .02, BASKET.x, .01, BASKET.z, flat('#a87840'), [0, 0, 0], 28);
  const rimR = new THREE.Mesh(new THREE.TorusGeometry(BR, .025, 8, 28), flat('#b8884a')); rimR.rotation.x = Math.PI / 2; rimR.position.set(BASKET.x, BH, BASKET.z); g.add(rimR);
  dyn.lid = new THREE.Group(); g.add(dyn.lid); dyn.lid.position.set(BASKET.x, BH + .02, BASKET.z);
  cyl(dyn.lid, BR + .03, BR + .03, .05, 0, 0, 0, wk, [0, 0, 0], 28); ball(dyn.lid, .05, 0, .05, 0, flat('#8a5a34'));
  // a sofa (right of the curtain, clear of the seeker), a lamp, a plant, pictures, a rug
  const sof = flat('#e8984a'), arm = flat('#d8803a'); box(g, 1.5, .45, .7, X + .35, .3, -2.1, sof); box(g, 1.5, .5, .18, X + .35, .7, -2.4, sof); for (const s of [-1, 1]) box(g, .18, .58, .7, X + .35 + s * .78, .4, -2.1, arm);
  ball(g, .17, X + .05, .6, -2.1, flat('#f4d84a'), [1, .7, .5]); ball(g, .17, X + .65, .6, -2.1, flat('#5ab8e8'), [1, .7, .5]);
  plane(g, .6, .46, X + .35, 1.75, -2.46, new THREE.MeshLambertMaterial({ map: pictureTex(1) })); plane(g, .4, .32, X + 1.15, 1.65, -2.46, new THREE.MeshLambertMaterial({ map: pictureTex(0) }));
  cyl(g, .18, .14, .34, X - 2.0, .17, -1.9, flat('#d8603a'), [0, 0, 0], 16); ball(g, .34, X - 2.0, .7, -1.9, flat('#4a9a5a'), [1, 1.4, 1]);
  cyl(g, .02, .02, 1.5, X + 1.8, .75, -2.2, flat('#3a3a40'), [0, 0, 0], 6); cyl(g, .16, .24, .26, X + 1.8, 1.55, -2.2, flat('#f4e0a8'), [0, 0, 0], 16);
  { const r = new THREE.Mesh(new THREE.CircleGeometry(1.2, 40), flat('#f4c8a0')); r.rotation.x = -Math.PI / 2; r.scale.set(1.4, .7, 1); r.position.set(X + .1, .006, -.9); r.userData.noShadow = true; g.add(r); }
  const L = rigOf(scene, 'room');
  L.add(new THREE.HemisphereLight('#fff8ec', '#9a7a60', 1.8));
  spot(L, '#fff0d8', 22, [X + 1.4, 2.9, 2.6], [X, .5, -1.6], .95);
  spot(L, '#d8ecff', 10, [X - 2.6, 2.4, 1.8], [X, .8, -1.8], .8, 1024);
  sets.room = { g }; shadows(g);
}

// ---------------------------------------------------------------- BUNK (x = 200): two bunk beds, morning
// Each bed: a closed base down to the floor (nothing shows under it), a head- and footboard, a pillow at the head end,
// a puffy duvet that flattens when the sleeper sits up. The top bunk sits just over his head when he sits up.
const MAT_TOP = .52;
const BUNKS = { tall: { x: BK - 1.2, w: 2.2 }, short: { x: BK + 1.2, w: 2.2 } }, BUNK_Z = -1.55, BUNK_D = .95, CARD_Z = BUNK_Z + .05;
function bunkBed(g, x, w, quilt, pillowCol) {
  const wood = flat('#c07a48'), dark = flat('#a8683a'), grp = new THREE.Group(); g.add(grp);
  for (const dx of [-w / 2, w / 2]) for (const dz of [-BUNK_D / 2, BUNK_D / 2]) box(grp, .09, 2.3, .09, x + dx, 1.15, BUNK_Z + dz, wood);
  box(grp, w, MAT_TOP - .1, BUNK_D, x, (MAT_TOP - .1) / 2, BUNK_Z, dark);                               // the closed base (drawers)
  for (const dx of [-.5, .5]) { box(grp, w * .42, .22, .02, x + dx * w * .48, .22, BUNK_Z + BUNK_D / 2 + .005, wood); ball(grp, .03, x + dx * w * .48, .22, BUNK_Z + BUNK_D / 2 + .02, flat('#f4d890')); }
  box(grp, w - .04, .12, BUNK_D - .02, x, MAT_TOP - .06, BUNK_Z, flat('#f6f2ea'));                        // the mattress
  box(grp, .06, .42, BUNK_D, x - w / 2, MAT_TOP + .12, BUNK_Z, wood); box(grp, .06, .3, BUNK_D, x + w / 2, MAT_TOP + .06, BUNK_Z, wood);   // head- and footboard
  const up = new THREE.Group(); grp.add(up);
  box(up, w + .06, .14, BUNK_D + .06, x, .07, BUNK_Z, wood); box(up, w - .04, .12, BUNK_D - .04, x, .2, BUNK_Z, flat('#f6f2ea'));
  for (let k = 0; k < 5; k++) box(up, .05, .015, BUNK_D, x - w / 2 + .2 + k * (w - .4) / 4, -.005, BUNK_Z, flat('#8a5030'));      // slats under the top bunk
  box(up, w, .05, .04, x, .42, BUNK_Z + BUNK_D / 2, wood); box(up, w, .05, .04, x, .32, BUNK_Z + BUNK_D / 2, wood);
  box(up, w - .3, .14, BUNK_D - .1, x + .12, .33, BUNK_Z, painted(quiltTex(shade(quilt, .9))));
  for (const k of [0, 1, 2]) box(grp, .5, .04, .04, x + w / 2 - .3, .95 + k * .3, BUNK_Z + BUNK_D / 2 + .07, wood);
  for (const s of [-1, 1]) box(grp, .04, 1.3, .04, x + w / 2 - .3 + s * .25, 1.25, BUNK_Z + BUNK_D / 2 + .07, wood);
  ball(grp, .26, x - w / 2 + .34, MAT_TOP + .1, BUNK_Z - .2, flat(pillowCol), [1.05, .42, .6]);       // the pillow, against the headboard, behind the head
  // the duvet: a puffy slab with a rolled front edge, from the chest to the foot end
  const qm = painted(quiltTex(quilt)), dv = new THREE.Group(); grp.add(dv); dv.position.set(x + w * .14, MAT_TOP, BUNK_Z + .02);
  const dw = w * .72; cyl(dv, .5, .5, dw, 0, 0, 0, qm, [0, 0, Math.PI / 2], 28); dv.scale.z = BUNK_D + .04;
  return { up, dv, x, w };
}
function setDuvet(b, h) { b.dv.scale.y = 2 * h; }
function buildBunk(scene) {
  const X = BK, g = new THREE.Group(); scene.add(g);
  box(g, 10, .1, 9, X, -.05, 0, painted(woodTex({ base: '#b8865a', rep: [6, 5] })));
  const paper = painted(wallpaperTex('#f4d890', '#fbe8b8'));
  plane(g, 10, 3.6, X, 1.8, -2.2, paper); plane(g, 9, 3.6, X - 3.4, 1.8, 0, paper, Math.PI / 2); plane(g, 9, 3.6, X + 3.4, 1.8, 0, paper, -Math.PI / 2);
  box(g, 10, .2, 9, X, 3.6, 0, flat('#f8f4ec'));
  // the window between the beds, morning sun, a curtain each side
  const view = plane(g, .7, .9, X, 2.0, -2.17, new THREE.MeshBasicMaterial({ color: HDR(1.6, 1.75, 1.9) })); view.layers.set(1); view.userData.noShadow = true;
  box(g, .8, 1.0, .04, X, 2.0, -2.19, flat('#ffffff')); for (const s of [-1, 1]) box(g, .2, 1.2, .05, X + s * .5, 2.0, -2.14, flat('#6ab8e8'));
  dyn.bunkT = bunkBed(g, BUNKS.tall.x, BUNKS.tall.w, '#5a8ae8', '#e8f0ff');
  dyn.bunkS = bunkBed(g, BUNKS.short.x, BUNKS.short.w, '#f08a8a', '#fff0e8');
  // a rug, a nightstand with an alarm clock between the beds
  { const r = new THREE.Mesh(new THREE.CircleGeometry(1.0, 40), flat('#8ad0b0')); r.rotation.x = -Math.PI / 2; r.scale.set(1.3, .6, 1); r.position.set(X, .006, -.4); r.userData.noShadow = true; g.add(r); }
  box(g, .36, .5, .36, X, .25, -1.8, flat('#e8483a')); box(g, .38, .04, .38, X, .52, -1.8, flat('#f4c430'));
  cyl(g, .08, .08, .05, X, .62, -1.8, flat('#5ab8e8'), [Math.PI / 2, 0, 0], 20);
  const L = rigOf(scene, 'bunk');
  L.add(new THREE.HemisphereLight('#fff6e4', '#9a7a5a', 1.8));
  spot(L, '#ffe8c0', 22, [X + .2, 3.2, 2.8], [X, .6, -1.5], 1.0);
  spot(L, '#fff2d0', 10, [X, 2.2, -3.5], [X, .5, -.5], .9, 1024);
  sets.bunk = { g }; shadows(g);
}

// ---------------------------------------------------------------- CINEMA (x = 300): the box office
// A booth with a high counter (1.22 m) and a glass window; the cashier inside. Seen from inside the booth (the
// cashier's view), the tall kid shows his whole face over the counter, the short one only the top of her bun.
const CTR = { z: -1.3, top: 1.22, x0: CI - 1.3, x1: CI + 1.0 }, CASH = V(CI + .2, 0, -1.85);
const QTALL = V(CI - .3, 0, -.7), QSHORT = V(CI - .95, 0, .25), ASIDE = V(CI - .55, 0, -.45), AT_WIN = V(CI + .35, 0, -.82), AFTER = { s: V(CI + .3, 0, -.35), t: V(CI - .5, 0, -.5) };
function buildCin(scene) {
  const X = CI, g = new THREE.Group(); scene.add(g);
  box(g, 12, .1, 10, X, -.05, 1, painted(carpetTex()));
  const wallM = flat('#8a4a7a'); plane(g, 12, 4, X, 2, -3.2, wallM); for (const s of [-1, 1]) plane(g, 10, 4, X + s * 5, 2, 1, wallM, -s * Math.PI / 2);
  box(g, 12, .2, 10, X, 4, 1, flat('#2a1a34')); plane(g, 12, 4, X, 2, 5.5, wallM, Math.PI);
  for (const [i, x] of [[1, X - 1.2], [0, X + 1.2]]) plane(g, .76, 1.12, x, 1.9, 5.47, new THREE.MeshLambertMaterial({ map: posterTex(i) }), Math.PI);
  // the booth: counter, glass, roof, side walls; inside a back wall with a ticket roll
  const red = flat('#c8303a'), gold = flat('#f4c040'), cw = CTR.x1 - CTR.x0, cx = (CTR.x0 + CTR.x1) / 2;
  box(g, cw, CTR.top, .5, cx, CTR.top / 2, CTR.z, red); box(g, cw + .06, .06, .56, cx, CTR.top + .03, CTR.z, gold);
  for (let k = 0; k < 4; k++) box(g, .04, CTR.top - .2, .02, CTR.x0 + .3 + k * (cw - .6) / 3, CTR.top / 2, CTR.z + .26, gold);
  const glass = plane(g, cw, .9, cx, CTR.top + .5, CTR.z - .02, new THREE.MeshBasicMaterial({ color: '#cfeaff', transparent: true, opacity: .14, depthWrite: false, side: THREE.DoubleSide })); glass.userData.noShadow = true; glass.visible = false;   // no glass pane: it hid the cashier (transparency sorting); the open window reads fine
  box(g, cw, .04, .04, cx, CTR.top + .06, CTR.z - .02, gold);
  box(g, cw + .2, .3, .7, cx, CTR.top + 1.05, CTR.z - .1, red); box(g, cw + .22, .06, .72, cx, CTR.top + .9, CTR.z - .1, gold);
  for (const x of [CTR.x0, CTR.x1]) box(g, .08, 2.6, .6, x, 1.3, CTR.z - .05, red);
  // inside the booth, on a shelf behind the glass: a cash register and the ticket printer (a roll of yellow tickets)
  box(g, .34, .18, .18, CI - .9, CTR.top + .15, CTR.z - .14, flat('#5a6a7a')); box(g, .3, .08, .1, CI - .9, CTR.top + .27, CTR.z - .17, flat('#3a4450'), [-.4, 0, 0]);
  box(g, .2, .14, .16, CI - 1.15, CTR.top + .13, CTR.z - .14, flat('#e8e4dc')); cyl(g, .06, .06, .16, CI - 1.15, CTR.top + .25, CTR.z - .14, flat('#ffd23a'), [0, 0, Math.PI / 2], 16);
  box(g, cw, 2.6, .05, cx, 1.3, CASH.z - .5, flat('#6a3a4a'));
  // the queue rope posts, a popcorn machine, posters (pictures only), wall lamps
  for (const x of [X + 1.7, X + 2.7]) { cyl(g, .03, .03, .9, x, .45, -.05, gold, [0, 0, 0], 10); cyl(g, .12, .12, .04, x, .02, -.05, gold, [0, 0, 0], 16); ball(g, .05, x, .92, -.05, gold); }
  cyl(g, .025, .025, 1.0, X + 2.2, .8, -.05, red, [0, 0, Math.PI / 2], 8);
  box(g, .7, .8, .5, X - 2.2, .4, -2.6, red); const pg = plane(g, .6, .6, X - 2.2, 1.1, -2.34, new THREE.MeshBasicMaterial({ color: '#fff4c0', transparent: true, opacity: .5 })); pg.userData.noShadow = true;
  box(g, .7, .7, .5, X - 2.2, 1.15, -2.6, flat('#f4e4a8')); box(g, .74, .08, .54, X - 2.2, 1.54, -2.6, red);
  for (let i = 0; i < 18; i++) ball(g, .045, X - 2.45 + (i % 6) * .1, .85 + Math.floor(i / 6) * .08, -2.38, flat('#fff2b0'));
  for (const [i, x] of [[0, X + 1.9], [1, X + 2.8], [2, X - 3.2]]) { plane(g, .76, 1.12, x, 1.9, -3.17, new THREE.MeshLambertMaterial({ map: posterTex(i) })); }
  for (const x of [X - 1.6, X + 2.35]) lamp(g, new THREE.SphereGeometry(.09, 12, 8), x, 2.7, -3.12, HDR(3, 2.6, 1.8));
  const L = rigOf(scene, 'cin');
  L.add(new THREE.HemisphereLight('#fff0e0', '#6a3a4a', 1.8));
  spot(L, '#ffe8c8', 24, [X + 1.2, 3.6, 2.6], [X, .6, -1.0], .95);
  spot(L, '#ffd8b0', 12, [X - .2, 2.3, -2.4], [X + .3, 1.2, .5], .9, 1024);
  sets.cin = { g }; shadows(g);
}

// ---------------------------------------------------------------- CAST
const KID = { bodyW: 186, limb: 15, collar: false };
export const LOOK = {
  tall: { ...KID, cloth: '#4a7ad8', hairStyle: 'crop', hairColor: '#6a4028', height: 2.15, bodyW: 176, pants: '#c8a070' },
  short: { ...KID, cloth: '#f4c430', hairStyle: 'bun', hairColor: '#8a5230', height: 1.3, bodyW: 200, headW: 296, headH: 270, pocket: true },
  seek: { ...KID, cloth: '#3aa87a', hairStyle: 'crop', hairColor: '#2a1a14', height: 1.62, pants: '#5a4a3a' },
  cashier: { ...KID, cloth: '#c83a5a', hairStyle: 'long', hairColor: '#3a2418', height: 1.7, bodyW: 200, collar: true, buttons: '#f4d860', scarf: '#f4c040' },
};
const hipH = (name, sc = 1) => (1000 - 648) * cast[name].px * sc;          // how high the hip sits over the soles (m)

// ---------------------------------------------------------------- TIMING (all pinned to words)
let T_ = null;
function timing() {
  return {
    b1: .34,                                   // the hook: he is already shooting up — BONK at 0.34 s
    b2: W('bonk'),
    herHook: W('3') - .05,
    one: W('One'), tall1: W('Tall'), and1: W('and'), sh2: W('Short', 2),
    two: W('Two'), tall2: W('Tall', 2), but: W('but'), out: W('out'),
    sh3: W('Short', 3), fit: W('fit'), basket: W('basket'), times: W('Times'), zero: W('Zero'),
    three: W('Three'), tall3: W('Tall', 3), pay: W('pay'), full: W('full'), price: W('price'), sh4: W('Short', 4),
    kid: W('One', 2), ticket: W('ticket'), please: W('please'), and3: W('And', 3), popcorn: W('popcorn'), send: W('Send'), and4: W('And', 4), sub: W('subscribe'),
  };
}

// ---------------------------------------------------------------- CAMERA: clean hard cuts, small motivated moves inside a shot
function cameraPath() {
  const TB = BUNKS.tall, SB = BUNKS.short, T = T_;
  const sitT = [TB.x - .05, 1.3, 1.5], sitL = [TB.x - .05, 1.1, -1.55];
  const keys = [
    // HOOK: on him, he's already sitting up — BONK
    { t: 0, pos: sitT, look: sitL, fov: 46, creep: .3, drift: .02 },
    // "...3 secret advantages": her, lying back, comfortable and smug
    { t: T.herHook, move: 'cut', pos: [SB.x - .55, 1.15, 1.45], look: [SB.x - .55, .85, -1.55], fov: 44, creep: .35, drift: .02 },
    // "One: bunk beds.": both beds
    { t: T.one - .04, move: 'cut', pos: [BK - .4, 1.2, 4.3], look: [BK - .4, 1.05, -1.5], fov: 60, creep: .25, drift: .03 },
    // "Tall people wake up and... BONK.": him lying, then up with him
    { t: T.tall1 - .04, move: 'cut', pos: [TB.x - .85, 1.25, 1.5], look: [TB.x - .85, 1.0, -1.55], fov: 46, creep: .3 },
    { t: T.and1 - .06, move: 'cut', pos: [TB.x - .75, .72, .8], look: [TB.x + .1, 1.4, -1.55], fov: 54, creep: .25, drift: .0 },   // a low angle from the foot end
    // "Short people? Not even a scratch."
    { t: T.sh2 - .04, move: 'cut', pos: [SB.x - .4, 1.2, 1.5], look: [SB.x - .4, .95, -1.55], fov: 46, creep: .35, drift: .02 },
    // "Two: hide and seek.": the living room, the seeker counting
    { t: T.two - .04, move: 'cut', pos: [RM - .1, 1.45, 3.1], look: [RM - .1, 1.05, -1.6], fov: 56, creep: .3, drift: .04 },
    // "Tall people hide behind the curtain... but their head sticks out."
    { t: T.tall2 - .04, move: 'cut', pos: [CURT.x + .2, 1.3, .7], look: [CURT.x, 1.15, -2.2], fov: 52, creep: .3 },
    { t: T.but + .05, dur: .4, move: 'glide', pos: [CURT.x + .15, 1.65, .1], look: [CURT.x, 1.6, -2.3], fov: 46, creep: .3 },
    // "...out.": the seeker found him, points and grins
    { t: T.out + .12, move: 'cut', pos: [RM - .3, 1.35, 1.2], look: [RM - .25, 1.15, -.6], fov: 48, creep: .3 },
    // "Short people fit in the laundry basket.": the basket, the lid lifts a crack
    { t: T.sh3 - .04, move: 'cut', pos: [BASKET.x - .1, 1.0, -.2], look: [BASKET.x, .55, -1.55], fov: 46, creep: .3 },
    // the seeker comes right up to the basket... "Times found? Zero."
    { t: T.basket - .05, move: 'cut', pos: [BASKET.x - .4, 1.15, 1.2], look: [BASKET.x - .4, .85, -1.5], fov: 50, creep: .35, drift: .02 },
    // "Three: kids' prices.": the box office
    { t: T.three - .04, move: 'cut', pos: [CI - .35, 1.45, 3.3], look: [CI - .35, 1.1, -1.2], fov: 56, creep: .25, drift: .0 },
    // "Tall people pay full price.": the cashier's view through the glass
    { t: T.tall3 - .04, move: 'cut', pos: [CI + .0, 1.45, 2.6], look: [CI + .0, 1.3, -1.3], fov: 50, creep: .2, drift: .0 },
    // "Short people?": the same view — only the top of her bun over the counter
    { t: T.sh4 - .04, move: 'cut', pos: [CI - .08, 1.2, 2.4], look: [CI - .08, 1.1, -1.2], fov: 56, creep: .2, drift: .0 },
    // "One kid's ticket, please.": out front, low, her and him behind her
    { t: T.kid - .04, move: 'cut', pos: [CI - .08, 1.2, 2.4], look: [CI - .08, 1.15, -1.3], fov: 56, creep: .2, drift: .0 },
    // "And enough money left for... popcorn.": him and his empty wallet, then her with the giant bucket
    { t: T.and3 - .04, move: 'cut', pos: [CI - .62, 1.45, 1.4], look: [CI - .55, 1.15, -.5], fov: 54, creep: .2, drift: .0 },
    { t: T.popcorn - .06, move: 'cut', pos: [CI + .32, .95, 1.4], look: [CI + .32, .8, -.35], fov: 50, creep: .2, drift: .0 },
    // "Send this to your shortest friend.": both of them
    { t: T.send - .04, move: 'cut', pos: [CI - .07, 1.3, 2.9], look: [CI - .07, 1.05, -.5], fov: 52, creep: .2, drift: .0 },
  ];
  const cp = new CamPath(keys, { fps: FPS });
  cp.kick(T.b1, .55); cp.kick(T.b2 + .02, 1.1); cp.kick(T.zero + .02, .25);
  return cp;
}

// ---------------------------------------------------------------- SETUP
export async function setup(ctx) {
  C = ctx; W = wordTimes(ctx.words); T_ = timing();
  DUR = Math.ceil((ctx.words[ctx.words.length - 1].end + 1.0) * FPS) / FPS;     // ends on the subscribe button
  const { scene } = ctx;
  scene.background = new THREE.Color('#2a3048');
  buildRoom(scene); buildBunk(scene); buildCin(scene);
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, scene);
  dyn.sparkle = new Smoke(scene, { color: '#ffe680', maxPoints: 200, H: ctx.H, additive: true });
  dyn.zzz = new Smoke(scene, { color: '#f4f6ee', maxPoints: 160, H: ctx.H });
  const sitY = MAT_TOP + .02 - hipH('tall'); dyn.upY = sitY + (1000 - 70) * cast.tall.px - .015;
  for (const b of [dyn.bunkT, dyn.bunkS]) b.up.position.y = dyn.upY;
  dyn.cam = cameraPath();
}

// ---------------------------------------------------------------- PER FRAME
const GRADE = { room: [1.02, 1.0, .98], bunk: [1.03, 1.0, .97], cin: [1.02, .99, 1.0] };
const SHADE = { room: '#dce4e6', bunk: '#e8dcd8', cin: '#e6d8e4' };
const KEYPOS = { room: V(RM + 1.4, 2.9, 2.6), bunk: V(BK + .2, 3.2, 2.8), cin: V(CI + 1.2, 3.6, 2.6) };
const SEED = { tall: 0, short: 1.7, seek: 3.1, cashier: 4.4 };
// squash & stretch after an impact: k > 0 squashes (shorter, wider), k < 0 stretches
const squash = (c, k) => { if (!k) return; c.mesh.scale.y *= 1 - k; c.mesh.scale.x *= 1 + k * .6; };
// an impact curve: squash fast, overshoot into a stretch, settle
// arm poses that ease from one key to the next with a little overshoot (anticipation/follow-through)
const backOut = x => { const c = 1.6; x = Math.min(1, Math.max(0, x)) - 1; return 1 + (c + 1) * x * x * x + c * x * x; };
function poseAt(t, keys, dur = .24) {
  let i = 0; while (i + 1 < keys.length && keys[i + 1][0] <= t) i++;
  const [t0, P] = keys[i]; if (i === 0 || t >= t0 + dur) return P;
  const Q = keys[i - 1][1], e = backOut((t - t0) / dur); return [Q[0] + (P[0] - Q[0]) * e, Q[1] + (P[1] - Q[1]) * e];
}
const moveAt = (t, keys, dur = .45) => { let i = 0; while (i + 1 < keys.length && keys[i + 1][0] <= t) i++;
  const [t0, P] = keys[i]; if (i === 0 || t >= t0 + dur) return P; const Q = keys[i - 1][1], e = S((t - t0) / dur); return Q.clone().lerp(P, e); };
const walking = (t, keys, dur = .45) => keys.some(([t0], i) => i > 0 && t > t0 && t < t0 + dur);
const impact = (d, amp = .1) => d < 0 ? 0 : amp * Math.exp(-d * 9) * Math.cos(d * 26);

export function frame(t, ctx) {
  const { cam } = ctx, T = T_;
  const cp = dyn.cam.apply(cam, t);
  const px = cam.position.x;
  let where = 'bunk', best = 1e9; for (const [k, x] of Object.entries(SETX)) { const d = Math.abs(px - x); if (d < best) { best = d; where = k; } }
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
    const breath = Math.sin(t * 2.5 + SEED[name] * 3) * 3;                       // subtle breathing
    const idle = roll ? {} : { lean: (p.lean || 0) + Math.sin(t * 1.15 + SEED[name] * 2) * 1.4, tilt: (p.tilt || 0) + Math.sin(t * .8 + SEED[name]) * 2.2 };
    c.draw({ shade: shadeC, lit: -1, ...p, bob: (p.bob || 0) + breath, ...idle }); c.castFrom(keyPos);
    if (roll) { c.mesh.rotation.y = 0; c.mesh.rotation.z = roll; }
    if (noCast || roll) { c.shadow.visible = false; c.caster.visible = false; }
    return c;
  };
  const inBed = (name, hx, up, p, wobble = 0) => {
    const roll = Math.PI / 2 * (1 - up) + wobble, hy = MAT_TOP + lerp(.2, .02, up), h = hipH(name);
    return put(name, hx + h * Math.sin(roll), CARD_Z, p, { y: hy - h * Math.cos(roll), roll: roll || 1e-6, flat: true });
  };
  let focus = null;
  const look = { sat: 1.15, lift: [.06, .05, .09], bloom: .4, vignette: .24, tint: GRADE[where], blur: 0 };
  dyn.hitT = null; dyn.kernel = null;

  // ================= BUNK =================
  if (where === 'bunk') {
    const TB = dyn.bunkT, SB = dyn.bunkS;
    // him. Hook: already rising (a little crouch, then up), BONK at b1, he rubs his head, frustrated, and lies back down
    // before "One". Then: lying, wakes on "wake", a breath in (anticipation) on "and...", shoots up — BONK.
    let up, tb, ant = 0;
    if (t < T.one) { up = lerp(.45, 1, ramp(t, .0, T.b1)) * (1 - ramp(t, T.one - .5, T.one - .1)); tb = T.b1; ant = t < .12 ? .06 * Math.sin(t / .12 * Math.PI) : 0; }
    else { up = ramp(t, T.b2 - .26, T.b2); tb = T.b2; ant = t > T.b2 - .5 && t < T.b2 - .26 ? -.05 * Math.sin((t - (T.b2 - .5)) / .24 * Math.PI) : 0; }
    const d = t - tb, hit = d >= 0 && up > .9;
    const wob = hit ? -.06 * Math.exp(-d * 6) * Math.sin(d * 40) : 0;
    const awake = t < T.one || t >= W('wake');
    const big = tb === T.b2;                     // the second bonk: bigger squash, both hands clutch the head, he shakes it off
    const ex = !hit ? (awake ? (t > T.b2 - .5 && t < T.b2 ? 'focused' : 'neutral') : 'smile') : d < (big ? .4 : .5) ? 'surprised' : 'angry';
    const rub = hit && d > .3;
    const Tc = inBed('tall', TB.x - TB.w / 2 + 1.32, up, { expr: ex, look: hit && d > .5 ? -.3 : 0, gazeY: hit ? (d < .5 ? -.8 : .3) : 0, gazeX: hit && d > .5 ? -.6 : 0,
      blink: awake ? bl(11, T.b1, T.b2) : 1,
      armL: up < .5 ? [4, 0] : big && hit ? poseAt(d, [[0, [14, 10]], [.12, [150 + Math.sin(t * 16) * 6, 60]]], .18) : [14, 10],
      armR: big && hit ? poseAt(d, [[0, [14, 10]], [.12, [150 + Math.sin(t * 16 + 1) * 6, 60]]], .18) : rub ? [165 + Math.sin(t * 14) * 8, 120] : up < .5 ? [4, 0] : [14, 10],
      brow: hit ? (d < .5 ? 1 : .4) : 0, tilt: hit ? (big ? Math.sin(d * 24) * 11 * Math.exp(-d * 1.6) : d > .5 ? -6 : 0) : 0,
      lid: big && hit && d > .4 ? .15 : 0 }, wob * (big ? 1.8 : 1));
    squash(Tc, (hit ? impact(d, big ? .22 : .12) : 0) + ant);
    dyn.headT = up > .9 ? Tc.toWorld(0, 70) : null; dyn.hitT = hit ? tb : null;
    TB.up.position.y = dyn.upY + (hit ? .03 * Math.exp(-d * 8) * Math.abs(Math.sin(d * 30)) : 0);
    setDuvet(TB, lerp(.42, .24, up));
    if (!awake) dyn.zzz.wisps.push({ n: 5, size: .06, alpha: .9, speed: .35, seed: 3, path: (u) => [TB.x - TB.w / 2 + .45 + u * .25, MAT_TOP + .55 + u * .5, BUNK_Z + .3] });
    // her. Hook: lying wide awake, totally comfortable, a smug look at us and a wink. Later: sits up on "Short people?",
    // a big lazy stretch nowhere near the top bunk, and a sarcastic little smirk + wink on "scratch".
    const sup = t < T.sh2 ? 0 : ramp(t, T.sh2 - .02, T.sh2 + .3), str = ramp(t, W('Not') - .1, W('Not') + .3);
    const hookH = t < T.one;
    inBed('short', SB.x - SB.w / 2 + .85, sup, { expr: sup < .5 ? (hookH ? 'smug' : 'smile') : t >= W('scratch') ? 'smug' : 'proud', look: hookH ? .15 : .1, gazeX: hookH ? .9 : 0,
      blink: sup < .5 && !hookH ? 1 : bl(12, W('scratch')), wink: (hookH && t > W('advantages') && t < W('advantages') + .45) || (t > W('scratch') + .05 && t < W('scratch') + .5) ? -1 : 0,
      armL: sup < .5 ? [4, 0] : [lerp(14, 135, str), lerp(10, 30, str)], armR: sup < .5 ? [4, 0] : [lerp(14, 135, str), lerp(10, 30, str)], tilt: sup > .5 ? Math.sin(t * 2) * 4 : 0 });
    setDuvet(SB, lerp(.36, .2, sup));
    if (sup < .5 && !hookH) dyn.zzz.wisps.push({ n: 5, size: .05, alpha: .9, speed: .35, seed: 4, path: (u) => [SB.x - SB.w / 2 + .4 + u * .2, MAT_TOP + .45 + u * .5, BUNK_Z + .3] });
    if (t >= W('scratch') - .05) dyn.sparkle.wisps.push({ n: 10, size: .035, alpha: .7, speed: .5, seed: 7, path: (u, tt, i) => { const a = i * 2.4 + tt * 2; return [SB.x - SB.w / 2 + .85 + Math.cos(a) * (.45 + u * .1), MAT_TOP + .3 + ((i * .37 + u) % 1) * .9, BUNK_Z + Math.sin(a) * .2 + .3]; } });
    focus = cam.position.x < BK - .5 ? V(TB.x - .5, 1.2, BUNK_Z) : cam.position.x > BK + .5 ? V(SB.x - .5, .9, BUNK_Z) : null;
  }

  // ================= ROOM: hide and seek =================
  if (where === 'room') {
    // the seeker: counts (hands over his eyes) until "Tall", turns and searches; on "but their head sticks out" he spots
    // the head and points, grinning. Then he walks right up to the basket ("basket"), stares at it (suspense), looks
    // away, and shrugs on "Zero".
    const tWalk0 = T.basket - .3, tWalk1 = T.times - .05;
    let sx = RM - .1, sz = -.55, sp;
    if (t < T.tall2 - .1) sp = { expr: 'focused', look: 0, blink: 1, armL: [125, 140], armR: [125, 140], lean: -2 };
    else if (t < T.sh3 - .1) { const pt = t >= T.but + .1, sc = Math.sin(t * 4.5);
      sp = { expr: pt ? 'grin' : 'focused', look: pt ? -.7 : sc * .7, gazeX: pt ? -.8 : sc * .9, gazeY: pt ? .4 : 0, blink: bl(7, T.but), armL: poseAt(t, [[0, [125, 140]], [T.tall2 - .1, [20, 10]], [T.but + .1, [150, 20]]]), armR: poseAt(t, [[0, [125, 140]], [T.tall2 - .1, [20, 10]]]), lean: pt ? -4 : 0, bob: pt ? Math.abs(Math.sin((t - T.but) * 9)) * 10 * Math.exp(-(t - T.but) * 2) : 0, tilt: pt ? -5 : sc * 4 }; }
    else {
      const wk = ramp(t, tWalk0, tWalk1), walking = t > tWalk0 && t < tWalk1;
      sx = lerp(RM - .1, BASKET.x - .55, wk); sz = lerp(-.55, -1.25, wk);
      const stare = t >= tWalk1 && t < W('found') + .3, away = t >= W('found') + .3, shrug = t >= T.zero - .08;
      const sc = Math.sin(t * 4);
      sp = { expr: shrug ? 'worried' : stare ? 'focused' : 'neutral', look: stare ? .55 : away ? -.6 : sc * .6, gazeX: stare ? .9 : away ? -.9 : sc * .8, gazeY: stare ? -.8 : 0, lookY: stare ? -.6 : 0,
        blink: bl(8, T.zero), armL: poseAt(t, [[0, [20, 10]], [T.zero - .08, [70, -90]]]), armR: poseAt(t, [[0, [20, 10]], [T.zero - .08, [70, -90]]]), step: walking ? (t - tWalk0) * 13 : undefined,
        bob: walking ? Math.abs(Math.sin((t - tWalk0) * 13)) * 6 : shrug ? -Math.min(1, (t - T.zero + .08) / .12) * 10 : 0, tilt: stare ? 7 : 0, brow: shrug ? .6 : stare ? .5 : 0 };
    }
    put('seek', sx, sz, sp);
    // him behind the curtain: head and shoulders over the rod; smug, sure he's hidden, until spotted — embarrassed
    const peek = Math.sin(t * 2.2), caught = t >= T.out - .05;
    put('tall', HIDER.x, HIDER.z, { expr: caught ? 'worried' : 'smug', look: caught ? .2 : peek * .4, gazeX: caught ? .6 : peek * .6, blink: bl(9, T.out), armL: [14, 10], armR: [14, 10],
      sweat: caught ? 1 : 0, brow: caught ? .8 : 0, tilt: caught ? 5 : 0, bob: caught ? -Math.min(1, (t - T.out) * 6) * 16 : 0 }, { flat: true });
    // her, in the basket: the lid lifts a crack on "fit" (smug eyes), she hears steps — eyes wide, lid down fast;
    // holding her breath, the basket trembles; "Zero": the lid pops up, a smug peek
    const crack = ramp(t, T.fit - .05, T.fit + .2) * (1 - ramp(t, T.basket + .05, T.basket + .15));
    const pop = ramp(t, T.zero - .02, T.zero + .18);
    const lidUp = Math.max(crack, pop), hold = t > T.basket + .15 && t < T.zero - .02;
    const shake = hold ? Math.sin(t * 60) * .006 : 0;
    dyn.lid.position.y = BH + .02 + lidUp * .2 + Math.abs(shake) * 1.5; dyn.lid.rotation.z = lidUp * .12 + shake * 2;
    const sxp = t >= T.basket - .05 && t < T.basket + .15;
    put('short', BASKET.x, BASKET.z, { expr: pop > .1 ? 'smug' : sxp ? 'surprised' : 'smug', look: pop > .1 ? .15 : .2, gazeX: pop > .1 ? .9 : .6, blink: pop > .1 ? bl(10) : 0,
      wink: pop > .5 && t > T.zero + .4 && t < T.zero + .8 ? -1 : 0, armL: [14, 10], armR: [14, 10] }, { y: lerp(-.95, -.6, lidUp), flat: true });
    if (t >= T.zero) dyn.sparkle.wisps.push({ n: 10, size: .035, alpha: .7, speed: .5, seed: 6, path: (u, tt, i) => { const a = i * 2.4 + tt * 2; return [BASKET.x + Math.cos(a) * (.4 + u * .1), .4 + ((i * .37 + u) % 1) * .6, BASKET.z + Math.sin(a) * .2]; } });
    focus = cam.position.y > 1.55 && cam.position.z < .5 ? V(HIDER.x, 1.6, HIDER.z) : cam.position.x > RM + .5 ? V(BASKET.x - .3, .8, -1.4) : null;
  }

  // ================= CINEMA: kids' prices =================
  // Everything is seen from the lobby side, so the cashier is always in the picture and every note goes hand to hand:
  // his $20 from his hand into hers, her $5 from her raised hand into the cashier's, the ticket back down to her.
  if (where === 'cin') {
    const tAside = T.sh4 - .6, tWalk = T.sh4 - .5;
    // --- him
    const tPos = moveAt(t, [[0, QTALL], [tAside, ASIDE], [T.and3 - .1, AFTER.t]], .45), tWalkN = walking(t, [[0], [tAside], [T.and3 - .1]], .45);
    const disbelief = t >= T.kid + .15 && t < T.and3 - .05, broke = t >= T.and3 - .05;
    const dj = disbelief ? Math.max(0, Math.sin(Math.min(1, (t - T.kid - .15) / .38) * Math.PI)) * 34 : 0;
    const walletOut = t >= T.pay - .1 && t < tAside, billOut = t >= T.full - .12 && t < T.price + .02;
    const armLT = poseAt(t, [[0, [14, 10]], [T.pay - .1, [40, 80]], [tAside, [14, 10]], [T.kid + .15, [160, 40]], [T.and3 - .05, [30, -95]]]);
    const armRT = poseAt(t, [[0, [14, 10]], [T.full - .12, [100, 8]], [T.price + .02, [20, 12]], [T.kid + .15, [160, 40]], [T.and3 - .05, [30, -95]]]);
    const cta = t >= T.and4 - .12, wave = Math.sin((t - T.and4) * 11);
    put('tall', tPos.x, tPos.z, cta ? { expr: 'grin', look: 0, gazeX: 0, gazeY: 0, blink: bl(23, T.sub), brow: .3,
      armR: poseAt(t, [[0, [30, -95]], [T.and4 - .12, [150 + wave * 16, 25]]]), armL: [30, -95], propL: 'wallet', walletEmpty: true, bob: Math.abs(wave) * -6 } : {
      expr: broke ? 'worried' : disbelief ? 'surprised' : t >= T.price - .05 && t < tAside + .4 ? 'worried' : 'neutral',
      look: broke ? .1 : t < tAside ? .45 : -.5, gazeX: broke ? .2 : t < tAside ? .8 : -.8, gazeY: broke ? -.9 : t >= tAside ? -.5 : 0, lookY: broke ? -.7 : 0,
      blink: bl(21, T.full, T.kid, T.and3), brow: disbelief ? 1 : broke ? .7 : t >= T.price - .05 && t < tAside ? .6 : 0, tilt: broke ? -6 : disbelief ? 4 : 0, bob: -dj,
      armL: armLT, armR: armRT, step: tWalkN ? t * 13 : undefined,
      propL: walletOut || broke ? 'wallet' : undefined, walletEmpty: broke, moth: broke ? lin(t, T.and3 + .35, T.and3 + 1.3) : 0,
      propR: billOut ? 'bill' : undefined, billText: '$20', sweat: (t >= T.price && t < tAside + .5) || broke ? 1 : 0 });
    // --- the cashier: takes his $20 (left hand), looks for the voice on "Short people?", leans to look down, takes the
    // $5 and hands the ticket down (right hand)
    const takes20 = t >= T.price && t < T.price + .5, takes5 = t >= T.ticket - .02 && t < T.please - .05, givesT = t >= T.please - .05 && t < T.please + .3;
    const searching = t >= T.sh4 - .05 && t < T.kid - .05, sc = Math.sin(t * 6);
    put('cashier', CASH.x, CASH.z, { expr: t >= T.kid ? 'smile' : searching ? 'focused' : 'neutral',
      look: searching ? sc * .7 : t < tAside ? -.4 : .35, gazeX: searching ? sc * .9 : t < tAside ? -.7 : .6, gazeY: t >= T.kid - .05 && t < T.and3 ? -.7 : searching ? -.3 : 0, lookY: t >= T.kid - .05 && t < T.and3 ? -.4 : 0,
      blink: bl(20, T.sh4), brow: searching ? .6 : 0,
      armL: poseAt(t, [[0, [20, 10]], [T.full + .02, [95, 10]], [T.price + .5, [20, 10]]]),
      armR: poseAt(t, [[0, [20, 10]], [T.ticket - .12, [100, 10]], [T.please + .3, [20, 10]]]),
      propL: takes20 ? 'bill' : undefined, billText: takes20 ? '$20' : '$5', propR: takes5 ? 'bill' : givesT ? 'ticket' : undefined, paint: '#ffd23a', ticketText: '$5' }, { flat: true, y: .28 });   // she stands on the booth's raised floor
    // --- her: waits in the queue, walks up to the window (only her bun clears the counter), stretches up on tiptoe with
    // her $5, gets the ticket, steps back; "popcorn": a bucket almost as big as she is, munching; at the very end a
    // kernel flicked at the lens (the loop back to the bunk beds)
    const sPos = moveAt(t, [[0, QSHORT], [tWalk, AT_WIN], [T.and3 - .1, AFTER.s]], .5), sWalkN = walking(t, [[0], [tWalk], [T.and3 - .1]], .5);
    const pop = t >= T.popcorn - .06, hasT = t >= T.please + .25, reach = t >= T.kid - .1 && t < T.please + .25;
    const munch = pop ? Math.sin((t - T.popcorn) * 9) : 0, flick = false, ctaS = t >= T.and4 - .12;
    put('short', sPos.x, sPos.z, {
      expr: pop ? (munch > 0 ? 'grin' : 'smile') : hasT ? 'smug' : reach ? 'smile' : 'smile', look: 0, gazeY: reach ? .8 : t >= T.sh4 - .1 && !hasT && !pop ? .6 : 0, lookY: reach ? .5 : 0,
      blink: bl(22, T.kid, T.popcorn), tilt: pop ? Math.sin(t * 3) * 4 : 0, step: sWalkN ? t * 14 : undefined,
      bob: reach ? -12 - Math.sin(t * 7) * 3 : hasT && !pop ? -Math.abs(Math.sin((t - T.please - .25) * 9)) * 12 * Math.exp(-(t - T.please - .25) * 1.5) : 0,
      armL: poseAt(t, [[0, [14, 10]], [T.popcorn - .06, [60, 70]]]),
      armR: pop ? (ctaS ? poseAt(t, [[0, [60, 60]], [T.and4 - .12, [150 + Math.sin((t - T.and4) * 11 + 1) * 16, 25]]]) : [lerp(60, 135, Math.max(0, munch)), lerp(60, 150, Math.max(0, munch))])
        : poseAt(t, [[0, [14, 10]], [T.kid - .1, [140, 5]], [T.please + .25, [115, 10]], [T.and3 + .2, [14, 10]]]),
      propL: pop ? 'popcorn' : undefined, popH: 400, billText: '$5',
      propR: pop ? (ctaS ? undefined : 'kernel') : hasT && t < T.and3 + .2 ? 'ticket' : reach && t < T.ticket - .02 ? 'bill' : undefined, ticketText: '$5', paint: '#ffd23a' });
    if (hasT && !pop) dyn.sparkle.wisps.push({ n: 10, size: .035, alpha: .7, speed: .5, seed: 8, path: (u, tt, i) => { const a = i * 2.4 + tt * 2; return [sPos.x + Math.cos(a) * (.4 + u * .1), .5 + ((i * .37 + u) % 1) * .9, sPos.z + Math.sin(a) * .2]; } });
    focus = cam.position.z < 2 ? V(cam.position.x, 1.0, -.7) : null;
  }

  for (const k of ['sparkle', 'zzz']) dyn[k].update(t);
  if (focus) Object.assign(look, { focus: cam.position.distanceTo(focus), coc: 2.4, range: 2.5 });
  dyn.where = where;
  return look;
}

// ---------------------------------------------------------------- 2D overlay: graphics only
// The bonk (a yellow burst, a red bump, little stars) and, at the very end, a popcorn kernel flicked at the lens that
// fills the frame — the loop cut back to the first bonk. Only the caption is text on screen.
function star(g, x, y, r, sc) { g.beginPath(); for (let k = 0; k < 10; k++) { const b = k / 10 * 6.283 - 1.57, rr = k % 2 ? r * .45 : r; g.lineTo(x + Math.cos(b) * rr, y + Math.sin(b) * rr); } g.closePath(); g.fill(); g.stroke(); }
function kernelAt(g, x, y, r, rot, alpha, sc) {
  g.save(); g.globalAlpha = Math.max(0, alpha); g.translate(x, y); g.rotate(rot); g.fillStyle = '#fff4c8'; g.strokeStyle = '#2a1a2c'; g.lineWidth = Math.max(4 * sc, r * .04);
  g.beginPath(); for (let i = 0; i < 7; i++) { const a = i / 7 * 6.283; g.moveTo(Math.cos(a) * r * .55 + r * .45, Math.sin(a) * r * .55); g.arc(Math.cos(a) * r * .55, Math.sin(a) * r * .55, r * .45, 0, 6.29); }
  g.fill(); g.stroke(); g.fillStyle = '#fff4c8'; g.beginPath(); g.arc(0, 0, r * .7, 0, 6.29); g.fill();
  g.fillStyle = '#e8b84a'; g.beginPath(); g.arc(r * .12, r * .1, r * .14, 0, 6.29); g.fill(); g.restore();
}
export function overlay(g, t, ctx) {
  const { W: Wd, H: Ht } = ctx, sc = Wd / 1080;
  if (dyn.where === 'bunk' && dyn.headT && dyn.hitT !== null) {
    const v = dyn.headT.clone().project(C.cam);
    if (v.z <= 1) {
      const x = (v.x + 1) / 2 * Wd, y = (1 - v.y) / 2 * Ht, d = t - dyn.hitT, B = dyn.hitT === T_.b2 ? 1.7 : 1;
      if (d < .3 * B) { const k = d / (.3 * B), r = (70 + 130 * k) * sc * B;
        g.save(); g.globalAlpha = 1 - k; g.fillStyle = '#ffe24a'; g.strokeStyle = '#2a1a2c'; g.lineWidth = 6 * sc; g.beginPath();
        for (let i = 0; i < 20; i++) { const a = i / 20 * 6.283, rr = i % 2 ? r * .5 : r; g.lineTo(x + Math.cos(a) * rr, y - 10 * sc + Math.sin(a) * rr * .5); }
        g.closePath(); g.fill(); g.stroke(); g.restore(); }
      const bk = Math.min(1, d / .2), ov = d < .35 ? 1 + .25 * Math.sin(d / .35 * Math.PI) : 1, br = 26 * sc * bk * ov;
      if (br > 0) { g.save(); g.fillStyle = '#ff7a8a'; g.strokeStyle = '#2a1a2c'; g.lineWidth = 5 * sc; g.beginPath(); g.ellipse(x + 10 * sc, y + 8 * sc, br * 1.1, br, 0, Math.PI, 0); g.closePath(); g.fill(); g.stroke(); g.restore(); }
      const n = Math.min(B > 1 ? 6 : 4, Math.floor(d / .08) + 1), fade = Math.min(1, Math.max(0, (1.6 - d) / .4));
      if (fade > 0) { g.save(); g.globalAlpha = fade; g.fillStyle = '#ffd23a'; g.strokeStyle = '#2a1a2c'; g.lineWidth = 4 * sc;
        for (let i = 0; i < n; i++) { const a = d * 5 + i * 6.283 / (B > 1 ? 6 : 4); star(g, x + Math.cos(a) * 95 * sc * B, y + 10 * sc + Math.sin(a) * 26 * sc, 20 * sc, sc); } g.restore(); }
    }
  }
  // the call to action: a red subscribe button (a bell on it, no words: the caption says it) pops in on "And", a
  // cartoon hand taps it on "subscribe", it turns grey with a tick, the bell rings
  const T = T_;
  if (t >= T.and4 - .1) {
    const k = t - (T.and4 - .1), sIn = backOut(k / .3), tap = T.sub + .12, done = t >= tap, dt = t - tap;
    const press = dt >= 0 && dt < .16 ? 1 - Math.abs(dt / .08 - 1) : 0;
    const bw = 470 * sc * sIn, bh = 140 * sc * sIn * (1 - press * .12), bx = Wd / 2, by = Ht * .135;
    g.save(); g.translate(bx, by);
    g.fillStyle = 'rgba(20,10,30,.35)'; g.beginPath(); g.roundRect(-bw / 2 + 8 * sc, -bh / 2 + 12 * sc, bw, bh, bh / 2); g.fill();
    g.fillStyle = done ? '#8a8a96' : '#e8283a'; g.strokeStyle = '#2a1a2c'; g.lineWidth = 7 * sc; g.beginPath(); g.roundRect(-bw / 2, -bh / 2, bw, bh, bh / 2); g.fill(); g.stroke();
    // the bell (rings after the tap)
    const ring = done ? Math.sin(dt * 30) * .45 * Math.exp(-dt * 3) : 0, br = bh * .32;
    g.save(); g.translate(-bw * .18, 0); g.rotate(ring); g.fillStyle = '#ffffff'; g.strokeStyle = '#2a1a2c'; g.lineWidth = 4 * sc;
    g.beginPath(); g.moveTo(-br, br * .6); g.quadraticCurveTo(-br * .9, -br * 1.1, 0, -br * 1.1); g.quadraticCurveTo(br * .9, -br * 1.1, br, br * .6); g.closePath(); g.fill(); g.stroke();
    g.beginPath(); g.arc(0, br * .8, br * .25, 0, 6.29); g.fill(); g.stroke(); g.restore();
    if (done) { for (const s2 of [-1, 1]) { g.strokeStyle = '#ffffff'; g.lineWidth = 5 * sc; g.beginPath(); g.arc(-bw * .18, 0, br * 1.6, s2 > 0 ? -.6 : Math.PI - .6 + 1.2 - 1.2, s2 > 0 ? .6 : Math.PI + .6); g.stroke(); } }
    // a tick appears in a white circle on the right after the tap; before it, a white plus
    g.fillStyle = '#ffffff'; g.strokeStyle = '#2a1a2c'; g.lineWidth = 4 * sc; g.beginPath(); g.arc(bw * .2, 0, bh * .3, 0, 6.29); g.fill(); g.stroke();
    g.strokeStyle = done ? '#2aa84a' : '#e8283a'; g.lineWidth = 10 * sc; g.lineCap = 'round'; g.beginPath();
    if (done) { g.moveTo(bw * .2 - bh * .14, 0); g.lineTo(bw * .2 - bh * .03, bh * .11); g.lineTo(bw * .2 + bh * .16, -bh * .12); }
    else { g.moveTo(bw * .2 - bh * .15, 0); g.lineTo(bw * .2 + bh * .15, 0); g.moveTo(bw * .2, -bh * .15); g.lineTo(bw * .2, bh * .15); }
    g.stroke(); g.restore();
    if (done && dt < .5) { g.save(); g.globalAlpha = 1 - dt / .5; g.fillStyle = '#ffe24a'; for (let i = 0; i < 10; i++) { const a = i / 10 * 6.283, r = (60 + dt * 500) * sc; g.beginPath(); g.arc(bx + Math.cos(a) * r * 1.6, by + Math.sin(a) * r * .7, 9 * sc, 0, 6.29); g.fill(); } g.restore(); }
    // the hand: slides in from the lower right, taps, slides back out
    const hin = ramp(t, T.sub - .35, tap - .02), hout = ramp(t, tap + .35, tap + .7), hp = hin * (1 - hout);
    if (hp > 0) { const hx = lerp(Wd * 1.1, bx + bw * .2 + 20 * sc, hp), hy = lerp(Ht * .4, by + 40 * sc, hp) + press * 14 * sc;
      g.save(); g.translate(hx, hy); g.rotate(-.5); g.fillStyle = '#ffffff'; g.strokeStyle = '#2a1a2c'; g.lineWidth = 6 * sc;
      g.beginPath(); g.roundRect(-14 * sc, -70 * sc, 28 * sc, 80 * sc, 14 * sc); g.fill(); g.stroke();
      g.beginPath(); g.roundRect(-34 * sc, -4 * sc, 76 * sc, 74 * sc, 26 * sc); g.fill(); g.stroke();
      g.fillStyle = '#e8b84a'; g.beginPath(); g.roundRect(-38 * sc, 62 * sc, 84 * sc, 26 * sc, 8 * sc); g.fill(); g.stroke(); g.restore(); }
  }
}
