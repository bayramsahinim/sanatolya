// The paradox of choice (English) — the first illustrated "paradox" Short (the user, Dec 2026): one picture per
// sentence (assets/src, drawn by the user in Gemini; each shows exactly what the line says), a moving camera inside
// every picture (pan / push-in toward the subject), zoom-dissolve cuts, and ONLY the caption at the bottom.
// No WebGL: frame() returns skip3d and card() draws the picture under a Ken-Burns transform.
export const NAME = 'choice-en';
export const FPS = 30;
export let DUR = 51;
export const CUES = [];
export let CUTS = [];
export const CAPTION = { font: '"Poppins", "Arial Black", sans-serif', size: 60, weight: 800, stroke: .13, shadow: .25, y: .7, mode: 'phrase', maxChars: 22 };

const PW = 1438, PH = 2576;
const lin = (t, a, b) => Math.max(0, Math.min(1, (t - a) / (b - a)));
const lerp = (a, b, k) => a + (b - a) * k;
const ease = x => x * x * (3 - 2 * x);
const IMG = {};
let W, SHOTS, KICKS;
function wordTimes(words) {
  const norm = s => s.toLowerCase().replace(/[^a-z0-9]/g, '');
  return (w, n = 1) => { let k = 0; for (const x of words) if (norm(x.word) === norm(w) && ++k === n) return x.start; throw new Error('word not found: ' + w + ' #' + n); };
}
const loadImg = src => new Promise((res, rej) => { const im = new Image(); im.onload = () => res(im); im.onerror = rej; im.src = src; });

// [start word, picture, from {c:[x,y], z}, to {c, z}]  (photo px of the 1438x2576 pictures; z 1 = the picture covers the frame)
function shots() {
  const TV = [1095, 889];
  return [
    [0, '13', { c: [719, 1288], z: 1.0 }, { c: [640, 1150], z: 1.3 }],                          // HOOK: posters pour out of the TV
    [W('right') - .05, '02', { c: [430, 1080], z: 1.6 }, { c: [430, 1040], z: 1.85 }],          // right? his bored face
    [W("There's") - .05, '14', { c: [719, 1288], z: 1.05 }, { c: [722, 1100], z: 1.3 }],        // let me explain: he points at you
    [W("It's") - .05, '15', { c: [719, 1500], z: 1.3 }, { c: [719, 1288], z: 1.0 }],            // the paradox of choice: the giant aisle
    [W('In') - .05, '04', { c: [719, 1350], z: 1.0 }, { c: [719, 1550], z: 1.12 }],             // the jam table experiment
    [W('Some') - .05, '05', { c: [719, 1600], z: 1.12 }, { c: [719, 1500], z: 1.28 }],          // twenty-four flavours
    [W('Other') - .05, '06', { c: [719, 1600], z: 1.28 }, { c: [719, 1650], z: 1.12 }],         // just six
    [W('big') - .2, '05', { c: [719, 1200], z: 1.3 }, { c: [719, 1288], z: 1.05 }],             // the big table pulled in more people
    [W('But') - .05, '04', { c: [719, 1650], z: 1.75 }, { c: [719, 1620], z: 1.45 }],           // but here's the weird part
    [W('With') - .05, '07', { c: [719, 1288], z: 1.08 }, { c: [930, 1250], z: 1.35 }],          // six: they buy
    [W('With', 2) - .05, '08', { c: [719, 1500], z: 1.08 }, { c: [930, 1000], z: 1.4 }],        // twenty-four: nobody buys
    [W('Only') - .05, '09', { c: [930, 1050], z: 1.6 }, { c: [935, 920], z: 2.3 }],              // only three percent
    [W('More', 2) - .05, '05', { c: [719, 1288], z: 1.05 }, { c: [719, 1550], z: 1.3 }],         // more choices, fewer decisions
    [W('Because') - .05, '16', { c: [722, 600], z: 1.6 }, { c: [800, 1200], z: 1.05 }],         // the brain compares every jar
    [W('So') - .05, '17', { c: [719, 1288], z: 1.0 }, { c: [1000, 1350], z: 1.3 }],              // it gives up
    [W('even') - .15, '10', { c: [560, 700], z: 1.55 }, { c: [1150, 1260], z: 1.45 }],           // burger, but he eyes the pizza
    [W("That's") - .05, '02', { c: [1121, 520], z: 1.9 }, { c: [430, 1080], z: 1.55 }],         // forty minutes: the clock
    [W('end') - .2, '03', { c: [719, 1288], z: 1.05 }, { c: [400, 1080], z: 1.45 }],            // and end up watching nothing
    [W("Here's", 2) - .05, '01', { c: TV, z: 2.7 }, { c: TV, z: 2.35 }],                       // here's the twist
    [W('problem') - .2, '15', { c: [719, 1650], z: 1.55 }, { c: [719, 1550], z: 1.3 }],           // the problem isn't the options
    [W("It's", 2) - .05, '09', { c: [930, 940], z: 2.0 }, { c: [800, 1250], z: 1.55 }],         // the hunt for the perfect one
    [W('People', 3) - .05, '11', { c: [719, 1288], z: 1.05 }, { c: [660, 760], z: 1.45 }],      // good enough: happy on the bench
    [W('So', 2) - .05, '18', { c: [719, 1288], z: 1.0 }, { c: [800, 1150], z: 1.2 }],            // next time: two minutes
    [W('Pick', 2) - .05, '18', { c: [1000, 1150], z: 1.6 }, { c: [1100, 1100], z: 1.85 }],      // pick one, press play
    [W('How') - .05, '12', { c: [719, 1288], z: 1.05 }, { c: [760, 960], z: 1.35 }],             // how long did you scroll
    [W('Tell') - .05, '12', { c: [1100, 1150], z: 2.0 }, { c: [1050, 1100], z: 2.3 }],          // tell me in the comments
  ].map(([t, img, a, b]) => ({ t: Math.max(0, t), img, a, b }));
}
export async function setup(ctx) {
  W = wordTimes(ctx.words);
  DUR = Math.ceil((ctx.words[ctx.words.length - 1].end + 1.6) * FPS) / FPS;
  SHOTS = shots();
  for (let i = 1; i < SHOTS.length; i++) if (SHOTS[i].t <= SHOTS[i - 1].t) throw new Error('shot out of order: ' + i);
  for (let i = 0; i < SHOTS.length; i++) SHOTS[i].end = i + 1 < SHOTS.length ? SHOTS[i + 1].t : DUR;
  CUTS = SHOTS.filter(s => s.t > 0).map(s => ({ t: s.t, frames: 5, zoom: .06 }));
  KICKS = [[W('three'), .6], [W('gives'), .5], [W('twist'), .5]];
  await Promise.all([...new Set(SHOTS.map(s => s.img))].map(async n => IMG[n] = await loadImg(`/stories/${NAME}/assets/src/${n}.jpg`)));
}
export function frame() { return { skip3d: true, bg: '#000' }; }
export function card(g, t, ctx) {
  const { W: Wd, H: Ht } = ctx;
  let sh = SHOTS[0]; for (const s of SHOTS) if (s.t <= t) sh = s;
  const u = ease(lin(t, sh.t, sh.end));
  let cx = lerp(sh.a.c[0], sh.b.c[0], u), cy = lerp(sh.a.c[1], sh.b.c[1], u), z = lerp(sh.a.z, sh.b.z, u);
  for (const [tk, amp] of KICKS) { const f = Math.round((t - tk) * FPS); if (f >= 0 && f < 8) { const d = (1 - f / 8) * amp * 16 * (f % 2 ? -1 : 1); cx += d; cy += d * .6; } }
  const s = Math.max(Wd / PW, Ht / PH) * z, hw = Wd / 2 / s, hh = Ht / 2 / s;
  cx = Math.max(hw, Math.min(PW - hw, cx)); cy = Math.max(hh, Math.min(PH - hh, cy));
  g.save(); g.setTransform(s, 0, 0, s, Wd / 2 - cx * s, Ht / 2 - cy * s);
  g.imageSmoothingQuality = 'high';
  g.drawImage(IMG[sh.img], 0, 0, PW, PH);
  g.restore();
}
