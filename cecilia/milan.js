// Milan, about 1490: the ducal court of the Castello Sforzesco, red brick, swallow-tailed merlons and a painted loggia.
import * as THREE from 'three';
import { World, rnd, tex } from '../engine/world.js';
const B = (a, b, c) => new THREE.BoxGeometry(a, b, c), C = (a, b, h, n = 20) => new THREE.CylinderGeometry(a, b, h, n);
const W = 26, N = -34, S = 34; // half width of the court, north and south walls
export class Milan extends World {
  constructor(scene, renderer, { hi = true } = {}) { super(scene, renderer, { hi, bare: true }); this.build(); this.setTime('golden'); }
  build() {
    this.times = {
      golden: { d: [-0.55, 0.55, 0.60], c: [1, 0.90, 0.72], i: 3.6, top: [0.10, 0.23, 0.48], mid: [0.36, 0.52, 0.70], hor: [0.83, 0.79, 0.70], den: 0.0026, env: 0.75, e: 1.0, gnd: [0.34, 0.26, 0.19] },
      dusk: { d: [-0.85, 0.20, 0.45], c: [1, 0.50, 0.24], i: 2.6, top: [0.06, 0.08, 0.20], mid: [0.26, 0.22, 0.34], hor: [0.74, 0.42, 0.26], den: 0.0032, env: 1.2, e: 1.12, gnd: [0.28, 0.18, 0.12] },
      morning: { d: [0.60, 0.40, 0.65], c: [1, 0.84, 0.66], i: 3.0, top: [0.20, 0.33, 0.52], mid: [0.52, 0.61, 0.70], hor: [0.88, 0.81, 0.70], den: 0.0060, env: 0.8, e: 1.0, gnd: [0.32, 0.26, 0.20] } };
    this.meshH = () => 0; this.light(); this.skyU.cl.value = 0.9; this.mats(); this.paving(); this.walls(); this.towers(); this.loggia(); this.garden(); this.well(); this.flush(); this.birds();
  }
  mats() {
    super.mats(); const M = (n, c, s, r = 0.9, ns = 1) => { const m = new THREE.MeshStandardMaterial({ ...tex(n), roughness: r }); m.color.setRGB(...c); m.normalScale.setScalar(ns); m.userData.s = s; return m; }, K = (c, r = 0.7, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: r, ...o });
    Object.assign(this.m, { cotto: M('brick', [1.05, 0.66, 0.50], 0.42, 0.95, 0.8), court: M('cobble', [0.80, 0.72, 0.62], 0.7, 0.9, 0.7), path: M('klinker', [1.2, 0.85, 0.66], 0.6, 0.85), ashlar: M('stone', [1.25, 1.17, 1.02], 0.4, 0.85), marble: M('plaster', [2.2, 2.1, 1.9], 0.5, 0.5, 0.4), intonaco: M('plaster', [2.1, 1.75, 1.25], 0.3), coppi: M('roof', [1.2, 0.72, 0.48], 0.5),
      dark: K(0x130e0a, 0.95), glass: K(0x20262a, 0.15, { metalness: 0.3 }), oak: K(0x4a3018, 0.8), iron: K(0x2a2622, 0.5, { metalness: 0.7 }), azure: K(0x1f3f86, 0.75), vermil: K(0x8e2417, 0.75), white: K(0xd9d0bc, 0.8), gilt: K(0xa98238, 0.35, { metalness: 0.75 }), green: K(0x2f4a20, 0.95), leaf: K(0x45662a, 0.95), rose: K(0xa62a3a, 0.8), water: K(0x2c4a46, 0.08, { metalness: 0.4 }), banner: K(0xd8cfb8, 0.9, { side: THREE.DoubleSide }) });
  }
  ground = () => 0;
  blocked(x, z) {
    if (Math.abs(x) > W - 1.2 || z < N + 1.4 || z > S - 1.4) return true;
    for (const [cx, cz, r] of this.col) if ((x - cx) ** 2 + (z - cz) ** 2 < (r + 0.28) ** 2) return true;
    for (const b of this.boxes) if (Math.abs(x - b.x) < b.w / 2 + 0.28 && Math.abs(z - b.z) < b.d / 2 + 0.28) return true; return false;
  }
  paving() {
    this.put('court', new THREE.PlaneGeometry(400, 400, 20, 20).rotateX(-Math.PI / 2), 0, 0, 0);
    this.put('path', B(5, 0.03, S - N - 2), 0, 0.005, 0); this.put('path', B(2 * W - 2, 0.03, 4), 0, 0.007, 2);
    for (const x of [-2.6, 2.6]) this.put('marble', B(0.28, 0.04, S - N - 2), x, 0.008, 0);
  }
  // an arched opening in a wall that faces +z after rotation r
  arch(x, y, z, w, h, r, glass = 'glass', frame = 'cotto') {
    const sh = (hw, hh) => { const s = new THREE.Shape(); s.moveTo(-hw, 0); s.lineTo(hw, 0); s.lineTo(hw, hh); s.absarc(0, hh, hw, 0, Math.PI); s.lineTo(-hw, 0); return s; };
    const ring = sh(w / 2 + 0.22, h); ring.holes.push(sh(w / 2, h)); this.put(frame, new THREE.ExtrudeGeometry(ring, { depth: 0.22, bevelEnabled: false }), x, y, z, r);
    this.put(glass, new THREE.ShapeGeometry(sh(w / 2, h)), x, y, z, r, [0, 0, 0.04]); this.put('marble', B(w + 0.6, 0.14, 0.4), x, y - 0.07, z, r, [0, 0, 0.1]);
    if (glass === 'glass') this.put('marble', B(0.09, h + w / 2, 0.08), x, y + (h + w / 2) / 2, z, r, [0, 0, 0.09]);
  }
  merlons(x0, z0, x1, z1, y, mat = 'cotto') {
    const L = Math.hypot(x1 - x0, z1 - z0), n = Math.round(L / 2), r = -Math.atan2(z1 - z0, x1 - x0), s = new THREE.Shape();
    s.moveTo(-0.55, 0); s.lineTo(0.55, 0); s.lineTo(0.55, 1.5); s.lineTo(0.28, 1.5); s.quadraticCurveTo(0, 0.75, -0.28, 1.5); s.lineTo(-0.55, 1.5); s.lineTo(-0.55, 0);
    for (let i = 0; i < n; i++) { const t = (i + 0.5) / n, g = new THREE.ExtrudeGeometry(s, { depth: 0.6, bevelEnabled: false }); g.translate(0, 0, -0.3); this.put(mat, g, x0 + (x1 - x0) * t, y, z0 + (z1 - z0) * t, r); }
  }
  walls() {
    const h = 13;
    for (const [x, z, w, d, r] of [[0, N, 2 * W, 2, 0], [0, S, 2 * W, 2, Math.PI], [-W, 0, S - N, 2, Math.PI / 2], [W, 0, S - N, 2, -Math.PI / 2]]) {
      const P = (m, g, ox, oy, oz) => this.put(m, g, x, 0, z, r, [ox, oy, oz]);
      P('cotto', B(w, h, d), 0, h / 2, 0); P('ashlar', B(w, 1.4, d + 0.3), 0, 0.7, 0); P('marble', B(w, 0.3, d + 0.35), 0, 5.6, 0); P('cotto', B(w, 0.7, d + 0.7), 0, h + 0.1, 0);
      for (let u = -w / 2 + 1; u < w / 2 - 0.5; u += 0.9) P('cotto', B(0.4, 0.55, 0.5), u, h - 0.5, d / 2 + 0.1);   // corbels
      const front = d / 2 + 0.01, c = Math.cos(r), sn = Math.sin(r), at = (u, y) => [x + u * c + front * sn, y, z - u * sn + front * c];
      for (let u = -w / 2 + 5; u <= w / 2 - 4; u += 6) { if (r === 0 && Math.abs(u) < 5) continue; if (Math.abs(r) === Math.PI / 2 && r > 0) continue; this.arch(...at(u, 7.0), 1.5, 2.2, r); this.arch(...at(u, 2.0), 1.1, 1.3, r); }
      const a = [x + (w / 2) * c, z - (w / 2) * sn], b = [x - (w / 2) * c, z + (w / 2) * sn]; this.merlons(b[0], b[1], a[0], a[1], h + 0.45);
    }
    // the gate, under the ducal arms
    this.arch(0, 0, N + 1.02, 4.4, 4.2, 0, 'dark', 'ashlar'); for (const s of [-1, 1]) { this.put('oak', B(2.1, 4.3, 0.25), s * 2.9, 2.15, N + 2.0, s * -1.15); }
    this.put('marble', B(3.4, 4.0, 0.3), 0, 10.0, N + 1.1); this.put('azure', B(2.6, 3.0, 0.1), 0, 10.0, N + 1.3);
    // the viper of the Visconti and Sforza
    const pts = []; for (let i = 0; i <= 60; i++) { const t = i / 60; pts.push(new THREE.Vector3(Math.sin(t * Math.PI * 5) * 0.42 * (1 - t * 0.35), -1.25 + t * 2.3, 0)); } const snake = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 90, 0.14, 8); this.put('gilt', snake, 0, 10.0, N + 1.45); this.put('gilt', new THREE.SphereGeometry(0.26, 12, 10).scale(1.4, 0.9, 0.8), 0.12, 11.15, N + 1.45);
    for (const s of [-1, 1]) for (const [m, k] of [['white', 0], ['vermil', 1]]) this.put(m, B(0.65, 5.2, 0.08), s * (6.5 + k * 0.65), 8.0, N + 1.2);
  }
  towers() {
    for (const sx of [-1, 1]) for (const z of [N, S]) { const x = sx * W; this.put('ashlar', C(6.4, 6.9, 17, 40), x, 8.5, z); for (let y = 1; y < 17; y += 1.15) this.put('ashlar', C(6.62 - y * 0.014, 6.66 - y * 0.014, 0.35, 40), x, y, z); this.put('cotto', C(7.2, 6.5, 1.4, 40), x, 17.6, z); this.put('cotto', C(6.6, 6.6, 2.6, 40), x, 19.5, z); this.put('coppi', new THREE.ConeGeometry(7.6, 4.2, 40), x, 22.9, z); this.col.push([x, z, 6.9]); }
    // the tall gate tower
    const z = N - 3; const stage = (y, w, h, m) => { this.put(m, B(w, h, w), 0, y + h / 2, z); this.put('marble', B(w + 0.7, 0.35, w + 0.7), 0, y + h, z); };
    stage(12, 10, 13, 'cotto'); for (const [a, b] of [[-5, -5], [5, -5]]) this.merlons(a, z + 5, b, z + 5, 25.3);
    this.merlons(-5, z + 5, 5, z + 5, 25.3); stage(25, 6.4, 8, 'cotto'); stage(33, 3.8, 4, 'intonaco'); this.put('coppi', new THREE.ConeGeometry(2.9, 3, 8), 0, 38.6, z);
    for (const [y, w, n] of [[18, 10, 3], [28, 6.4, 2], [34, 3.8, 1]]) for (let i = 0; i < n; i++) this.arch((i - (n - 1) / 2) * 2.4, y, z + w / 2 + 0.01, 1.2, 1.6, 0, 'dark', 'marble');
    this.put('white', C(1.5, 1.5, 0.15, 32).rotateX(Math.PI / 2), 0, 22.6, z + 5.1); this.put('iron', B(0.1, 1.1, 0.05), 0, 23.0, z + 5.22); this.put('iron', B(0.75, 0.09, 0.05), 0.3, 22.6, z + 5.22);
  }
  column(x, z, h = 3.4) {
    this.put('ashlar', B(0.62, 0.32, 0.62), x, 0.16, z); this.put('marble', C(0.28, 0.31, 0.2, 20), x, 0.42, z); this.put('marble', C(0.19, 0.23, h, 20), x, 0.52 + h / 2, z);
    this.put('marble', C(0.36, 0.2, 0.46, 8), x, 0.75 + h, z); this.put('marble', B(0.72, 0.14, 0.72), x, 1.05 + h, z); this.col.push([x, z, 0.32]);
  }
  loggia() { // along the west side
    const x = -W + 6.5, h = 3.4, y = 1.12 + h, step = 3.6, z0 = -23.4, n = 13;
    for (let i = 0; i <= n; i++) this.column(x, z0 + i * step, h);
    const sh = new THREE.Shape(), hw = step / 2, r = hw - 0.22; sh.moveTo(-hw, 0); sh.lineTo(-r, 0); sh.absarc(0, 0, r, Math.PI, 0, true); sh.lineTo(hw, 0); sh.lineTo(hw, 2.6); sh.lineTo(-hw, 2.6); sh.lineTo(-hw, 0);
    for (let i = 0; i < n; i++) { const g = new THREE.ExtrudeGeometry(sh, { depth: 0.55, bevelEnabled: false, curveSegments: 20 }); g.translate(0, 0, -0.28); const zc = z0 + (i + 0.5) * step; this.put('intonaco', g, x, y, zc, Math.PI / 2);
      this.put('marble', new THREE.TorusGeometry(r + 0.06, 0.08, 6, 24, Math.PI), x, y, zc, Math.PI / 2, [0, 0, 0.3]); this.put(i % 2 ? 'azure' : 'vermil', C(0.34, 0.34, 0.06, 24).rotateZ(Math.PI / 2), x + 0.31, y + 1.75, z0 + i * step); this.put('gilt', new THREE.TorusGeometry(0.36, 0.05, 6, 24).rotateY(Math.PI / 2), x + 0.35, y + 1.75, z0 + i * step); }
    const len = n * step, zm = z0 + len / 2; this.put('marble', B(0.8, 0.22, len + 0.6), x, y + 2.7, zm);
    this.put('intonaco', B(0.5, 3.2, len), x, y + 4.4, zm); for (let i = 0; i < n; i++) this.arch(x + 0.26, y + 3.5, z0 + (i + 0.5) * step, 1.2, 1.3, Math.PI / 2, 'glass', 'marble');
    const roof = B(7.6, 0.25, len + 1); roof.rotateZ(-0.17); this.put('coppi', roof, x - 3.0, y + 6.7, zm);
    this.put('path', B(5.6, 0.06, len), x - 3.1, 0.02, zm);
    for (let z = z0 + 3; z < z0 + len; z += 7.2) { this.put('oak', B(0.6, 0.45, 2.2), -W + 1.5, 0.23, z); this.arch(-W + 1.02, 0, z + 3.6, 1.8, 2.4, Math.PI / 2, 'dark', 'ashlar'); }
  }
  garden() { // clipped box beds and rose bushes along the east
    for (const z of [-22, -10, 12, 24]) { const cx = 13, w = 9, d = 7;
      for (const [x, zz, a, b] of [[cx, z - d / 2, w, 0.5], [cx, z + d / 2, w, 0.5], [cx - w / 2, z, 0.5, d], [cx + w / 2, z, 0.5, d]]) this.put('green', B(a, 0.55, b), x, 0.28, zz);
      this.boxes.push({ x: cx, z, w: w + 0.5, d: d + 0.5, r: 0 });
      for (let i = 0; i < 150; i++) { const x = cx + (rnd() - 0.5) * (w - 1), zz = z + (rnd() - 0.5) * (d - 1), s = 0.14 + rnd() * 0.24, g = new THREE.IcosahedronGeometry(s, 1); this.put('leaf', g, x, s * 0.7, zz); if (rnd() < 0.55) this.put(rnd() < 0.7 ? 'rose' : 'white', new THREE.IcosahedronGeometry(0.06, 0), x + (rnd() - 0.5) * s, s * 1.6, zz + (rnd() - 0.5) * s); }
      for (const [u, v] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) { this.put('green', new THREE.SphereGeometry(0.55, 14, 10), cx + u * w / 2, 1.05, z + v * d / 2); this.put('green', C(0.09, 0.09, 0.6, 8), cx + u * w / 2, 0.6, z + v * d / 2); } }
  }
  well() {
    const x = -8, z = -6; this.put('ashlar', C(2.0, 2.0, 0.2, 8), x, 0.1, z); this.put('marble', new THREE.LatheGeometry([[1.15, 0], [1.3, 0], [1.25, 0.8], [1.4, 0.95], [1.05, 0.95], [1.0, 0.2]].map(a => new THREE.Vector2(...a)), 8), x, 0.2, z); this.put('water', C(1.0, 1.0, 0.03, 8), x, 0.7, z);
    for (const s of [-1, 1]) this.put('iron', C(0.05, 0.05, 2.2, 8), x + s * 1.2, 2.2, z); this.put('iron', new THREE.TorusGeometry(1.2, 0.05, 6, 24, Math.PI), x, 3.3, z); this.put('iron', new THREE.TorusGeometry(0.2, 0.04, 6, 16), x, 4.25, z); this.col.push([x, z, 1.5]);
  }
}
