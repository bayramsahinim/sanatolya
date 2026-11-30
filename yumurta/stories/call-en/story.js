// How to answer a phone call (English) — a deadpan "how to adult" tutorial, same format as text-en.
// One set: the living room. Hook: the phone rings in his hand and he holds it away from himself like a bomb.
// Steps two and three play on a full-screen phone (2D overlay); step four shows the truth: missed calls piling up.
// Every cue is pinned to a word of voice/words.json: W('word', n).
import * as THREE from 'three';
import { stoneTex, woodTex, painted, flat, rng, D, shade } from '/engine/src/paint.js';
import { Toon, blinkAt } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { Smoke, glow, beam } from '/engine/src/fx.js';

export const NAME = 'call-en';
export const FPS = 30;
export let DUR = 19;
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

// ---------------------------------------------------------------- set: the living room
const X = 0, CEIL = 2.75, HATCH = V(.95, CEIL, -1.0), HW = .78, HD = .66;
const WINP = V(-1.15, 1.62, -2.37), CALP = V(1.22, 1.42, -2.36);
function nightView() { const [c, g] = cvs(256, 256); const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, '#0c1438'); gr.addColorStop(1, '#2a3a6a'); g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  const R = rng(9); for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(255,255,230,${.4 + R() * .6})`; g.fillRect(R() * 256, R() * 170, 2, 2); }
  g.fillStyle = '#f4f0d8'; g.beginPath(); g.arc(190, 60, 20, 0, 6.29); g.fill(); g.fillStyle = '#1e3a2a'; g.beginPath(); g.ellipse(80, 260, 140, 60, 0, 0, 6.29); g.fill(); g.beginPath(); g.ellipse(220, 270, 120, 70, 0, 0, 6.29); g.fill(); return ctex(c); }
function calDraw(n) {                         // a to-do note on the wall: "CALL MOM", ticked only for the congratulations
  const g = dyn.calG; g.fillStyle = '#fbf3c0'; g.fillRect(0, 0, 512, 360);
  g.fillStyle = '#2a1a2c'; g.font = '800 64px "Poppins", sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('TO DO', 256, 70);
  g.strokeStyle = '#2a1a2c'; g.lineWidth = 6; g.strokeRect(40, 160, 90, 90); g.font = '800 62px "Poppins", sans-serif'; g.textAlign = 'left'; g.fillText('CALL MOM', 160, 208);
  if (n) { g.strokeStyle = '#2aa84a'; g.lineWidth = 16; g.lineCap = 'round'; g.beginPath(); g.moveTo(55, 200); g.lineTo(82, 236); g.lineTo(140, 140); g.stroke(); }
  dyn.calTex.needsUpdate = true;
}
function buildRoom(scene) {
  const g = new THREE.Group(); scene.add(g);
  floor(g, 9, 9, X, 1.5, painted(woodTex({ base: '#c89a6a', rep: [5, 5] })));
  const wall = painted(wallTex2('#ece2cc', 4));
  plane(g, 9, CEIL, X, CEIL / 2, -2.4, wall); plane(g, 9, CEIL, X - 3.2, CEIL / 2, 2, wall, Math.PI / 2); plane(g, 9, CEIL, X + 3.2, CEIL / 2, 2, wall, -Math.PI / 2);
  box(g, 9, .12, .06, X, .06, -2.37, flat('#f4f0e6'));                                   // skirting
  // the ceiling
  box(g, 9, .16, 9, X, CEIL + .08, 1.5, flat('#f6f2ea'));
  // the window (day / night), the calendar, a sofa, a lamp, a plant, a rug
  box(g, 1.1, 1.0, .06, WINP.x, WINP.y, WINP.z - .02, flat('#ffffff'));
  dyn.winDay = windowView('#7ab8f0', '#d8eefc'); dyn.winNight = nightView();
  dyn.winMat = new THREE.MeshBasicMaterial({ map: dyn.winDay }); plane(g, .96, .86, WINP.x, WINP.y, WINP.z + .02, dyn.winMat);
  box(g, .04, .86, .03, WINP.x, WINP.y, WINP.z + .04, flat('#ffffff')); box(g, .96, .04, .03, WINP.x, WINP.y, WINP.z + .04, flat('#ffffff'));
  const [cc, cg] = cvs(512, 360); dyn.calG = cg; dyn.calTex = ctex(cc); dyn.calN = -1;
  plane(g, .74, .52, CALP.x, CALP.y, CALP.z, new THREE.MeshLambertMaterial({ map: dyn.calTex }));
  sofa(g, X - 1.15, -1.9, '#5a8ac8', 1.7);
  cyl(g, .2, .2, .5, X + 2.0, .25, -1.9, flat('#a87a4a'), [0, 0, 0], 16); cyl(g, .03, .03, .5, X + 2.0, .75, -1.9, flat('#3a3a40'), [0, 0, 0], 8);
  cyl(g, .12, .2, .24, X + 2.0, 1.08, -1.9, flat('#f4e8c8'), [0, 0, 0], 16);
  cyl(g, .16, .12, .3, X - 2.4, .15, -1.6, flat('#d8704a'), [0, 0, 0], 14); ball(g, .34, X - 2.4, .62, -1.6, flat('#5a9a5a'), [1, 1.4, 1]);
  { const r = new THREE.Mesh(new THREE.CircleGeometry(1.3, 40), flat('#d8b8a0')); r.rotation.x = -Math.PI / 2; r.scale.set(1.3, .7, 1); r.position.set(X, .006, -.2); r.userData.noShadow = true; g.add(r); }
  const Lr = rigOf(scene, 'room');
  dyn.hemi = new THREE.HemisphereLight('#fff6e8', '#b89a7a', 2.0); Lr.add(dyn.hemi);
  dyn.key = spot(Lr, '#fff2dc', 34, [X - 2.2, 4.2, 3.6], [X, .6, -.6], .85);
  dyn.lampL = new THREE.PointLight('#ffc070', 0, 4, 1.4); dyn.lampL.position.set(X + 2.0, 1.15, -1.75); Lr.add(dyn.lampL);
  sets.room = { g }; shadows(g);
}

// ---------------------------------------------------------------- CAST
const BASE = { bodyW: 176, limb: 15, collar: true };
export const LOOK = {
  hero: { ...BASE, cloth: '#f4f1ea', tie: '#f08a1e', height: 1.72 },
};

// ---------------------------------------------------------------- CAMERA (every key pinned to a word)
function cameraPath() {
  const keys = [
    // "How to answer a phone call.": the room, the phone ringing on the little table, him staring at it
    { t: 0, pos: [.35, 1.4, 3.8], look: [.4, 1.2, -.6], fov: 50, creep: .45, drift: .03 },
    // "Step one: Pick up your phone.": closer
    { t: W('Step') - .12, dur: .28, move: 'whip', pos: [.55, 1.3, 3.0], look: [.5, 1.0, -.2], fov: 50, creep: .3 },
    // "Step two .. three": the phone, full screen (the room soft behind)
    { t: W('Step', 2) - .18, dur: .3, move: 'whip', pos: [.05, 1.42, 1.5], look: [.05, 1.35, 0], fov: 50, creep: .25 },
    // "Do this before it stops ringing.": wide, him frozen, the missed calls pile up
    { t: W('Do') - .12, dur: .28, move: 'whip', pos: [.2, 1.5, 3.7], look: [.35, 1.5, -1.0], fov: 50, creep: .35 },
    // "Congratulations, you have answered a phone call."
    { t: W('Congratulations') - .1, dur: .3, move: 'whip', pos: [.3, 1.45, 3.6], look: [.35, 1.55, -.6], fov: 50, creep: .35, drift: .03 },
  ];
  const cp = new CamPath(keys, { fps: FPS });
  cp.kick(.02, .5); cp.kick(W('stops') + .02, .35); cp.kick(W('Congratulations') + .02, .6);
  return cp;
}

// ---------------------------------------------------------------- SETUP
export async function setup(ctx) {
  C = ctx; W = wordTimes(ctx.words);
  DUR = Math.ceil((ctx.words[ctx.words.length - 1].end + 1.6) * FPS) / FPS;
  const { scene } = ctx;
  scene.background = new THREE.Color('#2a3048');
  buildRoom(scene);
  { const g = new THREE.Group(); scene.add(g); const wd = flat('#a8784a');                     // a little side table, the phone on it
    box(g, .5, .04, .4, X + .8, .52, .45, wd); for (const [dx, dz] of [[-.2, -.15], [.2, -.15], [-.2, .15], [.2, .15]]) box(g, .04, .5, .04, X + .8 + dx, .25, .45 + dz, wd);
    const ph = new THREE.Group(); g.add(ph); dyn.tphone = ph; box(ph, .1, .015, .2, 0, 0, 0, flat('#1c1c24'));
    dyn.tscr = new THREE.MeshBasicMaterial({ color: '#bfe0ff' }); const sm = new THREE.Mesh(new THREE.PlaneGeometry(.085, .18), dyn.tscr); sm.rotation.x = -Math.PI / 2; sm.position.y = .009; ph.add(sm);
    ph.position.set(X + .8, .56, .45); shadows(g); }
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, scene);
  dyn.cam = cameraPath();
}

// ringing: from the hook to the card (step two), and again in step four until "stops"
const ringing = t => t < W('Step', 2) - .18 || (t >= W('Do') - .12 && t < W('stops') + .05);

// ---------------------------------------------------------------- PER FRAME
export function frame(t, ctx) {
  const { cam } = ctx;
  const cp = dyn.cam.apply(cam, t);
  ctx.scene.fog = null;
  for (const c of Object.values(cast)) { c.hide(); c.mesh.rotation.z = 0; c.caster.visible = false; c.mat.opacity = 1; }
  const bl = (seed, ...sw) => blinkAt(t, seed, sw, FPS);
  const keyPos = V(X - 2.2, 4.2, 3.6);
  const put = (name, x, z, p, { y = 0, scale = 1, shadow = true } = {}) => {
    const c = cast[name]; c.show(); c.place(x, y, z, cam, [1, 1, 1], scale);
    c.draw({ shade: '#e8e0dc', lit: -1, ...p }); c.castFrom(keyPos);
    if (!shadow) { c.shadow.visible = false; c.caster.visible = false; }
    return c;
  };
  const look = { sat: 1.1, lift: [.05, .05, .06], bloom: .4, vignette: .24, tint: [1.03, 1.0, .97] };
  dyn.marks = {};
  const cong = t >= W('Congratulations') - .1;
  const n = cong ? 1 : 0; if (n !== dyn.calN) { dyn.calN = n; calDraw(n); }
  dyn.winMat.map = dyn.winDay;

  const phoneMode = t >= W('Step', 2) - .18 && t < W('Do') - .12;
  const ring = ringing(t), flash = ring && (t * 5) % 1 < .5, missed = t >= W('stops') + .05 && !cong;
  const scr = flash ? '#6ae07a' : missed ? '#8a8a96' : '#bfe0ff';
  const shake = ring ? Math.sin(t * 60) * 4 : 0, raise = ramp(t, W('Pick') - .1, W('phone'));
  const onTable = t < W('Pick') - .05; dyn.tphone.visible = onTable; dyn.tscr.color.set(scr);
  dyn.tphone.position.y = .56 + (onTable && ring ? Math.abs(Math.sin(t * 40)) * .012 : 0); dyn.tphone.rotation.y = .3 + (onTable && ring ? Math.sin(t * 50) * .06 : 0);
  const hp = cong ? { expr: 'proud', look: 0, blink: bl(4, W('answered')), armL: [150, 20], armR: [150, 20], propR: 'phone', screen: '#bfe0ff', bob: Math.abs(Math.sin(t * 8)) * 6 }
           : t >= W('Do') - .12 ? { expr: missed ? 'neutral' : 'surprised', look: .1, lookY: .1, gazeX: .5, gazeY: .2, blink: bl(5, W('stops')), armR: [90, 0], armL: [14, 10], propR: 'phone', screen: scr, bob: shake }
           : t >= W('Pick') - .1 ? { expr: 'neutral', look: 0, lookY: .25 * raise, gazeY: .6 * raise, blink: bl(6, W('Pick')), armR: [lerp(14, 40, raise), lerp(10, -110, raise)], armL: [14, 10], propR: 'phone', screen: scr }
           : { expr: 'neutral', look: .3, lookY: -.2, gazeX: .6, gazeY: -.5, blink: bl(3), armR: [14, 10], armL: [14, 10] };
  const H = put('hero', X, .2, hp);
  dyn.marks.hero = H.toWorld(0, 200);
  dyn.marks.hand = t < W('Pick') - .05 ? dyn.tphone.position.clone().add(V(0, .06, 0)) : H.hand(1, 0, -45);

  if (phoneMode) { look.blur = 10; look.focus = .4; look.coc = 4; look.range = .3; }
  else { look.focus = cam.position.distanceTo(V(X, 1.3, .2)); look.coc = 2.4; look.range = 2.6; }
  if (cp.moving > .15) look.blur = 16;
  dyn.phoneMode = phoneMode;
  return look;
}

// ---------------------------------------------------------------- 2D overlay
const proj = (p, Wd, Ht) => { if (!p) return null; const v = p.clone().project(C.cam); return v.z > 1 ? null : [(v.x + 1) / 2 * Wd, (1 - v.y) / 2 * Ht]; };
function label(g, s, x, y, size, col, a = 1, rot = 0) {
  if (size <= 0) return;
  g.save(); g.globalAlpha = a; g.translate(x, y); g.rotate(rot); g.font = `800 ${size}px "Poppins", sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.lineJoin = 'round'; g.shadowColor = 'rgba(10,6,20,.6)'; g.shadowBlur = size * .2; g.shadowOffsetY = size * .07; g.strokeStyle = '#140c1c'; g.lineWidth = size * .14; g.strokeText(s, 0, 0); g.shadowColor = 'transparent'; g.fillStyle = col; g.fillText(s, 0, 0); g.restore();
}
function pill(g, s, x, y, size, a = 1, bg = '#2a1a2c', fg = '#ffd23a') {
  if (size <= 0) return; g.save(); g.globalAlpha = a; g.font = `800 ${size}px "Poppins", sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
  const w2 = g.measureText(s).width + size * 1.1, h2 = size * 1.5; g.fillStyle = bg; g.beginPath(); g.roundRect(x - w2 / 2, y - h2 / 2, w2, h2, h2 / 2); g.fill();
  g.fillStyle = fg; g.fillText(s, x, y + size * .04); g.restore();
}
function waves(g, x, y, t, sc) {               // ring arcs on both sides of the phone
  g.save(); g.strokeStyle = '#ffffff'; g.lineCap = 'round'; g.lineWidth = 9 * sc;
  for (let i = 0; i < 3; i++) { const k = ((t * 2.2) + i / 3) % 1, r = (50 + 90 * k) * sc; g.globalAlpha = 1 - k;
    for (const s of [-1, 1]) { g.beginPath(); g.arc(x, y, r, s > 0 ? -.6 : Math.PI - .6, s > 0 ? .6 : Math.PI + .6); g.stroke(); } }
  g.restore();
}
function callerTag(g, x, y, sc, k) {
  if (k <= 0) return; g.save(); g.translate(x, y); g.scale(backOut(k), backOut(k));
  g.fillStyle = 'rgba(255,255,255,.95)'; g.beginPath(); g.roundRect(-150 * sc, -52 * sc, 300 * sc, 104 * sc, 52 * sc); g.fill();
  eggFace(g, -92 * sc, 0, 36 * sc, 'smile'); g.fillStyle = '#1e1e24'; g.font = `800 ${44 * sc}px "Poppins", sans-serif`; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText('Mom', -42 * sc, -2 * sc);
  g.restore();
}
function phone(g, t, Wd, Ht, sc) {
  const t0 = W('Step', 2) - .18, k = backOut(lin(t, t0, t0 + .35)), out = lin(t, W('Do') - .3, W('Do') - .12);
  const pw = 640 * sc, ph = 1100 * sc, px0 = (Wd - pw) / 2, py0 = 185 * sc + (1 - k) * Ht * .8 + out * Ht;
  g.save(); g.fillStyle = `rgba(14,10,24,${.45 * Math.min(1, k) * (1 - out)})`; g.fillRect(0, 0, Wd, Ht);
  g.shadowColor = 'rgba(0,0,0,.45)'; g.shadowBlur = 60 * sc; g.shadowOffsetY = 20 * sc;
  g.fillStyle = '#1c1c24'; g.beginPath(); g.roundRect(px0, py0, pw, ph, 80 * sc); g.fill(); g.shadowColor = 'transparent';
  const sx = px0 + 22 * sc, sy = py0 + 22 * sc, sw = pw - 44 * sc, sh = ph - 44 * sc;
  g.beginPath(); g.roundRect(sx, sy, sw, sh, 60 * sc); g.clip();
  const ta = W('button') + .1, on = t >= ta;
  const gr = g.createLinearGradient(0, sy, 0, sy + sh); gr.addColorStop(0, on ? '#1e5a3a' : '#2a3a6a'); gr.addColorStop(1, on ? '#0e2a1e' : '#121a34'); g.fillStyle = gr; g.fillRect(sx, sy, sw, sh);
  g.textAlign = 'center'; g.textBaseline = 'middle';
  const pulse = on ? 0 : (t * 1.6) % 1; if (!on) { g.strokeStyle = `rgba(255,255,255,${.5 * (1 - pulse)})`; g.lineWidth = 5 * sc; g.beginPath(); g.arc(sx + sw / 2, sy + 300 * sc, (110 + 90 * pulse) * sc, 0, 6.29); g.stroke(); }
  eggFace(g, sx + sw / 2, sy + 300 * sc, 110 * sc, on ? 'grin' : 'smile');
  g.fillStyle = '#ffffff'; g.font = `800 ${72 * sc}px "Poppins", sans-serif`; g.fillText('Mom', sx + sw / 2, sy + 500 * sc);
  g.fillStyle = 'rgba(255,255,255,.75)'; g.font = `500 ${36 * sc}px "Poppins", sans-serif`;
  if (on) { const s2 = Math.floor(t - ta); g.fillText(`00:0${Math.min(9, s2)}`, sx + sw / 2, sy + 570 * sc); }
  else g.fillText('incoming call…', sx + sw / 2, sy + 570 * sc);
  if (!on) {                                       // decline / accept; he presses the green one
    const by = sy + sh - 170 * sc, press = t >= W('green') && t < W('button') + .15 ? 1 : 0;
    g.fillStyle = '#ff3b30'; g.beginPath(); g.arc(sx + sw * .28, by, 62 * sc, 0, 6.29); g.fill();
    g.fillStyle = '#34c759'; g.beginPath(); g.arc(sx + sw * .72, by, (62 - 6 * press) * sc, 0, 6.29); g.fill();
    g.fillStyle = 'rgba(255,255,255,.75)'; g.font = `500 ${28 * sc}px "Poppins", sans-serif`; g.fillText('Decline', sx + sw * .28, by + 100 * sc); g.fillText('Accept', sx + sw * .72, by + 100 * sc);
    const tap = lin(t, W('button') - .1, W('button') + .2); if (tap > 0 && tap < 1) { g.strokeStyle = `rgba(52,199,89,${1 - tap})`; g.lineWidth = 7 * sc; g.beginPath(); g.arc(sx + sw * .72, by, 70 * sc + 60 * sc * tap, 0, 6.29); g.stroke(); }
    const hk = S(lin(t, W('Press') - .1, W('green'))); if (hk > 0) { const hx = sx + sw * .72 + (1 - hk) * 260 * sc, hy = by + 20 * sc + (1 - hk) * 260 * sc;
      g.fillStyle = '#2a1a2c'; g.beginPath(); g.ellipse(hx + 10 * sc, hy + 40 * sc, 44 * sc, 58 * sc, -.4, 0, 6.29); g.fill(); g.beginPath(); g.roundRect(hx - 10 * sc, hy + 70 * sc, 120 * sc, 600 * sc, 50 * sc); g.fill(); }
  } else {                                         // in call: the buttons, "hello"
    const by = sy + sh - 150 * sc; g.fillStyle = '#ff3b30'; g.beginPath(); g.arc(sx + sw / 2, by, 62 * sc, 0, 6.29); g.fill();
    const hk = backOut(lin(t, W('hello') - .05, W('hello') + .25));
    if (hk > 0) { g.save(); g.translate(sx + sw / 2, sy + 710 * sc); g.scale(hk, hk); g.fillStyle = '#ffffff'; g.beginPath(); g.roundRect(-170 * sc, -60 * sc, 340 * sc, 120 * sc, 40 * sc); g.fill();
      g.beginPath(); g.moveTo(-20 * sc, 58 * sc); g.lineTo(0, 100 * sc); g.lineTo(24 * sc, 58 * sc); g.fill(); g.fillStyle = '#1e1e24'; g.font = `800 ${60 * sc}px "Poppins", sans-serif`; g.fillText('hello?', 0, 0); g.restore(); }
  }
  g.restore();
}
function confetti(g, t, t0, Wd, Ht, sc) {
  if (t < t0) return; const R = rng(77), cols = ['#e8484a', '#f4c040', '#3aa8d8', '#6ac05a', '#e87ab0', '#ffffff'];
  for (let i = 0; i < 120; i++) { const x0 = R() * Wd, vx = (R() - .5) * 300 * sc, vy = -(R() * 900 + 400) * sc, sp = R() * 10, col = cols[i % 6], d = t - t0 - R() * .25; if (d < 0) continue;
    const x = Wd / 2 + (x0 - Wd / 2) * .3 + vx * d * 2.2 + (x0 - Wd / 2) * d * 1.2, y = Ht * .42 + vy * d + 1100 * sc * d * d;
    g.save(); g.translate(x, y); g.rotate(sp * d * 3 + i); g.scale(1, Math.cos(d * 9 + i)); g.fillStyle = col; g.fillRect(-9 * sc, -5 * sc, 18 * sc, 10 * sc); g.restore(); }
}
export function overlay(g, t, ctx) {
  const { W: Wd, H: Ht } = ctx, sc = Wd / 1080;
  const pop = (t0, d = .25) => backOut(lin(t, t0, t0 + d));
  if (t < W('Step') - .12) {
    label(g, 'HOW TO', Wd / 2, Ht * .085, 78 * sc * pop(.05), '#ffffff');
    label(g, 'ANSWER A', Wd / 2, Ht * .085 + 100 * sc, 104 * sc * pop(.15, .3), '#ffd23a');
    label(g, 'PHONE CALL', Wd / 2, Ht * .085 + 210 * sc, 104 * sc * pop(.25, .3), '#ffd23a');
  }
  // the ringing phone in his hand: arcs + who is calling
  const hp = proj(dyn.marks.hand, Wd, Ht);
  if (!dyn.phoneMode && hp && ringing(t)) { waves(g, hp[0], hp[1], t, sc); callerTag(g, hp[0], hp[1] - 190 * sc, sc, lin(t, .1, .4)); }
  if (dyn.phoneMode) phone(g, t, Wd, Ht, sc);
  // step four: the truth — missed calls pile up
  if (t >= W('stops') + .05 && t < W('Congratulations') - .1) {
    const n = t >= W('ringing') + .75 ? 3 : t >= W('ringing') + .3 ? 2 : 1, t1 = [W('stops') + .05, W('ringing') + .3, W('ringing') + .75][n - 1];
    pill(g, `Missed call: Mom (${n})`, Wd / 2, Ht * .2, 54 * sc * pop(t1, .2), 1, '#ff3b30', '#ffffff');
  }
  let cur = -1; for (let i = 0; i < 4; i++) if (t >= W('Step', i + 1) - .1) cur = i;
  if (cur >= 0 && t < W('Congratulations') - .1) pill(g, 'STEP ' + (cur + 1), Wd / 2, 120 * sc, 58 * sc * pop(W('Step', cur + 1) - .1), 1);
  if (t >= W('Congratulations') - .1) {
    confetti(g, t, W('Congratulations') - .05, Wd, Ht, sc);
    label(g, 'CONGRATULATIONS!', Wd / 2, Ht * .09, 92 * sc * pop(W('Congratulations') - .05, .3), '#ffd23a');
  }
}
