// Nuremberg, 1500: the Hauptmarkt, with the Schöner Brunnen, the Frauenkirche, timber-framed houses and the Kaiserburg on its rock.
import * as THREE from 'three';
import { World, rnd, tex } from '../engine/world.js';
const B = (a, b, c) => new THREE.BoxGeometry(a, b, c), C = (a, b, h, n = 20) => new THREE.CylinderGeometry(a, b, h, n);
const W = 24, N = -30, S = 34, FX = 7, FZ = -6; // half width of the square, north and south fronts, the fountain
export class Nuremberg extends World {
  constructor(scene, renderer, { hi = true } = {}) { super(scene, renderer, { hi, bare: true }); this.build(); this.setTime('golden'); }
  build() {
    this.times = {
      golden: { d: [-0.55, 0.52, 0.65], c: [1, 0.89, 0.70], i: 3.6, top: [0.10, 0.23, 0.48], mid: [0.36, 0.52, 0.70], hor: [0.83, 0.79, 0.70], den: 0.0028, env: 0.75, e: 1.0, gnd: [0.32, 0.26, 0.20] },
      dusk: { d: [-0.85, 0.20, 0.45], c: [1, 0.50, 0.24], i: 2.6, top: [0.06, 0.08, 0.20], mid: [0.26, 0.22, 0.34], hor: [0.74, 0.42, 0.26], den: 0.0034, env: 1.2, e: 1.12, gnd: [0.28, 0.18, 0.12] },
      morning: { d: [0.60, 0.40, 0.65], c: [1, 0.84, 0.66], i: 3.0, top: [0.20, 0.33, 0.52], mid: [0.52, 0.61, 0.70], hor: [0.86, 0.80, 0.70], den: 0.0065, env: 0.8, e: 1.0, gnd: [0.30, 0.25, 0.20] } };
    this.meshH = () => 0; this.light(); this.skyU.cl.value = 1.1; this.mats(); this.paving(); this.houses(); this.church(); this.fountain(); this.castle(); this.market(); this.easel(); this.flush(); this.birds();
  }
  mats() {
    super.mats(); const M = (n, c, s, r = 0.9, ns = 1) => { const m = new THREE.MeshStandardMaterial({ ...tex(n), roughness: r }); m.color.setRGB(...c); m.normalScale.setScalar(ns); m.userData.s = s; return m; }, K = (c, r = 0.7, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: r, ...o });
    Object.assign(this.m, { setts: M('cobble', [0.62, 0.57, 0.52], 0.75, 0.85), sand: M('stone', [1.22, 1.02, 0.86], 0.4, 0.9, 0.5), ashlar: M('stone', [1.35, 1.24, 1.06], 0.4, 0.85, 0.5), rock: M('stone', [0.82, 0.62, 0.48], 0.14, 0.98), lime: M('plaster', [2.25, 2.05, 1.65], 0.3), ochre: M('plaster', [2.05, 1.45, 0.75], 0.3), ox: M('plaster', [1.6, 0.80, 0.55], 0.3), sage: M('plaster', [1.5, 1.55, 1.15], 0.3), tile: M('roof', [1.15, 0.55, 0.38], 0.5), slate: M('roof', [0.38, 0.40, 0.44], 0.5),
      beam: K(0x3a2414, 0.85), dark: K(0x130e0a, 0.95), glass: K(0x2a3136, 0.15, { metalness: 0.3 }), lead: K(0x4c5356, 0.5, { metalness: 0.4 }), gilt: K(0xb08c3c, 0.35, { metalness: 0.75 }), azure: K(0x2a4a8c, 0.75), vermil: K(0x8e2417, 0.75), white: K(0xd9d0bc, 0.85, { side: THREE.DoubleSide }), water: K(0x34524e, 0.08, { metalness: 0.4 }), awn: K(0x8c3b26, 0.9, { side: THREE.DoubleSide }), wicker: K(0x8a6a38, 0.9), apple: K(0x93271c, 0.55), green: K(0x47602a, 0.85), bread: K(0xb0782c, 0.8) });
  }
  ground = () => 0;
  blocked(x, z) {
    if (Math.abs(x) > W - 1.4 || z < N + 1.4 || z > S - 1.4) return true;
    for (const [cx, cz, r] of this.col) if ((x - cx) ** 2 + (z - cz) ** 2 < (r + 0.28) ** 2) return true;
    for (const b of this.boxes) { const c = Math.cos(b.r || 0), s = Math.sin(b.r || 0), dx = x - b.x, dz = z - b.z; if (Math.abs(dx * c - dz * s) < b.w / 2 + 0.28 && Math.abs(dx * s + dz * c) < b.d / 2 + 0.28) return true; } return false;
  }
  paving() {
    this.put('setts', new THREE.PlaneGeometry(700, 700, 40, 40).rotateX(-Math.PI / 2), 0, 0, 0);
    for (const s of [-1, 1]) this.put('ashlar', B(0.5, 0.02, S - N - 4), s * (W - 4), 0.004, (S + N) / 2);
  }
  // a timber-framed burgher's house, front facing +z after turning by r, gable to the street
  house(x, z, r, w, mat, floors) {
    const d = 9, P = (m, g, ox, oy, oz) => this.put(m, g, x, 0, z, r, [ox, oy, oz]), g0 = 3.6, fh = 2.7, h = g0 + floors * fh;
    P('sand', B(w, g0, d), 0, g0 / 2, -d / 2);
    const door = new THREE.Shape(); door.moveTo(-0.75, 0); door.lineTo(0.75, 0); door.lineTo(0.75, 1.9); door.absarc(0, 1.9, 0.75, 0, Math.PI); door.lineTo(-0.75, 0);
    P('dark', new THREE.ShapeGeometry(door), -w * 0.2, 0, 0.02); P('beam', B(1.5, 1.2, 0.1), w * 0.24, 1.85, 0.03); P('glass', B(1.2, 0.95, 0.05), w * 0.24, 1.85, 0.09); P('ashlar', B(1.8, 0.14, 0.35), w * 0.24, 1.18, 0.12);
    const frame = (y, hw, out, hh) => { // beams, braces and windows on one storey
      const n = Math.max(2, Math.round(hw / 1.25)), sw = hw / n;
      P('beam', B(hw + 0.1, 0.2, 0.12), 0, y + 0.08, out + 0.04); P('beam', B(hw + 0.1, 0.16, 0.12), 0, y + hh - 0.08, out + 0.04);
      for (let i = 0; i <= n; i++) P('beam', B(0.16, hh, 0.1), -hw / 2 + i * sw, y + hh / 2, out + 0.03);
      for (let i = 0; i < n; i++) { const cx = -hw / 2 + sw * (i + 0.5);
        if (i % 2 === (n > 2 ? 1 : 0)) { P('glass', B(sw * 0.62, hh * 0.46, 0.05), cx, y + hh * 0.58, out + 0.03); for (const dx of [-0.31, 0, 0.31]) P('beam', B(0.06, hh * 0.50, 0.06), cx + dx * sw, y + hh * 0.58, out + 0.07); for (const dy of [-0.23, 0.23]) P('beam', B(sw * 0.68, 0.08, 0.1), cx, y + hh * (0.58 + dy), out + 0.07); }
        else for (const s of [-1, 1]) { const L = Math.hypot(sw * 0.9, hh * 0.86), k = B(L, 0.11, 0.07); k.rotateZ(s * Math.atan2(hh * 0.86, sw * 0.9)); P('beam', k, cx, y + hh / 2, out + 0.02); } } };
    for (let f = 0; f < floors; f++) { const y = g0 + f * fh, out = 0.18 * (f + 1); P(mat, B(w, fh, d), 0, y + fh / 2, -d / 2 + out); P('beam', B(w + 0.06, 0.18, 0.24), 0, y, out - 0.08); frame(y, w - 0.1, out, fh); }
    const out = 0.18 * floors, rise = w * 0.78, tri = new THREE.Shape(); tri.moveTo(-w / 2, 0); tri.lineTo(0, rise); tri.lineTo(w / 2, 0);
    P(mat, new THREE.ExtrudeGeometry(tri, { depth: d, bevelEnabled: false }), 0, h, -d + out);
    frame(h, w * 0.64, out + 0.02, rise * 0.3); frame(h + rise * 0.34, w * 0.36, out + 0.02, rise * 0.24); P('beam', B(0.16, rise * 0.34, 0.1), 0, h + rise * 0.74, out + 0.04);
    const a = Math.atan2(rise, w / 2), L = Math.hypot(rise, w / 2) + 0.35;
    for (const s of [-1, 1]) { const rf = B(L, 0.16, d + 0.5); rf.rotateZ(-s * a); P('tile', rf, s * w / 4, h + rise / 2 + 0.1, -d / 2 + out); const bg = B(L, 0.22, 0.14); bg.rotateZ(-s * a); P('beam', bg, s * w / 4, h + rise / 2, out + 0.1); }
    P('ashlar', B(0.7, 2.2, 0.7), w * 0.2, h + rise * 0.7, -d * 0.6);
  }
  houses() {
    const M = ['lime', 'ochre', 'lime', 'ox', 'lime', 'sage']; let k = 0;
    const row = (from, to, at) => { let t = from; while (t < to - 4) { const w = Math.min(to - t, 5.6 + rnd() * 2.6); at(t + w / 2, w, M[k++ % 6], rnd() < 0.45 ? 3 : 2); t += w + 0.05; } };
    for (const s of [-1, 1]) row(N, S, (z, w, m, f) => this.house(s * W, z, -s * Math.PI / 2, w, m, f));
    row(-W, W, (x, w, m, f) => this.house(x, S, Math.PI, w, m, f));
    row(-W, -9, (x, w, m, f) => this.house(x, N, 0, w, m, f)); row(11, W, (x, w, m, f) => this.house(x, N, 0, w, m, f));
  }
  // the Frauenkirche closing the east side: a stepped, pinnacled gable over a porch
  church() {
    const z = N - 0.5, x = 1, P = (m, g, ox, oy, oz) => this.put(m, g, x, 0, z, 0, [ox, oy, oz]);
    P('sand', B(18, 13, 12), 0, 6.5, -6);
    const arch = (hw, h) => { const s = new THREE.Shape(); s.moveTo(-hw, 0); s.lineTo(hw, 0); s.lineTo(hw, h); s.quadraticCurveTo(hw * 0.8, h + hw, 0, h + hw * 1.5); s.quadraticCurveTo(-hw * 0.8, h + hw, -hw, h); s.lineTo(-hw, 0); return s; };
    P('sand', B(8, 7.2, 3), 0, 3.6, 1.2); for (const [hw, o] of [[1.9, 2.72], [1.55, 2.74]]) P(hw > 1.7 ? 'ashlar' : 'dark', new THREE.ShapeGeometry(arch(hw, 3.0)), 0, 0, o);
    P('ashlar', B(8.4, 0.35, 3.4), 0, 7.35, 1.2); P('sand', B(3.4, 4.4, 2.4), 0, 9.7, 0.9); P('glass', new THREE.ShapeGeometry(arch(0.9, 2.0)), 0, 8.1, 2.12); P('tile', new THREE.ConeGeometry(2.5, 2.8, 4).rotateY(Math.PI / 4), 0, 13.3, 0.9);
    for (const u of [-6.4, 6.4]) { P('ashlar', new THREE.ShapeGeometry(arch(1.25, 5.2)), u, 2.4, 0.03); P('glass', new THREE.ShapeGeometry(arch(1.0, 5.2)), u, 2.4, 0.06); for (const dx of [-0.34, 0.34]) P('ashlar', B(0.1, 5.6, 0.1), u + dx, 5.2, 0.1); }
    for (let i = 0; i < 7; i++) { const w = 18 - i * 2.4, y = 13 + i * 1.9; P('sand', B(w, 1.9, 1.0), 0, y + 0.95, -0.6); P('ashlar', B(w + 0.3, 0.22, 1.2), 0, y + 1.9, -0.6); for (const s of [-1, 1]) { P('ashlar', B(0.5, 2.0, 0.5), s * (w / 2 - 0.25), y + 2.2, -0.6); P('ashlar', new THREE.ConeGeometry(0.42, 1.5, 4), s * (w / 2 - 0.25), y + 3.9, -0.6); } for (let q = -Math.floor(w / 5); q <= Math.floor(w / 5); q++) P('dark', B(0.5, 1.2, 0.05), q * 2.0, y + 0.9, -0.08); }
    for (const s of [-1, 1]) { const rf = B(13.4, 0.25, 11.5); rf.rotateZ(-s * 0.94); P('tile', rf, s * 4.6, 18.6, -6.8); }
    P('ashlar', B(1.4, 3, 1.4), 0, 27.6, -0.6); P('slate', new THREE.ConeGeometry(1.2, 4, 8), 0, 31.1, -0.6); P('gilt', new THREE.SphereGeometry(0.28, 12, 10), 0, 33.3, -0.6);
    this.boxes.push({ x, z: z + 1.2, w: 8.2, d: 3.4 });
  }
  // the Schöner Brunnen: an eight-sided basin and a Gothic spire of painted and gilded figures
  fountain() {
    const P = (m, g, y, ox = 0, oz = 0) => this.put(m, g, FX + ox, y, FZ + oz);
    for (let i = 0; i < 2; i++) P('ashlar', C(5.2 - i * 0.7, 5.2 - i * 0.7, 0.18, 8).rotateY(Math.PI / 8), 0.09 + i * 0.18);
    P('sand', new THREE.LatheGeometry([[3.5, 0], [3.9, 0], [3.75, 0.2], [3.75, 1.0], [3.95, 1.15], [3.95, 1.3], [3.5, 1.3], [3.45, 0.3]].map(a => new THREE.Vector2(...a)), 8).rotateY(Math.PI / 8), 0.36); P('water', C(3.5, 3.5, 0.04, 8).rotateY(Math.PI / 8), 1.35);
    let y = 0.36; const tiers = [[1.15, 3.2], [0.92, 2.9], [0.72, 2.6], [0.52, 2.3]];
    tiers.forEach(([r, h], t) => { P('ashlar', C(r * 0.55, r * 0.6, h, 8), y + h / 2);
      for (let i = 0; i < 8; i++) { const a = (i + 0.5) / 8 * Math.PI * 2, ox = Math.sin(a) * r, oz = Math.cos(a) * r; P('ashlar', B(0.13, h * 0.8, 0.13), y + h * 0.4, ox, oz); P('gilt', new THREE.ConeGeometry(0.11, 0.9 - t * 0.1, 6), y + h * 0.8 + 0.4, ox, oz);
        if (t < 3) { const m = ['azure', 'vermil', 'gilt', 'white'][(i + t) % 4], fx = Math.sin(a) * r * 0.78, fz = Math.cos(a) * r * 0.78; P(m, C(0.07, 0.19, 0.75, 10), y + h * 0.38, fx, fz); P('ashlar', new THREE.SphereGeometry(0.1, 10, 8), y + h * 0.38 + 0.48, fx, fz); P('gilt', B(0.34, 0.1, 0.34), y + h * 0.38 - 0.42, fx, fz); } }
      P('gilt', C(r * 1.08, r * 1.08, 0.12, 8), y + h * 0.82); P('ashlar', C(r * 0.8, r * 1.02, 0.25, 8), y + h); y += h; });
    P('ashlar', new THREE.ConeGeometry(0.42, 3.6, 8), y + 1.8); P('gilt', new THREE.SphereGeometry(0.17, 10, 8), y + 3.7); P('gilt', B(0.09, 0.9, 0.09), y + 4.2); P('gilt', B(0.5, 0.09, 0.09), y + 4.35);
    for (let i = 0; i < 8; i++) { const a = (i + 0.5) / 8 * Math.PI * 2; for (let j = 0; j < 9; j++) { const b = a + (j - 4) * 0.075; P('lead', B(0.04, 1.1, 0.04), 2.2, Math.sin(b) * 4.15, Math.cos(b) * 4.15); } P('lead', B(2.9, 0.07, 0.07).rotateY(a), 2.75, Math.sin(a) * 4.15, Math.cos(a) * 4.15); P('gilt', new THREE.SphereGeometry(0.09, 8, 6), 2.9, Math.sin(a) * 4.15, Math.cos(a) * 4.15); }
    this.col.push([FX, FZ, 5.0]);
  }
  // the Kaiserburg on its sandstone rock above the north-west of the town
  castle() {
    const x = -62, z = -78, P = (m, g, ox, oy, oz, r = 0) => this.put(m, g, x, 0, z, 0.6, [ox, oy, oz]);
    for (let i = 0; i < 16; i++) { const g = new THREE.DodecahedronGeometry(9 + rnd() * 5, 1); g.scale(1.2, 0.75 + rnd() * 0.3, 1); P('rock', g, -30 + i * 4.2, 3 + rnd() * 3, -4 + rnd() * 6); }
    P('sand', B(62, 6, 3), 0, 17, 9); for (let i = 0; i < 30; i++) P('sand', B(1.1, 1.2, 1), -29.5 + i * 2.03, 20.6, 10);
    const roof = (w, h, d, ox, oy, oz) => { const t = new THREE.Shape(); t.moveTo(-d / 2, 0); t.lineTo(0, h); t.lineTo(d / 2, 0); P('tile', new THREE.ExtrudeGeometry(t, { depth: w, bevelEnabled: false }).rotateY(Math.PI / 2), ox - w / 2, oy, oz); };
    P('ashlar', B(22, 12, 9), -8, 22, 0); roof(22, 7, 9.8, -8, 28, 0); P('sand', B(14, 9, 8), 14, 20.5, 1); roof(14, 6, 8.8, 14, 25, 1);
    for (let i = 0; i < 9; i++) for (let j = 0; j < 2; j++) P('dark', B(0.9, 1.5, 0.1), -17 + i * 2.2, 20 + j * 4, 4.55);
    P('sand', C(4, 4.3, 24, 24), -26, 26, 2); P('tile', new THREE.ConeGeometry(4.6, 6, 24), -26, 41, 2); P('ashlar', B(6, 24, 6), 5, 28, -3); P('tile', new THREE.ConeGeometry(4.6, 9, 4).rotateY(Math.PI / 4), 5, 44.5, -3); P('ashlar', C(2.6, 2.8, 20, 8), 25, 23, 0); P('slate', new THREE.ConeGeometry(3.2, 7, 8), 25, 36.5, 0);
  }
  market() {
    const stall = (x, z, r, cloth, fill) => { const P = (m, g, ox, oy, oz) => this.put(m, g, x, 0, z, r, [ox, oy, oz]); P('wood', B(2.4, 0.1, 1.1), 0, 0.85, 0); for (const u of [-1.1, 1.1]) { for (const v of [-0.45, 0.45]) P('wood', B(0.08, 0.85, 0.08), u, 0.42, v); P('wood', C(0.035, 0.035, 2.4, 8), u, 1.2, -0.55); } const a = B(2.7, 0.03, 1.7); a.rotateX(0.22); P(cloth, a, 0, 2.32, 0.1);
      for (let i = 0; i < 3; i++) { P('wicker', C(0.3, 0.22, 0.22, 14), -0.75 + i * 0.75, 1.01, 0); for (let q = 0; q < 14; q++) P(fill, new THREE.SphereGeometry(fill === 'bread' ? 0.1 : 0.075, 8, 6), -0.75 + i * 0.75 + (rnd() - .5) * 0.36, 1.13 + rnd() * 0.07, (rnd() - .5) * 0.36); } this.col.push([x - 0.7 * Math.cos(r), z + 0.7 * Math.sin(r), 0.75], [x + 0.7 * Math.cos(r), z - 0.7 * Math.sin(r), 0.75]); };
    stall(-14, 12, 1.4, 'white', 'apple'); stall(-15, 19, 1.6, 'awn', 'bread'); stall(14, 16, -1.4, 'white', 'green'); stall(15, 8, -1.6, 'awn', 'apple'); stall(-14, -8, 1.5, 'white', 'bread');
    for (const [x, z] of [[-12, 15], [-12.5, 15.8], [12.4, 12], [-17, -2], [17, -18], [-19, 27]]) { this.put('wood', new THREE.LatheGeometry([[0, 0], [0.32, 0], [0.4, 0.45], [0.32, 0.9], [0, 0.9]].map(a => new THREE.Vector2(...a)), 18), x, 0, z); this.put('beam', C(0.4, 0.4, 0.05, 18), x, 0.28, z); this.put('beam', C(0.38, 0.38, 0.05, 18), x, 0.68, z); this.col.push([x, z, 0.42]); }
  }
  // the self-portrait on an easel, as if just finished and set out in the daylight
  easel() {
    const e = new THREE.Group(), w = this.m.wood, bar = (a, b, r = 0.03) => { const A = new THREE.Vector3(...a), D = new THREE.Vector3(...b), m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, A.distanceTo(D), 8), w); m.position.copy(A).lerp(D, 0.5); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), D.sub(A).normalize()); m.castShadow = true; e.add(m); };
    bar([-0.5, 0, 0.15], [-0.08, 2.3, -0.12]); bar([0.5, 0, 0.15], [0.08, 2.3, -0.12]); bar([0, 0, -0.9], [0, 2.2, -0.14]); bar([-0.5, 0.78, 0.09], [0.5, 0.78, 0.09]);
    const t = new THREE.TextureLoader().load('painting.jpg'); t.colorSpace = THREE.SRGBColorSpace; const pic = new THREE.Mesh(B(0.49, 0.67, 0.02), [w, w, w, w, new THREE.MeshStandardMaterial({ map: t, roughness: 0.55 }), w]); pic.position.set(0, 1.20, 0.09); pic.rotation.x = -0.1; e.add(pic);
    e.position.set(-4.2, 0, -11); e.rotation.y = 0.3; this.scene.add(e); this.col.push([-4.2, -11, 0.55]);
  }
}
