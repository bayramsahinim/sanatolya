// "Two of the biggest auction houses on Earth once played rock, paper, scissors... for a painting worth millions."
// Christie's vs Sotheby's (Maspro Denkoh's collection, a Cezanne as the star), the 11-year-old twins' advice, then the
// Zhejiang University study (Wang, Xu & Zhou 2014): winners repeat, losers switch to the move that beat them.
// Look: the approved bright reference toon look (copied from monalisa-en). Sets (x): BOARD 0, CLASS 100, LAB 200.
import * as THREE from 'three';
import { stoneTex, woodTex, painted, flat, rng, shade } from '/engine/src/paint.js';
import { Toon, Arm3D, blinkAt, rpsHand } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { Smoke, beam, Flyers } from '/engine/src/fx.js';
import { blueprintPaper, penLine, penRect, dimension, note } from '/engine/src/cards.js';
import { toonify, REF_LOOK } from '/engine/src/toonworld.js';

export const NAME = 'rps-en';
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
const BASE = '/stories/rps-en/';

let C, W;
const cast = {}, sets = {}, dyn = {}, img = {};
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
function skyTex(top, bottom, sun = null) {
  const [sc, sg] = cvs(512, 256); const gr = sg.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, top); gr.addColorStop(1, bottom); sg.fillStyle = gr; sg.fillRect(0, 0, 512, 256);
  if (sun) { const s = sg.createRadialGradient(sun[0], sun[1], 4, sun[0], sun[1], 120); s.addColorStop(0, 'rgba(255,240,200,1)'); s.addColorStop(.15, 'rgba(255,220,150,.7)'); s.addColorStop(1, 'rgba(255,200,120,0)'); sg.fillStyle = s; sg.fillRect(0, 0, 512, 256); }
  sg.fillStyle = 'rgba(255,255,255,.85)'; for (const [x, y, r] of [[90, 90, 30], [125, 80, 40], [165, 95, 26], [380, 60, 26], [418, 55, 36], [450, 64, 24]]) { sg.beginPath(); sg.arc(x, y, r, 0, 6.29); sg.fill(); }
  return ctex(sc);
}

// ---------------------------------------------------------------- small helpers for this story
function cezanneTex() {            // a painted Provencal landscape in Cezanne's manner: blocks of colour, then small slanted brush strokes
  const [c, g] = cvs(800, 640), R = rng(4);
  const sk = g.createLinearGradient(0, 0, 0, 330); sk.addColorStop(0, '#8ab4d0'); sk.addColorStop(1, '#dce8e0'); g.fillStyle = sk; g.fillRect(0, 0, 800, 640);
  g.fillStyle = '#9aa8c0'; g.beginPath(); g.moveTo(0, 300); g.lineTo(180, 250); g.lineTo(330, 150); g.lineTo(450, 230); g.lineTo(620, 210); g.lineTo(800, 280); g.lineTo(800, 640); g.lineTo(0, 640); g.fill();
  g.fillStyle = '#c8a868'; g.fillRect(0, 380, 800, 260); g.fillStyle = '#8aa060'; g.fillRect(0, 330, 800, 60);
  g.fillStyle = '#ecdcb4'; g.fillRect(470, 300, 170, 100); g.fillStyle = '#c86a3a'; g.beginPath(); g.moveTo(460, 304); g.lineTo(555, 262); g.lineTo(650, 304); g.fill();
  g.fillStyle = '#5a7aa0'; for (const x of [500, 590]) g.fillRect(x, 330, 22, 30);
  const blob = (x, y, rx, ry, col) => { g.fillStyle = col; g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, 6.29); g.fill(); };
  for (const [x, y, rx, ry] of [[170, 200, 160, 150], [300, 150, 120, 120], [80, 280, 90, 110], [720, 230, 90, 130]]) { blob(x, y, rx, ry, '#2e5a3a'); blob(x - rx * .2, y - ry * .2, rx * .7, ry * .6, '#4a7a44'); }
  g.strokeStyle = '#4a3428'; g.lineWidth = 12; for (const [x0, x1] of [[160, 190], [250, 290], [90, 110], [730, 720]]) { g.beginPath(); g.moveTo(x0, 640); g.quadraticCurveTo(x0 + 10, 450, x1, 250); g.stroke(); }
  g.lineWidth = 1; g.globalAlpha = .5;
  for (let i = 0; i < 5000; i++) { const x = R() * 800, y = R() * 640, d = g.getImageData ? null : null;
    const tree = ((x - 170) ** 2 / 160 ** 2 + (y - 200) ** 2 / 150 ** 2 < 1) || ((x - 300) ** 2 + (y - 150) ** 2 < 120 ** 2) || ((x - 720) ** 2 / 90 ** 2 + (y - 230) ** 2 / 130 ** 2 < 1);
    if (x > 460 && x < 650 && y > 260 && y < 400) continue;
    g.fillStyle = tree ? ['#2a4a34', '#5a8a4a', '#3a6a3a', '#7a9a50', '#2a4a5a'][i % 5] : y < 260 ? ['#a8c4d8', '#eef2ea', '#8aaccc', '#c8d8e0'][i % 4] : y < 330 ? ['#8a9ab8', '#a8b0c8', '#7a8aa8'][i % 3] : ['#d8bc78', '#b89a58', '#9aaa68', '#e4cc94', '#c88a58'][i % 5];
    g.save(); g.translate(x, y); g.rotate(-.6 + R() * .3); g.fillRect(-7, -2.5, 14, 5); g.restore(); }
  g.globalAlpha = 1;
  return ctex(c);
}
function plaque(text, bg, fg) { return textTex([[text, 64, 70, fg, '800 X Poppins, sans-serif']], 512, 140, bg, fg, { border: fg }); }
function skyline() {               // a bright Tokyo skyline for the boardroom window
  const [c, g] = cvs(512, 420); const sk = g.createLinearGradient(0, 0, 0, 420); sk.addColorStop(0, '#5aa8f0'); sk.addColorStop(1, '#cfe8ff'); g.fillStyle = sk; g.fillRect(0, 0, 512, 420);
  g.fillStyle = 'rgba(255,255,255,.9)'; for (const [x, y, r] of [[90, 70, 26], [120, 62, 34], [150, 72, 22], [380, 50, 22], [410, 46, 30]]) { g.beginPath(); g.arc(x, y, r, 0, 6.29); g.fill(); }
  g.fillStyle = '#e8e8f0'; g.beginPath(); g.moveTo(330, 260); g.lineTo(400, 150); g.lineTo(470, 260); g.fill(); g.fillStyle = '#f8f8ff'; g.beginPath(); g.moveTo(382, 180); g.lineTo(400, 150); g.lineTo(418, 180); g.fill();
  const R = rng(6); for (let x = 0; x < 512; x += 46) { const h = 120 + R() * 170, col = ['#8aa0c0', '#a8b8d0', '#7a90b0', '#b8c8dc'][Math.floor(R() * 4)];
    g.fillStyle = col; g.fillRect(x, 420 - h, 42, h); g.fillStyle = 'rgba(255,255,255,.55)'; for (let yy = 420 - h + 10; yy < 410; yy += 16) for (let xx = x + 5; xx < x + 38; xx += 10) g.fillRect(xx, yy, 5, 8); }
  g.fillStyle = '#e8483a'; g.fillRect(250, 110, 8, 200); for (let k = 0; k < 6; k++) { g.fillRect(236 + k * 3, 140 + k * 28, 36 - k * 6, 6); }
  return ctex(c);
}
function chalkTex(kind) {          // the chalkboard: the rock -> scissors -> paper -> rock wheel, or a page of tally marks
  const [c, g] = cvs(1024, 512); g.fillStyle = '#2f5a46'; g.fillRect(0, 0, 1024, 512);
  const R = rng(3); for (let i = 0; i < 300; i++) { g.fillStyle = `rgba(255,255,255,${R() * .05})`; g.fillRect(R() * 1024, R() * 512, 30, 3); }
  g.strokeStyle = '#f4f0e0'; g.fillStyle = '#f4f0e0'; g.lineWidth = 6; g.lineCap = 'round';
  g.font = '800 46px Poppins, sans-serif'; g.textAlign = 'center';
  if (kind === 'wheel') {
    const P = [[300, 150, 'ROCK'], [720, 150, 'SCISSORS'], [510, 400, 'PAPER']];
    for (const [x, y, s] of P) g.fillText(s, x, y);
    const arr = (x0, y0, x1, y1) => { g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke(); const a = Math.atan2(y1 - y0, x1 - x0); g.beginPath(); g.moveTo(x1, y1); g.lineTo(x1 - 26 * Math.cos(a - .5), y1 - 26 * Math.sin(a - .5)); g.moveTo(x1, y1); g.lineTo(x1 - 26 * Math.cos(a + .5), y1 - 26 * Math.sin(a + .5)); g.stroke(); };
    arr(410, 140, 590, 140); arr(700, 190, 570, 350); arr(450, 360, 310, 190);
    g.font = '800 30px Poppins, sans-serif'; g.fillText('beats', 500, 120); g.fillText('beats', 690, 290); g.fillText('beats', 320, 290);
  } else {
    g.fillText('ROUND 217', 512, 80);
    for (let k = 0; k < 18; k++) { const x0 = 90 + (k % 9) * 100, y0 = 150 + Math.floor(k / 9) * 170; for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(x0 + i * 16, y0); g.lineTo(x0 + i * 16, y0 + 100); g.stroke(); } g.beginPath(); g.moveTo(x0 - 10, y0 + 80); g.lineTo(x0 + 66, y0 + 20); g.stroke(); }
  }
  return ctex(c);
}
function screenTex(stage) {        // the lab's big screen: rows of games, then the hidden pattern lights up
  const [c, g] = cvs(1024, 576); g.fillStyle = '#14203a'; g.fillRect(0, 0, 1024, 576);
  g.fillStyle = '#7ad0ff'; g.font = '800 48px Poppins, sans-serif'; g.textAlign = 'center'; g.fillText(stage ? 'HIDDEN PATTERN' : '360 STUDENTS · 300 ROUNDS', 512, 70);
  const R = rng(11), cols = ['#ff6a5a', '#ffd04a', '#5ad0ff'];
  for (let r = 0; r < 7; r++) for (let k = 0; k < 22; k++) { const x = 60 + k * 42, y = 120 + r * 62, v = Math.floor(R() * 3);
    g.fillStyle = cols[v]; g.globalAlpha = stage && (k + r) % 3 ? .25 : 1; g.beginPath(); g.arc(x, y, 15, 0, 6.29); g.fill(); }
  g.globalAlpha = 1;
  if (stage) { g.strokeStyle = '#ffffff'; g.lineWidth = 6; for (let r = 0; r < 7; r++) { g.beginPath(); for (let k = 0; k < 22; k++) { const x = 60 + k * 42, y = 120 + r * 62; if ((k + r) % 3 === 0) { g.lineTo(x, y); } } g.stroke(); } }
  return ctex(c);
}

// ---------------------------------------------------------------- BOARD (x = 0): a Tokyo boardroom
const BX = 0, KX = 100, LX = 200;
const TBL = V(BX, .76, -1.0), EASEL = V(BX - 2.05, 0, -1.75);
function buildBoard(scene) {
  const X = BX, g = new THREE.Group(); scene.add(g);
  box(g, 14, .1, 10, X, -.05, 1, painted(woodTex({ base: '#d89a60', rep: [8, 6], plank: 40 })));
  // a big patterned rug under the table
  const [rc, rg] = cvs(512, 256); rg.fillStyle = '#2a6a8a'; rg.fillRect(0, 0, 512, 256); rg.strokeStyle = '#f0c860'; rg.lineWidth = 12; rg.strokeRect(14, 14, 484, 228); rg.strokeStyle = '#f4ece0'; rg.lineWidth = 4; rg.strokeRect(36, 36, 440, 184);
  for (let x = 80; x < 480; x += 80) { rg.fillStyle = '#e8b040'; rg.beginPath(); rg.moveTo(x, 128); rg.lineTo(x + 22, 106); rg.lineTo(x + 44, 128); rg.lineTo(x + 22, 150); rg.fill(); }
  box(g, 5.2, .012, 2.8, X, .006, -.9, painted(ctex(rc)));
  const WZ = -2.6, wall = painted(damaskTex('#9ccfd6', [6, 2])), wallS = painted(damaskTex('#94c6cd', [5, 2]));
  box(g, 14, 4.2, .12, X, 2.1, WZ - .06, wall); for (const s of [-1, 1]) box(g, .12, 4.2, 10, X + s * 4.2, 2.1, 1, wallS);
  const walnut = flat('#6a4026'), cream = flat('#f4ead6');
  for (const [W2, D2, x, z, ry] of [[14, .1, X, WZ + .02, 0], [10, .1, X - 4.12, 1, Math.PI / 2], [10, .1, X + 4.12, 1, Math.PI / 2]]) {
    const r = new THREE.Group(); g.add(r); r.position.set(x, 0, z); r.rotation.y = ry;
    box(r, W2, 1.0, D2, 0, .5, 0, painted(woodTex({ base: '#8a5a32', rep: [6, 1], vertical: true }))); box(r, W2, .06, D2 + .05, 0, 1.02, .02, walnut);
    box(r, W2, .12, D2 + .04, 0, 3.9, .02, cream);
  }
  box(g, 14, .2, 10, X, 4.2, 1, cream);
  // the window wall on the right: Tokyo, Mount Fuji, the red tower
  box(g, 2.4, 1.7, .06, X + 1.9, 2.25, WZ + .02, walnut); glowPlane(g, 2.25, 1.55, X + 1.9, 2.25, WZ + .06, skyline(), 1.05);
  box(g, .05, 1.55, .05, X + 1.9, 2.25, WZ + .1, walnut); box(g, 2.25, .05, .05, X + 1.9, 2.25, WZ + .1, walnut);
  for (const s of [-1, 1]) box(g, .35, 2.2, .05, X + 1.9 + s * 1.35, 2.25, WZ + .12, flat('#e8c870'));
  // a gilt frame on the left wall and a company sign
  gilt(g, .9, .7, img.cez2, { x: X - 1.3, y: 2.35, z: WZ + .02 });
  plane(g, 1.5, .3, X - 1.3, 3.3, WZ + .03, painted(textTex([['MASPRO DENKOH', 64, 70, '#f4ead6', '800 X Poppins, sans-serif']], 1024, 140, '#2a4a6a', '#000', { border: '#f0c860' })));
  // the long table, leather chairs, water glasses, name plaques
  box(g, 3.2, .08, 1.0, TBL.x, TBL.y - .04, TBL.z, flat('#5a341e')); box(g, 3.3, .04, 1.1, TBL.x, TBL.y - .1, TBL.z, flat('#4a2a18'));
  for (const dx of [-1.4, 1.4]) box(g, .14, .7, .8, TBL.x + dx, .35, TBL.z, flat('#4a2a18'));
  for (const dx of [-1.45, 1.45]) { cyl(g, .05, .06, .1, TBL.x + dx, TBL.y + .05, TBL.z + .3, new THREE.MeshLambertMaterial({ color: '#dff4ff', transparent: true, opacity: .55 })); }
  dyn.plC = plane(g, .5, .14, TBL.x - .95, TBL.y + .08, TBL.z + .42, painted(plaque("CHRISTIE'S", '#fbf2e0', '#b8202c')));
  dyn.plS = plane(g, .5, .14, TBL.x + .95, TBL.y + .08, TBL.z + .42, painted(plaque("SOTHEBY'S", '#fbf2e0', '#1e3a8a')));
  // the Cezanne on an easel at the head of the room, with a small brass lamp over it
  for (const a of [-.25, .25]) cyl(g, .025, .025, 2.0, EASEL.x + a * .9, .95, EASEL.z, flat('#7a4a28'), [0, 0, -a * .5], 6);
  cyl(g, .025, .025, 1.9, EASEL.x, .9, EASEL.z - .35, flat('#7a4a28'), [.35, 0, 0], 6); box(g, .9, .05, .1, EASEL.x, .95, EASEL.z + .05, flat('#7a4a28'));
  dyn.cez = gilt(g, .82, .66, img.cez, { x: EASEL.x, y: 1.4, z: EASEL.z + .06, ry: .12 });
  // plants, a sideboard with a vase, pendant lamps
  for (const [px, pz] of [[-3.6, -2.0], [3.5, -2.0]]) { cyl(g, .22, .17, .42, X + px, .21, pz, flat('#f4ead6'), [0, 0, 0], 20); const leaf = flat('#2e7a3a');
    for (let i = 0; i < 11; i++) { const a = i / 11 * 6.283; const m = ball(g, .34, X + px + Math.cos(a) * .2, .95 + (i % 3) * .14, pz + Math.sin(a) * .2, leaf, [.14, .7, .04]); m.rotation.set(Math.sin(a) * .9, a, Math.cos(a) * .9); } }
  box(g, 1.4, .8, .45, X - 1.3, .4, WZ + .3, walnut); cyl(g, .1, .14, .4, X - 1.6, 1.0, WZ + .3, flat('#e8483a'), [0, 0, 0], 16);
  for (const dx of [-.9, .9]) { cyl(g, .006, .006, 1.2, X + dx, 3.6, TBL.z, flat('#1a1a1a'), [0, 0, 0], 4); const sh = new THREE.Mesh(new THREE.CylinderGeometry(.1, .3, .22, 24, 1, true), new THREE.MeshLambertMaterial({ color: '#f0c860', side: THREE.DoubleSide })); sh.position.set(X + dx, 2.95, TBL.z); g.add(sh); lamp(g, new THREE.SphereGeometry(.06, 12, 8), X + dx, 2.88, TBL.z, HDR(3.2, 2.9, 2.2)); }
  rig(scene, 'board', X, { hemi: ['#fffaf0', '#a89070', 1.9], key: ['#fff2dc', 20], rim: '#ffe0b0', fillK: 10 });
  dyn.sparkle = new Smoke(scene, { color: '#ffe680', maxPoints: 260, H: C.H, additive: true });
  sets.board = { g }; shadows(g);
}

// ---------------------------------------------------------------- CLASS (x = 100): a London school classroom
const DESK = V(KX, .62, -1.0);
function buildClass(scene) {
  const X = KX, g = new THREE.Group(); scene.add(g);
  box(g, 12, .1, 10, X, -.05, 1, painted(woodTex({ base: '#e0b070', rep: [7, 6] })));
  const WZ = -2.4; box(g, 12, 3.8, .1, X, 1.9, WZ - .05, painted(stoneTex({ base: '#f6d878', seam: '#ecc868', bw: 512, bh: 512, rep: [3, 2] })));
  for (const s of [-1, 1]) box(g, .12, 3.8, 10, X + s * 4.0, 1.9, 1, painted(stoneTex({ base: '#f0d070', seam: '#e6c060', bw: 512, bh: 512, rep: [3, 2] })));
  box(g, 12, .7, .06, X, .35, WZ + .01, flat('#5aa0c8')); box(g, 12, .05, .1, X, .72, WZ + .03, flat('#2a6a9a'));
  box(g, 12, .2, 10, X, 3.8, 1, flat('#fbf6e8'));
  // the chalkboard and its tray
  box(g, 2.9, 1.3, .06, X - .2, 2.0, WZ + .02, flat('#7a4a28')); dyn.chalk = plane(g, 2.75, 1.17, X - .2, 2.0, WZ + .06, new THREE.MeshLambertMaterial({ map: dyn.chalkWheel }));
  box(g, 2.8, .05, .12, X - .2, 1.34, WZ + .1, flat('#7a4a28'));
  // alphabet strip, a world map, kids' drawings, a clock, a window with a London sky
  const [ac, ag] = cvs(1024, 64); ag.fillStyle = '#fbf6e8'; ag.fillRect(0, 0, 1024, 64); ag.font = '800 40px Poppins'; ag.textBaseline = 'middle'; 'ABCDEFGHIJKLM'.split('').forEach((ch, i) => { ag.fillStyle = ['#e8483a', '#2a8ac8', '#3aa85a', '#e8a020'][i % 4]; ag.fillText(ch, 20 + i * 78, 34); });
  plane(g, 5, .32, X - .2, 3.05, WZ + .03, painted(ctex(ac)));
  for (const [x, y, col] of [[-2.6, 2.2, '#e8483a'], [-3.2, 1.7, '#3a8ac8'], [-2.5, 1.45, '#3aa85a']]) { box(g, .45, .35, .02, X + x, y, WZ + .02, flat('#fbf6e8')); ball(g, .1, X + x, y, WZ + .04, flat(col), [1, 1, .2]); }
  cyl(g, .2, .2, .04, X + 2.2, 2.9, WZ + .04, flat('#fbf6e8'), [Math.PI / 2, 0, 0], 28); cyl(g, .22, .22, .03, X + 2.2, 2.9, WZ + .02, flat('#e8483a'), [Math.PI / 2, 0, 0], 28);
  box(g, .02, .14, .02, X + 2.2, 2.95, WZ + .07, flat('#2a2a2a')); box(g, .1, .02, .02, X + 2.24, 2.9, WZ + .07, flat('#2a2a2a'));
  box(g, 1.3, 1.3, .06, X + 2.2, 1.8, WZ + .02, flat('#fbf6e8')); glowPlane(g, 1.15, 1.15, X + 2.2, 1.8, WZ + .06, skyTex('#6aa8e8', '#d8ecf8'), 1.05);
  box(g, .04, 1.15, .05, X + 2.2, 1.8, WZ + .1, flat('#fbf6e8')); box(g, 1.15, .04, .05, X + 2.2, 1.8, WZ + .1, flat('#fbf6e8'));
  // two small desks pushed together, chairs, a pencil pot, books; a shelf of bright boxes
  box(g, 1.3, .05, .6, DESK.x, DESK.y, DESK.z, flat('#f4ead6')); for (const [dx, dz] of [[-.6, -.25], [.6, -.25], [-.6, .25], [.6, .25]]) cyl(g, .025, .025, .6, DESK.x + dx, .3, DESK.z + dz, flat('#3a6aa8'), [0, 0, 0], 6);
  cyl(g, .05, .05, .12, DESK.x - .05, DESK.y + .08, DESK.z - .22, flat('#e8483a')); for (const [dx, col] of [[-.4, '#3aa85a'], [-.25, '#e8a020']]) box(g, .22, .04, .3, DESK.x + dx, DESK.y + .045, DESK.z - .05, flat(col), [0, .2, 0]);
  box(g, .1, 2.0, 1.6, X - 3.9, 1.0, -.6, flat('#fbf6e8')); for (let r = 0; r < 3; r++) for (let i = 0; i < 4; i++) box(g, .4, .3, .34, X - 3.72, .3 + r * .62, -1.2 + i * .4, flat(['#e8483a', '#3a8ac8', '#3aa85a', '#e8a020'][(i + r) % 4]));
  rig(scene, 'class', X, { hemi: ['#fffaf0', '#a89070', 1.8], key: ['#fff6e4', 19], rim: '#ffe0b0', fillK: 9 });
  dyn.puff = new Smoke(scene, { color: '#ffffff', maxPoints: 300, H: C.H });
  sets.class = { g }; shadows(g);
}

// ---------------------------------------------------------------- LAB (x = 200): a lecture hall in China, the experiment
function buildLab(scene) {
  const X = LX, g = new THREE.Group(); scene.add(g);
  box(g, 14, .1, 10, X, -.05, 1, painted(woodTex({ base: '#c89060', rep: [8, 6] })));
  const WZ = -2.6; box(g, 14, 4.2, .12, X, 2.1, WZ - .06, painted(damaskTex('#c8b8f0', [6, 2])));
  for (const s of [-1, 1]) box(g, .12, 4.2, 10, X + s * 4.2, 2.1, 1, painted(damaskTex('#c0b0ea', [5, 2])));
  box(g, 14, .2, 10, X, 4.2, 1, flat('#fbf6e8'));
  // the big screen
  box(g, 3.1, 1.8, .08, X, 2.55, WZ + .03, flat('#2a2a34')); dyn.screen = glowPlane(g, 2.95, 1.66, X, 2.55, WZ + .09, dyn.scr0, 1.15);
  plane(g, 2.4, .26, X, 3.7, WZ + .03, painted(textTex([['ZHEJIANG UNIVERSITY', 60, 70, '#fbf6e8', '800 X Poppins, sans-serif']], 1024, 140, '#7a2a3a', '#000', { border: '#f0c860' })));
  // rows of white benches (game tables), stools; lamps; a tall plant; a whiteboard with a chart
  for (const [dx, dz] of [[-1.6, -1.3], [0, -1.3], [1.6, -1.3], [-1.6, .1], [0, .1], [1.6, .1]]) {
    box(g, 1.0, .05, .55, X + dx, .74, dz, flat('#f8f8fc')); for (const s of [-.42, .42]) box(g, .05, .72, .5, X + dx + s, .37, dz, flat('#8a8aa0'));
    box(g, .2, .12, .14, X + dx, .82, dz, flat('#3a3a4a')); lamp(g, new THREE.BoxGeometry(.04, .04, .02), X + dx + .05, .84, dz + .07, HDR(.4, 2.4, .6));
  }
  box(g, 1.2, .9, .04, X - 3.0, 2.1, WZ + .03, flat('#fbf6e8'));
  for (let i = 0; i < 5; i++) box(g, .14, .15 + i * .12, .02, X - 3.4 + i * .2, 1.75 + (.15 + i * .12) / 2, WZ + .06, flat(['#e8483a', '#e8a020', '#3aa85a', '#3a8ac8', '#8a5ae8'][i]));
  cyl(g, .22, .17, .42, X + 3.4, .21, -2.0, flat('#e8483a'), [0, 0, 0], 20); for (let i = 0; i < 11; i++) { const a = i / 11 * 6.283; const m = ball(g, .34, X + 3.4 + Math.cos(a) * .2, .95 + (i % 3) * .14, -2 + Math.sin(a) * .2, flat('#2e7a3a'), [.14, .7, .04]); m.rotation.set(Math.sin(a) * .9, a, Math.cos(a) * .9); }
  rig(scene, 'lab', X, { hemi: ['#f8f8ff', '#9a8ab0', 2.0], key: ['#ffffff', 20], fill: '#dce0ff', rim: '#ffe0b0', fillK: 10 });
  sets.lab = { g }; shadows(g);
}

// ---------------------------------------------------------------- CAST
const MAN = { bodyW: 186, limb: 15, collar: true };
const WOMAN = { bodyW: 186, limb: 15, collar: true, body: 'robe' };
export const LOOK = {
  // Mr Hashiyama, the boss: a navy double-breasted suit, a gold tie, silver hair, round glasses
  boss: { ...MAN, cloth: '#24305a', lapels: '#1a2448', tie: '#e8b030', hairStyle: 'crop', hairColor: '#b8b8c0', glasses: true, height: 1.86, bodyW: 206, pants: '#24305a', headW: 296 },
  // Christie's: charcoal suit, a RED tie and red pocket flower (Christie's red in every shot)
  chris: { ...MAN, cloth: '#3a3a44', lapels: true, tie: '#d0202c', flower: '#d0202c', hairStyle: 'crop', hairColor: '#1a1414', height: 1.82, pants: '#3a3a44' },
  // Sotheby's: a woman in a royal-blue dress, a dark bun, pearl-white scarf (Sotheby's blue)
  sothe: { ...WOMAN, cloth: '#2a4ab0', hairStyle: 'bun', hairColor: '#2a1a14', scarf: '#f4f0e6', glasses: true, height: 1.8 },
  // the twins, eleven: same green school pinafore; Flora long blonde hair + red bow, Alice a bun + blue bow
  twinA: { ...WOMAN, cloth: '#2e8a5a', bow: '#e8384a', hairStyle: 'long', hairColor: '#e8b860', height: 1.36, bodyW: 160, headW: 270 },
  twinB: { ...WOMAN, cloth: '#2e8a5a', bow: '#2a7ae8', hairStyle: 'bun', hairColor: '#e8b860', height: 1.36, bodyW: 160, headW: 270 },
  // scientists: white lab coats; he has a teal tie, she a red scarf
  sci1: { ...MAN, cloth: '#f8f8fc', lapels: '#e0e0ea', tie: '#1a9a9a', hairStyle: 'crop', hairColor: '#1a1414', glasses: true, height: 1.84, pants: '#3a3a4a', pocket: true },
  sci2: { ...WOMAN, cloth: '#f8f8fc', scarf: '#e8384a', hairStyle: 'bun', hairColor: '#1a1414', height: 1.76 },
  // students: each a different colour
  s1: { ...MAN, cloth: '#f0a020', hairStyle: 'crop', hairColor: '#1a1414', height: 1.76, pants: '#3a5a9a' },
  s2: { ...WOMAN, cloth: '#e8508a', hairStyle: 'long', hairColor: '#1a1414', height: 1.7 },
  s3: { ...MAN, cloth: '#3aa8e8', hairStyle: 'spiky', hairColor: '#1a1414', height: 1.8, pants: '#2e2e3a', glasses: true },
  s4: { ...WOMAN, cloth: '#8a5ae8', hairStyle: 'bun', hairColor: '#2a1a14', height: 1.68 },
  s5: { ...MAN, cloth: '#3aa85a', hairStyle: 'crop', hairColor: '#2a1a14', height: 1.78, pants: '#4a4038' },
  s6: { ...WOMAN, cloth: '#f06a4a', hairStyle: 'long', hairColor: '#3a2014', height: 1.72 },
  // "you" at the end: an orange hoodie and a blue cap; your friend in a purple dress
  you: { ...MAN, cloth: '#f07a20', hairStyle: 'crop', hairColor: '#3a2014', hat: 'cap', hatColor: '#2a6ac8', height: 1.5, bodyW: 170, pants: '#2a3a6a', headW: 280 },
  pal: { ...WOMAN, cloth: '#9a4ad8', hairStyle: 'long', hairColor: '#1a1414', height: 1.46, bodyW: 166, headW: 276 },
};

// ---------------------------------------------------------------- TIMES + CAMERA
let T;
function times() {
  T = {
    see: W('see') - .3, cez: W('Cézanne') - .1, both: W("Christie's") - .15, pick: W("couldn't") - .1, play: W('So') - .05,
    write: W('Write') - .1, winner: W('Winner') - .05, shrug: W("Sotheby's", 2) - .1, asked: W("Christie's", 2) - .1, twins: W('eleven-year-old') - .1,
    advice: W('Their') - .1, obvious: W('Rock', 2) - .05, scis: W('Scissors', 2) - .05, cw: W("Christie's", 3) - .1, sw: W("Sotheby's", 3) - .1,
    paperB: W('paper', 4) - .05, won: W("Christie's", 4) - .05, lucky: W('Lucky?') - .1, random: W('random') - .3,
    sci: W('Scientists') - .1, hidden: W('And', 3) - .1, winners: W('Winners') - .1, losers: W('Losers') - .1, beatThem: W('beat') - .1,
    secret: W('So', 2) - .1, lose: W('If') - .05, win: W('If', 2) - .05, you: W('You', 4) - .1, follow: W('Follow') - .1,
  };
}
function cameraPath() {
  const c = (t, pos, look, fov = 52, o = {}) => ({ t, move: 'cut', pos, look, fov, creep: .35, ...o });
  const g = (t, pos, look, fov = 52, dur = 1.2, o = {}) => ({ t, dur, move: 'glide', pos, look, fov, creep: .2, ...o });
  const keys = [
    // HOOK: the face-off over the table, low and wide, then tight on the two fists
    { t: 0, move: 'cut', pos: [BX + .1, .95, 1.9], look: [BX, 1.25, -.6], fov: 54, creep: .9, roll: .04 },
    c(W('painting') - .1, [EASEL.x + .55, 1.4, -.35], [EASEL.x, 1.4, EASEL.z], 40, { creep: .7 }),
    // the boss, his Cezanne; the two houses
    c(T.see, [BX + .3, 1.55, .9], [BX, 1.5, -1.8], 44, { roll: .04 }),
    c(T.cez, [EASEL.x + .45, 1.42, -.6], [EASEL.x, 1.4, EASEL.z], 36, { creep: .7 }),
    c(T.both, [BX, 1.45, 3.2], [BX, 1.15, -1.2], 62),
    c(T.pick, [BX + .1, 1.6, .2], [BX, 1.55, -1.8], 40, { creep: .5 }),
    c(T.play, [BX - .5, .6, 1.2], [BX, 1.55, -1.6], 60, { roll: -.06 }),
    c(T.write, [BX - .7, 1.55, .3], [BX - .95, 1.05, -1.0], 40, { creep: .5 }),
    c(T.winner, [BX - 1.0, 1.3, 1.3], [EASEL.x, 1.35, EASEL.z], 50, { roll: .05 }),
    // Sotheby's shrugs; Christie's asks the experts
    c(T.shrug, [BX + 1.3, 1.5, .6], [BX + 1.0, 1.45, -1.5], 42, { creep: .5 }),
    c(T.asked, [BX - 1.4, 1.5, .5], [BX - 1.0, 1.45, -1.5], 42, { roll: -.04 }),
    // the classroom: twins playing; their advice straight to camera
    c(T.twins, [KX + .3, 1.1, 2.2], [KX, 1.0, -1.0], 52, { roll: .05 }),
    c(T.advice, [KX, .95, .8], [KX, .98, -1.3], 44, { creep: .6 }),
    c(T.scis, [KX + .55, .9, .2], [KX + .4, 1.0, -1.3], 38, { creep: .6 }),
    // the slips: SCISSORS... PAPER; Christie's won
    c(T.cw, [BX - .95, 1.4, -.25], [BX - .95, .8, -.85], 42, { creep: .5 }),
    c(T.sw, [BX + .95, 1.4, -.25], [BX + .95, .8, -.85], 42, { creep: .5 }),
    c(T.won, [BX - .2, .55, 1.7], [BX - .4, 1.4, -1.4], 62, { roll: -.06 }),
    // lucky? the boss raises an eyebrow; the experiment in China
    c(T.lucky, [BX + .05, 1.6, .2], [BX, 1.55, -1.8], 40, { creep: .6 }),
    c(T.random, [KX - .2, 2.0, .6], [KX - .2, 2.0, -2.4], 46, { creep: .6 }),
    c(T.sci, [LX, 1.6, 3.4], [LX, 1.4, -1.6], 56, { roll: .04 }),
    c(W('three') - .05, [LX - 1.6, 1.45, -.1], [LX - 1.6, 1.2, -1.7], 56, { creep: .5 }),
    c(T.hidden, [LX, 2.3, 1.2], [LX, 2.5, -2.6], 50, { creep: .7 }),
    // the rule cards are flat (skip3d) from T.winners to T.you; then YOU win
    c(T.you, [KX + .2, .95, 1.6], [KX, .95, -1.0], 48, { roll: .05 }),
    c(W('you', 5) - .1, [KX - .3, .9, .5], [KX - .35, 1.0, -1.0], 40, { creep: .6 }),
    c(T.follow, [KX, 1.2, 2.6], [KX, 1.0, -1.0], 54),
  ];
  CUTS = keys.filter(k => k.move === 'cut' && k.t > .1).map(k => ({ t: k.t, frames: 5, zoom: .06 }));
  CUTS.push({ t: T.winners, frames: 6 }, { t: T.secret, frames: 6 });
  const cp = new CamPath(keys, { fps: FPS, creep: .35, drift: .14 });
  cp.kick(W('scissors...') , .25); cp.kick(T.play + .3, .3); cp.kick(T.won + .1, .4); cp.kick(T.hidden + .4, .25);
  return cp;
}

// ---------------------------------------------------------------- SETUP
export async function setup(ctx) {
  C = ctx; W = wordTimes(ctx.words); times();
  DUR = Math.ceil((ctx.words[ctx.words.length - 1].end + 1.2) * FPS) / FPS;
  const { scene } = ctx;
  scene.background = new THREE.Color('#2a3048');
  const load = src => new Promise(ok => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ok(null); i.src = BASE + 'img/' + src; });
  const cz = await load('cezanne.jpg');
  img.cez = cz ? photoTex(cz) : cezanneTex(); img.cez2 = cz ? photoTex(cz, [0, 0, Math.round(cz.width * .55), Math.round(cz.height * .7)]) : cezanneTex();
  dyn.gold = flat('#e2b24a'); dyn.goldDark = flat('#a8741e'); dyn.goldSight = flat('#5a3a12');
  dyn.chalkWheel = chalkTex('wheel'); dyn.chalkTally = chalkTex('tally'); dyn.scr0 = screenTex(0); dyn.scr1 = screenTex(1);
  buildBoard(scene); buildClass(scene); buildLab(scene);
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, scene);
  dyn.cam = cameraPath();
  toonify(scene);
}

// ---------------------------------------------------------------- the rule cards (flat)
function icon(g, x, y, r, kind, col, k = 1) {      // a coloured disc with a big white hand sign, popping in with k
  if (k <= 0) return; const s = r * (k < 1 ? .6 + .4 * Math.sin(k * Math.PI / 2) * 1.08 : 1);
  g.save(); g.globalAlpha = Math.min(1, k * 1.5);
  g.fillStyle = 'rgba(0,0,0,.18)'; g.beginPath(); g.arc(x + s * .06, y + s * .08, s, 0, 6.29); g.fill();
  g.fillStyle = col; g.beginPath(); g.arc(x, y, s, 0, 6.29); g.fill(); g.lineWidth = s * .08; g.strokeStyle = '#2a1a2c'; g.stroke();
  g.save(); g.translate(x, y - s * .08); g.scale(s / 66, s / 66); rpsHand(g, 0, 10, 1, kind); g.restore();
  g.font = `800 ${s * .3}px Poppins, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#2a1a2c'; g.fillText(kind.toUpperCase(), x, y + s * .66);
  g.restore();
}
const ICOL = { rock: '#ff8a5a', paper: '#5ac8ff', scissors: '#ffd44a' };
function label(g, s, x, y, size, col = '#2a1a2c', k = 1) { if (k <= 0) return; g.save(); g.globalAlpha = Math.min(1, k * 2); g.font = `800 ${size}px Poppins, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.lineWidth = size * .16; g.strokeStyle = '#ffffff'; g.strokeText(s, x, y); g.fillStyle = col; g.fillText(s, x, y); g.restore(); }
function arrow(g, x0, y0, x1, y1, k, col = '#2a1a2c', w = 12) { if (k <= 0) return; const x = lerp(x0, x1, Math.min(1, k)), y = lerp(y0, y1, Math.min(1, k)); g.save(); g.strokeStyle = col; g.fillStyle = col; g.lineWidth = w; g.lineCap = 'round';
  g.beginPath(); g.moveTo(x0, y0); g.lineTo(x, y); g.stroke(); if (k >= 1) { const a = Math.atan2(y1 - y0, x1 - x0); g.beginPath(); g.moveTo(x1 + Math.cos(a) * 10, y1 + Math.sin(a) * 10); g.lineTo(x1 - 34 * Math.cos(a - .55), y1 - 34 * Math.sin(a - .55)); g.lineTo(x1 - 34 * Math.cos(a + .55), y1 - 34 * Math.sin(a + .55)); g.fill(); } g.restore(); }
export function card(g, t, ctx) {
  const Wd = ctx.W, Hd = ctx.H, s = Wd / 1080, pop = t0 => S(lin(t, t0, t0 + .35));
  const second = t >= T.secret;
  // background: warm yellow with a soft sunburst that turns slowly
  g.fillStyle = second ? '#ffe27a' : '#9fe0c8'; g.fillRect(0, 0, Wd, Hd);
  g.save(); g.translate(Wd / 2, Hd * .36); g.rotate(t * .08); g.fillStyle = second ? 'rgba(255,255,255,.28)' : 'rgba(255,255,255,.22)';
  for (let i = 0; i < 16; i++) { g.rotate(Math.PI / 8); g.beginPath(); g.moveTo(0, 0); g.lineTo(-90 * s, -1600 * s); g.lineTo(90 * s, -1600 * s); g.fill(); } g.restore();
  const R = 105 * s, xL = Wd * .27, xR = Wd * .73;
  if (!second) {
    // WINNERS REPEAT: scissors (won) -> scissors again.  LOSERS SWITCH: paper (lost to scissors) -> scissors (what beat them)
    const y1 = Hd * .22, y2 = Hd * .5;
    label(g, 'WINNERS', Wd / 2, y1 - R - 70 * s, 76 * s, '#1a7a4a', pop(T.winners));
    icon(g, xL, y1, R, 'scissors', ICOL.scissors, pop(T.winners + .15)); arrow(g, xL + R + 20 * s, y1, xR - R - 20 * s, y1, lin(t, W('repeat') , W('repeat') + .3));
    icon(g, xR, y1, R, 'scissors', ICOL.scissors, pop(W('repeat') + .2)); label(g, 'REPEAT', Wd / 2, y1 + R + 50 * s, 60 * s, '#2a1a2c', pop(W('repeat')));
    label(g, 'LOSERS', Wd / 2, y2 - R - 70 * s, 76 * s, '#c8283a', pop(T.losers));
    icon(g, xL, y2, R, 'paper', ICOL.paper, pop(T.losers + .15)); arrow(g, xL + R + 20 * s, y2, xR - R - 20 * s, y2, lin(t, W('switch...'), W('switch...') + .4));
    icon(g, xR, y2, R, 'scissors', ICOL.scissors, pop(T.beatThem)); label(g, 'WHAT BEAT THEM', Wd / 2, y2 + R + 50 * s, 54 * s, '#2a1a2c', pop(T.beatThem + .1));
  } else {
    label(g, 'THE SECRET RULE', Wd / 2, Hd * .08, 84 * s, '#c8283a', pop(T.secret));
    const y1 = Hd * .25, y2 = Hd * .56;
    // you LOSE: their rock beat your scissors -> they repeat rock -> you play paper
    label(g, 'YOU LOSE?', Wd / 2, y1 - R - 50 * s, 64 * s, '#2a1a2c', pop(T.lose));
    icon(g, xL, y1, R, 'rock', ICOL.rock, pop(T.lose + .2)); label(g, 'THEM', xL, y1 + R + 42 * s, 44 * s, '#2a1a2c', pop(T.lose + .2));
    arrow(g, xL + R + 20 * s, y1, xR - R - 20 * s, y1, lin(t, W('beats', 2) , W('beats', 2) + .3), '#c8283a');
    icon(g, xR, y1, R, 'paper', ICOL.paper, pop(W('beats', 2) + .2)); label(g, 'YOU', xR, y1 + R + 42 * s, 44 * s, '#c8283a', pop(W('beats', 2) + .2));
    // you WIN: your scissors won -> they switch to scissors -> you play rock
    label(g, 'YOU WIN?', Wd / 2, y2 - R - 50 * s, 64 * s, '#2a1a2c', pop(T.win));
    icon(g, xL, y2, R, 'scissors', ICOL.scissors, pop(T.win + .2)); label(g, 'YOU', xL, y2 + R + 42 * s, 44 * s, '#2a1a2c', pop(T.win + .2));
    arrow(g, xL + R + 20 * s, y2, xR - R - 20 * s, y2, lin(t, W('beats', 3), W('beats', 3) + .3), '#1a7a4a');
    icon(g, xR, y2, R, 'rock', ICOL.rock, pop(W('beats', 3) + .2)); label(g, 'YOU', xR, y2 + R + 42 * s, 44 * s, '#1a7a4a', pop(W('beats', 3) + .2));
  }
}

// ---------------------------------------------------------------- PER FRAME
const SHADE = { board: '#e2e8f0', class: '#f0e8d8', lab: '#e4e0f4' };
const SETX = { board: BX, class: KX, lab: LX };
export function frame(t, ctx) {
  const { cam } = ctx;
  if (t >= T.winners && t < T.you) return { skip3d: true, bg: '#9fe0c8' };
  const cp = dyn.cam.apply(cam, t);
  const where = setFor(cam.position.x);
  const look = { ...REF_LOOK, inkWidth: 1.45 };
  reset();
  const focus = scene(where, t, cam, look);
  dyn.sparkle.update(t); dyn.puff.update(t);
  if (focus) Object.assign(look, { focus: cam.position.distanceTo(focus), coc: 3.0, range: 2.2 });
  const kicked = [W('scissors...'), T.play + .3, T.won + .1, T.hidden + .4].some(k => t >= k - .05 && t < k + .4);
  look.blur = cp.moving > .15 && !kicked ? 16 : 0;
  return look;
}
function setFor(px) { let where = 'board', best = 1e9; for (const [k, x] of Object.entries(SETX)) { const d = Math.abs(px - x); if (d < best) { best = d; where = k; } } return where; }
function reset() { for (const c of Object.values(cast)) { c.hide(); c.mesh.rotation.z = 0; } for (const s of [dyn.sparkle, dyn.puff]) s.wisps.length = 0; }

function scene(where, t, cam, look) {
  C.scene.fog = new THREE.Fog('#2a2a34', 30, 80);
  for (const k of Object.keys(sets)) sets[k].g.visible = k === where;
  for (const [k, L] of Object.entries(dyn.rigs)) L.visible = k === where;
  const shadeC = SHADE[where], keyPos = dyn.keys[where].position;
  const bl = (seed, ...sw) => blinkAt(t, seed, sw, FPS);
  const put = (name, x, z, p, { y = 0, scale = 1, pitch = 0 } = {}) => { const c = cast[name]; c.show(); c.place(x, y, z, cam, [1, 1, 1], scale, pitch); c.draw({ shade: shadeC, lit: -1, rim: RIM, ...p }); c.castFrom(keyPos); return c; };
  const idle = (ph = 0) => ({ bob: Math.abs(Math.sin(t * 2.2 + ph)) * 3 });
  const jumpAt = t0 => { const u = (t - t0) / .4; return u > 0 && u < 1 ? { bob: -Math.sin(Math.PI * u) * 46 } : {}; };
  // the "rock, paper, scissors... shoot" pump: three beats, then the sign is out
  const pump = (t0, beat, kind, side = 1) => { const u = (t - t0) / beat; if (u < 0) return { armR: [70, 30] };
    if (u < 3) { const f = Math.abs(Math.sin(u * Math.PI)); return { armR: [80 + f * 50, 30 - f * 20], propR: 'rock', bob: f * 4 }; }
    return { armR: [95, 10], propR: kind }; };
  const pumpC = (t0, beat, kinds, off = 0) => { const n = Math.max(0, Math.floor((t - t0) / (beat * 4))); return pump(t0 + n * beat * 4, beat, kinds[(n + off) % 3]); };
  const poof = (p, t0, size = .3) => { const u = t - t0; if (u < 0 || u > .9) return; dyn.puff.wisps.push({ n: 18, size, alpha: .6 * (1 - u / .9), speed: 0, seed: 4, path: (uu, tt, i) => { const a = i * 2.4, r = .15 + u * .9; return [p.x + Math.cos(a) * r, p.y + Math.sin(a) * r * .7, p.z + .2]; } }); };
  const sparkle = (p, t0, d = 1.6, rad = .5) => { const u = t - t0; if (u < 0 || u > d) return; dyn.sparkle.wisps.push({ n: 24, size: .03, alpha: .9 * (1 - u / d), speed: .5, seed: 5, path: (uu, tt, i) => { const a = i * 2.4 + tt * 1.5; return [p.x + Math.cos(a) * (rad + u * .3), p.y + Math.sin(a) * (rad + u * .3), p.z + .1]; } }); };
  let focus = null;

  // ================= BOARD =================
  if (where === 'board') {
    const cx = TBL.x - .8, sx = TBL.x + .8, zb = TBL.z - .55;
    const won = t >= T.won, hook = t < T.see, slips = t >= T.write && t < T.shrug || (t >= T.cw && t < T.won);
    // the boss at the head of the table
    let bossP = { expr: 'neutral', look: 0, blink: bl(1), ...idle() };
    if (hook) bossP = { expr: t > W('millions.') - .2 ? 'surprised' : 'focused', look: t > 2.0 ? (Math.sin(t * 6) > 0 ? .5 : -.5) : 0, gazeX: 0, blink: bl(1) };
    else if (t < T.cez) bossP = { expr: 'proud', look: -.5, gazeX: -.6, blink: bl(1), ...idle(), armR: [100, 20] };
    else if (t < T.pick) bossP = { expr: 'smile', look: -.3, blink: bl(1), ...idle() };
    else if (t < T.play) { const L = Math.sin((t - T.pick) * 5) > 0; bossP = { expr: 'worried', look: L ? -.6 : .6, gazeX: L ? -.7 : .7, blink: bl(1), sweat: .8, armL: [60, 90], armR: [60, 90] }; }
    else if (t < T.write) bossP = { expr: 'grin', look: 0, blink: bl(1), ...jumpAt(T.play), armR: [172, -40], propR: 'rock', armL: [20, 10] };
    else if (t < T.shrug) bossP = { expr: 'smug', look: -.5, gazeX: -.6, blink: bl(1), armR: t >= T.winner ? [100, 0] : [20, 10] };
    else if (t < T.won) bossP = { expr: 'focused', look: t >= T.sw ? .5 : -.5, gazeX: t >= T.sw ? .6 : -.6, blink: bl(1) };
    else if (t < T.lucky) bossP = { expr: 'surprised', look: -.4, blink: bl(1), ...jumpAt(T.won + .1) };
    else bossP = { expr: 'smug', look: .2, lid: .25, blink: bl(1), brow: .7, armL: [60, 90] };
    put('boss', TBL.x, zb - .25, bossP);
    // Christie's (left) and Sotheby's (right)
    let cP = { expr: 'focused', look: .5, gazeX: .6, blink: bl(2), ...idle(1) }, sP = { expr: 'focused', look: -.5, gazeX: -.6, blink: bl(3), ...idle(2) };
    if (hook) { const t0 = W('rock,') - .1, beat = (W('scissors...') - W('rock,')) / 2;
      cP = { expr: 'angry', look: .6, gazeX: .7, blink: bl(2), lean: 6, ...pump(t0, beat, 'rock') }; sP = { expr: 'angry', look: -.6, gazeX: -.7, blink: bl(3), lean: -6, ...pump(t0, beat, 'rock') };
      if (t >= W('scissors...') + .15) { cP.armR = sP.armR = [95, 10]; cP.bob = sP.bob = 0; cP.expr = 'surprised'; sP.expr = 'surprised'; }
    } else if (t >= T.both && t < T.pick) { cP = { expr: 'smile', look: -.3, gazeX: -.2, blink: bl(2), armR: [100 + Math.sin(t * 8) * 10, 20], mouth: Math.abs(Math.sin(t * 9)) * .7 }; sP = { expr: 'smile', look: -.3, gazeX: -.2, blink: bl(3), armL: [100 + Math.sin(t * 8 + 1) * 10, 20], mouth: Math.abs(Math.sin(t * 9 + 1)) * .7 }; }
    else if (t >= T.play && t < T.write) { cP = { expr: 'surprised', look: .4, blink: bl(2), ...jumpAt(T.play + .2) }; sP = { expr: 'surprised', look: -.4, blink: bl(3), ...jumpAt(T.play + .25) }; }
    else if (slips) { cP = { expr: 'focused', look: -.2, blink: bl(2), armR: [60, 40], propR: 'pen' }; sP = { expr: 'neutral', look: .2, blink: bl(3), armL: [60, 40], propL: 'pen' }; }
    else if (t >= T.shrug && t < T.asked) sP = { expr: 'smug', look: -.2, lid: .3, blink: bl(3), armL: [125, 70], armR: [125, 70], bob: Math.abs(Math.sin((t - T.shrug) * 5)) * 6 };
    else if (t >= T.asked && t < T.twins) cP = { expr: 'smile', look: -.4, blink: bl(2), armR: [150, -30], propR: 'phone', screen: '#bfe8c8' };
    if (won) { cP = { expr: 'laugh', look: .2, blink: bl(2), ...jumpAt(T.won), armL: [160, -20], armR: [160, -20] }; sP = { expr: 'surprised', look: -.4, gazeX: -.5, blink: bl(3, T.won + .2), sweat: .9, armL: [40, 60], armR: [40, 60] }; }
    const mir = p => p.propR || p.armR ? { ...p, armL: p.armR, propL: p.propR, armR: [12, 8], propR: undefined } : p;
    if (hook) { put('chris', TBL.x - .58, -.25, cP); put('sothe', TBL.x + .58, -.25, mir(sP)); }
    else { put('chris', cx - .35, zb + .1, cP); put('sothe', sx + .35, zb + .1, sP); }
    // the slips on the table
    if (t >= T.cw && t < T.won) { const showC = t >= T.cw + .3, showS = t >= T.paperB;
      if (!dyn.slipC) { dyn.slipC = plane(sets.board.g, .34, .22, 0, 0, 0, new THREE.MeshLambertMaterial({ map: textTex([['SCISSORS', 72, 110, '#b8202c', '800 X Poppins, sans-serif']], 512, 220, '#fbf6e8', '#000') })); dyn.slipC.rotation.x = -Math.PI / 2;
        dyn.slipS = plane(sets.board.g, .34, .22, 0, 0, 0, new THREE.MeshLambertMaterial({ map: textTex([['PAPER', 80, 110, '#1e3a8a', '800 X Poppins, sans-serif']], 512, 220, '#fbf6e8', '#000') })); dyn.slipS.rotation.x = -Math.PI / 2; }
      dyn.slipC.visible = showC; dyn.slipC.position.set(cx, TBL.y + .02, TBL.z - .05); dyn.slipS.visible = showS; dyn.slipS.position.set(sx, TBL.y + .02, TBL.z - .05);
    } else if (dyn.slipC) dyn.slipC.visible = dyn.slipS.visible = false;
    if (won) { sparkle(V(cx - .35, 1.5, zb + .2), T.won, 1.6, .45); poof(V(sx + .35, 1.4, zb + .1), T.won + .15, .3); }
    if (t >= T.winner && t < T.shrug) sparkle(V(EASEL.x, 1.4, EASEL.z + .1), T.winner, 1.4, .5);
    if (t >= T.play && t < T.write) poof(V(TBL.x + .3, 2.3, zb - .2), T.play + .05, .25);
    focus = t < W('painting') - .1 ? V(TBL.x, 1.3, -.25) : t >= T.cez && t < T.both ? V(EASEL.x, 1.4, EASEL.z) : V(TBL.x, 1.3, zb);
  }

  // ================= CLASS =================
  if (where === 'class') {
    const end = t >= T.you, wall = t >= T.random && t < T.sci;
    dyn.chalk.material.map = wall ? dyn.chalkWheel : dyn.chalkWheel; dyn.chalk.material.needsUpdate = true;
    if (!end && !wall) {
      // the twins at the desk; at "Their advice" they turn to camera
      const adv = t >= T.advice, t0 = T.twins + .3, beat = .22;
      const kA = adv ? (t >= T.obvious && t < T.scis ? 'rock' : 'scissors') : null;
      const A = adv ? { expr: t >= T.obvious && t < T.scis ? 'smug' : 'grin', look: .1, blink: bl(4), armR: t >= T.obvious ? [120, 10] : [20, 10], propR: t >= T.obvious ? kA : undefined, tilt: t >= T.obvious && t < T.scis ? Math.sin((t - T.obvious) * 9) * 8 : 0 }
        : { expr: 'focused', look: .6, gazeX: .7, blink: bl(4), ...pumpC(t0, beat, ['rock', 'paper', 'scissors']) };
      const B = adv ? { expr: t >= T.scis ? 'laugh' : 'smile', look: -.1, blink: bl(5), ...jumpAt(T.scis + .1), armL: t >= T.scis ? [100, 15] : [20, 10], propL: t >= T.scis ? 'scissors' : undefined }
        : { expr: 'grin', look: -.6, gazeX: -.7, blink: bl(5), ...pumpC(t0, beat, ['paper', 'scissors', 'rock']) };
      put('twinA', DESK.x - .45, DESK.z - .45, A); put('twinB', DESK.x + .45, DESK.z - .45, B);
      if (t >= T.scis) sparkle(V(DESK.x + .45, 1.3, DESK.z - .3), T.scis + .1, 1.4, .35);
      focus = adv ? V(DESK.x, 1.0, DESK.z - .4) : V(DESK.x, .9, DESK.z);
    } else if (end) {
      // YOU (orange hoodie) beat your friend: rock vs her scissors
      const shot = W('of', 5) - .1;
      const yP = t < shot ? { expr: 'focused', look: .6, gazeX: .7, blink: bl(6), armR: [70, 30] } : { expr: 'laugh', look: .1, blink: bl(6), ...jumpAt(shot + .3), armR: [110, 10], propR: 'rock', armL: [150, -10] };
      const pP = t < shot ? { expr: 'smile', look: -.6, gazeX: -.7, blink: bl(7), armL: [70, 30] } : { expr: 'surprised', look: -.5, gazeX: -.6, blink: bl(7, shot + .4), armL: [95, 10], propL: 'scissors', sweat: .8 };
      put('you', DESK.x - .4, DESK.z - .4, yP); put('pal', DESK.x + .45, DESK.z - .4, pP);
      if (t >= shot) { sparkle(V(DESK.x - .4, 1.2, DESK.z - .2), shot + .3, 1.8, .4); poof(V(DESK.x + .45, 1.1, DESK.z - .2), shot + .35, .25); }
      if (t >= T.follow) { put('twinA', DESK.x - 1.3, DESK.z - .7, { expr: 'smile', look: .3, blink: bl(8), armR: [140, 0] }, { scale: .97 }); put('twinB', DESK.x + 1.3, DESK.z - .7, { expr: 'smile', look: -.3, blink: bl(9), armL: [140, 0] }, { scale: .97 }); }
      focus = V(DESK.x, .95, DESK.z - .4);
    } else focus = V(KX - .2, 2.0, -2.4);
  }

  // ================= LAB =================
  if (where === 'lab') {
    const pat = t >= T.hidden + .3;
    dyn.screen.material.map = pat ? dyn.scr1 : dyn.scr0; dyn.screen.material.needsUpdate = true;
    const pairs = [['s1', 's2', -1.6, -1.3], ['s3', 's4', 0, -1.3], ['s5', 's6', 1.6, -1.3]];
    pairs.forEach(([a, b, dx, dz], i) => { const t0 = T.sci + i * .07, beat = .2, n = Math.floor((t - t0) / (beat * 4));
      const kinds = ['rock', 'paper', 'scissors'];
      put(a, LX + dx - .35, dz - .35, { expr: pat ? 'surprised' : 'focused', look: .6, gazeX: .7, blink: bl(10 + i), ...(pat ? { ...jumpAt(T.hidden + .4 + i * .05), armR: [95, 10], propR: kinds[(n + i) % 3] } : pumpC(t0, beat, kinds, i)) }, { scale: .95 });
      put(b, LX + dx + .35, dz - .35, { expr: pat ? 'surprised' : 'grin', look: -.6, gazeX: -.7, blink: bl(20 + i), ...(pat ? { ...jumpAt(T.hidden + .45 + i * .05), armR: [95, 10], propR: kinds[(n + i + 1) % 3] } : pumpC(t0, beat, kinds, i + 1)) }, { scale: .95 }); });
    put('sci1', LX - 2.7, -.4, { expr: pat ? 'surprised' : 'focused', look: .5, gazeX: .5, blink: bl(30), ...jumpAt(T.hidden + .35), armR: [70, 40], propR: 'pen', armL: [80, 50] });
    put('sci2', LX + 2.7, -.4, { expr: pat ? 'laugh' : 'focused', look: -.5, gazeX: -.5, blink: bl(31), ...jumpAt(T.hidden + .4), armL: [pat ? 160 : 70, pat ? -20 : 40], armR: [80, 50] });
    if (pat) sparkle(V(LX, 2.55, -2.4), T.hidden + .3, 1.6, 1.0);
    focus = t >= T.hidden ? V(LX, 2.4, -2.5) : V(LX - 1.6, 1.0, -1.3);
  }
  return focus;
}

export function overlay(g, t, ctx) {            // the hook: ROCK, PAPER, SCISSORS pop up on the words
  if (t > T.see) return; const Wd = ctx.W, Hd = ctx.H, s = Wd / 1080, out = 1 - lin(t, T.see - .35, T.see - .05);
  [['rock', W('rock,')], ['paper', W('paper,')], ['scissors', W('scissors...')]].forEach(([k, t0], i) => {
    const kk = S(lin(t, t0 - .05, t0 + .25)) * out; if (kk <= 0) return;
    g.save(); g.translate(Wd * (.22 + i * .28), Hd * .16 + Math.sin(t * 4 + i) * 6 * s); g.rotate((i - 1) * .12); icon(g, 0, 0, 110 * s, k, ICOL[k], kk); g.restore(); });
}
