// I'm your phone (English) — a remake, beat for beat, of a Turkish Short ("Ben senin telefonunum") in the egg-head style.
// The narration is the user-approved English translation, with two facts corrected (Telegram 6 months, iPhone lockout
// 5th / 9th / 10th try). Sets: bedroom 0, living room 100, a dark void 200 where the phone screens float (2D overlay).
// Every cue is pinned to a word of voice/words.json: W('word', n).
import * as THREE from 'three';
import { stoneTex, woodTex, painted, flat, rng, D, shade } from '/engine/src/paint.js';
import { Toon, blinkAt } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { Smoke, glow, beam } from '/engine/src/fx.js';

export const NAME = 'phone-en';
export const FPS = 30;
export let DUR = 137;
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
const floor = (g, w2, d2, x, z, mat, y = 0) => { const m = plane(g, w2, d2, x, y, z, mat); m.rotation.x = -Math.PI / 2; m.userData.noShadow = true; return m; };
const lamp = (g, geo, x, y, z, col) => { const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: col })); m.position.set(x, y, z); m.layers.set(1); m.userData.noShadow = true; g.add(m); return m; };
const backdrop = (g, w2, h2, x, y, z, tex, gain = 1) => { const m = plane(g, w2, h2, x, y, z, new THREE.MeshBasicMaterial({ map: tex, color: HDR(gain, gain, gain), fog: false })); m.userData.noShadow = true; return m; };
function spot(L, col, k, pos, tgt, ang = .6, size = 2048) {
  const s = new THREE.SpotLight(col, k / 10, 0, ang, .6, 0); s.position.set(...pos); s.target.position.set(...tgt);
  s.castShadow = true; s.shadow.mapSize.set(size, size); s.shadow.bias = -.0004; s.shadow.normalBias = .02; s.shadow.radius = 3; L.add(s); L.add(s.target); return s;
}
const rigOf = (scene, name) => { const L = new THREE.Group(); scene.add(L); (dyn.rigs ||= {})[name] = L; return L; };
function wallTex2(base, seed = 2) { const [c, g] = cvs(512, 512), R = rng(seed); g.fillStyle = base; g.fillRect(0, 0, 512, 512); g.globalAlpha = .015; for (let i = 0; i < 200; i++) { g.fillStyle = R() < .5 ? '#fff' : '#000'; g.fillRect(R() * 512, R() * 512, 30, 30); } g.globalAlpha = 1; return ctex(c, [4, 2]); }
function windowView(top, bot) { const [c, g] = cvs(256, 256); const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, D(top)); gr.addColorStop(1, D(bot)); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); g.fillStyle = D('#7ab85a'); g.beginPath(); g.ellipse(80, 260, 140, 60, 0, 0, 6.29); g.fill(); g.beginPath(); g.ellipse(220, 270, 120, 70, 0, 0, 6.29); g.fill(); return ctex(c); }
function sofa(g, x, z, col, w = 1.6) { const m = flat(col); box(g, w, .42, .8, x, .21, z, m); box(g, w, .5, .2, x, .62, z - .3, m); for (const s of [-1, 1]) box(g, .18, .58, .8, x + s * (w / 2 - .09), .29, z, m); box(g, w - .36, .12, .6, x, .48, z + .06, flat(shade(col, 1.12))); }
function eggFace(g, x, y, r, expr = 'smile', { alpha = 1, blank = false } = {}) {
  g.save(); g.translate(x, y); g.globalAlpha = alpha;
  g.fillStyle = '#ffffff'; g.strokeStyle = '#2a1a2c'; g.lineWidth = r * .07; g.lineCap = 'round'; g.lineJoin = 'round';
  g.beginPath(); g.ellipse(0, 0, r, r * .94, 0, 0, 6.29); g.fill(); g.stroke();
  if (!blank) {
    g.fillStyle = '#2a1a2c'; const ey = -r * .05, ex = r * .3;
    if (expr === 'laugh') for (const s of [-1, 1]) { g.beginPath(); g.arc(s * ex, ey + r * .06, r * .11, Math.PI, 0); g.stroke(); }
    else for (const s of [-1, 1]) { g.beginPath(); g.ellipse(s * ex, ey, r * .07, r * .1, 0, 0, 6.29); g.fill(); }
    if (expr === 'serious') for (const s of [-1, 1]) { g.beginPath(); g.moveTo(s * ex * 1.5, ey - r * .26); g.lineTo(s * ex * .45, ey - r * .17); g.stroke(); }
    if (expr === 'sad') for (const s of [-1, 1]) { g.beginPath(); g.moveTo(s * ex * 1.5, ey - r * .17); g.lineTo(s * ex * .45, ey - r * .27); g.stroke(); }
    const my = r * .38; g.beginPath();
    if (expr === 'laugh' || expr === 'grin') { g.moveTo(-r * .3, my - r * .1); g.quadraticCurveTo(0, my + r * .34, r * .3, my - r * .1); g.closePath(); g.fillStyle = '#8a2a3a'; g.fill(); g.stroke(); }
    else if (expr === 'smile') { g.moveTo(-r * .22, my - r * .05); g.quadraticCurveTo(0, my + r * .14, r * .22, my - r * .05); g.stroke(); }
    else if (expr === 'sad') { g.moveTo(-r * .18, my + r * .06); g.quadraticCurveTo(0, my - r * .08, r * .18, my + r * .06); g.stroke(); }
    else { g.moveTo(-r * .16, my); g.lineTo(r * .16, my); g.stroke(); }
  }
  g.restore();
}


// ---------------------------------------------------------------- sets: bedroom 0, living room 100, the dark void 200
const BR = 0, LV = 100, VD = 200;
const SETX = { bed: BR, liv: LV, void: VD };
const NS = V(BR + 1.25, .55, -1.3);                    // the nightstand top (the phone stands on it)
const SIDE = V(LV + .75, .62, -1.2);                  // the living-room side table
const BED = { x: BR - .1, z: -1.05, w: 1.7, d: 2.0, top: .55 };

function screenDraw(mode, t) {                         // the 3D phone's screen texture (360 x 720)
  const g = dyn.scrG, W2 = 360, H2 = 720;
  if (mode === 'off') { g.fillStyle = '#05060a'; g.fillRect(0, 0, W2, H2); dyn.scrTex.needsUpdate = true; return; }
  const gr = g.createLinearGradient(0, 0, 0, H2); gr.addColorStop(0, mode === 'alarm' ? '#f0a050' : '#4a5ad0'); gr.addColorStop(1, mode === 'alarm' ? '#f06a8a' : '#f09ab0');
  g.fillStyle = gr; g.fillRect(0, 0, W2, H2);
  g.fillStyle = '#ffffff'; g.textAlign = 'center'; g.textBaseline = 'middle';
  if (mode === 'lock' || mode === 'portrait') {
    if (mode === 'portrait') { g.fillStyle = '#e8d0a8'; g.fillRect(0, 0, W2, H2); eggFace(g, W2 / 2, 430, 120, 'smile'); g.fillStyle = '#f4f1ea'; g.beginPath(); g.ellipse(W2 / 2, 760, 170, 210, 0, 0, 6.29); g.fill(); g.fillStyle = '#f08a1e'; g.beginPath(); g.moveTo(W2 / 2 - 22, 560); g.lineTo(W2 / 2 + 22, 560); g.lineTo(W2 / 2, 700); g.fill(); g.fillStyle = '#ffffff'; }
    g.font = '600 96px "Poppins", sans-serif'; g.shadowColor = 'rgba(0,0,0,.5)'; g.shadowBlur = 12; g.fillText(mode === 'portrait' ? '21:40' : '02:47', W2 / 2, 140); g.shadowBlur = 0;
    g.font = '500 26px "Poppins", sans-serif'; g.fillText(mode === 'portrait' ? '' : 'Tuesday, November 3', W2 / 2, 210);
    if (mode === 'portrait') { g.fillStyle = '#5ad05a'; g.fillRect(W2 / 2 - 28, 40, 56, 22); g.strokeStyle = '#ffffff'; g.lineWidth = 3; g.strokeRect(W2 / 2 - 30, 38, 60, 26); }
  } else if (mode === 'alarm') {
    g.font = '600 104px "Poppins", sans-serif'; g.fillText('07:00', W2 / 2, 170); g.font = '600 30px "Poppins", sans-serif'; g.fillText('Alarm', W2 / 2, 250);
    for (const [x, s, c] of [[95, 'Snooze', '#f0a040'], [265, 'Stop', '#ffffff']]) { g.fillStyle = 'rgba(255,255,255,.18)'; g.beginPath(); g.roundRect(x - 75, 560, 150, 70, 35); g.fill(); g.fillStyle = c; g.font = '600 28px "Poppins", sans-serif'; g.fillText(s, x, 596); }
  } else if (mode === 'face') {                     // the phone, awake: two soft eyes
    g.fillStyle = '#0a0c18'; g.fillRect(0, 0, W2, H2); const bl = (t * .7) % 4 < .12 ? .15 : 1;
    for (const s of [-1, 1]) { const q = g.createRadialGradient(W2 / 2 + s * 70, 330, 0, W2 / 2 + s * 70, 330, 60); q.addColorStop(0, '#e8f4ff'); q.addColorStop(.5, '#9ac8ff'); q.addColorStop(1, 'rgba(90,150,255,0)'); g.fillStyle = q;
      g.beginPath(); g.ellipse(W2 / 2 + s * 70, 330, 40, 52 * bl, 0, 0, 6.29); g.fill(); }
  }
  dyn.scrTex.needsUpdate = true;
}
function makePhone(scene) {
  const g = new THREE.Group(); scene.add(g);
  box(g, .2, .4, .022, 0, .2, 0, flat('#1c1c24'));
  const [c, cg] = cvs(360, 720); dyn.scrG = cg; dyn.scrTex = ctex(c);
  const scr = plane(g, .18, .37, 0, .2, .0115, new THREE.MeshBasicMaterial({ map: dyn.scrTex, color: HDR(1.25, 1.25, 1.25), toneMapped: false })); scr.userData.noShadow = true;
  g.scale.setScalar(.62); dyn.phone3 = g; dyn.scrMode = '';
  dyn.scrGlow = new THREE.PointLight('#8ab0ff', 0, 2.2, 1.6); dyn.scrGlow.position.set(0, .25, .25); g.add(dyn.scrGlow);
}
function buildBed(scene) {
  const X = BR, g = new THREE.Group(); scene.add(g);
  floor(g, 9, 9, X, 1.5, painted(woodTex({ base: '#a88a6a', rep: [5, 5] })));
  const wall = painted(wallTex2('#d8c8e8', 6));
  plane(g, 9, 3, X, 1.5, -2.2, wall); plane(g, 9, 3, X - 3, 1.5, 2, wall, Math.PI / 2); plane(g, 9, 3, X + 3, 1.5, 2, wall, -Math.PI / 2);
  // the bed: frame, mattress, duvet, pillows, headboard
  box(g, BED.w + .1, .3, BED.d + .1, BED.x, .15, BED.z, flat('#7a5a3a'));
  box(g, BED.w, .18, BED.d, BED.x, .39, BED.z, flat('#f4f0ea'));
  box(g, BED.w + .04, .08, BED.d * .68, BED.x, .5, BED.z + BED.d * .16, flat('#e8846a'));
  for (const s of [-1, 1]) ball(g, .26, BED.x + s * .42, .55, BED.z - BED.d / 2 + .25, flat('#ffffff'), [1.2, .4, .7]);
  box(g, BED.w + .1, 1.1, .08, BED.x, .55, BED.z - BED.d / 2 - .04, flat('#7a5a3a'));
  // the nightstand and its lamp
  box(g, .55, .55, .45, NS.x, .275, NS.z, flat('#8a6a4a')); box(g, .5, .02, .02, NS.x, .4, NS.z + .226, flat('#c8a878'));
  cyl(g, .1, .12, .04, NS.x - .14, NS.y + .02, NS.z - .08, flat('#e8e0d0'), [0, 0, 0], 16); cyl(g, .015, .015, .3, NS.x - .14, NS.y + .17, NS.z - .08, flat('#e8e0d0'), [0, 0, 0], 8);
  cyl(g, .08, .14, .16, NS.x - .14, NS.y + .38, NS.z - .08, flat('#f4e8c8'), [0, 0, 0], 16);
  // the window (night / morning)
  box(g, 1.2, 1.3, .06, X - 1.3, 1.7, -2.17, flat('#f4f0e6'));
  dyn.bwDay = windowView('#9ac8f0', '#fbe8c8'); dyn.bwNight = nightView();
  dyn.bwMat = new THREE.MeshBasicMaterial({ map: dyn.bwNight }); plane(g, 1.06, 1.16, X - 1.3, 1.7, -2.13, dyn.bwMat);
  box(g, .04, 1.16, .03, X - 1.3, 1.7, -2.11, flat('#f4f0e6'));
  box(g, .5, .62, .03, X + 1.6, 1.6, -2.18, flat('#5a4a3a')); box(g, .42, .54, .03, X + 1.6, 1.6, -2.16, flat('#d8c8a8'));
  const L = rigOf(scene, 'bed');
  dyn.bHemi = new THREE.HemisphereLight('#a8b8f0', '#5a4a6a', .9); L.add(dyn.bHemi);
  { const p = new THREE.PointLight('#ffb060', 3.2, 4.5, 1.3); p.position.set(NS.x - .14, NS.y + .45, NS.z + .1); L.add(p); dyn.bLamp = p; }
  dyn.bKey = spot(L, '#b8c8ff', 10, [X - 1.8, 3.4, 2.4], [X, .5, -1], .8);
  dyn.bSun = spot(L, '#ffd8a0', 0, [X - 1.3, 2.6, -1.5], [X + .5, 0, .5], .9);
  sets.bed = { g }; shadows(g);
}
function buildLiv(scene) {
  const X = LV, g = new THREE.Group(); scene.add(g);
  floor(g, 9, 9, X, 1.5, painted(woodTex({ base: '#8a6a4a', rep: [5, 5] })));
  const wall = painted(wallTex2('#b8b0a0', 8));
  plane(g, 9, 3, X, 1.5, -2.4, wall); plane(g, 9, 3, X - 3, 1.5, 2, wall, Math.PI / 2); plane(g, 9, 3, X + 3, 1.5, 2, wall, -Math.PI / 2);
  sofa(g, X - .2, -1.75, '#6a5a7a', 2.6);
  box(g, .5, .62, .5, SIDE.x, .31, SIDE.z, flat('#6a4a3a'));
  cyl(g, .1, .12, .04, SIDE.x + .14, SIDE.y + .02, SIDE.z - .1, flat('#e8e0d0'), [0, 0, 0], 16); cyl(g, .015, .015, .34, SIDE.x + .14, SIDE.y + .19, SIDE.z - .1, flat('#e8e0d0'), [0, 0, 0], 8);
  cyl(g, .08, .15, .18, SIDE.x + .14, SIDE.y + .43, SIDE.z - .1, flat('#f4e0b8'), [0, 0, 0], 16);
  { const pts = [V(SIDE.x, SIDE.y + .02, SIDE.z + .02), V(SIDE.x + .1, SIDE.y, SIDE.z + .2), V(SIDE.x + .26, .3, SIDE.z + .26), V(SIDE.x + .3, .05, SIDE.z + .1), V(SIDE.x + .5, .02, SIDE.z - .3)];
    g.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 30, .008, 6), flat('#f4f4f4'))); }
  for (const [x, y] of [[-1.2, 1.7], [-.4, 1.85], [.6, 1.75]]) { box(g, .5, .4, .03, X + x, y, -2.38, flat('#4a3a2a')); box(g, .42, .32, .03, X + x, y, -2.36, flat(['#c8b898', '#a8b8c8', '#c8a8a0'][(x + 1.2) * 2 | 0] || '#c8b898')); }
  const L = rigOf(scene, 'liv');
  L.add(new THREE.HemisphereLight('#d8c8f0', '#5a4050', 1.0));
  spot(L, '#ffd8a8', 12, [X + 1.6, 2.8, 1.4], [X, .4, -1.2], .9);
  { const p = new THREE.PointLight('#ffc070', 2.2, 4, 1.4); p.position.set(SIDE.x + .14, 1.2, SIDE.z); L.add(p); }
  sets.liv = { g }; shadows(g);
}
function buildVoid(scene) {
  const X = VD, g = new THREE.Group(); scene.add(g);
  const [c, cg] = cvs(512, 512); const gr = cg.createRadialGradient(256, 256, 0, 256, 256, 256); gr.addColorStop(0, '#8a6ab8'); gr.addColorStop(1, '#3a2a6a'); cg.fillStyle = gr; cg.fillRect(0, 0, 512, 512);
  floor(g, 30, 30, X, -4, new THREE.MeshLambertMaterial({ map: ctex(c) }));
  backdrop(g, 40, 24, X, 10, -12, (() => { const [c2, g2] = cvs(64, 256); const q = g2.createLinearGradient(0, 0, 0, 256); q.addColorStop(0, '#2a2a7a'); q.addColorStop(.6, '#8a5aa8'); q.addColorStop(1, '#f09a8a'); g2.fillStyle = q; g2.fillRect(0, 0, 64, 256); return ctex(c2); })());
  // the glass cube of locked words
  const cube = new THREE.Group(); cube.position.set(X + .6, 1.15, -.4); g.add(cube); { const p = new THREE.PointLight('#a8c8ff', 2.5, 3, 1.5); cube.add(p); }
  const gm = new THREE.MeshBasicMaterial({ color: '#6a88d8', transparent: true, opacity: .16, depthWrite: false }); const cb = box(cube, .9, .9, .9, 0, 0, 0, gm); cb.userData.noShadow = true;
  cube.add(new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(.9, .9, .9)), new THREE.LineBasicMaterial({ color: '#cfe0ff' })));
  dyn.cube = cube;
  const L = rigOf(scene, 'void');
  L.add(new THREE.HemisphereLight('#ffd8e8', '#5a3a8a', 1.4));
  spot(L, '#c8d4ff', 16, [X + .5, 4.5, 2.5], [X, 0, 0], .55);
  sets.void = { g }; shadows(g);
}
function nightView() { const [c, g] = cvs(256, 256); const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, '#0c1438'); gr.addColorStop(1, '#2a3a6a'); g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  const R = rng(9); for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(255,255,230,${.4 + R() * .6})`; g.fillRect(R() * 256, R() * 170, 2, 2); }
  g.fillStyle = '#f4f0d8'; g.beginPath(); g.arc(190, 60, 20, 0, 6.29); g.fill(); g.fillStyle = '#1e2a3a'; g.beginPath(); g.ellipse(80, 260, 140, 60, 0, 0, 6.29); g.fill(); g.beginPath(); g.ellipse(220, 270, 120, 70, 0, 0, 6.29); g.fill(); return ctex(c); }

// ---------------------------------------------------------------- CAST
const BASE = { bodyW: 176, limb: 15, collar: true };
export const LOOK = {
  hero: { ...BASE, cloth: '#f4f1ea', tie: '#f08a1e', height: 1.72 },
  mom: { ...BASE, cloth: '#e8c8c0', tie: '#f08a1e', hairStyle: 'bun', hairColor: '#7a4a2a', height: 1.64 },
  dad: { ...BASE, cloth: '#c8d4e4', tie: '#f08a1e', mustache: '#5a3a2a', height: 1.8 },
  sis: { ...BASE, cloth: '#e4d4f0', tie: '#f08a1e', hairStyle: 'bun', hairColor: '#3a2a20', height: 1.6 },
};

// ---------------------------------------------------------------- the timeline (each scene starts at a word)
function line(i) { return dyn.lineT[i]; }
const SC = {};                                         // scene start times, filled in setup
function scenes() {
  const L = line;
  Object.assign(SC, {
    hook: 0, support: L(2) - .15, morning: L(4) - .12, ring: L(6) - .1, pick: L(7) - .12, code: L(8) - .12, msgs: L(15) - .12,
    family: L(22) - .1, photos: L(24) - .12, note: L(26) - .1, strange: L(30) - .1, hour: L(32) - .12, flash: L(37) - .12, me: L(39) - .15,
    option: L(40) - .12, plug: L(44) - .12, contacts: L(47) - .12, locks: L(49) - .12, end: L(51) - .12,
  });
}
function cameraPath() {
  const k = [
    { t: 0, pos: [NS.x - .15, .95, .3], look: [NS.x, .72, NS.z], fov: 50, creep: .08, drift: .02 },
    { t: SC.support, dur: .3, move: 'whip', pos: [VD, 1.3, 3.2], look: [VD, 1.2, 0], fov: 50, creep: .08, drift: .02 },
    { t: SC.morning, dur: .3, move: 'whip', pos: [BR + .2, 1.45, 3.3], look: [BR + .2, .8, -1], fov: 50, creep: .08, drift: .02 },
    { t: SC.ring, dur: .5, move: 'glide', pos: [NS.x - .1, .95, .35], look: [NS.x, .72, NS.z], fov: 50, creep: .08, drift: .02 },
    { t: SC.pick, dur: .3, move: 'whip', pos: [NS.x - .45, 1.4, 2.9], look: [NS.x - .4, 1.15, -.8], fov: 50, creep: .08, drift: .02 },
    { t: SC.code, dur: .3, move: 'whip', pos: [VD, 1.3, 3.2], look: [VD, 1.2, 0], fov: 50, creep: .08, drift: .02 },
    { t: SC.strange, dur: .3, move: 'whip', pos: [VD + .15, 1.3, 3.8], look: [VD + .15, 1.15, -.2], fov: 50, creep: .08, drift: .02 },
    { t: SC.hour, dur: .4, move: 'glide', pos: [VD, 1.3, 3.2], look: [VD, 1.2, 0], fov: 50, creep: .08, drift: .02 },
    { t: SC.flash, dur: .3, move: 'whip', pos: [BR + .25, 1.2, 1.9], look: [BR + .25, .9, -.9], fov: 50, creep: .08, drift: .02 },
    { t: SC.me, dur: .6, move: 'glide', pos: [NS.x + .1, .8, -.6], look: [NS.x + .1, .7, NS.z], fov: 50, creep: .08, drift: .02 },
    { t: SC.option, dur: .3, move: 'whip', pos: [VD, 1.3, 3.2], look: [VD, 1.2, 0], fov: 50, creep: .08, drift: .02 },
    { t: SC.plug, dur: .3, move: 'whip', pos: [LV + .3, 1.4, 3.5], look: [LV + .35, .9, -1.3], fov: 50, creep: .08, drift: .02 },
    { t: SC.contacts, dur: .3, move: 'whip', pos: [VD, 1.3, 3.2], look: [VD, 1.2, 0], fov: 50, creep: .08, drift: .02 },
    { t: SC.locks, dur: .3, move: 'whip', pos: [VD - .1, 1.45, 3.9], look: [VD - .1, 1.35, 0], fov: 50, creep: .08, drift: .02 },
    { t: SC.end, dur: .3, move: 'whip', pos: [NS.x + .1, .85, -.3], look: [NS.x + .1, .7, NS.z], fov: 50, creep: .04, drift: 0 },
  ];
  const cp = new CamPath(k, { fps: FPS });
  cp.kick(.02, .4); cp.kick(SC.me + .9, .3);
  return cp;
}

// ---------------------------------------------------------------- SETUP
export async function setup(ctx) {
  C = ctx; W = wordTimes(ctx.words);
  DUR = Math.ceil((ctx.words[ctx.words.length - 1].end + 1.8) * FPS) / FPS;
  const lines = [10, 3, 8, 10, 6, 7, 6, 5, 4, 1, 3, 1, 10, 5, 10, 6, 4, 3, 5, 5, 8, 6, 12, 3, 8, 7, 6, 11, 4, 4, 1, 14, 6, 9, 6, 7, 3, 8, 14, 3, 4, 13, 8, 6, 8, 4, 9, 8, 8, 6, 4, 2, 2, 5, 5, 8, 6];   // words per line of voice/script.txt
  dyn.lineT = []; let i = 0; for (const n of lines) { dyn.lineT.push(ctx.words[i].start); i += n; }
  scenes();
  const { scene } = ctx;
  scene.background = new THREE.Color('#3a2a6a');
  buildBed(scene); buildLiv(scene); buildVoid(scene); makePhone(scene);
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, scene);
  dyn.cam = cameraPath();
}

// ---------------------------------------------------------------- PER FRAME
export function frame(t, ctx) {
  const { cam } = ctx;
  const cp = dyn.cam.apply(cam, t);
  const px = cam.position.x;
  let where = 'bed', best = 1e9; for (const [k, x] of Object.entries(SETX)) { const d = Math.abs(px - x); if (d < best) { best = d; where = k; } }
  for (const k of Object.keys(sets)) sets[k].g.visible = k === where;
  for (const [k, L] of Object.entries(dyn.rigs)) L.visible = k === where;
  ctx.scene.fog = null;
  for (const c of Object.values(cast)) { c.hide(); c.mesh.rotation.z = 0; c.caster.visible = false; c.mat.opacity = 1; }
  const bl = (seed, ...sw) => blinkAt(t, seed, sw, FPS);
  const keyPos = V(px - 1.8, 3.4, 2.4);
  const put = (name, x, z, p, { y = 0, scale = 1, alpha = 1 } = {}) => {
    const c = cast[name]; c.show(); c.place(x, y, z, cam, [1, 1, 1], scale); c.mat.opacity = alpha;
    c.draw({ shade: where === 'bed' ? '#c8cce4' : '#d8d0dc', lit: -1, ...p }); c.castFrom(keyPos);
    if (alpha < 1) { c.shadow.visible = false; c.caster.visible = false; }
    return c;
  };
  const look = { sat: 1.12, lift: [.05, .05, .06], bloom: .45, vignette: .26, tint: [1.02, 1.0, .99] };
  dyn.marks = {};
  const P3 = dyn.phone3; P3.visible = false; dyn.scrGlow.intensity = 0;
  const showPhone = (pos, ry, mode, glow = 1.2) => {
    P3.visible = true; P3.position.copy(pos); P3.rotation.set(-.32, ry, 0);
    if (mode !== dyn.scrMode || mode === 'face') { dyn.scrMode = mode; screenDraw(mode, t); }
    dyn.scrGlow.intensity = mode === 'off' ? 0 : glow;
  };
  const morning = t >= SC.morning && t < SC.code;
  if (where === 'bed') {
    dyn.bwMat.map = morning ? dyn.bwDay : dyn.bwNight;
    dyn.bHemi.intensity = morning ? 1.6 : .95; dyn.bHemi.color.set(morning ? '#fff0e0' : '#9aa8f0'); dyn.bKey.intensity = morning ? 2.4 : 1.2; dyn.bLamp.intensity = morning ? 0 : (t >= SC.me ? 1.4 : 2.4); dyn.bSun.intensity = morning ? 3.2 : 0;
    if (morning) look.tint = [1.05, 1.0, .95];
  }

  // ======== BEDROOM ========
  if (where === 'bed') {
    const nsPos = V(NS.x + .1, NS.y, NS.z + .05);
    if (t < SC.support) { showPhone(nsPos, -.25, 'lock', 1.6); dyn.marks.lock = V(NS.x + .1, NS.y + .2, NS.z + .1); }
    else if (t < SC.pick) { const ring = t >= SC.ring || t > W('alarm') ? 1 : 0; const sh = ring ? Math.sin(t * 60) * .012 : 0;
      showPhone(nsPos.clone().add(V(sh, 0, 0)), -.25, 'alarm', 1.4); dyn.marks.ring = ring ? V(NS.x + .1, NS.y + .22, NS.z + .1) : null; }
    else if (t < SC.code) {
      const k = ramp(t, W('picks') - .1, W('picks') + .5);
      const M = put('mom', NS.x - .55, NS.z + .55, { expr: 'worried', look: .3, lookY: .2 * k, gazeX: .5, gazeY: .6 * k, blink: bl(3, W('picks')), armR: [lerp(14, 42, k), lerp(10, -105, k)], armL: [14, 10], propR: k > .5 ? 'phone' : null, screen: '#3a4a8a' });
      if (k <= .5) showPhone(nsPos, -.25, 'alarm', 1.2);
    } else if (t < SC.me) {                           // the flashback: him on the bed, lit by the phone, falling asleep
      const sl = ramp(t, W('asleep') - .2, W('asleep') + .6);
      put('hero', BED.x + .35, BED.z + .2, { expr: sl > .5 ? 'neutral' : 'neutral', look: .25, lookY: .3 * (1 - sl) + .5 * sl, gazeY: .7, blink: sl > .6 ? 1 : bl(5), armR: [38, -105], armL: [16, 20], propR: 'phone', screen: '#cfe4ff', rim: { color: '#9ac0ff', a: .55, w: 14 }, tilt: 8 * sl }, { y: -.28 });
      showPhone(nsPos, -.25, 'off');
    } else {                                          // the phone itself: awake
      showPhone(nsPos, -.25, 'face', 1.8);
    }
  }

  // ======== LIVING ROOM ========
  if (where === 'liv') {
    const plugged = t >= W('plugs') + .2;
    showPhone(V(SIDE.x - .05, SIDE.y, SIDE.z + .05), -.5, plugged ? 'portrait' : 'off', 1.5);
    const k = ramp(t, SC.plug, W('plugs') + .2);
    put('mom', SIDE.x - .5, SIDE.z + .75, { expr: 'worried', look: .4, gazeX: .7, gazeY: .4, blink: bl(7), armR: [lerp(14, 60, k), lerp(10, -40, k)], armL: [14, 10] });
    put('dad', LV - .75, -1.55, { expr: 'worried', look: .4, gazeX: .7, gazeY: .2, blink: bl(8), armL: [14, 10], armR: [14, 10] }, { y: -.25 });
    put('sis', LV + .15, -1.5, { expr: 'worried', look: .5, gazeX: .8, gazeY: .2, blink: bl(9), armL: [20, 20], armR: [20, 20] }, { y: -.27 });
  }

  // ======== VOID ========
  dyn.cube.visible = false;
  if (where === 'void') {
    if (t >= SC.strange && t < SC.hour) {
      dyn.cube.visible = true; dyn.cube.rotation.y = t * .3; dyn.cube.position.y = 1.15 + Math.sin(t * 1.4) * .04;
      const H = put('hero', VD - .3, .3, { expr: 'smile', look: .4, gazeX: .7, gazeY: -.2, blink: bl(10), armL: [14, 10], armR: [14, 10] });
      dyn.marks.cube = dyn.cube.position.clone(); dyn.marks.head = H.toWorld(0, 105);
    }
    if (t >= SC.locks && t < SC.end) {
      const H = put('hero', VD - .1, .1, { expr: t > W('goodbye') - .2 ? 'worried' : 'neutral', look: 0, lookY: -.1, blink: bl(11, W('goodbye')), armL: [14, 10], armR: [14, 10] });
      dyn.marks.hero = H.toWorld(0, 400);
    }
  }
  look.focus = 3; look.coc = 2; look.range = 3;
  if (cp.moving > .15) look.blur = 16;
  dyn.where = where;
  return look;
}

const proj = (p, Wd, Ht) => { if (!p) return null; const v = p.clone().project(C.cam); return v.z > 1 ? null : [(v.x + 1) / 2 * Wd, (1 - v.y) / 2 * Ht]; };
function label(g, s, x, y, size, col, a = 1, rot = 0) {
  if (size <= 0) return;
  g.save(); g.globalAlpha = a; g.translate(x, y); g.rotate(rot); g.font = `800 ${size}px "Poppins", sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.lineJoin = 'round'; g.shadowColor = 'rgba(10,6,20,.6)'; g.shadowBlur = size * .2; g.shadowOffsetY = size * .07; g.strokeStyle = '#140c1c'; g.lineWidth = size * .14; g.strokeText(s, 0, 0); g.shadowColor = 'transparent'; g.fillStyle = col; g.fillText(s, 0, 0); g.restore();
}

// ---------------------------------------------------------------- 2D overlay
const INK = '#e8eeff', DIM = '#8a92b0';
function txt(g, s, x, y, size, col = INK, w = 600, align = 'center', a = 1) { g.save(); g.globalAlpha *= a; g.font = `${w} ${size}px "Poppins", sans-serif`; g.textAlign = align; g.textBaseline = 'middle'; g.fillStyle = col; g.fillText(s, x, y); g.restore(); }
function glowText(g, s, x, y, size, col, a = 1) { if (a <= 0) return; g.save(); g.globalAlpha = a; g.shadowColor = col; g.shadowBlur = size * .5; txt(g, s, x, y, size, '#ffffff', 800); g.restore(); }
function frameP(g, Wd, Ht, sc, k, out = 0) {              // the floating phone; returns the screen rect
  const pw = 600 * sc, ph = 1080 * sc, x0 = (Wd - pw) / 2, y0 = 170 * sc + (1 - k) * Ht * .7 + out * Ht * .8;
  g.save(); g.shadowColor = 'rgba(120,150,255,.35)'; g.shadowBlur = 70 * sc;
  g.fillStyle = '#16161e'; g.beginPath(); g.roundRect(x0, y0, pw, ph, 78 * sc); g.fill(); g.shadowBlur = 0;
  g.strokeStyle = '#4a4e66'; g.lineWidth = 3 * sc; g.stroke(); g.restore();
  const s = { x: x0 + 20 * sc, y: y0 + 20 * sc, w: pw - 40 * sc, h: ph - 40 * sc };
  g.save(); g.beginPath(); g.roundRect(s.x, s.y, s.w, s.h, 60 * sc); g.clip();
  const gr = g.createLinearGradient(0, s.y, 0, s.y + s.h); gr.addColorStop(0, '#4a5ad0'); gr.addColorStop(.55, '#9a6ac8'); gr.addColorStop(1, '#f09ab0'); g.fillStyle = gr; g.fillRect(s.x, s.y, s.w, s.h);
  return s;
}
function card(g, x, y, w2, h2, sc, k = 1) { if (k <= 0) return false; g.save(); const kk = backOut(k); g.translate(x + w2 / 2, y + h2 / 2); g.scale(kk, kk); g.translate(-(x + w2 / 2), -(y + h2 / 2));
  g.fillStyle = 'rgba(255,255,255,.24)'; g.beginPath(); g.roundRect(x, y, w2, h2, 28 * sc); g.fill(); g.strokeStyle = 'rgba(255,255,255,.35)'; g.lineWidth = 2 * sc; g.stroke(); return true; }
function notif(g, s, y, who, msg, sc, k, icon = 'msg') {
  if (!card(g, s.x + 22 * sc, y, s.w - 44 * sc, 112 * sc, sc, k)) return;
  const ix = s.x + 72 * sc, iy = y + 56 * sc; g.fillStyle = icon === 'call' ? '#5ad07a' : '#5a8ae8'; g.beginPath(); g.roundRect(ix - 26 * sc, iy - 26 * sc, 52 * sc, 52 * sc, 12 * sc); g.fill();
  txt(g, who, s.x + 118 * sc, y + 38 * sc, 28 * sc, '#ffffff', 800, 'left'); txt(g, msg, s.x + 118 * sc, y + 78 * sc, 26 * sc, '#d8def4', 500, 'left'); txt(g, 'now', s.x + s.w - 44 * sc, y + 38 * sc, 22 * sc, DIM, 500, 'right'); g.restore();
}
function hourglass(g, x, y, h2, sand, sc, a) {
  g.save(); g.globalAlpha = a; g.strokeStyle = '#cfe0ff'; g.lineWidth = 4 * sc; g.shadowColor = '#8ab0ff'; g.shadowBlur = 20 * sc; const w2 = h2 * .42;
  g.beginPath(); g.moveTo(x - w2, y - h2 / 2); g.lineTo(x + w2, y - h2 / 2); g.lineTo(x + 6 * sc, y); g.lineTo(x + w2, y + h2 / 2); g.lineTo(x - w2, y + h2 / 2); g.lineTo(x - 6 * sc, y); g.closePath(); g.stroke();
  for (const s of [-1, 1]) { g.beginPath(); g.moveTo(x - w2 * 1.15, y + s * h2 / 2); g.lineTo(x + w2 * 1.15, y + s * h2 / 2); g.stroke(); }
  g.shadowBlur = 0; g.fillStyle = '#f4d48a'; const top = (1 - sand) * .9, bot = sand * .9;
  if (top > 0) { const yy = y - h2 / 2 * top; g.beginPath(); g.moveTo(x - w2 * top * .95, yy); g.lineTo(x + w2 * top * .95, yy); g.lineTo(x, y - 3 * sc); g.fill(); }
  if (bot > 0) { const yy = y + h2 / 2 - h2 / 2 * bot; g.beginPath(); g.moveTo(x - w2 * .95, y + h2 / 2 - 2 * sc); g.lineTo(x + w2 * .95, y + h2 / 2 - 2 * sc); g.lineTo(x + w2 * .95 * (1 - bot * .7), yy); g.lineTo(x - w2 * .95 * (1 - bot * .7), yy); g.fill(); }
  if (sand < 1) { g.fillRect(x - 1.5 * sc, y, 3 * sc, h2 / 2 - h2 / 2 * bot); }
  g.restore();
}
function padlock(g, x, y, r, col = '#ffffff', open = 0, a = 1) {
  g.save(); g.globalAlpha = a; g.strokeStyle = col; g.fillStyle = col; g.lineWidth = r * .22; g.shadowColor = col; g.shadowBlur = r * .8;
  g.beginPath(); g.arc(x, y - r * .3 - open * r * .4, r * .5, Math.PI, 0); g.lineTo(x + r * .5, y - open * r * .4); g.moveTo(x - r * .5, y - r * .3 - open * r * .4); g.lineTo(x - r * .5, y); g.stroke();
  g.beginPath(); g.roundRect(x - r * .75, y - r * .05, r * 1.5, r * 1.1, r * .2); g.fill(); g.restore();
}
function photoThumb(g, x, y, s, i) {
  const R = rng(i + 3), cols = ['#3a4a6a', '#4a3a5a', '#2a4a4a', '#4a4a3a', '#3a3a4a'];
  g.fillStyle = cols[i % 5]; g.beginPath(); g.roundRect(x, y, s, s, 10); g.fill();
  const kind = i % 4; g.strokeStyle = 'rgba(220,230,255,.6)'; g.lineWidth = s * .04; g.lineCap = 'round'; g.lineJoin = 'round';
  if (kind === 0) { g.beginPath(); g.moveTo(x + s * .15, y + s * .75); g.lineTo(x + s * .4, y + s * .4); g.lineTo(x + s * .6, y + s * .6); g.lineTo(x + s * .75, y + s * .45); g.lineTo(x + s * .88, y + s * .75); g.stroke(); }
  else if (kind === 1) eggFace(g, x + s / 2, y + s * .45, s * .22, R() < .5 ? 'smile' : 'laugh', { alpha: .8 });
  else if (kind === 2) { g.beginPath(); g.arc(x + s / 2, y + s / 2, s * .2, 0, 6.29); g.stroke(); g.beginPath(); g.moveTo(x + s * .15, y + s * .8); g.lineTo(x + s * .85, y + s * .8); g.stroke(); }
  else { for (const dx of [-.15, .15]) eggFace(g, x + s * (.5 + dx), y + s * .5, s * .14, 'smile', { alpha: .8 }); }
}
export function overlay(g, t, ctx) {
  const { W: Wd, H: Ht } = ctx, sc = Wd / 1080, M = dyn.marks || {};
  const pop = (t0, d = .3) => lin(t, t0, t0 + d);
  const P = p => proj(p, Wd, Ht);
  // the hook: a padlock on the sleeping phone
  if (t < SC.support && M.lock) { const p = P(M.lock); if (p) padlock(g, p[0], p[1] + 40 * sc, 34 * sc * backOut(pop(W('open') - .1)), '#ffffff', 0, .9); }
  // the alarm ringing
  if (M.ring) { const p = P(M.ring); if (p) { g.save(); g.strokeStyle = 'rgba(255,240,200,.8)'; g.lineWidth = 6 * sc; g.lineCap = 'round';
    for (let i = 0; i < 3; i++) { const r = (60 + 40 * i + (t * 120) % 40) * sc; for (const s of [-1, 1]) { g.beginPath(); g.arc(p[0], p[1], r, s > 0 ? -.5 : Math.PI - .5, s > 0 ? .5 : Math.PI + .5); g.stroke(); } } g.restore(); } }

  // ---- phone screens
  const phoneIn = (t0, t1) => t >= t0 && t < t1;
  const enter = t0 => backOut(lin(t, t0, t0 + .35));
  if (phoneIn(SC.support, SC.morning)) {
    const s = frameP(g, Wd, Ht, sc, enter(SC.support)); g.fillStyle = '#f4f5f8'; g.fillRect(s.x, s.y, s.w, s.h);
    txt(g, 'Support', s.x + s.w / 2, s.y + 80 * sc, 34 * sc, '#1e1e24', 800);
    g.fillStyle = '#e4e6ec'; g.fillRect(s.x, s.y + 130 * sc, s.w, 2 * sc);
    txt(g, 'If you forgot', s.x + 40 * sc, s.y + 230 * sc, 46 * sc, '#1e1e24', 800, 'left'); txt(g, 'your passcode', s.x + 40 * sc, s.y + 290 * sc, 46 * sc, '#1e1e24', 800, 'left');
    ['If you enter the wrong passcode', 'too many times, your device', 'will be locked. The only way', 'to use it again is to', 'erase it.'].forEach((l, i) => txt(g, l, s.x + 40 * sc, s.y + (380 + i * 46) * sc, 30 * sc, '#3a3a44', 500, 'left'));
    const hk = pop(W('erase') - .1); g.fillStyle = `rgba(255,214,58,${.55 * hk})`; g.fillRect(s.x + 36 * sc, s.y + (380 + 4 * 46 - 22) * sc, 170 * sc * hk, 44 * sc);
    txt(g, 'erase it.', s.x + 40 * sc, s.y + (380 + 4 * 46) * sc, 30 * sc, '#1e1e24', 800, 'left');
    g.fillStyle = '#e8484a'; g.beginPath(); g.roundRect(s.x + 40 * sc, s.y + 700 * sc, s.w - 80 * sc, 90 * sc, 45 * sc); g.fill(); txt(g, 'Erase Device', s.x + s.w / 2, s.y + 745 * sc, 34 * sc, '#ffffff', 800);
    g.restore();
  }
  if (phoneIn(SC.code, SC.msgs)) {                    // the passcode screen
    const s = frameP(g, Wd, Ht, sc, enter(SC.code));
    const w1 = W('Wrong'), w2 = W('Wrong', 2), sh = (lin(t, w1 - .1, w1 + .4) * (1 - lin(t, w1 + .4, w1 + .5)) + lin(t, w2 - .1, w2 + .4) * (1 - lin(t, w2 + .4, w2 + .5))) > 0 ? Math.sin(t * 70) * 14 * sc : 0;
    const locked = t >= W('tenth') + .2, fails = [W('fifth'), W('ninth'), W('tenth')];
    if (!locked) {
      txt(g, 'Enter Passcode', s.x + s.w / 2, s.y + 200 * sc, 36 * sc, '#ffffff', 600);
      const typing = t < w1 ? lin(t, W('birthday') - .6, W('birthday') + .2) : t < w2 + .5 ? lin(t, W('wedding') - .3, W('anniversary') + .4) : (t * 2.5) % 1;
      const red = (t >= w1 - .1 && t < w1 + .5) || (t >= w2 - .1 && t < w2 + .5);
      for (let i = 0; i < 6; i++) { const x = s.x + s.w / 2 + (i - 2.5) * 46 * sc + sh, y = s.y + 280 * sc; g.strokeStyle = red ? '#ff6a6a' : '#ffffff'; g.lineWidth = 3 * sc; g.beginPath(); g.arc(x, y, 12 * sc, 0, 6.29); g.stroke(); if (i < typing * 6 || red) { g.fillStyle = red ? '#ff6a6a' : '#ffffff'; g.fill(); } }
      const keys = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '', '0', ''], hit = Math.floor(t * 5.3) % 10;
      keys.forEach((k, i) => { if (!k) return; const cx = s.x + s.w / 2 + (i % 3 - 1) * 150 * sc, cy = s.y + (420 + Math.floor(i / 3) * 140) * sc, on = +k === hit && t > W('birthday') - .6;
        g.fillStyle = on ? 'rgba(255,255,255,.55)' : 'rgba(255,255,255,.14)'; g.beginPath(); g.arc(cx, cy, 58 * sc, 0, 6.29); g.fill(); txt(g, k, cx, cy, 52 * sc, '#ffffff', 500); });
      if (t >= W('fifth')) txt(g, t >= W('ninth') ? 'Try again in 1 hour' : 'Try again in 1 minute', s.x + s.w / 2, s.y + 340 * sc, 26 * sc, '#ffb0b0', 600);
    } else {
      padlock(g, s.x + s.w / 2, s.y + 360 * sc, 60 * sc, '#ffffff');
      txt(g, 'Phone Unavailable', s.x + s.w / 2, s.y + 520 * sc, 40 * sc, '#ffffff', 800);
      txt(g, 'no more attempts', s.x + s.w / 2, s.y + 580 * sc, 28 * sc, DIM, 500);
    }
    g.restore();
    // the attempt counters, on the side
    [['5th', '1 min'], ['9th', '1 hour'], ['10th', '∅']].forEach(([n, d], i) => { const k = pop(fails[i] - .05); if (k <= 0) return; const y = Ht * .14 + i * 120 * sc;
      g.save(); g.globalAlpha = .95 * k; g.fillStyle = 'rgba(10,12,24,.75)'; g.beginPath(); g.roundRect(Wd - 330 * sc, y - 50 * sc, 300 * sc, 100 * sc, 22 * sc); g.fill(); g.restore();
      glowText(g, `${n} → ${d}`, Wd - 180 * sc, y - 6 * sc, 44 * sc, '#ff8a8a', k); txt(g, 'attempt', Wd - 180 * sc, y + 32 * sc, 20 * sc, DIM, 600, 'center', k); });
  }
  if (phoneIn(SC.msgs, SC.photos)) {                  // the lock screen fills up
    const s = frameP(g, Wd, Ht, sc, enter(SC.msgs));
    txt(g, '09:14', s.x + s.w / 2, s.y + 150 * sc, 110 * sc, '#ffffff', 600); txt(g, 'Thursday, November 5', s.x + s.w / 2, s.y + 230 * sc, 26 * sc, '#d8def4', 500);
    const fam = t >= SC.family, list = [
      [W('Where') - .1, 'Mom', 'Where are you?', 'msg'], [W('Why') - .1, 'Dad', "Why aren't you picking up?", 'msg'], [W('Gods') - .2, 'Sister', "For God's sake, call me.", 'msg'],
      [W('pile') - .2, 'Phone', 'Missed calls (7)', 'call'], [W('pile') + .3, 'Work', 'Are you coming in today?', 'msg'], [W('pile') + .7, 'Mom', 'Please', 'msg'],
    ];
    const shown = list.filter(x => t >= x[0]); let y = s.y + 300 * sc;
    if (fam) notif(g, s, y, 'Family Group', 'Grandma: Good morning', sc, pop(SC.family), 'msg'), y += 124 * sc;
    shown.slice().reverse().forEach(([t0, who, m, ic]) => { if (y < s.y + s.h - 110 * sc) notif(g, s, y, who, m, sc, pop(t0), ic); y += 124 * sc; });
    const dim = lin(t, W('none') - .1, W('read') + .2) * (fam ? 0 : 1); if (dim > 0) { g.fillStyle = `rgba(5,6,14,${.35 * dim})`; g.fillRect(s.x, s.y, s.w, s.h); }
    g.restore();
    if (fam) { const days = [['WED', '5'], ['THU', '6'], ['FRI', '7'], ['SAT', '8']], k = Math.min(3, Math.floor(lin(t, SC.family + .4, W('habit')) * 3.999));
      const cx = Wd - 150 * sc, cy = Ht * .17, ck = backOut(pop(SC.family + .2));
      g.save(); g.translate(cx, cy); g.scale(ck, ck); g.fillStyle = '#f4f5f8'; g.beginPath(); g.roundRect(-95 * sc, -105 * sc, 190 * sc, 210 * sc, 22 * sc); g.fill();
      g.fillStyle = '#e8484a'; g.beginPath(); g.roundRect(-95 * sc, -105 * sc, 190 * sc, 60 * sc, [22 * sc, 22 * sc, 0, 0]); g.fill();
      txt(g, days[k][0], 0, -75 * sc, 32 * sc, '#ffffff', 800); txt(g, days[k][1], 0, 30 * sc, 100 * sc, '#1e1e24', 800); g.restore(); }
  }
  if (t >= SC.photos && t < SC.note) {                // thousands of photos, nobody has seen
    const k = enter(SC.photos), s = frameP(g, Wd, Ht, sc, k); const n = 4, sz = (s.w - 30 * sc) / n, off = (t - SC.photos) * 60 * sc;
    for (let r = -1; r < 9; r++) for (let c = 0; c < n; c++) photoThumb(g, s.x + 10 * sc + c * sz, s.y + 120 * sc + r * sz - off % sz, sz - 8 * sc, (r + Math.floor(off / sz)) * n + c + 40);
    g.fillStyle = 'rgba(20,26,58,.92)'; g.fillRect(s.x, s.y, s.w, 110 * sc); txt(g, 'Photos', s.x + 40 * sc, s.y + 60 * sc, 38 * sc, '#ffffff', 800, 'left'); txt(g, '4,812 items', s.x + s.w - 40 * sc, s.y + 64 * sc, 24 * sc, DIM, 500, 'right');
    const dk = lin(t, W('nobody') - .2, W('seen') + .3); if (dk > 0) { g.fillStyle = `rgba(5,6,14,${.5 * dk})`; g.fillRect(s.x, s.y + 110 * sc, s.w, s.h); }
    g.restore();
  }
  if (t >= SC.note && t < SC.strange) {               // a note, a voice message, a draft
    const s = frameP(g, Wd, Ht, sc, enter(SC.note), lin(t, SC.strange - .25, SC.strange));
    if (card(g, s.x + 30 * sc, s.y + 90 * sc, s.w - 60 * sc, 330 * sc, sc, pop(SC.note))) {
      txt(g, "This week's to-dos", s.x + 60 * sc, s.y + 145 * sc, 32 * sc, '#ffffff', 800, 'left');
      ['Call the bank', 'Pick up the jacket', "Mom's birthday cake", 'Fix the bike'].forEach((l, i) => { const y = s.y + (205 + i * 52) * sc; g.strokeStyle = '#ffffff'; g.lineWidth = 3 * sc; g.strokeRect(s.x + 62 * sc, y - 14 * sc, 28 * sc, 28 * sc); txt(g, l, s.x + 110 * sc, y, 28 * sc, '#d8def4', 500, 'left'); });
      g.restore(); }
    const vk = pop(W('voice') - .1);
    if (card(g, s.x + 30 * sc, s.y + 450 * sc, s.w - 60 * sc, 130 * sc, sc, vk)) {
      g.fillStyle = '#5a8ae8'; g.beginPath(); g.arc(s.x + 100 * sc, s.y + 515 * sc, 34 * sc, 0, 6.29); g.fill(); g.fillStyle = '#ffffff'; g.beginPath(); g.moveTo(s.x + 90 * sc, s.y + 498 * sc); g.lineTo(s.x + 116 * sc, s.y + 515 * sc); g.lineTo(s.x + 90 * sc, s.y + 532 * sc); g.fill();
      for (let i = 0; i < 26; i++) { const h2 = (10 + 40 * Math.abs(Math.sin(i * 1.7) * Math.sin(i * .6 + 1))) * sc; g.fillStyle = '#cfe0ff'; g.fillRect(s.x + (150 + i * 13) * sc, s.y + 515 * sc - h2 / 2, 6 * sc, h2); }
      txt(g, 'To: Mom', s.x + 150 * sc, s.y + 478 * sc, 20 * sc, DIM, 600, 'left');
      const nk = pop(W('never', 1) - .05); txt(g, 'NOT SENT', s.x + s.w - 50 * sc, s.y + 610 * sc, 24 * sc, '#ff8a8a', 800, 'right', nk); g.restore(); }
    const dk = pop(W('unfinished') - .1);
    if (card(g, s.x + 30 * sc, s.y + 660 * sc, s.w - 60 * sc, 120 * sc, sc, dk)) {
      const full = "I'm sorry. That day", typed = full.slice(0, Math.floor(lin(t, W('Im') - .1, W('day') + .3) * full.length));
      txt(g, typed + ((t * 2) % 1 < .55 ? '|' : ''), s.x + 60 * sc, s.y + 720 * sc, 32 * sc, '#ffffff', 600, 'left');
      g.fillStyle = '#4a5068'; g.beginPath(); g.arc(s.x + s.w - 80 * sc, s.y + 720 * sc, 30 * sc, 0, 6.29); g.fill(); g.restore(); }
    g.restore();
  }
  if (t >= SC.strange && t < SC.hour && M.cube) {     // the locked cube and the key in his head
    const c = P(M.cube), h = P(M.head);
    if (c) padlock(g, c[0], c[1] + 10 * sc, 46 * sc * backOut(pop(SC.strange + .3)), '#ffffff', 0, .95);
    if (h) { const k = pop(W('password', 1) - .2); g.save(); g.globalAlpha = k; g.strokeStyle = '#ffe08a'; g.fillStyle = '#ffe08a'; g.lineWidth = 8 * sc; g.shadowColor = '#ffd04a'; g.shadowBlur = 30 * sc;
      g.beginPath(); g.arc(h[0] - 30 * sc, h[1], 20 * sc, 0, 6.29); g.stroke(); g.beginPath(); g.moveTo(h[0] - 10 * sc, h[1]); g.lineTo(h[0] + 45 * sc, h[1]); g.moveTo(h[0] + 30 * sc, h[1]); g.lineTo(h[0] + 30 * sc, h[1] + 16 * sc); g.moveTo(h[0] + 42 * sc, h[1]); g.lineTo(h[0] + 42 * sc, h[1] + 12 * sc); g.stroke(); g.restore(); }
  }
  if (t >= SC.hour && t < SC.flash) {                 // every app has an hourglass
    const apps = [['WhatsApp', '120 days', W('WhatsApp')], ['Telegram', '6 months', W('Telegram')], ['Google', '2 years', W('Google')]];
    apps.forEach(([n, d, t0], i) => { const x = Wd * (.2 + i * .3), y = Ht * .33, a = lin(t, (i ? t0 : SC.hour + .2) - .15, (i ? t0 : SC.hour + .2) + .25);
      const hot = t >= t0 - .1, sand = hot ? lin(t, t0, t0 + 6) * .85 + .1 : .1;
      hourglass(g, x, y, 300 * sc, sand, sc, a * (hot ? 1 : .45));
      if (hot) { glowText(g, d, x, y + 220 * sc, 46 * sc, '#8ab0ff', pop(t0)); txt(g, n, x, y + 272 * sc, 28 * sc, DIM, 600, 'center', pop(t0)); } });
    const pk = pop(W('photos', 2) - .1); if (pk > 0) { const x = Wd * .8, y = Ht * .33 - 200 * sc + lin(t, W('photos', 2), W('photos', 2) + 1.2) * 150 * sc; g.save(); g.globalAlpha = 1 - lin(t, W('photos', 2) + .9, W('photos', 2) + 1.3); photoThumb(g, x - 45 * sc, y - 45 * sc, 90 * sc, 7); g.restore(); }
  }
  if (t >= SC.option && t < SC.plug) {                // the setting nobody turned on
    const s = frameP(g, Wd, Ht, sc, enter(SC.option)); g.fillStyle = '#f4f5f8'; g.fillRect(s.x, s.y, s.w, s.h);
    txt(g, 'Inactive Account Manager', s.x + s.w / 2, s.y + 90 * sc, 32 * sc, '#1e1e24', 800);
    ['Choose who gets your photos', 'and messages if you stop', 'using your account.'].forEach((l, i) => txt(g, l, s.x + 40 * sc, s.y + (190 + i * 42) * sc, 28 * sc, '#3a3a44', 500, 'left'));
    txt(g, 'Trusted contacts', s.x + 40 * sc, s.y + 380 * sc, 30 * sc, '#1e1e24', 800, 'left'); txt(g, '0 / 10', s.x + s.w - 40 * sc, s.y + 380 * sc, 30 * sc, '#8a8a98', 800, 'right');
    for (let i = 0; i < 10; i++) { const k = pop(W('ten') - .2 + i * .06, .2), cx = s.x + (75 + (i % 5) * 100) * sc, cy = s.y + (480 + Math.floor(i / 5) * 100) * sc;
      g.save(); g.globalAlpha = k; g.strokeStyle = '#b8bcc8'; g.lineWidth = 3 * sc; g.setLineDash([8 * sc, 8 * sc]); g.beginPath(); g.arc(cx, cy, 38 * sc, 0, 6.29); g.stroke(); g.setLineDash([]); txt(g, '+', cx, cy, 36 * sc, '#b8bcc8', 500); g.restore(); }
    const tk = pop(W('never', 2) - .2); g.fillStyle = '#ffffff'; g.beginPath(); g.roundRect(s.x + 40 * sc, s.y + 700 * sc, s.w - 80 * sc, 100 * sc, 24 * sc); g.fill();
    txt(g, 'Turn on', s.x + 70 * sc, s.y + 750 * sc, 32 * sc, '#1e1e24', 800, 'left');
    const tx = s.x + s.w - 120 * sc, ty = s.y + 750 * sc; g.fillStyle = '#c8cad4'; g.beginPath(); g.roundRect(tx - 45 * sc, ty - 26 * sc, 90 * sc, 52 * sc, 26 * sc); g.fill(); g.fillStyle = '#ffffff'; g.beginPath(); g.arc(tx - 19 * sc, ty, 22 * sc, 0, 6.29); g.fill();
    if (tk > 0) { g.strokeStyle = `rgba(232,72,74,${.8 * (1 - (t * 1.5) % 1) * Math.min(1, tk)})`; g.lineWidth = 4 * sc; g.beginPath(); g.roundRect(tx - 55 * sc, ty - 36 * sc, 110 * sc, 72 * sc, 36 * sc); g.stroke(); txt(g, 'OFF', tx, ty + 60 * sc, 24 * sc, '#e8484a', 800, 'center', tk); }
    g.restore();
  }
  if (t >= SC.contacts && t < SC.locks) {             // his name, still in their contacts
    const s = frameP(g, Wd, Ht, sc, enter(SC.contacts)); g.fillStyle = '#f4f5f8'; g.fillRect(s.x, s.y, s.w, s.h);
    txt(g, 'Contacts', s.x + 40 * sc, s.y + 80 * sc, 40 * sc, '#1e1e24', 800, 'left');
    ['Aaron', 'Abby', 'Adam', 'Alex', 'Alice', 'Amy'].forEach((n, i) => { const y = s.y + (170 + i * 92) * sc, me = n === 'Alex';
      if (me) { g.fillStyle = '#e4ecff'; g.fillRect(s.x, y - 46 * sc, s.w, 92 * sc); eggFace(g, s.x + 70 * sc, y, 30 * sc, 'smile'); } else { g.fillStyle = '#c8ccd8'; g.beginPath(); g.arc(s.x + 70 * sc, y, 30 * sc, 0, 6.29); g.fill(); }
      txt(g, n, s.x + 125 * sc, y, 32 * sc, '#1e1e24', me ? 800 : 500, 'left'); g.fillStyle = '#e4e6ec'; g.fillRect(s.x + 125 * sc, y + 45 * sc, s.w, 2 * sc); });
    const dk = pop(W('delete', 2) - .3);
    if (dk > 0) { g.fillStyle = `rgba(232,72,74,${dk})`; g.beginPath(); g.roundRect(s.x + 40 * sc, s.y + 800 * sc, s.w - 80 * sc, 90 * sc, 45 * sc); g.fill(); txt(g, 'Delete Contact', s.x + s.w / 2, s.y + 845 * sc, 32 * sc, '#ffffff', 800, 'center', dk);
      const hx = s.x + s.w / 2 + 40 * sc, hy = s.y + (930 - 30 * Math.sin(t * 2.4)) * sc; g.save(); g.globalAlpha = dk; g.fillStyle = '#f4e4d4'; g.strokeStyle = '#2a1a2c'; g.lineWidth = 4 * sc; g.beginPath(); g.ellipse(hx, hy, 26 * sc, 34 * sc, 0, 0, 6.29); g.fill(); g.stroke(); g.restore(); }
    g.restore();
  }
  if (t >= SC.locks && t < SC.end && M.hero) {        // a lock on everything, but not on goodbye
    const c = P(M.hero); if (c) { const pts = [[-330, -420], [300, -470], [-380, -60], [360, -120], [-300, 280], [330, 230], [-40, -330]];
      pts.forEach(([dx, dy], i) => padlock(g, c[0] + dx * sc, c[1] + dy * sc + Math.sin(t * 1.5 + i) * 10 * sc, 40 * sc * backOut(pop(SC.locks + .2 + i * .18)), '#cfe0ff', 0, .85));
      const gk = pop(W('goodbye') - .15, .5); if (gk > 0) { g.save(); g.globalAlpha = gk; const bx = c[0] - 150 * sc, by = c[1] - 640 * sc; g.fillStyle = 'rgba(30,20,60,.55)'; g.strokeStyle = 'rgba(255,255,255,.6)'; g.lineWidth = 3 * sc; g.beginPath(); g.roundRect(bx, by, 300 * sc, 90 * sc, 45 * sc); g.fill(); g.stroke(); txt(g, 'Goodbye', c[0], by + 46 * sc, 38 * sc, '#ffffff', 600); g.restore(); } }
  }
  if (t >= SC.end) {                                  // the end: the unsent draft, still waiting
    const k = pop(W('kept') - .1, .4); if (k > 0) { g.save(); g.globalAlpha = k * (1 - pop(W('Why', 2) - .3, .4)); g.fillStyle = 'rgba(24,18,48,.6)'; g.beginPath(); g.roundRect(Wd / 2 - 300 * sc, Ht * .12 - 40 * sc, 600 * sc, 300 * sc, 30 * sc); g.fill(); ['Mom: Where are you?', 'Dad: Call me', 'Sister: please', 'Family: Good morning', 'Mom: Good night'].forEach((m, i) => txt(g, m, Wd / 2, Ht * .12 + i * 56 * sc, 30 * sc, '#cfd8f4', 500)); g.restore(); }
    if (t >= W('searched') - .1 && t < W('kept') - .1) { const sk = pop(W('searched') - .1); g.save(); g.globalAlpha = sk; g.fillStyle = 'rgba(24,18,48,.72)'; g.beginPath(); g.roundRect(Wd / 2 - 330 * sc, Ht * .14, 660 * sc, 90 * sc, 45 * sc); g.fill();
      txt(g, 'why ' + 'didn\'t you send it'.slice(0, Math.floor(lin(t, W('searched'), W('thought') + .8) * 19)), Wd / 2 - 290 * sc, Ht * .14 + 46 * sc, 32 * sc, '#ffffff', 500, 'left'); g.restore(); }
    const dk = pop(W('Why', 2) - .2, .5); if (dk > 0) { g.save(); g.globalAlpha = dk; const y = Ht * .16; g.fillStyle = 'rgba(24,18,48,.72)'; g.strokeStyle = 'rgba(255,255,255,.5)'; g.lineWidth = 3 * sc; g.beginPath(); g.roundRect(Wd / 2 - 360 * sc, y, 720 * sc, 110 * sc, 30 * sc); g.fill(); g.stroke();
      txt(g, "I'm sorry. That day" + ((t * 2) % 1 < .55 ? '|' : ''), Wd / 2 - 320 * sc, y + 55 * sc, 36 * sc, '#ffffff', 600, 'left');
      const p2 = .5 + .5 * Math.sin(t * 3); g.fillStyle = `rgba(90,138,232,${.6 + .4 * p2})`; g.shadowColor = '#5a8ae8'; g.shadowBlur = 30 * sc * p2; g.beginPath(); g.arc(Wd / 2 + 290 * sc, y + 55 * sc, 36 * sc, 0, 6.29); g.fill(); g.shadowBlur = 0;
      g.strokeStyle = '#ffffff'; g.lineWidth = 6 * sc; g.lineCap = 'round'; const bx = Wd / 2 + 290 * sc, by = y + 55 * sc; g.beginPath(); g.moveTo(bx, by + 14 * sc); g.lineTo(bx, by - 14 * sc); g.moveTo(bx - 12 * sc, by - 2 * sc); g.lineTo(bx, by - 14 * sc); g.lineTo(bx + 12 * sc, by - 2 * sc); g.stroke(); g.restore(); }
  }
}
