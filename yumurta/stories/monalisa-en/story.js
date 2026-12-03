// "In 1911, a man walked out of the Louvre with the Mona Lisa... and he's the reason you know her name."
// v2 (Dec 2026, user: "çok eksik var, detayları arttır, monalisayı gerçekçi yap, motoru geliştir"):
//  * the REAL paintings (Wikimedia Commons, public domain): the Mona Lisa, the Virgin of the Rocks, the Pastoral Concert,
//    the Wedding at Cana, hung edge to edge in gilt frames as in the Salon Carre. The end wink is painted on the real face.
//  * engine: zoom-dissolves rendered in the browser before the captions (story.CUTS), a split screen (look.split),
//    a blueprint card (cards.js), flying newspapers (Flyers), light beams with dust, running figures.
//  * dressed sets with dramatic light: a cold dawn with gold shafts for the theft, a night office under a swinging lamp,
//    a Florentine sunset, flash bulbs today.
// Sets (x): GALLERY 0, OUTSIDE 100, OFFICE 200, SHOP 300, PHOTO 400. Every cue is pinned to a word: W('word', n).
import * as THREE from 'three';
import { stoneTex, woodTex, painted, flat, rng, shade } from '/engine/src/paint.js';
import { Toon, Arm3D, blinkAt } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { Smoke, beam, Flyers } from '/engine/src/fx.js';
import { blueprintPaper, penLine, penRect, dimension, note } from '/engine/src/cards.js';
import { toonify, REF_LOOK } from '/engine/src/toonworld.js';

export const NAME = 'monalisa-en';
export const FPS = 30;
export let DUR = 53;
export const CUES = [];
export let CUTS = [];
export const CAPTION = { font: '"Nunito", "Arial Black", sans-serif', size: 74, weight: 900, stroke: .13, shadow: .2, y: .7, mode: 'word' };

const S = smoother;
const lin = (t, a, b) => Math.max(0, Math.min(1, (t - a) / (b - a)));
const lerp = (a, b, k) => a + (b - a) * k;
const V = (...a) => new THREE.Vector3(...a);
const HDR = (r, g, b) => new THREE.Color().setRGB(r, g, b);
const BASE = '/stories/monalisa-en/';

let C, W;
const cast = {}, sets = {}, dyn = {}, img = {};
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
function rig(scene, name, X, { hemi = ['#fff0dc', '#7a5a48', 1.5], key = ['#ffe4c0', 22], fill = '#cfe0ff', rim = '#ffe2b8', fillK = 9, rimK = 14 } = {}) {
  const L = new THREE.Group(); scene.add(L); (dyn.rigs ||= {})[name] = L; L.add(dyn['hemi_' + name] = new THREE.HemisphereLight(...hemi));
  dyn.keys ||= {}; dyn.keys[name] = spot(L, key[0], key[1], [X + 1.2, 3.4, 3.0], [X - .2, .5, -1.4], .9);
  spot(L, fill, fillK, [X - 3.0, 2.6, 3.0], [X, .8, -1.4], .8, 1024);
  spot(L, rim, rimK, [X - .5, 2.9, -1.0], [X + .3, 1.2, .5], .9, 1024);
  return L;
}

// ---------------------------------------------------------------- textures
function photoTex(im, crop = null, { tone = null } = {}) {
  const [sx, sy, sw, sh] = crop || [0, 0, im.width, im.height];
  const k = Math.min(1, 1024 / Math.max(sw, sh)), [c, g] = cvs(Math.round(sw * k), Math.round(sh * k));
  if (tone) g.filter = tone; g.drawImage(im, sx, sy, sw, sh, 0, 0, c.width, c.height);
  // varnish: a faint warm glaze and a darker rim, as old oil paintings read under gallery light
  g.filter = 'none'; const v = g.createRadialGradient(c.width / 2, c.height / 2, Math.min(c.width, c.height) * .3, c.width / 2, c.height / 2, Math.max(c.width, c.height) * .75);
  v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(30,18,4,.35)'); g.fillStyle = v; g.fillRect(0, 0, c.width, c.height);
  return ctex(c);
}
function textTex(lines, w, h, bg, fg, { font = '900 X Nunito, sans-serif', border = null } = {}) {
  const [c, g] = cvs(w, h); if (bg) { g.fillStyle = bg; g.fillRect(0, 0, w, h); }
  if (border) { g.strokeStyle = border; g.lineWidth = h * .05; g.strokeRect(h * .04, h * .04, w - h * .08, h - h * .08); }
  g.textAlign = 'center'; g.textBaseline = 'middle';
  for (const [s, size, y, col, f] of lines) { g.fillStyle = col || fg; g.font = (f || font).replace('X', size + 'px'); g.fillText(s, w / 2, y); }
  return ctex(c);
}
function damaskTex(base = '#7a2a2a', rep = [6, 2]) {
  const [c, g] = cvs(512, 512); g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  const R = rng(9); for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(0,0,0,${R() * .05})`; g.fillRect(R() * 512, R() * 512, 2, 6); }
  g.fillStyle = shade(base, 1.14); g.strokeStyle = shade(base, 1.2); g.lineWidth = 3;
  for (let y = 0; y < 512; y += 128) for (let x = (y / 128) % 2 * 64; x < 512 + 64; x += 128) {
    g.beginPath(); g.moveTo(x, y + 10); g.bezierCurveTo(x + 46, y + 40, x + 30, y + 90, x, y + 118); g.bezierCurveTo(x - 30, y + 90, x - 46, y + 40, x, y + 10); g.fill();
    g.beginPath(); g.arc(x, y + 64, 12, 0, 6.29); g.stroke(); for (const s of [-1, 1]) { g.beginPath(); g.moveTo(x, y + 64); g.quadraticCurveTo(x + s * 50, y + 40, x + s * 58, y + 70); g.stroke(); }
  }
  return ctex(c, rep);
}
function newspaper(title, head, imgEl) {
  const [c, g] = cvs(512, 680); g.fillStyle = '#efe6cf'; g.fillRect(0, 0, 512, 680);
  g.fillStyle = '#1e1a1a'; g.textAlign = 'center'; g.font = '900 70px "Times New Roman", serif'; g.fillText(title, 256, 78); g.fillRect(24, 96, 464, 6); g.fillRect(24, 108, 464, 2);
  g.font = '900 40px Nunito'; g.fillText(head, 256, 156);
  g.filter = 'grayscale(1) contrast(1.25) sepia(.25)'; g.drawImage(imgEl, 300, 250, 360, 520, 130, 180, 252, 340); g.filter = 'none';
  g.strokeStyle = '#1e1a1a'; g.lineWidth = 5; g.strokeRect(130, 180, 252, 340);
  g.fillStyle = '#7a7466'; for (let y = 548; y < 660; y += 15) { g.fillRect(28, y, 140, 7); g.fillRect(186, y, 140, 7); g.fillRect(344, y, 140, 7); }
  for (let y = 190; y < 520; y += 15) { g.fillRect(28, y, 88, 7); g.fillRect(396, y, 88, 7); }
  return ctex(c);
}
// a long gallery seen through a doorway: a painted perspective (the Grande Galerie with its skylights and paintings)
function corridorTex() {
  const [c, g] = cvs(512, 900), vx = 256, vy = 470;
  g.fillStyle = '#e8d8b8'; g.fillRect(0, 0, 512, 900);
  const quad = (pts, col) => { g.fillStyle = col; g.beginPath(); g.moveTo(...pts[0]); for (const p of pts.slice(1)) g.lineTo(...p); g.fill(); };
  quad([[0, 900], [512, 900], [vx + 30, vy + 30], [vx - 30, vy + 30]], '#9a6a3a');
  quad([[0, 0], [vx - 30, vy - 60], [vx - 30, vy + 30], [0, 900]], '#7a2a2e'); quad([[512, 0], [vx + 30, vy - 60], [vx + 30, vy + 30], [512, 900]], '#6e262a');
  quad([[0, 0], [512, 0], [vx + 30, vy - 60], [vx - 30, vy - 60]], '#b8a88a');
  for (let k = 0; k < 7; k++) { const f = 1 - k / 7.5, w = 40 * f + 4, x0 = lerp(vx - 30, -20, f), y0 = lerp(vy - 20, 260, f);
    for (const s of [-1, 1]) { const x = s < 0 ? x0 : 512 - x0; g.fillStyle = '#c89a3a'; g.fillRect(x - w / 2, y0, w, w * 1.3); g.fillStyle = ['#4a5a3a', '#6a3a2a', '#3a4a6a', '#7a6a3a'][(k + (s > 0)) % 4]; g.fillRect(x - w / 2 + 3, y0 + 3, w - 6, w * 1.3 - 6); }
    g.fillStyle = 'rgba(255,250,230,.8)'; const sw = lerp(20, 200, f); g.fillRect(vx - sw / 2, lerp(vy - 70, 10, f), sw, 6 * f + 2); }
  const glow = g.createRadialGradient(vx, vy, 4, vx, vy, 120); glow.addColorStop(0, 'rgba(255,240,200,.95)'); glow.addColorStop(1, 'rgba(255,240,200,0)'); g.fillStyle = glow; g.fillRect(0, 0, 512, 900);
  return ctex(c);
}

// a gilt frame: an outer moulding, a bright bevel, a dark sight edge and four rosettes. Returns the group (centre = picture).
function gilt(g, w, h, map, { x = 0, y = 0, z = 0, ry = 0, d = .07 } = {}) {
  const f = new THREE.Group(); g.add(f); f.position.set(x, y, z); f.rotation.y = ry;
  const m = Math.max(.07, Math.min(w, h) * .11);
  box(f, w + m * 2, h + m * 2, d, 0, 0, 0, dyn.goldDark);
  for (const [sx, sy, px, py] of [[w + m * 1.3, m * .5, 0, h / 2 + m * .55], [w + m * 1.3, m * .5, 0, -h / 2 - m * .55], [m * .5, h + m * .2, w / 2 + m * .55, 0], [m * .5, h + m * .2, -w / 2 - m * .55, 0]]) box(f, sx, sy, d * .5, px, py, d * .45, dyn.gold);
  box(f, w + m * .3, h + m * .3, d * .3, 0, 0, d * .45, dyn.goldSight);
  for (const [cx, cy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) ball(f, m * .32, cx * (w / 2 + m * .55), cy * (h / 2 + m * .55), d * .7, dyn.gold, [1, 1, .5]);
  if (map) plane(f, w, h, 0, 0, d * .62, painted(map));
  return f;
}

// ---------------------------------------------------------------- GALLERY (x = 0): the Salon Carre
const WALLZ = -2.6, MW = .53, MH = .77, MONA = V(GX, 1.6, WALLZ + .07), DOOR = V(GX + 3.9, 0, -1.0);
function buildGallery(scene) {
  const X = GX, g = new THREE.Group(); scene.add(g);
  box(g, 14, .1, 10, X, -.05, 1, painted(woodTex({ base: '#e0a868', rep: [10, 8], plank: 40 })));
  // a long runner carpet down the middle of the room
  const [rc, rg] = cvs(256, 512); rg.fillStyle = '#7a2228'; rg.fillRect(0, 0, 256, 512); rg.strokeStyle = '#d8a840'; rg.lineWidth = 10; rg.strokeRect(14, -10, 228, 540); rg.strokeStyle = '#4a141a'; rg.lineWidth = 4; rg.strokeRect(30, -10, 196, 540);
  for (let y = 40; y < 512; y += 120) { rg.fillStyle = '#b8803a'; rg.beginPath(); rg.moveTo(128, y); rg.lineTo(170, y + 40); rg.lineTo(128, y + 80); rg.lineTo(86, y + 40); rg.fill(); }
  box(g, 1.6, .012, 9, X, .006, 1.4, painted(ctex(rc, [1, 4])));
  const wall = painted(damaskTex('#c98f84')), wallS = painted(damaskTex('#c0867c', [5, 2]));
  box(g, 14, 4.6, .12, X, 2.3, WALLZ - .06, wall);
  for (const s of [-1, 1]) box(g, .12, 4.6, 10, X + s * 4.2, 2.3, 1, wallS);
  // mouldings: a tall dark skirting, a dado rail, a gilt picture rail, a deep cove into the ceiling
  const wood = flat('#3a2418'), cream = flat('#efe2c6');
  for (const [W2, D2, x, z, ry] of [[14, .1, X, WALLZ + .02, 0], [10, .1, X - 4.12, 1, Math.PI / 2], [10, .1, X + 4.12, 1, Math.PI / 2]]) {
    const r = new THREE.Group(); g.add(r); r.position.set(x, 0, z); r.rotation.y = ry;
    box(r, W2, .32, D2, 0, .16, 0, wood); box(r, W2, .05, D2 + .04, 0, .33, .01, flat('#5a3a24'));
    box(r, W2, .06, D2 + .03, 0, .95, .01, flat('#4a2e1c'));
    box(r, W2, .1, D2 + .05, 0, 3.75, .02, dyn.gold); box(r, W2, .5, D2 + .02, 0, 4.05, 0, cream); box(r, W2, .12, D2 + .2, 0, 4.36, .06, cream);
  }
  // the skylight ("verrière"): a frosted laylight in a coffered ceiling, iron glazing bars
  box(g, 14, .2, 10, X, 4.6, 1, cream);
  const [lc, lg] = cvs(256, 256); const lgr = lg.createRadialGradient(128, 128, 10, 128, 128, 180); lgr.addColorStop(0, '#fffaf0'); lgr.addColorStop(1, '#e8e2d4'); lg.fillStyle = lgr; lg.fillRect(0, 0, 256, 256);
  const sky = glowPlane(g, 5.4, 4, X, 4.47, -.4, ctex(lc), 1.4); sky.rotation.x = Math.PI / 2;
  for (let i = -4; i <= 4; i++) box(g, .035, .05, 4, X + i * .6, 4.44, -.4, flat('#3a3430'));
  for (let j = -3; j <= 3; j++) box(g, 5.4, .05, .035, X, 4.44, -.4 + j * .58, flat('#3a3430'));
  box(g, 5.7, .18, .2, X, 4.42, -2.45, cream); box(g, 5.7, .18, .2, X, 4.42, 1.65, cream);
  // dawn light through the skylight: two long gold shafts falling onto the wall and the floor, dust drifting in them
  dyn.beams = [beam(g, [X - .4, 4.4, -.6], [X + .2, 0, -2.2], { r0: .9, r1: 1.4, color: '#ffd9a0', strength: .16 }),
    beam(g, [X + 1.6, 4.4, .2], [X + 2.2, 0, -1.2], { r0: .7, r1: 1.1, color: '#ffe2b0', strength: .1 })];
  // the hang: the Salon Carre was hung edge to edge with masterpieces
  gilt(g, .78, 1.24, img.rocks, { x: X - 1.55, y: 2.15, z: WALLZ + .02 });
  gilt(g, 1.1, .88, img.concert, { x: X + 1.62, y: 1.95, z: WALLZ + .02 });
  gilt(g, 1.3, .9, img.cana1, { x: X, y: 3.05, z: WALLZ + .02 });
  gilt(g, .55, .7, img.cana2, { x: X - 2.8, y: 1.6, z: WALLZ + .02 });
  gilt(g, .62, .5, img.concert2, { x: X + 2.85, y: 1.5, z: WALLZ + .02 });
  gilt(g, .9, .62, img.cana3, { x: X + 2.7, y: 2.75, z: WALLZ + .02 });
  gilt(g, .6, .8, img.rocks2, { x: X - 2.75, y: 2.85, z: WALLZ + .02 });
  gilt(g, 5.2, 3.4, img.cana, { x: X - 4.1, y: 2.1, z: -.2, ry: Math.PI / 2, d: .1 });
  // small brass name plates under the main works
  for (const [x, y] of [[-1.55, 1.38], [1.62, 1.36], [0, 1.08]]) box(g, .16, .05, .015, X + x, y, WALLZ + .02, dyn.gold);
  // a doorway at the back right into the Grande Galerie (depth), the exit in the right wall
  const arch = new THREE.Group(); g.add(arch); arch.position.set(X + 3.55, 0, WALLZ + .02);
  box(arch, .9, 2.2, .04, 0, 1.1, .0, flat('#4a2a1c')); for (const s2 of [-1, 1]) for (const yy of [.55, 1.55]) box(arch, .34, .7, .03, s2 * .22, yy, .03, flat('#5a3424')); for (const s2 of [-1, 1]) ball(arch, .035, s2 * .06, 1.05, .05, dyn.gold);
  box(arch, .14, 2.5, .14, -.52, 1.25, .04, cream); box(arch, .14, 2.5, .14, .52, 1.25, .04, cream); box(arch, 1.2, .22, .16, 0, 2.5, .05, cream);
  box(g, .1, 2.4, 1.1, DOOR.x + .25, 1.2, DOOR.z, cream); box(g, .08, 2.2, .95, DOOR.x + .2, 1.1, DOOR.z, flat('#5a3424'));
  for (const yy of [.55, 1.55]) box(g, .02, .6, .75, DOOR.x + .15, yy, DOOR.z, flat('#4a2a1c'));
  ball(g, .04, DOOR.x + .14, 1.05, DOOR.z + .32, dyn.gold);
  // the Mona Lisa (77 x 53 cm) in her gilt frame on four iron hooks; behind her the unfaded patch of damask
  box(g, MW + .14, MH + .14, .01, X, MONA.y, WALLZ + .004, flat('#9a3a40'));
  for (const [hx, hy] of [[-.26, .43], [.26, .43], [-.26, -.43], [.26, -.43]]) {
    cyl(g, .02, .02, .12, X + hx, MONA.y + hy, WALLZ + .06, flat('#3a3a44'), [Math.PI / 2, 0, 0], 10);
    cyl(g, .02, .02, .07, X + hx, MONA.y + hy + .03, WALLZ + .12, flat('#3a3a44'), [0, 0, 0], 10);
  }
  dyn.mona = gilt(g, MW, MH, null, {}); dyn.mona.parent.remove(dyn.mona); g.add(dyn.mona);
  dyn.monaFace = plane(dyn.mona, MW, MH, 0, 0, .045, painted(img.mona));
  dyn.monaWink = plane(dyn.mona, MW, MH, 0, 0, .046, painted(img.monaWink)); dyn.monaWink.visible = false;
  dyn.glassCase = new THREE.Group(); g.add(dyn.glassCase);
  box(dyn.glassCase, MW + .3, MH + .3, .02, X, MONA.y, WALLZ + .3, new THREE.MeshLambertMaterial({ color: '#dff4ff', transparent: true, opacity: .16 })).userData.noShadow = true;
  for (const [sx, sy, px, py] of [[MW + .32, .03, 0, (MH + .3) / 2], [MW + .32, .03, 0, -(MH + .3) / 2], [.03, MH + .32, (MW + .3) / 2, 0], [.03, MH + .32, -(MW + .3) / 2, 0]]) box(dyn.glassCase, sx, sy, .26, X + px, MONA.y + py, WALLZ + .18, flat('#6a5a40'));
  // glints on the glass
  dyn.glint = lamp(dyn.glassCase, new THREE.PlaneGeometry(.05, .9), X - .12, MONA.y, WALLZ + .315, HDR(1.6, 1.7, 1.8)); dyn.glint.rotation.z = -.5; dyn.glint.material.transparent = true; dyn.glint.material.opacity = .12;
  // the wrapped bundle (the painting inside the white smock)
  dyn.bundle = new THREE.Group(); g.add(dyn.bundle); box(dyn.bundle, .72, .98, .1, 0, 0, 0, flat('#f2eee4'));
  for (const yy of [-.3, .02, .32]) box(dyn.bundle, .74, .05, .11, 0, yy, 0, flat('#d8d2c4'), [0, 0, .12]);
  box(dyn.bundle, .08, 1.0, .11, .1, 0, 0, flat('#dcd6c8'), [0, 0, .05]);
  // a round velvet ottoman, palms in brass pots, a guard's chair
  const OT = [X + 2.3, 1.3]; cyl(g, .55, .58, .38, OT[0], .19, OT[1], flat('#8a1e2a'), [0, 0, 0], 36); cyl(g, .6, .6, .06, OT[0], .03, OT[1], dyn.gold, [0, 0, 0], 36); ball(g, .5, OT[0], .38, OT[1], flat('#9a2632'), [1, .22, 1]);
  for (const [px, pz] of [[-3.6, -2.0], [3.0, -2.1]]) { cyl(g, .22, .17, .42, X + px, .21, pz, dyn.gold, [0, 0, 0], 20); const leaf = flat('#2e6a3a');
    for (let i = 0; i < 11; i++) { const a = i / 11 * 6.283; const m = ball(g, .34, X + px + Math.cos(a) * .2, .95 + (i % 3) * .14, pz + Math.sin(a) * .2, leaf, [.14, .7, .04]); m.rotation.set(Math.sin(a) * .9, a, Math.cos(a) * .9); } }
  box(g, .45, .06, .45, X - 3.2, .46, -1.3, flat('#5a3a24')); box(g, .45, .5, .05, X - 3.2, .74, -1.52, flat('#5a3a24'));
  for (const [dx, dz] of [[-.18, -.18], [.18, -.18], [-.18, .18], [.18, .18]]) cyl(g, .02, .02, .46, X - 3.2 + dx, .23, -1.3 + dz, flat('#3a2418'), [0, 0, 0], 6);
  // today: brass stanchions and a red rope, a wooden barrier, and a plain wall with a bullet-proof box
  dyn.rope = new THREE.Group(); g.add(dyn.rope);
  for (const dx of [-1.4, 0, 1.4]) { cyl(dyn.rope, .03, .03, .9, X + dx, .45, -1.5, dyn.gold); ball(dyn.rope, .05, X + dx, .92, -1.5, dyn.gold); cyl(dyn.rope, .14, .14, .03, X + dx, .015, -1.5, dyn.gold); }
  for (const s of [-1, 1]) { const r = new THREE.Mesh(new THREE.TorusGeometry(.7, .025, 8, 24, Math.PI), flat('#b8283a')); r.position.set(X + s * .7, .88, -1.5); r.rotation.z = Math.PI; dyn.rope.add(r); }
  const L = rig(scene, 'gallery', X, { hemi: ['#fffaf0', '#b08a70', 1.9], key: ['#fff2dc', 20], rim: '#ffe0b0', fillK: 10 });
  dyn.galSun = spot(L, '#ffdca8', 16, [X - .4, 4.4, -.4], [X + .2, 0, -2.2], .55);
  dyn.dust = new Smoke(scene, { color: '#ffe6b0', maxPoints: 400, H: C.H, additive: true });
  sets.gallery = { g }; shadows(g);
}

// ---------------------------------------------------------------- OUTSIDE (x = 100): the Louvre's front, a kiosk
const FAC = -2.8;
function skyTex(top, bottom, sun = null) {
  const [sc, sg] = cvs(512, 256); const gr = sg.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, top); gr.addColorStop(1, bottom); sg.fillStyle = gr; sg.fillRect(0, 0, 512, 256);
  if (sun) { const s = sg.createRadialGradient(sun[0], sun[1], 4, sun[0], sun[1], 120); s.addColorStop(0, 'rgba(255,240,200,1)'); s.addColorStop(.15, 'rgba(255,220,150,.7)'); s.addColorStop(1, 'rgba(255,200,120,0)'); sg.fillStyle = s; sg.fillRect(0, 0, 512, 256); }
  sg.fillStyle = 'rgba(255,255,255,.85)'; for (const [x, y, r] of [[90, 90, 30], [125, 80, 40], [165, 95, 26], [380, 60, 26], [418, 55, 36], [450, 64, 24]]) { sg.beginPath(); sg.arc(x, y, r, 0, 6.29); sg.fill(); }
  return ctex(sc);
}
function buildOutside(scene) {
  const X = OX, g = new THREE.Group(); scene.add(g);
  box(g, 22, .1, 14, X, -.05, 1, painted(stoneTex({ base: '#c8c0b4', seam: '#9a9288', bw: 48, bh: 48, rep: [24, 16] })));
  box(g, 22, .14, 1.2, X, .07, FAC + .9, painted(stoneTex({ base: '#d8ccb4', seam: '#b0a490', bw: 256, bh: 64, rep: [10, 1] })));
  const stone = painted(stoneTex({ base: '#e8dcc4', seam: '#c4b498', bw: 128, bh: 48, rep: [12, 6] }));
  box(g, 22, 6, .4, X, 3.0, FAC - .2, stone);
  // the mansard roof: dark slate, dormer windows, a cresting
  const slate = flat('#4a5262');
  box(g, 22, 2.2, .5, X, 6.7, FAC - .9, slate, [-.5, 0, 0]);
  for (let i = -5; i <= 5; i++) { const x = X + i * 1.8; box(g, .7, .8, .5, x, 6.5, FAC - .45, stone); box(g, .4, .5, .05, x, 6.45, FAC - .18, flat('#2a3444')); const p = new THREE.Mesh(new THREE.ConeGeometry(.45, .35, 3), stone); p.position.set(x, 7.05, FAC - .45); p.rotation.z = Math.PI; p.rotation.y = Math.PI / 6; g.add(p); }
  dyn.skyDawn = skyTex('#4a5a9a', '#ffb878', [380, 220]); dyn.skyDay = skyTex('#6aa8e8', '#cfe6f6');
  dyn.sky = glowPlane(g, 34, 12, X, 9, FAC - 4, dyn.skyDawn, 1.05);
  // columns in pairs, arched windows with keystones, the great door with a pediment and two statues in niches
  for (let i = -5; i <= 5; i++) { if (i === 0) continue; const x = X + i * 1.8;
    for (const s of [-.17, .17]) { cyl(g, .12, .14, 3.4, x + s, 1.85, FAC + .15, flat('#efe4cc')); box(g, .34, .16, .34, x + s, 3.6, FAC + .15, flat('#e0d2b4')); box(g, .34, .16, .34, x + s, .22, FAC + .15, flat('#e0d2b4')); } }
  for (const i of [-4, -3, -2, -1, 1, 2, 3, 4]) { const x = X + i * 1.8 - .9; box(g, .8, 1.5, .08, x, 2.0, FAC + .02, flat('#2a3444'));
    const ar = new THREE.Mesh(new THREE.TorusGeometry(.42, .07, 8, 20, Math.PI), flat('#efe4cc')); ar.position.set(x, 2.75, FAC + .05); g.add(ar);
    box(g, .05, 1.5, .1, x, 2.0, FAC + .05, flat('#efe4cc')); box(g, .8, .05, .1, x, 2.2, FAC + .05, flat('#efe4cc')); box(g, .12, .2, .1, x, 3.18, FAC + .07, flat('#e0d2b4'));
    lamp(g, new THREE.PlaneGeometry(.3, .5), x - .2, 1.8, FAC + .07, HDR(.55, .6, .75)); }
  box(g, 22, .3, .6, X, 3.75, FAC + .1, flat('#e0d2b4')); box(g, 22, .5, .3, X, 5.5, FAC + .05, flat('#d8c8a8'));
  for (let i = -20; i <= 20; i++) box(g, .12, .14, .1, X + i * .5, 3.55, FAC + .38, flat('#d0c0a0'));
  dyn.doorL = box(g, .8, 2.6, .1, X - .4, 1.3, FAC + .04, flat('#3a2a20')); dyn.doorR = box(g, .8, 2.6, .1, X + .4, 1.3, FAC + .04, flat('#3a2a20'));
  for (const d of [dyn.doorL, dyn.doorR]) for (const yy of [-.7, .4]) box(d, .6, .8, .04, 0, yy, .06, flat('#4a3628'));
  glowPlane(g, 1.6, 2.6, X, 1.3, FAC - .02, corridorTex(), .9);
  const ped = new THREE.Mesh(new THREE.CylinderGeometry(1.3, 1.3, .3, 3, 1), stone); ped.rotation.set(Math.PI / 2, 0, Math.PI / 2); ped.scale.set(1, 1, .3); ped.position.set(X, 4.3, FAC + .15); g.add(ped);
  for (const s of [-1, 1]) { box(g, .7, 1.6, .2, X + s * 1.25, 1.9, FAC + .02, flat('#d8c8a8')); cyl(g, .16, .2, 1.0, X + s * 1.25, 1.75, FAC + .2, flat('#f0ead8')); ball(g, .13, X + s * 1.25, 2.38, FAC + .2, flat('#f0ead8')); box(g, .5, .12, .3, X + s * 1.25, 1.2, FAC + .2, flat('#e0d2b4')); }
  plane(g, 2.6, .34, X, 3.2, FAC + .06, painted(textTex([['MUSÉE DU LOUVRE', 70, 64, '#3a2a20', '900 X "Times New Roman", serif']], 1024, 128, '#e8dcc4', '#000')));
  dyn.signClosed = textTex([['FERMÉ', 92, 80, '#c8323a'], ['CLOSED', 46, 160, '#3a2a20']], 400, 220, '#f6efe0', '#000', { border: '#3a2a20' });
  dyn.signOpen = textTex([['OUVERT', 88, 80, '#2a8a4a'], ['OPEN', 46, 160, '#3a2a20']], 400, 220, '#f6efe0', '#000', { border: '#3a2a20' });
  dyn.sign = plane(g, .7, .38, X + 1.0, 1.5, FAC + .14, new THREE.MeshLambertMaterial({ map: dyn.signClosed }));
  // the newspaper kiosk (a Morris column: green, a fluted dome, posters and front pages all round)
  const K = V(X + 2.6, 0, -.9); dyn.kiosk = K;
  cyl(g, .55, .58, 2.6, K.x, 1.3, K.z, flat('#2a6a4a'), [0, 0, 0], 28); cyl(g, .7, .62, .22, K.x, 2.7, K.z, flat('#24523a'), [0, 0, 0], 28); ball(g, .52, K.x, 2.85, K.z, flat('#2a6a4a'), [1, .7, 1]); ball(g, .08, K.x, 3.25, K.z, dyn.gold);
  cyl(g, .62, .62, .12, K.x, .06, K.z, flat('#1e4a34'), [0, 0, 0], 28);
  for (let i = 0; i < 7; i++) { const a = -1.5 + i * .5; plane(g, .42, .56, K.x + Math.sin(a) * .58, 1.55 + (i % 2) * .06, K.z + Math.cos(a) * .58, painted(i % 2 ? dyn.paper2 : dyn.paper), a); }
  for (let i = 0; i < 6; i++) { const a = -1.3 + i * .55; plane(g, .38, .3, K.x + Math.sin(a) * .58, 2.22, K.z + Math.cos(a) * .58, flat(['#e8b040', '#c8323a', '#3a6aa8', '#e8dcc4', '#8a3a8a', '#e8b040'][i]), a); }
  // gas lamps, chestnut trees in grates, a bench, a few pigeons
  for (const lx of [-3.4, 4.6]) { cyl(g, .05, .08, 3.4, X + lx, 1.7, -1.2, flat('#2a2a34'), [0, 0, 0], 10); box(g, .22, .3, .22, X + lx, 3.5, -1.2, flat('#2a2a34')); lamp(g, new THREE.BoxGeometry(.16, .22, .16), X + lx, 3.5, -1.2, HDR(2.4, 2.1, 1.5)); }
  const leafA = flat('#3a7a3a'), leafB = flat('#4a8a40');
  for (const [tx, tz] of [[-5.5, -1.4], [6.2, -1.6], [-7.5, -.2]]) { cyl(g, .12, .16, 2.6, X + tx, 1.3, tz, flat('#4a3424'), [0, 0, 0], 10);
    const R = rng(Math.abs(tx * 10)); for (let i = 0; i < 9; i++) ball(g, .6 + R() * .3, X + tx + (R() - .5) * 1.4, 2.9 + R() * .9, tz + (R() - .5) * .8, i % 2 ? leafA : leafB); }
  box(g, 1.4, .06, .4, X - 2.2, .45, -.2, flat('#3a5a3a')); box(g, 1.4, .4, .05, X - 2.2, .7, -.38, flat('#3a5a3a')); for (const s of [-.6, .6]) box(g, .06, .45, .4, X - 2.2 + s, .22, -.2, flat('#2a2a2a'));
  for (const [px, pz] of [[-1.2, .6], [-.9, .9], [-.5, .5], [1.4, 1.2]]) { ball(g, .07, X + px, .07, pz, flat('#7a7a8a'), [1.3, 1, 1]); ball(g, .04, X + px + .08, .13, pz, flat('#5a5a6a')); }
  dyn.outSun = beam(g, [X + 6, 6, -4], [X - 1, 0, 1], { r0: 1.0, r1: 2.6, color: '#ffd8a0', strength: .1 });
  rig(scene, 'outside', X, { hemi: ['#fffaf0', '#a89880', 1.7], key: ['#fff6e0', 18], fill: '#dceaff', fillK: 8 });
  sets.outside = { g }; shadows(g);
}

// ---------------------------------------------------------------- OFFICE (x = 200): the police question Picasso, at night
function buildOffice(scene) {
  const X = FX, g = new THREE.Group(); scene.add(g);
  box(g, 12, .1, 10, X, -.05, 1, painted(woodTex({ base: '#c88a52', rep: [6, 5] })));
  const WZ = -2.3; box(g, 12, 3.6, .1, X, 1.8, WZ - .05, painted(damaskTex('#4aa8a0', [5, 2])));
  box(g, 12, 1.0, .06, X, .5, WZ + .01, painted(woodTex({ base: '#8a5a32', rep: [6, 1], vertical: true }))); box(g, 12, .06, .1, X, 1.0, WZ + .03, flat('#3a2418'));
  // a night window: Paris roofs, lit windows, the moon; a blind half down
  const [wc, wg] = cvs(512, 420); const sk = wg.createLinearGradient(0, 0, 0, 420); sk.addColorStop(0, '#5aa8f0'); sk.addColorStop(1, '#bfe2ff'); wg.fillStyle = sk; wg.fillRect(0, 0, 512, 420);
  wg.fillStyle = '#f6f0d8'; wg.beginPath(); wg.arc(400, 80, 34, 0, 6.29); wg.fill(); wg.fillStyle = '#101428';
  const R = rng(5); for (let x = 0; x < 512; x += 64) { const hh = 160 + R() * 110; wg.fillStyle = '#141a34'; wg.fillRect(x, 420 - hh, 58, hh); wg.fillRect(x + 20, 420 - hh - 30, 10, 30); wg.fillStyle = '#ffcf70'; for (let k = 0; k < 5; k++) if (R() > .45) wg.fillRect(x + 8 + (k % 2) * 26, 420 - hh + 24 + Math.floor(k / 2) * 40, 14, 20); }
  box(g, 1.4, 1.3, .06, X + 1.9, 2.0, WZ + .02, flat('#2a1a14')); glowPlane(g, 1.25, 1.15, X + 1.9, 2.0, WZ + .06, ctex(wc), 1.0);
  box(g, .05, 1.15, .05, X + 1.9, 2.0, WZ + .1, flat('#2a1a14')); box(g, 1.25, .05, .05, X + 1.9, 2.0, WZ + .1, flat('#2a1a14')); box(g, 1.3, .35, .03, X + 1.9, 2.45, WZ + .12, flat('#c8b890'));
  dyn.moon = beam(g, [X + 1.9, 2.1, WZ + .1], [X + .6, 0, -.2], { r0: .5, r1: 1.2, color: '#9ab8ff', strength: .0 });
  // a bookcase full of files, a filing cabinet, a coat stand with a hat and coat
  const bx = X - 2.3; box(g, 1.2, 2.4, .4, bx, 1.2, WZ + .25, flat('#3a2418'));
  for (let r = 0; r < 4; r++) { box(g, 1.1, .04, .36, bx, .35 + r * .55, WZ + .27, flat('#4a2e1c')); let x = bx - .5; const R2 = rng(r + 30); while (x < bx + .48) { const w = .05 + R2() * .05, h = .3 + R2() * .15; box(g, w, h, .26, x + w / 2, .37 + r * .55 + h / 2, WZ + .3, flat(['#7a2a2a', '#2a4a6a', '#4a5a3a', '#8a6a3a', '#3a3a4a'][Math.floor(R2() * 5)])); x += w + .008; } }
  cyl(g, .025, .03, 1.8, X + 3.1, .9, -1.6, flat('#3a2418'), [0, 0, 0], 8); for (const a of [0, 2.1, 4.2]) cyl(g, .015, .015, .25, X + 3.1 + Math.cos(a) * .1, 1.7, -1.6 + Math.sin(a) * .1, flat('#3a2418'), [Math.sin(a) * .8, 0, -Math.cos(a) * .8], 6);
  box(g, .4, .9, .12, X + 3.1, 1.25, -1.52, flat('#4a4a54')); cyl(g, .13, .13, .1, X + 3.1, 1.82, -1.6, flat('#1e1a22')); cyl(g, .2, .2, .015, X + 3.1, 1.78, -1.6, flat('#1e1a22'));
  // the case board: front pages, photos, a map, red string between pins
  box(g, 1.4, 1.0, .04, X - .55, 2.1, WZ + .02, flat('#a8784a'));
  const pins = [];
  const pin = (map, x, y, w, h, rz) => { const p = plane(g, w, h, x, y, WZ + .05, painted(map)); p.rotation.z = rz; pins.push([x, y + h * .4]); ball(g, .018, x, y + h * .4, WZ + .07, flat('#c8323a')); };
  pin(dyn.paper, X - .95, 2.15, .32, .42, .06); pin(img.monaSmall, X - .5, 2.25, .22, .3, -.05); pin(textTex([['?', 120, 110, '#c8323a']], 200, 220, '#f2ead6', '#000'), X - .1, 2.05, .25, .28, -.08);
  pin(textTex([['SALON', 40, 60, '#2a2a2a'], ['CARRÉ', 40, 110, '#2a2a2a'], ['→', 70, 180, '#c8323a']], 220, 230, '#e8e0c8', '#000'), X - .55, 1.82, .24, .25, .04);
  for (let i = 1; i < pins.length; i++) { const a = pins[i - 1], b = pins[i]; const m = box(g, Math.hypot(b[0] - a[0], b[1] - a[1]), .008, .005, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, WZ + .075, flat('#c8323a')); m.rotation.z = Math.atan2(b[1] - a[1], b[0] - a[0]); }
  // the desk: a lamp, a typewriter, papers, an ashtray
  const desk = V(X, .78, -1.1); dyn.desk = desk;
  box(g, 1.7, .08, .85, desk.x, desk.y - .04, desk.z, flat('#5a3a24')); for (const dx of [-.62, .62]) box(g, .42, .74, .78, desk.x + dx, .37, desk.z, flat('#4a2e1c'));
  for (const dx of [-.62, .62]) for (const yy of [.2, .45]) { box(g, .36, .2, .01, desk.x + dx, yy, desk.z + .395, flat('#5a3a24')); ball(g, .02, desk.x + dx, yy, desk.z + .4, dyn.gold); }
  box(g, .36, .12, .28, desk.x + .5, desk.y + .06, desk.z - .1, flat('#1e1e24')); box(g, .3, .12, .03, desk.x + .5, desk.y + .14, desk.z - .22, flat('#f4ece0'), [-.3, 0, 0]);
  box(g, .3, .01, .4, desk.x + .05, desk.y + .005, desk.z, flat('#f4ece0'), [0, .2, 0]); box(g, .28, .015, .36, desk.x - .2, desk.y + .01, desk.z + .1, flat('#d8c8a0'), [0, -.15, 0]);
  cyl(g, .07, .06, .03, desk.x - .3, desk.y + .015, desk.z + .2, flat('#8a8a90'));
  // the pendant lamp over the desk swings a little: its light and every shadow sway with it
  dyn.pend = new THREE.Group(); g.add(dyn.pend); dyn.pend.position.set(desk.x, 3.5, desk.z);
  cyl(dyn.pend, .006, .006, 1.6, 0, -.8, 0, flat('#1a1a1a'), [0, 0, 0], 4);
  const sh = new THREE.Mesh(new THREE.CylinderGeometry(.08, .28, .2, 24, 1, true), new THREE.MeshLambertMaterial({ color: '#2a5a3a', side: THREE.DoubleSide })); sh.position.y = -1.65; dyn.pend.add(sh);
  lamp(dyn.pend, new THREE.SphereGeometry(.06, 12, 8), 0, -1.7, 0, HDR(3.4, 3.0, 2.0));
  const L = rig(scene, 'office', X, { hemi: ['#f4f8ff', '#8a7a70', 2.0], key: ['#fff0d8', 20], fill: '#dce8ff', rim: '#ffd8a0', fillK: 10 });
  dyn.pendLight = new THREE.SpotLight('#ffcf8a', 3.2, 0, 1.0, .5, 0); dyn.pendLight.castShadow = true; dyn.pendLight.shadow.mapSize.set(1024, 1024); dyn.pendLight.shadow.bias = -.0004; L.add(dyn.pendLight); L.add(dyn.pendLight.target);
  dyn.pendBeam = beam(g, [desk.x, 1.8, desk.z], [desk.x, 0, desk.z], { r0: .25, r1: 1.0, color: '#ffd8a0', strength: .12 });
  dyn.smoke = new Smoke(scene, { color: '#c8c0d0', maxPoints: 300, H: C.H });
  sets.office = { g }; shadows(g);
}

// ---------------------------------------------------------------- SHOP (x = 300): an art dealer in Florence at sunset
function buildShop(scene) {
  const X = DX, g = new THREE.Group(); scene.add(g);
  box(g, 12, .1, 10, X, -.05, 1, painted(stoneTex({ base: '#c87a50', seam: '#a85a38', bw: 96, bh: 96, rep: [9, 7] })));
  const WZ = -2.4; box(g, 12, 3.8, .1, X, 1.9, WZ - .05, painted(stoneTex({ base: '#f2d27a', seam: '#e6c46a', bw: 512, bh: 512, rep: [3, 2] })));
  box(g, 12, .3, .12, X, .15, WZ + .02, flat('#7a4a2a')); box(g, 12, .14, .16, X, 3.5, WZ + .03, flat('#d8a860'));
  for (const s of [-1, 1]) box(g, .12, 3.8, 10, X + s * 4.0, 1.9, 1, painted(stoneTex({ base: '#eccb72', seam: '#e0bc62', bw: 512, bh: 512, rep: [3, 2] })));
  // a ceiling with dark beams, a brass chandelier
  box(g, 12, .2, 10, X, 3.9, 1, flat('#d8b880')); for (let i = -4; i <= 4; i++) box(g, .16, .2, 10, X + i * .9, 3.75, 1, flat('#5a3a24'));
  cyl(g, .01, .01, .9, X - .6, 3.3, -1.0, flat('#2a2a2a'), [0, 0, 0], 4); const ring = new THREE.Mesh(new THREE.TorusGeometry(.32, .025, 8, 24), dyn.gold); ring.position.set(X - .6, 2.85, -1.0); ring.rotation.x = Math.PI / 2; g.add(ring);
  for (let i = 0; i < 6; i++) { const a = i / 6 * 6.283; cyl(g, .02, .02, .1, X - .6 + Math.cos(a) * .32, 2.92, -1.0 + Math.sin(a) * .32, flat('#f4ece0'), [0, 0, 0], 6); lamp(g, new THREE.SphereGeometry(.025, 8, 6), X - .6 + Math.cos(a) * .32, 2.99, -1.0 + Math.sin(a) * .32, HDR(3, 2.4, 1.4)); }
  // an arched window onto Florence: the Duomo, the campanile, red roofs in sunset light
  const [fc, fg] = cvs(512, 640); const gr = fg.createLinearGradient(0, 0, 0, 640); gr.addColorStop(0, '#e8885a'); gr.addColorStop(.6, '#ffc890'); gr.addColorStop(1, '#ffe2b8'); fg.fillStyle = gr; fg.fillRect(0, 0, 512, 640);
  const sun = fg.createRadialGradient(120, 430, 5, 120, 430, 160); sun.addColorStop(0, 'rgba(255,250,220,1)'); sun.addColorStop(1, 'rgba(255,220,160,0)'); fg.fillStyle = sun; fg.fillRect(0, 0, 512, 640);
  fg.fillStyle = '#b8503a'; fg.beginPath(); fg.moveTo(170, 520); fg.bezierCurveTo(180, 320, 372, 320, 382, 520); fg.fill(); fg.fillStyle = '#f4ece0'; fg.fillRect(262, 300, 28, 34); fg.fillStyle = '#e8dcc4'; fg.fillRect(130, 520, 292, 120);
  fg.strokeStyle = '#f4ece0'; fg.lineWidth = 5; for (let i = 1; i < 6; i++) { fg.beginPath(); fg.moveTo(276 + (i - 3) * 36, 520); fg.quadraticCurveTo(276 + (i - 3) * 26, 380, 276, 336); fg.stroke(); }
  fg.fillStyle = '#e8d8b8'; fg.fillRect(420, 280, 46, 260); fg.fillStyle = '#c86a4a'; fg.fillRect(416, 270, 54, 16);
  fg.fillStyle = '#c86a48'; for (let x = 0; x < 512; x += 60) { fg.fillRect(x, 560 - (x % 3) * 16, 54, 120); fg.fillStyle = '#a8503a'; fg.fillRect(x, 556 - (x % 3) * 16, 54, 8); fg.fillStyle = '#c86a48'; }
  glowPlane(g, 1.3, 1.6, X + 1.6, 1.9, WZ + .02, ctex(fc), 1.15);
  box(g, .1, 1.7, .12, X + .9, 1.85, WZ + .04, flat('#5a3a24')); box(g, .1, 1.7, .12, X + 2.3, 1.85, WZ + .04, flat('#5a3a24')); box(g, .04, 1.6, .06, X + 1.6, 1.9, WZ + .08, flat('#5a3a24'));
  const arch = new THREE.Mesh(new THREE.TorusGeometry(.7, .06, 8, 24, Math.PI), flat('#5a3a24')); arch.position.set(X + 1.6, 2.7, WZ + .04); g.add(arch);
  dyn.shopSun = beam(g, [X + 1.6, 2.0, WZ + .1], [X - .6, 0, .4], { r0: .55, r1: 1.5, color: '#ffd8a0', strength: .08 });
  // the shop sign, frames, a marble bust, shelves of vases, a hanging carpet
  plane(g, 1.7, .36, X - 1.1, 3.05, WZ + .02, painted(textTex([['ANTICHITÀ · FIRENZE', 56, 64, '#f2d080', '900 X "Times New Roman", serif']], 1024, 128, '#3a2a20', '#000', { border: '#d8b060' })));
  gilt(g, .6, .8, img.rocks2, { x: X - 2.4, y: 1.95, z: WZ + .02 }); gilt(g, .8, .6, img.concert2, { x: X - 1.4, y: 2.05, z: WZ + .02 }); gilt(g, .5, .7, img.cana2, { x: X - .45, y: 1.95, z: WZ + .02 });
  cyl(g, .2, .22, .95, X - 3.2, .47, -1.4, flat('#ece4d4')); ball(g, .19, X - 3.2, 1.18, -1.4, flat('#f4ece0'), [1, 1.2, 1]); cyl(g, .1, .2, .2, X - 3.2, 1.0, -1.4, flat('#ece4d4'));
  box(g, .1, 2.2, 1.6, X - 3.9, 1.3, -.6, flat('#6a4428'));
  for (let r = 0; r < 3; r++) { box(g, .4, .04, 1.6, X - 3.72, .6 + r * .6, -.6, flat('#6a4428')); for (let i = 0; i < 4; i++) { const col = ['#3a6aa8', '#c8603a', '#e8d8b8', '#6a8a4a'][(i + r) % 4]; const vz = -1.2 + i * .4; cyl(g, .07, .1, .26, X - 3.7, .75 + r * .6, vz, flat(col), [0, 0, 0], 14); ball(g, .1, X - 3.7, .8 + r * .6, vz, flat(col), [1, .8, 1]); } }
  const [cc, cg] = cvs(256, 384); cg.fillStyle = '#8a2a2a'; cg.fillRect(0, 0, 256, 384); cg.strokeStyle = '#e8c060'; cg.lineWidth = 10; cg.strokeRect(14, 14, 228, 356); cg.fillStyle = '#2a3a6a'; for (let y = 60; y < 340; y += 70) { cg.beginPath(); cg.moveTo(128, y); cg.lineTo(178, y + 30); cg.lineTo(128, y + 60); cg.lineTo(78, y + 30); cg.fill(); }
  plane(g, 1.0, 1.5, X + 3.92, 1.8, -.8, painted(ctex(cc)), -Math.PI / 2);
  // the dealer's table, a ledger, the trunk the painting came in
  const T0 = V(X, .76, -1.25); dyn.shopTable = T0;
  box(g, 1.5, .07, .75, T0.x, T0.y - .035, T0.z, flat('#6a4428')); for (const [dx, dz] of [[-.68, -.3], [.68, -.3], [-.68, .3], [.68, .3]]) cyl(g, .035, .03, .72, T0.x + dx, .36, T0.z + dz, flat('#4a2e1c'), [0, 0, 0], 8);
  box(g, .3, .03, .4, T0.x - .5, T0.y + .015, T0.z + .1, flat('#7a2a2a'));
  box(g, .7, .32, .45, T0.x + 1.25, .16, T0.z + .4, flat('#5a4030')); box(g, .72, .05, .47, T0.x + 1.25, .33, T0.z + .4, flat('#3a2a20')); for (const s of [-.3, .3]) box(g, .04, .33, .47, T0.x + 1.25 + s, .165, T0.z + .4, flat('#8a8070'));
  rig(scene, 'shop', X, { hemi: ['#fff8f0', '#a8806a', 1.7], key: ['#fff4e4', 18], rim: '#ffd8b0', fillK: 8 });
  sets.shop = { g }; shadows(g);
}

// ---------------------------------------------------------------- PHOTO (x = 400): the photo studio, an empty easel
function buildPhoto(scene) {
  const X = PX, g = new THREE.Group(); scene.add(g);
  box(g, 12, .1, 10, X, -.05, 1, painted(woodTex({ base: '#c08a5a', rep: [6, 5] })));
  const WZ = -2.4; box(g, 12, 3.6, .1, X, 1.8, WZ - .05, painted(damaskTex('#8a7ae0', [5, 2])));
  // a painted backdrop (columns and a sky) on a roller, the big wooden camera with bellows on its tripod, an empty easel
  const [bc, bg2] = cvs(512, 512); const bgr = bg2.createLinearGradient(0, 0, 0, 512); bgr.addColorStop(0, '#8a9ab0'); bgr.addColorStop(1, '#c8c0b0'); bg2.fillStyle = bgr; bg2.fillRect(0, 0, 512, 512);
  bg2.fillStyle = 'rgba(240,232,214,.75)'; for (const x of [80, 400]) { bg2.fillRect(x - 30, 80, 60, 432); bg2.fillRect(x - 44, 60, 88, 30); }
  bg2.fillStyle = 'rgba(90,110,90,.5)'; bg2.beginPath(); bg2.ellipse(256, 470, 260, 80, 0, 0, 6.29); bg2.fill();
  plane(g, 3.2, 3.0, X - .3, 1.6, WZ + .03, painted(ctex(bc))); cyl(g, .06, .06, 3.4, X - .3, 3.15, WZ + .08, flat('#5a3a24'), [0, 0, Math.PI / 2], 10);
  const stand = V(X - .3, 0, -1.6); dyn.stand = stand;
  for (const a of [0, 2.1, 4.2]) cyl(g, .015, .015, 1.4, stand.x + Math.cos(a) * .2, .65, stand.z + Math.sin(a) * .2, flat('#5a3a24'), [Math.sin(a) * .15, 0, -Math.cos(a) * .15], 6);
  box(g, .7, .05, .08, stand.x, 1.15, stand.z + .05, flat('#5a3a24')); box(g, .05, 1.0, .05, stand.x, 1.6, stand.z - .02, flat('#5a3a24'));
  const cam = V(X + 1.1, 0, -.6); dyn.camPos = cam;
  for (const a of [0, 2.1, 4.2]) cyl(g, .018, .018, 1.3, cam.x + Math.cos(a) * .22, .62, cam.z + Math.sin(a) * .22, flat('#3a2a20'), [Math.sin(a) * .17, 0, -Math.cos(a) * .17], 6);
  box(g, .4, .4, .45, cam.x, 1.45, cam.z, flat('#7a4a28')); for (let k = 0; k < 4; k++) box(g, .34 - k * .03, .34 - k * .03, .06, cam.x - .1 - k * .07, 1.45, cam.z - .1 - k * .06, flat(k % 2 ? '#1e1e22' : '#2e2e34'), [0, .5, 0]);
  cyl(g, .09, .09, .12, cam.x - .42, 1.45, cam.z - .35, dyn.gold, [Math.PI / 2, .5, 0], 16); box(g, .5, .6, .05, cam.x + .1, 1.8, cam.z + .1, flat('#2a2a2a'));
  // a flash pan on a stick and two studio reflectors
  cyl(g, .012, .012, .7, cam.x + .4, 1.9, cam.z + .1, flat('#2a2a2a'), [0, 0, .3], 6); box(g, .25, .03, .08, cam.x + .3, 2.24, cam.z + .1, flat('#8a8a90'));
  for (const dx of [-2.2, 2.4]) { cyl(g, .02, .02, 2.0, X + dx, 1.0, -1.4, flat('#2a2a2a'), [0, 0, 0], 6); const d = new THREE.Mesh(new THREE.ConeGeometry(.35, .3, 20, 1, true), new THREE.MeshLambertMaterial({ color: '#d8d8e0', side: THREE.DoubleSide })); d.position.set(X + dx, 2.1, -1.4); d.rotation.x = Math.PI / 2.4; g.add(d); lamp(g, new THREE.SphereGeometry(.08, 10, 8), X + dx, 2.1, -1.3, HDR(3.4, 3.2, 2.8)); }
  // a chair for sitters, a table of plates
  box(g, .45, .06, .45, X - 1.6, .46, -1.1, flat('#6a2a2a')); box(g, .45, .6, .05, X - 1.6, .78, -1.32, flat('#6a2a2a')); for (const [dx, dz] of [[-.18, -.18], [.18, -.18], [-.18, .18], [.18, .18]]) cyl(g, .02, .02, .46, X - 1.6 + dx, .23, -1.1 + dz, flat('#3a2418'), [0, 0, 0], 6);
  box(g, .8, .05, .5, X + 2.3, .8, -2.0, flat('#4a2e1c')); for (let i = 0; i < 4; i++) box(g, .2, .02, .25, X + 2.05 + i * .17, .84 + i * .02, -2.0, flat('#2a2a34'));
  dyn.studioBeam = beam(g, [X + 2.4, 2.1, -1.3], [X - .3, 0, -1.4], { r0: .2, r1: 1.2, color: '#e8eeff', strength: .12 });
  rig(scene, 'photo', X, { hemi: ['#f8f8ff', '#8a80a0', 2.0], key: ['#ffffff', 20], fill: '#dce0ff', rim: '#ffe0b0', fillK: 10 });
  dyn.puff = new Smoke(scene, { color: '#f0f0f4', maxPoints: 300, H: C.H });
  sets.photo = { g }; shadows(g);
}

// ---------------------------------------------------------------- CAST (everyone in costume)
const MAN = { bodyW: 186, limb: 15, collar: true };
const WOMAN = { bodyW: 186, limb: 15, collar: true, body: 'robe' };
export const LOOK = {
  // Peruggia: always a RED neckerchief / tie, a grey cap, a black moustache -- he is recognisable in every scene
  peru: { ...MAN, cloth: '#f2eee4', hairStyle: 'crop', hairColor: '#2a1a14', mustache: '#2a1a14', hat: 'flatcap', hatColor: '#6a665c', height: 1.72, pants: '#3a3a44', pocket: true, scarf: '#d0303a' },
  peruShirt: { ...MAN, cloth: '#c8b48a', hairStyle: 'crop', hairColor: '#2a1a14', mustache: '#2a1a14', hat: 'flatcap', hatColor: '#6a665c', height: 1.72, pants: '#3a3a44', buttons: '#f4ece0', scarf: '#d0303a' },
  peruSuit: { ...MAN, cloth: '#3e4250', lapels: true, hairStyle: 'crop', hairColor: '#2a1a14', mustache: '#2a1a14', hat: 'bowler', hatColor: '#2a2630', height: 1.72, pants: '#3e4250', tie: '#d0303a', flower: '#d0303a' },
  // the other workers wear the same white smock but look different: a blue cap and a beard / no hat, ginger hair
  work1: { ...MAN, cloth: '#f2eee4', hairStyle: 'crop', hairColor: '#6a4a2a', beard: true, hat: 'flatcap', hatColor: '#2a4a8a', height: 1.86, pants: '#4a4038', pocket: true, headW: 290 },
  work2: { ...MAN, cloth: '#f2eee4', hairStyle: 'spiky', hairColor: '#d8782a', height: 1.92, pants: '#2e3a4a', pocket: true, headH: 270 },
  // the Louvre guard: navy tunic, gold buttons and epaulettes, red trousers, a kepi
  guard: { ...MAN, cloth: '#24366e', buttons: '#f0c040', epaulettes: '#f0c040', belt: '#1a1a22', hairStyle: 'crop', hairColor: '#8a8a8a', mustache: '#8a8a8a', hat: 'kepi', hatColor: '#24366e', hatBand: '#c8323a', height: 1.92, bodyW: 210, pants: '#c8323a', headW: 290 },
  // the painter Beroud: a plum velvet jacket, a big yellow artist's bow, a black beret, a grey beard
  painter: { ...MAN, cloth: '#6a2a5a', lapels: true, bow: '#f0c030', hairStyle: 'crop', hairColor: '#9a9a9a', mustache: '#8a8a8a', hat: 'beret', hatColor: '#1e1e26', height: 1.85, pants: '#3a3430', glasses: true },
  // the photographer: shirt sleeves, an olive waistcoat with a watch chain, a black bow tie, ginger moustache
  photog: { ...MAN, cloth: '#f4f0e6', vest: '#5a6a2a', bow: '#1e1e26', hairStyle: 'crop', hairColor: '#c8702a', mustache: '#c8702a', glasses: true, height: 1.8, pants: '#3a3a30' },
  // the police inspector: a tan trench coat with a belt, a brown bowler, a thick moustache
  inspector: { ...MAN, cloth: '#b88e52', lapels: '#8a6436', belt: '#5a3a1e', hairStyle: 'crop', hairColor: '#4a3a30', mustache: '#3a2a20', hat: 'bowler', hatColor: '#4a3020', height: 1.95, bodyW: 206, pants: '#3a3430', tie: '#2a2a34', headW: 296 },
  // Picasso: the Breton stripes
  picasso: { ...MAN, cloth: '#f4f0e6', pattern: 'breton', stripe: '#23305a', hairStyle: 'crop', hairColor: '#1a1414', height: 1.76, pants: '#2a2a34', headW: 286, headH: 250 },
  // Kafka: tall and thin, a narrow head, black suit, white shirt, a bowler
  kafka: { ...MAN, cloth: '#1e1e26', lapels: '#2e2e38', tie: '#3a3a4a', hairStyle: 'crop', hairColor: '#141010', hat: 'bowler', hatColor: '#1a1620', height: 2.0, bodyW: 156, pants: '#1e1e26', headW: 236, headH: 284 },
  // the Florentine dealer: burgundy velvet, a gold waistcoat, a red carnation, round glasses, white hair
  dealer: { ...MAN, cloth: '#7a1e3a', lapels: '#5a1428', vest: '#d8a840', flower: '#e83a3a', hairStyle: 'crop', hairColor: '#d8d8d8', mustache: '#e8e8e8', glasses: true, height: 1.82, bodyW: 224, pants: '#4a2a30', headW: 300 },
  // carabinieri: black tunics, white crossbelts, red epaulettes, red-banded kepis
  cara1: { ...MAN, cloth: '#1a1a24', crossbelt: '#f4f2ea', epaulettes: '#c8323a', buttons: '#e8c060', hairStyle: 'crop', hairColor: '#2a1a14', mustache: '#2a1a14', hat: 'kepi', hatColor: '#1a1a24', hatBand: '#c8323a', height: 1.96, pants: '#1a1a24' },
  cara2: { ...MAN, cloth: '#1a1a24', crossbelt: '#f4f2ea', epaulettes: '#c8323a', buttons: '#e8c060', hairStyle: 'crop', hairColor: '#4a3020', hat: 'kepi', hatColor: '#1a1a24', hatBand: '#c8323a', height: 1.9, pants: '#1a1a24' },
  // the newsboy: a mustard cap and a tan waistcoat over a blue shirt
  boy: { ...MAN, cloth: '#5a8ac8', vest: '#b8945a', hairStyle: 'crop', hairColor: '#c88a4a', hat: 'flatcap', hatColor: '#d8a830', height: 1.4, bodyW: 160, pants: '#4a4a5a', headW: 260 },
  // 1911 visitors: each man a different suit and hat, each woman a different dress
  m1: { ...MAN, cloth: '#6a4a2a', lapels: true, hairStyle: 'crop', hairColor: '#3a2a20', hat: 'bowler', height: 1.9, pants: '#4a3420', tie: '#2a6a9a' },
  m2: { ...MAN, cloth: '#c8c4b8', lapels: true, bow: '#2a4a9a', hairStyle: 'crop', hairColor: '#8a6a4a', mustache: '#8a6a4a', hat: 'boater', height: 1.85, pants: '#8a8678' },
  m3: { ...MAN, cloth: '#24242c', lapels: true, vest: '#8a2a2a', hairStyle: 'crop', hairColor: '#e8e8e8', beard: true, hat: 'tophat', height: 1.95, pants: '#2a2a30' },
  m4: { ...MAN, cloth: '#3a6a4a', hairStyle: 'crop', hairColor: '#2a1a14', mustache: '#2a1a14', hat: 'flatcap', hatColor: '#4a5a4a', height: 1.8, pants: '#3a3a44', scarf: '#e8c040' },
  w1: { ...WOMAN, cloth: '#8a4a9a', hairStyle: 'bun', hairColor: '#5a3020', hat: 'ladyhat', hatColor: '#f2e6d0', hatBand: '#8a3a6a', height: 1.8, flower: '#f0a0c0' },
  w2: { ...WOMAN, cloth: '#4a9ac8', hairStyle: 'long', hairColor: '#e0b060', hat: 'ladyhat', hatColor: '#f4ece0', hatBand: '#2a5a9a', height: 1.75 },
  w3: { ...WOMAN, cloth: '#e0704a', hairStyle: 'bun', hairColor: '#2a1a14', hat: 'ladyhat', hatColor: '#2a2a2a', hatBand: '#e8c060', height: 1.78, sash: '#f4ece0' },
  w4: { ...WOMAN, cloth: '#5aa86a', hairStyle: 'bun', hairColor: '#a85a2a', hat: 'ladyhat', hatColor: '#f4ece0', hatBand: '#c8323a', height: 1.72, sash: '#2a5a3a' },
  // today's tourists: bright, modern
  t1: { ...MAN, cloth: '#f0a020', hairStyle: 'crop', hairColor: '#2a1a14', height: 1.85, pants: '#3a5a9a', hat: 'cap', hatColor: '#2a6ac8' },
  t2: { ...WOMAN, body: undefined, cloth: '#e8384a', hairStyle: 'long', hairColor: '#f0c860', height: 1.75 },
  t3: { ...MAN, cloth: '#2ab88a', hairStyle: 'spiky', hairColor: '#1a1414', height: 1.8, pants: '#2e2e3a', glasses: true },
  t4: { ...WOMAN, body: undefined, cloth: '#7a5ae8', hairStyle: 'bun', hairColor: '#4a2a1a', height: 1.7 },
  t5: { ...MAN, cloth: '#2a2a34', hairStyle: 'crop', hairColor: '#e0a050', height: 1.9, pants: '#6a6a72', scarf: '#e84a8a' },
  t6: { ...WOMAN, body: undefined, cloth: '#f06aa8', hairStyle: 'long', hairColor: '#2a1a14', height: 1.68 },
};

// ---------------------------------------------------------------- TIMES + CAMERA (every key pinned to a word)
let T;
function times() {
  T = {
    walked: W('walked'), reason: W('reason'), monday: W('Monday') - .35, man2: W('man', 2) - .15, lifts: W('lifts'), four1: W('four') - .05, wraps: W('wraps'), walks: W('walks'),
    see: W('see') - .3, helped: W('helped') - .1, every: W('Every') - .1, nobody: W('nobody'),
    next: W('Next') - .1, empty1: W('Empty') - .1, guards: W('guards') - .2, photogs: W('photographers'), wasnt: W("wasn't") - .25,
    shuts: W('shuts') - .35, face: W('face') - .3, police: W('Police') - .1, picasso: W('Picasso'),
    reopens: W('Then') - .1, strange: W('strange'), first: W('first') - .3, stare: W('stare') - .35, four2: W('Four', 2) - .1, kafka: W('Franz') - .1,
    two: W('Two') - .1, dealer: W('dealer'), caught: W('Florence') + .5,
    twist: W('But') - .1, before: W('Before') - .05, made: W('made') - .35, became: W('became') - .3, disappearing: W('disappearing'), follow: W('Follow') - .1,
  };
}
function cameraPath() {
  const c = (t, pos, look, fov = 52, o = {}) => ({ t, move: 'cut', pos, look, fov, creep: .35, ...o });
  const g = (t, pos, look, fov = 52, dur = 1.2, o = {}) => ({ t, dur, move: 'glide', pos, look, fov, creep: .2, ...o });
  const wh = (t, pos, look, fov = 52, o = {}) => ({ t, dur: .3, move: 'whip', pos, look, fov, creep: .3, ...o });
  const keys = [
    // HOOK: dawn, gold shafts; he lifts her off the wall and carries her to the side door (the camera follows)
    { t: 0, move: 'cut', pos: [GX - .3, 1.15, 1.5], look: [GX + .25, 1.4, WALLZ], fov: 54, creep: .3, roll: .06 },
    c(T.walked, [GX + 2.5, .38, .4], [GX + 1.2, 1.25, -1.3], 64, { roll: -.08, creep: .5 }),
    c(W('reason') - .1, [GX + 2.4, 1.3, 1.2], [DOOR.x - .2, 1.1, DOOR.z], 50, { roll: .05 }),
    // the Louvre's front at dawn, closed (a Monday): low and wide, then the sign
    c(T.monday, [OX - .8, .7, 3.8], [OX + .3, 2.8, FAC], 60, { roll: -.05, creep: .45 }),
    // the act, slowly: the smock and the wall, the four hooks, the wrap, out the door
    c(T.man2, [GX + 1.0, 1.35, .9], [GX + .2, 1.45, WALLZ], 48, { roll: .04 }),
    c(T.four1, [GX - .45, 1.62, -1.25], [GX - .05, 1.6, WALLZ], 52, { creep: .6 }),
    c(T.wraps, [GX - .9, 1.25, .7], [GX + .4, 1.25, -1.8], 50),
    g(T.walks + .9, [GX + 2.4, 1.2, .9], [GX + 3.9, 1.1, -1.1], 50, 1.2),
    // flashback: he fits the glass cases (3D), then the blueprint of the case (a flat card)
    c(T.see, [GX - .6, 1.35, 1.1], [GX + .1, 1.45, WALLZ], 48, { roll: -.05 }),
    c(T.helped, [GX, 1.6, 1.0], [GX, 1.6, WALLZ], 48),
    // same smocks: workers walk past a guard reading a newspaper
    c(T.every, [GX - 1.2, 1.4, 3.6], [GX - .6, 1.15, -1.0], 54, { roll: .05 }),
    g(T.nobody + .8, [GX - 2.2, 1.35, .9], [GX - 3.2, 1.3, -1.5], 46, 1.0),
    // next morning: the painter, then the empty wall
    c(T.next, [GX + 1.4, 1.3, 1.8], [GX + .2, 1.25, -1.2], 54),
    c(T.empty1, [GX, 1.6, -.5], [GX, 1.6, WALLZ], 48, { creep: .9 }),
    c(T.guards, [GX + .6, 1.4, 1.4], [GX + .2, 1.45, -1.3], 48, { roll: -.04 }),
    // she wasn't: the photo studio, an empty stand
    c(T.wasnt, [PX + .4, 1.3, 2.0], [PX - .1, 1.2, -1.4], 52, { creep: .6, roll: .05 }),
    // a week shut; newspapers everywhere
    c(T.shuts, [OX + .2, 1.1, 3.0], [OX, 1.6, FAC], 56, { creep: .4 }),
    c(T.face, [OX + 1.2, 1.4, 2.6], [OX + 2.1, 1.35, -.7], 50, { roll: -.05 }),
    // the police question Picasso, at night
    c(W('newspapers') - .05, [OX + 1.95, 1.3, .35], [OX + 1.85, 1.2, -.4], 36, { creep: .6 }),
    c(T.police, [FX - .4, 1.45, 2.1], [FX, 1.1, -1.2], 52),
    c(T.picasso, [FX + .95, 1.4, 1.0], [FX + .6, 1.4, -.6], 46, { creep: .5 }),
    // it reopens: the queue, the crowd at the empty wall, Kafka
    c(T.reopens, [OX, 1.2, 3.6], [OX, 1.8, FAC], 56, { creep: .4 }),
    c(T.first, [OX - 3.6, 1.5, 2.6], [OX + .2, 1.2, -1.8], 54, { roll: .04 }),
    c(T.stare, [GX, 2.05, 3.2], [GX, 1.45, WALLZ], 50, { creep: .5 }),
    c(T.four2, [GX + .05, 1.62, -1.2], [GX, 1.6, WALLZ], 52, { creep: .6 }),
    c(T.kafka, [GX + 1.2, 1.6, 2.3], [GX + .35, 1.45, -.8], 52, { creep: .5 }),
    // Florence at sunset: the dealer; caught
    c(T.two, [DX - .9, 1.3, 1.9], [DX + .1, 1.2, -1.3], 52, { roll: -.04 }),
    c(W('Peruggia', 2) - .05, [DX + .95, 1.5, .25], [DX + .8, 1.55, -1.55], 40, { creep: .6 }),
    c(T.dealer, [DX - .2, 1.25, .8], [DX - .2, 1.15, -1.25], 46, { creep: .5 }),
    c(T.caught, [DX + .5, .45, 2.3], [DX + .6, 1.45, -1.3], 62, { roll: -.05 }),
    // the twist: before 1911 nobody looked at her... the split screen... today, the flashes
    wh(T.twist + .3, [GX + 1.2, 1.4, 2.6], [GX, 1.3, -1.6], 56),
    g(T.before + 1.0, [GX + .2, 1.3, 2.2], [GX, 1.4, -1.6], 54, 1.2),
    c(T.made, [GX, 1.75, 3.4], [GX, 1.45, WALLZ], 34),
    c(T.became, [GX, 1.6, -.4], [GX, 1.6, WALLZ], 46, { creep: .9 }),
  ];
  CUTS = keys.filter(k => k.move === 'cut' && k.t > .1).map(k => ({ t: k.t, frames: 5, zoom: .06 }));
  CUTS.push({ t: T.every, frames: 8 });
  const cp = new CamPath(keys, { fps: FPS, creep: .35, drift: .14 });
  cp.kick(T.empty1 + .1, .25); cp.kick(T.wasnt + .3, .3); cp.kick(T.shuts + .45, .3); cp.kick(T.caught + .5, .4);
  return cp;
}

// ---------------------------------------------------------------- SETUP
export async function setup(ctx) {
  C = ctx; W = wordTimes(ctx.words); times();
  DUR = Math.ceil((ctx.words[ctx.words.length - 1].end + 1.2) * FPS) / FPS;
  const { scene } = ctx;
  scene.background = new THREE.Color('#2a3048');
  const load = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = BASE + 'img/' + src; });
  const [mona, monaW, rocks, concert, cana] = await Promise.all(['mona.jpg', 'mona_wink.jpg', 'rocks.jpg', 'concert.jpg', 'cana.jpg'].map(load));
  dyn.monaImg = mona;
  img.mona = photoTex(mona); img.monaWink = photoTex(monaW); img.monaSmall = photoTex(mona, [180, 120, 600, 820], { tone: 'grayscale(1) sepia(.4)' });
  img.rocks = photoTex(rocks); img.rocks2 = photoTex(rocks, [80, 300, 520, 700]); img.concert = photoTex(concert); img.concert2 = photoTex(concert, [420, 60, 540, 430]);
  img.cana = photoTex(cana); img.cana1 = photoTex(cana, [120, 470, 1040, 380]); img.cana2 = photoTex(cana, [0, 0, 300, 420]); img.cana3 = photoTex(cana, [700, 0, 580, 400]);
  dyn.gold = flat('#e2b24a'); dyn.goldDark = flat('#a8741e'); dyn.goldSight = flat('#5a3a12');
  dyn.paper = newspaper('LE PETIT PARISIEN', 'LA JOCONDE A DISPARU!', mona); dyn.paper2 = newspaper('LE MATIN', 'VOLÉE AU LOUVRE!', mona);
  buildGallery(scene); buildOutside(scene); buildOffice(scene); buildShop(scene); buildPhoto(scene);
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, scene);
  for (const k of ['picasso', 'inspector']) cast[k + 'S'] = new Toon({ ...LOOK[k], body: 'seat' }, scene);
  for (const k of ['m1', 'w1', 'm2', 'guard']) cast[k + 'B'] = new Toon(LOOK[k], scene);          // second copies for the split screen
  dyn.armL = new Arm3D(scene, cast.peru); dyn.armR = new Arm3D(scene, cast.peru);
  dyn.sparkle = new Smoke(scene, { color: '#ffe680', maxPoints: 200, H: ctx.H, additive: true });
  dyn.handPaper = new THREE.Mesh(new THREE.PlaneGeometry(.3, .4), new THREE.MeshLambertMaterial({ map: dyn.paper, side: THREE.DoubleSide })); scene.add(dyn.handPaper);
  dyn.flyers = new Flyers(scene, dyn.paper, { n: 14, w: .3, h: .4 }); dyn.flyers2 = new Flyers(scene, dyn.paper2, { n: 10, w: .3, h: .4 });
  dyn.cam = cameraPath();
  toonify(scene);
}

// ---------------------------------------------------------------- the blueprint card (flat): the glass case he helped build
export function card(g, t, ctx) {
  const Wd = ctx.W, Hd = ctx.H, s = Wd / 1080, u = t - T.helped;
  blueprintPaper(g, Wd, Hd, { title: 'MUSÉE DU LOUVRE', sub: 'VITRINE · SALON CARRÉ', drift: u * 18 * s });
  g.save(); const z = 1 + u * .025; g.translate(Wd / 2, Hd * .44); g.scale(z, z); g.translate(-Wd / 2, -Hd * .44);
  const pw = 420 * s, ph = 610 * s, px = Wd / 2 - pw / 2, py = Hd * .44 - ph / 2;
  // the painting, ghosted in blue, inside its frame
  const k1 = lin(u, .0, .7), k2 = lin(u, .4, 1.2), k3 = lin(u, .9, 1.7), k4 = lin(u, 1.4, 2.2);
  if (k1 > .3) { g.save(); g.globalAlpha = .38 * lin(u, .2, .9); g.filter = 'grayscale(1) brightness(1.3)'; g.globalCompositeOperation = 'screen'; g.drawImage(dyn.monaImg, px, py, pw, ph); g.restore(); }
  penRect(g, px, py, pw, ph, k1, { width: 6 * s }); penRect(g, px - 40 * s, py - 40 * s, pw + 80 * s, ph + 80 * s, k1, { width: 4 * s });
  // the glass box in front: an offset rectangle joined at the corners (a simple oblique view)
  const ox = 60 * s, oy = -50 * s, gx = px - 70 * s, gy = py - 70 * s, gw = pw + 140 * s, gh = ph + 140 * s;
  penRect(g, gx, gy, gw, gh, k2, { width: 4 * s, color: 'rgba(200,240,255,.95)' });
  penRect(g, gx + ox, gy + oy, gw, gh, k2, { width: 4 * s, color: 'rgba(200,240,255,.95)' });
  for (const [cx, cy] of [[gx, gy], [gx + gw, gy], [gx, gy + gh], [gx + gw, gy + gh]]) penLine(g, [[cx, cy], [cx + ox, cy + oy]], k2 * 1.2 - .2, { width: 3 * s, color: 'rgba(200,240,255,.9)' });
  if (k2 > 0) { g.save(); g.globalAlpha = .12 * k2; g.fillStyle = '#cfefff'; g.fillRect(gx + ox, gy + oy, gw, gh); g.restore();
    g.save(); g.globalAlpha = .5 * k2; g.strokeStyle = '#ffffff'; g.lineWidth = 6 * s; g.beginPath(); g.moveTo(gx + ox + 60 * s, gy + oy + 120 * s); g.lineTo(gx + ox + 200 * s, gy + oy + 20 * s); g.moveTo(gx + ox + 90 * s, gy + oy + 190 * s); g.lineTo(gx + ox + 260 * s, gy + oy + 60 * s); g.stroke(); g.restore(); }
  // dimensions: 77 x 53 cm, the four hooks
  dimension(g, [px, py + ph + 110 * s], [px + pw, py + ph + 110 * s], '53 cm', k3, { size: 38 * s });
  dimension(g, [px - 120 * s, py], [px - 120 * s, py + ph], '77 cm', k3, { size: 38 * s });
  for (const [hx, hy] of [[px + 30 * s, py + 30 * s], [px + pw - 30 * s, py + 30 * s], [px + 30 * s, py + ph - 30 * s], [px + pw - 30 * s, py + ph - 30 * s]]) if (k3 > 0) { g.save(); g.globalAlpha = k3; g.fillStyle = '#ffe08a'; g.beginPath(); g.arc(hx, hy, 12 * s, 0, 6.29); g.fill(); g.restore(); }
  g.restore();
  note(g, 'GLASS', Wd * .78, Hd * .17, k4, { size: 56 * s, rot: .06 });
  note(g, '4 IRON HOOKS', Wd * .3, Hd * .76, lin(u, 1.8, 2.4), { size: 50 * s, rot: -.05, color: '#ffe08a' });
}

// ---------------------------------------------------------------- PER FRAME
const GRADE = { gallery: [1, 1, 1], outside: [1, 1, 1], office: [1, 1, 1], shop: [1, 1, 1], photo: [1, 1, 1] };
const SHADE = { gallery: '#ece2e8', outside: '#e8e4ee', office: '#e2e4f0', shop: '#f0e2d4', photo: '#e2e2f2' };
const walkTo = (t, t0, t1, a, b) => { const k = S(lin(t, t0, t1)); return [lerp(a.x, b.x, k), lerp(a.z, b.z, k), t > t0 && t < t1]; };

export function frame(t, ctx) {
  const { cam } = ctx;
  if (t >= T.helped && t < T.every) return { skip3d: true, bg: '#0f3772' };
  const cp = dyn.cam.apply(cam, t);
  const where = setFor(cam.position.x);
  const look = { ...REF_LOOK, inkWidth: 1.45 };
  reset();
  const split = where === 'gallery' && t >= T.made && t < T.became;
  let focus = scene(where, t, cam, look, split ? 'before' : null);
  if (split) {          // SPLIT: top 1910 (nobody looks), bottom today (everyone does)
    look.split = { k: S(lin(t, T.made, T.made + .35)), other: () => {
      reset(); setCam(cam, [GX + .1, 2.4, 3.6], [GX, 1.35, WALLZ], 36);
      const lb = { ...look, split: null }; scene('gallery', t, cam, lb, 'modern'); return lb; } };
    focus = null;
  }
  dyn.sparkle.update(t); dyn.dust.update(t); dyn.smoke.update(t); dyn.puff.update(t);
  if (focus) Object.assign(look, { focus: cam.position.distanceTo(focus), coc: 3.0, range: 2.2 });
  const kicked = [T.empty1 + .1, T.wasnt + .3, T.shuts + .45, T.caught + .5].some(k => t >= k - .05 && t < k + .4);
  look.blur = cp.moving > .15 && !kicked ? 16 : 0;
  return look;
}
function setFor(px) { let where = 'gallery', best = 1e9; for (const [k, x] of Object.entries(SETX)) { const d = Math.abs(px - x); if (d < best) { best = d; where = k; } } return where; }
function setCam(cam, pos, look, fov) { cam.position.set(...pos); cam.up.set(0, 1, 0); cam.lookAt(...look); cam.fov = fov; cam.updateProjectionMatrix(); }
function reset() {
  for (const c of Object.values(cast)) { c.hide(); c.mesh.rotation.z = 0; }
  dyn.armL.hide(); dyn.armR.hide(); dyn.handPaper.visible = false; dyn.flyers.hide(); dyn.flyers2.hide();
  for (const s of [dyn.sparkle, dyn.dust, dyn.smoke, dyn.puff]) s.wisps.length = 0;
}

function scene(where, t, cam, look, force = null) {
  C.scene.fog = new THREE.Fog('#2a2a34', 30, 80);
  for (const k of Object.keys(sets)) sets[k].g.visible = k === where;
  for (const [k, L] of Object.entries(dyn.rigs)) L.visible = k === where;
  const tint = [1, 1, 1].map((v, i) => v / GRADE[where][i]), shadeC = SHADE[where];
  const bl = (seed, ...sw) => blinkAt(t, seed, sw, FPS);
  const keyPos = dyn.keys[where].position;
  const put = (name, x, z, p, { y = 0, scale = 1, pitch = 0 } = {}) => {
    const c = cast[name]; c.show(); c.place(x, y, z, cam, tint, scale, pitch);
    c.draw({ shade: shadeC, lit: -1, rim: RIM, ...p }); c.castFrom(keyPos); return c;
  };
  const walkP = (on, ph = 0, sp = 9) => on ? { bob: Math.abs(Math.sin(t * sp + ph)) * 9, armL: [18 + Math.sin(t * sp + ph) * 18, 10], armR: [18 - Math.sin(t * sp + ph) * 18, 10] } : {};
  const runP = (ph = 0, dir = 1) => ({ bob: Math.abs(Math.sin(t * 16 + ph)) * 16, lean: 9 * dir, armL: [40 + Math.sin(t * 16 + ph) * 45, 40], armR: [40 - Math.sin(t * 16 + ph) * 45, 40] });
  const idle = (ph = 0) => ({ bob: Math.abs(Math.sin(t * 2.2 + ph)) * 3 });
  const jumpAt = t0 => { const u = (t - t0) / .4; return u > 0 && u < 1 ? { bob: -Math.sin(Math.PI * u) * 46 } : {}; };
  const poof = (p, t0, size = .35) => { const u = t - t0; if (u < 0 || u > .9) return; dyn.puff.wisps.push({ n: 18, size, alpha: .6 * (1 - u / .9), speed: .0, seed: 4, path: (uu, tt, i) => { const a = i * 2.4; const r = .15 + u * .9; return [p.x + Math.cos(a) * r, p.y + Math.sin(a) * r * .7, p.z + .2]; } }); };
  let focus = null;

  // ================= GALLERY =================
  if (where === 'gallery') {
    const mode = force || (t < T.monday ? 'hook' : t < T.see ? 'act' : t < T.every ? 'see' : t < T.next ? 'every' : t < T.wasnt ? 'empty' : t < T.twist ? 'crowd' : t < T.made ? 'before' : 'modern');
    const dawn = ['hook', 'act', 'every'].includes(mode), modern = mode === 'modern';
    dyn.rope.visible = modern; dyn.glassCase.visible = modern || mode === 'see';
    dyn.beams[0].visible = dyn.beams[1].visible = !modern;
    dyn.beams[0].material.uniforms.uStrength.value = .08; dyn.beams[0].material.uniforms.uT.value = t;
    dyn.galSun.intensity = 1.6;
    if (!modern) dyn.dust.wisps.push({ n: 70, size: .012, alpha: .7, speed: .05, seed: 2, path: (u, tt, i) => { const a = i * 2.39996; return [GX - .3 + Math.sin(a) * .7 + Math.sin(tt * .3 + i) * .1, .3 + ((i * .137 + tt * .02) % 1) * 3.8, -1.6 + Math.cos(a) * .6]; } });
    dyn.monaWink.visible = t >= T.follow + .3 && !force; dyn.monaFace.visible = !dyn.monaWink.visible;
    let monaOn = !['empty', 'crowd'].includes(mode), bundle = false;
    dyn.mona.position.copy(MONA); dyn.mona.rotation.set(0, 0, 0);
    const P0 = V(GX + .5, 0, WALLZ + .7);
    if (mode === 'hook') {                                     // lift, then carry to the door
      const lift = S(lin(t, .05, .6)), [x, z, w] = walkTo(t, T.walked, T.reason + .4, P0, V(DOOR.x - .25, 0, DOOR.z + .2));
      const P = put('peru', x, z, { expr: t < .7 ? 'focused' : 'grin', look: t < T.walked ? 0 : .7, gazeX: .5, blink: bl(1), ...(w ? walkP(true) : idle()), noArmL: true, noArmR: true });
      const held = t < T.walked ? MONA.clone().add(V(.35 * lift, .02 * lift, .5 * lift)) : P.toWorld(0, 470).add(V(0, 0, .12));
      dyn.mona.position.copy(held);
      dyn.armL.toon = dyn.armR.toon = cast.peru;
      dyn.armL.set(-1, held.clone().add(V(-.3, -.05, 0)), { sag: .05 }); dyn.armR.set(1, held.clone().add(V(.3, -.05, 0)), { sag: .05 });
      focus = held;
    } else if (mode === 'act') {                               // the act, slowly
      const lift = S(lin(t, T.lifts, T.lifts + .7)), wrapK = lin(t, T.wraps, T.wraps + .5);
      const [x, z, w] = walkTo(t, T.walks, T.walks + 1.6, P0, V(DOOR.x - .25, 0, DOOR.z + .2));
      const shirt = t >= T.wraps + .25, nm = shirt ? 'peruShirt' : 'peru';
      const P = put(nm, x, z, { expr: t >= T.wraps ? 'smug' : 'focused', look: w ? .7 : -.2, gazeX: w ? .6 : -.3, blink: bl(2), ...(w ? walkP(true) : idle()), noArmL: true, noArmR: true });
      let held = MONA.clone().add(V(.35 * lift, .02 * lift, .5 * lift));
      if (t >= T.wraps) held = held.lerp(P.toWorld(0, 480).add(V(0, 0, .14)), S(wrapK));
      if (shirt) { bundle = true; monaOn = false; dyn.bundle.position.copy(held); } else dyn.mona.position.copy(held);
      dyn.armL.toon = dyn.armR.toon = cast[nm];
      dyn.armL.set(-1, held.clone().add(V(-.3, -.05, 0)), { sag: .05 }); dyn.armR.set(1, held.clone().add(V(.3, -.05, 0)), { sag: .05 });
      focus = held;
    } else if (mode === 'see') {                               // flashback: he fits the glass case
      put('peru', GX + .62, WALLZ + .75, { expr: 'focused', look: -.6, gazeX: -.7, blink: bl(3), ...idle(), armL: [95 + Math.sin(t * 7) * 8, 40], armR: [60, 30] });
      put('work1', GX - .7, WALLZ + .85, { expr: 'neutral', look: .5, gazeX: .6, blink: bl(4), ...idle(1), armR: [95, 30], armL: [90, 30] }, { scale: .97 });
      focus = V(GX + .2, 1.5, WALLZ + .3);
    } else if (mode === 'every') {                             // workers in white smocks pass the guard reading his paper
      const k = (t - T.every) / 3.2;
      for (const [nm, ph, z] of [['work1', 0, -.4], ['peru', .9, -.1], ['work2', 1.8, .2]]) {
        const x = GX + 2.4 - (k * 4.2 + ph * .5) % 6; put(nm, x, z, { expr: nm === 'peru' ? 'smug' : 'neutral', look: -.6, gazeX: -.6, blink: bl(5 + ph * 3), ...walkP(true, ph) });
      }
      const G = put('guard', GX - 3.2, -1.15, { expr: 'neutral', look: .2, lid: .2, blink: bl(8), armL: [70, 60], armR: [70, 60] });
      dyn.handPaper.visible = true; dyn.handPaper.position.copy(G.toWorld(0, 520).add(V(0, 0, .16))); dyn.handPaper.lookAt(cam.position);
      focus = V(GX - 1.6, 1.2, -1.0);
    } else if (mode === 'empty') {                             // the painter finds four hooks; the guard shrugs
      const [x, z, w] = walkTo(t, T.next, T.next + 1.4, V(GX + 2.6, 0, .3), V(GX + .55, 0, -1.2));
      put('painter', x, z, { expr: t >= T.empty1 ? 'surprised' : 'smile', ...jumpAt(T.empty1), look: -.4, gazeX: -.5, blink: bl(9, T.empty1), ...(w ? walkP(true) : t >= T.empty1 ? { bob: jumpAt(T.empty1).bob } : idle()), armL: w ? undefined : t >= T.empty1 ? [150, 40] : [40, 60], armR: t >= T.empty1 && !w ? [150, 40] : undefined, sweat: t >= T.empty1 + .3 ? .7 : 0 });
      if (t >= T.guards) put('guard', GX - .5, -1.0, { expr: 'neutral', look: .5, gazeX: .5, blink: bl(10), armL: [125, 70], armR: [125, 70], lid: .15, bob: Math.abs(Math.sin((t - T.guards) * 5)) * 6 * (t < T.guards + 1 ? 1 : 0) });
      poof(MONA.clone().add(V(0, 0, .1)), T.empty1 - .05, .3);
      focus = t >= T.empty1 && t < T.guards ? V(GX, 1.6, WALLZ) : V(GX + .2, 1.4, -1.1);
    } else if (mode === 'crowd') {                             // reopened: a crowd stares at four hooks; Kafka among them
      const crowd = [['m1', -1.25, -.75], ['w1', -.6, -.9], ['kafka', .35, -.8], ['m2', 1.05, -.7], ['w4', 1.7, -.8], ['m4', -1.8, -.6],
        ['w2', -.95, .0], ['m3', .7, .05], ['w3', .05, .25], ['boy', -.25, -.35], ['guard', 2.6, -1.4]];
      const kaf = t >= T.kafka;
      crowd.forEach(([nm, x, z], i) => { if ((t >= T.four2 && t < T.kafka) || (kaf && z > -.3)) return;
        const isK = nm === 'kafka' && kaf; put(nm, GX + x, z, { expr: isK ? 'worried' : nm === 'guard' ? 'neutral' : 'neutral', back: !isK && nm !== 'guard', look: 0, blink: bl(11 + i), bob: Math.abs(Math.sin(t * 2.2 + i)) * 3 + (nm === 'boy' ? Math.abs(Math.sin(t * 5)) * 14 : 0), armL: [20, 10], armR: nm === 'm2' && !kaf ? [140, 30] : [20, 10] }); });
      focus = kaf ? cast.kafka.toWorld(0, 200) : V(GX, 1.6, WALLZ);
    } else if (mode === 'before') {                            // 1910: everyone walks past her
      const k = force ? (t - T.made) * .6 + 1.2 : t - T.twist, B = force ? 'B' : '';
      put('m1' + B, force ? GX - .75 + (t - T.made) * .2 : GX - 1.8 + k * .5, force ? -1.3 : -.9, { expr: 'neutral', look: .6, gazeX: .7, blink: bl(20), ...walkP(true) });
      put('w1' + B, force ? GX + .75 - (t - T.made) * .2 : GX + 1.9 - k * .45, force ? -1.1 : -.6, { expr: 'smile', look: 1, gazeX: 1, blink: bl(21), ...walkP(true, 1) });
      put('guard' + B, force ? GX - .5 : GX - 1.1, -1.7, { expr: 'neutral', look: .3, lid: .5, blink: 1, armL: [20, 10], armR: [20, 10], tilt: 8 });
      put('m2' + B, GX + 1.4, -1.4, { expr: 'smile', look: .9, gazeX: .9, blink: bl(22), ...idle(2) });
      focus = V(GX, 1.4, -1.2);
    } else if (modern) {                                       // today: a wall of phones and flashes
      const crowd = [['t1', -1.3, -.55], ['t2', -.6, -.7], ['t3', .15, -.65], ['t4', .85, -.6], ['t5', 1.5, -.45], ['t6', -1.9, -.35], ['w2', -.2, -.1], ['m2', .55, .05]];
      if (force || t < T.became) crowd.forEach(([nm, x, z], i) => put(nm, GX + x, z, { back: true, armR: [150 + Math.sin(t * 3 + i) * 6, 30], propR: 'phone', screen: '#fff8e0', armL: [20 + (i % 2) * 120, 10], propL: i % 2 ? 'phone' : undefined, ...idle(i) }));
      let f = 0; for (const o of [0, .23, .51, .8, 1.12, 1.35, 1.6, 1.9, 2.3, 2.6, 2.9, 3.3, 3.6]) { const d = t - T.made - o; if (d >= 0 && d < .12) f = Math.max(f, 1 - d / .12); }
      look.flash = f * .4; focus = V(GX, 1.6, WALLZ);
      if (t >= T.became && !force) dyn.sparkle.wisps.push({ n: 26, size: .035, alpha: .9, speed: .5, seed: 5, path: (u, tt, i) => { const a = i * 2.4 + tt * 1.2; return [MONA.x + Math.cos(a) * (.42 + u * .1), MONA.y + Math.sin(a) * (.55 + u * .1), MONA.z + .12]; } });
    }
    dyn.glint.position.x = GX - .12 + Math.sin(t * .6) * .08;
    dyn.mona.visible = monaOn; dyn.bundle.visible = bundle;
  }

  // ================= OUTSIDE =================
  if (where === 'outside') {
    const dawn = t < T.shuts, open = t >= T.reopens + .4;
    dyn.sky.material.map = dyn.skyDay; dyn.outSun.material.uniforms.uStrength.value = .05;
    dyn.sign.material.map = open ? dyn.signOpen : dyn.signClosed; dyn.sign.material.needsUpdate = true;
    const doorK = t >= T.reopens ? S(lin(t, T.reopens + .1, T.reopens + .8)) : t >= T.shuts ? 1 - S(lin(t, T.shuts + .1, T.shuts + .45)) : 0;
    dyn.doorL.position.x = OX - .4 - doorK * .55; dyn.doorR.position.x = OX + .4 + doorK * .55;
    // passers-by in the background, every outside shot
    const pass = [['m4', 0, -1.7, 1], ['w4', 2.4, -1.5, -1]]; if (!(t >= T.reopens && t < T.stare)) pass.forEach(([nm, ph, z, d], i) => { const x = OX - 6 + ((t * .7 + ph * 3) % 12); put(nm, d > 0 ? x : 2 * OX - x, z, { expr: 'neutral', look: d * .7, gazeX: d * .7, blink: bl(80 + i), ...walkP(true, ph) }, { scale: .95 }); });
    if (t >= T.shuts && t < T.face) {                          // a guard slams the doors and hangs the sign
      put('guard', OX + 1.0, FAC + .75, { expr: 'angry', look: .3, blink: bl(30), armR: [100, 40], armL: [20, 10] });
      put('m1', OX - 1.4, FAC + 1.6, { expr: 'surprised', look: .4, gazeX: .5, blink: bl(34), ...idle() });
    }
    if (t >= T.face && t < T.police) {                         // the kiosk: her face everywhere; a newsboy runs in shouting; papers fly
      const k = S(lin(t, T.face, T.face + .7));
      const B = put('boy', lerp(dyn.kiosk.x - 2.6, dyn.kiosk.x - .8, k), dyn.kiosk.z + .45, { expr: 'laugh', look: .3, blink: bl(31), mouth: Math.abs(Math.sin(t * 9)) * .8, ...(k < 1 ? runP(0, 1) : { armR: [150 + Math.sin(t * 8) * 12, 20], armL: [20, 10] }) });
      dyn.handPaper.visible = true; dyn.handPaper.position.copy(B.toWorld(70, 260).add(V(0, 0, .1))); dyn.handPaper.lookAt(cam.position);
      put('m1', dyn.kiosk.x - 1.7, dyn.kiosk.z + .1, { expr: 'surprised', look: .4, gazeX: .5, blink: bl(32), ...idle() });
      put('w1', dyn.kiosk.x + .9, dyn.kiosk.z + .5, { expr: 'surprised', look: -.4, gazeX: -.5, blink: bl(33), ...idle(1) });
      const fly = (i, tt) => { const u = tt - T.face - i * .09; if (u < 0) return { on: false }; const R = rng(i + 3), a = R() * 6.28;
        return { pos: [dyn.kiosk.x - .4 + Math.cos(a) * (.4 + u * .9) - u * .5, 1.0 + u * .9 + Math.sin(u * 3 + i) * .25, dyn.kiosk.z + .9 + R() * 1.2 + u * .3], rot: [u * 3 + i, u * 4.2 + R() * 3, u * 2] }; };
      dyn.flyers.update(t, fly); dyn.flyers2.update(t, (i, tt) => fly(i + 14, tt));
      focus = V(dyn.kiosk.x - .5, 1.4, dyn.kiosk.z + .3);
    }
    if (t >= T.reopens && t < T.stare) {                       // the queue out of the door
      const q = [['m1', -.8], ['w1', -1.5], ['m2', -2.2], ['w2', -2.9], ['m3', -3.6], ['kafka', -4.3], ['w3', -5.0], ['boy', -5.6], ['m4', -6.3], ['w4', -7.0]];
      if (t >= T.first - .1) q.forEach(([nm, dx], i) => put(nm, OX + dx, FAC + 1.3 + (i % 2) * .15, { expr: i % 3 ? 'neutral' : 'smile', look: .8, gazeX: .8, blink: bl(40 + i), ...idle(i), armL: [20, 10], armR: [20, 10] }));
      focus = V(OX - 1.5, 1.3, FAC + 1.3);
    }
  }

  // ================= OFFICE: Picasso questioned under a swinging lamp =================
  if (where === 'office') {
    const d = dyn.desk, sw = Math.sin(t * 1.6) * .16;
    dyn.pend.rotation.z = sw; const bulb = new THREE.Vector3(Math.sin(sw) * 1.7, 3.5 - Math.cos(sw) * 1.7, 0).add(V(d.x, 0, d.z));
    dyn.pendLight.position.copy(bulb); dyn.pendLight.target.position.set(d.x + Math.sin(sw) * .4, 0, d.z);
    dyn.pendBeam.position.set(bulb.x + Math.sin(sw) * -.4, .9, d.z); dyn.pendBeam.rotation.z = sw * .5;
    const I = put('inspectorS', d.x + .1, d.z - .55, { expr: t >= T.picasso ? 'angry' : 'focused', look: .45, gazeX: .5, blink: bl(50), armL: [70, 30], armR: t >= T.picasso ? [100 + Math.sin(t * 6) * 10, 0] : [110, 20], brow: .6 }, { y: .52 - .272 * LOOK.inspector.height });
    put('picassoS', d.x + .65, d.z + .55, { expr: 'worried', look: -.5, gazeX: -.6, blink: bl(51, T.picasso), armL: [40, 60], armR: [40, 60], sweat: .9, bob: Math.abs(Math.sin(t * 14)) * 2 }, { y: .5 - .272 * LOOK.picasso.height });
    const pipe = I.toWorld(60, 230);
    dyn.smoke.wisps.push({ n: 30, size: .05, alpha: .2, speed: .12, seed: 3, path: (u, tt, i) => [pipe.x + Math.sin(u * 5 + tt) * .08 * u, pipe.y + u * 1.0, pipe.z + .05] });
    focus = t >= T.picasso ? cast.picassoS.toWorld(0, 200) : V(d.x, 1.1, d.z);
  }

  // ================= SHOP: Florence at sunset, the dealer, caught =================
  if (where === 'shop') {
    const T0 = dyn.shopTable, caught = t >= T.caught + .3;
    dyn.mona.parent !== sets.shop.g && sets.shop.g.add(dyn.mona);
    dyn.mona.visible = true; dyn.monaFace.visible = true; dyn.monaWink.visible = false; dyn.mona.position.set(T0.x - .05, T0.y + .5, T0.z - .1); dyn.mona.rotation.set(-.25, 0, 0);
    put('dealer', T0.x - .6, T0.z - .5, { expr: caught ? 'smug' : 'surprised', look: .4, gazeX: .4, blink: bl(60, T.dealer), armR: [90, 20], armL: [20, 10], lean: t >= T.dealer && !caught ? 6 : 0 });
    put('peruSuit', T0.x + .8, T0.z - .3, { ...jumpAt(T.caught + .3), expr: caught ? 'worried' : t >= W('Peruggia', 2) ? 'grin' : 'proud', look: -.4, gazeX: -.5, blink: bl(61, T.caught), armL: caught ? [160, -20] : [20, 10], armR: caught ? [160, -20] : [20, 10], sweat: caught ? 1 : 0 });
    if (t >= T.caught) {
      const k = S(lin(t, T.caught, T.caught + .55));
      put('cara1', lerp(DX + 2.7, T0.x + 1.5, k), T0.z + .2, { expr: 'angry', look: -.5, gazeX: -.6, blink: bl(62), ...(k < 1 ? runP(0, -1) : { armR: [80, 0], armL: [20, 10] }) });
      put('cara2', lerp(DX + 3.3, T0.x + 2.15, k), T0.z + .55, { expr: 'angry', look: -.5, gazeX: -.6, blink: bl(63), ...(k < 1 ? runP(1, -1) : { armR: [60, 0], armL: [20, 10] }) });
    }
    dyn.dust.wisps.push({ n: 50, size: .012, alpha: .7, speed: .05, seed: 7, path: (u, tt, i) => { const a = i * 2.39996; return [DX + .5 + Math.sin(a) * .8, .4 + ((i * .137 + tt * .02) % 1) * 2.2, -.6 + Math.cos(a) * .6 + Math.sin(tt * .3 + i) * .1]; } });
    poof(V(T0.x + 1.1, 1.3, T0.z), T.caught + .45, .4);
    focus = V(T0.x, 1.2, T0.z);
  } else if (dyn.mona.parent !== sets.gallery.g) { sets.gallery.g.add(dyn.mona); dyn.mona.rotation.set(0, 0, 0); }

  // ================= PHOTO: she wasn't there =================
  if (where === 'photo') {
    const u = t - T.wasnt;
    put('photog', dyn.stand.x + .9, dyn.stand.z + .3, { ...jumpAt(T.wasnt + .25), expr: 'surprised', look: -.6, gazeX: -.7, blink: bl(70, T.wasnt + .2), armL: [130, 40], armR: [20, 10], sweat: .8 });
    const k = S(lin(u, .5, 1.4));
    put('guard', lerp(dyn.stand.x - .9, dyn.stand.x - 3.2, k), dyn.stand.z + .4, { expr: 'surprised', look: -.6, gazeX: -.5, blink: bl(71, T.wasnt + .2), sweat: .7, ...(k > 0 && k < 1 ? runP(0, -1) : { armL: [150, 30], armR: [150, 30] }) });
    if (u < 1.2) dyn.puff.wisps.push({ n: 40, size: .2, alpha: .25 * (1 - u / 1.2), speed: .2, seed: 9, path: (uu, tt, i) => [dyn.camPos.x + .3 + Math.sin(i) * .3 * uu, 2.25 + uu * .6, dyn.camPos.z + .1 + Math.cos(i) * .2] });
    focus = V(dyn.stand.x, 1.3, dyn.stand.z);
  }
  return focus;
}

export function overlay() {}
