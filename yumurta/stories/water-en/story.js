// How to drink water (English) — a remake, beat for beat, of a deadpan stickman "tutorial" Short (the user's upload), in
// the egg-head style with the bright reference look (toonify + REF_LOOK). The narration is word for word the same.
// One set: a bright kitchen (mint walls, white tiles, a counter with a sink and a tap, a window, a fridge, a plant).
// The hero wears a T-shirt that says EXPERT (the user's idea, Dec 2026). Only the caption is text on screen; the gulp
// travelling down his throat and the confetti are graphics.
// Beats: the title (wide) / Step one: Find a glass (he holds it up) / Step two: Fill it (glass under the tap, water rises)
// / Step three: Lift it to your mouth (close-up) / Step four: Tip it slightly (it tilts, the water drains) / Step five:
// Swallow (the gulp) / Step six: Put the glass down (empty, on the counter) / Congratulations, you are hydrated (confetti).
// Every cue is pinned to a word of voice/words.json: W('word', n).
import * as THREE from 'three';
import { stoneTex, woodTex, painted, flat, rng, shade } from '/engine/src/paint.js';
import { Toon, Arm3D, blinkAt } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { Smoke } from '/engine/src/fx.js';
import { toonify, REF_LOOK } from '/engine/src/toonworld.js';

export const NAME = 'water-en';
export const FPS = 30;
export let DUR = 22;
export const CUES = [];
export const CAPTION = { font: '"Poppins", "Arial Black", sans-serif', size: 60, weight: 800, stroke: .13, shadow: .25, y: .7, mode: 'phrase', maxChars: 22 };

const S = smoother;
const ramp = (t, a, b) => S((t - a) / (b - a));
const lin = (t, a, b) => Math.max(0, Math.min(1, (t - a) / (b - a)));
const lerp = (a, b, k) => a + (b - a) * k;
const V = (...a) => new THREE.Vector3(...a);
const RIM = { color: '#ffd8a0', a: .75, w: .36 };

let C, W;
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
function tileTex() {                    // white square tiles, pale grout
  const [c, g] = cvs(256, 256); g.fillStyle = '#f6f4ee'; g.fillRect(0, 0, 256, 256); g.strokeStyle = '#cfd6d4'; g.lineWidth = 6;
  for (let k = 0; k <= 256; k += 64) { g.beginPath(); g.moveTo(k, 0); g.lineTo(k, 256); g.stroke(); g.beginPath(); g.moveTo(0, k); g.lineTo(256, k); g.stroke(); }
  return ctex(c, [8, 2]);
}
function wallTex() {                    // pale mint paint with a faint texture
  const [c, g] = cvs(512, 512), R = rng(3); g.fillStyle = '#bfe4d6'; g.fillRect(0, 0, 512, 512);
  g.globalAlpha = .03; for (let i = 0; i < 300; i++) { g.fillStyle = R() < .5 ? '#fff' : '#000'; g.fillRect(R() * 512, R() * 512, 24, 24); } g.globalAlpha = 1; return ctex(c, [4, 2]);
}
function skyTex() {
  const [c, g] = cvs(256, 256), gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, '#7ec4f4'); gr.addColorStop(1, '#d8f0fc'); g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  g.fillStyle = '#ffffff'; for (const [x, y, r] of [[60, 70, 26], [90, 64, 32], [120, 74, 22], [190, 120, 20], [214, 114, 26]]) { g.beginPath(); g.arc(x, y, r, 0, 6.29); g.fill(); }
  g.fillStyle = '#7ab85a'; g.beginPath(); g.ellipse(80, 262, 150, 60, 0, 0, 6.29); g.fill(); g.fillStyle = '#5aa04a'; g.beginPath(); g.ellipse(220, 270, 120, 70, 0, 0, 6.29); g.fill(); return ctex(c);
}
function fruitPicTex() {                // a small framed picture: a lemon and a pear
  const [c, g] = cvs(256, 320); g.fillStyle = '#fbf3dc'; g.fillRect(0, 0, 256, 320);
  g.fillStyle = '#f4d040'; g.strokeStyle = '#3a2a2a'; g.lineWidth = 6; g.beginPath(); g.ellipse(95, 190, 60, 44, -.3, 0, 6.29); g.fill(); g.stroke();
  g.fillStyle = '#9ac850'; g.beginPath(); g.ellipse(170, 160, 42, 60, .2, 0, 6.29); g.fill(); g.stroke(); g.fillStyle = '#5a8a2a'; g.fillRect(166, 92, 8, 22); return ctex(c);
}

// ---------------------------------------------------------------- the kitchen
const BACKZ = -2.2, CTR = { x0: .32, x1: 2.6, z: -1.55, d: .62, top: .92 };
const TAP = V(.82, 1.27, -1.62), G0 = V(.82, CTR.top + .005, -1.47), G1 = V(.5, CTR.top + .005, -1.42);
const HERO = V(0, 0, -1.05);
function buildKitchen(scene) {
  const g = new THREE.Group(); scene.add(g);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(10, 9), painted(woodTex({ base: '#d8a870', rep: [6, 5] }))); fl.rotation.x = -Math.PI / 2; fl.position.set(0, 0, .8); g.add(fl);
  const wall = painted(wallTex());
  plane(g, 10, 3, 0, 1.5, BACKZ, wall); plane(g, 9, 3, -3.4, 1.5, .8, wall, Math.PI / 2); plane(g, 9, 3, 3.4, 1.5, .8, wall, -Math.PI / 2);
  box(g, 10, .12, .05, 0, .06, BACKZ + .03, flat('#f4f0e6'));
  plane(g, CTR.x1 - CTR.x0 + .1, .62, (CTR.x0 + CTR.x1) / 2, CTR.top + .31, BACKZ + .02, painted(tileTex()));               // the tiled splashback
  // the counter: cabinets (butter yellow doors), a wooden worktop, the sink and the tap
  const cx = (CTR.x0 + CTR.x1) / 2, cw = CTR.x1 - CTR.x0;
  box(g, cw, CTR.top - .06, CTR.d, cx, (CTR.top - .06) / 2, CTR.z, flat('#f6eed8'));
  for (let k = 0; k < 4; k++) { const dx = CTR.x0 + .3 + k * .56; box(g, .5, .7, .02, dx, .42, CTR.z + CTR.d / 2 + .005, flat('#f4cf5a')); box(g, .12, .025, .03, dx, .7, CTR.z + CTR.d / 2 + .02, flat('#8a6a4a')); }
  box(g, cw + .06, .06, CTR.d + .04, cx, CTR.top - .03, CTR.z, flat('#b8844a'));
  box(g, .5, .02, .36, TAP.x, CTR.top + .002, CTR.z, flat('#c8d0d8'));                                                       // the sink rim
  cyl(g, .025, .03, .32, TAP.x, CTR.top + .16, TAP.z - .12, flat('#b8c4cc'), [0, 0, 0], 12);
  cyl(g, .022, .022, .18, TAP.x, TAP.y + .03, TAP.z - .03, flat('#b8c4cc'), [Math.PI / 2, 0, 0], 12);
  cyl(g, .02, .02, .05, TAP.x, TAP.y, TAP.z + .05, flat('#b8c4cc'), [0, 0, 0], 12);
  box(g, .06, .03, .03, TAP.x + .06, TAP.y + .12, TAP.z - .12, flat('#e8484a'));
  // the water stream (shown while filling)
  dyn.stream = cyl(g, .012, .014, 1, TAP.x, 0, TAP.z + .05, new THREE.MeshBasicMaterial({ color: '#8fd0ff', transparent: true, opacity: .85 }), [0, 0, 0], 10); dyn.stream.userData.noShadow = true; dyn.stream.visible = false;
  // upper cabinets, a dish rack with plates, a fruit bowl, a kettle
  for (let k = 0; k < 3; k++) box(g, .62, .6, .34, CTR.x0 + .55 + k * .72 + (k > 0 ? .25 : 0), 2.15, BACKZ + .17, flat('#f4cf5a'));
  box(g, .26, .2, .2, 1.5, CTR.top + .1, -1.55, flat('#e8484a')); cyl(g, .03, .03, .1, 1.62, CTR.top + .18, -1.55, flat('#e8484a'), [0, 0, 1.2], 8);
  cyl(g, .16, .1, .09, 2.15, CTR.top + .05, -1.5, flat('#5ab8c8'), [0, 0, 0], 20);
  for (const [x, col] of [[2.08, '#f4d040'], [2.2, '#e86a3a'], [2.14, '#8ac850']]) ball(g, .055, x, CTR.top + .13, -1.5 + (x - 2.14) * .5, flat(col));
  // the window with the sky, a striped curtain, a plant on the sill
  const wx = -1.2, wy = 1.75;
  box(g, 1.1, 1.0, .06, wx, wy, BACKZ + .02, flat('#ffffff'));
  const sky = plane(g, .96, .86, wx, wy, BACKZ + .06, new THREE.MeshBasicMaterial({ map: skyTex() })); sky.userData.noShadow = true;
  box(g, .04, .86, .03, wx, wy, BACKZ + .08, flat('#ffffff')); box(g, .96, .04, .03, wx, wy, BACKZ + .08, flat('#ffffff'));
  box(g, 1.2, .05, .16, wx, wy - .52, BACKZ + .1, flat('#ffffff'));
  for (const s of [-1, 1]) box(g, .3, 1.15, .04, wx + s * .7, wy + .02, BACKZ + .1, flat('#f08a8a'));
  cyl(g, .07, .05, .12, wx + .3, wy - .44, BACKZ + .12, flat('#d8704a'), [0, 0, 0], 12); ball(g, .1, wx + .3, wy - .31, BACKZ + .12, flat('#5a9a5a'), [1, 1.3, 1]);
  // a tall fridge (sky blue) on the left with a magnet, a picture, a big plant, a round rug, a hanging lamp
  box(g, .8, 1.95, .7, -2.6, .975, BACKZ + .38, flat('#a8d8f0')); box(g, .04, .5, .05, -2.25, 1.35, BACKZ + .75, flat('#e8f4fc'));
  box(g, .8, .02, .71, -2.6, 1.25, BACKZ + .38, flat('#8ab8d0'));
  ball(g, .04, -2.45, 1.6, BACKZ + .74, flat('#e8484a'));
  plane(g, .34, .42, -1.97, 1.7, BACKZ + .03, new THREE.MeshLambertMaterial({ map: fruitPicTex() }));
  cyl(g, .2, .15, .38, -2.0, .19, -.6, flat('#e87a4a'), [0, 0, 0], 16); ball(g, .38, -2.0, .75, -.6, flat('#4a9a5a'), [1, 1.35, 1]);
  { const r = new THREE.Mesh(new THREE.CircleGeometry(1.1, 40), flat('#f4a8a0')); r.rotation.x = -Math.PI / 2; r.scale.set(1.3, .75, 1); r.position.set(0, .006, -.6); r.userData.noShadow = true; g.add(r); }
  cyl(g, .01, .01, .5, .2, 2.75, -1.0, flat('#3a3a40'), [0, 0, 0], 6); cyl(g, .12, .26, .2, .2, 2.4, -1.0, flat('#5ab8c8'), [0, 0, 0], 20);
  // the glass: a clear tumbler with the water inside (its height is the fill level)
  dyn.glass = new THREE.Group(); scene.add(dyn.glass);
  const gm = new THREE.MeshBasicMaterial({ color: '#e4f4ff', transparent: true, opacity: .38, depthWrite: false });
  const tub = cyl(dyn.glass, .055, .045, .16, 0, .08, 0, gm, [0, 0, 0], 24); tub.userData.noShadow = true; tub.renderOrder = 2;
  const rimM = new THREE.Mesh(new THREE.TorusGeometry(.055, .004, 6, 24), new THREE.MeshBasicMaterial({ color: '#ffffff' })); rimM.rotation.x = Math.PI / 2; rimM.position.y = .16; dyn.glass.add(rimM);
  dyn.water = cyl(dyn.glass, .05, .042, 1, 0, 0, 0, new THREE.MeshBasicMaterial({ color: '#5ab0f0', transparent: true, opacity: .85 }), [0, 0, 0], 24); dyn.water.userData.noShadow = true; dyn.water.renderOrder = 1;
  // light: bright, high-key day
  const L = new THREE.Group(); scene.add(L);
  L.add(new THREE.HemisphereLight('#fffaf0', '#b08a70', 1.9));
  dyn.key = spot(L, '#fff2dc', 19, [1.4, 3.4, 3.2], [0, .6, -1.4], .95);
  spot(L, '#dcecff', 9, [-3.0, 2.6, 3.0], [0, .8, -1.4], .8, 1024);
  spot(L, '#ffe0b0', 14, [-.5, 2.9, -1.0], [.3, 1.2, .5], .9, 1024);
  shadows(g);
}
function setWater(level, tilt = 0) {   // tipped up, the water runs to the rim end (the lips)
  const h = .15 * Math.max(.001, level), k = Math.min(1, Math.max(0, (tilt - .3) / .4));
  dyn.water.scale.y = h; dyn.water.position.y = lerp(.006 + h / 2, .156 - h / 2, k * k * (3 - 2 * k)); dyn.water.visible = level > .01; }

// ---------------------------------------------------------------- CAST
export const LOOK = {
  hero: { bodyW: 186, limb: 15, collar: false, cloth: '#2fa8d8', print: { text: 'EXPERT', color: '#ffffff', size: 54, y: 120 },
    hairStyle: 'spiky', hairColor: '#5a3a24', height: 1.72, pants: '#3a4a6a' },
};

// ---------------------------------------------------------------- CAMERA (every key pinned to a word)
function cameraPath() {
  const keys = [
    // "How to drink water.": the kitchen, him standing there, deadpan
    { t: 0, pos: [.35, 1.3, 3.6], look: [.35, 1.15, -1.2], fov: 50, creep: .45, drift: .03 },
    // "Step one:" a step closer; "Find a glass.": he holds it up
    { t: W('Step') - .12, dur: .3, move: 'whip', pos: [.25, 1.4, 2.4], look: [.25, 1.3, -1.1], fov: 46, creep: .35 },
    { t: W('Find') - .12, dur: .3, move: 'whip', pos: [.3, 1.5, 1.6], look: [.3, 1.45, -1.1], fov: 46, creep: .35 },
    // "Step two: Fill it with water.": at the sink, the glass under the tap
    { t: W('Step', 2) - .12, dur: .3, move: 'whip', pos: [.6, 1.25, .25], look: [.8, 1.0, -1.5], fov: 44, creep: .35 },
    // "Step three:" him with the full glass; "Lift the glass to your mouth.": the close-up
    { t: W('Step', 3) - .12, dur: .3, move: 'whip', pos: [.15, 1.45, 1.4], look: [.15, 1.4, -1.1], fov: 46, creep: .3 },
    { t: W('Lift') - .12, dur: .35, move: 'whip', pos: [.05, 1.55, .3], look: [.05, 1.52, -1.1], fov: 38, creep: .35 },
    // "Step four: Tip it slightly.": in tight on the glass at his mouth
    { t: W('Step', 4) - .12, dur: .3, move: 'whip', pos: [.05, 1.5, .15], look: [.05, 1.48, -1.1], fov: 36, creep: .35 },
    // "Step five: Swallow.": his face and throat (the gulp)
    { t: W('Step', 5) - .12, dur: .3, move: 'whip', pos: [.08, 1.36, .35], look: [.08, 1.36, -1.1], fov: 44, creep: .3 },
    // "Step six: Put the glass down.": back out, the counter
    { t: W('Step', 6) - .12, dur: .3, move: 'whip', pos: [.4, 1.3, 2.0], look: [.4, 1.15, -1.2], fov: 46, creep: .35 },
    // "Congratulations, you are hydrated.": push in on the proud face
    { t: W('Congratulations') - .1, dur: .3, move: 'whip', pos: [.15, 1.45, 2.4], look: [.15, 1.4, -1.1], fov: 46, creep: .45, drift: .03 },
  ];
  const cp = new CamPath(keys, { fps: FPS });
  cp.kick(W('Swallow') + .1, .4); cp.kick(W('Congratulations') + .02, .6);
  return cp;
}

// ---------------------------------------------------------------- SETUP
export async function setup(ctx) {
  C = ctx; W = wordTimes(ctx.words);
  DUR = Math.ceil((ctx.words[ctx.words.length - 1].end + 1.6) * FPS) / FPS;
  const { scene } = ctx;
  scene.background = new THREE.Color('#bfe4d6');
  buildKitchen(scene);
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, scene);
  dyn.sparkle = new Smoke(scene, { color: '#ffe680', maxPoints: 200, H: ctx.H, additive: true });
  dyn.drops = new Smoke(scene, { color: '#8fd0ff', maxPoints: 80, H: ctx.H });
  dyn.armR = new Arm3D(scene, cast.hero);   // his right arm in 3D, so the hand really grips the glass
  dyn.cam = cameraPath();
  toonify(scene);
}

// ---------------------------------------------------------------- PER FRAME
const MOUTH_Y = 250;           // card px: his mouth, just above the chin
export function frame(t, ctx) {
  const { cam } = ctx;
  const cp = dyn.cam.apply(cam, t);
  ctx.scene.fog = null;
  const look = { ...REF_LOOK, inkWidth: 1.45 };
  for (const s of [dyn.sparkle, dyn.drops]) s.wisps.length = 0;
  const bl = (seed, ...sw) => blinkAt(t, seed, sw, FPS);
  const put = (name, x, z, p) => { const c = cast[name]; c.show(); c.place(x, 0, z, cam, [1, 1, 1], 1); c.draw({ shade: '#e2ecf0', lit: -1, rim: RIM, ...p }); c.castFrom(dyn.key.position); return c; };

  const tFind = W('Find'), tS2 = W('Step', 2), tFill = W('Fill'), tS3 = W('Step', 3), tLift = W('Lift'), tTip = W('Tip'), tSw = W('Swallow'), tS6 = W('Step', 6), tPut = W('Put'), tCon = W('Congratulations');
  // ---- his pose, beat by beat
  let p, glassAt = 'none', tilt = 0, level = 0;
  if (t < W('Step') - .12) p = { expr: 'neutral', look: 0, armR: [14, 10], armL: [14, 10] };
  else if (t < tFind - .1) { const s = Math.sin((t - W('Step')) * 3.2); p = { expr: 'focused', look: s * .5, gazeX: s * .7, armR: [14, 10], armL: [14, 10] }; }
  else if (t < tS2 - .12) { const k = ramp(t, tFind - .1, tFind + .35); p = { expr: 'neutral', look: .2, gazeX: .4, gazeY: .3 * k, armR: [lerp(14, 128, k), lerp(10, 30, k)], armL: [14, 10] }; glassAt = 'hand'; }
  else if (t < tS3 - .12) { p = { expr: 'focused', look: .45, gazeX: .8, gazeY: -.2, armR: t > tFill + .1 ? [14, 10] : [72, 0], armL: [14, 10] }; glassAt = t < tFill - .2 ? 'hand' : 'G0'; level = ramp(t, tFill + .05, tFill + 1.5); }
  else if (t < tS6 - .12) {
    const up = ramp(t, tLift - .05, W('mouth') + .1);
    tilt = S(ramp(t, tTip - .1, tTip + .45)) * (1 - S(ramp(t, W('Step', 5) - .25, W('Step', 5) + .15)));
    const sip = tilt > .45;                                                  // drinking: eyes shut, lips on the rim, head back
    p = { expr: t >= tSw - .05 && t < tSw + .7 ? 'surprised' : sip ? 'sip' : 'neutral', look: 0, gazeY: lerp(lerp(.4, -.1, up), -.4, tilt), lookY: lerp(lerp(.25, 0, up), -.45, tilt),
      armR: [lerp(60, 34, up), lerp(0, -128, up)], armL: [14, 10], ...(sip ? { blink: 1 } : {}) };
    glassAt = up > .02 ? 'mouth' : 'hand'; level = 1 - .9 * ramp(t, tTip + .3, W('Step', 5) - .2);
    if (t >= W('Step', 5) - .2) { glassAt = 'chin'; }
  }
  else if (t < tCon - .1) { const k = ramp(t, tPut - .05, W('down') + .1), back = ramp(t, W('down') + .25, W('down') + .6); p = { expr: 'neutral', look: .2, gazeX: .5, gazeY: -.3, armR: [lerp(lerp(30, 72, k), 14, back), lerp(-60, 0, k)], armL: [14, 10] }; glassAt = k < .95 ? 'hand' : 'G1'; level = .1; p.release = back > 0; }
  else { p = { expr: 'proud', look: 0, armL: [150, 20], armR: [150, 20], bob: Math.abs(Math.sin(t * 8)) * 7 }; glassAt = 'G1'; level = .1;
    dyn.sparkle.wisps.push({ n: 22, size: .05, alpha: .85, speed: .5, seed: 3, path: (u, tt, i) => { const a = i * 2.4 + tt * 2; return [HERO.x + Math.cos(a) * (.55 + u * .2), .6 + ((i * .37 + u) % 1) * 1.4, HERO.z + Math.sin(a) * .2 + .1]; } }); }
  let H = put('hero', HERO.x, HERO.z, { blink: bl(3, tFind, tSw, tCon, tTip + .2, W('Step', 5) - .1), ...p });

  // ---- the glass: where it is this frame
  const hand = H.hand(1), sh = H.shoulder(1), side = Math.sign(sh.x - HERO.x) || 1;
  const mouth = H.toWorld(40, MOUTH_Y).add(V(0, -.165, .16)), chin = mouth.clone().add(V(side * .08, -.15, .08));
  const inHand = hand && hand.clone().add(V(0, -.07, .06));
  // at the mouth: upright beside the lips, then tipped about the rim so the rim sits on his lips and the bottom goes up
  const th = 1.95 * tilt, axis = V(-side * Math.sin(th), Math.cos(th), 0);
  const lips = mouth.clone().add(V(0, .16, 0));
  const rimC = lips.clone().add(V(side * .035, -.02, .04)).lerp(lips.clone().add(V(-side * .035, .005, .07)), Math.min(1, tilt * 1.4));
  const atMouth = rimC.clone().sub(axis.clone().multiplyScalar(.16));
  const pos = { none: null, hand: inHand, mouth: atMouth, chin, G0, G1 }[glassAt];
  // the hand-off between the hand and the counter / the mouth is smoothed
  if (glassAt === 'G0' && hand) { const k = ramp(t, tFill - .2, tFill + .05); dyn.glass.position.copy(inHand.lerp(G0, k)); }
  else if (glassAt === 'mouth' && hand) { const k = S(ramp(t, tLift - .05, W('mouth') + .1)); dyn.glass.position.copy(inHand.lerp(atMouth, k)); }
  else if (glassAt === 'chin') { const k = ramp(t, W('Step', 5) - .2, W('Step', 5) + .2); dyn.glass.position.copy(atMouth.lerp(chin, k)); }
  else if (pos) dyn.glass.position.copy(pos);
  dyn.glass.visible = !!pos;
  dyn.glass.rotation.set(0, 0, side * th);
  // ---- his hand on the glass: whenever he holds it, the card's right arm is left out and a 3D arm grips the glass side
  const held = pos && !(glassAt === 'G1' && (p.release || t >= tCon - .1)) && !(glassAt === 'G0' && t > tFill + .1);   // he lets go under the tap
  if (held) {
    H = put('hero', HERO.x, HERO.z, { blink: bl(3, tFind, tSw, tCon, tTip + .2, W('Step', 5) - .1), ...p, noArmR: true });
    const body = dyn.glass.position.clone().add(axis.clone().multiplyScalar(.075));   // the middle of the glass
    const grip = body.add(V(side * .05 * Math.max(0, Math.cos(th)), -.045 * Math.min(1, Math.sin(th) * 1.3), .02));
    dyn.armR.set(1, grip, { sag: .05 });
  } else dyn.armR.hide();
  if (t < tFill - .2) level = 0;
  setWater(level, tilt);
  // the stream from the tap while filling
  const pour = t >= tFill - .05 && t < tFill + 1.55;
  dyn.stream.visible = pour;
  if (pour) { const top = TAP.y - .01, bot = G0.y + .006 + .15 * level; dyn.stream.scale.y = top - bot; dyn.stream.position.y = (top + bot) / 2; }
  if (pour) dyn.drops.wisps.push({ n: 8, size: .02, alpha: .8, speed: 1.2, seed: 9, path: (u, tt, i) => [G0.x + Math.cos(i * 2.3) * .05 * u, G0.y + .16 * level + u * .05, G0.z + Math.sin(i * 2.3) * .05 * u] });
  for (const s of [dyn.sparkle, dyn.drops]) s.update(t);

  // marks for the overlay: his throat (the gulp)
  dyn.throat = [H.toWorld(0, 300), H.toWorld(0, 430)];
  const f = cam.position.distanceTo(V(HERO.x, 1.4, HERO.z));
  Object.assign(look, { focus: f, coc: 2.4, range: 2.6 });
  if (cp.moving > .15) look.blur = 16;
  return look;
}

// ---------------------------------------------------------------- 2D overlay: graphics only (the gulp, confetti)
const proj = (p, Wd, Ht) => { if (!p) return null; const v = p.clone().project(C.cam); return v.z > 1 ? null : [(v.x + 1) / 2 * Wd, (1 - v.y) / 2 * Ht]; };
function confetti(g, t, t0, Wd, Ht, sc) {
  if (t < t0) return; const R = rng(77), cols = ['#e8484a', '#f4c040', '#3aa8d8', '#6ac05a', '#e87ab0', '#ffffff'];
  for (let i = 0; i < 120; i++) { const x0 = R() * Wd, vx = (R() - .5) * 300 * sc, vy = -(R() * 900 + 400) * sc, sp = R() * 10, col = cols[i % 6], d = t - t0 - R() * .25; if (d < 0) continue;
    const x = Wd / 2 + (x0 - Wd / 2) * .3 + vx * d * 2.2 + (x0 - Wd / 2) * d * 1.2, y = Ht * .42 + vy * d + 1100 * sc * d * d;
    g.save(); g.translate(x, y); g.rotate(sp * d * 3 + i); g.scale(1, Math.cos(d * 9 + i)); g.fillStyle = col; g.fillRect(-9 * sc, -5 * sc, 18 * sc, 10 * sc); g.restore(); }
}
export function overlay(g, t, ctx) {
  const { W: Wd, H: Ht } = ctx, sc = Wd / 1080;
  // the gulp: a round lump slides down his throat on "Swallow"
  const t0 = W('Swallow') - .05, k = lin(t, t0, t0 + .7);
  if (k > 0 && k < 1 && dyn.throat) {
    const a = proj(dyn.throat[0], Wd, Ht), b = proj(dyn.throat[1], Wd, Ht);
    if (a && b) { const x = lerp(a[0], b[0], k), y = lerp(a[1], b[1], S(k)), r = 40 * sc * Math.sin(Math.PI * Math.min(1, k * 1.3));
      g.save(); g.fillStyle = '#ffffff'; g.strokeStyle = '#2a1a2c'; g.lineWidth = 6 * sc; g.beginPath(); g.ellipse(x, y, r * 1.15, r, 0, 0, 6.29); g.fill(); g.stroke();
      g.fillStyle = 'rgba(255,255,255,.5)'; g.beginPath(); g.ellipse(x - r * .35, y - r * .35, r * .3, r * .2, -.5, 0, 6.29); g.fill(); g.restore(); }
  }
  confetti(g, t, W('Congratulations') - .05, Wd, Ht, sc);
}
