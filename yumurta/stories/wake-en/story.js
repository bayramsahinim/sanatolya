// How to wake up (English) — a remake, beat for beat, of an uploaded deadpan stickman "tutorial" Short, egg-head style.
// Narration word for word. Bedroom; steps two and three play on a full-screen alarm-clock card (2D overlay).
// The twist after "You are awake.": a cut back to him asleep in bed.
import * as THREE from 'three';
import { stoneTex, woodTex, painted, flat, rng, D, shade } from '/engine/src/paint.js';
import { Toon, blinkAt } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { Smoke, glow, beam } from '/engine/src/fx.js';

export const NAME = 'wake-en';
export const FPS = 30;
export let DUR = 21;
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


const BED = { x0: -1.05, x1: 1.05, top: .56, z: -.55, d: 1.5 };
function skyView(kind) {
  const [c, g] = cvs(256, 256), gr = g.createLinearGradient(0, 0, 0, 256);
  if (kind === 'night') { gr.addColorStop(0, '#0c1438'); gr.addColorStop(1, '#2a3a6a'); }
  else { gr.addColorStop(0, '#5a9ae8'); gr.addColorStop(.45, '#b8a8e8'); gr.addColorStop(.75, '#f8a8a0'); gr.addColorStop(1, '#ffd880'); }
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  if (kind === 'night') { const R = rng(9); for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(255,255,230,${.4 + R() * .6})`; g.fillRect(R() * 256, R() * 170, 2, 2); }
    g.fillStyle = '#f4f0d8'; g.beginPath(); g.arc(196, 54, 20, 0, 6.29); g.fill(); g.fillStyle = '#0c1438'; g.beginPath(); g.arc(186, 48, 18, 0, 6.29); g.fill(); }
  else { g.fillStyle = 'rgba(255,255,255,.85)'; for (const [x, y] of [[60, 60], [190, 90]]) { g.beginPath(); g.ellipse(x, y, 34, 12, 0, 0, 6.29); g.ellipse(x + 18, y - 8, 22, 12, 0, 0, 6.29); g.fill(); } }
  g.fillStyle = kind === 'night' ? '#1e3a2a' : '#5aa04a'; g.beginPath(); g.ellipse(70, 262, 130, 56, 0, 0, 6.29); g.fill(); g.beginPath(); g.ellipse(210, 268, 120, 64, 0, 0, 6.29); g.fill();
  return ctex(c);
}
function buildRoom(scene) {
  const g = new THREE.Group(); scene.add(g);
  floor(g, 8, 8, 0, 1, painted(woodTex({ base: '#a87a5a', rep: [5, 5] })));
  const wall = painted(wallTex2('#98a6e0', 4));
  plane(g, 8, 3, 0, 1.5, -1.4, wall); plane(g, 8, 3, -2.2, 1.5, 2, wall, Math.PI / 2);
  box(g, 8, .16, 8, 0, 3.08, 1, flat('#e8e4f0'));
  // the window, upper right
  const WX = .55, WY = 2.05; box(g, 1.3, 1.1, .06, WX, WY, -1.38, flat('#f4f4f8'));
  dyn.sky = { night: skyView('night'), day: skyView('day') }; dyn.winMat = new THREE.MeshBasicMaterial({ map: dyn.sky.night });
  plane(g, 1.16, .96, WX, WY, -1.34, dyn.winMat); box(g, .05, .96, .03, WX, WY, -1.32, flat('#f4f4f8')); box(g, 1.16, .05, .03, WX, WY, -1.32, flat('#f4f4f8'));
  box(g, 1.4, .06, .14, WX, WY - .58, -1.32, flat('#f4f4f8'));
  box(g, .9, .05, .2, -1.2, 2.25, -1.3, flat('#b8784a'));                                          // the shelf, upper left
  // the bed: headboard left, mattress, pillow, the blanket is built per frame (it covers him)
  const wood = flat('#9a5a3a'), sheet = flat('#d8d8e8');
  box(g, .1, 1.05, BED.d, BED.x0 - .05, .52, BED.z, wood); box(g, BED.x1 - BED.x0, .26, BED.d, 0, .2, BED.z, wood);
  box(g, BED.x1 - BED.x0 + .02, .24, BED.d + .04, 0, .44, BED.z, sheet);
  dyn.pillow = ball(g, .32, BED.x0 + .36, BED.top + .1, BED.z - .35, flat('#f2e6dc'), [1, .45, .9]);
  // the blanket: a soft slab over the legs, in front of him
  const bl = new THREE.Group(); g.add(bl); dyn.blanket = bl;
  ball(bl, .5, 0, 0, 0, flat('#a8b8f4'), [1.55, .34, 1.45]); box(bl, 1.5, .26, .05, .02, -.06, .7, flat('#98a8ec'));
  bl.position.set(.35, BED.top + .02, BED.z + .02);
  // the nightstand right of the bed, the alarm clock on it (it shakes while ringing)
  box(g, .46, .58, .44, BED.x1 + .32, .29, BED.z - .3, flat('#b8784a')); box(g, .4, .04, .02, BED.x1 + .32, .42, BED.z - .07, flat('#8a5a3a'));
  const ck = new THREE.Group(); g.add(ck); dyn.clock = ck; ck.position.set(BED.x1 + .32, .58, BED.z - .25);
  const face = (() => { const [c, q] = cvs(256, 256); q.fillStyle = '#ffffff'; q.beginPath(); q.arc(128, 128, 120, 0, 6.29); q.fill(); q.strokeStyle = '#2a1a2c'; q.lineWidth = 12; q.stroke();
    q.lineCap = 'round'; q.lineWidth = 14; q.beginPath(); q.moveTo(128, 128); q.lineTo(128, 52); q.moveTo(128, 128); q.lineTo(180, 128); q.stroke(); return ctex(c); })();
  cyl(ck, .13, .13, .08, 0, .15, 0, flat('#e8e8f0'), [Math.PI / 2, 0, 0], 28);
  const fm = new THREE.Mesh(new THREE.CircleGeometry(.12, 32), new THREE.MeshBasicMaterial({ map: face })); fm.position.set(0, .15, .041); ck.add(fm);
  for (const sx of [-1, 1]) { ball(ck, .055, sx * .09, .28, 0, flat('#9a9aa8'), [1, .6, 1]); cyl(ck, .012, .012, .06, sx * .08, .02, 0, flat('#2a1a2c')); }
  const L = rigOf(scene, 'room');
  dyn.hemi = new THREE.HemisphereLight('#fff6e8', '#b0a0c0', 2.6); L.add(dyn.hemi);
  dyn.key = spot(L, '#fff2dc', 50, [1.8, 4.0, 3.4], [0, .6, -.6], .85);
  sets.room = { g }; shadows(g);
}

// ---------------------------------------------------------------- CAST
export const LOOK = { hero: { bodyW: 176, limb: 15, collar: false, cloth: '#f4ecd0', height: 1.6 } };

// ---------------------------------------------------------------- timing helpers
const twist = () => W('awake') + .95;                  // the cut back to bed
const ringing = t => t < W('off') + .05 && !(t >= W('Step', 2) - .18);   // in the room: ringing until the card takes over
const cardOn = t => t >= W('Step', 2) - .18 && t < W('Step', 4) - .12;

// ---------------------------------------------------------------- CAMERA
function cameraPath() {
  const wide = { pos: [.22, 1.75, 5.1], look: [.22, 1.05, -.6], fov: 50 };
  const keys = [
    { t: 0, ...wide, creep: .35, drift: .02 },
    { t: W('Step') - .12, dur: .28, move: 'whip', pos: [-.55, 1.3, 2.1], look: [-.6, .95, -.6], fov: 50, creep: .3 },
    { t: W('Step', 4) - .12, dur: .28, move: 'whip', ...wide, creep: .3 },
    { t: W('Step', 6) - .12, dur: .28, move: 'whip', pos: [.45, 1.4, 3.3], look: [.45, 1.05, -.4], fov: 50, creep: .3 },
    { t: W('Congratulations') - .1, dur: .3, move: 'whip', ...wide, creep: .35, drift: .03 },
    { t: twist(), dur: .01, move: 'cut', ...wide, creep: .25 },
  ];
  const cp = new CamPath(keys, { fps: FPS });
  cp.kick(.02, .4); cp.kick(W('Sit') + .02, .35); cp.kick(W('Stand') + .02, .35); cp.kick(W('Congratulations') + .02, .6);
  return cp;
}

export async function setup(ctx) {
  C = ctx; W = wordTimes(ctx.words);
  DUR = Math.ceil((ctx.words[ctx.words.length - 1].end + 2.4) * FPS) / FPS;
  ctx.scene.background = new THREE.Color('#1a1e34');
  buildRoom(ctx.scene);
  dyn.winMat.map = dyn.sky.day;
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, ctx.scene);
  dyn.cam = cameraPath();
}

// ---------------------------------------------------------------- PER FRAME
export function frame(t, ctx) {
  const { cam } = ctx;
  const cp = dyn.cam.apply(cam, t);
  dyn.hemi.intensity = 3.0; dyn.hemi.color.set('#fff6e8'); dyn.key.intensity = 5.0;
  const ring = ringing(t);
  dyn.clock.rotation.z = ring ? Math.sin(t * 70) * .08 : 0; dyn.clock.position.y = .58 + (ring ? Math.abs(Math.sin(t * 35)) * .015 : 0);
  dyn.ringPos = ring ? dyn.clock.position.clone().add(V(0, .18, 0)) : null;

  const H = cast.hero; H.show(); H.caster.visible = false; H.shadow.visible = false;
  const bl = (seed, ...sw) => blinkAt(t, seed, sw, FPS);
  const asleep = t >= twist(), cong = t >= W('Congratulations') - .1 && !asleep;
  const lying = t < W('Sit') - .05 || asleep, sitting = !lying && t < W('Put') - .05;
  if (lying) {
    const A0 = .6, L0 = 1.6 * .92 * .86, fx = BED.x0 + .36 + L0 * Math.sin(A0), fy = BED.top + .36 - L0 * Math.cos(A0);
    H.place(fx, fy, BED.z - .08, cam, [1, 1, 1], .92); H.mesh.rotation.z = A0;
    const awake = !asleep && t >= W('Open') + .05;
    H.draw({ shade: '#e8e0dc', lit: -1, expr: asleep ? 'smile' : 'neutral', look: .3, gazeX: awake ? .3 : 0, blink: awake ? bl(1, W('alarm')) : 1, armR: [20, 10], armL: [20, 10] });
  } else if (sitting) {
    const k = S(lin(t, W('Sit') - .05, W('Sit') + .3));
    H.place(BED.x0 + .45 + .25 * k, BED.top - .62 + .1 * k, BED.z - .12, cam, [1, 1, 1], .92); H.mesh.rotation.z = (1 - k) * .6;
    H.draw({ shade: '#e8e0dc', lit: -1, expr: 'neutral', look: 0, blink: bl(2, W('Sit')), armR: [20, 10], armL: [20, 10] });
  } else {
    // feet on the floor (hunched, by the bed), then standing tall; the congratulations: arms up
    const up = S(lin(t, W('Stand') - .1, W('Stand') + .25));
    H.place(.55, 0, BED.z + .95, cam, [1, 1, 1], .92 * (.9 + .1 * up)); H.mesh.rotation.z = 0;
    H.draw({ shade: '#e8e0dc', lit: -1, expr: cong ? 'proud' : 'neutral', look: 0, blink: bl(3, W('feet'), W('Stand')), lean: (1 - up) * .25,
      armL: cong ? [150, 20] : [14, 10], armR: cong ? [150, 20] : [14, 10], bob: cong ? Math.abs(Math.sin(t * 8)) * 6 : 0 });
  }
  const look = { lift: [.05, .05, .07], bloom: .4, vignette: .24, tint: [1.04, 1.0, .97], sat: 1.1 };
  if (cardOn(t)) { look.blur = 10; look.focus = .4; look.coc = 4; look.range = .3; }
  else { look.focus = cam.position.distanceTo(V(0, .8, -.4)); look.coc = 2; look.range = 2.6; }
  if (cp.moving > .15) look.blur = 14;
  dyn.asleep = asleep;
  return look;
}

// ---------------------------------------------------------------- 2D overlay
const proj = (p, Wd, Ht) => { if (!p) return null; const v = p.clone().project(C.cam); return v.z > 1 ? null : [(v.x + 1) / 2 * Wd, (1 - v.y) / 2 * Ht]; };
function label(g, s, x, y, size, col, a = 1) {
  if (size <= 0) return;
  g.save(); g.globalAlpha = a; g.translate(x, y); g.font = `800 ${size}px "Poppins", sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.lineJoin = 'round'; g.shadowColor = 'rgba(10,6,20,.6)'; g.shadowBlur = size * .2; g.shadowOffsetY = size * .07; g.strokeStyle = '#140c1c'; g.lineWidth = size * .14; g.strokeText(s, 0, 0); g.shadowColor = 'transparent'; g.fillStyle = col; g.fillText(s, 0, 0); g.restore();
}
function pill(g, s, x, y, size, a = 1) {
  if (size <= 0) return; g.save(); g.globalAlpha = a; g.font = `800 ${size}px "Poppins", sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
  const w2 = g.measureText(s).width + size * 1.1, h2 = size * 1.5; g.fillStyle = '#2a1a2c'; g.beginPath(); g.roundRect(x - w2 / 2, y - h2 / 2, w2, h2, h2 / 2); g.fill();
  g.fillStyle = '#ffd23a'; g.fillText(s, x, y + size * .04); g.restore();
}
function waves(g, x, y, t, sc, big = 1) {
  g.save(); g.strokeStyle = '#2a1a2c'; g.lineCap = 'round'; g.lineWidth = 7 * sc * big;
  for (let i = 0; i < 3; i++) { const k = ((t * 2.6) + i / 3) % 1, r = (40 + 70 * k) * sc * big; g.globalAlpha = 1 - k;
    for (const s of [-1, 1]) { g.beginPath(); g.arc(x, y, r, s > 0 ? -.6 : Math.PI - .6, s > 0 ? .6 : Math.PI + .6); g.stroke(); } }
  g.restore();
}
function button(g, x, y, w, h, txt, bg, fg, sc, press = 0) {
  g.save(); g.translate(x, y + press * 10 * sc); g.fillStyle = bg; g.strokeStyle = '#2a1a2c'; g.lineWidth = 8 * sc;
  g.beginPath(); g.roundRect(-w / 2, -h / 2, w, h, 22 * sc); g.fill(); g.stroke();
  g.fillStyle = fg; g.font = `800 ${h * .42}px "Poppins", sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, 0, 2 * sc); g.restore();
}
function clockCard(g, t, Wd, Ht, sc) {
  const t0 = W('Step', 2) - .18, k = backOut(lin(t, t0, t0 + .35)), out = lin(t, W('Step', 4) - .3, W('Step', 4) - .12);
  g.save(); g.fillStyle = `rgba(246,240,226,${Math.min(1, k) * (1 - out)})`; g.fillRect(0, 0, Wd, Ht);
  const cx = Wd / 2, cy = Ht * .5 + (1 - k) * Ht + out * Ht, R = 300 * sc;
  const on = t < W('off') + .05, sh = on ? Math.sin(t * 60) * .05 : 0;
  // the nightstand top
  g.fillStyle = '#b8784a'; g.strokeStyle = '#2a1a2c'; g.lineWidth = 8 * sc; g.beginPath(); g.rect(cx - 380 * sc, cy + R + 40 * sc, 760 * sc, 120 * sc); g.fill(); g.stroke();
  g.save(); g.translate(cx, cy); g.rotate(sh);
  for (const s of [-1, 1]) { g.fillStyle = '#9a9aa8'; g.beginPath(); g.ellipse(s * R * .62, -R * .86, R * .3, R * .2, s * .5, 0, 6.29); g.fill(); g.stroke();
    g.lineWidth = 14 * sc; g.beginPath(); g.moveTo(s * R * .55, R * .8); g.lineTo(s * R * .75, R * 1.12); g.stroke(); g.lineWidth = 8 * sc; }
  g.fillStyle = '#ffffff'; g.lineWidth = 14 * sc; g.beginPath(); g.arc(0, 0, R, 0, 6.29); g.fill(); g.stroke();
  g.lineCap = 'round'; g.lineWidth = 18 * sc; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, -R * .62); g.moveTo(0, 0); g.lineTo(R * .42, R * .12); g.stroke();
  g.restore();
  // SNOOZE and OFF on top
  const by = cy - R * 1.28, pressOff = t >= W('off') - .1 && t < W('off') + .3 ? 1 : 0;
  button(g, cx - 150 * sc, by, 250 * sc, 100 * sc, 'SNOOZE', '#e83a3a', '#ffffff', sc);
  button(g, cx + 150 * sc, by, 170 * sc, 100 * sc, 'OFF', '#ffffff', '#2a1a2c', sc, pressOff);
  // "Do not press snooze": a red cross over SNOOZE
  const xk = lin(t, W('snooze') - .2, W('snooze') + .1);
  if (xk > 0) { g.save(); g.strokeStyle = '#d81e1e'; g.lineWidth = 16 * sc; g.lineCap = 'round'; const x0 = cx - 150 * sc, w = 150 * sc, h = 70 * sc;
    g.beginPath(); g.moveTo(x0 - w, by - h); g.lineTo(x0 - w + 2 * w * Math.min(1, xk * 2), by - h + 2 * h * Math.min(1, xk * 2));
    if (xk > .5) { const q = (xk - .5) * 2; g.moveTo(x0 + w, by - h); g.lineTo(x0 + w - 2 * w * q, by - h + 2 * h * q); } g.stroke(); g.restore(); }
  // his mitten comes in from the upper right and presses OFF
  const hk = S(lin(t, W('Turn') - .1, W('off') - .1)) * (1 - S(lin(t, W('alarm') + .2, W('alarm') + .5)));
  if (hk > 0) { const hx = cx + 150 * sc + (1 - hk) * 500 * sc, hy = by - 70 * sc - (1 - hk) * 300 * sc + pressOff * 10 * sc;
    g.strokeStyle = '#2a1a2c'; g.lineWidth = 16 * sc; g.lineCap = 'round'; g.beginPath(); g.moveTo(hx, hy); g.lineTo(hx + 700 * sc, hy - 260 * sc); g.stroke();
    g.fillStyle = '#ffffff'; g.lineWidth = 8 * sc; g.beginPath(); g.arc(hx, hy, 42 * sc, 0, 6.29); g.fill(); g.stroke(); }
  if (on) waves(g, cx, cy, t, sc, 3.2);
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
  const rp = proj(dyn.ringPos, Wd, Ht); if (rp) waves(g, rp[0], rp[1], t, sc);
  if (t < W('Step') - .12) {
    label(g, 'HOW TO', Wd / 2, Ht * .1, 78 * sc * pop(.05), '#ffffff');
    label(g, 'WAKE UP', Wd / 2, Ht * .1 + 110 * sc, 124 * sc * pop(.15, .3), '#ffd23a');
  }
  if (cardOn(t)) clockCard(g, t, Wd, Ht, sc);
  let cur = -1; for (let i = 0; i < 6; i++) if (t >= W('Step', i + 1) - .1) cur = i;
  if (cur >= 0 && t < W('Congratulations') - .1) pill(g, 'STEP ' + (cur + 1), Wd / 2, 120 * sc, 58 * sc * pop(W('Step', cur + 1) - .1), 1);
  if (t >= W('Congratulations') - .1 && !dyn.asleep) {
    confetti(g, t, W('Congratulations') - .05, Wd, Ht, sc);
    label(g, 'CONGRATULATIONS!', Wd / 2, Ht * .09, 92 * sc * pop(W('Congratulations') - .05, .3), '#ffd23a');
  }
  if (dyn.asleep) { const d = t - twist(); for (let i = 0; i < 3; i++) { const k = (d * .7 + i / 3) % 1; label(g, 'z', Wd * (.3 + .06 * i + .05 * k), Ht * (.42 - .1 * k), (50 + 30 * i) * sc, '#ffffff', 1 - k); } }
}
