// The hero from the channel owner's portrait: brown block hair, thick brows (one with a scar), amber eyes, stubble, teal jumper.
// Drop-in replacement for the kit's Player: same pose() options and the same expression names.
import { THREE, lerp, hash, canvas, texOf, Mob, bone, lam } from '../../ghast_cat/world/kit.js';
import { noiseTex, nbox, shade } from './look.js';

const SKIN = ['#eeb17c', '#e5a56f', '#f3ba87', '#dc9a66'], STUB = ['#a87a58', '#97694b', '#b58660'], DARK = '#33190f';
const stub = (x, y) => y === 7 || (y === 6 && x !== 3 && x !== 4) || (y === 5 && (x < 1 || x > 6)) || (y === 5 && (x === 2 || x === 5) && 0);
const skinPx = (g, seed, beard) => { for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { const p = beard && stub(x, y) ? STUB : SKIN; g.fillStyle = p[Math.floor(hash(x, y, seed) * p.length)]; g.fillRect(x * 4, y * 4, 4, 4); } };
const F = {};
function plate(kind, talk) { const key = kind + talk; return F[key] ||= texOf(canvas(32, 32, g => { const R = (c, x, y, w, h) => { g.fillStyle = c; g.fillRect(x, y, w, h); }; skinPx(g, 5, true);
  if (kind === 'angry') { g.globalAlpha = .45; R('#ff2a1c', 0, 0, 32, 32); g.globalAlpha = 1; }
  R('#c98a5a', 14, 16, 4, 3); R('#b87849', 14, 18, 4, 1);                                     // nose
  const eye = (x, y, w, h, ix, iw) => { R('#fbf6ee', x, y, w, h); const a = x + ix; R('#40200f', a, y, iw, h); R('#c47c0e', a, y + Math.ceil(h * .5), iw, h - Math.ceil(h * .5)); R('#efaa1c', a + 1, y + h - 1, iw - 2, 1); R('#fff', a, y, iw > 3 ? 2 : 1, iw > 3 ? 2 : 1); };
  const wide = kind === 'scared' || kind === 'angry' || kind === 'awe', X = [5, 20];
  if (kind === 'happy') for (const x of X) { R(DARK, x, 13, 2, 3); R(DARK, x + 1, 11, 5, 2); R(DARK, x + 5, 13, 2, 3); }
  else if (kind === 'cry') for (const x of X) { R(DARK, x, 13, 7, 2); R('#4db4ff', x + 2, 15, 3, 17); R('#a9dcff', x + 3, 15, 1, 17); }
  else if (wide) for (const x of X) { const big = kind === 'awe'; eye(x, 9, 7, 9, big ? 1 : 2, big ? 5 : 3); R(DARK, x, 8, 7, 1); R('#c98a5a', x, 18, 7, 1); }
  else if (kind === 'sleepy') for (const x of X) { eye(x, 13, 7, 4, 2, 4); R('#d9955f', x, 9, 7, 4); R(DARK, x - 1, 13, 9, 1); }
  else if (kind === 'closed') for (const x of X) { R('#d9955f', x, 10, 7, 4); R(DARK, x - 1, 14, 9, 2); R(DARK, x + 1, 16, 1, 1); R(DARK, x + 5, 16, 1, 1); }
  else if (kind === 'tired' || kind === 'twitch') for (const x of X) { const q = kind === 'twitch' && x > 16 ? 4 : 0; R('#8d4f62', x - 1, 17, 9, 4); R('#6f3b52', x, 19, 7, 1); eye(x, 9 + q, 7, 9 - q, 2, 3); R('#ff5a4a', x, 10 + q, 2, 1); R('#ff5a4a', x + 5, 12 + q, 2, 1); R('#ff5a4a', x, 15, 1, 1); R('#ff5a4a', x + 5, 16, 2, 1); if (q) R('#d9955f', x, 9, 7, 4); R(DARK, x - 1, 8 + q, 9, 1); }
  else if (kind === 'smug') for (const x of X) { eye(x, 12, 7, 4, 2, 4); R(DARK, x - 1, 11, 9, 1); R('#c98a5a', x, 16, 7, 1); }
  else if (kind === 'roll') for (const x of X) { eye(x, 10, 7, 6, 2, 3); R('#fbf6ee', x, 13, 7, 3); R(DARK, x - 1, 9, 9, 1); }
  else for (const x of X) { eye(x, 11, 7, 6, x < 16 ? 3 : 0, 4); R(DARK, x - 1, 10, 9, 1); }
  if (kind === 'scared') { R('#6cc8ff', 29, 3, 2, 3); R('#6cc8ff', 28, 5, 4, 4); R('#d8f2ff', 29, 6, 1, 1); }
  const bad = kind === 'scared' || kind === 'sorry' || kind === 'cry' || kind === 'angry', L = '#5a2015';
  if (talk) { const w = [0, 10, 12][talk], h = [0, 4, 8][talk], x = 16 - w / 2, y = talk === 2 ? 21 : 22; R(L, x - 1, y - 1, w + 2, h + 2); R('#2a0b0b', x, y, w, h); R('#fff', x + 1, y, w - 2, talk > 1 ? 2 : 1); if (talk > 1) R('#e0565c', x + 2, y + h - 3, w - 4, 3); }
  else if (bad) { R(L, 12, 23, 8, 2); if (kind !== 'scared') { R(L, 10, 24, 2, 2); R(L, 20, 24, 2, 2); } }
  else { R(L, 10, 24, 10, 2); R(L, 19, 23, 3, 2); R(L, 21, 21, 2, 3); if (kind === 'happy') R(L, 9, 22, 2, 3); }     // the crooked smile
}), false); }
// brows: [height left, tilt left, height right, tilt right]; tilt > 0 = inner end down
const BROW = { smile: [-.4, -.04, -.75, 0], smug: [.2, .16, -.85, -.1], happy: [-.7, -.12, -.7, -.12], scared: [-1.25, -.38, -1.25, -.38], sorry: [-.3, -.42, -.3, -.42], cry: [-.3, -.42, -.3, -.42], huh: [.25, .22, -1.0, -.1], angry: [-.1, .5, -.1, .5], awe: [-1.2, -.1, -1.2, -.1], roll: [-.5, 0, -.9, 0], sleepy: [-.2, -.34, -.2, -.34], closed: [-.2, -.1, -.2, -.1], tired: [-.7, -.2, -.7, -.2], twitch: [-.9, -.2, .3, .15] };

export class Hero extends Mob {
  constructor(scene) { super(scene, .42); const M = (c, a, s) => { const m = lam(noiseTex(c, a, s)); this.mats.push(m); return m; }, H = [M('#6a3b2a', .1, 3), M('#4f2a1e', .12, 4), M('#7b4833', .1, 5)], brow = M('#38190f', .1, 6), teal = M('#1a7186', .1, 7), rib = M('#135468', .08, 8), jean = M('#34405e', .13, 9), boot = M('#54331f', .12, 10), sole = M('#2e1c14', .08, 11);
    const px = beard => { const m = lam(texOf(canvas(32, 32, g => skinPx(g, beard ? 9 : 2, beard)), false)); this.mats.push(m); return m; }, skin = px(false), jaw = px(true);
    const h = this.head = bone(this.m, 0, 0, 0), hd = new THREE.Mesh(new THREE.BoxGeometry(8, 8, 8), [jaw, jaw, skin, skin, skin, jaw]); hd.geometry.rotateX(Math.PI); hd.position.set(0, -4, 0); h.add(hd);
    this.fm = lam(plate('smile', 0)); this.mats.push(this.fm); this.face = new THREE.Mesh(new THREE.PlaneGeometry(8, 8), this.fm); this.face.position.set(0, -4, -4.03); this.face.rotation.set(0, Math.PI, Math.PI); h.add(this.face); this.fm.emissive = new THREE.Color('#ffffff'); this.fm.emissiveIntensity = .42;   // the face stays readable at night
    for (const s of [-1, 1]) h.add(nbox(skin, s * 4.5, -3.3, .5, 1.1, 2.6, 2), nbox(H[1], s * 4.45, -6, 1.2, 1.1, 4.2, 6.2), nbox(H[1], s * 4.3, -4.2, -2, .8, 3.4, 1.5));
    for (const [k, ...b] of [[1, 0, -8.5, .2, 9.4, 1.6, 9], [1, 0, -4.8, 4.5, 9, 7.4, 1.5], [0, -2.6, -2.2, 4.6, 3, 2.6, 1.3], [2, 1.8, -2, 4.7, 2.6, 2.4, 1.2],                       // cap, back of the head
      [0, -3.5, -7.6, -4.5, 2.6, 2.6, 1.5], [2, -1.2, -7.9, -4.8, 2.6, 2.2, 1.7], [1, .3, -7.0, -4.5, 1.2, 2.2, 1.1], [0, 1.9, -8.2, -4.6, 2.4, 1.5, 1.5], [1, 3.9, -7.7, -4.3, 1.7, 2.3, 1.4],   // fringe
      [2, -2.8, -9.9, -2.6, 3.4, 2, 3.2], [0, .6, -10.6, -2.9, 3.6, 2.7, 3.4], [2, 3.2, -10.1, -1.8, 2.8, 2.6, 3], [0, -1.2, -10.2, .8, 3.4, 2.4, 3.2], [1, 2, -10.4, 1.2, 3, 2.6, 3], [0, -3.8, -9.3, 1.6, 2.4, 2, 3.4], [2, 4.9, -8.9, .4, 1.8, 1.8, 2.8], [1, 0, -9.4, 3.8, 6.4, 1.8, 2.6], [0, -5.0, -7.7, -.8, 1.3, 2, 2.8], [2, 5.1, -6.7, 2.6, 1.2, 2, 2.4]]) h.add(nbox(H[k], ...b));
    const mk = (x, parts) => { const b = bone(h, x, -5.9, -4.35); for (const [dx, w] of parts) b.add(nbox(brow, dx, 0, 0, w, .85, .7)); return b; }; this.bL = mk(-2.1, [[0, 3.1]]); this.bR = mk(2.1, [[-.5, 2.1], [1.25, .85]]);   // the gap is the scar
    const b = this.body = bone(this.m, 0, 0, 0); b.add(nbox(skin, 0, -.1, 0, 4.4, 1.2, 3.4), nbox(teal, 0, 6, 0, 8, 11.6, 4), nbox(rib, 0, .55, 0, 5.8, 1.1, 4.5), nbox(rib, 0, 11.2, 0, 8.3, 1.4, 4.3));
    const arm = (x, s) => { const a = bone(this.m, x, 2, 0); a.add(nbox(teal, s, 2.8, 0, 4, 9.6, 4), nbox(rib, s, 7.6, 0, 4.25, 1.2, 4.25), nbox(skin, s, 9.1, 0, 3.7, 1.9, 3.7)); return a; }; this.aR = arm(-5, -1); this.aL = arm(5, 1);
    const leg = x => { const l = bone(this.m, x, 12, 0); l.add(nbox(jean, 0, 4.6, 0, 3.9, 9.2, 4), nbox(boot, 0, 10.2, -.25, 4.1, 2.4, 4.6), nbox(sole, 0, 11.65, -.25, 4.2, .7, 4.8)); return l; }; this.lR = leg(-1.95); this.lL = leg(1.95); shade(this); this.face.receiveShadow = false; }
  pose(t, o) { const { walk = 0, speed = 11, aR = null, aL = null, aRz = 0, aLz = 0, hy = 0, hp = 0, hr = 0, face = 'smile', talk = 0, bow = 0, sit = 0 } = o; super.place(o); const c = Math.cos(t * speed), id = Math.sin(t * 2.2) * .06;
    this.head.rotation.set(-hp + bow * .6, -hy, hr); this.body.rotation.x = bow; const hx = 12 * Math.sin(bow), hh = 12 * (1 - Math.cos(bow));
    this.body.position.set(0, hh, -hx); this.head.position.set(0, hh, -hx); this.aR.position.set(-5, 2 + hh, -hx); this.aL.position.set(5, 2 + hh, -hx);
    this.aR.rotation.set(aR === null ? c * .9 * walk + id : -aR, 0, aRz + .05 + (aR === null ? Math.abs(id) : 0), 'ZYX'); this.aL.rotation.set(aL === null ? -c * .9 * walk - id : -aL, 0, -aLz - .05, 'ZYX');
    this.lR.rotation.set(sit ? -1.45 : -c * 1.05 * walk, sit * .15, 0); this.lL.rotation.set(sit ? -1.45 : c * 1.05 * walk, -sit * .15, 0);
    this.fm.map = this.fm.emissiveMap = plate(face, talk); const w = BROW[face] || BROW.smile, j = -.16 * talk + .06 * Math.sin(t * 2.7); this.bL.position.y = -5.9 + w[0] + j; this.bL.rotation.z = w[1]; this.bR.position.y = -5.9 + w[2] + j; this.bR.rotation.z = -w[3]; } }
