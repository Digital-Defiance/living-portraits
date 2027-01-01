// Rome, March 1650: the square before the Pantheon, where Juan de Pareja's portrait was first shown to the city.
// The two little bell towers stood on the Pantheon then; the fountain did not yet carry its obelisk.
import * as THREE from 'three';
import { World, tex, rnd } from '../engine/world.js';
const { clamp, lerp, smoothstep: ss } = THREE.MathUtils, B = (a, b, c) => new THREE.BoxGeometry(a, b, c), C = (a, b, h, n = 20) => new THREE.CylinderGeometry(a, b, h, n);
const PF = -22, PB = -38, PW = 17.4, FY = 0.6, FZ = 9;           // portico front and back, half width, floor height, fountain
export class Rome extends World {
  constructor(scene, renderer, { hi = true } = {}) { super(scene, renderer, { hi, bare: true }); this.build(); this.setTime('golden'); }
  build() {
    this.times = {
      golden: { d: [-0.55, 0.52, 0.65], c: [1, 0.90, 0.72], i: 3.7, top: [0.09, 0.22, 0.50], mid: [0.34, 0.52, 0.72], hor: [0.84, 0.80, 0.70], den: 0.0024, env: 0.75, e: 1.0, gnd: [0.34, 0.27, 0.20] },
      dusk: { d: [-0.85, 0.20, 0.45], c: [1, 0.50, 0.24], i: 2.6, top: [0.06, 0.08, 0.20], mid: [0.26, 0.22, 0.34], hor: [0.74, 0.42, 0.26], den: 0.0032, env: 1.2, e: 1.12, gnd: [0.28, 0.18, 0.12] },
      morning: { d: [0.60, 0.40, 0.65], c: [1, 0.84, 0.66], i: 3.1, top: [0.18, 0.32, 0.52], mid: [0.50, 0.60, 0.70], hor: [0.88, 0.80, 0.68], den: 0.0050, env: 0.8, e: 1.0, gnd: [0.32, 0.26, 0.20] } };
    this.meshH = () => 0; this.light(); this.skyU.cl.value = 0.9; this.mats(); this.paving(); this.pantheon(); this.fountain(); this.houses(); this.market(); this.easel(); this.flush(); this.birds();
  }
  mats() {
    super.mats(); const M = (n, c, s, r = 0.9, ns = 1) => { const m = new THREE.MeshStandardMaterial({ ...tex(n), roughness: r }); m.color.setRGB(...c); m.normalScale.setScalar(ns); m.userData.s = s; return m; }, K = (c, r = 0.7, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: r, ...o });
    Object.assign(this.m, { sampietrini: M('cobble', [0.62, 0.58, 0.54], 0.75, 0.82), travertine: M('plaster', [2.0, 1.85, 1.55], 0.35, 0.8), granite: M('plaster', [1.35, 1.20, 1.12], 0.9, 0.55, 0.5), marble: M('plaster', [2.3, 2.2, 2.0], 0.5, 0.5, 0.4), drum: M('brick', [0.80, 0.62, 0.50], 0.3, 0.95, 0.5), ochre: M('plaster', [2.1, 1.45, 0.72], 0.3), sienna: M('plaster', [1.9, 1.0, 0.55], 0.3), rose: M('plaster', [2.0, 1.25, 0.98], 0.3), cream: M('plaster', [2.3, 2.05, 1.55], 0.3), coppi: M('roof', [1.25, 0.78, 0.52], 0.5), lead: M('plaster', [0.62, 0.64, 0.66], 0.2, 0.55, 0.3),
      shut: K(0x4c3a24), dark: K(0x120d0a, 0.95), bronze: K(0x4a3a22, 0.5, { metalness: 0.7 }), glass: K(0x1d2328, 0.12, { metalness: 0.3 }), water: K(0x3a5a56, 0.06, { metalness: 0.4 }), linen: K(0xd8cdb2, 0.95, { side: THREE.DoubleSide }), awnR: K(0x8c3b26, 0.9, { side: THREE.DoubleSide }), wicker: K(0x8a6a38, 0.9), lemon: K(0xd9b52a, 0.6), green: K(0x47602a, 0.8), red: K(0x93271c, 0.5), gilt: K(0xa98238, 0.35, { metalness: 0.75 }) });
  }
  ground = (x, z) => { if (Math.abs(x) < PW + 2.4 && z < PF + 3.2) return z < PF + 0.8 ? FY : FY * clamp((PF + 3.2 - z) / 2.4, 0, 1); return 0; };
  blocked(x, z) {
    if (Math.abs(x) > 30 || z > 44 || z < PB - 1.4) return true;
    if (z < PF + 3 && Math.abs(x) > PW + 1.6) return true;
    for (const [cx, cz, r] of this.col) if ((x - cx) ** 2 + (z - cz) ** 2 < (r + 0.28) ** 2) return true;
    for (const b of this.boxes) { const c = Math.cos(b.r), s = Math.sin(b.r), dx = x - b.x, dz = z - b.z; if (Math.abs(dx * c - dz * s) < b.w / 2 + 0.28 && Math.abs(dx * s + dz * c) < b.d / 2 + 0.28) return true; } return false;
  }
  paving() {
    const g = new THREE.PlaneGeometry(700, 700, 40, 40).rotateX(-Math.PI / 2); this.put('sampietrini', g, 0, 0, 0);
    for (let x = -24; x <= 24; x += 8) this.put('travertine', B(0.35, 0.02, 58), x, 0.004, 14);
    for (let z = -12; z <= 42; z += 9) this.put('travertine', B(48, 0.02, 0.35), 0, 0.006, z);
  }
  column(x, z, h = 12, r = 0.74, mat = 'granite') {
    const P = (m, g, y) => this.put(m, g, x, y, z); P('marble', B(r * 2.7, 0.35, r * 2.7), FY + 0.17); P('marble', C(r * 1.18, r * 1.3, 0.35, 28), FY + 0.52);
    const s = C(r * 0.86, r, h, 28), p = s.attributes.position; for (let i = 0; i < p.count; i++) { const t = p.getY(i) / h + 0.5, k = 1 + 0.035 * Math.sin(Math.min(1, t * 1.35) * Math.PI); p.setX(i, p.getX(i) * k); p.setZ(i, p.getZ(i) * k); } s.computeVertexNormals(); P(mat, s, FY + 0.7 + h / 2);
    // Corinthian capital: a bell ringed with two tiers of curling leaves
    const y = FY + 0.7 + h; P('marble', C(r * 1.12, r * 0.86, 1.25, 20), y + 0.62); for (let t = 0; t < 2; t++) for (let i = 0; i < 12; i++) { const a = (i + t * 0.5) / 12 * Math.PI * 2, l = new THREE.SphereGeometry(0.2, 8, 8); l.scale(0.75, 2.1 - t * 0.5, 0.55); l.translate(0, y + 0.35 + t * 0.48, r * (0.95 + t * 0.13)); l.rotateY(a); this.put('marble', l, x, 0, z); }
    P('marble', B(r * 2.55, 0.26, r * 2.55), y + 1.38); this.col.push([x, z, r * 1.15]);
  }
  pantheon() {
    // steps and floor
    for (let i = 0; i < 4; i++) this.put('travertine', B(2 * PW + 4 + (3 - i) * 0.9, 0.15, 0.6), 0, FY - 0.15 * i - 0.075, PF + 1.1 + i * 0.6);
    this.put('marble', B(2 * PW + 4, FY, PF + 0.8 - PB), 0, FY / 2, (PF + 0.8 + PB) / 2);
    const xs = [...Array(8)].map((_, i) => -PW + 1.2 + i * (2 * PW - 2.4) / 7);
    for (const x of xs) this.column(x, PF - 0.4); for (const i of [0, 2, 5, 7]) for (const z of [PF - 6, PF - 11.4]) this.column(xs[i], z, 12, 0.74, i === 0 || i === 7 ? 'granite' : 'rose');
    const top = FY + 0.7 + 12 + 1.5;
    this.put('travertine', B(2 * PW + 0.4, 1.1, 16.6), 0, top + 0.55, (PF + PB) / 2 + 0.2); this.put('marble', B(2 * PW + 0.4, 1.3, 16.6), 0, top + 1.75, (PF + PB) / 2 + 0.2); this.put('travertine', B(2 * PW + 1.8, 0.45, 17.8), 0, top + 2.62, (PF + PB) / 2 + 0.2);
    // the inscription on the frieze
    const c = document.createElement('canvas'); c.width = 2048; c.height = 78; const g = c.getContext('2d'); g.fillStyle = '#5a4630'; g.font = '600 58px "Cormorant Garamond", Georgia, serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('M · AGRIPPA · L · F · COS · TERTIVM · FECIT', 1024, 42, 1980); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; const ins = new THREE.Mesh(new THREE.PlaneGeometry(30, 1.15), new THREE.MeshStandardMaterial({ map: t, transparent: true, roughness: 0.7 })); ins.position.set(0, top + 1.75, (PF + PB) / 2 + 8.53); this.scene.add(ins);
    // pediment and roof
    const y0 = top + 2.85, rise = 7.4, front = PF + 0.4, tri = new THREE.Shape(); tri.moveTo(-PW, 0); tri.lineTo(0, rise); tri.lineTo(PW, 0); this.put('travertine', new THREE.ExtrudeGeometry(tri, { depth: 0.8, bevelEnabled: false }), 0, y0, front - 1.4);
    const a = Math.atan2(rise, PW + 0.9), L = Math.hypot(rise, PW + 0.9); for (const s of [-1, 1]) { const k = B(L, 0.55, 2.0); k.rotateZ(-s * a); this.put('marble', k, s * (PW + 0.9) / 2, y0 + rise / 2 + 0.25, front - 0.5); const rf = B(L, 0.18, front - PB - 0.4); rf.rotateZ(-s * a); this.put('coppi', rf, s * (PW + 0.9) / 2, y0 + rise / 2 + 0.6, (front - 1.2 + PB) / 2); }
    // the block behind, with the great bronze doors
    this.put('drum', B(2 * PW + 1, 21, 9), 0, 10.5, PB - 4.6); this.put('travertine', B(2 * PW + 2, 0.7, 10), 0, 21.2, PB - 4.6);
    this.put('marble', B(7.6, 11.6, 0.5), 0, FY + 5.8, PB + 0.05); this.put('dark', B(6.3, 10.8, 0.1), 0, FY + 5.4, PB + 0.32); for (const s of [-1, 1]) { this.put('bronze', B(3.05, 10.6, 0.18), s * 1.6, FY + 5.3, PB + 0.4); for (let i = 0; i < 6; i++) for (let j = 0; j < 2; j++) { const st = new THREE.SphereGeometry(0.09, 10, 8); this.put('gilt', st, s * (0.6 + j * 1.95), FY + 0.9 + i * 1.8, PB + 0.52); } }
    // rotunda and dome
    const R = 27, cz = PB - 35; this.put('drum', C(R, R, 30, 72), 0, 15, cz); for (const y of [12, 22, 30]) this.put('travertine', C(R + 0.5, R + 0.5, 0.6, 72), 0, y, cz);
    for (let i = 0; i < 4; i++) this.put('lead', C(R - 1.6 - i * 1.5, R - 1.0 - i * 1.5, 1.0, 72), 0, 30.7 + i, cz);
    this.put('lead', new THREE.SphereGeometry(21.5, 72, 24, 0, Math.PI * 2, 0, Math.PI * 0.46).scale(1, 0.66, 1), 0, 32.3, cz);
    // Bernini's bell towers
    for (const s of [-1, 1]) { const x = s * 12.5, z = PB - 3.5; this.put('travertine', B(4.2, 3.4, 4.2), x, 23.2, z); for (const u of [-1, 1]) for (const v of [-1, 1]) this.put('travertine', B(0.7, 3.4, 0.7), x + u * 1.5, 26.6, z + v * 1.5); this.put('travertine', B(4.2, 0.6, 4.2), x, 28.5, z); this.put('bronze', new THREE.SphereGeometry(0.8, 14, 10, 0, 6.3, 0, 2.1), x, 26.6, z); this.put('lead', new THREE.SphereGeometry(1.7, 24, 12, 0, 6.3, 0, Math.PI / 2), x, 28.8, z); this.put('bronze', B(0.12, 1.5, 0.12), x, 31.1, z); this.put('bronze', B(0.8, 0.12, 0.12), x, 31.3, z); }
    for (const s of [-1, 1]) { this.put('drum', B(9, 13, 20), s * (PW + 6.5), 6.5, PB - 6); this.put('coppi', B(9.6, 0.4, 20.6), s * (PW + 6.5), 13.2, PB - 6); }
  }
  fountain() {
    const oct = (r0, r1, h, m, y) => this.put(m, C(r0, r1, h, 8), 0, y, FZ, Math.PI / 8);
    oct(4.6, 4.6, 0.16, 'travertine', 0.08); oct(4.1, 4.1, 0.16, 'travertine', 0.24); this.put('marble', new THREE.LatheGeometry([[3.05, 0], [3.35, 0], [3.25, 0.55], [3.45, 0.75], [3.40, 0.88], [3.05, 0.88], [2.95, 0.3]].map(a => new THREE.Vector2(...a)), 8), 0, 0.3, FZ, Math.PI / 8);
    this.put('water', C(3.0, 3.0, 0.04, 8), 0, 0.98, FZ, Math.PI / 8); this.put('marble', new THREE.LatheGeometry([[0, 0], [0.62, 0], [0.48, 0.25], [0.26, 0.55], [0.34, 1.0], [0.2, 1.25], [1.15, 1.6], [1.2, 1.72], [0.9, 1.7], [0.18, 1.62], [0.16, 2.1], [0.3, 2.3], [0.12, 2.55], [0, 2.6]].map(a => new THREE.Vector2(...a)), 28), 0, 0.5, FZ);
    for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2 + Math.PI / 4; this.put('marble', new THREE.SphereGeometry(0.34, 14, 10), Math.sin(a) * 2.5, 1.15, FZ + Math.cos(a) * 2.5); }
    this.col.push([0, FZ, 4.4]);
    const n = 160, p = new Float32Array(n * 3), ph = []; for (let i = 0; i < n; i++) ph.push([rnd() * 6.28, rnd()]); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); this.spray = new THREE.Points(g, new THREE.PointsMaterial({ color: 0xcfe2e6, size: 0.05, transparent: true, opacity: 0.75 })); this.spray.frustumCulled = false; this.scene.add(this.spray); this.ph = ph; this.st = 0;
  }
  update(dt, cam, who, dist) { super.update(dt, cam, who, dist); if (!this.spray) return; this.st += dt; const p = this.spray.geometry.attributes.position; this.ph.forEach(([a, o], i) => { const t = (this.st * 0.9 + o) % 1, r = 0.15 + t * 1.25; p.setXYZ(i, Math.sin(a) * r, 3.1 + 1.3 * t - 3.3 * t * t, FZ + Math.cos(a) * r); }); p.needsUpdate = true; }
  palazzo(x, z, w, h, r, mat, shop = true) {
    const d = 10, P = (m, g, ox, oy, oz) => this.put(m, g, x, 0, z, r, [ox, oy, oz]), floors = Math.max(2, Math.round((h - 4) / 3.4)), fh = (h - 4) / floors;
    P(mat, B(w, h, d), 0, h / 2, -d / 2); P('travertine', B(w + 0.1, 0.25, 0.2), 0, 4, 0.05); P('travertine', B(w + 0.7, 0.35, d + 0.7), 0, h, -d / 2); P('coppi', B(w + 0.3, 0.5, d + 0.3), 0, h + 0.4, -d / 2);
    const n = Math.max(2, Math.floor(w / 2.7)), dw = w / n;
    for (let i = 0; i < n; i++) { const cx = -w / 2 + dw * (i + 0.5); for (let f = 0; f < floors; f++) { const cy = 4 + fh * (f + 0.52), wh = f === floors - 1 ? 1.25 : 1.75; P('travertine', B(1.25, wh + 0.25, 0.1), cx, cy, 0.02); P('glass', B(0.95, wh, 0.05), cx, cy, 0.07); P('travertine', B(0.06, wh, 0.06), cx, cy, 0.09); P('travertine', B(1.55, 0.14, 0.3), cx, cy + wh / 2 + 0.22, 0.1); P('travertine', B(1.35, 0.12, 0.22), cx, cy - wh / 2 - 0.14, 0.08); if (rnd() < 0.45) for (const s of [-1, 1]) P('shut', B(0.48, wh, 0.07), cx + s * 0.76, cy, 0.14); }
      if (shop) { const door = rnd() < 0.5; P('travertine', B(1.8, door ? 3.0 : 2.2, 0.12), cx, door ? 1.5 : 2.0, 0.04); P('dark', B(1.4, door ? 2.75 : 1.8, 0.1), cx, door ? 1.38 : 2.0, 0.08); if (!door) P('travertine', B(2.0, 0.16, 0.45), cx, 1.0, 0.18); } }
    for (let i = 0; i < 2; i++) P(mat, B(0.8, 1.2, 0.8), -w * 0.3 + i * w * 0.55, h + 1.1, -d * 0.5);
  }
  houses() {
    const M = ['ochre', 'sienna', 'rose', 'cream']; let k = 0;
    for (const s of [-1, 1]) { let z = -20; while (z < 44) { const w = 8 + rnd() * 6, h = 12 + rnd() * 6; this.palazzo(s * 31, z + w / 2, w, h, -s * Math.PI / 2, M[k++ % 4]); z += w; } }
    let x = -31; while (x < 31) { const w = 9 + rnd() * 6, h = 12 + rnd() * 6; this.palazzo(x + w / 2, 45.4, w, h, Math.PI, M[k++ % 4]); x += w; }
    for (const s of [-1, 1]) this.palazzo(s * 39, -30, 15, 15, 0, M[k++ % 4], false);
  }
  market() {
    const stall = (x, z, r, cloth) => { const P = (m, g, ox, oy, oz) => this.put(m, g, x, 0, z, r, [ox, oy, oz]); P('wood', B(2.4, 0.1, 1.1), 0, 0.85, 0); for (const u of [-1.1, 1.1]) { for (const v of [-0.45, 0.45]) P('wood', B(0.08, 0.85, 0.08), u, 0.42, v); P('wood', C(0.035, 0.035, 2.4, 8), u, 1.2, -0.55); } const a = B(2.7, 0.03, 1.7); a.rotateX(0.22); P(cloth, a, 0, 2.32, 0.1);
      for (let i = 0; i < 3; i++) { P('wicker', C(0.3, 0.22, 0.22, 14), -0.75 + i * 0.75, 1.01, 0); const m = ['lemon', 'green', 'red'][(i + (x > 0 ? 1 : 0)) % 3]; for (let q = 0; q < 14; q++) P(m, new THREE.SphereGeometry(0.075, 8, 6), -0.75 + i * 0.75 + (rnd() - .5) * 0.38, 1.13 + rnd() * 0.07, (rnd() - .5) * 0.38); } this.col.push([x - 0.7 * Math.cos(r), z + 0.7 * Math.sin(r), 0.75], [x + 0.7 * Math.cos(r), z - 0.7 * Math.sin(r), 0.75]); };
    stall(-14, 14, 1.2, 'linen'); stall(-16, 21, 1.5, 'awnR'); stall(14, 18, -1.3, 'linen'); stall(15.5, 3, -1.75, 'awnR'); stall(-13.5, -4, 1.4, 'linen');
    for (const [x, z] of [[-12, 17], [-12.4, 17.8], [12.6, 15], [17, 6], [-18, -6], [22, -12], [-22, 28]]) { this.put('wood', new THREE.LatheGeometry([[0, 0], [0.32, 0], [0.4, 0.45], [0.32, 0.9], [0, 0.9]].map(a => new THREE.Vector2(...a)), 18), x, 0, z); this.put('bronze', C(0.4, 0.4, 0.05, 18), x, 0.28, z); this.put('bronze', C(0.38, 0.38, 0.05, 18), x, 0.68, z); this.col.push([x, z, 0.42]); }
  }
  // his portrait, set out under the portico as it was on the feast of Saint Joseph
  easel() {
    const e = new THREE.Group(), w = this.m.wood, bar = (a, b, r = 0.03) => { const A = new THREE.Vector3(...a), D = new THREE.Vector3(...b), m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, A.distanceTo(D), 8), w); m.position.copy(A).lerp(D, 0.5); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), D.sub(A).normalize()); m.castShadow = true; e.add(m); };
    bar([-0.5, 0, 0.15], [-0.08, 2.3, -0.12]); bar([0.5, 0, 0.15], [0.08, 2.3, -0.12]); bar([0, 0, -0.9], [0, 2.2, -0.14]); bar([-0.5, 0.78, 0.09], [0.5, 0.78, 0.09]);
    const t = new THREE.TextureLoader().load('painting.jpg'); t.colorSpace = THREE.SRGBColorSpace; const pic = new THREE.Mesh(B(0.70, 0.81, 0.02), [w, w, w, w, new THREE.MeshStandardMaterial({ map: t, roughness: 0.55 }), w]); pic.position.set(0, 1.28, 0.09); pic.rotation.x = -0.1; e.add(pic);
    for (const [x, y, sx, sy] of [[0, 0.43, 0.86, 0.08], [0, -0.43, 0.86, 0.08], [-0.39, 0, 0.08, 0.86], [0.39, 0, 0.08, 0.86]]) { const f = new THREE.Mesh(B(sx, sy, 0.07), this.m.gilt); f.position.set(x, 1.28 + y, 0.10 - y * 0.1); f.rotation.x = -0.1; f.castShadow = true; e.add(f); }
    e.position.set(2.6, FY, PF - 2.4); e.rotation.y = -0.25; this.scene.add(e); this.col.push([2.6, PF - 2.4, 0.55]);
  }
}
