// cards.js — flat explainer cards drawn with Canvas 2D (no WebGL), in the reference style: a blueprint sheet whose
// lines draw themselves on, dimension arrows, hand-lettered notes. Use from a story's flat(g, t, ctx, look) when
// frame() returns { skip3d: true }.

// blueprint paper: deep blue, a fine grid and a heavier grid, a white border with a title block, a vignette
export function blueprintPaper(g, W, H, { title = '', sub = '', drift = 0 } = {}) {
  g.save();
  const bg = g.createRadialGradient(W / 2, H * .45, H * .1, W / 2, H * .5, H * .75); bg.addColorStop(0, '#1f5fae'); bg.addColorStop(1, '#0f3772');
  g.fillStyle = bg; g.fillRect(0, 0, W, H);
  const s = W / 1080, step = 27 * s;
  for (const [k, a, lw] of [[1, .12, 1], [5, .22, 2]]) {
    g.strokeStyle = `rgba(220,236,255,${a})`; g.lineWidth = lw * s; g.beginPath();
    for (let x = (drift % (step * k)) - step * k; x < W; x += step * k) { g.moveTo(x, 0); g.lineTo(x, H); }
    for (let y = 0; y < H; y += step * k) { g.moveTo(0, y); g.lineTo(W, y); }
    g.stroke();
  }
  g.strokeStyle = 'rgba(235,245,255,.9)'; g.lineWidth = 5 * s; g.strokeRect(40 * s, 40 * s, W - 80 * s, H - 80 * s);
  g.lineWidth = 2 * s; g.strokeRect(54 * s, 54 * s, W - 108 * s, H - 108 * s);
  if (title) {
    const bx = W - 520 * s, by = H - 230 * s; g.strokeRect(bx, by, 466 * s, 176 * s); g.beginPath(); g.moveTo(bx, by + 92 * s); g.lineTo(bx + 466 * s, by + 92 * s); g.stroke();
    g.fillStyle = 'rgba(240,248,255,.95)'; g.font = `900 ${46 * s}px Nunito, sans-serif`; g.textAlign = 'left'; g.textBaseline = 'middle';
    g.fillText(title, bx + 22 * s, by + 48 * s); g.font = `700 ${30 * s}px Nunito, sans-serif`; g.fillText(sub, bx + 22 * s, by + 134 * s);
  }
  const v = g.createRadialGradient(W / 2, H / 2, H * .35, W / 2, H / 2, H * .8); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,10,30,.45)');
  g.fillStyle = v; g.fillRect(0, 0, W, H);
  g.restore();
}
// a polyline drawn on up to k (0..1) of its length; returns the point at the pen
export function penLine(g, pts, k, { color = 'rgba(240,248,255,.95)', width = 5, dash = null } = {}) {
  const seg = []; let L = 0; for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); seg.push(d); L += d; }
  let left = Math.max(0, Math.min(1, k)) * L, pen = pts[0];
  g.save(); g.strokeStyle = color; g.lineWidth = width; g.lineCap = 'round'; g.lineJoin = 'round'; if (dash) g.setLineDash(dash);
  g.beginPath(); g.moveTo(...pts[0]);
  for (let i = 1; i < pts.length && left > 0; i++) { const f = Math.min(1, left / seg[i - 1]); pen = [pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f]; g.lineTo(...pen); left -= seg[i - 1]; }
  g.stroke(); g.restore(); return pen;
}
export const penRect = (g, x, y, w, h, k, o) => penLine(g, [[x, y], [x + w, y], [x + w, y + h], [x, y + h], [x, y]], k, o);
// a dimension line with arrow heads and a label in the middle
export function dimension(g, a, b, label, k = 1, { color = 'rgba(240,248,255,.9)', size = 34 } = {}) {
  if (k <= 0) return; g.save(); g.globalAlpha = Math.min(1, k * 1.5); g.strokeStyle = color; g.fillStyle = color; g.lineWidth = 3;
  g.beginPath(); g.moveTo(...a); g.lineTo(...b); g.stroke();
  const ang = Math.atan2(b[1] - a[1], b[0] - a[0]);
  for (const [p, d] of [[a, 1], [b, -1]]) { g.beginPath(); g.moveTo(...p); g.lineTo(p[0] + d * 22 * Math.cos(ang - .35), p[1] + d * 22 * Math.sin(ang - .35)); g.lineTo(p[0] + d * 22 * Math.cos(ang + .35), p[1] + d * 22 * Math.sin(ang + .35)); g.fill(); }
  if (label) { g.font = `800 ${size}px Nunito, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'bottom'; g.save(); g.translate((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 8); g.rotate(Math.abs(ang) > 1.2 && Math.abs(ang) < 1.9 ? -Math.PI / 2 : 0); g.fillText(label, 0, 0); g.restore(); }
  g.restore();
}
// a hand-lettered note that pops in (scale overshoot) at time k
export function note(g, text, x, y, k, { size = 44, color = '#fff6c8', rot = -.04 } = {}) {
  if (k <= 0) return; const s = k < 1 ? 1 + Math.sin(k * Math.PI) * .25 : 1;
  g.save(); g.translate(x, y); g.rotate(rot); g.scale(s * Math.min(1, k * 3), s * Math.min(1, k * 3));
  g.font = `900 ${size}px Nunito, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round';
  g.strokeStyle = '#0f3772'; g.lineWidth = size * .22; g.strokeText(text, 0, 0); g.fillStyle = color; g.fillText(text, 0, 0); g.restore();
}
