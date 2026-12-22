// kit.js — a small Minecraft-like world kit on three.js: block chunks with face shading and baked warm light, the
// real mob models (box layout of the Java edition), particles. Everything is a pure function of time.
import * as THREE from 'three';
export { THREE };
export const TAU = Math.PI * 2;
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const prog = (t, a, b) => clamp((t - a) / (b - a));
export const lerp = (a, b, k) => a + (b - a) * k;
export const smooth = u => u * u * (3 - 2 * u);
export const easeOut = u => 1 - (1 - u) ** 3;
export const easeIn = u => u ** 3;
export const backOut = (u, s = 1.9) => 1 + (s + 1) * (u - 1) ** 3 + s * (u - 1) ** 2;
export const hash = (a, b = 0, c = 0) => { const s = Math.sin(a * 127.1 + b * 311.7 + c * 74.7) * 43758.5453; return s - Math.floor(s); };
export const noise2 = (x, y, s = 0) => { const X = Math.floor(x), Y = Math.floor(y), u = smooth(x - X), v = smooth(y - Y);
  return lerp(lerp(hash(X, Y, s), hash(X + 1, Y, s), u), lerp(hash(X, Y + 1, s), hash(X + 1, Y + 1, s), u), v); };
export const wob = (t, s) => Math.sin(t * 1.7 + s) * .6 + Math.sin(t * 2.9 + s * 2.3) * .4;

// ---------------------------------------------------------------- textures
const TX = '/assets/img/ghast/tex/';
const img = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error('image ' + src)); i.src = src; });
export const IMG = {};
export async function loadImages() {
  const n = ['basalt', 'bed', 'bookshelf', 'cat_black', 'cat_red', 'cat_siamese', 'cat_tuxedo', 'cat_white', 'concrete_gray', 'dirt', 'ghast',
    'ghast_fire', 'glass', 'glowstone', 'grass_side', 'grass_top', 'juke_side', 'juke_top', 'log', 'magma', 'netherbricks', 'netherrack',
    'obsidian', 'ocelot', 'pickaxe', 'planks', 'soulsand', 'spruce', 'steve', 'stonebricks', 'torch', 'wool_blue', 'wool_red', 'wool_white'];
  await Promise.all([...n.map(async k => { IMG[k] = await img(TX + k + '.png'); }), (async () => { IMG.lava = await img(TX + 'lava.gif'); })(),
    (async () => { IMG.ball = await img('/assets/img/ghast/Fire_Charge_JE2_BE2.png'); })(), (async () => { IMG.disc = await img('/assets/img/ghast/Music_Disc_Cat_JE1_BE1.png'); })()]);
}
export function canvas(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d', { willReadFrequently: true }); g.imageSmoothingEnabled = false; draw(g, c); return c; }
export function texOf(c, mip = true) {
  const t = new THREE.CanvasTexture(c); t.magFilter = THREE.NearestFilter; t.minFilter = mip ? THREE.NearestMipmapLinearFilter : THREE.NearestFilter;
  t.generateMipmaps = mip; t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; }
const full = (im, w = 16, h = 16) => canvas(w, h, g => g.drawImage(im, 0, 0, im.width, im.width * h / w > im.height ? im.height : im.width * h / w, 0, 0, w, h));
const tint = (im, col) => canvas(16, 16, g => { g.drawImage(im, 0, 0, 16, 16); g.globalCompositeOperation = 'multiply'; g.fillStyle = col; g.fillRect(0, 0, 16, 16); });
export const T = {};
export function makeTextures() {
  for (const k of ['basalt', 'bookshelf', 'dirt', 'glass', 'glowstone', 'grass_side', 'juke_side', 'juke_top', 'magma', 'netherbricks', 'netherrack', 'obsidian',
    'planks', 'soulsand', 'spruce', 'stonebricks', 'wool_blue', 'wool_red', 'wool_white', 'concrete_gray', 'log']) T[k] = texOf(full(IMG[k]));
  T.grass_top = texOf(tint(IMG.grass_top, '#8fd152'));
  T.lava = texOf(canvas(16, 16, g => g.drawImage(IMG.lava, 0, 0, 16, 16)));
  T.leaves = texOf(canvas(16, 16, g => { for (let y = 0; y < 16; y++) for (let x = 0; x < 16; x++) { const h = hash(x, y, 3), v = h < .2 ? 26 : 46 + h * 58; g.fillStyle = `rgb(${v * .55 | 0},${v * 1.45 | 0},${v * .32 | 0})`; g.fillRect(x, y, 1, 1); } }));
  T.portal = [0, 1, 2, 3].map(k => texOf(canvas(16, 16, g => { for (let y = 0; y < 16; y++) for (let x = 0; x < 16; x++) {
    const v = .5 + .5 * Math.sin(x * .8 + 3 * Math.sin(y * .5 + k * 1.57) + k * 1.57); g.fillStyle = `rgb(${90 + v * 110 | 0},${20 + v * 60 | 0},${190 + v * 65 | 0})`; g.fillRect(x, y, 1, 1); } })));
  for (const k of ['cat_black', 'cat_red', 'cat_siamese', 'cat_tuxedo', 'cat_white', 'ocelot', 'ghast', 'ghast_fire']) T[k] = texOf(canvas(64, 32, g => g.drawImage(IMG[k], 0, 0, 64, 32)), false);
  // our edits of the red cat's head: eyes shut (sleep), mouth wide open + eyes squeezed (complaining)
  const px = im => { const c = canvas(64, 32, g => g.drawImage(im, 0, 0, 64, 32)); return [c, c.getContext('2d')]; };
  { const [c, g] = px(IMG.cat_red), base = '#e0a035', dark = '#3a210a'; for (const x of [5, 6, 8, 9]) { g.fillStyle = base; g.fillRect(x, 6, 1, 2); g.fillStyle = dark; g.fillRect(x, 7, 1, 1); } T.cat_red_sleep = texOf(c, false); }
  T.bed = texOf(canvas(64, 64, g => g.drawImage(IMG.bed, 0, 0, 64, 64)), false);
  T.ball = texOf(canvas(16, 16, g => g.drawImage(IMG.ball, 0, 0, 16, 16)), false);
  T.torch = texOf(canvas(16, 16, g => g.drawImage(IMG.torch, 0, 0, 16, 16)), false);
  T.disc = texOf(canvas(16, 16, g => g.drawImage(IMG.disc, 0, 0, 16, 16)), false);
}

// ---------------------------------------------------------------- blocks
const FACES = [ // normal, 4 corners (CCW seen from outside), uv, shade
  { n: [0, 1, 0], c: [[0, 1, 1], [1, 1, 1], [1, 1, 0], [0, 1, 0]], s: 1.0, k: 'top' },
  { n: [0, -1, 0], c: [[0, 0, 0], [1, 0, 0], [1, 0, 1], [0, 0, 1]], s: .55, k: 'bottom' },
  { n: [0, 0, 1], c: [[0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]], s: .84, k: 'side' },
  { n: [0, 0, -1], c: [[1, 0, 0], [0, 0, 0], [0, 1, 0], [1, 1, 0]], s: .84, k: 'side' },
  { n: [1, 0, 0], c: [[1, 0, 1], [1, 0, 0], [1, 1, 0], [1, 1, 1]], s: .66, k: 'side' },
  { n: [-1, 0, 0], c: [[0, 0, 0], [0, 0, 1], [0, 1, 1], [0, 1, 0]], s: .66, k: 'side' }];
const UV = [[0, 0], [1, 0], [1, 1], [0, 1]];
const BL = { grass: { top: 'grass_top', bottom: 'dirt', side: 'grass_side' }, juke: { top: 'juke_top', bottom: 'juke_side', side: 'juke_side' } };
const GLOW = { glowstone: 1.25, lava: 1.35, magma: 1.05 }, SEE = { glass: 1 };
export class Blocks {
  constructor() { this.m = new Map(); }
  k(x, y, z) { return (x + 512) * 1048576 + (y + 512) * 1024 + (z + 512); }
  set(x, y, z, b) { b ? this.m.set(this.k(x, y, z), [x, y, z, b]) : this.m.delete(this.k(x, y, z)); }
  get(x, y, z) { const v = this.m.get(this.k(x, y, z)); return v && v[3]; }
  fill(x0, y0, z0, x1, y1, z1, b) { for (let x = x0; x <= x1; x++) for (let y = y0; y <= y1; y++) for (let z = z0; z <= z1; z++) this.set(x, y, z, b); }
  solid(x, y, z) { const b = this.get(x, y, z); return b && !SEE[b]; }
  // light(x, y, z) -> [r, g, b] multiplier baked per vertex
  build(light) {
    const G = new Map(), grp = new THREE.Group();
    for (const [x, y, z, b] of this.m.values()) for (const f of FACES) {
      const nx = x + f.n[0], ny = y + f.n[1], nz = z + f.n[2];
      if (this.solid(nx, ny, nz) || (SEE[b] && this.get(nx, ny, nz) === b)) continue;
      if (this.hide && this.hide(x, y, z, f.n)) continue;
      const tx = (BL[b] && BL[b][f.k]) || b; let g = G.get(tx); if (!g) G.set(tx, g = { p: [], u: [], c: [], i: [] });
      const o = g.p.length / 3, ao = [];
      for (let q = 0; q < 4; q++) {
        const c = f.c[q], P = [x + c[0], y + c[1], z + c[2]]; g.p.push(...P); g.u.push(...UV[q]);
        // ambient occlusion from the 3 blocks touching this corner in front of the face
        const s = [c[0] * 2 - 1, c[1] * 2 - 1, c[2] * 2 - 1], ax = [0, 1, 2].filter(a => !f.n[a]), off = (a, bb) => { const d = [f.n[0], f.n[1], f.n[2]]; if (a) d[ax[0]] += s[ax[0]]; if (bb) d[ax[1]] += s[ax[1]]; return this.solid(x + d[0], y + d[1], z + d[2]) ? 1 : 0; };
        const e1 = off(1, 0), e2 = off(0, 1), e3 = off(1, 1), a = e1 && e2 ? 3 : e1 + e2 + e3; ao.push(a);
        const L = GLOW[b] ? [GLOW[b], GLOW[b], GLOW[b]] : light(P[0] + f.n[0] * .5, P[1] + f.n[1] * .5, P[2] + f.n[2] * .5), k = GLOW[b] ? 1 : f.s * [1, .8, .64, .5][a];
        g.c.push(L[0] * k, L[1] * k, L[2] * k); }
      ao[0] + ao[2] > ao[1] + ao[3] ? g.i.push(o + 1, o + 2, o + 3, o + 1, o + 3, o) : g.i.push(o, o + 1, o + 2, o, o + 2, o + 3); }
    for (const [tx, g] of G) { const ge = new THREE.BufferGeometry(); ge.setAttribute('position', new THREE.Float32BufferAttribute(g.p, 3)); ge.setAttribute('uv', new THREE.Float32BufferAttribute(g.u, 2));
      ge.setAttribute('color', new THREE.Float32BufferAttribute(g.c, 3)); ge.setIndex(g.i);
      grp.add(new THREE.Mesh(ge, new THREE.MeshBasicMaterial({ map: T[tx], vertexColors: true, transparent: !!SEE[tx], alphaTest: SEE[tx] ? .1 : 0, side: SEE[tx] ? 2 : 0 }))); }
    return grp; } }

// ---------------------------------------------------------------- mob boxes (Minecraft uv layout, y down, 1/16 units)
export function mbox(mat, tw, th, u, v, x0, y0, z0, w, h, d, inf = 0) {
  const x1 = x0 + w + inf, y1 = y0 + h + inf, z1 = z0 + d + inf; x0 -= inf; y0 -= inf; z0 -= inf;
  const V = [[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0], [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]];
  const F = [[[5, 1, 2, 6], u + d + w, v + d, u + d + w + d, v + d + h, [1, 0, 0]], [[0, 4, 7, 3], u, v + d, u + d, v + d + h, [-1, 0, 0]],
    [[5, 4, 0, 1], u + d, v, u + d + w, v + d, [0, -1, 0]], [[2, 3, 7, 6], u + d + w, v + d, u + d + w + w, v, [0, 1, 0]],
    [[1, 0, 3, 2], u + d, v + d, u + d + w, v + d + h, [0, 0, -1]], [[4, 5, 6, 7], u + d + w + d, v + d, u + d + w + d + w, v + d + h, [0, 0, 1]]];
  const p = [], uv = [], nn = [], idx = []; const e = .02;
  for (const [ix, u1, v1, u2, v2, n] of F) { const o = p.length / 3, su = Math.sign(u2 - u1) * e, sv = Math.sign(v2 - v1) * e, Q = [[u2 - su, v1 + sv], [u1 + su, v1 + sv], [u1 + su, v2 - sv], [u2 - su, v2 - sv]];
    ix.forEach((k, q) => { p.push(...V[k]); uv.push(Q[q][0] / tw, 1 - Q[q][1] / th); nn.push(...n); });
    const a = V[ix[0]], b = V[ix[1]], c = V[ix[2]], ab = b.map((q, i) => q - a[i]), ac = c.map((q, i) => q - a[i]);
    const cr = [ab[1] * ac[2] - ab[2] * ac[1], ab[2] * ac[0] - ab[0] * ac[2], ab[0] * ac[1] - ab[1] * ac[0]], ok = cr[0] * n[0] + cr[1] * n[1] + cr[2] * n[2] > 0;
    idx.push(...(ok ? [o, o + 1, o + 2, o, o + 2, o + 3] : [o, o + 2, o + 1, o, o + 3, o + 2])); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nn, 3)); g.setIndex(idx); return new THREE.Mesh(g, mat); }
export const bone = (par, x, y, z) => { const g = new THREE.Group(); g.position.set(x, y, z); par.add(g); return g; };
export const lam = map => new THREE.MeshLambertMaterial({ map, alphaTest: .3 });
export class Mob { // root: world transform; m: model space (y down, 1/16, feet at y=24)
  constructor(scene, shadow = .5) { this.root = new THREE.Group(); this.root.rotation.order = 'YXZ'; this.m = new THREE.Group(); this.m.scale.set(-1 / 16, -1 / 16, 1 / 16); this.m.position.y = 1.5; this.root.add(this.m); scene.add(this.root); this.mats = [];
    this.sh = new THREE.Mesh(new THREE.CircleGeometry(shadow, 20), new THREE.MeshBasicMaterial({ color: 0, transparent: true, opacity: .38, depthWrite: false })); this.sh.rotation.x = -Math.PI / 2; scene.add(this.sh); }
  place({ pos = [0, 0, 0], yaw = 0, pitch = 0, roll = 0, scale = 1, sq = 0, hurt = 0, ground = null }) { this.root.visible = true; this.root.position.set(...pos); this.root.rotation.set(-pitch, yaw + Math.PI, -roll); const s = Array.isArray(scale) ? scale : [scale, scale, scale];
    this.root.scale.set(s[0] * (1 + sq * .5), s[1] * (1 - sq), s[2] * (1 + sq * .5)); for (const m of this.mats) m.emissive.setRGB(hurt * .8, 0, 0);
    this.sh.visible = ground !== null; if (ground !== null) { const h = Math.max(0, pos[1] - ground); this.sh.position.set(pos[0], ground + .02, pos[2]); this.sh.scale.setScalar(s[0] * (1 + h * .06)); this.sh.material.opacity = .4 / (1 + h * .12); } }
  hide() { this.root.visible = false; this.sh.visible = false; } }

export class Ghast extends Mob {
  constructor(scene) { super(scene, .55); this.mat = lam(T.ghast); this.mats = [this.mat]; this.body = bone(this.m, 0, 8, 0); this.body.add(mbox(this.mat, 64, 32, 0, 0, -8, -8, -8, 16, 16, 16)); this.ten = [];
    for (let i = 0; i < 9; i++) { const x = ((i % 3 - (Math.floor(i / 3) % 2) * .5 + .25) / 2 * 2 - 1) * 5, z = (Math.floor(i / 3) / 2 * 2 - 1) * 5, b = bone(this.body, x, 7, z), len = 8 + Math.floor(hash(i, 5) * 6);
      // two segments, so the tentacles bend like cloth while it flies
      b.add(mbox(this.mat, 64, 32, 0, 0, -1, 0, -1, 2, len / 2, 2)); const c = bone(b, 0, len / 2, 0); c.add(mbox(this.mat, 64, 32, 0, 0, -1, 0, -1, 2, len / 2, 2)); this.ten.push([b, c]); } }
  // pos = centre of the body, scale 4.5 = the game's size
  pose(t, o) { const { mouth = 0, wave = 1, drag = .35, scale = 4.5 } = o; super.place({ ...o, scale }); this.m.position.y = .5; this.mat.map = mouth ? T.ghast_fire : T.ghast;
    this.ten.forEach(([b, c], i) => { b.rotation.x = drag + .28 * wave * Math.sin(t * 4.2 + i); b.rotation.z = .16 * wave * Math.sin(t * 3.1 + i * 1.7); c.rotation.x = .35 * wave * Math.sin(t * 4.2 + i - .9); }); } }

export class Cat extends Mob {
  constructor(scene, tex = 'cat_red') { super(scene, .38); this.tex = tex; this.mat = lam(T[tex]); this.mats = [this.mat]; const B = (...a) => mbox(this.mat, 64, 32, ...a), m = this.all = bone(this.m, 0, 0, 0);
    this.head = bone(m, 0, 15, -9); this.head.add(B(0, 0, -2.5, -2, -3, 5, 4, 5), B(0, 10, -2, -3, 0, 1, 1, 2), B(6, 10, 1, -3, 0, 1, 1, 2)); this.jaw = bone(this.head, 0, 0, 0); this.jaw.add(B(0, 24, -1.5, 0, -4, 3, 2, 2));
    this.mouth = new THREE.Mesh(new THREE.BoxGeometry(2.6, 1, .5), new THREE.MeshBasicMaterial({ color: '#5a0d12' })); this.head.add(this.mouth);
    this.body = bone(m, 0, 12, -10); this.body.add(B(20, 0, -2, 3, -8, 4, 16, 6)); this.t1 = bone(m, 0, 15, 8); this.t1.add(B(0, 15, -.5, 0, 0, 1, 8, 1)); this.t2 = bone(this.t1, 0, 8, 0); this.t2.add(B(4, 15, -.5, 0, 0, 1, 8, 1));
    this.legs = [[-1.1, 18, 5, 8, 13, 1, 6], [1.1, 18, 5, 8, 13, 1, 6], [-1.2, 14.1, -5, 40, 0, 0, 10], [1.2, 14.1, -5, 40, 0, 0, 10]].map(([x, y, z, u, v, o, l]) => { const b = bone(m, x, y, z); b.add(B(u, v, -1, 0, o, 2, l, 2)); return b; }); }
  // pose: stand | walk | sleep | scream | sit; talk 0..1 opens the mouth
  pose(t, o) { const { pose = 'stand', talk = 0, speed = 9, headYaw = 0, headPitch = 0 } = o; super.place(o); const A = this.all, L = this.legs; A.position.set(0, 0, 0); A.rotation.set(0, 0, 0);
    this.body.rotation.set(Math.PI / 2, 0, 0); this.body.position.set(0, 12, -10); this.head.position.set(0, 15, -9); this.head.rotation.set(headPitch, headYaw, .05 * Math.sin(t * 2.3)); this.t1.position.set(0, 15, 8);
    this.t1.rotation.set(.9, 0, .25 * Math.sin(t * 3)); this.t2.rotation.set(.8 + .3 * Math.sin(t * 3.4), 0, .3 * Math.sin(t * 3 - .8)); L.forEach((l, i) => { l.rotation.set(0, 0, 0); l.visible = true; });
    this.mat.map = this.tex === 'cat_red' && (pose === 'sleep' || o.shut) ? T.cat_red_sleep : T[this.tex]; this.jaw.position.y = 0; this.mouth.visible = talk > .05;
    if (talk > .05) { this.jaw.position.y = 0; this.mouth.position.set(0, 2 + talk * 1.1, -2.9); this.mouth.scale.set(1, .6 + 2.2 * talk, 1); this.head.rotation.x = headPitch - .5 * talk; }
    if (pose === 'walk') L.forEach((l, i) => { l.rotation.x = Math.cos(t * speed + (i === 0 || i === 3 ? 0 : Math.PI)) * .75; });
    if (pose === 'sleep') { // lying on its side, breathing, tail around
      const br = Math.sin(t * 2.6); A.rotation.z = -1.45; A.position.set(-21 + .15 * br, 22.4, 0); this.body.scale.set(1 + .035 * br, 1, 1 + .06 * br); L.forEach((l, i) => { l.rotation.x = (i < 2 ? -.95 : .9) + .05 * Math.sin(t * 1.3 + i); }); this.head.rotation.set(.35 + .03 * br + headPitch, -.1, .32); this.t1.rotation.set(1.5, 0, .5 + .12 * Math.sin(t * 2)); this.t2.rotation.set(.5, 0, .6); }
    else this.body.scale.set(1, 1, 1);
    if (pose === 'scream') { // reared up on the back legs, front paws in the air
      A.rotation.x = -1.02; A.position.set(0, 9.6, 14.5); L[0].rotation.x = L[1].rotation.x = 1.02; L[2].rotation.set(-.35 + .45 * Math.sin(t * 38), 0, 1.05); L[3].rotation.set(-.35 - .45 * Math.sin(t * 38), 0, -1.05); this.head.rotation.x = 1.12 - .22 * talk; this.head.rotation.z = .16 * Math.sin(t * 31); this.t1.rotation.x = 2.3; this.t2.rotation.x = .2; }
    if (pose === 'sit') { A.rotation.x = -.62; A.position.set(0, 7.6, 9); L[2].rotation.x = L[3].rotation.x = .62; L[0].rotation.x = L[1].rotation.x = -.95; this.head.rotation.x = .6 + headPitch - .4 * talk; this.t1.rotation.x = 1.6; } } }

// Just Needy as a player skin: white head with the channel face, Steve's teal shirt and jeans
const SHIRT = { guy: [1.75, .78, .2], fan1: [1.9, 1.5, .3], fan2: [1.5, .45, 1.6], fan3: [.5, 1.5, .5], dev: [1.75, 1.75, 1.85] };
function jnSkin(kind) { return canvas(64, 64, g => { g.drawImage(IMG.steve, 0, 0, 64, 64); const d = g.getImageData(0, 0, 64, 64), p = d.data;
  for (let i = 0; i < p.length; i += 4) { const x = i / 4 % 64, y = Math.floor(i / 256); if (!p[i + 3]) continue; const r = p[i], gg = p[i + 1], b = p[i + 2], skin = r > gg && gg >= b * .8 && r > 60; // skin pixels -> white
      if (y < 16) { if (x < 32) { p[i] = 246; p[i + 1] = 247; p[i + 2] = 250; } else p[i + 3] = 0; } else if (skin && kind === 'jn') { const v = 224 + (r % 24); p[i] = p[i + 1] = v; p[i + 2] = Math.min(255, v + 6); }
      else if (SHIRT[kind] && gg > r + 25 && b > r + 25) { const l = (gg + b) / 2; const c = SHIRT[kind]; p[i] = Math.min(255, l * c[0]); p[i + 1] = Math.min(255, l * c[1]); p[i + 2] = Math.min(255, l * c[2]); } }
  g.putImageData(d, 0, 0); if (kind !== 'jn') g.drawImage(IMG.steve, 0, 0, IMG.steve.width / 2, IMG.steve.height / 4, 0, 0, 32, 16); }); }
const FACE = {};   // expression -> 32x32 pixel-art face plate
function facePlate(kind, talk) { const key = kind + talk; if (FACE[key]) return FACE[key]; const red = kind === 'angry';
  return FACE[key] = texOf(canvas(32, 32, g => { const R = (c, x, y, w, h) => { g.fillStyle = c; g.fillRect(x, y, w, h); }; R(red ? '#e8322c' : '#f7f8fb', 0, 0, 32, 32); const K = '#14161f'; if (!red) { R('#ffb9c4', 3, 18, 5, 3); R('#ffb9c4', 24, 18, 5, 3); }
    if (kind === 'scared' || red) { for (const x of [6, 19]) { R('#fff', x, 8, 7, 9); R(K, x, 7, 7, 1); R(K, x, 17, 7, 1); R(K, x - 1, 8, 1, 9); R(K, x + 7, 8, 1, 9); R(K, x + 2, 11, 3, 4); } if (red) { for (let i = 0; i < 7; i++) { R(K, 5 + i, 4 + (i >> 1), 2, 2); R(K, 25 - i, 4 + (i >> 1), 2, 2); } } else { R('#6cc8ff', 28, 6, 2, 4); R('#6cc8ff', 27, 8, 4, 3); } }
    else if (kind === 'roll') { for (const x of [6, 19]) { R('#fff', x, 8, 7, 8); R(K, x - 1, 7, 9, 2); R(K, x, 16, 7, 1); R(K, x - 1, 9, 1, 7); R(K, x + 7, 9, 1, 7); R(K, x + 3, 9, 3, 3); } }
    else if (kind === 'smug') { for (const x of [7, 19]) { R(K, x, 11, 6, 2); R(K, x + 1, 13, 4, 3); R(K, x - 1, 8, 7, 1); } }
    else if (kind === 'sorry') { for (const x of [7, 20]) { R(K, x, 10, 5, 7); R('#fff', x + 1, 11, 2, 2); } R(K, 5, 7, 5, 1); R(K, 9, 6, 2, 1); R(K, 22, 7, 5, 1); R(K, 21, 6, 2, 1); }
    else if (kind === 'cry') { for (const x of [6, 20]) { R(K, x, 12, 6, 2); R(K, x + 1, 11, 4, 1); R('#4db4ff', x + 1, 14, 4, 18); R('#a9dcff', x + 2, 14, 1, 18); } R(K, 5, 7, 5, 1); R(K, 9, 6, 2, 1); R(K, 22, 7, 5, 1); R(K, 21, 6, 2, 1); }
    else if (kind === 'huh') { for (const x of [8, 20]) { R(K, x, 10, 4, 6); R('#fff', x + 1, 11, 1, 2); } R(K, 7, 8, 6, 1); R(K, 19, 4, 6, 2); }
    else if (kind === 'awe') { for (const x of [5, 18]) { R(K, x, 6, 9, 11); R('#fff', x + 1, 7, 4, 4); R('#fff', x + 5, 12, 2, 2); R('#8a5cff', x + 1, 14, 5, 2); } }
    else if (kind === 'happy') { for (const x of [6, 19]) { R(K, x, 13, 2, 3); R(K, x + 1, 11, 5, 2); R(K, x + 5, 13, 2, 3); } }
    else { for (const x of [8, 20]) { R(K, x, 9, 4, 7); R('#fff', x + 1, 10, 1, 2); } }
    const mw = [8, 8, 10][talk], mh = [2, 5, 8][talk], my = talk === 2 ? 20 : 21; if (talk) { R(K, 16 - mw / 2, my, mw, mh); R('#e0434f', 16 - mw / 2 + 1, my + mh - 2 - (talk > 1), mw - 2, 1 + (talk > 1)); }
    else if (kind === 'scared' || kind === 'sorry' || kind === 'cry' || red) { R(K, 12, 22, 8, 2); if (kind !== 'scared') { R(K, 11, 23, 2, 2); R(K, 19, 23, 2, 2); } } else { R(K, 12, 23, 8, 2); R(K, 11, 21, 2, 2); R(K, 19, 21, 2, 2); } }), false); }

export function pickaxeMesh(im = IMG.pickaxe) { const c = canvas(16, 16, g => g.drawImage(im, 0, 0, 16, 16)), d = c.getContext('2d').getImageData(0, 0, 16, 16).data, p = [], col = [], nn = [], idx = [], C = new THREE.Color();
  const on = (x, y) => x >= 0 && y >= 0 && x < 16 && y < 16 && d[(y * 16 + x) * 4 + 3] > 99;
  for (let y = 0; y < 16; y++) for (let x = 0; x < 16; x++) if (on(x, y)) { const i = (y * 16 + x) * 4; C.setRGB(d[i] / 255, d[i + 1] / 255, d[i + 2] / 255, THREE.SRGBColorSpace);
    for (const f of FACES) { if (f.n[2] === 0 && on(x + f.n[0], y - f.n[1])) continue; const o = p.length / 3; for (const q of f.c) { p.push(x + q[0], 15 - y + q[1], q[2]); col.push(C.r, C.g, C.b); nn.push(...f.n); } idx.push(o, o + 1, o + 2, o, o + 2, o + 3); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nn, 3)); g.setIndex(idx); g.translate(-2, -2, -.5);
  return new THREE.Mesh(g, new THREE.MeshLambertMaterial({ vertexColors: true })); }

export class Player extends Mob {
  constructor(scene, kind = 'jn') { super(scene, .42); this.kind = kind; this.mat = lam(texOf(jnSkin(kind), false)); this.mats = [this.mat]; const B = (...a) => mbox(this.mat, 64, 64, ...a);
    this.head = bone(this.m, 0, 0, 0); this.head.add(B(0, 0, -4, -8, -4, 8, 8, 8)); this.body = bone(this.m, 0, 0, 0); this.body.add(B(16, 16, -4, 0, -2, 8, 12, 4));
    if (kind === 'jn') { this.fm = lam(facePlate('smile', 0)); this.mats.push(this.fm); this.face = new THREE.Mesh(new THREE.PlaneGeometry(8, 8), this.fm); this.face.position.set(0, -4, -4.03); this.face.rotation.set(0, Math.PI, Math.PI); this.head.add(this.face); }
    else if (kind === 'dev') { const k = new THREE.MeshLambertMaterial({ color: '#15171f' }); for (const x of [-2, 2]) { for (const [w, h, y] of [[3, .5, -5.2], [3, .5, -2.6]]) { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, .6), k); b.position.set(x, y, -4.3); this.head.add(b); } for (const d of [-1.4, 1.4]) { const b = new THREE.Mesh(new THREE.BoxGeometry(.5, 3, .6), k); b.position.set(x + d, -3.9, -4.3); this.head.add(b); } } }
    else if (kind === 'guy') { const blue = new THREE.MeshLambertMaterial({ color: '#2f8bff' }), bx = (w, h, d, x, y, z) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), blue); b.position.set(x, y, z); this.head.add(b); }; bx(9.6, 1.2, 2.4, 0, -8.9, 0); bx(1, 5, 2.4, -4.7, -7, 0); bx(1, 5, 2.4, 4.7, -7, 0); bx(1.8, 4.6, 4.6, -5, -3.6, 0); bx(1.8, 4.6, 4.6, 5, -3.6, 0); }
    this.aR = bone(this.m, -5, 2, 0); this.aR.add(B(40, 16, -3, -2, -2, 4, 12, 4)); this.aL = bone(this.m, 5, 2, 0); this.aL.add(B(32, 48, -1, -2, -2, 4, 12, 4)); this.lR = bone(this.m, -1.9, 12, 0); this.lR.add(B(0, 16, -2, 0, -2, 4, 12, 4)); this.lL = bone(this.m, 1.9, 12, 0); this.lL.add(B(16, 48, -2, 0, -2, 4, 12, 4));
    this.pick = pickaxeMesh(); this.pick.scale.setScalar(.8); this.pick.position.set(-1, 9.5, -1); this.pick.rotation.set(0, Math.PI / 2, -1.0, 'YXZ'); this.aR.add(this.pick); }
  // arm angles: 0 = hanging, 1.57 = straight ahead, 3.1 = straight up
  pose(t, o) { const { walk = 0, speed = 11, aR = null, aL = null, aRz = 0, aLz = 0, hy = 0, hp = 0, hr = 0, face = 'smile', talk = 0, hold = true, bow = 0, sit = 0 } = o; super.place(o); const c = Math.cos(t * speed), id = Math.sin(t * 2.2) * .06;
    this.head.rotation.set(-hp + bow * .6, -hy, hr); this.body.rotation.x = bow; const hx = 12 * Math.sin(bow), hh = 12 * (1 - Math.cos(bow)); // bow: bend at the waist
    this.body.position.set(0, hh, -hx); this.head.position.set(0, hh, -hx); this.aR.position.set(-5, 2 + hh, -hx); this.aL.position.set(5, 2 + hh, -hx);
    this.aR.rotation.set(aR === null ? c * .9 * walk + id : -aR, 0, aRz + .05 + (aR === null ? Math.abs(id) : 0), 'ZYX'); this.aL.rotation.set(aL === null ? -c * .9 * walk - id : -aL, 0, -aLz - .05, 'ZYX');
    this.lR.rotation.set(sit ? -1.45 : -c * 1.05 * walk, sit * .15, 0); this.lL.rotation.set(sit ? -1.45 : c * 1.05 * walk, -sit * .15, 0); this.pick.visible = hold; if (this.fm) { this.fm.map = facePlate(face, talk); } } }

// ---------------------------------------------------------------- sprites and particles
export class Pool { // camera-facing or flat quads, re-placed every frame
  constructor(scene) { this.scene = scene; this.a = []; this.n = 0; this.geo = new THREE.PlaneGeometry(1, 1); }
  begin() { this.n = 0; for (const m of this.a) m.visible = false; }
  quad(map, pos, s, { a = 1, rot = 0, color = '#ffffff', face = null, fog = true } = {}) { let m = this.a[this.n]; if (!m) { m = new THREE.Mesh(this.geo, new THREE.MeshBasicMaterial({ transparent: true, alphaTest: .02, side: 2, depthWrite: false })); this.a.push(m); this.scene.add(m); } this.n++;
    if (m.material.map !== map || m.material.fog !== fog) { m.material.map = map; m.material.fog = fog; m.material.needsUpdate = true; } m.visible = true; m.material.opacity = a; m.material.color.set(color); m.position.set(...pos); m.scale.set(s, s, s); m.userData = { rot, face }; return m; }
  aim(cam) { for (let i = 0; i < this.n; i++) { const m = this.a[i]; if (m.userData.face) m.rotation.set(...m.userData.face); else { m.quaternion.copy(cam.quaternion); m.rotateZ(m.userData.rot); } } } }
export class Debris { // tumbling little block cubes
  constructor(scene, map, n = 150) { this.m = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshLambertMaterial({ map }), n); this.m.frustumCulled = false; this.N = n; scene.add(this.m); this.d = new THREE.Object3D(); }
  begin() { this.n = 0; this.m.count = 0; }
  put(p, s, r) { if (this.n >= this.N) return; this.d.position.set(...p); this.d.scale.setScalar(s); this.d.rotation.set(r, r * 1.3, r * .7); this.d.updateMatrix(); this.m.setMatrixAt(this.n++, this.d.matrix); this.m.count = this.n; this.m.instanceMatrix.needsUpdate = true; } }
const pix = (rows, col) => canvas(rows[0].length, rows.length, g => rows.forEach((r, y) => [...r].forEach((c, x) => { if (c !== '.') { g.fillStyle = col[c]; g.fillRect(x, y, 1, 1); } })));
export const SP = {};
export function makeSprites() {
  SP.puff = texOf(pix(['..####..', '.######.', '########', '########', '########', '########', '.######.', '..####..'], { '#': '#fff' }), false);
  SP.sq = texOf(canvas(2, 2, g => { g.fillStyle = '#fff'; g.fillRect(0, 0, 2, 2); }), false);
  SP.note = texOf(pix(['...kkkkk.', '...k###k.', '...k#kkk.', '...k#k...', '...k#k...', '.kkk#k...', 'k###.k...', 'k####k...', '.kkkk....'].map(r => r.padEnd(9, '.')), { k: '#101010', '#': '#ffffff' }), false);
  SP.z = texOf(pix(['kkkkkkkkk', 'kwwwwwwwk', 'kkkkkwwwk', '..kkwwwk.', '.kkwwwk..', 'kkwwwkkkk', 'kwwwwwwwk', 'kkkkkkkkk'], { k: '#12305c', w: '#bfeaff' }), false);
  SP.tear = texOf(pix(['..k..', '.kbk.', '.kbk.', 'kbbbk', 'kbwbk', 'kbbbk', '.kkk.'], { k: '#155a9c', b: '#5cc4ff', w: '#ffffff' }), false); }
const FIRE = [[0, 255, 250, 205], [.12, 255, 214, 92], [.26, 255, 130, 38], [.42, 150, 74, 52], [.6, 92, 80, 78], [2, 60, 56, 58]];
const fire = u => { let k = 0; while (k < FIRE.length - 2 && u > FIRE[k + 1][0]) k++; const a = FIRE[k], b = FIRE[k + 1], w = clamp((u - a[0]) / (b[0] - a[0])); return `rgb(${[1, 2, 3].map(i => lerp(a[i], b[i], w) | 0).join(',')})`; };
export function explosion(P, D, t, t0, pos, k = 1, seed = 1) { const u = t - t0; if (u < 0 || u > 1.3) return;
  for (let i = 0; i < 16; i++) { const a = hash(i, seed) * TAU, e = hash(i, seed, 2) * 2 - 1, r = k * 2.6 * easeOut(prog(u, 0, .5)) * (.4 + .6 * hash(i, seed, 3)), q = prog(u, .1 + .3 * hash(i, 4), .7 + .5 * hash(i, 9)); if (q >= 1) continue; const g = 1 - .6 * prog(u, .05, .4);
    P.quad(SP.puff, [pos[0] + Math.cos(a) * r, pos[1] + e * r * .8 + u * .8, pos[2] + Math.sin(a) * r], k * 1.7 * (1 - q * .7), { a: .95 * (1 - q), color: fire(u + .12 * hash(i, 5)) }); }
  if (D) for (let i = 0; i < 18; i++) { const a = hash(i, seed, 7) * TAU, v = k * (3 + 5 * hash(i, seed, 8)), y = pos[1] + (5 + 6 * hash(i, seed, 6)) * u - 13 * u * u; if (u < 1.2) D.put([pos[0] + Math.cos(a) * v * u, Math.max(pos[1] - .8, y), pos[2] + Math.sin(a) * v * u], k * .3 * (1 - prog(u, .8, 1.2)) + .001, u * 9 + i); } }
