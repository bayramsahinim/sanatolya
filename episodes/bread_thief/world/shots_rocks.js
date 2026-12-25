
// ---------------------------------------------------------------- the rocks: where every stone is.  k(i) -> { d: offset, r: turn, gone }
const rocks = (fn, t) => { M.R.forEach((q, i) => { const o = fn ? fn(i, q, t) : null, d = o ? o.d : [0, 0, 0], r = o ? o.r : 0; q.m.visible = true; q.m.position.set(q.p[0] + d[0], q.p[1] + d[1], q.p[2] + d[2]); q.m.rotation.set(q.r[0] + r, q.r[1], q.r[2] + r * .4); }); };
