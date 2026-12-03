// main.js — loads a story, exposes window.render(t) for frame-exact capture (no Remotion, no realtime clock).
// URL: /engine/index.html?story=is-odasi[&scale=0.5][&nocap=1]
import * as THREE from 'three';
import { Post } from './post.js';
import { groupWords, groupPhrases, drawCaption } from './captions.js';

const q = new URLSearchParams(location.search);
const STORY = q.get('story') || 'is-odasi';
const SCALE = parseFloat(q.get('scale') || '1');
const base = `/stories/${STORY}/`;
const story = await import(base + 'story.js');
const [W0, H0] = story.SIZE || [1080, 1920];             // a story may ask for another frame (e.g. [1920, 1080] for long-form)
const W = Math.round(W0 * SCALE), H = Math.round(H0 * SCALE);

const glc = document.getElementById('gl'), out = document.getElementById('out');
glc.width = W; glc.height = H; out.width = W; out.height = H;
const renderer = new THREE.WebGLRenderer({ canvas: glc, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(1); renderer.setSize(W, H, false);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.NoToneMapping;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.shadowMap.autoUpdate = false;        // post.js refreshes the shadow maps once per frame, in the world pass
const g = out.getContext('2d');

const words = await (await fetch(base + (story.WORDS || 'voice/words.json'))).json();
const env = await (await fetch(base + (story.ENV || 'voice/env.json'))).json().catch(() => []);
const groups = story.CAPTION && story.CAPTION.mode === 'phrase' ? groupPhrases(words.words, story.CAPTION.maxChars) : groupWords(words.words);
const scene = new THREE.Scene();
const cam = new THREE.PerspectiveCamera(50, W / H, .1, 400);
const ctx = { THREE, scene, cam, renderer, W, H, words: words.words, env, fps: story.FPS || 30 };
try { await document.fonts.load('900 74px Montserrat'); await document.fonts.load('800 74px Poppins'); await document.fonts.load('900 74px Nunito'); } catch (e) {}
await story.setup(ctx);
const post = new Post(renderer, W, H);

function one(t) {
  const look = story.frame(t, ctx) || {};
  post.render(scene, cam, look);
  return look;
}
// --- transitions (reference style): at every time in story.CUTS the last frame of the old shot is frozen, scaled up a
// little and faded out over the new one (a zoom-dissolve), BEFORE the captions, so no caption ever ghosts.
// story.CUTS: [t] or [{ t, frames, zoom }]. Split screen: look.split = { other: () => lookB, gap } renders the shot,
// then calls other() (which moves the camera / sets) and renders that; the middle half of each goes top / bottom.
const mk = () => { const c = document.createElement('canvas'); c.width = W; c.height = H; return c; };
const bufA = mk(), gA = bufA.getContext('2d'), bufP = mk(), gP = bufP.getContext('2d');
let prevKey = null;
function shot(t, gg) {                                   // the picture alone (no captions / overlay) into gg
  const look = story.frame(t, ctx) || {};
  if (look.skip3d) {
    gg.setTransform(1, 0, 0, 1, 0, 0); gg.globalAlpha = 1; gg.fillStyle = look.bg || '#000'; gg.fillRect(0, 0, W, H);
    if (story.card) story.card(gg, t, ctx, look);
    return look;
  }
  const n = look.blur ? Math.max(2, Math.round(look.blur)) : 1;
  if (n === 1) { post.render(scene, cam, look); gg.globalAlpha = 1; gg.drawImage(glc, 0, 0); }
  else {
    for (let k = 0; k < n; k++) { const tk = t + ((k + .5) / n - .5) * (.5 / ctx.fps); one(tk); gg.globalAlpha = 1 / (k + 1); gg.drawImage(glc, 0, 0); }
    gg.globalAlpha = 1;
  }
  if (look.split) {                                       // split screen: this shot on top, the other below
    gA.globalAlpha = 1; gA.drawImage(gg.canvas, 0, 0);
    const lb = look.split.other() || {}; post.render(scene, cam, lb);
    const k = look.split.k ?? 1, hh = H / 2, gap = Math.round((look.split.gap ?? .006) * H);
    gg.globalAlpha = 1; gg.fillStyle = '#fff8ea'; gg.fillRect(0, 0, W, H);
    gg.drawImage(bufA, 0, H * .25, W, hh, -W * (1 - k), 0, W, hh - gap);
    gg.drawImage(glc, 0, H * .25, W, hh, W * (1 - k), hh + gap, W, hh - gap);
  }
  return look;
}
window.render = (t) => {
  const fps = ctx.fps, cuts = (story.CUTS || []).map(c => typeof c === 'number' ? { t: c } : c);
  const cut = cuts.find(c => t >= c.t - .5 / fps && t < c.t + (c.frames || 8) / fps);
  if (cut && prevKey !== cut.t) { shot(cut.t - 1.5 / fps, gP); prevKey = cut.t; }
  g.setTransform(1, 0, 0, 1, 0, 0);
  const look = shot(t, g);
  if (cut) {
    const x = Math.min(1, Math.max(0, (t - cut.t) / ((cut.frames || 8) / fps))), e = x * x * (3 - 2 * x), z = 1 + (cut.zoom ?? .07) * e;
    g.globalAlpha = 1 - e; g.drawImage(bufP, W * (1 - z) / 2, H * (1 - z) / 2, W * z, H * z); g.globalAlpha = 1;
  }
  if (!q.has('nocap') && look.captions !== false && !(look.skip3d && !story.card)) drawCaption(g, groups, t, W, H, story.CAPTION || {});
  if (story.overlay) story.overlay(g, t, ctx, look);
};
window.__meta = { DUR: story.DUR, FPS: story.FPS || 30, NAME: story.NAME || STORY, W, H, CUES: story.CUES || [] };
window.__ready = true;
if (!q.has('capture')) { const t0 = performance.now(); const loop = () => { window.render(((performance.now() - t0) / 1000) % story.DUR); requestAnimationFrame(loop); }; loop(); }
