// "In 1911, a man walked out of the Louvre with the Mona Lisa... and he's the reason you know her name."
// Made in the style of the user's reference Shorts (Dec 2026): one-word Nunito captions, NO floating labels (every
// word on screen is written on something in the world: a sign, a newspaper, a shop window), the camera never still,
// zoom-dissolves between shots (yumurta/tools/dissolve.py after the render), costumes that say who everyone is.
// Sets (x): GALLERY 0 (the Salon Carre: the wall with four iron hooks, the side door), OUTSIDE 100 (the Louvre's front,
// a newspaper kiosk), OFFICE 200 (the police), SHOP 300 (an art dealer in Florence), PHOTO 400 (the photo studio).
// Every cue is pinned to a word of voice/words.json: W('word', n) = start of the n-th match.
import * as THREE from 'three';
import { stoneTex, woodTex, painted, flat, rng, D, shade } from '/engine/src/paint.js';
import { Toon, Arm3D, flap, blinkAt } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { Smoke } from '/engine/src/fx.js';

export const NAME = 'monalisa-en';
export const FPS = 30;
export let DUR = 53;
export const CUES = [];
export const CAPTION = { font: '"Nunito", "Arial Black", sans-serif', size: 74, weight: 900, stroke: .13, shadow: .2, y: .7, mode: 'word' };

const S = smoother;
const lin = (t, a, b) => Math.max(0, Math.min(1, (t - a) / (b - a)));
const lerp = (a, b, k) => a + (b - a) * k;
const V = (...a) => new THREE.Vector3(...a);
const HDR = (r, g, b) => new THREE.Color().setRGB(r, g, b);

let C, W;
const cast = {}, sets = {}, dyn = {};
const GX = 0, OX = 100, FX = 200, DX = 300, PX = 400;
const SETX = { gallery: GX, outside: OX, office: FX, shop: DX, photo: PX };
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
function rig(scene, name, X, { hemi = ['#fff0dc', '#7a5a48', 1.5], key = ['#ffe4c0', 22], fill = '#cfe0ff', rim = '#ffe2b8' } = {}) {
  const L = new THREE.Group(); scene.add(L); (dyn.rigs ||= {})[name] = L; L.add(new THREE.HemisphereLight(...hemi));
  dyn.keys ||= {}; dyn.keys[name] = spot(L, key[0], key[1], [X + 1.2, 3.4, 3.0], [X - .2, .5, -1.4], .9);
  spot(L, fill, 9, [X - 3.0, 2.6, 3.0], [X, .8, -1.4], .8, 1024);
  spot(L, rim, 14, [X - .5, 2.9, -1.0], [X + .3, 1.2, .5], .9, 1024);
  return L;
}

// ---------------------------------------------------------------- painted textures
function textTex(lines, w, h, bg, fg, { font = '900 X Nunito, sans-serif', border = null } = {}) {
  const [c, g] = cvs(w, h); if (bg) { g.fillStyle = bg; g.fillRect(0, 0, w, h); }
  if (border) { g.strokeStyle = border; g.lineWidth = h * .05; g.strokeRect(h * .04, h * .04, w - h * .08, h - h * .08); }
  g.textAlign = 'center'; g.textBaseline = 'middle';
  for (const [s, size, y, col, f] of lines) { g.fillStyle = col || fg; g.font = (f || font).replace('X', size + 'px'); g.fillText(s, w / 2, y); }
  return ctex(c);
}
// the Mona Lisa, drawn in the cartoon style: a hazy blue-green landscape, the dark dress, folded hands, that smile
function monaTex(wink = false) {
  const [c, g] = cvs(512, 760);
  const sky = g.createLinearGradient(0, 0, 0, 760); sky.addColorStop(0, '#9bb59a'); sky.addColorStop(.45, '#c7c48e'); sky.addColorStop(1, '#6a6a3a');
  g.fillStyle = sky; g.fillRect(0, 0, 512, 760);
  g.fillStyle = '#7d9a86'; g.beginPath(); g.moveTo(0, 300); g.bezierCurveTo(120, 230, 160, 330, 512, 260); g.lineTo(512, 760); g.lineTo(0, 760); g.fill();
  g.fillStyle = '#8a7a48'; g.beginPath(); g.moveTo(0, 430); g.bezierCurveTo(150, 380, 330, 470, 512, 400); g.lineTo(512, 760); g.lineTo(0, 760); g.fill();
  g.strokeStyle = '#c8a860'; g.lineWidth = 8; g.beginPath(); g.moveTo(40, 470); g.bezierCurveTo(90, 440, 60, 400, 110, 380); g.stroke();
  // hair behind, body (dark dress), neckline, hands
  g.fillStyle = '#2a1c14'; g.beginPath(); g.ellipse(256, 250, 118, 170, 0, 0, 6.29); g.fill();
  g.fillStyle = '#3a3020'; g.beginPath(); g.moveTo(90, 760); g.bezierCurveTo(100, 470, 170, 390, 256, 390); g.bezierCurveTo(342, 390, 412, 470, 422, 760); g.fill();
  g.strokeStyle = '#1c140c'; g.lineWidth = 6; g.stroke();
  g.fillStyle = '#e2b884'; g.beginPath(); g.moveTo(200, 400); g.quadraticCurveTo(256, 470, 312, 400); g.quadraticCurveTo(256, 420, 200, 400); g.fill();
  g.fillStyle = '#e8c08c'; g.strokeStyle = '#5a3a24'; g.lineWidth = 5;
  g.beginPath(); g.ellipse(230, 640, 70, 30, -.15, 0, 6.29); g.fill(); g.stroke(); g.beginPath(); g.ellipse(290, 625, 64, 28, .1, 0, 6.29); g.fill(); g.stroke();
  // face
  g.fillStyle = '#ecc690'; g.beginPath(); g.ellipse(256, 255, 82, 104, 0, 0, 6.29); g.fill(); g.strokeStyle = '#5a3a24'; g.lineWidth = 6; g.stroke();
  g.fillStyle = '#2a1c14'; g.beginPath(); g.moveTo(170, 230); g.bezierCurveTo(180, 140, 330, 140, 342, 230); g.bezierCurveTo(300, 175, 210, 175, 170, 230); g.fill();
  g.fillStyle = '#2a1c14';
  if (wink) { g.lineWidth = 7; g.strokeStyle = '#2a1c14'; g.beginPath(); g.moveTo(206, 252); g.quadraticCurveTo(222, 262, 238, 252); g.stroke(); }
  else { g.beginPath(); g.ellipse(222, 252, 10, 8, 0, 0, 6.29); g.fill(); }
  g.beginPath(); g.ellipse(290, 252, 10, 8, 0, 0, 6.29); g.fill();
  g.strokeStyle = '#7a4a30'; g.lineWidth = 5; g.beginPath(); g.moveTo(256, 268); g.quadraticCurveTo(250, 292, 262, 296); g.stroke();
  g.strokeStyle = '#8a3a2a'; g.lineWidth = 6; g.beginPath(); g.moveTo(228, 320); g.quadraticCurveTo(258, 334, 290, 316); g.stroke();
  const v = g.createRadialGradient(256, 380, 200, 256, 380, 520); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(40,30,10,.45)'); g.fillStyle = v; g.fillRect(0, 0, 512, 760);
  return ctex(c);
}
// the other paintings of the hall: landscapes, a portrait, a still life, a battle -- flat colour, thin dark lines
function artTex(seed) {
  const [c, g] = cvs(384, 300), R = rng(seed * 7 + 3), k = seed % 4;
  const skies = ['#9ac8e8', '#f0c890', '#c8b8e8', '#a8d8c8'];
  g.fillStyle = skies[seed % 4]; g.fillRect(0, 0, 384, 300);
  if (k === 0) { g.fillStyle = '#6aa860'; g.fillRect(0, 190, 384, 110); g.fillStyle = '#3a7a4a'; for (let i = 0; i < 4; i++) { g.beginPath(); g.arc(40 + R() * 300, 190, 30 + R() * 30, Math.PI, 0); g.fill(); } }
  else if (k === 1) { g.fillStyle = '#5a3a2a'; g.fillRect(0, 0, 384, 300); g.fillStyle = '#e8c090'; g.beginPath(); g.ellipse(192, 120, 50, 62, 0, 0, 6.29); g.fill(); g.fillStyle = '#8a2a2a'; g.beginPath(); g.moveTo(80, 300); g.quadraticCurveTo(192, 160, 304, 300); g.fill(); }
  else if (k === 2) { g.fillStyle = '#4a3a3a'; g.fillRect(0, 0, 384, 300); g.fillStyle = '#c8a060'; g.fillRect(60, 200, 264, 30); for (const [x, col] of [[130, '#e8483a'], [190, '#f0c040'], [250, '#8ac04a']]) { g.fillStyle = col; g.beginPath(); g.arc(x, 180, 30, 0, 6.29); g.fill(); } }
  else { g.fillStyle = '#4a6a9a'; g.fillRect(0, 170, 384, 130); g.fillStyle = '#f4ece0'; g.beginPath(); g.moveTo(120, 170); g.lineTo(190, 60); g.lineTo(190, 170); g.fill(); g.fillStyle = '#6a4a2a'; g.fillRect(100, 170, 120, 22); }
  g.strokeStyle = 'rgba(30,20,20,.35)'; g.lineWidth = 3; g.strokeRect(2, 2, 380, 296);
  return ctex(c);
}
function damaskTex(base = '#7a2a2a') {
  const [c, g] = cvs(512, 512); g.fillStyle = base; g.fillRect(0, 0, 512, 512); g.fillStyle = shade(base, 1.12);
  for (let y = 0; y < 512; y += 128) for (let x = (y / 128) % 2 * 64; x < 512 + 64; x += 128) { g.beginPath(); g.moveTo(x, y + 10); g.quadraticCurveTo(x + 40, y + 64, x, y + 118); g.quadraticCurveTo(x - 40, y + 64, x, y + 10); g.fill(); }
  return ctex(c, [6, 2]);
}
function parquetTex() { return painted(woodTex({ base: '#a8703e', rep: [8, 6], plank: 48 })).map; }
function paperTex(title = 'LE JOURNAL', head = 'LA JOCONDE A DISPARU!') {
  const [c, g] = cvs(400, 520); g.fillStyle = '#f2ead6'; g.fillRect(0, 0, 400, 520);
  g.fillStyle = '#1e1a1a'; g.textAlign = 'center'; g.font = '900 52px Nunito'; g.fillText(title, 200, 62); g.fillRect(20, 80, 360, 5);
  g.font = '900 34px Nunito'; g.fillText(head, 200, 128);
  const m = new Image(); g.fillStyle = '#d8ccb0'; g.fillRect(110, 150, 180, 230); g.strokeStyle = '#1e1a1a'; g.lineWidth = 4; g.strokeRect(110, 150, 180, 230);
  g.drawImage(dyn.monaCanvas, 114, 154, 172, 222);
  g.fillStyle = '#8a8478'; for (let y = 400; y < 500; y += 16) { g.fillRect(24, y, 160, 7); g.fillRect(216, y, 160, 7); }
  return ctex(c);
}

// ---------------------------------------------------------------- GALLERY (x = 0): the Salon Carre
const WALLZ = -2.6, MONA = V(GX, 1.55, WALLZ + .06), DOOR = V(GX + 3.9, 0, -1.0);
function buildGallery(scene) {
  const X = GX, g = new THREE.Group(); scene.add(g);
  const fl = box(g, 14, .1, 10, X, -.05, 1, new THREE.MeshLambertMaterial({ map: parquetTex() }));
  box(g, 14, 4.6, .12, X, 2.3, WALLZ - .06, painted(damaskTex('#7a2a2e')));
  for (const s of [-1, 1]) { const w = box(g, .12, 4.6, 10, X + s * 4.2, 2.3, 1, painted(damaskTex('#6e2a2e'))); }
  box(g, 14, .22, .1, X, .11, WALLZ + .02, flat('#3a2418')); box(g, 14, .18, .14, X, 3.6, WALLZ + .02, flat('#d8b060'));
  // the skylight: a bright frosted ceiling panel
  box(g, 14, .2, 10, X, 4.6, 1, flat('#e8dcc8')); glowPlane(g, 5, 3.4, X, 4.48, -.6, textTex([], 8, 8, '#f6f2e8', '#000'), 1.35).rotation.x = Math.PI / 2;
  // gold frames all over the walls (the Salon Carre was hung edge to edge)
  const gold = flat('#d8a840'), R = rng(4);
  const hang = (x, y, w, h, z, ry, seed) => { const f = new THREE.Group(); g.add(f); f.position.set(x, y, z); f.rotation.y = ry;
    box(f, w + .14, h + .14, .06, 0, 0, 0, gold); plane(f, w, h, 0, 0, .035, painted(artTex(seed))); return f; };
  for (const [dx, y, w, h] of [[-1.55, 1.7, .9, .7], [-1.55, 2.75, .7, .55], [1.55, 1.7, .9, .7], [1.55, 2.75, .7, .55], [-2.9, 2.1, 1.1, 1.3], [2.9, 2.1, 1.1, 1.3], [0, 2.95, 1.2, .55]]) hang(X + dx, y, w, h, WALLZ + .04, 0, Math.floor(R() * 40));
  for (const [z, y, w, h] of [[-1.6, 1.9, 1.0, .8], [.2, 2.0, 1.2, .9], [1.8, 1.8, .8, 1.0]]) hang(X - 4.12, y, w, h, z, Math.PI / 2, Math.floor(R() * 40) + 5);
  // the exit: a tall door in the right wall
  box(g, .1, 2.4, 1.1, DOOR.x + .25, 1.2, DOOR.z, flat('#e8dcc0')); box(g, .08, 2.2, .95, DOOR.x + .2, 1.1, DOOR.z, flat('#5a3424'));
  ball(g, .04, DOOR.x + .14, 1.05, DOOR.z + .32, flat('#f0c040'));
  // the Mona Lisa: a little painting in a gold frame on four iron hooks
  box(g, .6, .84, .01, X, MONA.y, WALLZ + .005, flat('#a8484a'));   // the unfaded patch of wall where she hung
  dyn.hooks = []; for (const [hx, hy] of [[-.26, .4], [.26, .4], [-.26, -.4], [.26, -.4]]) { dyn.hooks.push(cyl(g, .022, .022, .12, X + hx, MONA.y + hy, WALLZ + .06, flat('#4a4a58'), [Math.PI / 2, 0, 0], 10)); cyl(g, .022, .022, .07, X + hx, MONA.y + hy + .03, WALLZ + .12, flat('#4a4a58'), [0, 0, 0], 10); }
  dyn.mona = new THREE.Group(); g.add(dyn.mona);
  box(dyn.mona, .62, .86, .05, 0, 0, 0, flat('#c89a3a')); box(dyn.mona, .66, .9, .03, 0, 0, -.01, flat('#8a6420'));
  dyn.monaFace = plane(dyn.mona, .5, .74, 0, 0, .027, painted(dyn.monaTex));
  dyn.monaWink = plane(dyn.mona, .5, .74, 0, 0, .028, painted(dyn.monaTexW)); dyn.monaWink.visible = false;
  dyn.glassCase = box(g, .8, 1.04, .22, X, MONA.y, WALLZ + .12, new THREE.MeshLambertMaterial({ color: '#d8f0ff', transparent: true, opacity: .22 })); dyn.glassCase.userData.noShadow = true;
  // the wrapped bundle (the painting inside the white smock)
  dyn.bundle = new THREE.Group(); g.add(dyn.bundle); box(dyn.bundle, .7, .95, .09, 0, 0, 0, flat('#f2eee4'));
  for (const yy of [-.25, .05, .3]) box(dyn.bundle, .72, .04, .1, 0, yy, 0, flat('#d8d2c4'), [0, 0, .12]);
  // a bench, a rope barrier (modern), a guard's chair
  box(g, 1.6, .08, .45, X, .45, .6, flat('#5a3a24')); for (const dx of [-.7, .7]) box(g, .08, .45, .4, X + dx, .22, .6, flat('#3a2418'));
  dyn.rope = new THREE.Group(); g.add(dyn.rope);
  for (const dx of [-1.4, 0, 1.4]) { cyl(dyn.rope, .03, .03, .9, X + dx, .45, -1.3, flat('#d8b040')); ball(dyn.rope, .05, X + dx, .92, -1.3, flat('#d8b040')); }
  for (const s of [-1, 1]) { const r = new THREE.Mesh(new THREE.TorusGeometry(.7, .025, 8, 24, Math.PI), flat('#b8283a')); r.position.set(X + s * .7, .86, -1.3); r.rotation.z = Math.PI; g.add(r); dyn.rope.add(r); }
  box(g, .45, .06, .45, X - 3.2, .46, -1.5, flat('#5a3a24')); for (const [dx, dz] of [[-.18, -.18], [.18, -.18], [-.18, .18], [.18, .18]]) cyl(g, .02, .02, .46, X - 3.2 + dx, .23, -1.5 + dz, flat('#3a2418'), [0, 0, 0], 6);
  const L = rig(scene, 'gallery', X, { hemi: ['#fff2dc', '#7a5048', 1.55], key: ['#ffe8c8', 22], rim: '#ffd8a0' });
  dyn.galSun = spot(L, '#fff0d0', 16, [X, 4.4, -.6], [X, 0, -1.6], 1.0);
  sets.gallery = { g }; shadows(g);
}

// ---------------------------------------------------------------- OUTSIDE (x = 100): the Louvre's front, a kiosk
const FAC = -2.8;
function buildOutside(scene) {
  const X = OX, g = new THREE.Group(); scene.add(g);
  box(g, 18, .1, 12, X, -.05, 1, painted(stoneTex({ base: '#b8b0a4', seam: '#8a8278', bw: 128, bh: 128, rep: [10, 7] })));
  const stone = painted(stoneTex({ base: '#e8dcc4', seam: '#c4b498', bw: 128, bh: 48, rep: [12, 6] }));
  box(g, 18, 7, .4, X, 3.5, FAC - .2, stone);
  // sky above the roof
  const [sc, sg] = cvs(512, 256); const gr = sg.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, '#7ab4e8'); gr.addColorStop(1, '#cfe6f6'); sg.fillStyle = gr; sg.fillRect(0, 0, 512, 256);
  sg.fillStyle = '#ffffff'; for (const [x, y, r] of [[90, 90, 34], [130, 80, 44], [170, 95, 30], [380, 60, 30], [420, 55, 40]]) { sg.beginPath(); sg.arc(x, y, r, 0, 6.29); sg.fill(); }
  glowPlane(g, 30, 10, X, 9, FAC - 3, ctex(sc), 1.05);
  // columns, arched windows, the great door, a cornice
  for (let i = -4; i <= 4; i++) { if (i === 0) continue; cyl(g, .16, .18, 3.4, X + i * 1.7, 1.7, FAC + .15, flat('#efe4cc')); box(g, .5, .2, .5, X + i * 1.7, 3.45, FAC + .15, flat('#e0d2b4')); }
  for (const i of [-3, -2, -1, 1, 2, 3]) { const x = X + i * 1.7 - .85; box(g, .9, 1.5, .08, x, 2.0, FAC + .02, flat('#3a4a5a')); box(g, .06, 1.5, .1, x, 2.0, FAC + .05, flat('#efe4cc')); box(g, .9, .06, .1, x, 2.0, FAC + .05, flat('#efe4cc')); }
  box(g, 18, .3, .6, X, 3.65, FAC + .1, flat('#e0d2b4')); box(g, 18, .5, .3, X, 5.5, FAC + .05, flat('#d8c8a8'));
  dyn.doorL = box(g, .8, 2.6, .1, X - .4, 1.3, FAC + .04, flat('#3a2a20')); dyn.doorR = box(g, .8, 2.6, .1, X + .4, 1.3, FAC + .04, flat('#3a2a20'));
  box(g, 2.0, .3, .3, X, 2.8, FAC + .1, flat('#e0d2b4'));
  plane(g, 2.6, .34, X, 3.2, FAC + .06, painted(textTex([['MUSÉE DU LOUVRE', 70, 64, '#3a2a20', '900 X Nunito, serif']], 1024, 128, '#e8dcc4', '#000')));
  dyn.signClosed = textTex([['FERMÉ', 92, 80, '#c8323a'], ['CLOSED', 46, 160, '#3a2a20']], 400, 220, '#f6efe0', '#000', { border: '#3a2a20' });
  dyn.signOpen = textTex([['OUVERT', 88, 80, '#2a8a4a'], ['OPEN', 46, 160, '#3a2a20']], 400, 220, '#f6efe0', '#000', { border: '#3a2a20' });
  dyn.sign = plane(g, .7, .38, X + .95, 1.5, FAC + .1, new THREE.MeshLambertMaterial({ map: dyn.signClosed }));
  // the newspaper kiosk (a round green column covered in front pages) and a gas lamp
  const K = V(X + 2.6, 0, -.9); dyn.kiosk = K;
  cyl(g, .55, .55, 2.6, K.x, 1.3, K.z, flat('#2a6a4a'), [0, 0, 0], 24); cyl(g, .7, .62, .25, K.x, 2.72, K.z, flat('#24523a'), [0, 0, 0], 24); const dome = ball(g, .5, K.x, 2.85, K.z, flat('#2a6a4a'), [1, .7, 1]);
  dyn.paperMap = paperTex();
  for (let i = 0; i < 5; i++) { const a = -1.2 + i * .55; const p = plane(g, .42, .55, K.x + Math.sin(a) * .56, 1.55 + (i % 2) * .05, K.z + Math.cos(a) * .56, painted(dyn.paperMap), a); }
  cyl(g, .05, .07, 3.4, X - 3.4, 1.7, -1.2, flat('#2a2a34'), [0, 0, 0], 10); lamp(g, new THREE.SphereGeometry(.16, 14, 10), X - 3.4, 3.45, -1.2, HDR(2.6, 2.3, 1.6));
  for (const dx of [-5, 5]) { cyl(g, .25, .2, .5, X + dx, .25, FAC + .6, flat('#9a8a78')); const leaf = flat('#3a8a4a'); for (let i = 0; i < 9; i++) { const a = i / 9 * 6.283; const m = ball(g, .2, X + dx + Math.cos(a) * .2, .75 + (i % 3) * .15, FAC + .6 + Math.sin(a) * .15, leaf, [.5, 1.1, .2]); m.rotation.set(Math.sin(a) * .6, a, Math.cos(a) * .6); } }
  rig(scene, 'outside', X, { hemi: ['#fff6e8', '#8a8070', 1.8], key: ['#fff0d8', 26], fill: '#cfe0ff' });
  sets.outside = { g }; shadows(g);
}

// ---------------------------------------------------------------- OFFICE (x = 200): the police question Picasso
function buildOffice(scene) {
  const X = FX, g = new THREE.Group(); scene.add(g);
  box(g, 12, .1, 10, X, -.05, 1, painted(woodTex({ base: '#7a5a3e', rep: [6, 5] })));
  const WZ = -2.3; box(g, 12, 3.6, .1, X, 1.8, WZ - .05, painted(stoneTex({ base: '#b8a888', seam: '#a09070', bw: 512, bh: 512, rep: [4, 2] })));
  box(g, 12, .9, .06, X, .45, WZ + .01, flat('#5a4a34'));
  // window with Paris rooftops, a filing cabinet, a board with the case pinned on it
  const [wc, wg] = cvs(512, 400); wg.fillStyle = '#9ac4e0'; wg.fillRect(0, 0, 512, 400); wg.fillStyle = '#5a6a8a';
  for (let x = 0; x < 512; x += 64) { const hh = 150 + (x * 37 % 90); wg.fillRect(x, 400 - hh, 56, hh); wg.fillStyle = '#c8604a'; wg.fillRect(x + 20, 400 - hh - 30, 12, 30); wg.fillStyle = '#5a6a8a'; }
  box(g, 1.3, 1.2, .06, X + 1.9, 2.0, WZ + .02, flat('#3a2a20')); glowPlane(g, 1.15, 1.05, X + 1.9, 2.0, WZ + .06, ctex(wc), 1.1); box(g, .05, 1.05, .05, X + 1.9, 2.0, WZ + .1, flat('#3a2a20'));
  box(g, .6, 1.3, .5, X - 2.2, .65, WZ + .3, flat('#6a6a5a')); for (const y of [.3, .7, 1.1]) box(g, .2, .04, .02, X - 2.2, y, WZ + .56, flat('#d8c890'));
  box(g, 1.2, .9, .04, X - .6, 2.0, WZ + .02, flat('#a8784a'));
  const pin = (map, x, y, w, h, rz) => { const p = plane(g, w, h, x, y, WZ + .05, painted(map)); p.rotation.z = rz; };
  pin(dyn.paperMap, X - .85, 2.05, .32, .42, .06); pin(textTex([['?', 120, 110, '#c8323a']], 200, 220, '#f2ead6', '#000'), X - .35, 2.1, .25, .28, -.08);
  // the desk, a lamp, papers
  const desk = V(X, .78, -1.1); dyn.desk = desk;
  box(g, 1.6, .08, .8, desk.x, desk.y - .04, desk.z, flat('#5a3a24')); for (const dx of [-.72, .72]) box(g, .1, .74, .72, desk.x + dx, .37, desk.z, flat('#4a2e1c'));
  cyl(g, .08, .1, .04, desk.x - .55, desk.y + .02, desk.z - .2, flat('#2a5a3a')); cyl(g, .012, .012, .35, desk.x - .55, desk.y + .2, desk.z - .2, flat('#2a2a2a'));
  const sh = new THREE.Mesh(new THREE.CylinderGeometry(.06, .16, .14, 20, 1, true), new THREE.MeshLambertMaterial({ color: '#2a6a4a', side: THREE.DoubleSide })); sh.position.set(desk.x - .55, desk.y + .4, desk.z - .1); g.add(sh);
  lamp(g, new THREE.SphereGeometry(.04, 10, 8), desk.x - .55, desk.y + .36, desk.z - .1, HDR(3.2, 2.8, 1.8));
  box(g, .3, .01, .4, desk.x + .2, desk.y + .005, desk.z, flat('#f4ece0'), [0, .2, 0]); box(g, .28, .015, .36, desk.x + .45, desk.y + .01, desk.z + .05, flat('#d8c8a0'), [0, -.15, 0]);
  const L = rig(scene, 'office', X, { hemi: ['#f0e6d0', '#4a3a30', 1.25], key: ['#ffe0b0', 20], fill: '#a8b8e0', rim: '#ffd8a0' });
  { const p = new THREE.PointLight('#ffc880', 2.2, 3.5, 1.4); p.position.set(desk.x - .55, desk.y + .45, desk.z + .1); L.add(p); }
  sets.office = { g }; shadows(g);
}

// ---------------------------------------------------------------- SHOP (x = 300): an art dealer in Florence
function buildShop(scene) {
  const X = DX, g = new THREE.Group(); scene.add(g);
  box(g, 12, .1, 10, X, -.05, 1, painted(stoneTex({ base: '#c87a50', seam: '#a85a38', bw: 128, bh: 128, rep: [7, 6] })));
  const WZ = -2.4; box(g, 12, 3.8, .1, X, 1.9, WZ - .05, painted(stoneTex({ base: '#e8c890', seam: '#d0ac70', bw: 512, bh: 512, rep: [3, 2] })));
  // an arched window onto Florence: the dome
  const [fc, fg] = cvs(512, 640); const gr = fg.createLinearGradient(0, 0, 0, 640); gr.addColorStop(0, '#f6c088'); gr.addColorStop(1, '#fbe2b8'); fg.fillStyle = gr; fg.fillRect(0, 0, 512, 640);
  fg.fillStyle = '#c8603a'; fg.beginPath(); fg.moveTo(140, 520); fg.bezierCurveTo(150, 300, 362, 300, 372, 520); fg.fill(); fg.fillStyle = '#f4ece0'; fg.fillRect(236, 290, 40, 40); fg.fillStyle = '#e8dcc4'; fg.fillRect(100, 520, 312, 120);
  fg.strokeStyle = '#f4ece0'; fg.lineWidth = 6; for (let i = 1; i < 6; i++) { fg.beginPath(); fg.moveTo(256 + (i - 3) * 40, 520); fg.quadraticCurveTo(256 + (i - 3) * 30, 360, 256, 330); fg.stroke(); }
  fg.fillStyle = '#d87a50'; for (let x = 0; x < 512; x += 70) fg.fillRect(x, 560 - (x % 3) * 20, 60, 120);
  const win = glowPlane(g, 1.3, 1.6, X + 1.6, 1.9, WZ + .02, ctex(fc), 1.1);
  box(g, .1, 1.7, .1, X + .9, 1.85, WZ + .04, flat('#5a3a24')); box(g, .1, 1.7, .1, X + 2.3, 1.85, WZ + .04, flat('#5a3a24'));
  const arch = new THREE.Mesh(new THREE.TorusGeometry(.7, .06, 8, 24, Math.PI), flat('#5a3a24')); arch.position.set(X + 1.6, 2.7, WZ + .04); g.add(arch);
  // the shop sign (on the wall), frames, a sculpture, the table with the easel
  plane(g, 1.6, .36, X - 1.0, 3.0, WZ + .02, painted(textTex([['ANTICHITÀ · FIRENZE', 56, 64, '#f2d080']], 1024, 128, '#3a2a20', '#000', { border: '#d8b060' })));
  const gold = flat('#d8a840');
  for (const [dx, y, w, h, s] of [[-2.2, 1.9, .7, .9, 3], [-1.2, 2.0, .9, .7, 8], [-.2, 1.9, .6, .8, 13]]) { box(g, w + .12, h + .12, .05, X + dx, y, WZ + .02, gold); plane(g, w, h, X + dx, y, WZ + .05, painted(artTex(s))); }
  cyl(g, .2, .2, .9, X - 2.6, .45, -1.4, flat('#e8e0d0')); ball(g, .2, X - 2.6, 1.1, -1.4, flat('#f4ece0'), [1, 1.2, 1]);
  const T0 = V(X, .76, -1.25); dyn.shopTable = T0;
  box(g, 1.4, .07, .7, T0.x, T0.y - .035, T0.z, flat('#6a4428')); for (const dx of [-.62, .62]) box(g, .08, .72, .6, T0.x + dx, .36, T0.z, flat('#4a2e1c'));
  // the dealer's magnifying glass and a ledger
  box(g, .3, .03, .4, T0.x - .4, T0.y + .015, T0.z + .05, flat('#7a2a2a'));
  rig(scene, 'shop', X, { hemi: ['#fff0d8', '#8a5a40', 1.6], key: ['#ffd8a8', 24], rim: '#ffc890' });
  sets.shop = { g }; shadows(g);
}

// ---------------------------------------------------------------- PHOTO (x = 400): the photo studio, no painting on the stand
function buildPhoto(scene) {
  const X = PX, g = new THREE.Group(); scene.add(g);
  box(g, 12, .1, 10, X, -.05, 1, painted(woodTex({ base: '#6a4a34', rep: [6, 5] })));
  const WZ = -2.4; box(g, 12, 3.6, .1, X, 1.8, WZ - .05, flat('#4a4a5a'));
  // a grey backdrop cloth hanging in a curve, the big wooden camera on its tripod, an empty display stand
  const bd = new THREE.Mesh(new THREE.CylinderGeometry(2.2, 2.2, 3.2, 32, 1, true, -Math.PI / 2.6, Math.PI / 1.3), new THREE.MeshLambertMaterial({ color: '#8a8a9a', side: THREE.DoubleSide }));
  bd.position.set(X - .2, 1.6, WZ + 2.0); bd.rotation.y = Math.PI; g.add(bd);
  const stand = V(X - .3, 0, -1.6); dyn.stand = stand;
  for (const a of [0, 2.1, 4.2]) cyl(g, .015, .015, 1.4, stand.x + Math.cos(a) * .2, .65, stand.z + Math.sin(a) * .2, flat('#5a3a24'), [Math.sin(a) * .15, 0, -Math.cos(a) * .15], 6);
  box(g, .7, .05, .08, stand.x, 1.15, stand.z + .05, flat('#5a3a24')); box(g, .05, 1.0, .05, stand.x, 1.6, stand.z - .02, flat('#5a3a24'));
  const cam = V(X + 1.1, 0, -.6); dyn.camPos = cam;
  for (const a of [0, 2.1, 4.2]) cyl(g, .018, .018, 1.3, cam.x + Math.cos(a) * .22, .62, cam.z + Math.sin(a) * .22, flat('#3a2a20'), [Math.sin(a) * .17, 0, -Math.cos(a) * .17], 6);
  box(g, .4, .4, .45, cam.x, 1.45, cam.z, flat('#7a4a28')); box(g, .3, .3, .3, cam.x - .3, 1.45, cam.z - .2, flat('#2a2a2a'), [0, .5, 0]); cyl(g, .1, .1, .14, cam.x - .45, 1.45, cam.z - .33, flat('#c8a040'), [Math.PI / 2, .5, Math.PI / 2], 16);
  box(g, .5, .6, .05, cam.x + .1, 1.8, cam.z + .1, new THREE.MeshLambertMaterial({ color: '#2a2a2a' }), [0, 0, 0]);
  // studio lamps (big reflector dishes)
  for (const dx of [-2.2, 2.4]) { cyl(g, .02, .02, 2.0, X + dx, 1.0, -1.4, flat('#2a2a2a'), [0, 0, 0], 6); const d = new THREE.Mesh(new THREE.ConeGeometry(.35, .3, 20, 1, true), new THREE.MeshLambertMaterial({ color: '#d8d8e0', side: THREE.DoubleSide })); d.position.set(X + dx, 2.1, -1.4); d.rotation.x = Math.PI / 2.4; g.add(d); lamp(g, new THREE.SphereGeometry(.08, 10, 8), X + dx, 2.1, -1.3, HDR(3.4, 3.2, 2.8)); }
  rig(scene, 'photo', X, { hemi: ['#e8e8f8', '#3a3448', 1.3], key: ['#f0f0ff', 24], fill: '#a8b8ff', rim: '#ffe0b0' });
  sets.photo = { g }; shadows(g);
}

// ---------------------------------------------------------------- CAST (everyone in costume)
const MAN = { bodyW: 186, limb: 15, collar: true };
export const LOOK = {
  peru: { ...MAN, cloth: '#f2eee4', hairStyle: 'crop', hairColor: '#2a1a14', mustache: '#2a1a14', hat: 'flatcap', hatColor: '#5a5448', height: 1.72, pants: '#3a3a44', pocket: true },
  peruShirt: { ...MAN, cloth: '#c8b48a', hairStyle: 'crop', hairColor: '#2a1a14', mustache: '#2a1a14', hat: 'flatcap', hatColor: '#5a5448', height: 1.72, pants: '#3a3a44', buttons: '#f4ece0' },
  peruSuit: { ...MAN, cloth: '#4a4a5a', hairStyle: 'crop', hairColor: '#2a1a14', mustache: '#2a1a14', hat: 'bowler', hatColor: '#2a2630', height: 1.72, pants: '#3a3a44', tie: '#c8323a' },
  work1: { ...MAN, cloth: '#f2eee4', hairStyle: 'crop', hairColor: '#6a4a2a', hat: 'flatcap', hatColor: '#3a4a5a', height: 1.85, pants: '#4a4038', pocket: true },
  work2: { ...MAN, cloth: '#f2eee4', hairStyle: 'crop', hairColor: '#c89a5a', beard: true, height: 1.9, pants: '#2e3a4a', pocket: true },
  guard: { ...MAN, cloth: '#2a3a6a', buttons: '#f0c040', hairStyle: 'crop', hairColor: '#8a8a8a', mustache: '#8a8a8a', hat: 'kepi', hatColor: '#2a3a6a', hatBand: '#c8323a', height: 1.92, bodyW: 204, pants: '#c8323a' },
  painter: { ...MAN, cloth: '#8a5a3a', hairStyle: 'crop', hairColor: '#6a6a6a', beard: true, hat: 'beret', hatColor: '#2a2a34', height: 1.85, pants: '#3a3430', glasses: true },
  photog: { ...MAN, cloth: '#5a6a4a', hairStyle: 'crop', hairColor: '#c88a4a', mustache: '#c88a4a', glasses: true, height: 1.8, pants: '#3a3a30', buttons: '#e8d8a0' },
  inspector: { ...MAN, cloth: '#3a3a44', hairStyle: 'crop', hairColor: '#4a3a30', mustache: '#4a3a30', hat: 'bowler', height: 1.95, bodyW: 200, pants: '#2a2a34', tie: '#8a2a2a' },
  picasso: { ...MAN, cloth: '#f4f0e6', pattern: 'breton', stripe: '#23305a', hairStyle: 'crop', hairColor: '#1a1414', height: 1.78, pants: '#2a2a34' },
  kafka: { ...MAN, cloth: '#2a2a30', hairStyle: 'crop', hairColor: '#141010', hat: 'bowler', hatColor: '#1e1a22', height: 1.9, bodyW: 170, pants: '#24242a', tie: '#4a4a5a' },
  dealer: { ...MAN, cloth: '#6a4a3a', hairStyle: 'crop', hairColor: '#b8b8b8', mustache: '#d8d8d8', glasses: true, height: 1.85, bodyW: 210, pants: '#4a3a30', buttons: '#e8c060' },
  cara1: { ...MAN, cloth: '#1e1e2a', buttons: '#e8c060', hairStyle: 'crop', hairColor: '#2a1a14', mustache: '#2a1a14', hat: 'kepi', hatColor: '#1e1e2a', hatBand: '#c8323a', height: 1.95, pants: '#1e1e2a' },
  cara2: { ...MAN, cloth: '#1e1e2a', buttons: '#e8c060', hairStyle: 'crop', hairColor: '#4a3020', hat: 'kepi', hatColor: '#1e1e2a', hatBand: '#c8323a', height: 1.9, pants: '#1e1e2a' },
  boy: { ...MAN, cloth: '#8a6a4a', hairStyle: 'crop', hairColor: '#c88a4a', hat: 'flatcap', hatColor: '#6a5a48', height: 1.4, bodyW: 160, pants: '#4a4a5a' },
  // 1911 visitors: men in suits and hats, women in long dresses and wide hats
  m1: { ...MAN, cloth: '#5a4a3a', hairStyle: 'crop', hairColor: '#3a2a20', hat: 'bowler', height: 1.9, pants: '#3a3028', tie: '#2a4a6a' },
  m2: { ...MAN, cloth: '#3a4a5a', hairStyle: 'crop', hairColor: '#8a6a4a', mustache: '#8a6a4a', hat: 'flatcap', hatColor: '#4a4a40', height: 1.85, pants: '#2a2a34' },
  m3: { ...MAN, cloth: '#6a6a72', hairStyle: 'crop', hairColor: '#d8d8d8', beard: true, hat: 'bowler', hatColor: '#4a4040', height: 1.95, pants: '#4a4a52' },
  w1: { bodyW: 186, limb: 15, collar: true, cloth: '#8a5a8a', hairStyle: 'bun', hairColor: '#5a3020', hat: 'ladyhat', hatColor: '#f2e6d0', hatBand: '#8a3a6a', height: 1.8, body: 'robe' },
  w2: { bodyW: 186, limb: 15, collar: true, cloth: '#3a6a8a', hairStyle: 'long', hairColor: '#c89a5a', hat: 'ladyhat', hatColor: '#e8d8b8', hatBand: '#3a5a8a', height: 1.75, body: 'robe' },
  w3: { bodyW: 186, limb: 15, collar: true, cloth: '#a85a4a', hairStyle: 'bun', hairColor: '#2a1a14', hat: 'ladyhat', hatColor: '#3a2a2a', hatBand: '#e8c060', height: 1.78, body: 'robe' },
  // today: tourists with phones
  t1: { ...MAN, cloth: '#e8a83a', hairStyle: 'crop', hairColor: '#2a1a14', height: 1.85, pants: '#3a5a8a' },
  t2: { bodyW: 186, limb: 15, collar: true, cloth: '#e8483a', hairStyle: 'long', hairColor: '#f0c860', height: 1.75 },
  t3: { ...MAN, cloth: '#3aa87a', hairStyle: 'spiky', hairColor: '#1a1414', height: 1.8, pants: '#2e2e3a', glasses: true },
  t4: { bodyW: 186, limb: 15, collar: true, cloth: '#6a5ad8', hairStyle: 'bun', hairColor: '#4a2a1a', height: 1.7 },
};

// ---------------------------------------------------------------- TIMES + CAMERA (every key pinned to a word)
let T;
function times() {
  T = {
    walked: W('walked'), reason: W('reason'), monday: W('Monday') - .35, man2: W('man', 2) - .15, lifts: W('lifts'), four1: W('four') - .05, wraps: W('wraps'), walks: W('walks'),
    see: W('see') - .3, helped: W('helped'), every: W('Every') - .1, nobody: W('nobody'),
    next: W('Next') - .1, empty1: W('Empty') - .1, guards: W('guards') - .2, photogs: W('photographers'), wasnt: W("wasn't") - .25,
    shuts: W('shuts') - .35, face: W('face') - .3, police: W('Police') - .1, picasso: W('Picasso'),
    reopens: W('Then') - .1, strange: W('strange'), first: W('first') - .3, stare: W('stare') - .35, four2: W('Four', 2) - .1, kafka: W('Franz') - .1,
    two: W('Two') - .1, dealer: W('dealer'), caught: W('caught') - .45,
    twist: W('But') - .1, before: W('Before') - .05, made: W('made') - .35, became: W('became') - .3, disappearing: W('disappearing'), follow: W('Follow') - .1,
  };
}
const MZ = WALLZ + .06;
function cameraPath() {
  const c = (t, pos, look, fov = 52, o = {}) => ({ t, move: 'cut', pos, look, fov, creep: .35, ...o });
  const g = (t, pos, look, fov = 52, dur = 1.2, o = {}) => ({ t, dur, move: 'glide', pos, look, fov, creep: .2, ...o });
  const wh = (t, pos, look, fov = 52, o = {}) => ({ t, dur: .3, move: 'whip', pos, look, fov, creep: .3, ...o });
  const keys = [
    // HOOK: low and wide, he lifts her off the wall... then walks to the side door with her (the camera follows)
    { t: 0, move: 'cut', pos: [GX - .3, 1.15, 1.5], look: [GX + .25, 1.35, WALLZ], fov: 54, creep: .3, roll: .06 },
    g(T.reason + .4, [GX + 1.5, 1.3, 1.9], [GX + 3.2, 1.2, -1.0], 54, 2.9, { roll: -.04 }),
    // the Louvre's front, closed (a Monday)
    c(T.monday, [OX - .6, 1.0, 3.4], [OX + .3, 2.6, FAC], 58, { roll: -.05, creep: .45 }),
    // the act, slowly: his smock and the wall, the four hooks, the wrap, out the door
    c(T.man2, [GX + 1.0, 1.35, .9], [GX + .2, 1.4, WALLZ], 48, { roll: .04 }),
    c(T.four1, [GX - .45, 1.6, -1.25], [GX - .05, 1.55, WALLZ], 52, { creep: .6 }),
    c(T.wraps, [GX - .8, 1.2, .6], [GX + .4, 1.2, -1.8], 50),
    g(T.walks + .9, [GX + 2.4, 1.2, .9], [GX + 3.9, 1.1, -1.1], 50, 1.2),
    // flashback: he built the glass cases
    c(T.see, [GX - .5, 1.3, 1.0], [GX + .1, 1.4, WALLZ], 48, { roll: -.05 }),
    c(T.helped, [GX + .5, 1.55, -1.0], [GX + .05, 1.5, WALLZ], 42, { creep: .5 }),
    // same smocks: workers walk past a guard reading a newspaper
    c(T.every, [GX - 1.2, 1.4, 3.6], [GX - .6, 1.15, -1.0], 54, { roll: .05 }),
    g(T.nobody + .8, [GX - 2.2, 1.35, .9], [GX - 3.2, 1.3, -1.5], 46, 1.0),
    // next morning: the painter, then the empty wall
    c(T.next, [GX + 1.4, 1.3, 1.8], [GX + .2, 1.25, -1.2], 54),
    c(T.empty1, [GX, 1.55, -.6], [GX, 1.55, WALLZ], 46, { creep: .9 }),
    c(T.guards, [GX + .6, 1.4, 1.4], [GX + .2, 1.45, -1.3], 48, { roll: -.04 }),
    // she wasn't: the photo studio, an empty stand
    c(T.wasnt, [PX + .4, 1.3, 2.0], [PX - .1, 1.2, -1.4], 52, { creep: .6, roll: .05 }),
    // a week shut; newspapers everywhere
    c(T.shuts, [OX + .2, 1.1, 3.0], [OX, 1.6, FAC], 56, { creep: .4 }),
    c(T.face, [OX + 1.2, 1.4, 2.6], [OX + 2.1, 1.35, -.7], 50, { roll: -.05 }),
    // the police question Picasso
    c(T.police, [FX - .3, 1.35, 2.0], [FX, 1.1, -1.2], 52),
    c(T.picasso, [FX + .9, 1.4, .9], [FX + .55, 1.45, -.7], 44, { creep: .5 }),
    // it reopens: the queue, the crowd at the empty wall, Kafka
    c(T.reopens, [OX, 1.2, 3.6], [OX, 1.8, FAC], 56, { creep: .4 }),
    c(T.first, [OX - 3.6, 1.5, 2.6], [OX + .2, 1.2, -1.8], 54, { roll: .04 }),
    g(T.stare - .05, [OX - 3.0, 1.5, 2.4], [OX + .6, 1.2, -1.8], 52, .6),
    c(T.stare, [GX, 2.05, 3.2], [GX, 1.45, WALLZ], 50, { creep: .5 }),
    c(T.four2, [GX + .05, 1.6, -1.2], [GX, 1.55, WALLZ], 52, { creep: .6 }),
    c(T.kafka, [GX + 1.2, 1.6, 2.3], [GX + .35, 1.45, -.8], 52, { creep: .5 }),
    // Florence, two years later: the dealer; caught
    c(T.two, [DX - .9, 1.3, 1.9], [DX + .1, 1.2, -1.3], 52, { roll: -.04 }),
    c(T.dealer, [DX - .1, 1.25, .7], [DX - .3, 1.1, -1.25], 44, { creep: .5 }),
    c(T.caught, [DX + .2, 1.4, 2.6], [DX + .2, 1.2, -1.3], 56),
    // the twist: before 1911 nobody looked at her... today, everyone does
    wh(T.twist, [GX + 1.2, 1.4, 2.6], [GX, 1.3, -1.6], 56),
    g(T.before + 1.0, [GX + .2, 1.3, 2.2], [GX, 1.4, -1.6], 54, 1.2),
    c(T.made, [GX - .3, 1.5, 2.6], [GX, 1.45, WALLZ], 52, { roll: .05, creep: .5 }),
    c(T.became, [GX, 1.55, -.45], [GX, 1.55, WALLZ], 46, { creep: .9 }),
  ];
  const cp = new CamPath(keys, { fps: FPS, creep: .35, drift: .14 });
  cp.kick(T.empty1 + .1, .25); cp.kick(T.wasnt + .3, .3); cp.kick(T.caught + .5, .4);
  return cp;
}

// ---------------------------------------------------------------- SETUP
export async function setup(ctx) {
  C = ctx; W = wordTimes(ctx.words); times();
  DUR = Math.ceil((ctx.words[ctx.words.length - 1].end + 1.2) * FPS) / FPS;
  const { scene } = ctx;
  scene.background = new THREE.Color('#2a3048');
  dyn.monaTex = monaTex(false); dyn.monaTexW = monaTex(true); dyn.monaCanvas = dyn.monaTex.image;
  buildGallery(scene); buildOutside(scene); buildOffice(scene); buildShop(scene); buildPhoto(scene);
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, scene);
  for (const k of ['picasso', 'inspector']) cast[k + 'S'] = new Toon({ ...LOOK[k], body: 'seat' }, scene);
  dyn.armL = new Arm3D(scene, cast.peru); dyn.armR = new Arm3D(scene, cast.peru);
  dyn.sparkle = new Smoke(scene, { color: '#ffe680', maxPoints: 200, H: ctx.H, additive: true });
  // a newspaper in someone's hand, the painting held by the dealer: loose planes moved per frame
  dyn.handPaper = new THREE.Mesh(new THREE.PlaneGeometry(.3, .39), new THREE.MeshLambertMaterial({ map: dyn.paperMap, side: THREE.DoubleSide })); scene.add(dyn.handPaper);
  dyn.cam = cameraPath();
}

// ---------------------------------------------------------------- PER FRAME
const GRADE = { gallery: [1.03, 1.0, .95], outside: [1.0, 1.0, 1.0], office: [1.04, .99, .93], shop: [1.06, 1.0, .9], photo: [.96, .98, 1.06] };
const SHADE = { gallery: '#e6dce4', outside: '#e4e0e8', office: '#e0d8dc', shop: '#ecdcd0', photo: '#d8d8ec' };
const walkTo = (t, t0, t1, a, b) => { const k = S(lin(t, t0, t1)); return [lerp(a.x, b.x, k), lerp(a.z, b.z, k), t > t0 && t < t1]; };

export function frame(t, ctx) {
  const { cam } = ctx;
  const cp = dyn.cam.apply(cam, t);
  const px = cam.position.x;
  let where = 'gallery', best = 1e9; for (const [k, x] of Object.entries(SETX)) { const d = Math.abs(px - x); if (d < best) { best = d; where = k; } }
  for (const k of Object.keys(sets)) sets[k].g.visible = k === where;
  for (const [k, L] of Object.entries(dyn.rigs)) L.visible = k === where;
  ctx.scene.fog = new THREE.Fog('#2a2a34', 30, 80);
  for (const c of Object.values(cast)) { c.hide(); c.mesh.rotation.z = 0; }
  dyn.armL.hide(); dyn.armR.hide(); dyn.handPaper.visible = false;
  dyn.sparkle.wisps.length = 0;

  const tint = [1, 1, 1].map((v, i) => v / GRADE[where][i]), shadeC = SHADE[where];
  const bl = (seed, ...sw) => blinkAt(t, seed, sw, FPS);
  const keyPos = dyn.keys[where].position;
  const put = (name, x, z, p, { y = 0, scale = 1, pitch = 0 } = {}) => {
    const c = cast[name]; c.show(); c.place(x, y, z, cam, tint, scale, pitch);
    c.draw({ shade: shadeC, lit: -1, rim: RIM, ...p }); c.castFrom(keyPos); return c;
  };
  const walkP = (on, ph = 0) => on ? { bob: Math.abs(Math.sin(t * 9 + ph)) * 9, armL: [18 + Math.sin(t * 9 + ph) * 18, 10], armR: [18 - Math.sin(t * 9 + ph) * 18, 10] } : {};
  const idle = (ph = 0) => ({ bob: Math.abs(Math.sin(t * 2.2 + ph)) * 3 });
  let focus = null;
  const look = { sat: 1.12, lift: [.05, .045, .08], bloom: .6, vignette: .32, tint: GRADE[where], ao: .6, aoRadius: .4, contrast: 1.06 };

  // ================= GALLERY =================
  if (where === 'gallery') {
    const before = t >= T.twist && t < T.made, modern = t >= T.made;
    const monday = t < T.see || (t >= T.every && t < T.next);
    const empty = (t >= T.next && t < T.twist);
    dyn.rope.visible = modern; dyn.glassCase.visible = modern || (t >= T.see && t < T.every && t >= T.helped);
    dyn.galSun.intensity = monday ? .9 : 1.6; look.tint = monday ? [.92, .96, 1.08] : GRADE.gallery;
    if (monday) { look.vignette = .42; }
    dyn.monaWink.visible = t >= T.follow + .3; dyn.monaFace.visible = !dyn.monaWink.visible;
    // where is the painting?  on the wall / in his hands / a bundle under his arm / gone
    let monaOn = !empty, bundle = false, heldBy = null;
    const P0 = V(GX + .5, 0, WALLZ + .7);
    if (t < T.monday) {                                        // HOOK: lift, then carry to the door
      const lift = S(lin(t, .05, .6)), [x, z, w] = walkTo(t, T.walked, T.reason + .4, P0, V(DOOR.x - .25, 0, DOOR.z + .2));
      const P = put('peru', x, z, { expr: 'focused', look: t < T.walked ? 0 : .7, gazeX: .5, blink: bl(1), ...(w ? walkP(true) : idle()), noArmL: true, noArmR: true });
      const held = t < T.walked ? MONA.clone().add(V(.35 * lift, .02 * lift, .5 * lift)) : P.toWorld(0, 470).add(V(0, 0, .12));
      dyn.mona.position.copy(held); heldBy = P; monaOn = true;
      dyn.armL.set(-1, held.clone().add(V(-.3, -.05, 0)), { sag: .05 }); dyn.armR.set(1, held.clone().add(V(.3, -.05, 0)), { sag: .05 });
      focus = held;
    } else if (t >= T.man2 && t < T.see) {                     // the act, slowly
      const lift = S(lin(t, T.lifts, T.lifts + .7)), wrapK = lin(t, T.wraps, T.wraps + .5);
      const [x, z, w] = walkTo(t, T.walks, T.walks + 1.6, P0, V(DOOR.x - .25, 0, DOOR.z + .2));
      const shirt = t >= T.wraps + .25;
      const nm = shirt ? 'peruShirt' : 'peru';
      const P = put(nm, x, z, { expr: t >= T.wraps ? 'smug' : 'focused', look: w ? .7 : -.2, gazeX: w ? .6 : -.3, blink: bl(2), ...(w ? walkP(true) : idle()), noArmL: true, noArmR: true });
      let held = MONA.clone().add(V(.35 * lift, .02 * lift, .5 * lift));
      if (t >= T.wraps) held = held.lerp(P.toWorld(0, 480).add(V(0, 0, .14)), S(wrapK));
      if (shirt) { bundle = true; monaOn = false; dyn.bundle.position.copy(held); } else dyn.mona.position.copy(held);
      dyn.armL.armT = null; dyn.armL.set(-1, held.clone().add(V(-.3, -.05, 0)), { sag: .05 }); dyn.armR.set(1, held.clone().add(V(.3, -.05, 0)), { sag: .05 });
      dyn.armL.toon = cast[nm]; dyn.armR.toon = cast[nm];
      focus = held;
    } else if (t >= T.see && t < T.every) {                    // flashback: he fits the glass case
      const P = put('peru', GX + .55, WALLZ + .6, { expr: 'focused', look: -.6, gazeX: -.7, blink: bl(3), ...idle(), armL: [80 + Math.sin(t * 7) * 8, 40], armR: [30, 20], propL: undefined }, {});
      put('work1', GX - .65, WALLZ + .75, { expr: 'neutral', look: .5, gazeX: .6, blink: bl(4), ...idle(1), armR: [70, 30], armL: [70, 30] }, { scale: .97 });
      dyn.mona.position.copy(MONA); focus = V(GX + .2, 1.5, WALLZ + .3);
    } else if (t >= T.every && t < T.next) {                   // workers in white smocks pass the guard
      const k = (t - T.every) / 3.2;
      for (const [nm, ph, z] of [['work1', 0, -.4], ['peru', .9, -.1], ['work2', 1.8, .2]]) {
        const x = GX + 2.4 - (k * 4.2 + ph * .5) % 6; put(nm, x, z, { expr: nm === 'peru' ? 'smug' : 'neutral', look: -.6, gazeX: -.6, blink: bl(5 + ph * 3), ...walkP(true, ph) });
      }
      put('guard', GX - 3.2, -1.5, { expr: 'neutral', look: .2, lid: .2, blink: bl(8), armL: [70, 60], armR: [70, 60] }, { y: -.05 });
      const G = cast.guard; dyn.handPaper.visible = true; dyn.handPaper.position.copy(G.toWorld(0, 520).add(V(0, 0, .16))); dyn.handPaper.lookAt(cam.position);
      dyn.mona.position.copy(MONA); focus = V(GX - 1.6, 1.2, -1.0);
    } else if (t >= T.next && t < T.twist) {                   // the empty wall: the painter, the guard; later the crowd and Kafka
      if (t < T.wasnt) {
        const [x, z, w] = walkTo(t, T.next, T.next + 1.4, V(GX + 2.6, 0, .3), V(GX + .55, 0, -1.2));
        const shrug = t >= T.guards;
        put('painter', x, z, { expr: t >= T.empty1 ? 'surprised' : 'smile', look: -.4, gazeX: -.5, blink: bl(9, T.empty1), ...(w ? walkP(true) : idle()), armL: w ? undefined : [40, 60], sweat: t >= T.empty1 + .3 ? .7 : 0 });
        if (shrug) put('guard', GX - .5, -1.0, { expr: 'neutral', look: .5, gazeX: .5, blink: bl(10), armL: [125, 70], armR: [125, 70], lid: .15, bob: Math.abs(Math.sin((t - T.guards) * 5)) * 6 * (t < T.guards + 1 ? 1 : 0) });
        focus = t >= T.empty1 && t < T.guards ? V(GX, 1.55, WALLZ) : V(GX + .2, 1.4, -1.1);
      } else {                                                 // reopened: the crowd looks at four hooks
        const crowd = [['m1', -1.2, -.6], ['w1', -.55, -.75], ['kafka', .35, -.7], ['m2', 1.0, -.55], ['w2', -.95, .05], ['m3', .7, .1], ['w3', .05, .3]];
        const kaf = t >= T.kafka;
        crowd.forEach(([nm, x, z], i) => (t >= T.four2 && t < T.kafka) || (kaf && z > -.3) ? 0 : put(nm, GX + x, z, { expr: nm === 'kafka' && kaf ? 'worried' : 'neutral', back: !(nm === 'kafka' && kaf), look: 0, blink: bl(11 + i), ...idle(i), armL: [20, 10], armR: [20, 10] }));
        focus = kaf ? cast.kafka.toWorld(0, 200) : V(GX, 1.55, WALLZ);
      }
      monaOn = false;
    } else if (before) {                                       // 1910: everyone walks past her
      const k = (t - T.twist);
      put('m1', GX - 1.8 + k * .5, -.9, { expr: 'neutral', look: .6, gazeX: .7, blink: bl(20), ...walkP(true) });
      put('w1', GX + 1.9 - k * .45, -.6, { expr: 'smile', look: 1, gazeX: 1, blink: bl(21), ...walkP(true, 1) });
      put('guard', GX - 2.6, -1.6, { expr: 'neutral', look: .3, lid: .45, blink: 1, armL: [20, 10], armR: [20, 10] });
      put('m2', GX + 2.4, -1.5, { expr: 'smile', look: .9, gazeX: .9, blink: bl(22), ...idle(2) });
      dyn.mona.position.copy(MONA); focus = V(GX, 1.4, -1.2);
    } else if (modern) {                                       // today: a wall of phones
      dyn.mona.position.copy(MONA);
      const crowd = [['t1', -1.3, -.4], ['t2', -.6, -.55], ['t3', .15, -.5], ['t4', .85, -.45], ['w2', 1.5, -.3], ['m2', -1.0, .3], ['t1', 0, 0]];
      crowd.slice(0, 6).forEach(([nm, x, z], i) => put(nm, GX + x, z, { back: true, armR: [150, 30], propR: 'phone', armL: [20, 10], ...idle(i) }));
      const fl = [0, .37, .81, 1.12, 1.55, 1.9, 2.3, 2.71, 3.1]; let f = 0; for (const o of fl) { const d = t - T.made - o; if (d >= 0 && d < .1) f = Math.max(f, 1 - d / .1); }
      look.flash = f * .35; focus = V(GX, 1.55, WALLZ);
      if (t >= T.became) dyn.sparkle.wisps.push({ n: 16, size: .03, alpha: .9, speed: .6, seed: 5, path: (u, tt, i) => { const a = i * 2.4 + tt * 1.5; return [MONA.x + Math.cos(a) * .45, MONA.y + Math.sin(a) * .55, MONA.z + .1]; } });
    } else { dyn.mona.position.copy(MONA); }
    dyn.mona.visible = monaOn; dyn.bundle.visible = bundle;
  }

  // ================= OUTSIDE =================
  if (where === 'outside') {
    const open = t >= T.reopens + .4;
    dyn.sign.material.map = open || t < T.shuts ? (t < T.shuts ? dyn.signClosed : dyn.signOpen) : dyn.signClosed; dyn.sign.material.needsUpdate = true;
    const doorK = t >= T.reopens ? S(lin(t, T.reopens + .1, T.reopens + .8)) : 0;
    dyn.doorL.position.x = OX - .4 - doorK * .55; dyn.doorR.position.x = OX + .4 + doorK * .55;
    if (t >= T.shuts && t < T.face) {                          // a guard locks up
      put('guard', OX + .2, FAC + .6, { expr: 'angry', look: .3, back: false, blink: bl(30), armR: [100, 40], armL: [20, 10] });
    }
    if (t >= T.face && t < T.police) {                         // the kiosk: her face everywhere; a newsboy shouts
      const B = put('boy', dyn.kiosk.x - .8, dyn.kiosk.z + .45, { expr: 'laugh', look: .3, blink: bl(31), mouth: Math.abs(Math.sin(t * 9)) * .8, armR: [150 + Math.sin(t * 8) * 12, 20], armL: [20, 10] });
      dyn.handPaper.visible = true; dyn.handPaper.position.copy(B.toWorld(70, 260).add(V(0, 0, .1))); dyn.handPaper.lookAt(cam.position);
      put('m1', dyn.kiosk.x - 1.6, dyn.kiosk.z + .1, { expr: 'surprised', look: .4, gazeX: .5, blink: bl(32), ...idle() });
      put('w1', dyn.kiosk.x + .9, dyn.kiosk.z + .5, { expr: 'surprised', look: -.4, gazeX: -.5, blink: bl(33), ...idle(1) });
      focus = V(dyn.kiosk.x - .5, 1.4, dyn.kiosk.z + .3);
    }
    if (t >= T.reopens && t < T.stare) {                       // the queue
      const q = [['m1', -.8], ['w1', -1.5], ['m2', -2.2], ['w2', -2.9], ['m3', -3.6], ['kafka', -4.3], ['w3', -5.0], ['boy', -5.6]];
      if (t >= T.first - .1) q.forEach(([nm, dx], i) => put(nm, OX + dx, FAC + 1.3 + (i % 2) * .15, { expr: 'neutral', look: .8, gazeX: .8, blink: bl(40 + i), ...idle(i), armL: [20, 10], armR: [20, 10] }));
      focus = V(OX - 1.5, 1.3, FAC + 1.3);
    }
  }

  // ================= OFFICE: Picasso questioned =================
  if (where === 'office') {
    const d = dyn.desk;
    put('inspectorS', d.x + .1, d.z - .55, { expr: t >= T.picasso ? 'angry' : 'focused', look: .45, gazeX: .5, blink: bl(50), armL: [70, 30], armR: [110, 20], brow: .6 }, { y: .52 - .272 * LOOK.inspector.height });
    put('picassoS', d.x + .65, d.z + .55, { expr: 'worried', look: -.5, gazeX: -.6, blink: bl(51, T.picasso), armL: [40, 60], armR: [40, 60], sweat: .9, bob: Math.abs(Math.sin(t * 14)) * 2 }, { y: .5 - .272 * LOOK.picasso.height });
    focus = t >= T.picasso ? cast.picassoS.toWorld(0, 200) : V(d.x, 1.1, d.z);
    look.vignette = .4;
  }

  // ================= SHOP: Florence, the dealer, caught =================
  if (where === 'shop') {
    const T0 = dyn.shopTable, caught = t >= T.caught + .3;
    dyn.mona.parent !== sets.shop.g && sets.shop.g.add(dyn.mona);
    dyn.mona.visible = true; dyn.mona.position.set(T0.x - .1, T0.y + .5, T0.z - .1); dyn.mona.rotation.set(-.25, 0, 0);
    put('dealer', T0.x - .55, T0.z - .5, { expr: caught ? 'smug' : 'surprised', look: .4, gazeX: .4, blink: bl(60, T.dealer), armR: [90, 20], armL: [20, 10] });
    put('peruSuit', T0.x + .75, T0.z - .3, { expr: caught ? 'worried' : 'proud', look: -.4, gazeX: -.5, blink: bl(61, T.caught), armL: caught ? [165, 10] : [20, 10], armR: caught ? [165, 10] : [20, 10], sweat: caught ? 1 : 0 });
    if (t >= T.caught) {
      const k = S(lin(t, T.caught, T.caught + .8));
      put('cara1', lerp(DX + 3.4, T0.x + 1.45, k), T0.z + .2, { expr: 'angry', look: -.5, gazeX: -.6, blink: bl(62), ...walkP(k < 1), armR: [80, 0], armL: [20, 10] });
      put('cara2', lerp(DX + 4.2, T0.x + 2.1, k), T0.z + .5, { expr: 'angry', look: -.5, gazeX: -.6, blink: bl(63), ...walkP(k < 1, 1) });
    }
    focus = V(T0.x, 1.2, T0.z);
  } else if (dyn.mona.parent !== sets.gallery.g) { sets.gallery.g.add(dyn.mona); dyn.mona.rotation.set(0, 0, 0); }

  // ================= PHOTO: she wasn't there =================
  if (where === 'photo') {
    put('photog', dyn.stand.x + .9, dyn.stand.z + .3, { expr: 'surprised', look: -.6, gazeX: -.7, blink: bl(70, T.wasnt + .2), armL: [130, 40], armR: [20, 10], sweat: .8 });
    put('guard', dyn.stand.x - .9, dyn.stand.z + .4, { expr: 'surprised', look: .6, gazeX: .5, blink: bl(71, T.wasnt + .2), armL: [20, 10], armR: [20, 10], sweat: .7 });
    focus = V(dyn.stand.x, 1.3, dyn.stand.z);
    look.vignette = .45;
  }

  dyn.sparkle.update(t);
  if (focus) Object.assign(look, { focus: cam.position.distanceTo(focus), coc: 3.0, range: 2.2 });
  look.blur = cp.moving > .15 ? 16 : 0;
  return look;
}

export function overlay() {}
