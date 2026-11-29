// flat.js — the 2D shots of the long-form history video (no WebGL): satellite MAP, the narrator's HOST card,
// full-frame REAL paintings/photos, CHAPTER cards. Drawn straight onto the output canvas by story.overlay().
// Every element carries its own appear time (absolute seconds, usually pinned to a word).
import * as THREE from 'three';
import { Toon, PLUM, flap, blinkAt } from '/engine/src/toon.js';
import { smoother } from '/engine/src/camera.js';

const S = smoother;
const lin = (t, a, b) => Math.max(0, Math.min(1, (t - a) / (b - a)));
const backOut = x => x <= 0 ? 0 : x >= 1 ? 1 : 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2;
export const PAL = { bg: '#efe5cf', bg2: '#e4d6b8', ink: PLUM, red: '#c8283a', orange: '#f08a24', gold: '#e8b23e', teal: '#2f8f8a', blue: '#3a6ab0', purple: '#8a5ac8', green: '#4a9a4a', grey: '#8a8296', white: '#fffaf0' };
const FONT = (px, w = 800) => `${w} ${Math.round(px)}px Poppins, "Arial Black", sans-serif`;

let X;            // { W, H, env, fps, img: {key: HTMLImageElement}, terr, looks, base }
const toons2d = {}, dummy = new THREE.Scene();
function toon2d(key, slot = 0) { const id = key + '#' + slot; return toons2d[id] ||= new Toon(X.looks[key], dummy); }
export function initFlat(o) { X = o; X.blur = {}; for (const [k, im] of Object.entries(X.img)) X.blur[k] = blurred(im); }
function blurred(im) {
  const c = document.createElement('canvas'); c.width = 480; c.height = 270; const g = c.getContext('2d');
  const s = Math.max(480 / im.width, 270 / im.height); g.filter = 'blur(14px) brightness(.55) saturate(.8)';
  g.drawImage(im, (480 - im.width * s) / 2 - 20, (270 - im.height * s) / 2 - 20, im.width * s + 40, im.height * s + 40); return c;
}

// ---------------------------------------------------------------- text helpers
export function txt(g, s, x, y, { size = 60, col = PAL.white, stroke = PAL.ink, sw = .16, align = 'center', base = 'middle', w = 800, spacing = 0, alpha = 1, shadow = true } = {}) {
  g.save(); g.globalAlpha *= alpha; g.font = FONT(size, w); g.textAlign = align; g.textBaseline = base; g.lineJoin = 'round';
  if (spacing) g.letterSpacing = spacing + 'px';
  if (shadow) { g.shadowColor = 'rgba(20,10,30,.35)'; g.shadowOffsetY = size * .06; g.shadowBlur = size * .08; }
  if (stroke) { g.strokeStyle = stroke; g.lineWidth = size * sw; g.strokeText(s, x, y); }
  g.shadowColor = 'transparent'; g.fillStyle = col; g.fillText(s, x, y); g.restore();
}
function popK(t, t0, d = .35) { return backOut(lin(t, t0, t0 + d)); }

// ---------------------------------------------------------------- the narrator and other paper figures
// draw a toon (2D) with its soles at (x, y) and height h (px)
export function figure(g, key, x, y, h, p = {}, slot = 0, alpha = 1) {
  const T = toon2d(key, slot); T.draw({ lit: -1, shade: '#e2d8e4', ...p });
  const sc = h / 1000 * 1.0, cw = T.c.width / 1.5 * sc, ch = T.c.height / 1.5 * sc;
  g.save(); g.globalAlpha *= alpha; g.drawImage(T.c, x - cw / 2, y - (1000 + 160) * sc, cw, ch); g.restore();
}
export function narrator(g, t, x, y, h, p = {}) {
  const m = flap(X.env, t, 30), b = blinkAt(t, 3, [], 30);
  const gest = Math.sin(t * 1.7) * .5 + .5, talk = m > 0;
  figure(g, 'narr', x, y, h, { expr: 'smile', mouth: m, blink: b, look: .25, gazeX: .4, armL: [20 + 8 * gest, 30], armR: talk ? [60 + 25 * gest, -40 - 30 * gest] : [18, 20], bob: Math.sin(t * 3) * 3, ...p });
}

// ---------------------------------------------------------------- icons (paper cut-outs with the plum outline)
const ICON = {
  tulip(g) { g.fillStyle = '#4a9a4a'; g.beginPath(); g.roundRect(-6, -10, 12, 110, 6); g.fill(); g.stroke();
    g.beginPath(); g.ellipse(-30, 60, 14, 40, -.6, 0, 6.29); g.fill(); g.stroke();
    g.fillStyle = '#e8384a'; g.beginPath(); g.moveTo(-42, -70); g.lineTo(-24, -40); g.lineTo(0, -82); g.lineTo(24, -40); g.lineTo(42, -70); g.quadraticCurveTo(48, 0, 0, 0); g.quadraticCurveTo(-48, 0, -42, -70); g.fill(); g.stroke(); },
  heart(g) { g.fillStyle = '#e8384a'; g.beginPath(); g.moveTo(0, 40); g.bezierCurveTo(-70, -10, -40, -70, 0, -34); g.bezierCurveTo(40, -70, 70, -10, 0, 40); g.fill(); g.stroke(); },
  crown(g) { g.fillStyle = PAL.gold; g.beginPath(); g.moveTo(-60, 30); g.lineTo(-66, -40); g.lineTo(-30, -6); g.lineTo(0, -54); g.lineTo(30, -6); g.lineTo(66, -40); g.lineTo(60, 30); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = '#4ac0e8'; for (const x of [-34, 0, 34]) { g.beginPath(); g.arc(x, 12, 9, 0, 6.29); g.fill(); g.stroke(); } },
  scroll(g) { g.fillStyle = '#f1e2bd'; g.beginPath(); g.roundRect(-70, -90, 140, 180, 8); g.fill(); g.stroke();
    for (const y of [-90, 90]) { g.fillStyle = '#c99a5a'; g.beginPath(); g.roundRect(-82, y - 12, 164, 24, 12); g.fill(); g.stroke(); }
    g.strokeStyle = '#9a8a70'; g.lineWidth = 5; for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(-48, -52 + i * 22); g.lineTo(48 - (i === 5 ? 40 : 0), -52 + i * 22); g.stroke(); } },
  cannon(g) { g.fillStyle = '#c8943a'; g.beginPath(); g.moveTo(-90, -28); g.lineTo(80, -20); g.lineTo(80, 20); g.lineTo(-90, 28); g.closePath(); g.fill(); g.stroke();
    g.beginPath(); g.ellipse(80, 0, 10, 22, 0, 0, 6.29); g.fill(); g.stroke(); g.fillStyle = '#7a4a2a'; g.beginPath(); g.arc(-40, 34, 30, 0, 6.29); g.fill(); g.stroke(); },
  coins(g) { for (let i = 0; i < 5; i++) { g.fillStyle = PAL.gold; g.beginPath(); g.ellipse(0, 40 - i * 18, 46, 14, 0, 0, 6.29); g.fill(); g.stroke(); } },
  question(g) { txt(g, '?', 0, 0, { size: 200, col: PAL.red, sw: .08 }); },
  skull(g) { g.fillStyle = '#f4f0e6'; g.beginPath(); g.arc(0, -8, 44, Math.PI * .85, Math.PI * 2.15); g.lineTo(22, 46); g.lineTo(-22, 46); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = PLUM; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(s * 18, 0, 12, 14, 0, 0, 6.29); g.fill(); } },
  sword(g) { g.fillStyle = '#d8dce8'; g.beginPath(); g.moveTo(-6, -100); g.quadraticCurveTo(30, -40, 8, 40); g.lineTo(-8, 40); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = PAL.gold; g.beginPath(); g.roundRect(-34, 38, 68, 14, 6); g.fill(); g.stroke(); g.fillStyle = '#7a4a2a'; g.beginPath(); g.roundRect(-8, 52, 16, 44, 6); g.fill(); g.stroke(); },
  ship(g) { g.fillStyle = '#9a6a3a'; g.beginPath(); g.moveTo(-90, 0); g.lineTo(90, 0); g.lineTo(64, 40); g.lineTo(-64, 40); g.closePath(); g.fill(); g.stroke();
    g.beginPath(); g.moveTo(0, 0); g.lineTo(0, -110); g.stroke(); g.fillStyle = '#f4ecd8'; g.beginPath(); g.moveTo(6, -104); g.quadraticCurveTo(70, -60, 6, -12); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = PAL.red; g.beginPath(); g.moveTo(0, -110); g.lineTo(30, -100); g.lineTo(0, -92); g.fill(); },
  chain(g) { g.lineWidth = 12; for (let i = -3; i <= 3; i++) { g.strokeStyle = PLUM; g.beginPath(); g.ellipse(i * 34, 0, 22, 14, 0, 0, 6.29); g.stroke(); g.strokeStyle = '#8a8296'; g.lineWidth = 6; g.stroke(); g.lineWidth = 12; } },
  cage(g) { g.fillStyle = 'rgba(0,0,0,0)'; g.lineWidth = 8; g.strokeStyle = PLUM; g.beginPath(); g.roundRect(-70, -90, 140, 180, 10); g.stroke();
    for (let i = -2; i <= 2; i++) { g.strokeStyle = '#c8943a'; g.lineWidth = 9; g.beginPath(); g.moveTo(i * 26, -88); g.lineTo(i * 26, 88); g.stroke(); } g.strokeStyle = PLUM; g.lineWidth = 8; g.beginPath(); g.roundRect(-70, -90, 140, 180, 10); g.stroke(); },
  coffin(g) { g.fillStyle = '#6a4a3a'; g.beginPath(); g.moveTo(-26, -70); g.lineTo(26, -70); g.lineTo(40, -30); g.lineTo(24, 70); g.lineTo(-24, 70); g.lineTo(-40, -30); g.closePath(); g.fill(); g.stroke(); },
  moneybag(g) { g.fillStyle = '#c8a46a'; g.beginPath(); g.moveTo(-20, -50); g.quadraticCurveTo(-80, 40, -40, 60); g.lineTo(40, 60); g.quadraticCurveTo(80, 40, 20, -50); g.closePath(); g.fill(); g.stroke();
    g.beginPath(); g.ellipse(0, -56, 26, 10, 0, 0, 6.29); g.fill(); g.stroke(); txt(g, '$', 0, 16, { size: 64, col: PAL.ink, stroke: null, shadow: false }); },
  press(g) { g.fillStyle = '#9a6a3a'; g.beginPath(); g.roundRect(-70, -80, 20, 160, 4); g.roundRect(50, -80, 20, 160, 4); g.fill(); g.stroke(); g.beginPath(); g.roundRect(-80, -90, 160, 20, 4); g.fill(); g.stroke();
    g.fillStyle = '#8a8296'; g.beginPath(); g.roundRect(-40, -40, 80, 26, 4); g.fill(); g.stroke(); g.fillStyle = '#f4ecd8'; g.beginPath(); g.roundRect(-50, 20, 100, 50, 4); g.fill(); g.stroke(); },
  train(g) { g.fillStyle = '#3a4a6a'; g.beginPath(); g.roundRect(-90, -50, 140, 70, 8); g.fill(); g.stroke(); g.beginPath(); g.roundRect(30, -90, 40, 40, 4); g.fill(); g.stroke();
    g.fillStyle = '#f4d06a'; g.beginPath(); g.roundRect(-70, -36, 34, 24, 4); g.roundRect(-24, -36, 34, 24, 4); g.fill(); g.stroke(); g.fillStyle = PLUM; for (const x of [-60, -10, 40]) { g.beginPath(); g.arc(x, 30, 18, 0, 6.29); g.fill(); } },
  tree(g) { g.fillStyle = '#7a4a2a'; g.beginPath(); g.roundRect(-14, -20, 28, 110, 8); g.fill(); g.stroke(); g.fillStyle = '#5aaa4a'; for (const [x, y, r] of [[0, -70, 60], [-50, -40, 44], [50, -40, 44]]) { g.beginPath(); g.arc(x, y, r, 0, 6.29); g.fill(); g.stroke(); } },
  turtle(g) { g.fillStyle = '#6a9a4a'; g.beginPath(); g.ellipse(0, 0, 60, 34, 0, Math.PI, 0); g.fill(); g.stroke(); g.fillStyle = '#9ac06a'; g.beginPath(); g.arc(68, -6, 16, 0, 6.29); g.fill(); g.stroke();
    g.fillStyle = '#f4ecd8'; g.beginPath(); g.roundRect(-8, -64, 16, 32, 4); g.fill(); g.stroke(); g.fillStyle = '#ffd070'; g.beginPath(); g.ellipse(0, -74, 7, 12, 0, 0, 6.29); g.fill(); },
  door(g) { g.fillStyle = '#8a5a3a'; g.beginPath(); g.roundRect(-60, -110, 120, 220, [60, 60, 4, 4]); g.fill(); g.stroke(); g.fillStyle = PAL.gold; g.beginPath(); g.arc(34, 10, 8, 0, 6.29); g.fill(); g.stroke(); },
  globe(g) { g.fillStyle = '#4a8ad0'; g.beginPath(); g.arc(0, 0, 80, 0, 6.29); g.fill(); g.stroke(); g.fillStyle = '#6ab04a'; g.beginPath(); g.ellipse(-20, -20, 34, 24, .5, 0, 6.29); g.ellipse(30, 30, 24, 16, -.4, 0, 6.29); g.fill(); g.stroke(); },
  pot(g) { g.fillStyle = '#5a5a6a'; g.beginPath(); g.moveTo(-60, -30); g.lineTo(60, -30); g.quadraticCurveTo(70, 50, 0, 56); g.quadraticCurveTo(-70, 50, -60, -30); g.fill(); g.stroke(); g.beginPath(); g.ellipse(0, -30, 62, 12, 0, 0, 6.29); g.fill(); g.stroke(); },
  boom(g) { g.fillStyle = '#ffd040'; g.beginPath(); for (let i = 0; i < 16; i++) { const a = i / 16 * 6.283, r = i % 2 ? 50 : 100; g.lineTo(Math.cos(a) * r, Math.sin(a) * r); } g.closePath(); g.fill(); g.stroke(); },
  cake(g) { g.fillStyle = '#f4d8b0'; g.beginPath(); g.moveTo(0, 0); g.arc(0, 0, 90, Math.PI * .1, Math.PI * 1.75); g.closePath(); g.fill(); g.stroke(); g.fillStyle = '#e8708a'; g.beginPath(); g.arc(0, 0, 90, Math.PI * .1, Math.PI * 1.75); g.lineTo(0, 0); g.closePath(); g.save(); g.clip(); g.fillRect(-100, -100, 200, 34); g.restore(); },
  flagTR(g) { g.fillStyle = PAL.red; g.beginPath(); g.roundRect(-80, -50, 160, 100, 6); g.fill(); g.stroke(); g.fillStyle = '#fff'; g.beginPath(); g.arc(-12, 0, 30, 0, 6.29); g.fill(); g.fillStyle = PAL.red; g.beginPath(); g.arc(-2, 0, 24, 0, 6.29); g.fill();
    g.fillStyle = '#fff'; g.beginPath(); for (let i = 0; i < 10; i++) { const a = i / 10 * 6.283 - Math.PI / 2, r = i % 2 ? 6 : 14; g.lineTo(34 + Math.cos(a) * r, Math.sin(a) * r); } g.fill(); },
  bolt(g) { g.fillStyle = '#ffd040'; g.beginPath(); g.moveTo(10, -100); g.lineTo(-40, 10); g.lineTo(-4, 10); g.lineTo(-20, 100); g.lineTo(44, -20); g.lineTo(6, -20); g.closePath(); g.fill(); g.stroke(); },
  candle(g) { g.fillStyle = '#f4ecd8'; g.beginPath(); g.roundRect(-14, -40, 28, 100, 4); g.fill(); g.stroke(); g.fillStyle = '#ffb030'; g.beginPath(); g.ellipse(0, -58, 10, 20, 0, 0, 6.29); g.fill(); },
};
function icon(g, name, x, y, s = 1, rot = 0, alpha = 1) {
  g.save(); g.globalAlpha *= alpha; g.translate(x, y); g.rotate(rot); g.scale(s, s); g.strokeStyle = PLUM; g.lineWidth = 7; g.lineJoin = 'round'; g.lineCap = 'round'; ICON[name](g); g.restore();
}

// ---------------------------------------------------------------- framed picture (REAL inset / full)
function picture(g, key, cx, cy, h, { frame = true, k = 1, cap = null, rot = 0 } = {}) {
  const im = X.img[key]; if (!im) return;
  const w = h * im.width / im.height;
  g.save(); g.translate(cx, cy); g.rotate(rot); g.scale(k, k);
  if (frame) { g.shadowColor = 'rgba(20,10,30,.45)'; g.shadowBlur = 30; g.shadowOffsetY = 12; g.fillStyle = '#f4ecd8'; g.fillRect(-w / 2 - 14, -h / 2 - 14, w + 28, h + 28); g.shadowColor = 'transparent';
    g.strokeStyle = PLUM; g.lineWidth = 6; g.strokeRect(-w / 2 - 14, -h / 2 - 14, w + 28, h + 28); }
  g.drawImage(im, -w / 2, -h / 2, w, h);
  g.restore();
  if (cap) txt(g, cap, cx, cy + h * k / 2 + 46, { size: 30, col: PAL.ink, stroke: null, shadow: false });
}

// ---------------------------------------------------------------- HOST: narrator on paper + elements
export function drawHost(g, t, sh) {
  const { W, H } = X;
  paper(g, W, H, sh.bg);
  const nx = sh.nx ?? .2;
  for (const e of sh.el || []) drawEl(g, t, e, sh);
  if (sh.narr !== false) narrator(g, t, W * nx, H * .97, H * .78, sh.pose ? sh.pose(t) : {});
}
function paper(g, W, H, bg = PAL.bg) {
  g.fillStyle = bg; g.fillRect(0, 0, W, H);
  const r = g.createRadialGradient(W / 2, H * .45, H * .2, W / 2, H / 2, W * .75); r.addColorStop(0, 'rgba(255,255,255,.18)'); r.addColorStop(1, 'rgba(90,60,40,.22)');
  g.fillStyle = r; g.fillRect(0, 0, W, H);
}
function drawEl(g, t, e, sh) {
  const { W, H } = X; if (t < e.t || (e.out != null && t > e.out + .25)) return;
  const k = popK(t, e.t, e.d || .35), fade = e.out != null ? 1 - lin(t, e.out, e.out + .25) : 1;
  const x = W * e.x, y = H * e.y;
  g.save(); g.globalAlpha = fade;
  const wob = e.wob ? Math.sin(t * 3 + e.x * 9) * e.wob : 0;
  switch (e.type) {
    case 'stamp': { g.translate(x, y); g.rotate((e.rot ?? -.06) + wob); g.scale(k, k); txt(g, e.text, 0, 0, { size: e.size || 120, col: e.col || PAL.red, sw: .12, spacing: e.spacing || 0 }); break; }
    case 'text': { const a = lin(t, e.t, e.t + .3); txt(g, e.text, x, y, { size: e.size || 54, col: e.col || PAL.ink, stroke: e.stroke ?? null, shadow: false, alpha: a, align: e.align || 'center' }); break; }
    case 'icon': icon(g, e.name, x, y, (e.s || 1) * k * (H / 1080), (e.rot || 0) + wob); break;
    case 'icons': { const n = e.n, cols = e.cols || n; for (let i = 0; i < n; i++) { const ki = popK(t, e.t + i * (e.stagger ?? .05), .3); if (ki <= 0) continue;
      icon(g, e.name, W * (e.x + (i % cols) * e.dx), H * (e.y + Math.floor(i / cols) * (e.dy || 0)), (e.s || 1) * ki * (H / 1080), 0, i < (e.dim ?? 0) ? .35 : 1); } break; }
    case 'count': { const v = Math.round((e.from || 0) + ((e.to) - (e.from || 0)) * S(lin(t, e.t, e.t + (e.dur || 1.2)))); g.translate(x, y); g.scale(k, k);
      if (e.icon) icon(g, e.icon, -((e.size || 130) * .5 * String(v).length * .55) - 70, 0, .9 * (H / 1080));
      txt(g, (e.pre || '') + v.toLocaleString('en-US') + (e.post || ''), 0, 0, { size: e.size || 130, col: e.col || PAL.ink, stroke: e.stroke ?? PAL.white, sw: .1 });
      if (e.label) txt(g, e.label, 0, (e.size || 130) * .75, { size: 40, col: PAL.ink, stroke: null, shadow: false }); break; }
    case 'img': picture(g, e.key, x, y, H * (e.h || .55), { k, cap: e.cap, rot: e.rot || 0 }); break;
    case 'fig': { const yy = y + (1 - k) * H * .2; figure(g, e.look, x, yy, H * (e.h || .5), { blink: blinkAt(t, e.seed || 5, [], 30), ...(typeof e.p === 'function' ? e.p(t) : e.p || {}) }, e.slot || 0, Math.min(1, k * 1.5)); if (e.name) txt(g, e.name, x, y + 44, { size: 34, col: PAL.ink, stroke: null, shadow: false, alpha: k }); break; }
    case 'card': { g.translate(x, y); g.rotate(e.rot || 0); g.scale(k, k); const w = W * (e.w || .26), h = H * (e.h || .5);
      g.shadowColor = 'rgba(20,10,30,.3)'; g.shadowBlur = 20; g.shadowOffsetY = 8; g.fillStyle = e.fill || '#f8f0dc'; g.beginPath(); g.roundRect(-w / 2, -h / 2, w, h, 16); g.fill(); g.shadowColor = 'transparent'; g.strokeStyle = PLUM; g.lineWidth = 6; g.stroke();
      if (e.title) txt(g, e.title, 0, -h / 2 + 50, { size: e.ts || 44, col: e.tcol || PAL.ink, stroke: null, shadow: false });
      (e.lines || []).forEach((l, i) => { if (t < (e.lt ? e.lt[i] : e.t)) return; txt(g, l, -w / 2 + 34, -h / 2 + 120 + i * 58, { size: e.ls || 36, col: PAL.ink, stroke: null, shadow: false, align: 'left' }); });
      if (e.icon) icon(g, e.icon, 0, e.iy ?? 30, e.is || 1); break; }
    case 'arrow': { const a = S(lin(t, e.t, e.t + .4)); const [x0, y0, x1, y1] = e.p.map((v, i) => v * (i % 2 ? H : W)); const xe = x0 + (x1 - x0) * a, ye = y0 + (y1 - y0) * a;
      g.strokeStyle = e.col || PAL.red; g.lineWidth = 14; g.lineCap = 'round'; g.beginPath(); g.moveTo(x0, y0); g.lineTo(xe, ye); g.stroke();
      if (a > .9) { const an = Math.atan2(y1 - y0, x1 - x0); g.fillStyle = e.col || PAL.red; g.beginPath(); g.moveTo(xe + Math.cos(an) * 20, ye + Math.sin(an) * 20); g.lineTo(xe + Math.cos(an + 2.5) * 40, ye + Math.sin(an + 2.5) * 40); g.lineTo(xe + Math.cos(an - 2.5) * 40, ye + Math.sin(an - 2.5) * 40); g.fill(); } break; }
    case 'cross': { const a = S(lin(t, e.t, e.t + .3)); g.strokeStyle = PAL.red; g.lineWidth = 18; g.lineCap = 'round'; const r = H * (e.r || .2);
      g.beginPath(); g.moveTo(x - r, y - r); g.lineTo(x - r + 2 * r * a, y - r + 2 * r * a); g.stroke(); if (a >= 1) { const b = S(lin(t, e.t + .3, e.t + .55)); g.beginPath(); g.moveTo(x + r, y - r); g.lineTo(x + r - 2 * r * b, y - r + 2 * r * b); g.stroke(); } break; }
    case 'bar': { const a = S(lin(t, e.t, e.t + (e.dur || 1))); const w = W * e.w, h = H * (e.h || .06); g.fillStyle = '#d8ccb0'; g.beginPath(); g.roundRect(x, y, w, h, h / 2); g.fill(); g.strokeStyle = PLUM; g.lineWidth = 6; g.stroke();
      g.fillStyle = e.col || PAL.red; g.beginPath(); g.roundRect(x, y, Math.max(h, w * a * (e.v ?? 1)), h, h / 2); g.fill(); g.stroke(); break; }
    case 'bubble': { g.translate(x, y); g.scale(k, k); g.font = FONT(e.size || 40); const w = g.measureText(e.text).width + 60, h = (e.size || 40) * 1.9;
      g.fillStyle = '#fffaf0'; g.strokeStyle = PLUM; g.lineWidth = 6; g.beginPath(); g.roundRect(-w / 2, -h / 2, w, h, h / 2); g.fill(); g.stroke();
      g.beginPath(); g.moveTo(-w * .2, h / 2 - 3); g.lineTo(-w * .3, h / 2 + 30); g.lineTo(-w * .05, h / 2 - 3); g.fill(); g.stroke(); txt(g, e.text, 0, 2, { size: e.size || 40, col: PAL.ink, stroke: null, shadow: false }); break; }
    case 'dark': { g.fillStyle = `rgba(16,10,24,${.92 * S(lin(t, e.t, e.t + (e.dur || .6)))})`; g.fillRect(0, 0, W, H); break; }
    case 'draw': e.fn(g, t, W, H); break;
  }
  g.restore();
}

export function drawEls(g, t, els) { for (const e of els || []) drawEl(g, t, e, {}); }
export { picture };

// ---------------------------------------------------------------- REAL: a painting/photo, full frame with a blurred surround
export function drawReal(g, t, sh) {
  const { W, H } = X, im = X.img[sh.key];
  g.fillStyle = '#1a1420'; g.fillRect(0, 0, W, H);
  if (!im) { txt(g, sh.cap || sh.key, W / 2, H / 2, { size: 50 }); return; }
  g.drawImage(X.blur[sh.key], 0, 0, W, H);
  const u = lin(t, sh.t0, sh.t1), z = (sh.z0 ?? 1) + ((sh.z1 ?? 1.08) - (sh.z0 ?? 1)) * u;
  const fit = Math.min(W * (sh.fill ? 1.0 : .9) / im.width, H * (sh.fill ? 1.0 : .88) / im.height) * (sh.fill ? Math.max(W / im.width, H / im.height) / Math.min(W / im.width, H / im.height) : 1);
  const w = im.width * fit * z, h = im.height * fit * z, fx = sh.fx ?? .5, fy = sh.fy ?? .5;
  const cx = W / 2 + (.5 - fx) * (w - W * .9) * u * .4, cy = H / 2 + (.5 - fy) * (h - H * .88) * u * .4;
  g.save(); g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 40; g.drawImage(im, cx - w / 2, cy - h / 2, w, h); g.restore();
  if (sh.cap) { const a = lin(t, sh.t0 + .3, sh.t0 + .7); g.save(); g.globalAlpha = a; g.font = FONT(30, 800); const tw = g.measureText(sh.cap).width;
    g.fillStyle = 'rgba(24,16,32,.78)'; g.beginPath(); g.roundRect(40, H - 104, tw + 48, 60, 12); g.fill(); g.fillStyle = PAL.gold; g.fillRect(40, H - 104, 8, 60);
    txt(g, sh.cap, 72, H - 74, { size: 30, col: '#fff6e0', stroke: null, align: 'left', shadow: false }); g.restore(); }
}

// ---------------------------------------------------------------- MAP
const MB = { L: -15, R: 65, T: 58, B: 8 };       // the base image's extent (equirectangular)
function viewAt(sh, t) {
  // sh.v: [lon, lat, width°]; sh.moves: [[t, [lon, lat, w], dur]]; sh.from: previous map view (glide in over sh.glide s)
  let v = sh.from && sh.glide ? lerpV(sh.from, sh.v, S(lin(t, sh.t0, sh.t0 + sh.glide))) : sh.v;
  for (const [tm, v2, d] of sh.moves || []) if (t > tm) v = lerpV(v, v2, S(lin(t, tm, tm + (d || 1.2))));
  const creep = 1 - .035 * lin(t, sh.t0, sh.t1);            // the map never stands still: a slow push in
  return [v[0], v[1], v[2] * creep];
}
const lerpV = (a, b, k) => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, Math.exp(Math.log(a[2]) + (Math.log(b[2]) - Math.log(a[2])) * k)];
export function mapView(sh, t) { return viewAt(sh, t); }
export function drawMap(g, t, sh) {
  const { W, H, base } = X;
  const [lon, lat, wd] = viewAt(sh, t), hd = wd * H / W;
  const ppd = base.width / (MB.R - MB.L);
  const sx = (lon - wd / 2 - MB.L) * ppd, sy = (MB.T - (lat + hd / 2)) * ppd;
  g.fillStyle = '#0a2a5c'; g.fillRect(0, 0, W, H);
  g.imageSmoothingQuality = 'high';
  g.drawImage(base, sx, sy, wd * ppd, hd * ppd, 0, 0, W, H);
  const P = ([lo, la]) => [(lo - (lon - wd / 2)) / wd * W, ((lat + hd / 2) - la) / hd * H];
  const ppx = W / wd;                                        // pixels per degree on screen
  // territories
  for (const L of sh.terr || []) {
    if (t < L.t) continue;
    let a = S(lin(t, L.t, L.t + (L.d || .8))); if (L.out != null) a *= 1 - S(lin(t, L.out, L.out + (L.od || .8)));
    if (a <= 0) continue;
    const polys = L.polys || X.terr[L.y] || [];
    g.save(); g.globalAlpha = a;
    if (L.grow) { const c = P(L.grow); g.beginPath(); g.arc(c[0], c[1], Math.max(1, a * W * 1.3), 0, 6.29); g.clip(); g.globalAlpha = 1; }
    g.beginPath(); for (const ring of polys) ring.forEach((p, i) => { const [x, y] = P(p); i ? g.lineTo(x, y) : g.moveTo(x, y); });
    g.fillStyle = L.fill || 'rgba(240,138,36,.5)'; g.fill('evenodd');
    g.lineJoin = 'round'; g.strokeStyle = 'rgba(40,16,8,.55)'; g.lineWidth = 7; g.stroke(); g.strokeStyle = L.line || '#ffd28a'; g.lineWidth = 3; g.stroke();
    if (L.pulse) { g.globalAlpha = a * (.25 + .25 * Math.sin(t * 5)); g.fillStyle = L.line || '#ffd28a'; g.fill('evenodd'); }
    g.restore();
  }
  // circles (small realms, sieges)
  for (const c of sh.rings || []) { if (t < c.t) continue; const k = popK(t, c.t, .45), [x, y] = P(c.p); g.save(); g.globalAlpha = c.out != null ? 1 - lin(t, c.out, c.out + .4) : 1;
    g.fillStyle = c.fill || 'rgba(240,138,36,.55)'; g.strokeStyle = c.line || '#ffd28a'; g.lineWidth = 4; g.beginPath(); g.arc(x, y, c.r * ppx * k, 0, 6.29); g.fill(); g.stroke(); g.restore(); }
  // arrows (routes)
  for (const A of sh.arrows || []) {
    if (t < A.t) continue; const a = S(lin(t, A.t, A.t + (A.d || 1.2))), pts = A.pts.map(P);
    let len = 0; const seg = []; for (let i = 1; i < pts.length; i++) { const l = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); seg.push(l); len += l; }
    let rem = len * a, end = pts[0], ang = 0;
    g.save(); g.lineCap = 'round'; g.lineJoin = 'round';
    for (const pass of [0, 1]) { g.strokeStyle = pass ? (A.col || '#ffffff') : 'rgba(20,10,30,.55)'; g.lineWidth = (A.w || 8) + (pass ? 0 : 6); if (A.dash) g.setLineDash(A.dash); g.beginPath(); g.moveTo(...pts[0]); rem = len * a;
      for (let i = 1; i < pts.length && rem > 0; i++) { const f = Math.min(1, rem / seg[i - 1]); const x = pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f, y = pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f; g.lineTo(x, y); end = [x, y]; ang = Math.atan2(pts[i][1] - pts[i - 1][1], pts[i][0] - pts[i - 1][0]); rem -= seg[i - 1]; }
      g.stroke(); g.setLineDash([]); }
    if (a > .05 && !A.noHead) { const s = (A.w || 8) * 2.6; g.fillStyle = A.col || '#ffffff'; g.strokeStyle = 'rgba(20,10,30,.6)'; g.lineWidth = 3; g.beginPath(); g.moveTo(end[0] + Math.cos(ang) * s, end[1] + Math.sin(ang) * s); g.lineTo(end[0] + Math.cos(ang + 2.4) * s, end[1] + Math.sin(ang + 2.4) * s); g.lineTo(end[0] + Math.cos(ang - 2.4) * s, end[1] + Math.sin(ang - 2.4) * s); g.closePath(); g.fill(); g.stroke(); }
    g.restore();
  }
  // big region labels
  for (const Lb of sh.labels || []) { if (t < Lb.t || (Lb.out != null && t > Lb.out + .3)) continue; const a = lin(t, Lb.t, Lb.t + .5) * (Lb.out != null ? 1 - lin(t, Lb.out, Lb.out + .3) : 1); const [x, y] = P(Lb.p);
    txt(g, Lb.text, x, y, { size: Lb.size || 46, col: Lb.col || '#fff6e0', sw: .14, spacing: Lb.spacing ?? 6, alpha: a }); }
  // pins and battles
  for (const p of sh.pins || []) { if (t < p.t) continue; const k = popK(t, p.t, .4), [x, y] = P(p.p); g.save(); g.globalAlpha = p.out != null ? 1 - lin(t, p.out, p.out + .3) : 1;
    if (p.battle) { g.translate(x, y); g.scale(k, k); icon(g, 'sword', -10, 0, .38, -.6); icon(g, 'sword', 10, 0, .38, .6); g.setTransform(1, 0, 0, 1, 0, 0); }
    else { g.fillStyle = p.col || PAL.red; g.strokeStyle = '#fff'; g.lineWidth = 5; g.beginPath(); g.arc(x, y - 30 * k, 16 * k, 0, 6.29); g.fill(); g.stroke(); g.beginPath(); g.moveTo(x - 10 * k, y - 22 * k); g.lineTo(x, y); g.lineTo(x + 10 * k, y - 22 * k); g.fill(); }
    if (p.text) txt(g, p.text, x + (p.dx ?? 0), y + (p.dy ?? (p.battle ? 62 : 36)), { size: p.size || 38, col: '#ffffff', sw: .16, alpha: k });
    if (p.sub) txt(g, p.sub, x + (p.dx ?? 0), y + (p.dy ?? (p.battle ? 62 : 36)) + 40, { size: 28, col: '#ffe0a0', sw: .16, alpha: k });
    g.restore(); }
  for (const e of sh.el || []) drawEl(g, t, e, sh);
  if (sh.year) { const a = lin(t, sh.t0, sh.t0 + .4); g.save(); g.globalAlpha = a; g.fillStyle = 'rgba(24,16,32,.72)'; g.beginPath(); g.roundRect(40, 36, 230, 84, 16); g.fill();
    txt(g, typeof sh.year === 'function' ? sh.year(t) : sh.year, 155, 80, { size: 52, col: PAL.gold, stroke: null }); g.restore(); }
  if (sh.narr !== false) { g.save(); narrator(g, t, W * .9, H * 1.02, H * .52, { look: -.35, gazeX: -.6 }); g.restore(); }
}

// ---------------------------------------------------------------- CHAPTER card
const YEARS = ['', 'c. 1300', '1354 – 1400', '1402 – 1413', '1453', '1453 – 1603', '1520 – 1566', '1603 – 1651', '1683 – 1730', '1800s', '1914 – 1920', '1922 – 1924'];
export function drawCard(g, t, ch, t0, d) {
  const { W, H } = X, k = popK(t, t0 + .05, .4), out = lin(t, t0 + d - .2, t0 + d);
  g.fillStyle = '#2a1a2c'; g.fillRect(0, 0, W, H);
  const r = g.createRadialGradient(W / 2, H / 2, 50, W / 2, H / 2, W * .7); r.addColorStop(0, 'rgba(120,60,60,.5)'); r.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = r; g.fillRect(0, 0, W, H);
  g.save(); g.globalAlpha = 1 - out; g.translate(W / 2, H / 2); g.scale(k, k);
  const pw = W * .6, ph = H * .5;
  g.fillStyle = '#f1e2bd'; g.shadowColor = 'rgba(0,0,0,.5)'; g.shadowBlur = 40; g.beginPath(); g.roundRect(-pw / 2, -ph / 2, pw, ph, 18); g.fill(); g.shadowColor = 'transparent'; g.strokeStyle = PLUM; g.lineWidth = 8; g.stroke();
  for (const y of [-ph / 2, ph / 2]) { g.fillStyle = '#c99a5a'; g.beginPath(); g.roundRect(-pw / 2 - 30, y - 22, pw + 60, 44, 22); g.fill(); g.stroke(); }
  for (let i = 1; i <= 11; i++) { const x = (i - 6) * pw * .075, y = -ph * .26, on = i === ch.n, done = i < ch.n;
    g.fillStyle = on ? PAL.red : done ? PAL.gold : '#e4d2a8'; g.beginPath(); g.arc(x, y, on ? 26 : 18, 0, 6.29); g.fill(); g.lineWidth = 5; g.stroke();
    if (on) txt(g, String(i), x, y + 2, { size: 30, col: '#fff', stroke: null, shadow: false }); }
  txt(g, ch.title.toUpperCase(), 0, ph * .03, { size: Math.min(78, pw * 1.5 / ch.title.length), col: PAL.ink, stroke: null, shadow: false, spacing: 2 });
  txt(g, YEARS[ch.n] || '', 0, ph * .25, { size: 42, col: PAL.red, stroke: null, shadow: false, spacing: 4 });
  g.restore();
}
