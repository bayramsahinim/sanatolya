// audit.js — looks for animation errors without drawing: a planted foot that slides, a foot in the ground, a hand that does not reach, parts of
// two bodies inside each other, a thing or a body that jumps between two frames, the camera inside something.  window.audit(from, to) -> list
import { THREE } from '../../ghast_cat/world/kit.js';
import { V, U } from './rig.js';
const inv = new THREE.Matrix4(), p = V();
// oriented boxes: [name, object, centre, half size] in the object's own units
const boxesOf = (n, a) => [[n + '.head', a.head, [0, 4, 0], [4, 4, 4]], [n + '.chest', a.chest, [0, -5, 0], [4, 5, 2]]];
const pointsOf = (n, a) => { const L = []; for (const [s, l] of [['handR', a.aR], ['handL', a.aL]]) for (const [y, k] of [[.8, ''], [4.5, '.fore']]) L.push([n + '.' + s + k, l.end, [0, y, 0]]); for (const x of [-3, 0, 3]) for (const y of [1, 4, 7]) L.push([n + '.face', a.head, [x, y, 3.4]]); for (const [s, l] of [['footR', a.lR], ['footL', a.lL]]) L.push([n + '.' + s, l.end, [0, 1, 0]]); return L; };
const depth = (box, pt) => { inv.copy(box[1].matrixWorld).invert(); p.copy(pt).applyMatrix4(inv); const d = [0, 1, 2].map(i => box[3][i] - Math.abs(p.getComponent(i) - box[2][i])); return Math.min(...d); };
export function audit({ from, to, frame, LIST, people, A, scene }) { const out = [], prev = {}; let ps = null; const say = (t, s, k, v) => out.push([+t.toFixed(2), s, k, +v.toFixed(2)]);
  for (let n = Math.ceil(from * 30); n < to * 30 - .01; n++) { const t = n / 30, s = LIST.findLast(x => t >= x[1] - 1e-5), v = frame(t, s); scene.updateMatrixWorld(true); const cut = s[0] !== ps; ps = s[0]; if (cut) for (const k in prev) delete prev[k]; const act = Object.entries(people).filter(([, a]) => a.root.visible), ok = v.ok || [], skip = (a, b) => ok.some(([x, y]) => (a.startsWith(x) && b.startsWith(y)) || (a.startsWith(y) && b.startsWith(x)));
    const B = [], P = []; for (const [k, a] of act) { B.push(...boxesOf(k, a)); P.push(...pointsOf(k, a)); }
    for (const q of P) { q.w = q[1].localToWorld(V(...q[2])); const own = q[0].split('.')[0], limb = /hand|foot|paw/.test(q[0]); for (const b of B) { const bo = b[0].split('.')[0]; if (bo === own && !(limb && /hand/.test(q[0]) && !/fore/.test(q[0]) && b[0].endsWith('head')) && !(/hand[RL]$/.test(q[0]) && b[0].endsWith('chest'))) continue; if (skip(q[0], b[0])) continue; const d = depth(b, q.w); if (d > .75) say(t, s[0], `${q[0]} in ${b[0]}`, d); } }
    // feet
    for (const [k, a] of act) for (const [n2, L] of [['footR', a.lR], ['footL', a.lL]]) { const c = [[-1.6, 1.8], [1.6, 1.8], [0, -1.8], [0, 1.8]].map(([x, z]) => L.end.localToWorld(V(x, 0, z))), y = Math.min(...c.map(q => q.y)), m = L.end.getWorldPosition(V()), h = y; if (h < -.07) say(t, s[0], `${k}.${n2} in the ground`, -h); const id = k + n2, o = prev[id]; if (o && h < .045 && o.h < .045 && !v.slide) { const sp = Math.hypot(m.x - o.x, m.z - o.z) * 30; if (sp > .35) say(t, s[0], `${k}.${n2} slides`, sp); } prev[id] = { x: m.x, z: m.z, h }; }
    // jumps: more than a fast arm can do in one frame
    const J = (id, w, lim) => { const o = prev['j' + id]; if (o && w.distanceTo(o) > lim) say(t, s[0], `${id} jumps`, w.distanceTo(o)); prev['j' + id] = w.clone(); }; for (const [k, a] of act) { J(k + '.head', a.headW(), .32); J(k + '.handR', a.hand('R'), .5); J(k + '.handL', a.hand('L'), .5); } for (const k in A) { if (A[k].visible) J('thing.' + k, A[k].position.clone(), .5); else delete prev['jthing.' + k]; }
    // the camera must not sit inside anybody
    const c = V(...v.p); for (const b of B) { const d = depth(b, c); if (d > -1.5) say(t, s[0], `camera at ${b[0]}`, d); } if (v.reach) for (const [k, side, w] of v.reach) { const d = people[k].hand(side).distanceTo(V(...w)); if (d > .07) say(t, s[0], `${k}.${side} does not reach`, d); } }
  // put runs together
  const G = new Map(); for (const [t, s, k, v] of out) { const id = s + ' | ' + k, o = G.get(id); if (!o) G.set(id, [t, t, v, 1]); else { o[1] = t; o[2] = Math.max(o[2], v); o[3]++; } } return [...G].map(([k, o]) => `${k}  ${o[0]}-${o[1]} s  max ${o[2]}  (${o[3]})`); }
