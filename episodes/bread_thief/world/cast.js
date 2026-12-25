// cast.js — the baker, three villagers, and the things they carry: a loaf that really comes apart, a lantern, a rolling pin, the poster.
import { THREE, clamp, lerp, hash, canvas, texOf, T, IMG, pickaxeMesh } from '../../ghast_cat/world/kit.js';
import { lantern } from '../../last_torch/world/look.js';
import { Actor, add, phong, shadows, U, V } from './rig.js';
const rgb = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16));
const px = (c, amp, seed, w = 16, h = 16, f = null) => texOf(canvas(w, h, g => { const C = rgb(c); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const k = 1 - amp + 2 * amp * hash(x, y, seed); g.fillStyle = `rgb(${C.map(v => Math.min(255, v * k) | 0).join(',')})`; g.fillRect(x, y, 1, 1); } f && f(g); }), false);
export const bx = (par, m, x, y, z, w, h, d, r) => { const g = new THREE.BoxGeometry(w, h, d), u = g.attributes.uv, n = g.attributes.normal; for (let i = 0; i < u.count; i++) { const a = Math.abs(n.getX(i)) > .5 ? [d, h] : Math.abs(n.getY(i)) > .5 ? [w, d] : [w, h]; u.setXY(i, u.getX(i) * a[0] / 16, u.getY(i) * a[1] / 16); } const q = new THREE.Mesh(g, m); q.position.set(x, y, z); if (r) q.rotation.set(...r); par.add(q); return q; };

// a skin painted region by region on the 64 x 64 player layout
const painter = ({ skin, hair, shirt, sleeve, apron, pants, shoe, belt, bald, seed = 1 }) => { const C = Object.fromEntries(Object.entries({ skin, hair, shirt, sleeve: sleeve || shirt, apron: apron || shirt, pants, shoe, belt: belt || pants }).map(([k, v]) => [k, rgb(v)])); return (x, y) => { const n = .95 + .1 * hash(x, y, seed), m = (c, k = 1) => C[c].map(v => v * n * k);
  if (y < 8) return x < 16 && !bald ? m('hair') : x < 16 ? m('skin') : m('skin', .9);
  if (y < 16) { if (x >= 8 && x < 16) return y < 9 || (y === 9 && (x < 9 || x > 14)) ? m(bald ? 'skin' : 'hair') : m('skin'); return y < (x >= 24 ? 15 : 12) + (hash(x, seed) < .4) ? m('hair') : m('skin', .95); }
  if (x < 16) { return y >= 29 ? m('shoe') : y < 20 && x >= 8 ? m('shoe', .8) : m('pants', y > 26 ? .92 : 1); }
  if (x < 40) { const front = x >= 20 && x < 28 && y >= 20; if (apron && front && x > 20 && x < 27) return m('apron', y === 20 ? .86 : 1); if (apron && y > 24 && y < 27) return m('apron', .9); return y > 29 ? m('belt') : m('shirt'); }
  if (x < 56) { return y >= 27 || (y < 20 && x >= 48) ? m('skin') : y === 26 ? m('sleeve', .82) : m('sleeve'); } return null; }; };

export class Villager extends Actor {
  constructor(scene, o) { super(scene, { paint: painter(o), iris: o.iris || ['#2f7a3c', '#1d5228', '#5fae5e', '#0b1f10'], brow: o.browC || o.hair }); const h = this.head, sk = phong({ map: px(o.skin, .04, 5) }), sk2 = phong({ map: px(o.noseC || '#c98f6c', .04, 6) }); this.nose = bx(h, sk2, 0, 3.35, 4.75, 1.9, 2.3, 1.6); const hr = phong({ map: px(o.hair, .12, 7) });
    if (o.tash) { this.tash = [-1, 1].map(s => bx(h, hr, s * 1.35, 2.12, 4.5, 2.5, .85, .9, [0, 0, s * -.16])); }
    if (o.beard) { bx(h, hr, 0, -.35, 3.6, 6.4, 1.7, 1.6); bx(h, hr, 0, -1.5, 3.5, 4.2, 1.4, 1.2); for (const s of [-1, 1]) bx(h, hr, s * 3.75, 1.2, 2.6, .8, 3, 3.2); }
    if (o.bun) { bx(h, hr, 0, 7.4, -4.6, 4.2, 4, 2.6); bx(h, hr, 0, 3.2, -4.3, 7.6, 6, 1); for (const s of [-1, 1]) bx(h, hr, s * 4.15, 4.6, .6, .6, 6, 6.6); }
    this.hat = add(h, 0, 8, 0); if (o.hat === 'toque') { const w = phong({ map: px('#f6f1e6', .025, 8) }), w2 = phong({ map: px('#e6decd', .03, 9) }); bx(this.hat, w2, 0, .85, 0, 8.7, 2.1, 8.7); bx(this.hat, w, 0, 3.0, 0, 8.1, 2.6, 8.1); bx(this.hat, w, 0, 5.2, 0, 9.7, 2.6, 9.7); bx(this.hat, w, .3, 6.7, -.2, 7.2, 1, 7.2); }
    if (o.hat === 'straw') { const w = phong({ map: px('#d9b45a', .09, 8) }), r = phong({ color: '#8a3a2a' }); bx(this.hat, w, 0, .15, 0, 13, .7, 13); bx(this.hat, w, 0, 1.7, 0, 8.3, 2.6, 8.3); bx(this.hat, r, 0, .9, 0, 8.5, .8, 8.5); }
    if (o.scarf) { const r = phong({ map: px(o.scarf, .07, 8) }); bx(this.chest, r, 0, -.2, 0, 8.8, 1.7, 5); }
    if (o.apron) { this.flap = add(this.hips, 0, .4, 2.12); this.flap.rotation.order = 'YXZ'; const a = phong({ map: px(o.apron, .03, 10) }); bx(this.flap, a, 0, -2.7, .12, 6.4, 5.6, .3); }
    shadows(this.root); this.head.children[1].castShadow = false; }
  pose(t, fn) { const o = super.pose(t, fn); if (this.flap) { const f = L => { const v = V(0, -1, 0).applyQuaternion(L.j.quaternion); return Math.atan2(v.z, -v.y); }; const a = clamp(Math.max(f(this.lR), f(this.lL), 0) + .03 + (o.tug || 0), 0, 1.5); this.flap.rotation.x = -a; this.flap.rotation.y = (o.tugY || 0); this.root.updateMatrixWorld(true); } return o; }
  flapTip() { return this.flap.localToWorld(V(0, -5.0, .2)); } }

export const LOOKS = {
  baker: { skin: '#d9a37c', hair: '#6b3b1e', shirt: '#b9493a', apron: '#f3ecdd', pants: '#5a4a3e', shoe: '#33261e', tash: 1, hat: 'toque', bald: 1, noseC: '#c98a68', iris: ['#6a4a22', '#46300f', '#a07a3c', '#1a1006'], seed: 3 },
  farmer: { skin: '#c99470', hair: '#3a2a1c', shirt: '#7a5a34', pants: '#4a5a72', shoe: '#2e241c', hat: 'straw', seed: 4, noseC: '#b57f5c' },
  smith: { skin: '#b98260', hair: '#8d8d92', shirt: '#46505e', apron: '#6a4326', pants: '#33363e', shoe: '#1f1c1a', beard: 1, bald: 1, seed: 5, noseC: '#a8704f', iris: ['#3b6ea8', '#234a78', '#6fa0d8', '#0c1a2c'] },
  woman: { skin: '#e2b08c', hair: '#a2542a', shirt: '#3f7f5f', pants: '#2f5f48', shoe: '#3a2620', bun: 1, scarf: '#e0b23c', seed: 6, noseC: '#d49c78' } };

// ---- bread: two halves with a torn, white inside; together they are one loaf. Units 1/16, the loaf lies along x, bottom at y = 0
export function loaf(s = 1) { const g = new THREE.Group(), cr = phong({ map: px('#bd7f3e', .09, 21) }), top = phong({ map: px('#a4662c', .1, 22) }), cut = phong({ map: px('#e8c48c', .06, 23) }), wh = phong({ map: px('#fbe9c4', .06, 24) }); const half = d => { const h = new THREE.Group(); bx(h, cr, d * 2.5, 1.5, 0, 4.6, 3, 4.6); bx(h, top, d * 2.4, 3.15, 0, 4.2, .9, 3.8); bx(h, cr, d * 5, 1.4, 0, 1.2, 2.2, 3.4); for (const x of [1.35, 3.45]) bx(h, cut, d * x, 3.62, 0, .75, .3, 3.4, [0, .35, 0]); bx(h, wh, d * .14, 1.6, 0, .5, 2.7, 4.1); bx(h, wh, -d * .16, 1.2, .7, .5, 1.4, 1.6); bx(h, wh, -d * .1, 2.3, -.9, .45, 1.1, 1.5); return h; };
  g.R = half(1); g.L = half(-1); g.add(g.L, g.R); g.scale.setScalar(U * s); g.s = s; g.gap = k => { g.R.position.x = k; g.L.position.x = -k; }; return shadows(g); }
export function halfLoaf(d = 1, s = 1) { const g = loaf(s); g.remove(d > 0 ? g.L : g.R); const k = d > 0 ? g.R : g.L; k.position.x = -d * 2.6; return g; }

export function rollingPin() { const g = new THREE.Group(), w = phong({ map: px('#d9a868', .08, 31) }), d = phong({ map: px('#8a5a32', .1, 32) }); bx(g, w, 0, 0, 0, 2.3, 8, 2.3); bx(g, w, 0, 0, 0, 2.6, 7, 1.7); bx(g, w, 0, 0, 0, 1.7, 7, 2.6); for (const s of [-1, 1]) { bx(g, d, 0, s * 5.2, 0, 1.1, 2.6, 1.1); bx(g, d, 0, s * 6.6, 0, 1.5, .8, 1.5); } g.scale.setScalar(U); return shadows(g); }
// the game's pickaxe, handle along y, head up; part 'top' / 'stick' = the two pieces of the broken one
export function pick(part) { const g = new THREE.Group(), c = canvas(16, 16, q => { q.drawImage(IMG.pickaxe, 0, 0, 16, 16); if (part) { const d = q.getImageData(0, 0, 16, 16); for (let y = 0; y < 16; y++) for (let x = 0; x < 16; x++) { const h = x + (15 - y) + (hash(x, y) < .5 ? 1 : 0); if (part === 'top' ? h < 14 : h >= 14) d.data[(y * 16 + x) * 4 + 3] = 0; } q.putImageData(d, 0, 0); } }); const m = pickaxeMesh(c); m.geometry.translate(-6, -6, 0); m.rotation.z = Math.PI / 4; m.scale.setScalar(.06); g.add(m); return shadows(g); }
// the hand lantern: a ring on top, origin = the ring
export function lamp() { const g = new THREE.Group(), l = lantern(g, 0, -.86, 0), dk = phong({ color: '#2f3442', specular: '#667', shininess: 30 }); for (const s of [-1, 1]) bx(g, dk, s * .11, -.15, 0, .03, .22, .03); bx(g, dk, 0, -.03, 0, .25, .03, .03); g.glass = l.children[0].material; g.traverse(o => { if (o.isMesh) o.castShadow = false; }); return g; }
export function torch() { const g = new THREE.Group(), w = phong({ map: px('#7a5228', .12, 41) }); bx(g, w, 0, 0, 0, 1.7, 9, 1.7); const f = new THREE.MeshBasicMaterial({ color: '#ffcf62', fog: false }); f.color.setRGB(2.6, 1.7, .6); const f2 = new THREE.MeshBasicMaterial({ fog: false }); f2.color.setRGB(3, 2.6, 1.6); g.fl = add(g, 0, 5.4, 0); bx(g.fl, f, 0, 0, 0, 2, 2.4, 2); bx(g.fl, f2, 0, .1, 0, 1.2, 2.8, 2.1); g.scale.setScalar(U); return g; }
export function crutch() { const g = new THREE.Group(), w = phong({ map: T.spruce }); bx(g, w, 0, 9, 0, 1.4, 18, 1.4); bx(g, w, 0, 18.4, 0, 5.4, 1.5, 1.6); g.scale.setScalar(U); return shadows(g); }

// ---- the sign on the post.  'bad' = the "no dogs" sign everybody knows: a red ring with a bar over a dog.  'love' = the same sign, no ring, a heart
const DOG = ['...dd...........', '..dddd........d.', '.dkdddd......dd.', 'kddddddd.....dd.', '.wwddrrddddddd..', '....drrddddddddd', '.....ddddddddddd', '.....wddddddddd.', '.....dd.....ddd.', '.....dd......dd.', '.....dd......dd.', '....www.....www.'], DC = { d: '#5d574f', w: '#a9a196', k: '#1b1715', r: '#d3222a' };
const HRT = ['.rr.rr.', 'rwrrrrr', 'rrrrrrr', '.rrrrr.', '..rrr..', '...r...'], HC = { r: '#e8323f', w: '#ffc9ce' };
const ABC = { N: '1001110110111001'+'1001', O: '111101101101111', D: '110101101101110', G: '111100101101111', S: '111100111001111', B: '110101110101110', Y: '101101010010010' };
export const posterTex = kind => texOf(canvas(384, 480, g => { g.scale(4, 4); for (let y = 0; y < 30; y++) for (let x = 0; x < 24; x++) { const e = x === 0 || y === 0 || x === 23 || y === 29, k = .96 + .06 * hash(x, y, 3); g.fillStyle = e ? '#8b6b42' : `rgb(${246 * k | 0},${238 * k | 0},${218 * k | 0})`; g.fillRect(x * 4, y * 4, 4, 4); }
  const put = (R, C, X, Y, s) => R.forEach((r, y) => [...r].forEach((c, x) => { if (c !== '.') { g.fillStyle = C[c]; g.fillRect(X + x * s, Y + y * s, s + .05, s + .05); } })), word = (w, Y, col, s = 3) => { const L = [...w].reduce((n, c) => n + (c === ' ' ? 2 : ABC[c].length / 5 + 1), -1) * s; let x = 48 - L / 2; g.fillStyle = col; for (const c of w) { if (c === ' ') { x += 2 * s; continue; } const W = ABC[c].length / 5; [...ABC[c]].forEach((b, i) => { if (b === '1') g.fillRect(x + (i % W) * s, Y + Math.floor(i / W) * s, s + .05, s + .05); }); x += (W + 1) * s; } };
  if (kind === 'love') { put(DOG, DC, 14, 40, 4.2); put(HRT, HC, 45, 10, 5); word('GOOD BOY', 97, '#d3222a'); }
  else { put(DOG, DC, 20, 30, 3.5); g.fillStyle = '#d3222a'; for (let y = 6; y < 94; y += 2) for (let x = 4; x < 92; x += 2) { const dx = x + 1 - 48, dy = y + 1 - 50, r = Math.hypot(dx, dy); if ((r > 31 && r < 40) || (r <= 32 && Math.abs(dx - dy) < 5.4)) g.fillRect(x, y, 2.05, 2.05); } word('NO DOGS', 96, '#1b1715'); } }), true);
export function poster(kind) { const g = new THREE.Group(), m = new THREE.Mesh(new THREE.PlaneGeometry(.86, 1.075), new THREE.MeshLambertMaterial({ map: posterTex(kind), side: 2 })); g.add(m); g.nail = bx(g, phong({ color: '#555b66', specular: '#fff', shininess: 60 }), 0, .48, .03, .06, .06, .06); m.receiveShadow = true; return g; }
