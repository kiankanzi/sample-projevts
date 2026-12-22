// The Tahvil watch, built part by part in millimetres. z points at the wearer.
import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import DIGITS from './digits.json';

const {PI, sin, cos, max, min, abs, hypot, floor, random} = Math, TAU = PI * 2;
const V2 = THREE.Vector2, V3 = THREE.Vector3;
const clamp = (x, a = 0, b = 1) => min(b, max(a, x)), lerp = (a, b, t) => a + (b - a) * t, smooth = t => t * t * (3 - 2 * t);
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

/* ---------- sky: when the sun crosses the equator (Meeus, chapter 27) ---------- */
const TERMS = [[485, 324.96, 1934.136], [203, 337.23, 32964.467], [199, 342.08, 20.186], [182, 27.85, 445267.112], [156, 73.14, 45036.886], [136, 171.52, 22518.443], [77, 222.54, 65928.934], [74, 296.72, 3034.906], [70, 243.58, 9037.513], [58, 119.81, 33718.147], [52, 297.17, 150.678], [50, 21.02, 2281.226], [45, 247.54, 29929.562], [44, 325.15, 31555.956], [29, 60.93, 4443.417], [18, 155.12, 67555.328], [17, 288.79, 4562.452], [16, 198.04, 62894.029], [14, 199.76, 31436.921], [12, 95.39, 14577.848], [12, 287.11, 31931.756], [12, 320.81, 34777.259], [9, 227.73, 1222.114], [8, 15.45, 16859.074]];
export function equinox(year) {
  const Y = (year - 2000) / 1000, J = 2451623.80984 + 365242.37404 * Y + .05169 * Y * Y - .00411 * Y ** 3 - .00057 * Y ** 4, T = (J - 2451545) / 36525, r = PI / 180;
  const W = (35999.373 * T - 2.47) * r, dl = 1 + .0334 * cos(W) + .0007 * cos(2 * W);
  let s = 0; for (const [a, b, c] of TERMS) s += a * cos((b + c * T) * r);
  const jde = J + .00001 * s / dl, dt = 69.4 + (year - 2025) * .1;                // seconds between atomic and civil time
  return new Date((jde - 2440587.5) * 864e5 - dt * 1000);
}
export function season(now = new Date()) { let y = now.getUTCFullYear(), n = equinox(y); if (now >= n) n = equinox(++y); const p = equinox(y - 1); return { prev: p, next: n, f: (now - p) / (n - p) }; }
export function daylight(now = new Date(), lat = 35.69) {                        // hours between sunrise and sunset
  const d = (now / 864e5 + 2440587.5 - 2451545), g = (357.529 + .98560028 * d) * PI / 180, L = (280.459 + .98564736 * d) * PI / 180 + (1.915 * sin(g) + .02 * sin(2 * g)) * PI / 180;
  const dec = Math.asin(sin(23.437 * PI / 180) * sin(L)), f = lat * PI / 180, c = (sin(-.833 * PI / 180) - sin(f) * sin(dec)) / (cos(f) * cos(dec));
  return 24 * Math.acos(clamp(c, -1, 1)) / PI;
}

/* ---------- small makers ---------- */
const cv = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); return c; };
const tex = (c, srgb = true) => { const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
const planar = (g, r, cx = 0, cy = 0) => { const p = g.attributes.position, u = g.attributes.uv; for (let i = 0; i < p.count; i++) u.setXY(i, (p.getX(i) - cx) / (2 * r) + .5, (p.getY(i) - cy) / (2 * r) + .5); return g; };
const ext = (s, d, b = 0, seg = 2, curve = 48) => { const g = new THREE.ExtrudeGeometry(s, { depth: d - 2 * b, bevelEnabled: b > 0, bevelThickness: b, bevelSize: b, bevelOffset: -b, bevelSegments: seg, curveSegments: curve }); g.translate(0, 0, b); return g; };
const disc = (r, hole = 0) => { const s = new THREE.Shape(); s.absarc(0, 0, r, 0, TAU); if (hole) { const h = new THREE.Path(); h.absarc(0, 0, hole, 0, TAU, true); s.holes.push(h); } return s; };
const hole = (s, x, y, r) => { const h = new THREE.Path(); h.absarc(x, y, r, 0, TAU, true); s.holes.push(h); return s; };
const lathe = (pts, n = 160) => { const g = new THREE.LatheGeometry(pts.map(p => new V2(p[0], p[1])), n); g.rotateX(PI / 2); return g; };
const cyl = (r, h, n = 32, r2 = r) => { const g = new THREE.CylinderGeometry(r2, r, h, n); g.rotateX(PI / 2); g.translate(0, 0, h / 2); return g; };
const poly = p => new THREE.Shape(p.map(q => new V2(q[0], q[1])));
function gearShape(n, r, depth, { pointed = false, spokes = 0, hub = .9, rim = .7, bore = 0 } = {}) {
  const P = []; for (let i = 0; i < n; i++) { const a = i / n * TAU, w = TAU / n; const q = pointed ? [[0, r - depth], [.12, r], [.3, r - depth * .55], [.72, r - depth]] : [[0, r - depth], [.16, r - depth * .25], [.27, r], [.43, r], [.54, r - depth * .25], [.7, r - depth]]; for (const [f, R] of q) P.push([R * cos(a + w * f), R * sin(a + w * f)]); }
  const s = poly(P), ri = r - depth - rim;
  if (spokes) for (let i = 0; i < spokes; i++) { const a = i / spokes * TAU, b = TAU / spokes, h = new THREE.Path(), g1 = .5 / ri, g2 = .5 / hub; h.absarc(0, 0, ri, a + g1, a + b - g1, false); h.absarc(0, 0, hub, a + b - min(g2, b * .42), a + min(g2, b * .42), true); s.holes.push(h); }
  if (bore) hole(s, 0, 0, bore); return s;
}
const digits = (str, size) => {                                                   // Persian numerals as solid shapes, centred on 0,0
  let x = 0; const out = [], all = [];
  for (const d of str) { const G = DIGITS[d], C = G.c.map(c => c.map(([a, b]) => new V2((a + x) * size, b * size))); x += G.w; const o = C.filter(c => THREE.ShapeUtils.isClockWise(c)), h = C.filter(c => !THREE.ShapeUtils.isClockWise(c)); const S = o.map(c => new THREE.Shape(c)); h.forEach(c => { const s = S.find((s, i) => inside(c[0], o[i])) || S[0]; s && s.holes.push(new THREE.Path(c)); }); out.push(...S); all.push(...C.flat()); }
  const bx = new THREE.Box2().setFromPoints(all), c = bx.getCenter(new V2()); return { shapes: out, c };
};
const inside = (p, P) => { let r = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if ((P[i].y > p.y) !== (P[j].y > p.y) && p.x < (P[j].x - P[i].x) * (p.y - P[i].y) / (P[j].y - P[i].y) + P[i].x) r = !r; return r; };

/* ---------- surfaces drawn on canvas ---------- */
const MONTHS = ['فروردین', 'اردیبهشت', 'خرداد', 'تیر', 'مرداد', 'شهریور', 'مهر', 'آبان', 'آذر', 'دی', 'بهمن', 'اسفند'], LEN = [31, 31, 31, 31, 31, 31, 30, 30, 30, 30, 30, 29.24];
const FACE = 'Alexandria,Tahoma,sans-serif';
export const DIALS = {
  lapis: { base: '#17306f', blot: ['#0c1b48', '#21428f', '#122659', '#2e539f', '#091638'], vein: 'rgba(190,206,234,', fleck: '#d9b765', ink: '#eef3fa' },
  moon: { base: '#e7ebf0', blot: ['#dde3ea', '#f3f6f9', '#d3dbe4', '#ffffff', '#c9d3de'], vein: 'rgba(150,170,196,', fleck: '#aebccb', ink: '#0a1636' },
  turquoise: { base: '#1d7f8a', blot: ['#176a76', '#2b98a0', '#125a68', '#3aa9ac', '#1b7480'], vein: 'rgba(58,40,24,', fleck: '#5a3d22', ink: '#f4f6f8' },
};
function dialCanvas(kind, N = 2048) {
  const D = DIALS[kind]; seed = 11;
  return cv(N, N, (g) => {
    g.fillStyle = D.base; g.fillRect(0, 0, N, N);
    for (let i = 0; i < 1500; i++) { const r = N * (.004 + rnd() ** 3 * .085), x = rnd() * N, y = rnd() * N, q = g.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, D.blot[floor(rnd() * 5)]); q.addColorStop(1, 'transparent'); g.globalAlpha = .1 + rnd() * .3; g.fillStyle = q; g.save(); g.translate(x, y); g.rotate(rnd() * 3); g.scale(1, .35 + rnd() * .6); g.translate(-x, -y); g.fillRect(x - r, y - r, 2 * r, 2 * r); g.restore(); }
    g.globalAlpha = 1; g.lineCap = 'round';
    // veins are drawn small and scaled up, which softens them for free
    const turq = kind === 'turquoise', q = turq ? 2 : 7, n0 = N / q;
    g.drawImage(cv(n0, n0, v => { v.lineCap = 'round'; for (let k = 0; k < (turq ? 26 : 13); k++) { let x = rnd() * n0, y = rnd() * n0, a = rnd() * TAU; const n = 60 + rnd() * 160; for (let i = 0; i < n; i++) { v.strokeStyle = D.vein + (turq ? .3 + .35 * rnd() : .05 + .12 * rnd()) + ')'; v.lineWidth = n0 * (turq ? .0007 : .0024) * (1 + 3.4 * abs(sin(i * .11 + k))); v.beginPath(); v.moveTo(x, y); a += (rnd() - .5) * .75; x += cos(a) * n0 * .006; y += sin(a) * n0 * .006; v.lineTo(x, y); v.stroke(); } } }), 0, 0, N, N);
    if (kind !== 'moon') for (let c = 0; c < 46; c++) { const cx = rnd() * N, cy = rnd() * N, m = 3 + rnd() * 26; for (let i = 0; i < m; i++) { const s = N * (.0006 + rnd() ** 3 * .0032), x = cx + (rnd() - .5) * N * .09, y = cy + (rnd() - .5) * N * .06; g.fillStyle = D.fleck; g.globalAlpha = .35 + rnd() * .6; g.save(); g.translate(x, y); g.rotate(rnd() * 3); g.fillRect(-s, -s, 2 * s, 2 * s * (.4 + rnd())); g.restore(); } }
    g.globalAlpha = 1; const U = N / 36, at = (x, y) => [N / 2 + x * U, N / 2 - y * U];
    // minute track, name, city
    g.strokeStyle = D.ink; g.fillStyle = D.ink;
    for (let i = 0; i < 300; i++) { const a = i / 300 * TAU, M = i % 5 === 0, r0 = M ? 13.75 : 14.02; g.lineWidth = U * (M ? .09 : .045); g.beginPath(); g.moveTo(...at(sin(a) * r0, cos(a) * r0)); g.lineTo(...at(sin(a) * 14.3, cos(a) * 14.3)); g.stroke(); }
    g.textAlign = 'center'; g.textBaseline = 'middle'; g.direction = 'rtl'; g.font = `400 ${U * 1.95}px ${FACE}`; g.fillText('تحویل', ...at(0, 5.7)); g.font = `300 ${U * .74}px ${FACE}`; g.fillText('تهران', ...at(0, 4.15));
  });
}
const ringCanvas = (N = 4096) => cv(N, N, g => {
  const U = N / 36, C = N / 2; g.fillStyle = '#dfe4ea'; g.fillRect(0, 0, N, N);
  for (let i = 0; i < 2600; i++) { const a = rnd() * TAU, r = 14.4 + rnd() * 3.6; g.strokeStyle = rnd() < .5 ? 'rgba(255,255,255,.16)' : 'rgba(110,125,145,.13)'; g.lineWidth = 1 + rnd() * 2; g.beginPath(); g.arc(C, C, r * U, a, a + .1 + rnd() * .5); g.stroke(); }
  let d = 0; g.fillStyle = g.strokeStyle = '#0a1636'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.direction = 'rtl';
  const ang = x => x / 365.24 * TAU;
  MONTHS.forEach((m, k) => {
    for (let i = 0; i < Math.ceil(LEN[k]); i++) { const a = ang(d + i), big = i === 0, ten = i % 10 === 0; g.lineWidth = U * (big ? .13 : .05); g.beginPath(); for (const r of [big ? 14.75 : ten ? 16.7 : 16.95, 17.4]) g.lineTo(C + sin(a) * r * U, C - cos(a) * r * U); g.stroke(); }
    const a = ang(d + LEN[k] / 2), flip = cos(a) < -.02; g.save(); g.translate(C + sin(a) * 15.72 * U, C - cos(a) * 15.72 * U); g.rotate(flip ? a + PI : a); g.font = `500 ${U * 1.16}px ${FACE}`; g.fillText(m, 0, U * .04); g.restore(); d += LEN[k];
  });
});
const backCanvas = (N = 3072) => cv(N, N, g => {
  const U = N / 40, C = N / 2; g.fillStyle = '#d3d9e0'; g.fillRect(0, 0, N, N); g.fillStyle = '#152044'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.direction = 'rtl';
  ['تحویل', 'تهران', 'شمارهٔ ۷ از ۲۸', '۴۱ میلی‌متر', 'یک عقربه، یک سال', '۲۱٬۶۰۰ ضربه', '۷۲ ساعت کوک', '۵ اتمسفر'].forEach((t, i) => { const a = -i / 8 * TAU; g.save(); g.translate(C + sin(a) * 17.05 * U, C - cos(a) * 17.05 * U); g.rotate(a); g.font = `400 ${U * 1.12}px ${FACE}`; g.fillText(t, 0, 0); g.restore(); });
});
const perlage = (N = 1024) => cv(N, N, g => { g.fillStyle = '#9aa3ae'; g.fillRect(0, 0, N, N); const s = N / 26; for (let j = -1; j < 32; j++) for (let i = -1; i < 28; i++) { const x = (i + (j % 2) / 2) * s, y = j * s * .84, q = g.createConicGradient(1, x, y); for (let k = 0; k <= 8; k++) q.addColorStop(k / 8, k % 2 ? '#b9c2cd' : '#7e8894'); g.fillStyle = q; g.beginPath(); g.arc(x, y, s * .6, 0, TAU); g.fill(); g.strokeStyle = 'rgba(60,68,80,.35)'; g.lineWidth = 1.5; g.stroke(); } });
const stripes = (N = 1024) => cv(N, N, g => { const n = 17, w = N / n; for (let i = 0; i < n; i++) { const q = g.createLinearGradient(i * w, 0, (i + 1) * w, 0); q.addColorStop(0, '#8d97a4'); q.addColorStop(.12, '#c3cbd5'); q.addColorStop(.85, '#eef1f5'); q.addColorStop(1, '#8d97a4'); g.fillStyle = q; g.fillRect(i * w, 0, w + 1, N); g.strokeStyle = 'rgba(90,100,115,.14)'; for (let k = 0; k < 150; k++) { const y = k / 150 * N + i * 13; g.lineWidth = 1; g.beginPath(); g.ellipse(i * w + w / 2, y, w * .7, w * .5, 0, 0, PI); g.stroke(); } } });
const snail = (N = 512, a = '#d9dee5', b = '#87919d') => cv(N, N, g => { const q = g.createConicGradient(0, N / 2, N / 2); for (let k = 0; k <= 12; k++) q.addColorStop(k / 12, k % 2 ? a : b); g.fillStyle = q; g.fillRect(0, 0, N, N); g.strokeStyle = 'rgba(40,50,65,.2)'; g.lineWidth = 1; for (let r = 3; r < N / 2; r += 4) { g.beginPath(); g.arc(N / 2, N / 2, r, 0, TAU); g.stroke(); } });
const grain = (N = 512) => cv(N, N, g => { g.fillStyle = '#808080'; g.fillRect(0, 0, N, N); for (let i = 0; i < 5200; i++) { const x = random() * N, y = random() * N, r = 2 + random() * 8; g.strokeStyle = random() < .6 ? 'rgba(30,30,30,.22)' : 'rgba(230,230,230,.16)'; g.lineWidth = 1 + random() * 1.4; g.beginPath(); g.ellipse(x, y, r, r * (.4 + random() * .6), random() * 3, random() * 6, random() * 6 + 2.4); g.stroke(); } });

/* ---------- the light: a warm day on the right, a cold night on the left ---------- */
function studio(r) {
  const s = new THREE.Scene(), box = (w, h, d, c, i, x, y, z) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(i) })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); };
  s.add(new THREE.Mesh(new THREE.SphereGeometry(60, 32, 16), new THREE.ShaderMaterial({ side: 1, vertexShader: 'varying vec3 p;void main(){p=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec3 p;void main(){float t=smoothstep(-.35,.5,p.x);vec3 n=vec3(.03,.06,.2),d=vec3(.62,.66,.72);gl_FragColor=vec4(mix(n,d,t)*(.55+.55*smoothstep(-.8,.9,p.y)),1.);}' })));
  box(26, 34, .1, '#fff6e8', 5.2, 30, 14, 26); box(30, 9, .1, '#ffffff', 5.5, 6, 40, 20); box(5, 36, .1, '#8fb2ff', 5, -34, 6, 18); box(3, 30, .1, '#ffffff', 5, 14, -14, 42); box(24, 5, .1, '#b9ccff', 1.7, -10, -34, 24);
  box(26, 20, .1, '#eaf0ff', 3.2, -20, 20, -36); box(8, 30, .1, '#fff3e0', 4.5, 26, -4, -34); box(22, 9, .1, '#050a18', 1, 0, -6, 46);
  const p = new THREE.PMREMGenerator(r), t = p.fromScene(s, .018).texture; p.dispose(); return t;
}

/* ---------- the watch ---------- */
export class Watch {
  constructor(canvas, o = {}) {
    this.tick = this.tick.bind(this); this.o = o; this.canvas = canvas;
    const r = this.r = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
    r.toneMapping = THREE.NeutralToneMapping; r.toneMappingExposure = 1.02; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap;
    const s = this.s = new THREE.Scene(); s.environment = studio(r); this.cam = new THREE.PerspectiveCamera(20, 1, 10, 900);
    const sun = this.sun = new THREE.DirectionalLight('#fff4e2', 2.3); sun.position.set(26, 38, 62); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -26, right: 26, top: 26, bottom: -26, near: 10, far: 160 }); sun.shadow.radius = 5; sun.shadow.bias = -.0006; sun.shadow.normalBias = .03; s.add(sun);
    const moon = new THREE.DirectionalLight('#7ea2ff', .8); moon.position.set(-50, 8, 30); s.add(moon);
    this.root = new THREE.Group(); s.add(this.root); this.parts = {}; this.time = null; this.p = { x: 0, y: 0, rx: 0, ry: 0, rz: 0, d: 150, tx: 0, ty: 0, ex: 0, strap: 1 };
    this.materials(); this.build(); this.set({ dial: o.dial || 'lapis', strap: o.strap || 'navy' });
    this.size = this.size.bind(this); new ResizeObserver(this.size).observe(canvas.parentElement); this.size();
    this.on = true; this.seen = true; new IntersectionObserver(e => { this.seen = e[e.length - 1].isIntersecting; this.wake(); }).observe(canvas); document.addEventListener('visibilitychange', () => this.wake()); this.wake();
  }
  materials() {
    const S = (color, roughness, metalness = 1, x = {}) => new THREE.MeshStandardMaterial({ color, roughness, metalness, ...x }), T = this.tx = { grain: tex(grain(), false), perl: tex(perlage()), str: tex(stripes()), snail: tex(snail()) };
    T.grain.wrapS = T.grain.wrapT = 1000; T.grain.repeat.set(2, 6);
    this.m = {
      steel: S('#dde2e8', .13), satin: S('#c6cdd6', .36), dark: S('#5b6470', .4), blue: S('#2547cf', .2), num: S('#f3f6fa', .34, .55), gold: S('#e0b872', .24), brass: S('#d3a65b', .32), rose: S('#d9a07c', .28), ruby: new THREE.MeshPhysicalMaterial({ color: '#c4124d', roughness: .08, metalness: 0, clearcoat: 1, emissive: '#5a0420', emissiveIntensity: .6 }),
      plate: S('#ffffff', .34, 1, { map: T.perl }), bridge: S('#ffffff', .3, 1, { map: T.str }), snail: S('#ffffff', .28, 1, { map: T.snail }), hole: S('#0c1226', .7, .4),
      dial: new THREE.MeshPhysicalMaterial({ roughness: .3, metalness: 0, clearcoat: .7, clearcoatRoughness: .05, envMapIntensity: .5 }), ring: S('#ffffff', .4, .75, { map: tex(ringCanvas()) }), back: S('#ffffff', .3, .9, { map: tex(backCanvas()) }),
      leather: S('#ffffff', .72, 0, { bumpMap: T.grain, bumpScale: 1.6, envMapIntensity: .55 }), edge: S('#0c1530', .8, 0), thread: S('#e6ebf2', .8, 0),
      glass: new THREE.MeshPhysicalMaterial({ color: '#ffffff', roughness: .03, metalness: 0, transparent: true, opacity: .05, envMapIntensity: .5, depthWrite: false }),
    };
  }
  mesh(g, m, part, x = 0, y = 0, z = 0, shadow = true) { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = shadow; o.receiveShadow = true; part.add(o); return o; }
  part(n, z = 0) { const g = new THREE.Group(); g.userData.z = z; this.parts[n] = g; this.root.add(g); return g; }
  build() {
    const m = this.m, M = (...a) => this.mesh(...a);
    /* case, lugs, crown */
    const cs = this.part('case', -29);
    M(lathe([[18.1, -3.6], [19.2, -4.1], [20.1, -3.7], [20.5, -2.9], [20.5, 1.6], [20.2, 2.05], [18.1, 2.05], [18.1, -3.6]], 220), m.satin, cs);
    M(lathe([[20.5, 1.45], [20.44, 1.75], [20.12, 2.06]], 220), m.steel, cs); M(lathe([[20.1, -3.7], [20.38, -3.35], [20.51, -2.9]], 220), m.steel, cs);
    const lug = new THREE.Shape(); lug.moveTo(15.9, 1.72); lug.lineTo(17.8, 1.82); lug.bezierCurveTo(21, 1.75, 23.2, -.4, 24.4, -3.9); lug.quadraticCurveTo(24.4, -4.7, 23.6, -4.7); lug.bezierCurveTo(21.6, -3.9, 19, -3.6, 15.9, -3.4);
    const lg = ext(lug, 2.9, .5, 4); lg.applyMatrix4(new THREE.Matrix4().makeBasis(new V3(0, 1, 0), new V3(0, 0, 1), new V3(1, 0, 0)));
    for (const sx of [1, -1]) for (const sy of [1, -1]) { const o = M(lg, m.steel, cs, sx > 0 ? 10.5 : -13.4, 0, 0); if (sy < 0) { o.rotation.z = PI; o.position.x = sx > 0 ? 13.4 : -10.5; } }
    const kn = ext(gearShape(34, 3.15, .28, { bore: 0 }), 2.9, .16, 2); kn.rotateY(PI / 2); M(kn, m.steel, cs, 21.6, 0, -.8); const cp = cyl(2.5, .4, 40, 2.1); cp.rotateY(PI / 2); M(cp, m.steel, cs, 24.5, 0, -.8); const st = cyl(1.3, 1.6, 24); st.rotateY(PI / 2); M(st, m.satin, cs, 20.2, 0, -.8);
    /* bezel and crystal */
    const bz = this.part('bezel', 21); M(lathe([[17.55, 2.1], [20.15, 2.1], [20.05, 2.6], [19.5, 3.25], [18.55, 3.62], [17.85, 3.62], [17.55, 3.2], [17.55, 2.1]], 220), m.steel, bz);
    const gl = this.part('glass', 31), dome = []; for (let i = 0; i <= 24; i++) { const a = i / 24; dome.push([a * 17.6, 4.15 - .62 * a * a]); } dome.push([17.75, 3.4], [17.75, 2.9]); M(lathe(dome, 160), m.glass, gl, 0, 0, 0, false).renderOrder = 9;
    /* year ring */
    const rg = this.part('ring', 7), RG = lathe([[17.72, 1.58], [17.4, 1.55], [14.52, .92], [14.42, .72]], 240); planar(RG, 18); M(RG, m.ring, rg);
    M(ext(poly([[-.52, 17.5], [.52, 17.5], [0, 16.5]]), .5, .06), m.blue, rg, 0, 0, 1.32);
    /* dial with a window at six, applied numerals */
    const dl = this.part('dial', 0), sh = hole(disc(17.9), 0, -8.6, 5.55); M(planar(ext(sh, .55, .03, 1, 120), 18), m.dial, dl, 0, 0, .2);
    M(lathe([[5.32, -1], [5.32, .86], [5.5, .98], [5.86, .9], [5.95, .72]], 120), m.steel, dl, 0, -8.6, 0);
    const num = []; for (let h = 1; h <= 12; h++) { if (h === 6) continue; const a = h / 12 * TAU, D = digits(String(h).replace(/\d/g, d => '۰۱۲۳۴۵۶۷۸۹'[d]), h > 9 ? 2.9 : 3.15); for (const s of D.shapes) { const g = ext(s, .52, .055, 2, 6); g.translate(sin(a) * 12 - D.c.x, cos(a) * 11.95 - D.c.y, .74); num.push(g); } }
    this.nums = M(mergeGeometries(num), m.num, dl);
    /* hands */
    const hand = (L, w, tail, z, part, mat, mat2) => { const R = w * .3, side = k => { const g = new THREE.BufferGeometry(), t = [0, L, 0], b = [0, -tail, 0], e = [k * w, L * .3, 0], q = [k * w * .55, 0, 0], ri = [0, L * .3, R], r0 = [0, 0, R * .8], v = k > 0 ? [e, t, ri, q, e, ri, q, ri, r0, b, q, r0, e, q, [...q.slice(0, 2), -.22], e, [...q.slice(0, 2), -.22], [...e.slice(0, 2), -.22], t, e, [...e.slice(0, 2), -.22], t, [...e.slice(0, 2), -.22], [0, L, -.22]] : [ri, t, e, ri, e, q, r0, ri, q, r0, q, b, [...q.slice(0, 2), -.22], q, e, [...e.slice(0, 2), -.22], [...q.slice(0, 2), -.22], e, [...e.slice(0, 2), -.22], e, t, [0, L, -.22], [...e.slice(0, 2), -.22], t]; g.setAttribute('position', new THREE.Float32BufferAttribute(v.flat(), 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(new Array(v.length * 2).fill(0), 2)); g.computeVertexNormals(); return g; }; M(side(1), mat, part, 0, 0, z).material.side = 2; M(side(-1), mat2, part, 0, 0, z).material.side = 2; M(cyl(w * .95, .34, 48), mat, part, 0, 0, z - .1); };
    const yr = this.part('year', 11.5), hr = this.part('hour', 13.6), mn = this.part('min', 15.7);
    M(ext(poly([[-.16, -4.2], [.16, -4.2], [.1, 15.62], [-.1, 15.62]]), .2, .03), m.blue, yr, 0, 0, 1.62); M(ext(disc(.82, .56), .26, .04), m.blue, yr, 0, 16.42, 1.6); M(ext(disc(.95), .22, .04), m.blue, yr, 0, -4.4, 1.6); M(cyl(1.15, .26, 48), m.blue, yr, 0, 0, 1.6);
    const f1 = m.steel.clone(), f2 = m.satin.clone(); f2.color.set('#eef2f6'); f2.roughness = .5; hand(8.7, .98, 2.2, 2.08, hr, f1, f2); hand(13.5, .84, 2.6, 2.55, mn, f1, f2); M(cyl(.62, .42, 40, .5), m.blue, mn, 0, 0, 2.6);
    /* tourbillon at six: the cage is the seconds hand */
    const tb = this.part('tour', 0), T = new THREE.Group(); T.position.set(0, -8.6, 0); tb.add(T);
    M(new THREE.CircleGeometry(5.5, 80), m.hole, T, 0, 0, -1.7); M(lathe([[4.5, -2.15], [5.6, -2.15], [5.6, -1.2], [4.5, -1.2], [4.5, -2.15]], 100), m.steel, T); M(ext(gearShape(72, 4.75, .3, { bore: 4.12 }), .3, .03, 1, 4), m.brass, T, 0, 0, -1.6); M(planar(new THREE.CircleGeometry(4.05, 80), 9), m.plate, T, 0, 0, -1.24);
    const cg = this.cage = new THREE.Group(); T.add(cg);
    const arm = new THREE.Shape(); arm.moveTo(-.62, .3); arm.quadraticCurveTo(-.24, 1.6, -.2, 4.1); arm.lineTo(-.5, 4.55); arm.absarc(0, 0, 4.6, PI / 2 + .11, PI / 2 - .11, true); arm.lineTo(.2, 4.1); arm.quadraticCurveTo(.24, 1.6, .62, .3); arm.closePath();
    const ag = ext(arm, .24, .05), pil = cyl(.2, 2.05, 14); for (let i = 0; i < 3; i++) { const a = i * TAU / 3; const A = M(ag, i ? m.steel : m.blue, cg, 0, 0, .95); A.rotation.z = -a; const B = M(ag, m.steel, cg, 0, 0, -1.15); B.rotation.z = -a; M(pil, m.steel, cg, sin(a) * 4.36, cos(a) * 4.36, -1.05); }
    M(ext(disc(4.62, 4.18), .2, .04, 1, 90), m.steel, cg, 0, 0, -1.15); M(cyl(.78, .3, 40), m.steel, cg, 0, 0, .95); M(cyl(.44, .2, 30), m.gold, cg, 0, 0, 1.2); M(cyl(.24, .12, 24), m.ruby, cg, 0, 0, 1.38);
    const bl = this.bal = new THREE.Group(); bl.position.z = -.32; cg.add(bl); const wh = [ext(disc(3.62, 3.08), .42, .06, 2, 90)]; for (let i = 0; i < 2; i++) { const b = ext(poly([[-.26, -3.2], [.26, -3.2], [.26, 3.2], [-.26, 3.2]]), .2); b.rotateZ(i * PI / 2); wh.push(b); } M(mergeGeometries(wh), m.gold, bl);
    for (let i = 0; i < 12; i++) { const a = (i + .5) * TAU / 12, g = cyl(.2, .36, 12); g.rotateX(PI / 2); const o = M(g, m.gold, bl, sin(a) * 3.6, cos(a) * 3.6, .21); o.rotation.z = -a + PI; }
    const sp = []; for (let i = 0; i <= 420; i++) { const a = i / 420 * TAU * 9, r = .45 + i / 420 * 1.75; sp.push(new V3(cos(a) * r, sin(a) * r, .62)); } this.hair = M(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(sp), 900, .034, 5), m.blue, cg, 0, 0, -.32, false);
    const es = this.esc = M(ext(gearShape(15, 1.25, .42, { pointed: true, spokes: 4, hub: .3, rim: .16 }), .16, .02, 1, 6), m.steel, cg, 2.75, -1.35, -.78); M(cyl(.13, 1, 12), m.steel, cg, 2.75, -1.35, -1.1);
    /* movement, seen from behind */
    const pl = this.part('plate', -7.5), ps = hole(disc(17.6), 0, -8.6, 5.55); M(planar(ext(ps, 1.1, .1, 1, 120), 18), m.plate, pl, 0, 0, -1.05);
    const gr = this.part('gears', -14), bg = this.part('bridge', -20.5), G = this.gears = [], gear = (n, r, x, y, z, rate, mat, sp = 5, dep = .55) => { const o = M(ext(gearShape(n, r, dep, { spokes: sp, hub: 1.15, rim: .55, bore: 0 }), .34, .04, 1, 10), mat, gr, x, y, z); M(cyl(.55, .5, 24), m.steel, gr, x, y, z - .1); G.push([o, rate]); return o; };
    gear(84, 6.2, -8.4, 7.2, -1.62, 1 / 28800, m.brass, 0); gear(72, 5.4, 2.4, 3.6, -2.02, -1 / 3600, m.gold); gear(66, 4.4, 9.2, -2.2, -1.62, 1 / 480, m.gold); gear(60, 3.4, 10.6, 5.4, -2.02, -1 / 900, m.brass, 4); gear(54, 3.9, -10.4, -4.4, -1.62, -1 / 1200, m.gold); gear(48, 2.7, -4.8, -1.2, -2.02, 1 / 700, m.brass, 4);
    const B1 = new THREE.Shape(); B1.absarc(0, 0, 16.9, .42, PI - .1, false); B1.bezierCurveTo(-13, -.4, -9.5, 1.6, -6.2, .2); B1.bezierCurveTo(-3.6, -.8, -2.4, 2.2, .4, 1.7); B1.bezierCurveTo(4.4, 1, 5.6, 7.6, 9.2, 7.9); B1.bezierCurveTo(12, 8.1, 13.6, 7.4, 15.4, 6.9); hole(B1, -8.4, 7.2, 4.35); hole(B1, 1.6, 10.6, 2.75);
    const B2 = new THREE.Shape(); B2.absarc(0, 0, 16.9, .28, -.92, true); B2.bezierCurveTo(8.6, -11, 6.6, -9, 6.6, -6.4); B2.bezierCurveTo(6.6, -4, 4.6, -2.6, 4.4, -.4); B2.bezierCurveTo(4.4, 1.2, 7.4, .4, 8.4, 2.2); B2.bezierCurveTo(9.4, 4, 13, 5.2, 16.2, 4.7); hole(B2, 9.2, -2.2, 2.35);
    const B3 = new THREE.Shape(); B3.absarc(0, 0, 16.9, PI + .12, PI + 1.02, false); B3.bezierCurveTo(-7.6, -12.4, -6.4, -10, -6.6, -7.4); B3.bezierCurveTo(-6.8, -4.6, -4.4, -3.4, -5.6, -2); B3.bezierCurveTo(-7.6, .2, -12, -2.6, -16.7, -2);
    for (const [i, b] of [B1, B2, B3].entries()) { const g = planar(ext(b, 1.15, .16, 2, 60), 18); M(g, m.bridge, bg, 0, 0, -3.42); }
    // everything on the back faces away from the wearer
    const back = (g) => { g.rotateY(PI); return g; }, screw = (x, y, r = .82) => { M(back(cyl(r, .34, 32, r * .92)), m.blue, bg, x, y, -3.36); M(new THREE.BoxGeometry(r * 1.8, .17, .1), m.hole, bg, x, y, -3.7, false).rotation.z = x * 2.1 + y; }, jewel = (x, y) => { M(back(cyl(.98, .2, 32, .9)), m.gold, bg, x, y, -3.4); M(back(cyl(.62, .12, 28)), m.ruby, bg, x, y, -3.56); M(back(cyl(.14, .2, 12)), m.steel, bg, x, y, -3.6); };
    screw(-14.9, 4.6); screw(-2.4, 15); screw(11.9, 10.2); screw(14.9, 1.7); screw(11.2, -10.2); screw(-14.3, -5.4); screw(-9.4, -12); screw(5.1, 5.4, .6); jewel(2.4, 4); jewel(13.4, -4.6); jewel(-10.4, -5.4); jewel(8.2, -8.2); jewel(-3.8, 1.8);
    const rt = M(back(planar(ext(gearShape(60, 4.15, .34), .5, .07, 1, 6), 4.2)), m.snail, bg, -8.4, 7.2, -3.0), cw = M(back(planar(ext(gearShape(38, 2.6, .32), .5, .07, 1, 6), 2.7)), m.snail, bg, 1.6, 10.6, -3.0); G.push([rt, 1 / 28800], [cw, -1 / 18000]); screw(-8.4, 7.2, 1.15); screw(1.6, 10.6, .85);
    /* case back */
    const bk = this.part('back', -37), bR = lathe([[14.9, -4.05], [14.9, -4.75], [15.25, -4.95], [18.7, -4.95], [19.2, -4.5], [19.2, -4.05]], 220); planar(bR, 20); { const u = bR.attributes.uv; for (let i = 0; i < u.count; i++) u.setX(i, 1 - u.getX(i)); } M(bR, m.back, bk); M(cyl(14.95, .3, 100), m.glass, bk, 0, 0, -4.7, false).renderOrder = 9;
    for (let i = 0; i < 6; i++) { const a = (i + .5) / 6 * TAU + .13; M(back(cyl(.5, .1, 20)), m.dark, bk, sin(a) * 18.35, cos(a) * 18.35, -4.92, false); }
    /* strap */
    this.strap = [1, -1].map(sg => { const g = this.part('strap' + sg); const n = 70, k = 26, P = [], U = [], I = [], ST = []; let y = 19.4, z = -1.7, th = .1; const L = 72, ds = L / n;
      for (let i = 0; i <= n; i++) { const t = i / n, w = (10 - 1.7 * t) * (1 + 0), h = lerp(1.95, 1.15, t); for (let j = 0; j <= k; j++) { const a = j / k * TAU, cx = Math.sign(cos(a)) * abs(cos(a)) ** .32, sy = Math.sign(sin(a)) * abs(sin(a)) ** .5; const X = cx * w, H = sy * h * (sy > 0 ? 1 + .22 * (1 - (X / w) ** 2) - .12 * smooth(clamp((abs(X) - w * .84) / (w * .1))) : 1); P.push(X, sg * (y + sin(th) * H), z + cos(th) * H); U.push(X / 22 + .5, t * 2); } if (i > 1 && i % 1 === 0) ST.push([w * .885, y, z, th, h]); y += cos(th) * ds; z -= sin(th) * ds; th += ds / (26 + 6 * t); }
      for (let i = 0; i < n; i++) for (let j = 0; j < k; j++) { const a = i * (k + 1) + j, b = a + k + 1; sg > 0 ? I.push(a, a + 1, b, b, a + 1, b + 1) : I.push(a, b, a + 1, b, b + 1, a + 1); }
      const G2 = new THREE.BufferGeometry(); G2.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); G2.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); G2.setIndex(I); G2.computeVertexNormals(); const lt = M(G2, m.leather, g); lt.material.side = 2; lt.receiveShadow = false;
      const inst = new THREE.InstancedMesh(new THREE.CapsuleGeometry(.13, .42, 3, 8), m.thread, ST.length * 2), o = new THREE.Object3D(); ST.forEach(([w, y, z, th, h], i) => [1, -1].forEach((s, q) => { o.position.set(s * w, sg * (y + sin(th) * h * 1.02), z + cos(th) * h * 1.02); o.rotation.set(sg * -th, 0, s * .12); o.updateMatrix(); inst.setMatrixAt(i * 2 + q, o.matrix); })); g.add(inst);
      const bar = cyl(.6, 20, 16); bar.rotateY(PI / 2); M(bar, m.steel, g, -10, sg * 21.3, -2.2); return g; });
  }
  set({ dial, strap, metal }) {
    const m = this.m;
    if (dial) { this.dial = dial; const k = 'd_' + dial; this.tx[k] ||= tex(dialCanvas(dial)); m.dial.map = this.tx[k]; m.dial.needsUpdate = true; this.nums.material = dial === 'moon' ? m.blue : m.num; }
    if (strap) { m.leather.color.set({ navy: '#172856', grey: '#8d97a4', turquoise: '#2c7f8a', black: '#1c2026' }[strap]); m.edge.color.copy(m.leather.color).multiplyScalar(.5); }
    if (metal) { const rose = metal === 'rose'; m.steel.color.set(rose ? '#e6b193' : '#dde2e8'); m.satin.color.set(rose ? '#d8a486' : '#c6cdd6'); }
    this.wake();
  }
  size() { const e = this.canvas.parentElement, w = e.clientWidth, h = e.clientHeight; if (!w || !h) return; this.w = w; this.h = h; this.r.setPixelRatio(min(devicePixelRatio, w < 700 ? 2 : 1.75)); this.r.setSize(w, h, false); this.cam.aspect = w / h; this.cam.updateProjectionMatrix(); this.wake(); this.o.onsize && this.o.onsize(); }
  /* p: x,y = where the target sits on screen (-1..1), d = distance, tx,ty = point on the watch to look at, rx,ry,rz = turn, ex = how far apart */
  pose(p) { Object.assign(this.p, p); this.wake(); }
  clock(now) {                                                                    // every hand from one instant, always on Tehran time (UTC+3:30, no summer time since 2022)
    const f = season(now).f, off = -210 * 6e4, ms = ((now - off) % 864e5 + 864e5) % 864e5, s = ms / 1000;
    this.parts.year.rotation.z = -f * TAU; this.parts.hour.rotation.z = -s / 43200 * TAU; this.parts.min.rotation.z = -s / 3600 * TAU;
    this.cage.rotation.z = -floor(s * 6) / 360 * TAU; const w = s * 3 * TAU, a = sin(w); this.bal.rotation.z = a * 4.2; this.hair.scale.setScalar(1 + a * .035); this.hair.rotation.z = a * .5; this.esc.rotation.z = floor(s * 6) * TAU / 30; for (const [g, r] of this.gears) g.rotation.z = s * r * TAU * 14;
  }
  project(v, part) { const p = v.clone(); if (part) p.z += this.parts[part].userData.z * this.p.ex; p.applyMatrix4(this.root.matrixWorld).project(this.cam); return [(p.x + 1) / 2 * this.w, (1 - p.y) / 2 * this.h]; }
  wake() { if (!this.raf && this.seen !== false && !document.hidden) this.raf = requestAnimationFrame(this.tick); }
  tick(t) {
    this.raf = 0; if (document.hidden || !this.seen) return;
    this.o.before && this.o.before(t); const p = this.p, now = this.time || new Date(), R = this.root; this.clock(now);
    for (const n in this.parts) this.parts[n].position.z = this.parts[n].userData.z * p.ex;
    this.strap.forEach((g, i) => { const k = 1 - p.strap; g.visible = p.strap > .01; g.position.y = (i ? -1 : 1) * smooth(k) * 95; });
    this.m.glass.opacity = lerp(.05, .2, p.ex);
    R.rotation.set(p.rx, p.ry, p.rz, 'XYZ'); R.updateMatrixWorld(true);
    const c = this.cam, half = Math.tan(c.fov * PI / 360) * p.d, a = new V3(p.tx, p.ty, 0).applyMatrix4(R.matrixWorld);
    c.position.set(a.x - p.x * half * c.aspect, a.y - p.y * half, p.d); c.rotation.set(0, 0, 0); c.updateMatrixWorld();
    this.sun.target.position.set(0, 0, 0);
    this.o.frame && this.o.frame(now, t); this.r.render(this.s, c); if (!this.first) { this.first = 1; this.o.ready && this.o.ready(); }
    if (!this.o.still) this.wake();
  }
}
