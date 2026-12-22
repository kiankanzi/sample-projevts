// Raj: a live brick wall. Every brick is buff clay on one face and cobalt glaze on the other.
// Build: npx esbuild wall.js --bundle --minify --format=iife --global-name=RajWall --outfile=../../raj/js/wall.js
import {
  WebGLRenderer, Scene, PerspectiveCamera, InstancedMesh, BoxGeometry, PlaneGeometry, Mesh, MeshStandardMaterial, MeshBasicMaterial,
  DirectionalLight, HemisphereLight, CanvasTexture, RepeatWrapping, PMREMGenerator, SphereGeometry, BackSide, Color, InstancedBufferAttribute,
  PCFSoftShadowMap, DynamicDrawUsage, SRGBColorSpace, ShaderMaterial
} from 'three';

const PI = Math.PI, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ss = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const hash = (i, j) => { const s = Math.sin(i * 127.1 + j * 311.7) * 43758.5453; return s - Math.floor(s); };
const RH = .29;                       // course height, one brick length = 1

function noiseTexture() {
  const c = document.createElement('canvas'); c.width = c.height = 256;
  const g = c.getContext('2d'); g.fillStyle = '#808080'; g.fillRect(0, 0, 256, 256);
  let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 5200; i++) { const v = r() > .5 ? 255 : 0; g.fillStyle = `rgba(${v},${v},${v},${r() * .16})`; g.beginPath(); g.ellipse(r() * 256, r() * 256, .6 + r() * 5, .5 + r() * 1.8, 0, 0, 7); g.fill(); }
  const t = new CanvasTexture(c); t.wrapS = t.wrapT = RepeatWrapping; return t;
}

// ---- pictures laid in glazed brick; x, y in brick lengths from the centre, W and H the half-size of the wall
export const PICTURES = {
  plain: () => 0,
  wave: (x, y, W, H) => { const k = y + 1.15 * Math.sin(x * .42 + y * .16); const q = ((k / 2.35) % 1 + 1) % 1; return q < .4 ? 1 : 0; },
  reeds: (x, y) => { const c = Math.round(x / 4.4), dx = x - c * 4.4, u = y + (c % 2 ? 2.9 : 0), r = Math.round(u / 5.8), d = Math.abs(dx) / 1.95 + Math.abs(u - r * 5.8) / 2.75; return d < 1 && !(d < .42) ? 1 : 0; },
  tower: (x, y, W, H) => { const w = Math.min(W * .78, 9), h = H * 1.55, u = (y + H * .98) / h; if (u < 0 || u > 1.02) return 0; const e = Math.pow(Math.abs(x) / w, 2.2) + Math.pow(u, 2.6); const k = Math.pow(e, .5); return k < 1 && ((k * 4.5) % 1) > .5 ? 1 : 0; },
  vaults: (x, y, W, H) => {
    const s = Math.min(W / 9.2, 1.7), hs = [.62, .98, .5, .8, .58], ws = [3.2, 4.3, 2.8, 3.8, 3]; let a = -8.55 * s;
    for (let k = 0; k < 5; k++) { const w = ws[k] * s, cx = a + w / 2; a += w; const u = Math.abs(x - cx) / (w / 2); if (u <= 1) { const t = H * 1.7 * hs[k] * (1 - u * u * (.75 + .25 * u * u)) - H * .92; if (y < t && y > -H * .92) { const v = u / .7, ti = H * 1.7 * hs[k] * .84 * (1 - v * v * (.75 + .25 * v * v)) - H * .92; return v > 1 || y > ti ? 1 : 0; } } }
    return y < -H * .92 ? 1 : 0;
  },
  corner: (x, y) => { const f = Math.floor((y + 80) / 5.2), v = (y + 80) / 5.2 - f, o = [0, 2.2, .9, 3.1, 1.6][f % 5], u = (((x + 60 + o) / 4.5) % 1 + 1) % 1; return v < .09 || (v > .24 && v < .9 && u > .27 && u < .7) ? 1 : 0; }
};

export class Wall {
  constructor(canvas, opt = {}) {
    this.last = 0; this.tick = this.tick.bind(this);
    this.canvas = canvas; this.opt = Object.assign({ brick: 36, word: 'رج', font: '"Reem Kufi"', wordScale: 1, reach: 4.6, dim: 1, mortar: '#c3c3bd' }, opt);
    this.r = new WebGLRenderer({ canvas, alpha: true, antialias: true, powerPreference: 'high-performance' });
    this.r.setPixelRatio(Math.min(devicePixelRatio, 2)); this.r.shadowMap.enabled = true; this.r.shadowMap.type = PCFSoftShadowMap; this.r.shadowMap.autoUpdate = false;
    this.r.outputColorSpace = SRGBColorSpace;
    this.s = new Scene(); this.c = new PerspectiveCamera(24, 1, .1, 400);
    const env = new Scene();
    env.add(new Mesh(new SphereGeometry(10, 24, 16), new ShaderMaterial({ side: BackSide, vertexShader: 'varying vec3 p;void main(){p=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec3 p;void main(){vec3 d=normalize(p);float t=smoothstep(-.5,.9,d.y+.25*d.x);vec3 c=mix(vec3(.16,.17,.2),vec3(.86,.92,1.),t);c+=vec3(3.,2.7,2.2)*smoothstep(.9,.99,dot(d,normalize(vec3(-.5,.55,.65))));gl_FragColor=vec4(c,1.);}' })));
    const pm = new PMREMGenerator(this.r); const et = pm.fromScene(env, .02).texture;
    const tex = noiseTexture();
    const shift = m => { m.onBeforeCompile = sh => { sh.vertexShader = sh.vertexShader.replace('#include <uv_vertex>', '#include <uv_vertex>\n#ifdef USE_INSTANCING\n vec2 io=vec2(fract(float(gl_InstanceID)*.3719),fract(float(gl_InstanceID)*.7137));\n vBumpMapUv+=io; vRoughnessMapUv+=io;\n#endif'); }; return m; };
    this.clay = shift(new MeshStandardMaterial({ color: '#d3b07e', roughness: 1, bumpMap: tex, roughnessMap: tex, bumpScale: 3.4, envMap: et, envMapIntensity: .2 }));
    this.glaze = shift(new MeshStandardMaterial({ color: '#1a40f0', roughness: .34, bumpMap: tex, roughnessMap: tex, bumpScale: .9, envMap: et, envMapIntensity: 1.25 }));
    this.sun = new DirectionalLight('#ffedd2', 3.7); this.sun.castShadow = true; this.sun.shadow.mapSize.set(2048, 2048); this.sun.shadow.bias = -.0006; this.sun.shadow.normalBias = .02; this.sun.shadow.radius = 2.2;
    this.s.add(this.sun, this.sun.target, this.hemi = new HemisphereLight('#d3e2ff', '#a08a72', 1.25));
    this.roof = new Mesh(new PlaneGeometry(1, 1), new MeshBasicMaterial({ colorWrite: false, depthWrite: false, side: 2 })); this.roof.castShadow = true; this.s.add(this.roof);
    this.mortar = new Mesh(new PlaneGeometry(1, 1), new MeshStandardMaterial({ color: this.opt.mortar, roughness: 1, transparent: true })); this.mortar.position.z = -.1; this.mortar.receiveShadow = true; this.s.add(this.mortar);
    if (this.opt.night) { this.sun.intensity = .55; this.sun.color.set('#9fb4ff'); this.hemi.intensity = .85; this.hemi.color.set('#7f93d8'); this.hemi.groundColor.set('#ffb870'); this.glaze = this.clay; }
    this.px = 1e6; this.py = 1e6; this.power = 0; this.time = 0;
    this.from = this.to = null; this.spread = .55; this.mix = 0; this.openTo = 0; this.openFrom = 0; this.sunAt = 0;
    this.painted = null; this.extra = null;
    this.size();
    new ResizeObserver(() => this.size()).observe(canvas.parentElement);
    new IntersectionObserver(e => { this.on = e[0].isIntersecting; if (this.on) this.wake(); }).observe(canvas);
  }

  size() {
    const b = this.canvas.parentElement.getBoundingClientRect(), w = Math.round(b.width), h = Math.round(b.height);
    if (!w || !h || (w === this.w && Math.abs(h - this.h) < 90 && h <= this.h)) return;       // ignore the phone address bar
    this.w = w; this.h = h; this.r.setSize(w, h, false);
    const bp = this.bp = typeof this.opt.brick === 'function' ? this.opt.brick(w) : this.opt.brick;
    const HW = this.HW = w / bp / 2, HH = this.HH = h / bp / 2, d = HH / Math.tan(12 * PI / 180);
    this.c.aspect = w / h; this.c.position.set(0, 0, d + .23); this.c.near = d * .4; this.c.far = d * 1.6; this.c.updateProjectionMatrix();
    const S = Math.hypot(HW, HH) + 3, k = this.sun.shadow.camera; Object.assign(k, { left: -S, right: S, top: S, bottom: -S, near: 1, far: S * 5 }); k.updateProjectionMatrix(); this.S = S;
    this.mortar.scale.set(HW * 2 + 4, HH * 2 + 4, 1);
    const cols = Math.ceil(HW * 2) + 3, rows = Math.ceil(HH * 2 / RH) + 3; this.n = cols * rows;
    if (this.m) { this.s.remove(this.m); this.m.dispose(); this.m.geometry.dispose(); }
    const g = new BoxGeometry(.955, RH - .047, .47); g.clearGroups(); g.addGroup(0, 30, 0); g.addGroup(30, 6, 1);
    const m = this.m = new InstancedMesh(g, [this.clay, this.glaze], this.n); m.instanceMatrix.setUsage(DynamicDrawUsage); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; this.s.add(m);
    const col = new Float32Array(this.n * 3), I = this.I = new Int16Array(this.n * 2);
    ['X', 'Y', 'yaw', 'vel', 'late', 'kick', 'paint', 'jog', 'tip'].forEach(q => { this[q] = new Float32Array(this.n); });
    let q = 0;
    for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++, q++) {
      this.X[q] = i - (cols - 1) / 2 + (j % 2 ? .25 : -.25); this.Y[q] = (j - (rows - 1) / 2) * RH; I[q * 2] = i; I[q * 2 + 1] = j;
      const a = hash(i, j), e = hash(j + 9, i), v = a < .05 ? .6 + e * .1 : .8 + e * .34; col[q * 3] = v * (1.0 + (a - .5) * .1); col[q * 3 + 1] = v * (.985 + (a - .5) * .02); col[q * 3 + 2] = v * (.97 - (a - .5) * .2);
      this.late[q] = clamp(.62 * Math.hypot(this.X[q] / HW, this.Y[q] / HH) / 1.41 + .38 * hash(i + 3, j + 5)); this.jog[q] = (hash(i, j + 77) - .5) * .09; this.tip[q] = (hash(i + 31, j) - .5) * .14;
    }
    m.instanceColor = new InstancedBufferAttribute(col, 3);
    this.word = null; this.cache = {}; this.first = true; this.onsize && this.onsize(); this.wake();
  }

  // the studio's name in square kufic, every stroke a whole number of half bricks
  letters() {
    const P = ['11111000', '01000001', '01010001', '01000001', '01111011'];
    const { HW, HH, n } = this, k = Math.max(1, Math.floor(Math.min(HW * 2 * (this.opt.wordFill || .62) / 8, HH * 2 * .66 / 5) * 2) / 2), h = Math.round(k / RH) * RH;
    const o = new Uint8Array(n), x0 = (this.opt.wordLeft != null ? Math.round(-HW + this.opt.wordLeft) : Math.round(-8 * k / 2)) - .01, y0 = 5 * h / 2 + Math.round((this.opt.wordY || 0) / RH) * RH + RH * .01;
    for (let q = 0; q < n; q++) { const c = Math.floor((this.X[q] - x0) / k), r = Math.floor((y0 - this.Y[q]) / h); o[q] = r >= 0 && r < 5 && c >= 0 && c < 8 && P[r][c] === '1' ? 1 : 0; }
    return o;
  }
  picture(name) {
    if (this.cache[name]) return this.cache[name];
    if (name === 'word') return this.cache.word = this.letters();
    const o = new Uint8Array(this.n), f = PICTURES[name]; for (let q = 0; q < this.n; q++) o[q] = f(this.X[q], this.Y[q], this.HW, this.HH, this.I[q * 2], this.I[q * 2 + 1]); return this.cache[name] = o;
  }
  // show picture a turning into picture b (t 0..1), each side optionally open
  show(a, oa, b, ob, t) { if (a !== this.a || b !== this.b || t !== this.t || oa !== this.oa || ob !== this.ob) { Object.assign(this, { a, b, t, oa, ob }); this.wake(); } }
  mask(fn) {
    const c = this.mc || (this.mc = document.createElement('canvas')), W = c.width = 256, H = c.height = Math.max(8, Math.round(256 * (this.HH * 2 + 4) / (this.HW * 2 + 4))), g = c.getContext('2d'), d = g.createImageData(W, H);
    for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const v = 255 * fn((i / (W - 1) - .5) * (this.HW * 2 + 4), (.5 - j / (H - 1)) * (this.HH * 2 + 4)), k = (j * W + i) * 4; d.data[k] = d.data[k + 1] = d.data[k + 2] = v; d.data[k + 3] = 255; }
    g.putImageData(d, 0, 0); const m = this.mortar.material; if (m.alphaMap) m.alphaMap.dispose(); m.alphaMap = new CanvasTexture(c); m.needsUpdate = true; this.wake();
  }
  point(x, y) { const b = this.canvas.getBoundingClientRect(); this.px = (x - b.left) / this.bp - this.HW; this.py = this.HH - (y - b.top) / this.bp; this.power = 1; this.wake(); }
  leave() { this.power = 0; this.wake(); }
  brickAt(x, y) { const b = this.canvas.getBoundingClientRect(), u = (x - b.left) / this.bp - this.HW, v = this.HH - (y - b.top) / this.bp; let k = -1, e = 9; for (let q = 0; q < this.n; q++) { const dy = Math.abs(this.Y[q] - v); if (dy > RH / 2 + .01) continue; const dx = Math.abs(this.X[q] - u); if (dx < .52 && dx < e) { e = dx; k = q; } } return k; }
  wake() { if (!this.run && this.on !== false && this.tick) { this.run = true; this.last = 0; requestAnimationFrame(this.tick); } }

  tick(now) {
    if (!this.on) { this.run = false; return; }
    const dt = this.last ? Math.min(.034, (now - this.last) / 1000) : .016; this.last = now; this.time += dt;
    const { n, X, Y, yaw, vel, late, jog, tip, paint } = this, arr = this.m.instanceMatrix.array, R = this.opt.reach, calm = this.calm;
    const A = this.picture(this.a || 'plain'), B = this.picture(this.b || this.a || 'plain'), t = this.t || 0, oa = this.oa || 0, ob = this.ob || 0, sp = this.spread;
    let live = 0, shut = 0;
    for (let q = 0; q < n; q++) {
      const lt = ss(0, 1, clamp(t * (1 + sp) - late[q] * sp)), op = oa + (ob - oa) * lt;
      const from = A[q] * PI + oa * PI / 2, to = B[q] * PI + ob * PI / 2 + (ob < oa ? 0 : 0);
      let goal = from + (to - from) * lt + jog[q] + paint[q] * PI, z = 0;
      if (this.extra) { const e = this.extra(X[q], Y[q], q); goal += e[0]; z += e[1] || 0; }
      const dx = X[q] - this.px, dy = Y[q] - this.py, d = Math.sqrt(dx * dx + dy * dy);
      if (this.power && d < R && op < .5) goal += PI * ss(R, R * .42, d) * (1 - op * 2);
      if (this.first || calm) { yaw[q] = this.first && !calm && this.intro ? jog[q] : goal; vel[q] = 0; }
      const f = (goal - yaw[q]) * 46 - vel[q] * 9.2; vel[q] += f * dt; yaw[q] += vel[q] * dt; live = Math.max(live, Math.abs(vel[q]) + Math.abs(goal - yaw[q]));
      const cp = Math.cos(tip[q]), tp = Math.sin(tip[q]), c = Math.cos(yaw[q]), s = Math.sin(yaw[q]), w = 1 - ss(.55, 1, op), k = q * 16; shut += w > .02;
      // turning bricks step forward a little so they clear their neighbours
      const out = z + .1 * Math.abs(s);
      arr[k] = c * w; arr[k + 1] = 0; arr[k + 2] = -s * w; arr[k + 3] = 0; arr[k + 4] = s * tp * w; arr[k + 5] = cp * w; arr[k + 6] = c * tp * w; arr[k + 7] = 0; arr[k + 8] = s * cp * w; arr[k + 9] = -tp * w; arr[k + 10] = c * cp * w; arr[k + 11] = 0; arr[k + 12] = X[q]; arr[k + 13] = Y[q]; arr[k + 14] = out; arr[k + 15] = 1;
    }
    this.first = false; this.m.instanceMatrix.needsUpdate = true;
    const o = oa + (ob - oa) * t; this.mortar.material.opacity = this.see ? this.see(o) : 1 - ss(.12, .5, o); this.mortar.visible = this.mortar.material.opacity > .01;
    const sa = this.sunAt, S = this.S, sx = -S * (1.1 - 1.35 * sa), sy = S * (.85 + .3 * Math.sin(sa * PI)); this.sun.position.set(sx, sy, S);
    // the shadow edge: a slab at a third of the way to the sun, slid so its edge lands where we want it
    const zr = S * .3, rot = -.5 - sa * .9, ex = this.HW * (this.opt.edge ?? .34), L = S * 4; this.roof.visible = this.opt.edge !== null; this.roof.scale.set(L, L, 1); this.roof.rotation.z = rot;
    this.roof.position.set(ex + sx * .3 + Math.cos(rot) * L / 2, sy * .3 + Math.sin(rot) * L / 2, zr);
    this.r.shadowMap.needsUpdate = true; this.r.render(this.s, this.c); this.shut = shut; this.drawn = true; if (this.onframe) this.onframe(this);
    if (live > .004 || this.busy) requestAnimationFrame(this.tick); else this.run = false;
  }
}
