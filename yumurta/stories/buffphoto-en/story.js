// Being buff has 3 secret advantages — the PHOTO version (the user, Dec 2026: "karakterler hariç her şey gerçek olsun,
// gerçek ev gerçek eşyalar"). Every background is a real photo (assets/src, made by the user in Gemini), the props in
// the hands are real product photos cut off their white ground (assets/img), the characters stay toon (Canvas 2D).
// No WebGL: frame() returns skip3d and card() draws everything in PHOTO pixels under one Ken-Burns transform.
// Same voice, words and mix as buff-en.
import { Toon, flap, blinkAt, setToonRes } from '/engine/src/toon.js';

export const NAME = 'buffphoto-en';
export const FPS = 30;
export let DUR = 42;
export const CUES = [];
export let CUTS = [];
export const CAPTION = { font: '"Poppins", "Arial Black", sans-serif', size: 60, weight: 800, stroke: .13, shadow: .25, y: .7, mode: 'phrase', maxChars: 22 };

const lin = (t, a, b) => Math.max(0, Math.min(1, (t - a) / (b - a)));
const lerp = (a, b, k) => a + (b - a) * k;
const ease = x => x * x * (3 - 2 * x);
const backOut = x => x <= 0 ? 0 : x >= 1 ? 1 : 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2;
const CW = 768, CH = 1184, TOP = 160, SOLE = 1000, TALL = SOLE - 84;     // toon design space (toon.js)
const PW = 1116, PH = 2000;                                               // photo size
const RIM = { color: '#ffd8a0', a: .75, w: .36 };
let C, W, T;
const cast = {}, IMG = {}, dyn = {};
function wordTimes(words) {
  const norm = s => s.toLowerCase().replace(/[^a-z0-9]/g, '');
  return (w, n = 1) => { let k = 0; for (const x of words) if (norm(x.word) === norm(w) && ++k === n) return x.start; throw new Error('word not found: ' + w + ' #' + n); };
}
const loadImg = src => new Promise((res, rej) => { const im = new Image(); im.onload = () => res(im); im.onerror = rej; im.src = src; });

const KID = { bodyW: 186, limb: 15, collar: true };
export const LOOK = {
  // the buff guy: a red tank top over a V-shaped torso, thick white arms, a short crop, navy trousers
  buff: { ...KID, buff: true, collar: false, cloth: '#e8483a', bodyW: 236, height: 2.2, headW: 240, headH: 262, hairStyle: 'crop', hairColor: '#1e1410', stubble: '#4a3a4a', browW: 1.7, pants: '#2a3a6a', shoes: '#f4f4f4' },
  friend: { ...KID, cloth: '#3a9ae8', pocket: true, hairStyle: 'wild', hairColor: '#c8783a', glasses: true, pants: '#4a4038', height: 1.95 },
  granny: { ...KID, body: 'robe', cloth: '#b88ad8', scarf: '#f4c040', hairStyle: 'bun', hairColor: '#d8d8e4', glasses: true, height: 1.72 },
  kidn: { ...KID, cloth: '#f4c040', hairStyle: 'crop', hairColor: '#6a3a1e', hat: 'cap', hatColor: '#3a7ad8', height: 1.3, bodyW: 166, pants: '#3a5aa8' },
  woman: { ...KID, body: 'robe', cloth: '#2aa890', buttons: '#f4f0e6', hairStyle: 'long', hairColor: '#8a3a2a', height: 1.95 },
  man: { ...KID, cloth: '#7a5a8a', vest: '#f4c040', mustache: true, hairStyle: 'crop', hairColor: '#3a2a24', pants: '#2a2a34', height: 1.95 },
  cutter: { ...KID, cloth: '#5a4ae0', lapels: true, tie: '#f4c040', glasses: true, hairStyle: 'crop', hairColor: '#1a1a1a', pants: '#2a2a34', height: 1.92 },
  cashier: { ...KID, body: 'robe', cloth: '#e8483a', apron: true, hairStyle: 'bun', hairColor: '#3a2a24', height: 1.9 },
  shopA: { ...KID, cloth: '#3ab87a', hat: 'flatcap', hatColor: '#5a4a3a', hairStyle: 'crop', hairColor: '#8a5a2a', pants: '#4a4a5a', height: 1.9 },
  shopB: { ...KID, body: 'robe', cloth: '#ff8ab0', hairStyle: 'long', hairColor: '#2a1a14', height: 1.85 },
  sister: { ...KID, body: 'robe', cloth: '#ff7aa8', buttons: '#ffffff', hairStyle: 'long', hairColor: '#6a3a1e', height: 1.22, bodyW: 160 },
};

const POSE = {
  flex: { armL: [90, 95], armR: [90, 95], flex: 1 },
  cross: { armL: [12, -125], armR: [18, -120] },
  jar: { armL: [28, -100], armR: [30, -95] },
  lift1: { armR: [172, 0], armL: [20, 10] },
  lift2: { armR: [168, 0], armL: [168, 0] },
  phone: { armR: [28, -168], armL: [20, 10] },
  shrug: { armL: [60, 100], armR: [60, 100] },
  down: { armL: [20, 10], armR: [20, 10] },
};
// ---------------------------------------------------------------- SHOTS: [name, t, photo, view]
// view: { c: [x, y] in photo px, or a mark name ('jar', 'head', ...) with dy, z: [start, end] zoom (1 = the photo covers the frame) }
let SHOTS;
function shots() {
  return [
    ['hook', 0, 'kitchen', { c: [560, 1150], z: [1.22, 1.32] }],
    ['insert', W('jar') - .05, 'kitchen', { c: 'jar', dy: -170, z: [1.9, 2.05] }],
    ['boom', W('and') - .05, 'kitchen', { c: 'jar', dy: 120, z: [1.45, 1.3] }],
    ['flex', W('Being') - .05, 'kitchen', { c: [560, 1250], z: [1.06, 1.14] }],
    ['one', W('One') - .05, 'kitchen_door', { c: [560, 1120], z: [1.0, 1.07] }],
    ['every', W('Every') - .05, 'hall', { c: [636, 1050], z: [1.08, 1.22] }],
    ['ends', W('ends') - .05, 'kitchen_door', { c: [690, 1080], z: [1.4, 1.52] }],
    ['pickles', W('Pickles') - .05, 'hall', { c: 'front', dy: 80, z: [1.75, 1.9] }],
    ['jam', W('Jam') - .05, 'hall', { c: 'front', dy: 80, z: [1.75, 1.9] }],
    ['pb', W('Peanut') - .05, 'hall', { c: 'front', dy: 80, z: [1.75, 1.9] }],
    ['tool', W("You're") - .05, 'kitchen', { c: [600, 1200], z: [1.28, 1.4] }],
    ['two', W('Two') - .05, 'street', { c: [558, 1150], z: [1.0, 1.07] }],
    ['friend', W('Your', 2) - .05, 'street', { c: 'fhead', dy: 300, z: [1.6, 1.72] }],
    ['guess', W('Guess') - .05, 'kitchen', { c: 'head', dy: 150, z: [1.8, 1.95] }],
    ['couch', W('couch') - .2, 'street_full', { c: [640, 1380], z: [1.4, 1.6] }],
    ['onehand', W('One', 2) - .05, 'street', { c: [650, 1150], z: [1.0, 1.06] }],
    ['fridge', W('fridge') - .17, 'street_full', { c: [820, 1330], z: [1.5, 1.65] }],
    ['other', W('Other') - .05, 'street', { c: [558, 1100], z: [1.0, 1.05] }],
    ['three', W('Three') - .05, 'store', { c: [558, 1050], z: [1.0, 1.06] }],
    ['cuts', W('Someone') - .05, 'store', { c: [700, 1150], z: [1.08, 1.15] }],
    ['youjust', W('You') - .05, 'store', { c: 'head', dy: 130, z: [1.95, 2.1] }],
    ['cross', W('cross') - .05, 'store', { c: [840, 1250], z: [1.32, 1.42] }],
    ['walks', W('He', 2) - .05, 'store', { c: [558, 1100], z: [1.0, 1.05] }],
    ['quietly', W('Quietly') - .05, 'store', { c: 'chead', dy: 330, z: [1.6, 1.72] }],
    ['but', W('But') - .05, 'kitchen', { c: [560, 1250], z: [1.12, 1.18] }],
    ['spider', W('A', 3) - .05, 'floor', { c: [660, 1500], z: [1.1, 1.3] }],
    ['table', W("You're", 2) - .05, 'kitchen', { c: [580, 1020], z: [1.05, 1.13] }],
    ['scream', W('Screaming') - .05, 'kitchen', { c: 'head', dy: 120, z: [2.1, 2.3] }],
    ['sister', W('And', 2) - .05, 'kitchen', { c: [600, 1150], z: [1.0, 1.05] }],
    ['takes', W('takes') - .05, 'kitchen', { c: [660, 1000], z: [1.05, 1.1] }],
    ['send', W('Send') - .05, 'kitchen', { c: [600, 1330], z: [1.06, 1.12] }],
  ].map(([name, t, photo, view], i, a) => ({ name, t: Math.max(0, t), photo, view }));
}
const shotAt = t => { let s = SHOTS[0]; for (const x of SHOTS) if (x.t <= t) s = x; return s; };

// ---------------------------------------------------------------- SETUP
export async function setup(ctx) {
  C = ctx; W = wordTimes(ctx.words);
  DUR = Math.ceil((ctx.words[ctx.words.length - 1].end + 1.6) * FPS) / FPS;
  T = { boom: W('exploded') };
  SHOTS = shots();
  for (let i = 0; i < SHOTS.length; i++) SHOTS[i].end = i + 1 < SHOTS.length ? SHOTS[i + 1].t : DUR;
  CUTS = SHOTS.filter(s => s.t > 0).map(s => ({ t: s.t, frames: 5, zoom: .06 }));
  const base = `/stories/${NAME}/assets/`;
  await Promise.all([...['kitchen', 'kitchen_door', 'hall', 'street', 'street_full', 'store', 'floor'].map(async n => IMG[n] = await loadImg(base + 'src/' + n + '.jpg')),
    ...['fridge', 'sofa', 'honey', 'pb', 'jam', 'pickles', 'phone'].map(async n => IMG[n] = await loadImg(base + 'img/' + n + '.png'))]);
  setToonRes(2.4);
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, ctx.scene);
  const R = rngf(5);
  dyn.pickles = Array.from({ length: 9 }, (_, i) => ({ vx: (R() - .5) * 1900, vy: -900 - R() * 1500, spin: (R() - .5) * 22, s: .8 + R() * .5 }));
  dyn.shards = Array.from({ length: 16 }, () => ({ vx: (R() - .5) * 2600, vy: -500 - R() * 1700, spin: (R() - .5) * 30, s: .5 + R() * .8 }));
  dyn.drops = Array.from({ length: 26 }, () => ({ vx: (R() - .5) * 2400, vy: -300 - R() * 1800, s: .5 + R() }));
}
function rngf(seed) { let s = seed * 9301 + 49297; return () => (s = (s * 9301 + 49297) % 233280) / 233280; }

// ---------------------------------------------------------------- PER FRAME (state only; drawing is in card)
export function frame(t) { return { skip3d: true, bg: '#000' }; }

// ---------------------------------------------------------------- drawing in photo space
function actor(list, name, x, y, base, p, opt = {}) {
  const c = cast[name], L = c.look, h = base * (L.height || 1.72) / 1.95, k = h / TALL;
  c.draw({ shade: '#ece4e0', lit: -1, rim: RIM, ...p });
  const a = { c, x, y, k, flip: !!p.flip, clip: opt.clip, props: [], shadow: opt.shadow ?? 1 };
  list.push(a); return a;
}
const handP = (a, side) => { const h = a.c.hands && a.c.hands[side < 0 ? 'L' : 'R']; if (!h) return null; let hx = h[0] - CW / 2; if (a.flip) hx = -hx; return [a.x + hx * a.k, a.y - (SOLE - h[1]) * a.k]; };
const headP = (a, dy = 0) => [a.x, a.y - (SOLE - 200 - dy) * a.k];
// a prop image drawn centred at (x, y), h photo px tall (or w wide), rotated
function prop(g, name, x, y, h, rot = 0, w = null) {
  const im = IMG[name], hh = w ? w * im.height / im.width : h, ww = w || h * im.width / im.height;
  g.save(); g.translate(x, y); g.rotate(rot);
  g.shadowColor = 'rgba(20,10,0,.35)'; g.shadowBlur = hh * .08; g.shadowOffsetY = hh * .04;
  g.drawImage(im, -ww / 2, -hh / 2, ww, hh); g.restore();
  return [ww, hh];
}
function drawActor(g, a) {
  g.save();
  if (a.clip) { g.beginPath(); g.rect(...a.clip); g.clip(); }
  if (a.shadow) {
    const r = 200 * a.k, gr = g.createRadialGradient(a.x, a.y, 0, a.x, a.y, r); gr.addColorStop(0, 'rgba(40,24,10,.42)'); gr.addColorStop(.6, 'rgba(40,24,10,.2)'); gr.addColorStop(1, 'rgba(40,24,10,0)');
    g.fillStyle = gr; g.save(); g.translate(a.x, a.y); g.scale(1, .22); g.translate(-a.x, -a.y); g.beginPath(); g.arc(a.x, a.y, r, 0, 6.29); g.fill(); g.restore();
  }
  g.drawImage(a.c.c, a.x - CW / 2 * a.k, a.y - (SOLE + TOP) * a.k, CW * a.k, CH * a.k);
  for (const f of a.props) f(g);
  g.restore();
}
function pickle(g, x, y, s, rot) {
  g.save(); g.translate(x, y); g.rotate(rot); g.fillStyle = '#6a9a2a'; g.strokeStyle = '#2a3a10'; g.lineWidth = 3 * s;
  g.beginPath(); g.ellipse(0, 0, 34 * s, 14 * s, 0, 0, 6.29); g.fill(); g.stroke();
  g.fillStyle = '#a8c858'; for (let i = -2; i <= 2; i++) { g.beginPath(); g.arc(i * 11 * s, -4 * s, 2.6 * s, 0, 6.29); g.fill(); } g.restore();
}
function shard(g, x, y, s, rot) {
  g.save(); g.translate(x, y); g.rotate(rot); g.fillStyle = 'rgba(210,240,255,.75)'; g.strokeStyle = '#ffffff'; g.lineWidth = 2;
  g.beginPath(); g.moveTo(-14 * s, -10 * s); g.lineTo(18 * s, -4 * s); g.lineTo(-2 * s, 16 * s); g.closePath(); g.fill(); g.stroke(); g.restore();
}
function spider(g, x, y, s, t) {
  g.save(); g.translate(x, y); g.scale(s, s);
  g.fillStyle = 'rgba(20,10,0,.3)'; g.beginPath(); g.ellipse(0, 18, 60, 10, 0, 0, 6.29); g.fill();
  g.strokeStyle = '#141018'; g.lineCap = 'round'; g.lineWidth = 5;
  for (const sd of [-1, 1]) for (let k = 0; k < 4; k++) { const w = Math.sin(t * 14 + k * 1.7 + sd) * 4, a = (-.9 + k * .55);
    g.beginPath(); g.moveTo(0, 0); const kx = sd * (26 + k * 3), ky = -18 + k * 9 + w; g.lineTo(kx, ky + a * 8 - 10); g.lineTo(sd * (48 + k * 4), 14 + k * 3); g.stroke(); }
  g.fillStyle = '#141018'; g.beginPath(); g.ellipse(0, -2, 20, 16, 0, 0, 6.29); g.fill(); g.beginPath(); g.arc(0, -20, 11, 0, 6.29); g.fill();
  g.fillStyle = '#ffffff'; for (const sd of [-1, 1]) { g.beginPath(); g.arc(sd * 5, -23, 4.5, 0, 6.29); g.fill(); }
  g.fillStyle = '#141018'; for (const sd of [-1, 1]) { g.beginPath(); g.arc(sd * 5 + 1, -22, 2, 0, 6.29); g.fill(); }
  g.restore();
}
function puff(g, x, y, r, u) {
  if (u < 0 || u > .9) return; g.save(); g.globalAlpha = .8 * (1 - u / .9); g.fillStyle = '#ffffff';
  for (let i = 0; i < 9; i++) { const a = i * 2.4, d = r * (.4 + u * 1.2); g.beginPath(); g.arc(x + Math.cos(a) * d, y + Math.sin(a) * d * .6, r * (.35 + u * .4), 0, 6.29); g.fill(); }
  g.restore();
}

// ---------------------------------------------------------------- the picture
export function card(g, t, ctx) {
  const { W: Wd, H: Ht } = ctx;
  const sh = shotAt(t), N = sh.name, st = sh.t;
  const bl = (seed, ...sw) => blinkAt(t, seed, sw, FPS);
  const idle = (ph = 0) => ({ bob: Math.abs(Math.sin(t * 2.2 + ph)) * 3 });
  const walkP = (on, ph = 0) => on ? { bob: Math.abs(Math.sin(t * 9 + ph)) * 8, armL: [20 + Math.sin(t * 9 + ph) * 16, 10], armR: [20 - Math.sin(t * 9 + ph) * 16, 10] } : {};
  const jumpAt = (t0, h = 46) => { const u = (t - t0) / .4; return u > 0 && u < 1 ? { bob: -Math.sin(Math.PI * u) * h } : {}; };
  const shake = (a = 1) => ({ tilt: Math.sin(t * 60) * 2.5 * a, bob: Math.sin(t * 47) * 3 * a });
  const walk = (t0, t1, a, b) => { const k = ease(lin(t, t0, t1)); return [lerp(a, b, k), t > t0 && t < t1]; };
  const A = [], fx = [], M = {}; let view2 = null;             // actors, extra drawing after the actors, marks (photo px)
  const KB = 1130;                           // a man standing in the kitchen foreground
  const jarOn = (a, name, side = 1, hk = .62, rot = .05) => { const hp = handP(a, side); if (!hp) return; const h = 262 * hk * a.k; a.props.push(g2 => prop(g2, name, hp[0], hp[1] - h * .18, h, rot)); return [hp[0], hp[1] - h * .18]; };

  if (sh.photo === 'kitchen') {
    if (['hook', 'insert', 'boom', 'flex', 'guess', 'tool', 'but'].includes(N)) {
      const boom = t >= T.boom;
      let p;
      if (N === 'guess') p = { expr: t >= W('call') ? 'proud' : 'surprised', ...POSE.phone, look: .2, blink: bl(3), ...idle(), ...jumpAt(W('Guess') + .05, 20) };
      else if (N === 'flex') p = { expr: 'proud', ...POSE.flex, look: .1, blink: bl(4), ...idle(), bob: Math.abs(Math.sin(t * 6)) * 6 };
      else if (N === 'tool') p = { expr: 'neutral', look: 0, lid: .5, blink: bl(6), armL: [40, 70], armR: [40, 70], ...idle(), tilt: -4 };
      else if (N === 'but') { const weak = t >= W('weakness') - .1; p = { expr: weak ? 'worried' : 'proud', ...(weak ? { armL: [30, 20], armR: [30, 20] } : POSE.flex), look: .1, blink: bl(7), ...idle(), sweat: weak ? .7 : 0 }; }
      else if (!boom) p = { expr: 'focused', brow: 1, ...POSE.jar, look: -.1, blink: bl(1), sweat: .6, ...shake(t > .5 ? 1.4 : .7) };
      else p = { expr: 'surprised', ...POSE.shrug, look: -.2, blink: bl(2, T.boom), ...jumpAt(T.boom, 30) };
      const a = actor(A, 'buff', N === 'tool' ? 600 : 560, 1990, KB, p);
      M.head = headP(a); M.buff = [a.x, a.y];
      if (['hook', 'insert', 'boom'].includes(N)) {
        const L = handP(a, -1), R = handP(a, 1), J = L && R ? [(L[0] + R[0]) / 2, (L[1] + R[1]) / 2 - 40 * a.k] : [560, 1300];
        M.jar = J;
        if (!boom) a.props.push(g2 => prop(g2, 'pickles', J[0] + Math.sin(t * 50) * 3, J[1], 262 * .95 * a.k, Math.sin(t * 40) * .03));
        else fx.push(g2 => {
          const u = t - T.boom, G = 3200;
          for (const d of dyn.drops) { const x = J[0] + d.vx * u, y = Math.min(1990, J[1] + d.vy * u + G * u * u / 2); g2.fillStyle = 'rgba(190,210,90,.85)'; g2.beginPath(); g2.arc(x, y, 9 * d.s, 0, 6.29); g2.fill(); }
          for (const s of dyn.shards) { const x = J[0] + s.vx * u, y = Math.min(1985, J[1] + s.vy * u + G * u * u / 2); shard(g2, x, y, 2.2 * s.s, s.spin * u); }
          for (const pk of dyn.pickles) { const x = J[0] + pk.vx * u, y = Math.min(1975, J[1] + pk.vy * u + G * u * u / 2); pickle(g2, x, y, 2.4 * pk.s, y < 1975 ? pk.spin * u : 0); }
          puff(g2, J[0], J[1], 160, u * 1.3);
        });
      }
      if (N === 'guess') { const hp = handP(a, 1); if (hp) a.props.push(g2 => prop(g2, 'phone', hp[0] - 10 * a.k, hp[1] - 40 * a.k, 200 * a.k, -.25)); M.phone = hp; }
      if (N === 'but') { view2 = { c: 'head', dy: 120, z: 1.85, t0: W('weakness') + .1, d: .5 }; }
    } else if (['table', 'scream', 'sister', 'takes'].includes(N)) {
      const scared = { expr: 'surprised', armL: [150, 30], armR: [150, 30], look: .4, gazeX: .6, gazeY: .8, blink: bl(8), ...shake(N === 'scream' ? 1.8 : 1), sweat: 1, mouth: N === 'scream' ? .9 + Math.sin(t * 30) * .1 : 0 };
      const a = actor(A, 'buff', 580, 1285, 740, N === 'takes' ? { ...scared, expr: 'worried', armL: [80, 90], armR: [60, 40], mouth: 0 } : { ...scared, ...(N === 'table' ? jumpAt(st + .02, 40) : {}) }, { shadow: .6 });
      M.head = headP(a); M.buff = [a.x, a.y];
      const SP = [760, 1800];
      if (N === 'sister') {
        const [x, w] = walk(W('And', 2), W('takes') - .25, 1250, SP[0] + 170);
        actor(A, 'sister', x, 1840, 1150, { expr: 'neutral', lid: .45, look: -.3, blink: bl(9), ...walkP(w), ...(w ? {} : { armR: [60, -40], propR: 'jar', jarLid: '#3ab87a' }) });
        fx.push(g2 => spider(g2, SP[0], SP[1], 1.0, t));
      } else if (N === 'takes') {
        const [x, w] = walk(W('takes') + .1, W('outside') + .5, SP[0] + 170, 1300);
        actor(A, 'sister', x, 1840, 1150, { expr: 'smile', look: .4, gazeX: .5, blink: bl(9), ...walkP(w), armR: [80, -30], propR: 'jar', jarSpider: true, jarLid: '#3ab87a' });
      } else fx.push(g2 => spider(g2, SP[0], SP[1], 1.0, t));
      M.spider = SP;
    } else if (N === 'send') {
      actor(A, 'buff', 430, 1990, KB, { expr: 'worried', look: .3, gazeX: .5, blink: bl(8), ...POSE.flex, flex: .3, sweat: .8, ...idle(1) });
      actor(A, 'sister', 840, 1975, 1300, { expr: 'smug', look: -.3, gazeX: -.5, blink: bl(9), armL: [40, -60], armR: [40, -60], ...idle() });
    }
  } else if (sh.photo === 'kitchen_door' || sh.photo === 'hall') {
    // the neighbours queue in the hall with their jars (real jars), the front one hands hers over
    const nb = [['granny', 'pickles'], ['kidn', 'jam'], ['woman', 'pb'], ['man', 'honey']];
    const front = { pickles: 0, jam: 1, pb: 2 }[N];
    const order = front === undefined ? [0, 1, 2, 3] : [front, ...[0, 1, 2, 3].filter(i => i !== front)];
    const hall = sh.photo === 'hall';
    const slots = hall ? [[640, 1440, 820], [545, 1300, 600], [730, 1205, 450], [600, 1135, 340]] : [[715, 1338, 610], [645, 1225, 440], [785, 1160, 340], [690, 1120, 270]];
    const clip = hall ? [446, 0, 383, 1446] : [586, 0, 270, 1345];
    if (N !== 'one' || t >= W('opener')) order.forEach((ni, s) => {
      const [who, jar] = nb[ni], [x, y, h] = slots[s], handing = s === 0 && front !== undefined;
      const a = actor(A, who, x, y, h, { expr: handing ? 'smile' : 'neutral', look: .1, blink: bl(10 + ni), ...idle(ni), armR: handing ? [45, -105] : [40, -60], ...(handing ? jumpAt(st + .05, 24) : {}) }, { clip });
      jarOn(a, jar, 1, handing ? .8 : .66);
      if (s === 0) { M.front = headP(a, 120); M.fj = handP(a, 1); }
    });
    if (!hall) { const a = actor(A, 'buff', 330, 1995, KB, { expr: N === 'one' ? 'proud' : 'surprised', look: .4, gazeX: .5, blink: bl(5), ...(N === 'one' ? POSE.flex : POSE.down), ...idle() }); M.buff = [a.x, a.y]; M.head = headP(a); }
  } else if (sh.photo === 'street' || sh.photo === 'street_full') {
    if (sh.photo === 'street_full') {
      const fp = N === 'couch' ? [300, 1960] : [420, 1975];
      actor(A, 'friend', fp[0], fp[1], 1150, { expr: 'neutral', look: -.5, gazeX: .7, blink: bl(12), armR: [92, 0], flip: true, ...idle(1) });
      M.target = N === 'couch' ? [780, 1300] : [952, 1210];
    } else {
      const holdC = ['onehand', 'other'].includes(N), holdF = N === 'other';
      const fp = N === 'friend' ? [360, 1960, 1150] : N === 'other' ? [230, 1900, 860] : [330, 1900, 950];
      const fa = actor(A, 'friend', fp[0], fp[1], fp[2], { expr: N === 'other' ? 'surprised' : N === 'friend' ? 'smile' : 'neutral', look: .2, gazeX: .2, blink: bl(12),
        ...(N === 'other' ? { armL: [150, 30], armR: [150, 30], ...jumpAt(W('Other') + .1, 30) } : N === 'friend' ? { armR: [150, -20], ...jumpAt(st + .05, 20) } : { armL: [40, -60], armR: [40, -60] }), ...idle(1) });
      M.fhead = headP(fa);
      if (N !== 'friend') {
        const bp = N === 'two' ? [790, 1960, 1060] : N === 'other' ? [610, 1960, 720] : [720, 1930, 1040];
        const a = actor(A, 'buff', bp[0], bp[1], bp[2], holdF ? { expr: 'proud', ...POSE.lift2, look: .2, blink: bl(13), ...idle() } : holdC ? { expr: 'proud', ...POSE.lift1, look: .3, blink: bl(13), ...idle() } : { expr: 'smile', armL: [40, -60], armR: [40, -60], blink: bl(13), ...idle() });
        M.buff = [a.x, a.y];
        const sw = Math.sin(t * 3) * .03;
        if (holdC) { const R = handP(a, 1); if (R) a.props.push(g2 => prop(g2, 'sofa', R[0] + (holdF ? 120 : -40), R[1] - 95, 0, sw, holdF ? 560 : 760)); }
        if (holdF) { const L = handP(a, -1); if (L) a.props.push(g2 => prop(g2, 'fridge', L[0] - 60, L[1] - 190, 400, -.06 + sw)); }
        if (N === 'onehand') fx.push(g2 => puff(g2, 700, 1900, 140, (t - W('One', 2)) * 1.2));
      }
    }
  } else if (sh.photo === 'store') {
    // the queue at the till: back, b2, b1, the buff guy, the front; the cashier behind the counter
    const Q = { back: [135, 1935, 800], b2: [335, 1948, 815], b1: [545, 1960, 830], buff: [780, 1990, 900], front: [1005, 1995, 850] };
    actor(A, 'cashier', 820, 1330, 640, { expr: N === 'cross' ? 'smile' : 'neutral', look: -.4, gazeX: -.5, blink: bl(20), armL: [40, -60], armR: [50, -40], ...idle(2) }, { clip: [0, 0, PW, 1045], shadow: 0 });
    const crossed = ['cross', 'walks', 'quietly'].includes(N);
    const qb = N === 'quietly' ? Q.b1 : null;
    const ab = actor(A, 'buff', Q.buff[0], Q.buff[1], Q.buff[2], N === 'youjust' ? { expr: 'neutral', lid: .55, brow: 1, look: .3, gazeX: .5, blink: bl(21), ...POSE.down }
      : crossed ? { expr: 'focused', brow: 1, lid: .4, ...POSE.cross, look: .3, gazeX: .6, blink: bl(21), flex: .5 } : { expr: N === 'cuts' && t > W('line') ? 'surprised' : 'neutral', look: .3, gazeX: .4, blink: bl(21), ...POSE.down, ...idle() });
    M.buff = [ab.x, ab.y]; M.head = headP(ab);
    const backTaken = N === 'quietly' || (N === 'walks' && t > W('Quietly') - .3);
    actor(A, 'shopA', Q.b1[0], Q.b1[1], Q.b1[2], { expr: N === 'cuts' ? 'angry' : 'neutral', look: .3, blink: bl(22), armL: [30, -40], ...idle(1) });
    actor(A, 'shopB', Q.b2[0], Q.b2[1], Q.b2[2], { expr: N === 'cuts' ? 'surprised' : N === 'walks' ? 'smile' : 'neutral', look: .3, blink: bl(23), ...idle(2) });
    if (N === 'cuts') { const [x, w] = walk(W('Someone') + .05, W('line') + .1, 1350, Q.front[0]); const a = actor(A, 'cutter', x, Q.front[1], Q.front[2], { expr: 'smug', look: -.3, blink: bl(24), ...walkP(w), ...(w ? {} : { armL: [40, -60], armR: [40, -60] }) }); M.cutter = headP(a, 0); }
    else if (N === 'youjust' || N === 'cross') actor(A, 'cutter', Q.front[0], Q.front[1], Q.front[2], { expr: N === 'cross' ? 'worried' : 'smug', look: -.5, gazeX: -.6, blink: bl(24), sweat: N === 'cross' ? 1 : 0, armL: [40, -60], armR: [40, -60], ...(N === 'cross' ? jumpAt(W('arms') + .05, 22) : {}) });
    else if (N === 'walks' || N === 'quietly') {
      const [x, w] = N === 'walks' ? walk(W('walks') - .1, W('Quietly') - .1, Q.front[0], Q.back[0]) : [Q.back[0], false];
      const y = N === 'walks' ? lerp(Q.front[1] + 30, Q.back[1], lin(x, Q.front[0], Q.back[0])) + (w ? 40 : 0) : Q.back[1];
      const a = actor(A, 'cutter', x, w ? 2040 : y, Q.back[2], { expr: 'worried', look: .3, gazeX: .4, blink: bl(24), sweat: 1, ...walkP(w), ...(w ? {} : POSE.down) });
      M.chead = headP(a); M.cutter = headP(a, -60);
    }
  } else if (sh.photo === 'floor') {
    M.spider = [690, 1700]; fx.push(g2 => spider(g2, 690 + Math.sin(t * 2) * 10, 1700, 1.5, t));
  }

  // ---- the camera: Ken Burns between z0 and z1 over the shot, aimed at a point or a mark
  const V = sh.view, u = ease(lin(t, st, sh.end));
  const aim = (v) => { if (typeof v.c === 'string') { const m = M[v.c] || [PW / 2, PH / 2]; return [m[0], m[1] + (v.dy || 0)]; } return v.c; };
  let [cx, cy] = aim(V), z = lerp(V.z[0], V.z[1], u);
  if (view2) { const k = ease(lin(t, view2.t0 - view2.d, view2.t0)); const [x2, y2] = aim(view2); cx = lerp(cx, x2, k); cy = lerp(cy, y2, k); z = lerp(z, view2.z, k); }
  for (const [tk, amp] of [[T.boom, 1], [W('One', 2) + .1, .6], [W('Other') + .1, .6], [W('cross') + .1, .5], [W('Screaming'), .8]]) {
    const f = Math.round((t - tk) * FPS); if (f >= 0 && f < 8) { const d = (1 - f / 8) * amp * 14 * (f % 2 ? -1 : 1); cx += d; cy += d * .6; }
  }
  const s = Math.max(Wd / PW, Ht / PH) * z, hw = Wd / 2 / s, hh = Ht / 2 / s;
  cx = Math.max(hw, Math.min(PW - hw, cx)); cy = Math.max(hh, Math.min(PH - hh, cy));
  dyn.tf = { cx, cy, s, Wd, Ht }; dyn.M = M; dyn.shot = N;
  g.save(); g.setTransform(s, 0, 0, s, Wd / 2 - cx * s, Ht / 2 - cy * s);
  const blur = Math.max(0, Math.min(5, (z - 1.25) * 4)) * Wd / 1080;            // a shallow focus: the photo softens as we push in
  if (blur > .3) g.filter = `blur(${blur.toFixed(1)}px)`;
  g.drawImage(IMG[sh.photo], 0, 0, PW, PH); g.filter = 'none';
  if (sh.photo === 'street_full' || sh.photo === 'street') { g.fillStyle = 'rgba(255,240,210,.06)'; g.fillRect(0, 0, PW, PH); }
  A.sort((a, b) => a.y - b.y);
  for (const a of A) drawActor(g, a);
  for (const f of fx) f(g);
  g.restore();
}
const toScreen = p => { if (!p) return null; const { cx, cy, s, Wd, Ht } = dyn.tf; return [Wd / 2 + (p[0] - cx) * s, Ht / 2 + (p[1] - cy) * s]; };

function label(g, s, x, y, size, col, a = 1, rot = 0) {
  if (size <= 0) return;
  g.save(); g.globalAlpha = a; g.translate(x, y); g.rotate(rot); g.font = `800 ${size}px "Poppins", sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.lineJoin = 'round'; g.shadowColor = 'rgba(10,6,20,.6)'; g.shadowBlur = size * .2; g.shadowOffsetY = size * .07; g.strokeStyle = '#140c1c'; g.lineWidth = size * .14; g.strokeText(s, 0, 0); g.shadowColor = 'transparent'; g.fillStyle = col; g.fillText(s, 0, 0); g.restore();
}
function pill(g, s, x, y, size, bg, fg, k = 1) {
  if (k <= 0) return; const sc = backOut(k);
  g.save(); g.translate(x, y); g.scale(sc, sc); g.font = `800 ${size}px "Poppins", sans-serif`; const tw = g.measureText(s).width;
  g.fillStyle = bg; g.strokeStyle = '#140c1c'; g.lineWidth = size * .12; g.beginPath(); g.roundRect(-tw / 2 - size * .6, -size * .78, tw + size * 1.2, size * 1.56, size * .78); g.fill(); g.stroke();
  g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, 0, size * .05); g.restore();
}
function title(g, num, s, Wd, Ht, k, sc) {
  if (k <= 0) return;
  label(g, num, Wd / 2, Ht * .13, 150 * sc * backOut(k), '#ffd60a');
  label(g, s, Wd / 2, Ht * .13 + 128 * sc, 92 * sc * backOut(lin(k, .2, 1)), '#ffffff');
}
function viewfinder(g, Wd, Ht, sc, t, k = 1) {
  if (k <= 0) return; g.save(); g.globalAlpha = k; g.strokeStyle = '#ffffff'; g.lineWidth = 7 * sc; g.lineCap = 'round';
  const m = 70 * sc, l = 90 * sc, y0 = Ht * .08, y1 = Ht * .62;
  for (const [x, y, dx, dy] of [[m, y0, 1, 1], [Wd - m, y0, -1, 1], [m, y1, 1, -1], [Wd - m, y1, -1, -1]]) { g.beginPath(); g.moveTo(x, y + dy * l); g.lineTo(x, y); g.lineTo(x + dx * l, y); g.stroke(); }
  if (Math.floor(t * 2) % 2 === 0) { g.fillStyle = '#ff3a3a'; g.beginPath(); g.arc(m + 40 * sc, y0 + 44 * sc, 12 * sc, 0, 6.29); g.fill(); }
  g.fillStyle = '#ffffff'; g.font = `800 ${34 * sc}px Poppins`; g.textBaseline = 'middle'; g.fillText('REC', m + 62 * sc, y0 + 45 * sc); g.restore();
}
function badge(g, x, y, r, k, top, bottom, sc) {
  if (k <= 0) return; const s = backOut(k); g.save(); g.translate(x, y); g.scale(s, s);
  g.fillStyle = 'rgba(40,24,90,.85)'; g.strokeStyle = '#ffd60a'; g.lineWidth = 8 * sc;
  g.beginPath(); g.moveTo(-r, -r * .8); g.quadraticCurveTo(0, -r * 1.05, r, -r * .8); g.lineTo(r, 0); g.quadraticCurveTo(r * .8, r * .8, 0, r * 1.15); g.quadraticCurveTo(-r * .8, r * .8, -r, 0); g.closePath(); g.fill(); g.stroke();
  g.restore(); label(g, top, x, y - r * .3 * s, r * .62 * s, '#ffd60a'); label(g, bottom, x, y + r * .32 * s, r * .34 * s, '#ffffff');
}
function arrow(g, x0, y0, x1, y1, sc, k) {              // a hand-drawn yellow arrow
  if (k <= 0) return; const x = lerp(x0, x1, k), y = lerp(y0, y1, k), a = Math.atan2(y1 - y0, x1 - x0);
  g.save(); g.strokeStyle = '#ffd60a'; g.lineWidth = 10 * sc; g.lineCap = 'round'; g.shadowColor = 'rgba(0,0,0,.5)'; g.shadowBlur = 8 * sc;
  g.beginPath(); g.moveTo(x0, y0); g.lineTo(x, y); g.lineTo(x - Math.cos(a - .5) * 34 * sc, y - Math.sin(a - .5) * 34 * sc); g.moveTo(x, y); g.lineTo(x - Math.cos(a + .5) * 34 * sc, y - Math.sin(a + .5) * 34 * sc); g.stroke(); g.restore();
}
function plane2(g, x, y, s, k) {
  if (k <= 0) return; const sc = backOut(k); g.save(); g.translate(x, y); g.scale(sc, sc); g.rotate(-.25);
  g.fillStyle = '#ffffff'; g.strokeStyle = '#140c1c'; g.lineWidth = s * .08; g.lineJoin = 'round';
  g.beginPath(); g.moveTo(-s, 0); g.lineTo(s, -s * .7); g.lineTo(s * .2, s * .75); g.lineTo(-s * .05, s * .1); g.closePath(); g.fill(); g.stroke();
  g.fillStyle = '#d8dcec'; g.beginPath(); g.moveTo(-s * .05, s * .1); g.lineTo(s, -s * .7); g.lineTo(-s * .05, s * .55); g.closePath(); g.fill(); g.stroke(); g.restore();
}
function burst(g, s, x, y, sc, k, col = '#ffd60a') { if (k <= 0) return; g.save(); g.translate(x, y); g.scale(backOut(k), backOut(k)); g.fillStyle = col; g.strokeStyle = '#140c1c'; g.lineWidth = 7 * sc;
  g.beginPath(); for (let i = 0; i < 18; i++) { const a = i / 18 * 6.283, r = (i % 2 ? 70 : 140) * sc; g.lineTo(Math.cos(a) * r, Math.sin(a) * r); } g.closePath(); g.fill(); g.stroke(); g.restore();
  label(g, s, x, y, 60 * sc * backOut(k), '#ffffff'); }
function stamp(g, s, x, y, sc, k, col = '#e8323a', w = 600, rot = -.16) {
  if (k <= 0) return; const s2 = 1 + 1.5 * (1 - backOut(Math.min(1, k * 1.6))); g.save(); g.translate(x, y); g.rotate(rot); g.scale(s2, s2); g.globalAlpha = Math.min(1, k * 3);
  g.fillStyle = 'rgba(255,255,255,.85)'; g.fillRect(-w / 2 * sc, -70 * sc, w * sc, 140 * sc);
  g.strokeStyle = col; g.lineWidth = 12 * sc; g.strokeRect(-w / 2 * sc, -70 * sc, w * sc, 140 * sc); g.fillStyle = col; g.font = `800 ${84 * sc}px Poppins`; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillText(s, 0, 6 * sc); g.restore();
}
function clock(g, x, y, r, t, k) { if (k <= 0) return; const s = backOut(k); g.save(); g.translate(x, y); g.scale(s, s);
  g.fillStyle = '#ffffff'; g.strokeStyle = '#140c1c'; g.lineWidth = r * .12; g.beginPath(); g.arc(0, 0, r, 0, 6.29); g.fill(); g.stroke();
  g.lineCap = 'round'; g.lineWidth = r * .1; g.beginPath(); g.moveTo(0, 0); const a = t * 9; g.lineTo(Math.sin(a) * r * .75, -Math.cos(a) * r * .75); g.stroke();
  g.lineWidth = r * .13; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.sin(a / 12) * r * .45, -Math.cos(a / 12) * r * .45); g.stroke(); g.restore(); }
function tag(g, x, y, sc, k, t) {                 // a shop price tag on a string: "BUFF 3000 / jar opener / $0"
  if (k <= 0) return; const s = backOut(k); g.save(); g.translate(x, y); g.rotate(-.12 + Math.sin(t * 3) * .05); g.scale(s, s);
  g.strokeStyle = '#140c1c'; g.lineWidth = 5 * sc; g.beginPath(); g.moveTo(-120 * sc, -230 * sc); g.lineTo(0, -95 * sc); g.stroke();
  g.fillStyle = '#ffd60a'; g.lineWidth = 8 * sc; g.beginPath(); g.moveTo(-200 * sc, -90 * sc); g.lineTo(170 * sc, -90 * sc); g.lineTo(230 * sc, 0); g.lineTo(170 * sc, 90 * sc); g.lineTo(-200 * sc, 90 * sc); g.closePath(); g.fill(); g.stroke();
  g.fillStyle = '#140c1c'; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.font = `800 ${56 * sc}px Poppins`; g.fillText('JAR OPENER', 0, -32 * sc); g.font = `800 ${40 * sc}px Poppins`; g.fillStyle = '#e8323a'; g.fillText('3000 PRO MAX', 0, 30 * sc); g.restore();
}
function ring(g, x, y, r, sc, k, col = '#e8323a') { if (k <= 0) return; g.save(); g.strokeStyle = col; g.lineWidth = 10 * sc; g.lineCap = 'round'; g.beginPath(); g.ellipse(x, y, r * 1.15, r, -.1, -1.4, -1.4 + 6.4 * k); g.stroke(); g.restore(); }
function phoneRing(g, x, y, sc, t, k) { if (k <= 0) return; for (let i = 0; i < 3; i++) { const ph = (t * 2 + i / 3) % 1; g.save(); g.globalAlpha = (1 - ph) * k; g.strokeStyle = '#ffd60a'; g.lineWidth = 8 * sc; g.beginPath(); g.arc(x, y, (40 + ph * 120) * sc, -1.1, -.2); g.stroke(); g.restore(); } }
export function overlay(g, t, ctx) {
  const { W: Wd, H: Ht } = ctx, sc = Wd / 1080, N = dyn.shot;
  // the user (Dec 2026): one line of text only, the caption at the bottom; no titles, pills or stamps on top
  const label = () => {}, title = () => {}, pill = () => {}, stamp = () => {};
  const pop = (t0, d = .25) => backOut(lin(t, t0, t0 + d));
  const P = n => toScreen(dyn.M[n]);
  const st = SHOTS.find(s => s.name === N).t;
  switch (N) {
    case 'hook': case 'insert': label(g, 'PICKLE JAR', Wd / 2, Ht * .12, 92 * sc * pop(st), '#ffffff'); if (N === 'hook') label(g, 'vs.', Wd / 2, Ht * .12 + 90 * sc, 60 * sc * pop(.4), '#ffd60a'); if (N === 'insert') { label(g, 'vs.', Wd / 2, Ht * .12 + 90 * sc, 60 * sc, '#ffd60a'); label(g, 'MUSCLES', Wd / 2, Ht * .12 + 185 * sc, 110 * sc * pop(st), '#ffd60a'); } break;
    case 'boom': if (t >= T.boom - .02) { burst(g, 'BOOM!', Wd * .5, Ht * .52, sc * 1.3, lin(t, T.boom - .02, T.boom + .1), '#ff6a3a'); } else label(g, 'OPEN IT…', Wd / 2, Ht * .12, 90 * sc * pop(st), '#ffffff'); break;
    case 'flex': label(g, 'BEING BUFF', Wd / 2, Ht * .09, 92 * sc * pop(st), '#ffffff'); if (t >= W('3') - .05) { label(g, '3', Wd / 2, Ht * .09 + 135 * sc, 180 * sc * pop(W('3') - .05, .3), '#ffd60a'); label(g, 'SECRET ADVANTAGES', Wd / 2, Ht * .09 + 250 * sc, 72 * sc * pop(W('secret') - .05), '#ffd60a'); } break;
    case 'one': title(g, '01', 'THE HUMAN JAR OPENER', Wd, Ht, lin(t, st, st + .3), sc); break;
    case 'every': label(g, 'EVERY JAR', Wd / 2, Ht * .12, 96 * sc * pop(st), '#ffffff'); label(g, 'IN THE BUILDING', Wd / 2, Ht * .12 + 100 * sc, 70 * sc * pop(W('building') - .05), '#ffd60a'); break;
    case 'ends': label(g, 'YOUR DOOR', Wd / 2, Ht * .12, 96 * sc * pop(W('door') - .05), '#ffd60a'); break;
    case 'pickles': case 'jam': case 'pb': { const s = { pickles: ['PICKLES ✓', '#8af05a'], jam: ['JAM ✓', '#ff6a8a'], pb: ['PEANUT BUTTER ✓', '#ffb85a'] }[N]; pill(g, s[0], Wd / 2, Ht * .13, 60 * sc, s[1], '#140c1c', lin(t, st, st + .2)); burst(g, 'POP!', Wd * .78, Ht * .3, sc * .8, lin(t, st + .25, st + .35), '#ffffff'); break; }
    case 'tool': { const ph = P('head'); tag(g, ph ? ph[0] + 230 * sc : Wd * .7, ph ? ph[1] + 470 * sc : Ht * .45, sc, lin(t, W('kitchen') - .1, W('kitchen') + .15), t); label(g, 'KITCHEN TOOL', Wd / 2, Ht * .12, 90 * sc * pop(W('kitchen') - .1), '#ffffff'); break; }
    case 'two': title(g, '02', 'THE FREE MOVING TRUCK', Wd, Ht, lin(t, st, st + .3), sc); break;
    case 'friend': pill(g, '"I\'M MOVING!"', Wd / 2, Ht * .14, 56 * sc, '#ffffff', '#140c1c', lin(t, st + .05, st + .25)); break;
    case 'guess': { { const pp = P('phone'); phoneRing(g, pp ? pp[0] + 60 * sc : Wd * .68, pp ? pp[1] - 60 * sc : Ht * .3, sc, t, 1); } label(g, 'RING RING', Wd / 2, Ht * .12, 92 * sc * pop(st), '#ffd60a'); break; }
    case 'couch': { label(g, 'THE COUCH?', Wd / 2, Ht * .12, 96 * sc * pop(st), '#ffffff'); const pt = P('target'); if (pt) ring(g, pt[0], pt[1], 300 * sc, sc, lin(t, st + .1, st + .5)); break; }
    case 'onehand': pill(g, 'ONE HAND ☝', Wd / 2, Ht * .12, 64 * sc, '#ffd60a', '#140c1c', lin(t, st, st + .2)); break;
    case 'fridge': { label(g, 'THE FRIDGE?', Wd / 2, Ht * .12, 96 * sc * pop(st), '#ffffff'); const pt = P('target'); if (pt) ring(g, pt[0], pt[1], 260 * sc, sc, lin(t, st + .1, st + .5)); break; }
    case 'other': pill(g, 'OTHER HAND ✌', Wd / 2, Ht * .12, 64 * sc, '#ffd60a', '#140c1c', lin(t, st, st + .2)); break;
    case 'three': title(g, '03', 'NOBODY ARGUES', Wd, Ht, lin(t, st, st + .3), sc); break;
    case 'cuts': { const pc = P('cutter'); if (pc && t >= W('cuts') - .05) { arrow(g, Wd * .62, Ht * .15, pc[0], pc[1] - 150 * sc, sc, lin(t, W('cuts'), W('line'))); pill(g, 'LINE CUTTER', Wd / 2, Ht * .12, 46 * sc, '#e8323a', '#ffffff', lin(t, W('cuts') - .05, W('cuts') + .15)); } break; }
    case 'youjust': label(g, '…', Wd / 2, Ht * .12, 160 * sc * pop(st), '#ffffff'); break;
    case 'cross': stamp(g, 'ARMS CROSSED', Wd / 2, Ht * .6, sc, lin(t, W('arms') - .05, W('arms') + .3), '#e8323a', 720, -.08); break;
    case 'walks': label(g, 'BACK OF THE LINE →', Wd / 2, Ht * .12, 70 * sc * pop(W('back') - .1), '#ffd60a'); break;
    case 'quietly': label(g, 'quietly…', Wd / 2, Ht * .14, 64 * sc * pop(st), '#ffffff'); break;
    case 'but': if (t >= W('weakness') - .1) stamp(g, 'ONE WEAKNESS', Wd / 2, Ht * .14, sc, lin(t, W('weakness') - .1, W('weakness') + .25), '#e8323a', 740, -.06); else label(g, 'BUT…', Wd / 2, Ht * .12, 110 * sc * pop(st), '#ffffff'); break;
    case 'spider': { const ps = P('spider'); if (ps) { ring(g, ps[0], ps[1] - 20 * sc, 190 * sc, sc, lin(t, W('tiny') - .05, W('spider') + .1)); } label(g, 'A TINY SPIDER', Wd / 2, Ht * .12, 92 * sc * pop(W('tiny') - .05), '#ffffff'); break; }
    case 'table': label(g, 'ON THE TABLE', Wd / 2, Ht * .12, 90 * sc * pop(st), '#ffffff'); break;
    case 'scream': burst(g, 'AAAAH!', Wd * .5, Ht * .18, sc * 1.4, lin(t, st, st + .1), '#ff6a3a'); break;
    case 'sister': label(g, 'LITTLE SISTER', Wd / 2, Ht * .12, 92 * sc * pop(W('sister') - .05), '#ffd60a'); break;
    case 'takes': stamp(g, 'SISTER 1 : 0 BUFF', Wd / 2, Ht * .5, sc, lin(t, W('outside') - .05, W('outside') + .3), '#1a9a5a', 820, -.06); break;
    case 'send': label(g, 'SEND THIS TO', Wd / 2, Ht * .12, 64 * sc * pop(st), '#ffffff'); label(g, 'YOUR STRONGEST FRIEND', Wd / 2, Ht * .12 + 96 * sc, 80 * sc * pop(W('strongest') - .05, .3), '#ffd60a'); plane2(g, Wd * .84, Ht * .3, 64 * sc, lin(t, W('friend', 2), W('friend', 2) + .25)); break;
  }
}
