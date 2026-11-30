// 5 alarms and still waking up late (no narration) — a remake, beat for beat, of an uploaded Short in the egg-head style.
// Night: he sets five alarms (08:00 .. 08:30) and goes to sleep. Morning: each alarm rings, he snoozes it and sleeps on.
// 10:00: he wakes up happy, stretches, checks the phone ... and bolts out of bed. Music + SFX only, no captions.
import * as THREE from 'three';
import { stoneTex, woodTex, painted, flat, rng, D, shade } from '/engine/src/paint.js';
import { Toon, blinkAt } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { Smoke, glow, beam } from '/engine/src/fx.js';

export const NAME = 'alarm-en';
export const FPS = 30;
export let DUR = 14.25;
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


// ---------------------------------------------------------------- the beat sheet (seconds, measured on the original)
const T = { phoneIn: .45, phoneOut: 2.0, toggles: [.75, 1.0, 1.25, 1.5, 1.75], lie: 2.2, dim1: [3.3, 4.6], morning: 4.95,
  rings: [5.0, 6.1, 7.2, 8.2], dim2: [8.95, 10.2], ten: 10.8, open: 11.3, stretch: [11.55, 12.0], grab: 12.1, read: 12.5, shock: 12.95, bolt: 13.3, end: 14.25 };
const ALARMS = ['08:00', '08:05', '08:10', '08:20', '08:30'];
const RLAB = ['8:00', '8:10', '8:20', '8:30'];

// ---------------------------------------------------------------- set: the bedroom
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
  const wall = painted(wallTex2('#7a8ad0', 4));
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
  // the phone on the mattress, near his head, in front
  const ph = new THREE.Group(); g.add(ph); dyn.phone = ph;
  box(ph, .26, .03, .14, 0, 0, 0, flat('#1c1c24')); dyn.phScr = new THREE.MeshBasicMaterial({ color: '#1c1c2a' });
  const sc = new THREE.Mesh(new THREE.PlaneGeometry(.22, .11), dyn.phScr); sc.rotation.x = -Math.PI / 2; sc.position.y = .017; ph.add(sc);
  ph.position.set(BED.x0 + .42, BED.top + .02, BED.z + .5); ph.rotation.y = .3;
  const L = rigOf(scene, 'room');
  dyn.hemi = new THREE.HemisphereLight('#fff6e8', '#b0a0c0', 2.6); L.add(dyn.hemi);
  dyn.key = spot(L, '#fff2dc', 50, [1.8, 4.0, 3.4], [0, .6, -.6], .85);
  sets.room = { g }; shadows(g);
}

// ---------------------------------------------------------------- CAST
export const LOOK = { hero: { bodyW: 176, limb: 15, collar: false, cloth: '#f4ecd0', height: 1.6 } };

// ---------------------------------------------------------------- CAMERA
function cameraPath() {
  const keys = [
    { t: 0, pos: [-.15, 1.55, 2.35], look: [-.25, .95, -.6], fov: 52, creep: .25, drift: .02 },
    { t: T.morning, dur: .01, move: 'cut', pos: [-.15, 1.55, 2.35], look: [-.25, .95, -.6], fov: 52, creep: .2, drift: .02 },
    { t: T.ten - .02, dur: .01, move: 'cut', pos: [-.15, 1.55, 2.35], look: [-.25, .95, -.6], fov: 52, creep: .3, drift: .02 },
  ];
  const cp = new CamPath(keys, { fps: FPS });
  for (const r of T.rings) cp.kick(r + .02, .25);
  cp.kick(T.shock + .02, .5); cp.kick(T.bolt + .05, .7);
  return cp;
}

export async function setup(ctx) {
  C = ctx; DUR = T.end;
  ctx.scene.background = new THREE.Color('#1a1e34');
  buildRoom(ctx.scene);
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, ctx.scene);
  dyn.cam = cameraPath();
}

// ring k (0..3) state at time t
function ringAt(t) { for (let i = 0; i < T.rings.length; i++) { const d = t - T.rings[i]; if (d >= 0 && d < 1.0) return { i, d }; } return null; }

// ---------------------------------------------------------------- PER FRAME
export function frame(t, ctx) {
  const { cam } = ctx;
  const cp = dyn.cam.apply(cam, t);
  const day = t >= T.morning;
  dyn.winMat.map = day ? dyn.sky.day : dyn.sky.night;
  dyn.hemi.intensity = day ? 3.0 : 2.3; dyn.hemi.color.set(day ? '#fff6e8' : '#c0c4e4'); dyn.key.intensity = day ? 5.0 : 2.8;
  const r = ringAt(t), ring = r && r.d < .5, alarmTen = false;
  const holding = t < T.lie || (t >= T.grab && t < T.bolt);
  dyn.phone.visible = !holding;
  dyn.phScr.color.set(ring && (t * 6) % 1 < .55 ? '#f05a5a' : t < T.lie + .4 && t > T.lie ? '#6a8af0' : '#1c1c2a');

  const H = cast.hero; H.hide(); H.caster.visible = false;
  const bl = (seed, ...sw) => blinkAt(t, seed, sw, FPS);
  // pose: lying (rotated), head on the pillow
  let p, sit = 0, out = 0;
  if (t < T.lie) p = { expr: 'grin', look: .5, gazeX: .8, gazeY: -.2, blink: bl(1), armR: [150, 30], armL: [20, 10], propR: 'phone', screen: '#bfe0ff' };
  else if (t < T.morning) p = { expr: 'smile', look: .3, blink: t > T.dim1[0] ? 1 : bl(2), armR: [20, 10], armL: [20, 10] };
  else if (t < T.ten) {
    p = { expr: 'neutral', look: .3, blink: 1, armR: [20, 10], armL: [20, 10] };
    if (r) { const awake = r.d > .18 && r.d < .8, slap = r.d > .3 && r.d < .6;
      p = { expr: awake ? 'angry' : 'neutral', look: .5, gazeX: .8, gazeY: .5, blink: awake ? 0 : 1, armL: slap ? [lerp(40, 80, S(lin(r.d, .3, .45))), 0] : [20, 10], armR: [20, 10] }; }
  } else if (t < T.shock) {
    const st = ramp(t, T.stretch[0], T.stretch[0] + .2) * (1 - ramp(t, T.stretch[1] - .15, T.stretch[1]));
    p = { expr: 'smile', look: t > T.grab ? .5 : .2, gazeX: t > T.read ? .8 : 0, gazeY: t > T.read ? -.4 : 0, blink: t < T.open ? 1 : bl(3, T.open + .3),
      armL: st > 0 ? [lerp(20, 175, st), 0] : [20, 10], armR: t >= T.grab ? [150, 30] : st > 0 ? [lerp(20, 175, st), 0] : [20, 10], propR: t >= T.grab ? 'phone' : null, screen: '#bfe0ff' };
  } else {
    sit = ramp(t, T.bolt - .05, T.bolt + .12); out = lin(t, T.bolt + .05, T.bolt + .6);
    p = { expr: 'surprised', look: .4, gazeX: .8, gazeY: -.4, blink: 0, armR: t < T.bolt ? [150, 30] : [170, -20], armL: t < T.bolt ? [20, 10] : [170, 20], propR: t < T.bolt ? 'phone' : null, screen: '#ff6a5a' };
  }
  if (out < 1) {
    H.show();
    // lying: feet at the right end of the bed, rotated so the head rests on the pillow; bolting: sit up, then leap off left
    const A0 = .6, L0 = 1.6 * .92 * .86;                       // lying angle; head-centre distance from the feet
    const fx = BED.x0 + .36 + L0 * Math.sin(A0), fy = BED.top + .36 - L0 * Math.cos(A0);
    H.place(lerp(fx, -.45 - .8 * out, sit) , lerp(fy, BED.top - .05 - 1.1 * out * out, sit), BED.z - .08, cam, [1, 1, 1], .92);
    H.draw({ shade: '#e8e0dc', lit: -1, ...p });
    H.mesh.rotation.z = lerp(A0, .5 * out, sit);
    H.shadow.visible = false;
  }
  const look = { lift: [.05, .05, .07], bloom: .4, vignette: .26, tint: day ? [1.04, 1.0, .97] : [.9, .92, 1.0], sat: day ? 1.1 : .85, captions: false };
  look.focus = cam.position.distanceTo(V(0, .8, -.4)); look.coc = 2; look.range = 2.6;
  if (cp.moving > .15) look.blur = 12;
  dyn.ringPos = r && r.d < .5 ? dyn.phone.position.clone().add(V(0, .1, 0)) : null;
  return look;
}

// ---------------------------------------------------------------- 2D overlay
const proj = (p, Wd, Ht) => { if (!p) return null; const v = p.clone().project(C.cam); return v.z > 1 ? null : [(v.x + 1) / 2 * Wd, (1 - v.y) / 2 * Ht]; };
function label(g, s, x, y, size, col, a = 1) {
  if (size <= 0) return;
  g.save(); g.globalAlpha = a; g.translate(x, y); g.font = `800 ${size}px "Poppins", sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.lineJoin = 'round'; g.shadowColor = 'rgba(10,6,20,.6)'; g.shadowBlur = size * .2; g.shadowOffsetY = size * .07; g.strokeStyle = '#140c1c'; g.lineWidth = size * .14; g.strokeText(s, 0, 0); g.shadowColor = 'transparent'; g.fillStyle = col; g.fillText(s, 0, 0); g.restore();
}
function waves(g, x, y, t, sc) {
  g.save(); g.strokeStyle = '#ffffff'; g.lineCap = 'round'; g.lineWidth = 8 * sc;
  for (let i = 0; i < 3; i++) { const k = ((t * 2.6) + i / 3) % 1, r = (40 + 80 * k) * sc; g.globalAlpha = 1 - k;
    for (const s of [-1, 1]) { g.beginPath(); g.arc(x, y, r, s > 0 ? -.6 : Math.PI - .6, s > 0 ? .6 : Math.PI + .6); g.stroke(); } }
  g.restore();
}
function toggle(g, x, y, sc, on) {
  g.fillStyle = on > .5 ? '#2f86f6' : '#4a4a56'; g.beginPath(); g.roundRect(x - 50 * sc, y - 28 * sc, 100 * sc, 56 * sc, 28 * sc); g.fill();
  g.fillStyle = '#ffffff'; g.beginPath(); g.arc(x - 22 * sc + 44 * sc * on, y, 23 * sc, 0, 6.29); g.fill();
}
function alarmPhone(g, t, Wd, Ht, sc) {
  const k = backOut(lin(t, T.phoneIn, T.phoneIn + .3)), out = lin(t, T.phoneOut - .2, T.phoneOut);
  g.save(); g.fillStyle = `rgba(40,40,48,${Math.min(1, k) * (1 - out)})`; g.fillRect(0, 0, Wd, Ht);
  const pw = 600 * sc, ph = 1100 * sc, px0 = (Wd - pw) / 2, py0 = 300 * sc + (1 - k) * Ht + out * Ht;
  g.fillStyle = '#1c1c24'; g.beginPath(); g.roundRect(px0, py0, pw, ph, 80 * sc); g.fill();
  const sx = px0 + 20 * sc, sy = py0 + 20 * sc, sw = pw - 40 * sc, sh = ph - 40 * sc;
  g.save(); g.beginPath(); g.roundRect(sx, sy, sw, sh, 62 * sc); g.clip(); g.fillStyle = '#0e0e12'; g.fillRect(sx, sy, sw, sh);
  g.fillStyle = '#ffffff'; g.font = `800 ${56 * sc}px "Poppins", sans-serif`; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText('Alarm', sx + 40 * sc, sy + 110 * sc);
  g.fillStyle = '#2f86f6'; g.beginPath(); g.arc(sx + sw - 70 * sc, sy + 110 * sc, 30 * sc, 0, 6.29); g.fill(); g.fillStyle = '#fff'; g.fillRect(sx + sw - 86 * sc, sy + 106 * sc, 32 * sc, 8 * sc); g.fillRect(sx + sw - 74 * sc, sy + 94 * sc, 8 * sc, 32 * sc);
  ALARMS.forEach((a, i) => { const y = sy + 230 * sc + i * 160 * sc, on = S(lin(t, T.toggles[i], T.toggles[i] + .12));
    g.fillStyle = '#1e1e26'; g.beginPath(); g.roundRect(sx + 24 * sc, y - 65 * sc, sw - 48 * sc, 130 * sc, 26 * sc); g.fill();
    g.fillStyle = on > .5 ? '#ffffff' : '#8a8a96'; g.font = `600 ${62 * sc}px "Poppins", sans-serif`; g.fillText(a, sx + 54 * sc, y - 8 * sc);
    g.fillStyle = '#8a8a96'; g.font = `500 ${24 * sc}px "Poppins", sans-serif`; g.fillText('Once', sx + 56 * sc, y + 38 * sc);
    toggle(g, sx + sw - 110 * sc, y, sc, on);
    const tap = lin(t, T.toggles[i] - .1, T.toggles[i] + .15); if (tap > 0 && tap < 1) { g.strokeStyle = `rgba(255,255,255,${1 - tap})`; g.lineWidth = 6 * sc; g.beginPath(); g.arc(sx + sw - 110 * sc, y, 30 * sc + 50 * sc * tap, 0, 6.29); g.stroke(); } });
  g.restore();
  // his mitten thumb, tapping each toggle
  const i = Math.max(0, T.toggles.findIndex(x => t < x + .15)), ty = sy + 230 * sc + (i < 0 ? 4 : i) * 160 * sc, press = (t > T.toggles[i] - .08 && t < T.toggles[i] + .08) ? 1 : 0;
  g.fillStyle = '#2a1a2c'; g.beginPath(); g.ellipse(sx + sw - 80 * sc, ty + (60 - 20 * press) * sc, 46 * sc, 60 * sc, -.4, 0, 6.29); g.fill();
  g.beginPath(); g.roundRect(sx + sw - 120 * sc, ty + 80 * sc, 130 * sc, Ht, 50 * sc); g.fill();
  g.restore();
}
export function overlay(g, t, ctx) {
  const { W: Wd, H: Ht } = ctx, sc = Wd / 1080;
  const rp = proj(dyn.ringPos, Wd, Ht); if (rp) waves(g, rp[0], rp[1] - 20 * sc, t, sc);
  if (t >= T.phoneIn && t < T.phoneOut) alarmPhone(g, t, Wd, Ht, sc);
  // the clock label at the top
  const r = ringAt(t);
  if (r && t < T.dim2[0]) label(g, RLAB[r.i], Wd / 2, Ht * .2, 110 * sc * backOut(lin(r.d, 0, .2)), '#ffffff');
  if (t >= T.ten) label(g, '10:00', Wd / 2, Ht * .2, (t >= T.shock ? 150 : 110) * sc * backOut(lin(t, T.ten, T.ten + .2)), t >= T.shock ? '#ff4a3a' : '#ffffff');
  // fades to black (night falls; the gap before 10:00), and the very end
  const dark = Math.max(lin(t, T.dim1[0], T.dim1[1]) * (t < T.morning ? 1 : 0), lin(t, T.dim2[0], T.dim2[1]) * (t < T.ten ? 1 : 0), lin(t, T.end - .15, T.end));
  if (dark > 0) { g.fillStyle = `rgba(0,0,0,${dark})`; g.fillRect(0, 0, Wd, Ht); }
}
