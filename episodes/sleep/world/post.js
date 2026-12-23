// post.js — the film look: HDR render, contact shadows, depth of field (sharp hero, soft background), glow, sun shafts, grade.
// Sprites (hearts, sweat...) live on layer 1 and are laid over the blurred picture so they always stay crisp.
import { THREE } from '../../ghast_cat/world/kit.js';
const HF = THREE.HalfFloatType, VS = 'varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0., 1.); }';
const COMMON = `varying vec2 v; uniform sampler2D tD; uniform mat4 iP; uniform vec2 px;
  float depth(vec2 p){ return texture2D(tD, p).x; }
  vec3 view(vec2 p){ vec4 q = iP * vec4(p * 2. - 1., depth(p) * 2. - 1., 1.); return q.xyz / q.w; }
  float ign(vec2 p){ return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }
`;
export class Film {
  constructor(R) { this.R = R; this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.q.frustumCulled = false; this.s = new THREE.Scene(); this.s.add(this.q);
    const mat = (fs, u) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: fs, uniforms: Object.fromEntries(Object.entries(u).map(([k, x]) => [k, { value: x }])), depthTest: false, depthWrite: false }), m4 = () => new THREE.Matrix4(), v2 = () => new THREE.Vector2();
    this.ao = mat(COMMON + `uniform float sx; void main(){ vec3 c = view(v); if (-c.z > 60.) { gl_FragColor = vec4(1.); return; }
        vec3 n = normalize(cross(dFdx(c), dFdy(c))); float a = ign(gl_FragCoord.xy) * 6.283, o = 0., r = min(.62 * sx / -c.z, .16);
        for (int i = 0; i < 12; i++) { float f = (float(i) + .5) / 12., th = a + float(i) * 2.4; vec3 d = view(v + vec2(cos(th), sin(th) * px.y / px.x) * r * f) - c; o += max(0., dot(d, n) - .015) / (dot(d, d) + .05) * step(dot(d, d), 1.2); }
        gl_FragColor = vec4(clamp(1. - o * .135, 0., 1.)); }`, { tD: null, iP: m4(), px: v2(), sx: 1 });
    this.dof = mat(COMMON + `uniform sampler2D tC; uniform float zf, ap; const float MX = 15.;
      float coc(vec2 p){ float z = -view(p).z; return clamp((abs(1. / zf - 1. / z) - .022) * 52. * ap, 0., MX); }
      void main(){ float c0 = coc(v), z0 = -view(v).z, a = ign(gl_FragCoord.xy) * 6.283, w = 1., nr = 0.; vec3 s = min(texture2D(tC, v).rgb, vec3(3.));
        for (int i = 0; i < 30; i++) { float r = MX * sqrt((float(i) + .5) / 30.), th = a + float(i) * 2.39996; vec2 p = v + vec2(cos(th), sin(th)) * r * px; float cs = coc(p), zs = -view(p).z; float near = step(zs, z0 - .25);
          float k = smoothstep(r - 2., r + 1., mix(min(cs, c0 + .01), cs, near)); nr += k * near; s += min(texture2D(tC, p).rgb, vec3(3.)) * k; w += k; }
        gl_FragColor = vec4(s / w, max(c0, min(MX, nr))); }`, { tD: null, tC: null, iP: m4(), px: v2(), zf: 4, ap: 1 });
    this.bright = mat(COMMON + `uniform sampler2D tC, tS; void main(){ vec4 s = texture2D(tS, v); vec3 c = texture2D(tC, v).rgb * (1. - s.a) + s.rgb; float l = max(c.r, max(c.g, c.b)); gl_FragColor = vec4(min(c, vec3(4.)) * smoothstep(.72, 1.5, l), 1.); }`, { tD: null, tC: null, tS: null, iP: m4(), px: v2() });
    this.blur = mat(`varying vec2 v; uniform sampler2D tC; uniform vec2 d; void main(){ vec3 s = vec3(0.); float w = 0.; for (int i = -7; i <= 7; i++) { float x = float(i), k = exp(-x * x / 18.); s += texture2D(tC, v + d * x).rgb * k; w += k; } gl_FragColor = vec4(s / w, 1.); }`, { tC: null, d: v2() });
    this.shaft = mat(COMMON + `uniform sampler2D tC; uniform vec2 sun; void main(){ vec2 d = (sun - v) / 26.; vec2 p = v + d * ign(gl_FragCoord.xy); float s = 0., k = 1.; vec3 c = vec3(0.); for (int i = 0; i < 24; i++) { float o = step(.99995, depth(clamp(p, 0., 1.))) * step(0., p.x) * step(p.x, 1.) * step(p.y, 1.); c += min(texture2D(tC, clamp(p, 0., 1.)).rgb, vec3(1.4)) * o * k; k *= .955; p += d; } gl_FragColor = vec4(c / 24., 1.); }`, { tD: null, tC: null, iP: m4(), px: v2(), sun: v2() });
    this.out = mat(COMMON + `uniform sampler2D tC, tA, tB, tG, tH, tR, tS; uniform float gb, gr, t, sat, ct; uniform vec3 lo, hi;
      vec3 srgb(vec3 c){ return mix(c * 12.92, 1.055 * pow(max(c, vec3(0.)), vec3(1. / 2.4)) - .055, step(.0031308, c)); }
      void main(){ float ao = 0.; for (int x = 0; x < 3; x++) for (int y = 0; y < 3; y++) ao += texture2D(tA, v + (vec2(float(x), float(y)) - 1.) * px * 2.).r; ao /= 9.;
        vec4 b = texture2D(tB, v); vec3 c = mix(texture2D(tC, v).rgb, b.rgb, smoothstep(.6, 2.4, b.a)); c *= mix(vec3(.30, .26, .40), vec3(1.), ao);
        vec4 s = texture2D(tS, v); c = c * (1. - s.a) + s.rgb;
        c += gb * (texture2D(tG, v).rgb * .55 + texture2D(tH, v).rgb * .65) + gr * texture2D(tR, v).rgb;
        c = mix(c, .74 + (1. - exp(-(c - .74) * 2.6)) * .27, step(.74, c));                                              // highlights roll off like film
        vec3 g = srgb(c); float l = dot(g, vec3(.299, .587, .114)); g = mix(vec3(l), g, sat); g = mix(g, g * g * (3. - 2. * g), ct); g += lo * (1. - l) * (1. - l) + hi * l * l;
        g += (ign(gl_FragCoord.xy + floor(t * 30.) * 7.) - .5) * .016; gl_FragColor = vec4(clamp(g, 0., 1.), 1.); }`,
      { tD: null, tC: null, tA: null, tB: null, tG: null, tH: null, tR: null, tS: null, iP: m4(), px: v2(), gb: 1, gr: 0, t: 0, sat: 1.06, ct: .3, lo: new THREE.Vector3(), hi: new THREE.Vector3() });
    this.size(1080, 1920); }
  size(w, h) { this.w = w; this.h = h; for (const r of Object.values(this.T || {})) r.dispose(); this.R.setSize(w, h, false); const mk = (k, o = {}) => new THREE.WebGLRenderTarget(Math.round(w / k), Math.round(h / k), { type: HF, depthBuffer: false, ...o }), dt = new THREE.DepthTexture(w, h, THREE.UnsignedIntType);
    this.T = { c: mk(1, { samples: 4, depthBuffer: true, depthTexture: dt }), s: mk(1, { depthBuffer: true, depthTexture: dt }), a: mk(2), b: mk(2), g: mk(4), g2: mk(4), h: mk(12), h2: mk(12), r: mk(4), r2: mk(4) }; }
  pass(m, to, u) { for (const k in u) { const x = m.uniforms[k]; if (x.value && x.value.copy && !u[k].isTexture) x.value.copy(u[k]); else x.value = u[k]; } this.q.material = m; this.R.setRenderTarget(to); this.R.render(this.s, this.cam); }
  // f: { zf focus distance, ap aperture, sun [u,v] or null, look: { bloom, rays, sat, ct, lo, hi } }
  render(scene, cam, t, f) { const { R, T, w, h } = this, L = f.look, V = (x, y) => new THREE.Vector2(x, y), base = { tD: T.c.depthTexture, iP: cam.projectionMatrixInverse, px: V(1 / w, 1 / h) };
    cam.layers.set(0); R.setRenderTarget(T.c); R.setClearColor(0, 1); R.clear(); R.render(scene, cam);
    const bg = scene.background, ac = R.autoClear, au = R.shadowMap.autoUpdate; scene.background = null; R.autoClear = false; R.shadowMap.autoUpdate = false; cam.layers.set(1); R.setRenderTarget(T.s); R.setClearColor(0, 0); R.clear(true, false, false); R.render(scene, cam); scene.background = bg; R.autoClear = ac; R.shadowMap.autoUpdate = au; cam.layers.set(0);
    this.pass(this.ao, T.a, { ...base, sx: cam.projectionMatrix.elements[0] * .5 }); this.pass(this.dof, T.b, { ...base, tC: T.c.texture, zf: f.zf, ap: f.ap * h / 1920 }); this.pass(this.bright, T.g, { ...base, tC: T.c.texture, tS: T.s.texture });
    const bl = (a, b, k) => { this.pass(this.blur, T[b], { tC: T[a].texture, d: V(k / T[a].width, 0) }); this.pass(this.blur, T[a], { tC: T[b].texture, d: V(0, k / T[a].height) }); }; bl('g', 'g2', 1); this.pass(this.blur, T.h, { tC: T.g.texture, d: V(0, 0) }); bl('h', 'h2', 1.6);
    if (f.sun) { this.pass(this.shaft, T.r, { ...base, tC: T.c.texture, sun: V(...f.sun) }); bl('r', 'r2', .6); }
    this.pass(this.out, null, { ...base, tC: T.c.texture, tA: T.a.texture, tB: T.b.texture, tG: T.g.texture, tH: T.h.texture, tR: T.r.texture, tS: T.s.texture, gb: L.bloom, gr: f.sun ? L.rays : 0, t, sat: L.sat, ct: L.ct, lo: new THREE.Vector3(...L.lo), hi: new THREE.Vector3(...L.hi) }); } }
