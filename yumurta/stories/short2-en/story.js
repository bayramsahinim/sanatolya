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
export const CAPTION = { font: '"Poppins", "Arial Black", sans-serif', size: 60, weight: 800, stroke: .13, shadow: .25, y: .7, mode: 'phrase', maxChars: 22 };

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
  // the window behind the curtain (its top hidden by the curtain), the rod, two curtain panels drawn shut
  box(g, 1.1, .8, .04, CURT.x, .85, -2.48, flat('#f4f0e6'));
  cyl(g, .025, .025, CURT.w + .3, CURT.x, CURT.rod, CURT.z, flat('#8a5a34'), [0, 0, Math.PI / 2], 10);
  for (const s of [-1, 1]) ball(g, .045, CURT.x + s * (CURT.w / 2 + .15), CURT.rod, CURT.z, flat('#8a5a34'));
  const cm = new THREE.MeshBasicMaterial({ map: curtainTex(), side: THREE.DoubleSide, color: HDR(.95, .95, .95) });
  for (const s of [-1, 1]) { const p = plane(g, CURT.w / 2 + .04, CURT.rod - .14, CURT.x + s * CURT.w / 4, (CURT.rod + .14) / 2, CURT.z + s * .005, cm); p.userData.noShadow = true; }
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
const CTR = { z: -1.3, top: 1.22, x0: CI - 1.3, x1: CI + 1.0 }, CASH = V(CI - .1, 0, -1.85);
const QTALL = V(CI - .05, 0, -.6), QSHORT = V(CI + .7, 0, -.35);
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
  const glass = plane(g, cw, .9, cx, CTR.top + .5, CTR.z - .02, new THREE.MeshBasicMaterial({ color: '#cfeaff', transparent: true, opacity: .14, depthWrite: false, side: THREE.DoubleSide })); glass.userData.noShadow = true;
  box(g, cw, .04, .04, cx, CTR.top + .06, CTR.z - .02, gold);
  box(g, cw + .2, .3, .7, cx, CTR.top + 1.05, CTR.z - .1, red); box(g, cw + .22, .06, .72, cx, CTR.top + .9, CTR.z - .1, gold);
  for (const x of [CTR.x0, CTR.x1]) box(g, .08, 2.6, .6, x, 1.3, CTR.z - .05, red);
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

// ---------------------------------------------------------------- CAMERA (every key pinned to a word)
function cameraPath() {
  const TB = BUNKS.tall, SB = BUNKS.short;
  const keys = [
    // HOOK — "Being short has 3 more secret advantages.": his bunk, he's asleep; on "3" he sits up — BONK
    { t: 0, pos: [TB.x - .85, 1.25, 1.5], look: [TB.x - .85, 1.0, -1.55], fov: 46, creep: .3, drift: .03 },
    { t: W('3') - .3, dur: .3, move: 'glide', pos: [TB.x - .05, 1.3, 1.5], look: [TB.x - .05, 1.1, -1.55], fov: 46, creep: .3 },
    // on "secret": across to her, still asleep, smiling, all that room over her
    { t: W('secret') - .08, dur: .34, move: 'whip', pos: [SB.x - .4, 1.2, 1.5], look: [SB.x - .4, .95, -1.55], fov: 46, creep: .35 },
    // "One: bunk beds.": the whole room, both beds
    { t: W('One') - .1, dur: .34, move: 'whip', pos: [BK - .4, 1.2, 4.3], look: [BK - .4, 1.05, -1.5], fov: 60, creep: .35, drift: .05 },
    // "Tall people wake up... and bonk.": on him
    { t: W('Tall') - .1, dur: .3, move: 'whip', pos: [TB.x - .85, 1.25, 1.5], look: [TB.x - .85, 1.0, -1.55], fov: 46, creep: .4 },
    { t: W('and') - .05, dur: .35, move: 'glide', pos: [TB.x - .05, 1.3, 1.5], look: [TB.x - .05, 1.1, -1.55], fov: 46, creep: .3 },
    // "Short people? Not even a scratch.": on her
    { t: W('Short', 2) - .1, dur: .3, move: 'whip', pos: [SB.x - .4, 1.2, 1.5], look: [SB.x - .4, .95, -1.55], fov: 46, creep: .35, drift: .03 },
    // "Two: hide and seek.": the living room, the seeker counting
    { t: W('Two') - .1, dur: .34, move: 'whip', pos: [RM - .1, 1.45, 3.1], look: [RM - .1, 1.05, -1.6], fov: 56, creep: .35, drift: .05 },
    // "Tall people hide behind the curtain...": the curtain
    { t: W('Tall', 2) - .1, dur: .3, move: 'whip', pos: [CURT.x + .2, 1.3, .7], look: [CURT.x, 1.15, -2.2], fov: 52, creep: .35 },
    // "...but their head sticks out.": in on his head and shoulders over the rod
    { t: W('but') - .1, dur: .4, move: 'glide', pos: [CURT.x + .15, 1.65, .1], look: [CURT.x, 1.6, -2.3], fov: 46, creep: .35 },
    // "Short people fit in the laundry basket.": on the basket, the lid lifts, her eyes
    { t: W('Short', 3) - .1, dur: .3, move: 'whip', pos: [BASKET.x - .1, 1.0, -.2], look: [BASKET.x, .55, -1.55], fov: 46, creep: .35 },
    // "Times found: zero.": wide, the seeker searching everywhere but the basket
    { t: W('Times') - .1, dur: .3, move: 'whip', pos: [RM + .3, 1.45, 2.4], look: [RM + .3, .95, -1.6], fov: 54, creep: .35, drift: .03 },
    // "Three: kids' prices.": the box office, the two of them in the queue
    { t: W('Three') - .1, dur: .34, move: 'whip', pos: [CI + .55, 1.45, 2.6], look: [CI + .2, 1.15, -1.3], fov: 54, creep: .35, drift: .04 },
    // "Tall people pay full price.": the cashier's view through the glass: his whole face over the counter
    { t: W('Tall', 3) - .1, dur: .3, move: 'whip', pos: [CI - .05, 1.55, -2.2], look: [CI - .05, 1.5, 0], fov: 76, creep: .3 },
    // "Short people?": the same view, he steps aside: over the counter only the top of her bun
    { t: W('Short', 4) - .1, dur: .3, move: 'glide', pos: [CI + .45, 1.5, -2.05], look: [CI + .55, 1.35, 0], fov: 48, creep: .3 },
    // "One kid's ticket, please.": out front, low: she holds up her ticket, grinning
    { t: W('One', 2) - .1, dur: .3, move: 'whip', pos: [CI + .7, 1.0, 1.3], look: [CI + .55, .95, -1.0], fov: 50, creep: .35 },
    // "Send this to your shortest friend.": both of them, she waves the ticket, he sulks
    { t: W('Send') - .1, dur: .4, move: 'glide', pos: [CI - .03, 1.35, 3.3], look: [CI - .03, 1.1, -1.0], fov: 52, creep: .4, drift: .04 },
  ];
  const cp = new CamPath(keys, { fps: FPS });
  cp.kick(W('3') + .14, .6); cp.kick(W('bonk') + .02, .8); cp.kick(W('head') + .02, .35); cp.kick(W('zero') + .02, .35); cp.kick(W('please') + .02, .4);
  return cp;
}

// ---------------------------------------------------------------- SETUP
export async function setup(ctx) {
  C = ctx; W = wordTimes(ctx.words);
  DUR = Math.ceil((ctx.words[ctx.words.length - 1].end + 1.7) * FPS) / FPS;
  const { scene } = ctx;
  scene.background = new THREE.Color('#2a3048');
  buildRoom(scene); buildBunk(scene); buildCin(scene);
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, scene);
  dyn.sparkle = new Smoke(scene, { color: '#ffe680', maxPoints: 200, H: ctx.H, additive: true });
  dyn.zzz = new Smoke(scene, { color: '#f4f6ee', maxPoints: 160, H: ctx.H });
  // the top bunks sit just over his head when he sits up (so he bonks) — the same furniture over her, with room to spare
  const sitY = MAT_TOP + .02 - hipH('tall'); dyn.upY = sitY + (1000 - 70) * cast.tall.px - .015;
  for (const b of [dyn.bunkT, dyn.bunkS]) b.up.position.y = dyn.upY;
  dyn.cam = cameraPath();
}

// ---------------------------------------------------------------- PER FRAME
const GRADE = { room: [1.02, 1.0, .98], bunk: [1.03, 1.0, .97], cin: [1.02, .99, 1.0] };
const SHADE = { room: '#dce4e6', bunk: '#e8dcd8', cin: '#e6d8e4' };
const KEYPOS = { room: V(RM + 1.4, 2.9, 2.6), bunk: V(BK + .2, 3.2, 2.8), cin: V(CI + 1.2, 3.6, 2.6) };

export function frame(t, ctx) {
  const { cam } = ctx;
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
    c.draw({ shade: shadeC, lit: -1, ...p }); c.castFrom(keyPos);
    if (roll) { c.mesh.rotation.y = 0; c.mesh.rotation.z = roll; }
    if (noCast || roll) { c.shadow.visible = false; c.caster.visible = false; }
    return c;
  };
  // in bed: lying (up = 0, the card turned 90° in its own plane, head on the pillow) or sitting up (up = 1), turning
  // about the hip; lying, the hip rides a little higher so the head rests on the pillow
  const inBed = (name, hx, up, p, wobble = 0) => {
    const roll = Math.PI / 2 * (1 - up) + wobble, hy = MAT_TOP + lerp(.2, .02, up), h = hipH(name);
    return put(name, hx + h * Math.sin(roll), CARD_Z, p, { y: hy - h * Math.cos(roll), roll: roll || 1e-6, flat: true });
  };
  let focus = null;
  const look = { sat: 1.15, lift: [.06, .05, .09], bloom: .4, vignette: .26, tint: GRADE[where] };

  // ================= BUNK: bunk beds (and the hook) =================
  if (where === 'bunk') {
    const TB = dyn.bunkT, SB = dyn.bunkS;
    // him: two bonks — the hook on "3" (he lies back down, rubbing his head), and on "wake up... and bonk"
    const b1 = W('3') + .12, b2 = W('bonk');
    const sitFor = (tb, t0, t1) => ramp(t, tb - .3, tb) * (1 - ramp(t, t1, t1 + .35));
    const up = t < W('One') ? sitFor(b1, 0, W('advantages') + .45) : ramp(t, W('and') + .05, b2);
    const tb = t >= b2 ? b2 : b1, sinceHit = t - tb, hit = sinceHit >= 0 && up > .9;
    const wob = hit ? -.07 * Math.exp(-sinceHit * 6) * Math.sin(sinceHit * 40) : 0;
    const awake = t >= W('wake') || (t >= b1 - .35 && t < W('One'));
    const T = inBed('tall', TB.x - TB.w / 2 + 1.32, up, { expr: hit ? 'worried' : awake ? 'neutral' : 'smile', look: 0, gazeY: hit ? -.6 : 0,
      blink: awake ? bl(11, b1, b2) : 1, armL: up < .5 ? [4, 0] : [14, 10], armR: hit && sinceHit > .25 ? [165 + Math.sin(t * 14) * 8, 120] : up < .5 ? [4, 0] : [14, 10], brow: hit ? .7 : 0 }, wob);
    dyn.headT = up > .9 ? T.toWorld(0, 70) : null; dyn.hitT = hit ? tb : null;
    TB.up.position.y = dyn.upY + (hit ? .025 * Math.exp(-sinceHit * 8) * Math.abs(Math.sin(sinceHit * 30)) : 0);
    setDuvet(TB, lerp(.42, .24, up));
    if (!awake) dyn.zzz.wisps.push({ n: 5, size: .06, alpha: .9, speed: .35, seed: 3, path: (u) => [TB.x - TB.w / 2 + .45 + u * .25, MAT_TOP + .55 + u * .5, BUNK_Z + .3] });
    // her: asleep (smiling) until "Short people?", sits up, stretches both arms high (nowhere near the top bunk), grins
    const sup = ramp(t, W('Short', 2) - .05, W('Short', 2) + .3), str = ramp(t, W('Not') - .1, W('Not') + .3);
    inBed('short', SB.x - SB.w / 2 + .85, sup, { expr: sup < .5 ? 'smile' : t >= W('scratch') ? 'grin' : 'smug', look: .1, blink: sup < .5 ? 1 : bl(12, W('scratch')),
      armL: [lerp(14, 135, str), lerp(10, 30, str)], armR: [lerp(14, 135, str), lerp(10, 30, str)] });
    setDuvet(SB, lerp(.36, .2, sup));
    if (sup < .5) dyn.zzz.wisps.push({ n: 5, size: .05, alpha: .9, speed: .35, seed: 4, path: (u) => [SB.x - SB.w / 2 + .4 + u * .2, MAT_TOP + .45 + u * .5, BUNK_Z + .3] });
    if (t >= W('scratch') - .05) dyn.sparkle.wisps.push({ n: 12, size: .04, alpha: .8, speed: .5, seed: 7, path: (u, tt, i) => { const a = i * 2.4 + tt * 2; return [SB.x - SB.w / 2 + .85 + Math.cos(a) * (.45 + u * .1), MAT_TOP + .3 + ((i * .37 + u) % 1) * .9, BUNK_Z + Math.sin(a) * .2 + .3]; } });
    focus = cam.position.x < BK - .5 ? V(TB.x - .5, 1.2, BUNK_Z) : cam.position.x > BK + .5 ? V(SB.x - .5, .9, BUNK_Z) : null;
  }

  // ================= ROOM: hide and seek =================
  if (where === 'room') {
    // the seeker: counts with his hands on his eyes (until "Tall"), turns and finds the head over the curtain ("but
    // their head sticks out": he points at it, grinning), then searches the room and shrugs on "zero"
    const tT = W('Tall', 2), tBut = W('but'), tS = W('Short', 3), tTimes = W('Times');
    let sx = RM - .1, sz = -.55, sp;
    if (t < tT - .1) sp = { expr: 'focused', look: 0, blink: 1, armL: [125, 140], armR: [125, 140] };
    else if (t < tS - .1) { const pt = t >= tBut - .05; sp = { expr: pt ? 'grin' : 'focused', look: -.7, gazeX: -.8, gazeY: .5, blink: bl(7), armL: pt ? [150, 20] : [20, 10], armR: [20, 10] }; }
    else { const wk = lin(t, tS, tTimes + 1.0), shrug = t >= W('zero') - .1; sx = RM + lerp(-.45, .2, wk); sz = -.5;
      const s2 = Math.sin(t * 5); sp = { expr: shrug ? 'worried' : 'focused', look: shrug ? 0 : s2 * .6, gazeX: shrug ? 0 : s2 * .8, blink: bl(8, W('zero')), armL: shrug ? [70, -90] : [20, 10], armR: shrug ? [70, -90] : [20, 10], bob: shrug ? 0 : Math.abs(Math.sin(t * 9)) * 8, brow: shrug ? .6 : 0 }; }
    put('seek', sx, sz, sp);
    // him: behind the curtain, head and shoulders over the rod (shoes under it); he looks around, sure he's hidden,
    // until he's spotted ("out": surprised)
    const peek = Math.sin(t * 2.2);
    put('tall', HIDER.x, HIDER.z, { expr: t >= W('out') - .05 ? 'surprised' : 'smug', look: peek * .4, gazeX: peek * .6, blink: bl(9, W('out')), armL: [14, 10], armR: [14, 10] }, { flat: true });
    // her: inside the basket; the lid lifts a crack on "fit" (her eyes), shuts, and lifts again on "zero" (a grin)
    const lidUp = Math.max(ramp(t, W('fit') - .05, W('fit') + .25) * (1 - ramp(t, W('basket') + .35, W('basket') + .6)), ramp(t, W('zero') - .05, W('zero') + .25));
    dyn.lid.position.y = BH + .02 + lidUp * .2; dyn.lid.rotation.z = lidUp * .12;
    put('short', BASKET.x, BASKET.z, { expr: t >= W('zero') - .1 ? 'grin' : 'smug', look: .2, gazeX: .6, blink: bl(10, W('zero')), armL: [14, 10], armR: [14, 10] }, { y: lerp(-.95, -.6, lidUp), flat: true });
    if (t >= W('zero')) dyn.sparkle.wisps.push({ n: 12, size: .04, alpha: .8, speed: .5, seed: 6, path: (u, tt, i) => { const a = i * 2.4 + tt * 2; return [BASKET.x + Math.cos(a) * (.4 + u * .1), .4 + ((i * .37 + u) % 1) * .6, BASKET.z + Math.sin(a) * .2]; } });
    focus = cam.position.y > 1.55 && cam.position.z < .5 ? V(HIDER.x, 1.6, HIDER.z) : cam.position.x > RM + .7 && cam.position.z < .5 ? V(BASKET.x, .6, BASKET.z) : null;
  }

  // ================= CINEMA: kids' prices =================
  if (where === 'cin') {
    const tTall = W('Tall', 3), tShort = W('Short', 4), tKid = W('One', 2), tSend = W('Send');
    const pays = t >= W('pay') - .1 && t < tShort - .1, moved = t >= tShort - .15;
    // the cashier: inside the booth, behind the glass
    if (cam.position.z > CASH.z + .45) put('cashier', CASH.x + (moved ? .45 : 0), CASH.z, { expr: t >= tKid - .1 ? 'smile' : 'neutral', look: .1, blink: bl(20), armR: pays ? [70, 40] : t >= tKid && t < tKid + 1.0 ? [80, 30] : [20, 10], armL: [20, 10],
      propR: pays ? 'card' : t >= tKid && t < tKid + .8 ? 'card' : undefined, paint: pays ? '#f4e8c8' : '#ffd23a' }, { flat: true });
    // him: at the counter, paying full price (a banknote), sad; then steps aside and watches her, outraged
    const tx = moved ? QTALL.x - .55 : QTALL.x;
    put('tall', tx, QTALL.z, { expr: t >= tKid ? 'surprised' : pays ? 'worried' : 'neutral', look: moved ? .5 : 0, gazeX: moved ? .7 : 0, gazeY: moved ? -.5 : 0, blink: bl(21, tKid),
      armR: pays ? [90, 40] : t >= tSend ? [60, 110] : [14, 10], armL: t >= tSend ? [60, 110] : [14, 10], propR: pays ? 'card' : undefined, paint: '#7ac85a', sweat: pays ? 1 : 0, brow: t >= tSend ? .6 : 0 });
    // her: in the queue, then at the counter (only her bun shows over it), then out front with her ticket, grinning
    const atCtr = t >= tShort - .15 && t < tKid + .5, out = t >= tKid + .5;
    const sx = atCtr ? CI + .55 : out ? CI + .55 : QSHORT.x, sz = atCtr ? -.95 : out ? -.3 : QSHORT.z;
    const wave = t >= tSend - .05;
    put('short', sx, sz, { expr: out ? 'grin' : atCtr ? 'smug' : 'smile', look: 0, gazeY: atCtr ? .6 : 0, blink: bl(22, tKid),
      armR: out ? (wave ? [150 + Math.sin(t * 12) * 18, 20] : [150, 20]) : atCtr ? [150, 20] : [14, 10], armL: [14, 10], propR: out || (atCtr && t >= tKid) ? 'card' : undefined, paint: '#ffd23a', bob: out ? Math.abs(Math.sin(t * 8)) * 8 : 0 });
    if (out) dyn.sparkle.wisps.push({ n: 14, size: .04, alpha: .8, speed: .5, seed: 8, path: (u, tt, i) => { const a = i * 2.4 + tt * 2; return [sx + Math.cos(a) * (.45 + u * .1), .4 + ((i * .37 + u) % 1) * 1.0, sz + Math.sin(a) * .2]; } });
    focus = cam.position.z < -1.5 ? V(cam.position.x + .05, 1.4, -.9) : cam.position.z < 1.6 ? V(CI + .55, .9, -.3) : null;
  }

  for (const k of ['sparkle', 'zzz']) dyn[k].update(t);
  if (focus) Object.assign(look, { focus: cam.position.distanceTo(focus), coc: 2.6, range: 2.5 });
  look.blur = cp.moving > .2 ? 6 : 0;
  dyn.where = where;
  return look;
}

// ---------------------------------------------------------------- 2D overlay: graphics only (the bonk)
// Only the caption at the bottom is text on screen (the user, Dec 2026). On each bonk: a yellow burst where his head
// meets the top bunk, little stars circling his head, a red bump.
export function overlay(g, t, ctx) {
  if (dyn.where !== 'bunk' || !dyn.headT || dyn.hitT === null) return;
  const { W: Wd, H: Ht } = ctx, sc = Wd / 1080;
  const v = dyn.headT.clone().project(C.cam); if (v.z > 1) return;
  const x = (v.x + 1) / 2 * Wd, y = (1 - v.y) / 2 * Ht, d = t - dyn.hitT;
  if (d < .35) {
    const k = d / .35, r = (60 + 120 * k) * sc;
    g.save(); g.globalAlpha = 1 - k; g.fillStyle = '#ffe24a'; g.strokeStyle = '#2a1a2c'; g.lineWidth = 6 * sc; g.beginPath();
    for (let i = 0; i < 20; i++) { const a = i / 20 * 6.283, rr = i % 2 ? r * .5 : r; g.lineTo(x + Math.cos(a) * rr, y - 10 * sc + Math.sin(a) * rr * .5); }
    g.closePath(); g.fill(); g.stroke(); g.restore();
  }
  const bk = Math.min(1, d / .25), br = 26 * sc * bk;
  if (br > 0) { g.save(); g.fillStyle = '#ff7a8a'; g.strokeStyle = '#2a1a2c'; g.lineWidth = 5 * sc; g.beginPath(); g.ellipse(x + 10 * sc, y + 8 * sc, br * 1.1, br, 0, Math.PI, 0); g.closePath(); g.fill(); g.stroke(); g.restore(); }
  for (let i = 0; i < 4; i++) { const a = d * 5 + i * 1.571, sx = x + Math.cos(a) * 95 * sc, sy = y + 10 * sc + Math.sin(a) * 26 * sc, r = 20 * sc;
    g.save(); g.fillStyle = '#ffd23a'; g.strokeStyle = '#2a1a2c'; g.lineWidth = 4 * sc; g.beginPath();
    for (let k = 0; k < 10; k++) { const b = k / 10 * 6.283 - 1.57, rr = k % 2 ? r * .45 : r; g.lineTo(sx + Math.cos(b) * rr, sy + Math.sin(b) * rr); } g.closePath(); g.fill(); g.stroke(); g.restore(); }
}
