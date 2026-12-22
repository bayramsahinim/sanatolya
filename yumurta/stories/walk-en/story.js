// How to walk (English) — a remake, beat for beat, of a deadpan "tutorial" Short (the user's upload, Dec 2026), in the
// egg-head style with the bright reference look (toonify + REF_LOOK). The narration is word for word the same, plus a
// spoken call to action at the end (the user asked for a subscribe ask, Dec 2026). One character: Kyle.
// One set: a long bright hallway seen down its length (cream walls with wainscoting, tall windows with sky on the right,
// pictures on the left, plants, a striped runner, pendant lamps). Kyle walks TOWARD the camera, so the front-on card
// reads as real walking.
// Beats: How to walk (the hook: a grown man balancing like he's on a tightrope, wobbling, sweating) / Step 1. Left foot
// (a huge careful high-knee lift, a blue ring under the foot, stomp) / Step 2. Right foot (the same, red) / Step 3.
// Keep doing that (he walks!) / Congratulations! (he jumps, confetti) You're walking! (proud strut) / Send this to your
// friend... (he points at you) / For more advanced life skills... (the serious professor) subscribe (the button, a tap).
// Only the caption is text on screen; rings, confetti and the button are graphics.
import * as THREE from 'three';
import { woodTex, painted, flat, rng, shade } from '/engine/src/paint.js';
import { Toon, blinkAt } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { Smoke } from '/engine/src/fx.js';
import { toonify, REF_LOOK } from '/engine/src/toonworld.js';

export const NAME = 'walk-en';
export const FPS = 30;
export let DUR = 14;
export const CUES = [];
export const CAPTION = { font: '"Poppins", "Arial Black", sans-serif', size: 60, weight: 800, stroke: .13, shadow: .25, y: .7, mode: 'phrase', maxChars: 22,
  hl: { left: '#4ab4ff', right: '#ff5a5a', walking: '#ffd23a', congratulations: '#ffd23a', kyle: '#ffd23a', subscribe: '#ff4a4a' } };

const S = smoother;
const ramp = (t, a, b) => S((t - a) / (b - a));
const lin = (t, a, b) => Math.max(0, Math.min(1, (t - a) / (b - a)));
const lerp = (a, b, k) => a + (b - a) * k;
const V = (...a) => new THREE.Vector3(...a);
const RIM = { color: '#ffd8a0', a: .75, w: .36 };

let C, W, T_;
const COVER = new URLSearchParams(location.search).has('cover');      // ?cover=1&nocap=1: the still cover image (render.mjs --stills=0)
const cast = {}, dyn = {};
function wordTimes(words) {
  const norm = s => s.toLowerCase().replace(/[^a-z0-9]/g, '');
  return (w, n = 1) => { let k = 0; for (const x of words) if (norm(x.word) === norm(w) && ++k === n) return x.start; throw new Error('word not found: ' + w + ' #' + n); };
}
function cvs(w2, h2) { const c = document.createElement('canvas'); c.width = w2; c.height = h2; return [c, c.getContext('2d')]; }
function ctex(c, rep = [1, 1]) { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); return t; }
const box = (g, sx, sy, sz, x, y, z, mat, r = [0, 0, 0]) => { const m = new THREE.Mesh(new THREE.BoxGeometry(sx, sy, sz), mat); m.position.set(x, y, z); m.rotation.set(...r); g.add(m); return m; };
const cyl = (g, r0, r1, h, x, y, z, mat, r = [0, 0, 0], seg = 24) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(r0, r1, h, seg), mat); m.position.set(x, y, z); m.rotation.set(...r); g.add(m); return m; };
const ball = (g, r, x, y, z, mat, s = [1, 1, 1]) => { const m = new THREE.Mesh(new THREE.SphereGeometry(r, 24, 16), mat); m.position.set(x, y, z); m.scale.set(...s); g.add(m); return m; };
const plane = (g, w2, h2, x, y, z, mat, ry = 0) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w2, h2), mat); m.position.set(x, y, z); m.rotation.y = ry; g.add(m); return m; };
function spot(L, col, k, pos, tgt, ang = .6, size = 2048) {
  const s = new THREE.SpotLight(col, k / 10, 0, ang, .6, 0); s.position.set(...pos); s.target.position.set(...tgt);
  s.castShadow = true; s.shadow.mapSize.set(size, size); s.shadow.bias = -.0004; s.shadow.normalBias = .02; s.shadow.radius = 3; L.add(s); L.add(s.target); return s;
}
function shadows(g) {
  g.traverse(o => { if (!o.isMesh) return; if (o.material.isMeshLambertMaterial) o.receiveShadow = true;
    if (/Box|Cylinder|Sphere/.test(o.geometry.type) && !o.userData.noShadow) o.castShadow = true; });
}

// ---------------------------------------------------------------- textures
function wallTex() {                    // warm cream paint, a faint mottle
  const [c, g] = cvs(512, 512), R = rng(5); g.fillStyle = '#e2eef2'; g.fillRect(0, 0, 512, 512);
  g.globalAlpha = .035; for (let i = 0; i < 300; i++) { g.fillStyle = R() < .5 ? '#fff' : '#7090a0'; g.fillRect(R() * 512, R() * 512, 26, 26); } g.globalAlpha = 1; return ctex(c, [6, 2]);
}
function panelTex() {                   // the wainscoting: sage panels with a moulding
  const [c, g] = cvs(512, 256); g.fillStyle = '#9cc8a8'; g.fillRect(0, 0, 512, 256);
  for (let x = 16; x < 512; x += 128) { g.strokeStyle = '#7aa88a'; g.lineWidth = 8; g.strokeRect(x, 30, 96, 196); g.strokeStyle = '#c4e4cc'; g.lineWidth = 3; g.strokeRect(x + 6, 36, 84, 184); }
  return ctex(c, [7, 1]);
}
function runnerTex() {                  // a long striped runner rug
  const [c, g] = cvs(256, 512); g.fillStyle = '#3a8ab0'; g.fillRect(0, 0, 256, 512);
  g.fillStyle = '#f4e8c8'; g.fillRect(0, 0, 26, 512); g.fillRect(230, 0, 26, 512);
  g.fillStyle = '#f4c860'; g.fillRect(34, 0, 12, 512); g.fillRect(210, 0, 12, 512);
  g.fillStyle = 'rgba(255,240,210,.5)'; for (let y = 0; y < 512; y += 64) { g.beginPath(); g.moveTo(128, y + 8); g.lineTo(160, y + 32); g.lineTo(128, y + 56); g.lineTo(96, y + 32); g.closePath(); g.fill(); }
  return ctex(c, [1, 6]);
}
function skyTex(seed) {
  const [c, g] = cvs(256, 384), R = rng(seed), gr = g.createLinearGradient(0, 0, 0, 384); gr.addColorStop(0, '#74bef4'); gr.addColorStop(1, '#d8f0fc'); g.fillStyle = gr; g.fillRect(0, 0, 256, 384);
  g.fillStyle = '#ffffff'; for (let k = 0; k < 3; k++) { const x = R() * 256, y = 40 + R() * 160; for (const [dx, dy, r] of [[0, 0, 22], [24, -6, 28], [50, 2, 20]]) { g.beginPath(); g.arc(x + dx, y + dy, r, 0, 6.29); g.fill(); } }
  g.fillStyle = '#7ab85a'; g.beginPath(); g.ellipse(80, 400, 170, 80, 0, 0, 6.29); g.fill(); g.fillStyle = '#5aa04a'; g.beginPath(); g.ellipse(230, 410, 130, 90, 0, 0, 6.29); g.fill();
  g.fillStyle = '#4a8a3a'; for (const x of [40, 180]) { g.fillRect(x - 4, 290, 8, 40); g.beginPath(); g.arc(x, 280, 26, 0, 6.29); g.fill(); }
  return ctex(c);
}
function pictureTex(kind) {             // framed pictures, no words: a sailboat, a sunflower, a mountain
  const [c, g] = cvs(256, 320); const bg = ['#bfe4f4', '#f8e8b8', '#e8d8f4'][kind]; g.fillStyle = bg; g.fillRect(0, 0, 256, 320);
  if (kind === 0) { g.fillStyle = '#3a8ad8'; g.fillRect(0, 220, 256, 100); g.fillStyle = '#8a5a34'; g.beginPath(); g.moveTo(60, 220); g.lineTo(200, 220); g.lineTo(180, 245); g.lineTo(80, 245); g.fill();
    g.fillStyle = '#ffffff'; g.beginPath(); g.moveTo(130, 70); g.lineTo(130, 210); g.lineTo(70, 210); g.fill(); g.fillStyle = '#e8484a'; g.beginPath(); g.moveTo(136, 90); g.lineTo(136, 210); g.lineTo(190, 210); g.fill(); }
  else if (kind === 1) { g.strokeStyle = '#4a9a3a'; g.lineWidth = 10; g.beginPath(); g.moveTo(128, 300); g.lineTo(128, 150); g.stroke();
    g.fillStyle = '#f4c020'; for (let k = 0; k < 12; k++) { const a = k / 12 * 6.283; g.beginPath(); g.ellipse(128 + Math.cos(a) * 46, 130 + Math.sin(a) * 46, 26, 12, a, 0, 6.29); g.fill(); }
    g.fillStyle = '#6a4224'; g.beginPath(); g.arc(128, 130, 32, 0, 6.29); g.fill(); }
  else { g.fillStyle = '#7a8ab8'; g.beginPath(); g.moveTo(0, 260); g.lineTo(110, 90); g.lineTo(200, 230); g.lineTo(256, 180); g.lineTo(256, 320); g.lineTo(0, 320); g.fill();
    g.fillStyle = '#ffffff'; g.beginPath(); g.moveTo(110, 90); g.lineTo(140, 136); g.lineTo(80, 136); g.fill(); g.fillStyle = '#f49a4a'; g.beginPath(); g.arc(200, 70, 28, 0, 6.29); g.fill(); }
  g.strokeStyle = ['#c08a4a', '#3a3a48', '#f4f0e6'][kind]; g.lineWidth = 22; g.strokeRect(0, 0, 256, 320); return ctex(c);
}

// ---------------------------------------------------------------- the hallway (along z; Kyle walks toward +z)
const HW = 1.55, Z0 = -11, Z1 = 5, CEIL = 2.9;
const START = V(0, 0, -2.0);
function buildHall(scene) {
  const g = new THREE.Group(); scene.add(g);
  const len = Z1 - Z0, zc = (Z0 + Z1) / 2;
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(HW * 2 + .2, len), painted(woodTex({ base: '#e0b888', rep: [2, 9] }))); fl.rotation.x = -Math.PI / 2; fl.position.set(0, 0, zc); g.add(fl);
  const rn = new THREE.Mesh(new THREE.PlaneGeometry(1.0, len - 2), new THREE.MeshLambertMaterial({ map: runnerTex() })); rn.rotation.x = -Math.PI / 2; rn.position.set(0, .004, zc - .5); rn.userData.noShadow = true; g.add(rn);
  const wall = painted(wallTex()), pan = painted(panelTex());
  for (const s of [-1, 1]) {
    plane(g, len, CEIL, s * HW, CEIL / 2, zc, wall, -s * Math.PI / 2);
    plane(g, len, .92, s * (HW - .005), .46, zc, pan, -s * Math.PI / 2);
    box(g, .05, .06, len, s * (HW - .02), .94, zc, flat('#f8f4ec'));                    // the chair rail
    box(g, .04, .12, len, s * (HW - .02), .06, zc, flat('#f8f4ec'));                    // the skirting
    box(g, .06, .1, len, s * (HW - .03), CEIL - .05, zc, flat('#f8f4ec'));              // the cornice
  }
  plane(g, HW * 2, CEIL, 0, CEIL / 2, Z0, wall);                                          // the far wall, a tall window
  { const sky = plane(g, 1.2, 1.8, 0, 1.45, Z0 + .01, new THREE.MeshBasicMaterial({ map: skyTex(9), color: new THREE.Color(1.08, 1.08, 1.08) })); sky.userData.noShadow = true;
    box(g, 1.34, .08, .06, 0, 2.38, Z0 + .03, flat('#ffffff')); box(g, 1.34, .08, .06, 0, .52, Z0 + .03, flat('#ffffff')); box(g, .06, 1.8, .06, 0, 1.45, Z0 + .03, flat('#ffffff'));
    for (const s of [-1, 1]) { box(g, .08, 1.86, .06, s * .64, 1.45, Z0 + .03, flat('#ffffff')); box(g, .34, 2.1, .05, s * .86, 1.5, Z0 + .06, flat('#f08a8a')); } }
  box(g, HW * 2, .1, len, 0, CEIL + .05, zc, flat('#fbf6ee'));
  // the right wall: tall windows with the garden; the left wall: framed pictures and a console table
  for (const [i, z] of [[0, -8.2], [1, -5.0], [2, -1.6], [3, 1.8]]) {
    const sky = plane(g, 1.0, 1.6, HW - .01, 1.55, z, new THREE.MeshBasicMaterial({ map: skyTex(i + 1), color: new THREE.Color(1.08, 1.08, 1.08) }), -Math.PI / 2); sky.userData.noShadow = true;
    const tr = flat('#ffffff');
    box(g, .06, .08, 1.14, HW - .03, 2.39, z, tr); box(g, .12, .06, 1.2, HW - .06, .73, z, tr); box(g, .06, 1.6, .05, HW - .03, 1.55, z, tr); box(g, .06, .05, 1.0, HW - .03, 1.55, z, tr);
    for (const s of [-1, 1]) box(g, .06, 1.66, .07, HW - .03, 1.55, z + s * .54, tr);
  }
  for (const [k, z, w2, h2] of [[0, -6.6, .6, .75], [1, -3.4, .5, .62], [2, -.1, .62, .78], [0, 3.0, .5, .62]]) plane(g, w2, h2, -HW + .01, 1.62, z, new THREE.MeshLambertMaterial({ map: pictureTex(k) }), Math.PI / 2);
  box(g, .36, .05, 1.1, -HW + .2, .8, -4.9, flat('#b8784a')); for (const dz of [-.5, .5]) box(g, .04, .8, .04, -HW + .32, .4, -4.9 + dz, flat('#8a5a34'));
  cyl(g, .07, .05, .26, -HW + .2, .95, -4.7, flat('#5ab8c8'), [0, 0, 0], 16); for (const [dx, dy] of [[0, .14], [-.05, .1], [.05, .1]]) ball(g, .05, -HW + .2 + dx, .95 + dy + .08, -4.7, flat('#f4a8c8'));
  // plants in pots along both walls
  for (const [x, z, sc] of [[-HW + .28, -1.6, 1], [HW - .3, -3.3, .9], [-HW + .3, -8.0, 1.1], [HW - .3, .1, 1], [HW - .28, -6.6, .8], [-HW + .3, 1.9, .9]]) {
    cyl(g, .17 * sc, .13 * sc, .34 * sc, x, .17 * sc, z, flat('#d8704a'), [0, 0, 0], 16); box(g, .38 * sc, .04, .38 * sc, x, .35 * sc, z, flat('#c8603a'));
    for (let k = 0; k < 6; k++) { const a = k / 6 * 6.283; ball(g, .14 * sc, x + Math.cos(a) * .1 * sc, (.55 + (k % 2) * .14) * sc, z + Math.sin(a) * .1 * sc, flat(k % 2 ? '#4a9a5a' : '#5ab86a'), [.7, 1.6, .7]); }
  }
  // pendant lamps down the middle
  for (const z of [-8, -4.5, -1, 2.5]) { cyl(g, .008, .008, .45, 0, CEIL - .22, z, flat('#3a3a40'), [0, 0, 0], 6); cyl(g, .1, .22, .16, 0, CEIL - .5, z, flat('#f4c860'), [0, 0, 0], 20);
    const b = ball(g, .07, 0, CEIL - .58, z, new THREE.MeshBasicMaterial({ color: new THREE.Color(2.4, 2.1, 1.5) })); b.userData.noShadow = true; }
  // light: bright, high-key day
  const L = new THREE.Group(); scene.add(L);
  L.add(new THREE.HemisphereLight('#fffaf4', '#d8d4cc', 1.8));
  dyn.key = spot(L, '#fff2dc', 19, [1.0, 2.8, 3.6], [0, .7, -2.0], .95);
  spot(L, '#dcecff', 9, [-1.2, 2.6, 2.0], [0, .9, -2.0], .8, 1024);
  spot(L, '#ffe8c0', 10, [0, 2.7, -6], [0, .8, 0], .9, 1024);
  shadows(g);
}

// ---------------------------------------------------------------- CAST: Kyle (a man: red shirt with a collar, jeans, white sneakers, curly hair)
export const LOOK = {
  kyle: { bodyW: 188, limb: 15, collar: true, cloth: '#d8343a', pocket: true, hairStyle: 'crop', hairColor: '#2a1a14', height: 1.78,
    pants: '#3a5ab8', shoes: '#ffffff', shoeSole: '#c8ccd8' },
};

// ---------------------------------------------------------------- TIMING
function timing() {
  return {
    s1: W('Step'), left: W('Left'), s2: W('Step', 2), right: W('Right'), s3: W('Step', 3), keep: W('Keep'),
    con: W('Congratulations'), yr: W("You're"), send: W('Send'), what: W('For'), sub: W('subscribe'),
    stompL: W('Left') + .58, stompR: W('Right') + .5,
  };
}
const WALK = { speed: .95, cad: 2.0 };          // m/s, steps per second (each leg)
// where Kyle stands (z) at time t: still until "Keep", walks until "Congratulations", still, walks again on "You're", stops before "Send"
function kyleZ(t) {
  const T = T_, z0 = START.z, a0 = T.keep - .05, a1 = T.con - .12, b0 = T.yr - .05, b1 = T.send - .25;
  const d1 = lin(t, a0, a1) * (a1 - a0) * WALK.speed, d2 = lin(t, b0, b1) * (b1 - b0) * WALK.speed;
  return z0 + d1 + d2;
}
const walkingAt = t => (t > T_.keep - .05 && t < T_.con - .12) || (t > T_.yr - .05 && t < T_.send - .25);

// ---------------------------------------------------------------- CAMERA (every key pinned to a word)
function cameraPath() {
  const T = T_, zA = kyleZ(T.con), zB = kyleZ(T.send);
  const keys = [
    // HOOK "How to walk.": a grown man balancing in a hallway like it's a tightrope — push in
    { t: 0, pos: [.2, 1.3, 1.5], look: [0, 1.0, -2.2], fov: 52, creep: .5, drift: .02 },
    // "Step 1." low, his legs (head in frame) from his right; "Left foot." the huge high knee
    { t: T.s1 - .1, move: 'cut', pos: [.5, .55, .55], look: [-.05, .9, -2.0], fov: 52, creep: .3 },
    // "Step 2." the mirror angle; "Right foot."
    { t: T.s2 - .1, move: 'cut', pos: [-.5, .55, .55], look: [.05, .9, -2.0], fov: 52, creep: .3 },
    // "Step 3. Keep doing that.": the whole hallway — he walks toward us, the camera backs up with him
    { t: T.s3 - .1, move: 'cut', pos: [0, 1.35, 2.2], look: [0, 1.0, -3.0], fov: 54, creep: .2 },
    { t: T.keep, dur: T.con - T.keep - .1, move: 'glide', pos: [0, 1.25, 2.6], look: [0, 1.0, -2.5], fov: 50 },
    // "Congratulations!": cut in, he jumps — confetti
    { t: T.con - .1, move: 'cut', pos: [.15, 1.3, zA + 2.0], look: [0, 1.25, zA], fov: 50, creep: .3 },
    // "You're walking!": low tracking in front of him, the proud strut
    { t: T.yr - .1, move: 'cut', pos: [-.2, .85, zA + 2.1], look: [0, 1.15, zA], fov: 52 },
    { t: T.yr, dur: T.send - T.yr - .2, move: 'glide', pos: [-.2, .85, zB + 2.1], look: [0, 1.15, zB], fov: 52 },
    // "Send this to your friend...": close, he points at you
    { t: T.send - .1, move: 'cut', pos: [.22, 1.38, zB + 2.5], look: [.1, 1.25, zB], fov: 50, creep: .3 },
    // "For more advanced life skills... subscribe.": medium, room above him for the subscribe button
    { t: T.what - .1, move: 'cut', pos: [.25, 1.25, zB + 2.4], look: [0, 1.32, zB], fov: 54, creep: .25 },
  ];
  const cp = new CamPath(keys, { fps: FPS });
  cp.kick(T.stompL, .35); cp.kick(T.stompR, .35); cp.kick(T.con + .15, .5);
  return cp;
}

// ---------------------------------------------------------------- SETUP
export async function setup(ctx) {
  C = ctx; W = wordTimes(ctx.words); T_ = timing();
  DUR = Math.ceil((ctx.words[ctx.words.length - 1].end + 1.0) * FPS) / FPS;
  const { scene } = ctx;
  scene.background = new THREE.Color('#e2eef2');
  buildHall(scene);
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, scene);
  dyn.dust = new Smoke(scene, { color: '#f4ecdc', maxPoints: 120, H: ctx.H });
  dyn.sparkle = new Smoke(scene, { color: '#ffe680', maxPoints: 160, H: ctx.H, additive: true });
  dyn.cam = cameraPath();
  if (COVER) buildCover(scene);
  toonify(scene);
}

// ---------------------------------------------------------------- helpers: eased poses with a little overshoot
const backOut = x => { const c = 1.6; x = Math.min(1, Math.max(0, x)) - 1; return 1 + (c + 1) * x * x * x + c * x * x; };
function poseAt(t, keys, dur = .24) {
  let i = 0; while (i + 1 < keys.length && keys[i + 1][0] <= t) i++;
  const [t0, P] = keys[i]; if (i === 0 || t >= t0 + dur) return P;
  const Q = keys[i - 1][1], e = backOut((t - t0) / dur); return P.map((v, j) => Q[j] + (v - Q[j]) * e);
}
const valAt = (t, keys, dur = .24) => poseAt(t, keys.map(([a, v]) => [a, [v]]), dur)[0];

// ---------------------------------------------------------------- PER FRAME
// ---------------------------------------------------------------- COVER (?cover=1): Kyle mid-step in a panic over numbered footprints
function printTex(col, n) {
  const [c, g] = cvs(256, 512); g.fillStyle = col; g.strokeStyle = '#ffffff'; g.lineWidth = 18;
  // a shoe sole, toes toward the camera (the way he walks): a wide ball, a waist, a heel with its gap line
  g.save(); g.translate(0, 512); g.scale(1, -1);
  g.beginPath(); g.moveTo(128, 14); g.bezierCurveTo(240, 14, 246, 190, 206, 330); g.bezierCurveTo(212, 420, 214, 498, 128, 498); g.bezierCurveTo(42, 498, 44, 420, 50, 330); g.bezierCurveTo(10, 190, 16, 14, 128, 14); g.closePath(); g.fill(); g.stroke();
  g.lineWidth = 14; g.beginPath(); g.moveTo(50, 372); g.lineTo(206, 372); g.stroke(); g.restore();
  g.fillStyle = '#ffffff'; g.font = '800 190px Poppins'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(n, 128, 330); return ctex(c);
}
function buildCover(scene) {
  scene.traverse(o => { if (o.isMesh && Math.abs(o.position.x) < .01 && o.position.y > 2 && o.position.y < 2.88 && o.position.z > -9) o.visible = false;   // no lamps behind the title
    if (o.isMesh && o.position.x < -.9 && o.position.y < 1.3 && Math.abs(o.position.z + 8) < .4) o.visible = false; });   // no plant behind his hand
  for (const [x, z, col, n] of [[.28, -1.95, '#1f8fff', '1'], [-.23, -1.62, '#ff3b3b', '2'], [.28, -.9, '#1f8fff', '3']]) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(.27, .74), new THREE.MeshBasicMaterial({ map: printTex(col, n), transparent: true })); m.rotation.x = -Math.PI / 2; m.position.set(x, .012, z); m.userData.noShadow = true; scene.add(m); }
}
function coverFrame(cam) {
  cam.position.set(0, 2.25, 1.45); cam.fov = 50; cam.lookAt(0, 1.36, -2.2); cam.updateProjectionMatrix();
  for (const s of [dyn.dust, dyn.sparkle]) { s.wisps.length = 0; s.update(0); }
  const K = cast.kyle; K.show(); K.place(.12, .07, -2.2, cam, [1, 1, 1], 1.06);
  K.draw({ shade: '#e6e4ee', lit: -1, rim: RIM, expr: 'surprised', brow: 1, sweat: 1, gazeY: 0, lookY: 0, look: .1, tilt: 9, lean: -9, knee: [0, 1], bob: -14, armL: [138, 12], armR: [112, -22] });
  K.castFrom(dyn.key.position);
  return { ...REF_LOOK, inkWidth: 1.6, captions: false };
}
function coverOverlay(g, Wd, Ht) {
  const sc = Wd / 1080; g.save(); g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round';
  const line = (txt, size, y, col) => { g.font = `800 ${size * sc}px Poppins`; g.strokeStyle = '#000000'; g.lineWidth = 34 * sc; g.strokeText(txt, Wd / 2, y * sc + 8 * sc); g.strokeText(txt, Wd / 2, y * sc); g.fillStyle = col; g.fillText(txt, Wd / 2, y * sc); };
  line('HOW TO', 180, 215, '#ffffff'); line('WALK', 300, 445, '#ffd23a');
  g.restore();
}

export function frame(t, ctx) {
  if (COVER) return coverFrame(ctx.cam);
  const { cam } = ctx, T = T_;
  const cp = dyn.cam.apply(cam, t);
  ctx.scene.fog = null;
  const look = { ...REF_LOOK, inkWidth: 1.45 };
  for (const s of [dyn.dust, dyn.sparkle]) s.wisps.length = 0;
  const bl = (seed, ...sw) => blinkAt(t, seed, sw, FPS);

  const z = kyleZ(t), walk = walkingAt(t), ph = t * Math.PI * 2 * WALK.cad / 2;
  const stepBob = walk ? -Math.abs(Math.sin(ph)) * 10 : 0, sw = walk ? Math.sin(ph) : 0;
  // the two big lifts: up with anticipation, a wobble at the top, then the stomp
  const kneeK = (t0, t1) => t < t0 - .12 ? 0 : t < t0 ? -.08 * ramp(t, t0 - .12, t0) : t < t1 - .1 ? Math.min(1, backOut((t - t0) / .3)) : t < t1 ? lerp(1, 0, S((t - t1 + .1) / .1)) : 0;
  const kL = kneeK(T.right, T.stompR), kR = kneeK(T.left, T.stompL);        // his left foot = screen right (he faces us)
  const wob = (kL > .5 || kR > .5) ? Math.sin(t * 13) * 3.5 : 0;
  // the hook: arms out, balancing, wobbling, looking down at his feet
  const hook = t < T.s1 - .1, conJ = t >= T.con - .05 && t < T.yr - .1, dj = conJ ? Math.max(0, Math.sin(Math.min(1, (t - T.con + .05) / .45) * Math.PI)) : 0;
  let p;
  if (hook) {
    const w = Math.sin(t * 5.5);
    p = { expr: 'worried', gazeY: -.8, lookY: -.45, look: w * .15, brow: .8, sweat: 1, lean: w * 6, tilt: -w * 5, armL: [100 + w * 14, 10], armR: [100 - w * 14, 10], bob: Math.abs(w) * 4 };
  } else if (t < T.s3 - .1) {
    const lifting = kL > .05 || kR > .05;
    p = { expr: lifting ? 'focused' : 'neutral', gazeY: lifting ? -.6 : 0, lookY: lifting ? -.3 : 0, look: kR > .05 ? .2 : kL > .05 ? -.2 : 0, brow: lifting ? .7 : 0,
      knee: [kL, kR], lean: (kR - kL) * -5 + wob, tilt: wob * .6, bob: -(kL + kR) * 22,
      armL: poseAt(t, [[0, [14, 10]], [T.left, [70, 30]], [T.stompL, [14, 10]], [T.right, [55, 40]], [T.stompR, [14, 10]]]),
      armR: poseAt(t, [[0, [14, 10]], [T.left, [55, 40]], [T.stompL, [14, 10]], [T.right, [70, 30]], [T.stompR, [14, 10]]]) };
  } else if (t < T.con - .05) {
    p = { expr: walk ? 'focused' : 'neutral', look: 0, gazeY: walk ? -.2 : 0, step: walk ? ph : undefined, stepFront: true, bob: stepBob,
      armL: [14 + sw * 7, 8 - sw * 6], armR: [14 - sw * 7, 8 + sw * 6], brow: walk ? .3 : 0 };
  } else if (conJ) {
    p = { expr: 'grin', look: 0, armL: poseAt(t, [[0, [14, 10]], [T.con - .05, [140, 5]]], .2), armR: poseAt(t, [[0, [14, 10]], [T.con - .05, [140, 5]]], .2), bob: (t < T.con + .05 ? 14 * ramp(t, T.con - .1, T.con) : -dj * 46), brow: .6 };
  } else if (t < T.send - .1) {
    p = { expr: 'proud', look: 0, step: walk ? ph : undefined, stepFront: true, bob: stepBob, lean: sw * 2.5,
      armL: [16 + sw * 8, 10 - sw * 8], armR: [16 - sw * 8, 10 + sw * 8], brow: .3 };
  } else if (t < T.what - .1) {
    p = { expr: 'smug', look: 0, gazeX: 0, wink: t > T.send + .45 && t < T.send + .85 ? 1 : 0,
      armR: poseAt(t, [[0, [20, 10]], [T.send - .05, [92, -4]]]), armL: [14, 10], lean: -2, tilt: 4 };
  } else if (t < T.sub - .5) {
    p = { expr: 'smug', look: 0, gazeX: 0, gazeY: 0, lookY: 0, brow: .6,
      armR: poseAt(t, [[0, [92, -4]], [T.what - .05, [30, -110]]]), armL: [30, -60], tilt: -6 };
  } else {
    const wave = Math.sin((t - T.sub) * 11);
    p = { expr: 'grin', look: .15, gazeX: .3, gazeY: .8, lookY: .3, brow: .5,
      armR: poseAt(t, [[0, [30, -110]], [T.sub - .5, [150 + wave * 10, 20]]]), armL: [16, 10], bob: Math.abs(wave) * -5 };
  }
  const breath = Math.sin(t * 2.5) * 3;
  const K = cast.kyle; K.show(); K.place(START.x, 0, z, cam, [1, 1, 1], 1);
  K.draw({ shade: '#e6e4ee', lit: -1, rim: RIM, blink: bl(3, T.s1, T.s3, T.con, T.send + .4, T.what), ...p, bob: (p.bob || 0) + breath, lean: (p.lean || 0) + Math.sin(t * 1.1) * 1.2, tilt: (p.tilt || 0) + Math.sin(t * .8) * 1.8 });
  K.castFrom(dyn.key.position);

  // dust puffs at each stomp and at the landing of the jump
  for (const [t0, sx] of [[T.stompL, .18], [T.stompR, -.18], [T.con + .42, 0]]) {
    const d = t - t0; if (d < 0 || d > .7) continue;
    dyn.dust.wisps.push({ n: 14, size: .08, alpha: .8 * (1 - d / .7), speed: 1, seed: 5 + t0, path: (u, tt, i) => { const a = (i / 14) * 6.283; return [START.x + sx + Math.cos(a) * (.1 + d * .7), .04 + d * .25 * (i % 3) / 3, z + Math.sin(a) * (.08 + d * .3)]; } });
  }
  if (conJ) dyn.sparkle.wisps.push({ n: 22, size: .05, alpha: .9, speed: .5, seed: 3, path: (u, tt, i) => { const a = i * 2.4 + tt * 2; return [Math.cos(a) * (.55 + u * .2), .6 + ((i * .37 + u) % 1) * 1.4, z + Math.sin(a) * .2 + .1]; } });
  for (const s of [dyn.dust, dyn.sparkle]) s.update(t);

  // marks for the overlay: his feet (the rings), the top of his head (the bubble)
  dyn.feet = [K.toWorld(-60, 990), K.toWorld(60, 990)];
  dyn.headTop = K.toWorld(0, 0);
  const f = cam.position.distanceTo(V(0, 1.1, z));
  Object.assign(look, { focus: f, coc: 2.2, range: 2.8 });
  return look;
}

// ---------------------------------------------------------------- 2D overlay: graphics only
const proj = (p, Wd, Ht) => { if (!p) return null; const v = p.clone().project(C.cam); return v.z > 1 ? null : [(v.x + 1) / 2 * Wd, (1 - v.y) / 2 * Ht]; };
function confetti(g, t, t0, Wd, Ht, sc) {
  if (t < t0) return; const R = rng(77), cols = ['#e8484a', '#f4c040', '#3aa8d8', '#6ac05a', '#e87ab0', '#ffffff'];
  for (let i = 0; i < 140; i++) { const x0 = R() * Wd, vx = (R() - .5) * 300 * sc, vy = -(R() * 900 + 400) * sc, sp = R() * 10, col = cols[i % 6], d = t - t0 - R() * .25; if (d < 0) continue;
    const x = x0 + Math.sin(d * 3 + i) * 40 * sc + vx * d * .3, y = -40 * sc - R() * 200 * sc * 0 + (520 + (i % 7) * 70) * sc * d; if (y > Ht + 40) continue;
    g.save(); g.translate(x, y); g.rotate(sp * d * 3 + i); g.scale(1, Math.cos(d * 9 + i)); g.fillStyle = col; g.fillRect(-9 * sc, -5 * sc, 18 * sc, 10 * sc); g.restore(); }
}
// a glowing ring on the floor under the lifted foot, an arrow up from it
function footRing(g, at, col, k, t, sc) {
  if (!at || k <= 0) return; const [x, y] = at, r = 70 * sc * (1 + (1 - k) * .3);
  g.save(); g.globalAlpha = Math.min(1, k * 1.5);
  g.strokeStyle = col; g.lineWidth = 12 * sc; g.shadowColor = col; g.shadowBlur = 24 * sc; g.beginPath(); g.ellipse(x, y, r, r * .32, 0, 0, 6.29); g.stroke();
  g.shadowBlur = 0; const ay = y - 60 * sc - Math.sin(t * 9) * 10 * sc;
  g.fillStyle = col; g.strokeStyle = '#2a1a2c'; g.lineWidth = 5 * sc; g.beginPath();
  g.moveTo(x, ay - 70 * sc); g.lineTo(x + 34 * sc, ay - 30 * sc); g.lineTo(x + 13 * sc, ay - 30 * sc); g.lineTo(x + 13 * sc, ay); g.lineTo(x - 13 * sc, ay); g.lineTo(x - 13 * sc, ay - 30 * sc); g.lineTo(x - 34 * sc, ay - 30 * sc); g.closePath(); g.fill(); g.stroke();
  g.restore();
}
function bicycle(g, x, y, s) {
  g.save(); g.translate(x, y); g.strokeStyle = '#2a1a2c'; g.lineWidth = 7 * s; g.lineCap = 'round'; g.lineJoin = 'round';
  for (const dx of [-46, 46]) { g.fillStyle = '#ffffff'; g.beginPath(); g.arc(dx * s, 14 * s, 30 * s, 0, 6.29); g.fill(); g.stroke(); }
  g.strokeStyle = '#e8484a'; g.lineWidth = 8 * s; g.beginPath(); g.moveTo(-46 * s, 14 * s); g.lineTo(-10 * s, -26 * s); g.lineTo(30 * s, -26 * s); g.lineTo(46 * s, 14 * s); g.moveTo(-10 * s, -26 * s); g.lineTo(4 * s, 14 * s); g.lineTo(30 * s, -26 * s); g.stroke();
  g.strokeStyle = '#2a1a2c'; g.lineWidth = 7 * s; g.beginPath(); g.moveTo(-16 * s, -34 * s); g.lineTo(-2 * s, -34 * s); g.moveTo(30 * s, -26 * s); g.lineTo(26 * s, -42 * s); g.lineTo(38 * s, -44 * s); g.stroke();
  g.restore();
}
export function overlay(g, t, ctx) {
  if (COVER) return coverOverlay(g, ctx.W, ctx.H);
  const { W: Wd, H: Ht } = ctx, sc = Wd / 1080, T = T_;
  // the foot rings (blue = his left foot, red = his right foot)
  const kin = (t0, t1) => t >= t0 - .05 && t < t1 + .25 ? Math.min(1, (t - t0 + .05) / .15) * (t > t1 ? 1 - (t - t1) / .25 : 1) : 0;
  if (dyn.feet) { footRing(g, proj(dyn.feet[1], Wd, Ht), '#4ab4ff', kin(T.left, T.stompL), t, sc); footRing(g, proj(dyn.feet[0], Wd, Ht), '#ff5a5a', kin(T.right, T.stompR), t, sc); }
  confetti(g, t, T.con - .05, Wd, Ht, sc);
  // the thought bubble over his head: a bicycle (what's next?)
  const bIn = 0, bOut = 1;          // (the thought bubble was cut, the user, Dec 2026)
  if (bIn > 0 && bOut < 1 && dyn.headTop) {
    const h = proj(dyn.headTop, Wd, Ht); if (h) {
      const k = backOut(bIn) * (1 - bOut) * 1.45, bx = h[0] + 200 * sc, by = Math.max(330 * sc, h[1] - 150 * sc);
      g.save(); g.fillStyle = '#ffffff'; g.strokeStyle = '#2a1a2c'; g.lineWidth = 7 * sc;
      for (const [dx, dy, r] of [[-150, 130, 14], [-105, 85, 22]]) { g.beginPath(); g.arc(bx + dx * sc, by + dy * sc, r * sc * k, 0, 6.29); g.fill(); g.stroke(); }
      g.beginPath(); for (let i = 0; i < 9; i++) { const a = i / 9 * 6.283; g.arc(bx + Math.cos(a) * 110 * sc * k, by - 50 * sc + Math.sin(a) * 72 * sc * k, 36 * sc * k, 0, 6.29); } g.fill();
      g.beginPath(); g.ellipse(bx, by - 50 * sc, 120 * sc * k, 82 * sc * k, 0, 0, 6.29); g.fill(); g.stroke();
      g.beginPath(); for (let i = 0; i < 9; i++) { const a = i / 9 * 6.283; g.arc(bx + Math.cos(a) * 110 * sc * k, by - 50 * sc + Math.sin(a) * 72 * sc * k, 30 * sc * k, 0, 6.29); } g.fill();
      if (k > .5) bicycle(g, bx, by - 50 * sc + Math.sin(t * 6) * 4 * sc, sc * k);
      g.restore();
    }
  }
  // the subscribe button: pops in on "Subscribe", a cartoon hand taps it, it turns grey with a tick, the bell rings
  if (t >= T.sub - .55) {
    const k = t - (T.sub - .55), sIn = backOut(k / .3), tap = T.sub + .15, done = t >= tap, dt = t - tap;
    const press = dt >= 0 && dt < .16 ? 1 - Math.abs(dt / .08 - 1) : 0;
    const bw = 470 * sc * sIn, bh = 140 * sc * sIn * (1 - press * .12), bx = Wd / 2, by = Ht * .14;
    g.save(); g.translate(bx, by);
    g.fillStyle = 'rgba(20,10,30,.3)'; g.beginPath(); g.roundRect(-bw / 2 + 8 * sc, -bh / 2 + 12 * sc, bw, bh, bh / 2); g.fill();
    g.fillStyle = done ? '#8a8a96' : '#e8283a'; g.strokeStyle = '#2a1a2c'; g.lineWidth = 7 * sc; g.beginPath(); g.roundRect(-bw / 2, -bh / 2, bw, bh, bh / 2); g.fill(); g.stroke();
    const ring = done ? Math.sin(dt * 30) * .45 * Math.exp(-dt * 3) : 0, br = bh * .32;
    g.save(); g.translate(-bw * .18, 0); g.rotate(ring); g.fillStyle = '#ffffff'; g.strokeStyle = '#2a1a2c'; g.lineWidth = 4 * sc;
    g.beginPath(); g.moveTo(-br, br * .6); g.quadraticCurveTo(-br * .9, -br * 1.1, 0, -br * 1.1); g.quadraticCurveTo(br * .9, -br * 1.1, br, br * .6); g.closePath(); g.fill(); g.stroke();
    g.beginPath(); g.arc(0, br * .8, br * .25, 0, 6.29); g.fill(); g.stroke(); g.restore();
    if (done) { g.strokeStyle = '#ffffff'; g.lineWidth = 5 * sc; for (const a0 of [-.6, Math.PI - .6]) { g.beginPath(); g.arc(-bw * .18, 0, br * 1.6, a0, a0 + 1.2); g.stroke(); } }
    g.fillStyle = '#ffffff'; g.strokeStyle = '#2a1a2c'; g.lineWidth = 4 * sc; g.beginPath(); g.arc(bw * .2, 0, bh * .3, 0, 6.29); g.fill(); g.stroke();
    g.strokeStyle = done ? '#2aa84a' : '#e8283a'; g.lineWidth = 10 * sc; g.lineCap = 'round'; g.beginPath();
    if (done) { g.moveTo(bw * .2 - bh * .14, 0); g.lineTo(bw * .2 - bh * .03, bh * .11); g.lineTo(bw * .2 + bh * .16, -bh * .12); }
    else { g.moveTo(bw * .2 - bh * .15, 0); g.lineTo(bw * .2 + bh * .15, 0); g.moveTo(bw * .2, -bh * .15); g.lineTo(bw * .2, bh * .15); }
    g.stroke(); g.restore();
    if (done && dt < .5) { g.save(); g.globalAlpha = 1 - dt / .5; g.fillStyle = '#ffe24a'; for (let i = 0; i < 10; i++) { const a = i / 10 * 6.283, r = (60 + dt * 500) * sc; g.beginPath(); g.arc(bx + Math.cos(a) * r * 1.6, by + Math.sin(a) * r * .7, 9 * sc, 0, 6.29); g.fill(); } g.restore(); }
    const hin = ramp(t, tap - .35, tap - .02), hout = ramp(t, tap + .35, tap + .7), hp = hin * (1 - hout);
    if (hp > 0) { const hx = lerp(Wd * 1.1, bx + bw * .2 + 20 * sc, hp), hy = lerp(Ht * .4, by + 40 * sc, hp) + press * 14 * sc;
      g.save(); g.translate(hx, hy); g.rotate(-.5); g.fillStyle = '#ffffff'; g.strokeStyle = '#2a1a2c'; g.lineWidth = 6 * sc;
      g.beginPath(); g.roundRect(-14 * sc, -70 * sc, 28 * sc, 80 * sc, 14 * sc); g.fill(); g.stroke();
      g.beginPath(); g.roundRect(-34 * sc, -4 * sc, 76 * sc, 74 * sc, 26 * sc); g.fill(); g.stroke();
      g.fillStyle = '#e8b84a'; g.beginPath(); g.roundRect(-38 * sc, 62 * sc, 84 * sc, 26 * sc, 8 * sc); g.fill(); g.stroke(); g.restore(); }
  }
}
