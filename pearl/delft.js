// Delft, about 1665: a tree-lined canal between brick houses with stepped gables, hump bridges, the market and the New Church.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { World, tex, rnd, fbm, noise, ATM, card, V, trunk } from '../engine/world.js';
const { clamp, lerp, smoothstep: ss } = THREE.MathUtils;
const CW = 4.6, QW = 6.2, Z0 = 62, Z1 = -118, WY = -1.15;             // canal half-width, quay width, ends of the canal, water level
const BRIDGES = [34, -14, -62], SQ = { x0: -66, x1: -CW - QW, z0: -52, z1: -20 }; // market square opens to the left of the canal
const B = (a, b, c) => new THREE.BoxGeometry(a, b, c);
export class Delft extends World {
  constructor(scene, renderer, { hi = true } = {}) { super(scene, renderer, { hi, bare: true }); this.build(); this.setTime('golden'); }
  build() {
    this.times = {
      golden: { d: [-0.62, 0.62, 0.50], c: [1, 0.93, 0.80], i: 3.5, top: [0.13, 0.27, 0.46], mid: [0.42, 0.56, 0.68], hor: [0.80, 0.81, 0.76], den: 0.0034, env: 0.72, e: 1.0, gnd: [0.30, 0.25, 0.20] },
      dusk: { d: [-0.88, 0.17, 0.34], c: [1, 0.52, 0.28], i: 2.5, top: [0.05, 0.09, 0.19], mid: [0.22, 0.25, 0.35], hor: [0.66, 0.42, 0.30], den: 0.0044, env: 1.15, e: 1.12, gnd: [0.25, 0.17, 0.13] },
      morning: { d: [-0.72, 0.40, 0.60], c: [1, 0.88, 0.72], i: 2.9, top: [0.22, 0.34, 0.46], mid: [0.50, 0.60, 0.66], hor: [0.80, 0.78, 0.72], den: 0.0090, env: 0.78, e: 1.0, gnd: [0.30, 0.25, 0.20] } };
    this.meshH = () => 0; this.light(); this.skyU.cl.value = 1.25; this.mats(); this.ground_(); this.canal(); this.rows(); this.church(); this.gate(); this.market(); this.boats(); this.mill(); this.flush(); this.lindens(); this.birds();
  }
  mats() {
    super.mats(); const M = (n, c, s, r = 0.9, ns = 1) => { const m = new THREE.MeshStandardMaterial({ ...tex(n), roughness: r }); m.color.setRGB(...c); m.normalScale.setScalar(ns); m.userData.s = s; return m; };
    Object.assign(this.m, { brickA: M('brick', [1.10, 0.62, 0.48], 0.62), brickB: M('brick', [0.88, 0.62, 0.50], 0.62), brickC: M('brick', [1.25, 0.86, 0.62], 0.62), klinker: M('klinker', [1.32, 1.12, 1.0], 0.62, 0.88), cobble: M('cobble', [0.86, 0.83, 0.78], 0.42, 0.85), plank: M('plank', [0.75, 0.62, 0.50], 0.5), tile: M('roof', [1.15, 0.72, 0.52], 0.5), slate: M('roof', [0.33, 0.36, 0.42], 0.5),
      trim: new THREE.MeshStandardMaterial({ color: 0xa69a80, roughness: 0.75 }), white: new THREE.MeshStandardMaterial({ color: 0xd9d0bc, roughness: 0.6 }), green: new THREE.MeshStandardMaterial({ color: 0x1f3b2b, roughness: 0.55 }), red: new THREE.MeshStandardMaterial({ color: 0x6a1f16, roughness: 0.55 }), iron: new THREE.MeshStandardMaterial({ color: 0x16171a, roughness: 0.5, metalness: 0.5 }), glass: new THREE.MeshStandardMaterial({ color: 0x1a2530, roughness: 0.07, metalness: 0.35 }), sail: new THREE.MeshStandardMaterial({ color: 0x8a6a48, roughness: 0.9, side: THREE.DoubleSide }), hull: new THREE.MeshStandardMaterial({ color: 0x2c1d12, roughness: 0.6, side: THREE.DoubleSide }), grassy: M('grass', [0.72, 0.95, 0.50], 0.16) });
  }
  // ---- ground: quays, hump bridges, square
  hump(z) { let h = -9; for (const b of BRIDGES) { const t = (z - b) / 3.0; if (Math.abs(t) < 1) h = b; } return h; }
  ground = (x, z) => { for (const b of BRIDGES) if (Math.abs(z - b) < 2.35 && Math.abs(x) < CW + 3.4) return 1.05 * (0.5 + 0.5 * Math.cos(clamp(x / (CW + 3.4), -1, 1) * Math.PI)); return 0; };
  blocked(x, z) {
    if (z > Z0 - 3 || z < Z1 + 3 || Math.abs(x) > 75) return true; const onB = BRIDGES.some(b => Math.abs(z - b) < 1.75); if (Math.abs(x) < CW + 0.35 && !onB) return true;
    for (const b of BRIDGES) if (Math.abs(x) < CW + 3.2 && Math.abs(x) > CW - 0.5 && Math.abs(Math.abs(z - b) - 2.1) < 0.35) return true;
    for (const [cx, cz, r] of this.col) if ((x - cx) ** 2 + (z - cz) ** 2 < (r + 0.28) ** 2) return true;
    for (const b of this.boxes) { const c = Math.cos(b.r), s = Math.sin(b.r), dx = x - b.x, dz = z - b.z; if (Math.abs(dx * c - dz * s) < b.w / 2 + 0.28 && Math.abs(dx * s + dz * c) < b.d / 2 + 0.28) return true; } return false;
  }
  slab(mat, x0, x1, z0, z1, y = 0) { const nx = Math.max(1, Math.round((x1 - x0) / 2)), nz = Math.max(1, Math.round((z1 - z0) / 2)), g = new THREE.PlaneGeometry(x1 - x0, z1 - z0, nx, nz).rotateX(-Math.PI / 2); g.translate((x0 + x1) / 2, 0, (z0 + z1) / 2); const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, y); this.put(mat, g, 0, 0, 0); }
  ground_() {
    for (const s of [-1, 1]) { const a = CW * s, b = (CW + QW) * s; this.slab('klinker', Math.min(a, b), Math.max(a, b), Z1, Z0); this.put('trim', B(0.55, 0.16, Z0 - Z1), s * (CW + 0.16), 0.02, (Z0 + Z1) / 2); this.put('brickB', B(0.5, 3, Z0 - Z1), s * (CW + 0.25), -1.55, (Z0 + Z1) / 2); }
    this.slab('cobble', SQ.x0, SQ.x1, SQ.z0, SQ.z1, 0.004); this.slab('klinker', -CW - QW, CW + QW, Z0, Z0 + 12); this.slab('klinker', -CW - QW, CW + QW, Z1 - 12, Z1);
    for (const z of [Z0, Z1]) this.put('brickB', B(CW * 2 + 1, 3, 0.5), 0, -1.5, z);
    // polder beyond the town
    const g = new THREE.PlaneGeometry(1800, 1800, 60, 60).rotateX(-Math.PI / 2), p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, Math.abs(p.getX(i)) < 41 && p.getZ(i) > Z1 - 24 && p.getZ(i) < Z0 + 24 ? -7 : -0.35 + fbm(p.getX(i) * .01, p.getZ(i) * .01, 2) * 0.5); const hole = []; const idx = g.index.array; for (let i = 0; i < idx.length; i += 3) { const cx = (p.getX(idx[i]) + p.getX(idx[i + 1]) + p.getX(idx[i + 2])) / 3, cz = (p.getZ(idx[i]) + p.getZ(idx[i + 1]) + p.getZ(idx[i + 2])) / 3; if (Math.abs(cx) < 20 && cz > Z1 - 20 && cz < Z0 + 20) continue; hole.push(idx[i], idx[i + 1], idx[i + 2]); } g.setIndex(hole); this.put('grassy', g, 0, 0, 0);
    this.slab('klinker', -CW - QW - 32, -CW - QW, Z1 - 12, Z0 + 12, -0.2); this.slab('klinker', CW + QW, CW + QW + 32, Z1 - 12, Z0 + 12, -0.2);
    for (const b of BRIDGES) this.bridge_(b);
  }
  bridge_(b) {
    const L = CW + 3.4, H = x => 1.05 * (0.5 + 0.5 * Math.cos(clamp(x / L, -1, 1) * Math.PI)), s = new THREE.Shape(), n = 32, W = 2.35; s.moveTo(-L, -0.6); for (let i = 0; i <= n; i++) { const x = -L + 2 * L * i / n; s.lineTo(x, H(x)); } s.lineTo(L, -0.6); s.lineTo(CW + 0.3, -0.6); s.lineTo(CW + 0.3, -2.4); s.lineTo(3.3, -2.4); s.absellipse(0, -1.3, 3.3, 1.75, 0, Math.PI, false); s.lineTo(-3.3, -2.4); s.lineTo(-CW - 0.3, -2.4); s.lineTo(-CW - 0.3, -0.6);
    const g = new THREE.ExtrudeGeometry(s, { depth: W * 2, bevelEnabled: false, curveSegments: 24 }); g.translate(0, 0, -W); this.put('brickA', g, 0, 0, b);
    const top = new THREE.PlaneGeometry(2 * L, W * 2 - 0.5, 40, 1).rotateX(-Math.PI / 2), p = top.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, H(p.getX(i)) + 0.008); this.put('klinker', top, 0, 0, b);
    for (const q of [-1, 1]) { const w = new THREE.Shape(); for (let i = 0; i <= n; i++) { const x = -L + 2 * L * i / n; i ? w.lineTo(x, H(x) - 0.05) : w.moveTo(x, H(x) - 0.05); } for (let i = n; i >= 0; i--) { const x = -L + 2 * L * i / n; w.lineTo(x, H(x) + 0.72); } const e = new THREE.ExtrudeGeometry(w, { depth: 0.28, bevelEnabled: false }); e.translate(0, 0, -0.14); this.put('brickA', e, 0, 0, b + q * (W - 0.12));
      const c = new THREE.Shape(); for (let i = 0; i <= n; i++) { const x = -L + 2 * L * i / n; i ? c.lineTo(x, H(x) + 0.72) : c.moveTo(x, H(x) + 0.72); } for (let i = n; i >= 0; i--) { const x = -L + 2 * L * i / n; c.lineTo(x, H(x) + 0.84); } const k = new THREE.ExtrudeGeometry(c, { depth: 0.42, bevelEnabled: false }); k.translate(0, 0, -0.21); this.put('trim', k, 0, 0, b + q * (W - 0.12)); }
    const ring = new THREE.Shape(); ring.absellipse(0, -1.3, 3.55, 2.0, 0, Math.PI, false); ring.absellipse(0, -1.3, 3.3, 1.75, Math.PI, 0, true); for (const q of [-1, 1]) { const g2 = new THREE.ExtrudeGeometry(ring, { depth: 0.08, bevelEnabled: false, curveSegments: 24 }); g2.translate(0, 0, q > 0 ? W : -W - 0.08); this.put('trim', g2, 0, 0, b); }
  }
  canal() {
    this.wave = 0.009; this.water(); const old = this.scene.children.at(-1); this.scene.remove(old); this.wm.color.set(0x1d2a22); this.wm.opacity = 0.96; this.wm.roughness = 0.05; this.wm.envMapIntensity = 0.55;
    const w = new THREE.Mesh(new THREE.PlaneGeometry(CW * 2 + 0.4, Z0 - Z1).rotateX(-Math.PI / 2), this.wm); w.position.set(0, WY, (Z0 + Z1) / 2); w.receiveShadow = true; this.scene.add(w);
    // the facades lie mirrored in the water
    for (let i = 0; i < 7; i++) { const z = Z0 - 14 - i * 24, s = i % 2 ? 1 : -1; for (let k = 0; k < 5; k++) this.put('trim', B(0.9, 0.2, 0.34), s * (CW - 0.35), -0.16 - k * 0.24, z - k * 0.34); } // water stairs
    for (const s of [-1, 1]) for (let z = Z0 - 6; z > Z1; z -= 11.5) { this.put('wood', new THREE.CylinderGeometry(0.11, 0.13, 1.1, 10), s * (CW + 0.55), 0.5, z); this.col.push([s * (CW + 0.55), z, 0.12]); }
  }
  // ---- a brick house, gable to the street. f: +1 faces -x side quay, -1 the other
  dhouse(x, z, w, h, side, style, mat, ry = null) {
    const d = 9.5, r = ry ?? (side > 0 ? -Math.PI / 2 : Math.PI / 2), pr = (w + 0.5) * 0.62, P = (m, g, ox, oy, oz) => this.put(m, g, x, 0, z, r, [ox, oy, oz]); // local +z looks at the street
    const gableShape = () => { const s = new THREE.Shape(), a = w / 2; if (style === 0) { const n = Math.round(pr / 0.62), sx = (a - 0.45) / n, sy = (pr + 0.55) / n; s.moveTo(-a, 0); let X = -a, Y = 0; for (let i = 0; i < n; i++) { Y += sy; s.lineTo(X, Y); X += sx; s.lineTo(X, Y); } s.lineTo(X, Y + 0.55); s.lineTo(-X, Y + 0.55); s.lineTo(-X, Y); for (let i = 0; i < n; i++) { X += 0; s.lineTo(a - sx * (n - i) + 0, Y); s.lineTo(a - sx * (n - i - 1), Y); Y -= sy; s.lineTo(a - sx * (n - i - 1), Y); } s.lineTo(a, 0); }
      else if (style === 1) { const k = a * 0.46; s.moveTo(-a, 0); s.lineTo(-a, 0.35); s.bezierCurveTo(-a * 0.75, 0.45, -k * 1.1, pr * 0.35, -k, pr * 0.72); s.lineTo(-k, pr + 0.15); s.absarc(0, pr + 0.15, k, Math.PI, 0, true); s.lineTo(k, pr * 0.72); s.bezierCurveTo(k * 1.1, pr * 0.35, a * 0.75, 0.45, a, 0.35); s.lineTo(a, 0); }
      else { s.moveTo(-a, 0); s.lineTo(-a, 0.25); s.lineTo(-0.5, pr + 0.1); s.lineTo(-0.5, pr + 0.75); s.lineTo(0.5, pr + 0.75); s.lineTo(0.5, pr + 0.1); s.lineTo(a, 0.25); s.lineTo(a, 0); } return s; };
    P(mat, B(w, h, d), 0, h / 2, -d / 2); const gg = new THREE.ExtrudeGeometry(gableShape(), { depth: 0.34, bevelEnabled: false, curveSegments: 10 }); P(mat, gg, 0, h, -0.34);
    const rs = new THREE.Shape(); rs.moveTo(-w / 2 - 0.12, -0.06); rs.lineTo(0, pr); rs.lineTo(w / 2 + 0.12, -0.06); rs.lineTo(w / 2 + 0.12, 0.08); rs.lineTo(0, pr + 0.16); rs.lineTo(-w / 2 - 0.12, 0.08); const rg = new THREE.ExtrudeGeometry(rs, { depth: d - 0.3, bevelEnabled: false }); P(rnd() < 0.72 ? 'tile' : 'slate', rg, 0, h - 0.02, -d);
    const bk = new THREE.Shape(); bk.moveTo(-w / 2, 0); bk.lineTo(0, pr); bk.lineTo(w / 2, 0); P(mat, new THREE.ExtrudeGeometry(bk, { depth: 0.3, bevelEnabled: false }), 0, h, -d);
    P('brickB', B(0.75, 1.5, 0.75), w * 0.2, h + pr * 0.9 + 0.2, -d * 0.55); // chimney
    // stone bands, cornice
    const fl = h / Math.round(h / 3.0); for (let y = fl; y < h + 0.1; y += fl) P('trim', B(w + 0.03, 0.14, 0.08), 0, y - 0.1, 0.02); P('trim', B(w + 0.06, 0.55, 0.10), 0, 0.28, 0.02);
    const shut = rnd() < 0.5 ? 'green' : 'red', n = w > 5.6 ? 3 : 2, dw = w / n, di = rnd() * n | 0, floors = Math.round(h / fl);
    const win = (cx, cy, ww, wh, sh) => { P('white', B(ww + 0.2, wh + 0.2, 0.10), cx, cy, 0.03); P('glass', B(ww, wh, 0.04), cx, cy, 0.075); P('white', B(0.09, wh, 0.06), cx, cy, 0.09); P('white', B(ww, 0.10, 0.06), cx, cy + wh * 0.08, 0.09); for (let k = 1; k < 3; k++) for (const q of [-1, 1]) P('iron', B(0.014, wh, 0.02), cx + q * ww * k / 6, cy, 0.098); for (let k = 1; k < 7; k++) P('iron', B(ww, 0.014, 0.02), cx, cy - wh / 2 + wh * k / 7, 0.098); P('trim', B(ww + 0.34, 0.13, 0.2), cx, cy - wh / 2 - 0.14, 0.08);
      if (sh) for (const q of [-1, 1]) P(shut, B(ww * 0.48, wh * 0.56, 0.06), cx + q * (ww * 0.76 + 0.08), cy - wh * 0.22, 0.07); };
    for (let f = 0; f < floors; f++) for (let i = 0; i < n; i++) { const cx = (i + 0.5 - n / 2) * dw, cy = f * fl + fl * 0.56 + (f ? 0 : 0.12); if (!f && i === di) { P('white', B(1.24, 2.95, 0.14), cx, 1.48 + 0.2, 0.03); P(shut, B(0.96, 2.05, 0.08), cx, 1.03 + 0.25, 0.085); P('glass', B(0.96, 0.5, 0.05), cx, 2.72, 0.09); P('iron', new THREE.SphereGeometry(0.035, 8, 6), cx + 0.36, 1.25, 0.15); P('trim', B(1.5, 0.2, 0.75), cx, 0.10, 0.38); this.stoop(x, z, r, cx); } else { const sh = f === 0 || rnd() < 0.35; win(cx, cy, Math.min(sh ? 1.1 : 1.25, dw * (sh ? 0.43 : 0.58)), fl * 0.62, sh); }; }
    if (pr > 2.4) { win(0, h + pr * 0.34, 0.85, 1.05, false); if (style !== 1) { P('wood', B(0.14, 0.16, 1.0), 0, h + pr * 0.82, 0.45); } }
    const c = Math.cos(r), s = Math.sin(r); this.boxes.push({ x: x - s * d / 2, z: z - c * d / 2, w, d, r, top: h });
  }
  stoop(x, z, r, cx) { const c = Math.cos(r), s = Math.sin(r), px = x + cx * c + 0.38 * s, pz = z - cx * s + 0.38 * c; this.boxes.push({ x: px, z: pz, w: 1.4, d: 0.6, r, top: 0.2 }); }
  rows() {
    const mats = ['brickA', 'brickB', 'brickC', 'brickA', 'brickB'], F = CW + QW;
    for (const s of [1, -1]) { let z = Z0 + 2; while (z > Z1 - 2) { const w = 4.6 + rnd() * 2.0; const c = z - w / 2; if (s < 0 && c < SQ.z1 + w / 2 + 0.4 && c > SQ.z0 - w / 2 - 0.4) { z -= 1; continue; } this.dhouse(s * F, c, w - 0.04, 5.8 + (rnd() * 3 | 0) * 1.45 + rnd() * 0.5, s, rnd() * 2.7 | 0, mats[rnd() * 5 | 0]); z -= w; } }
    // round the market
    for (const [z, r] of [[SQ.z1, Math.PI], [SQ.z0, 0]]) { let x = SQ.x1 - 10; while (x > SQ.x0 + 2) { const w = 4.7 + rnd() * 2; this.dhouse(x - w / 2, z, w - 0.04, 6 + (rnd() * 3 | 0) * 1.45, 0, rnd() * 2.7 | 0, mats[rnd() * 5 | 0], r); x -= w; } }
    // closing both ends of the view
    for (const [z, r] of [[Z0 + 12, Math.PI]]) { let x = -14; while (x < 14) { const w = 4.8 + rnd() * 1.6; this.dhouse(x + w / 2, z, w - 0.04, 6.5 + rnd() * 2.5, 0, rnd() * 2.7 | 0, mats[rnd() * 5 | 0], r); x += w; } }
    // distant roofs beyond the first row
    for (let i = 0; i < (this.hi ? 60 : 36); i++) { const s = i % 2 ? 1 : -1, x = s * (F + 16 + rnd() * 48), z = Z0 - rnd() * 190, w = 5 + rnd() * 3, h = 5 + rnd() * 4; if (s < 0 && z < SQ.z1 + 14 && z > SQ.z0 - 14) continue; const r = rnd() < .5 ? 0 : Math.PI / 2; this.put(mats[i % 5], B(w, h, 9), x, h / 2 - .2, z, r); const q = new THREE.Shape(); q.moveTo(-w / 2 - .2, 0); q.lineTo(0, w * .6); q.lineTo(w / 2 + .2, 0); const g = new THREE.ExtrudeGeometry(q, { depth: 9.2, bevelEnabled: false }); g.translate(0, 0, -4.6); this.put(i % 3 ? 'tile' : 'slate', g, x, h - .2, z, r); this.put('brickB', B(.8, 1.4, .8), x, h + w * .55, z, r); }
  }
  church() { // the New Church closes the square; its tower is the one landmark you can steer by
    const x = SQ.x0 - 5, z = (SQ.z0 + SQ.z1) / 2, P = (m, g, y, ox = 0, oz = 0) => this.put(m, g, x + ox, y, z + oz), T = (w, h, y, m = 'brickC') => { P(m, B(w, h, w), y + h / 2); for (const a of [-1, 1]) for (const b of [-1, 1]) P('trim', B(0.9, h, 0.9), y + h / 2, a * w / 2, b * w / 2); P('trim', B(w + 0.8, 0.6, w + 0.8), y + h); };
    T(10, 19, 0); T(8.4, 15, 19.3); const oct = (r, h, y, m) => { const g = new THREE.CylinderGeometry(r, r, h, 8); g.rotateY(Math.PI / 8); P(m, g, y + h / 2); }; oct(3.5, 16, 34.6, 'trim'); oct(3.9, 0.6, 50.4, 'trim');
    { const g = new THREE.LatheGeometry([[3.5, 0], [3.2, 2], [1.6, 5], [0.9, 10], [0.35, 19], [0, 20]].map(a => new THREE.Vector2(...a)), 8); P('slate', g, 50.8); P('iron', new THREE.CylinderGeometry(0.06, 0.06, 4, 6), 72.5); P('iron', new THREE.SphereGeometry(0.35, 12, 8), 71); }
    const lancet = (w, h) => { const s = new THREE.Shape(); s.moveTo(-w / 2, 0); s.lineTo(w / 2, 0); s.lineTo(w / 2, h); s.quadraticCurveTo(w / 2, h + w * .7, 0, h + w * 1.1); s.quadraticCurveTo(-w / 2, h + w * .7, -w / 2, h); return s; };
    const put = (w, h, y, off, k) => { for (const a of [0, 1, 2, 3]) for (const [m, e, dp] of [['trim', .5, .12], ['iron', 0, .17]]) { const g = new THREE.ExtrudeGeometry(lancet(w + e, h), { depth: dp, bevelEnabled: false, curveSegments: 8 }); g.translate(k, y, off); g.rotateY(a * Math.PI / 2); P(m, g, 0); } };
    put(2.6, 8, 8, 5, 0); put(1.5, 8, 22.5, 4.2, -1.9); put(1.5, 8, 22.5, 4.2, 1.9);
    { const g = new THREE.ExtrudeGeometry(lancet(3, 3.4), { depth: .3, bevelEnabled: false }); g.rotateY(Math.PI / 2); P('wood', g, 0, 4.95); const f = new THREE.ExtrudeGeometry(lancet(3.9, 3.6), { depth: .2, bevelEnabled: false }); f.rotateY(Math.PI / 2); P('trim', f, 0, 4.95); }
    for (const r of [0, Math.PI / 2]) { const c = new THREE.CylinderGeometry(1.25, 1.25, 0.12, 40).rotateX(Math.PI / 2).translate(0, 0, 4.28).rotateY(Math.PI / 2 - r); P('iron', c, 20.9 + 11.4); }
    this.put('brickC', B(34, 15, 13), x - 21, 7.5, z); const s = new THREE.Shape(); s.moveTo(-7, 0); s.lineTo(0, 9); s.lineTo(7, 0); const g = new THREE.ExtrudeGeometry(s, { depth: 34, bevelEnabled: false }); g.rotateY(Math.PI / 2); g.translate(-38, 0, 0); this.put('slate', g, x, 15, z);
    this.boxes.push({ x, z, w: 11, d: 11, r: 0, top: 50 });
  }
  gate() { // twin-spired town gate at the far end of the canal
    const z = Z1 - 9; this.put('brickA', B(13, 9, 6), 0, 4.5, z); for (const s of [-1, 1]) { const g = new THREE.CylinderGeometry(2.5, 2.6, 14, 8); this.put('brickB', g, s * 5.4, 7, z + 2); this.put('trim', new THREE.CylinderGeometry(2.75, 2.75, .4, 8), s * 5.4, 14, z + 2); this.put('slate', new THREE.LatheGeometry([[2.8, 0], [1.5, 3.2], [.6, 7], [0, 10]].map(a => new THREE.Vector2(...a)), 8), s * 5.4, 14.2, z + 2); }
    const a = new THREE.Shape(); a.moveTo(-2, 0); a.lineTo(2, 0); a.lineTo(2, 3); a.absarc(0, 3, 2, 0, Math.PI, false); const g = new THREE.ExtrudeGeometry(a, { depth: .2, bevelEnabled: false }); this.put('iron', g, 0, 0, z + 2.95); const r = new THREE.Shape(); r.moveTo(-6.6, 0); r.lineTo(0, 5); r.lineTo(6.6, 0); const k = new THREE.ExtrudeGeometry(r, { depth: 6, bevelEnabled: false }); this.put('tile', k, 0, 9, z - 3);
    for (const s of [-1, 1]) this.put('brickB', B(20, 5, 2), s * 17, 2.5, z);
  }
  market() {
    const stall = (x, z, r, c) => { const P = (m, g, ox, oy, oz) => this.put(m, g, x, 0, z, r, [ox, oy, oz]); P('plank', B(2.6, 0.08, 1.1), 0, 0.85, 0); for (const a of [-1, 1]) for (const b of [-1, 1]) P('wood', B(.07, b > 0 ? 2.1 : 2.4, .07), a * 1.25, b > 0 ? 1.05 : 1.2, b * .6); const g = new THREE.PlaneGeometry(2.9, 1.7, 12, 6), p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, -.07 * Math.cos(p.getX(i) * 2.2) - .05 * (1 - (p.getY(i) / .85) ** 2)); g.rotateX(-Math.PI / 2 + .2); P('sail', g, 0, 2.3, 0.05); for (let i = 0; i < 4; i++) { P('plank', B(.5, .24, .4), -0.95 + i * .63, 1.0, .1); for (let k = 0; k < 9; k++) P(c[i % c.length], new THREE.SphereGeometry(.06 + rnd() * .02, 8, 6), -0.95 + i * .63 + (rnd() - .5) * .36, 1.14 + rnd() * .04, .1 + (rnd() - .5) * .28); } this.boxes.push({ x, z, w: 2.7, d: 1.3, r, top: 2 }); };
    stall(-24, -31, .2, ['red', 'green', 'trim']); stall(-30, -42, -2.9, ['trim', 'red']); stall(-38, -30, .1, ['green', 'trim']); stall(-21, -43, 3.0, ['red', 'trim']);
    for (const [x, z] of [[-9.6, 21], [-9.5, 21.9], [9.4, 6], [-27, -35.5], [-27.9, -35.1], [9.5, -33], [9.6, -33.9], [-9.5, -84]]) { this.put('plank', new THREE.LatheGeometry([[0, 0], [.27, 0], [.34, .42], [.27, .86], [.24, .86], [.24, .8], [0, .8]].map(a => new THREE.Vector2(...a)), 18), x, 0, z); for (const y of [.14, .32, .55, .73]) this.put('iron', new THREE.TorusGeometry(.345 - Math.abs(y - .43) * .16, .012, 6, 22).rotateX(Math.PI / 2), x, y, z); this.col.push([x, z, .35]); }
    for (const [x, z] of [[9.7, 24], [-9.8, 6.5], [9.8, -46], [-9.8, -70]]) { this.put('wood', B(.45, .08, 1.7), x, .48, z); for (const q of [-.7, .7]) this.put('wood', B(.4, .46, .08), x, .23, z + q); this.boxes.push({ x, z, w: .5, d: 1.8, r: 0, top: .5 }); }
    // her portrait, unfinished, on the painter's easel by the water
    const e = new THREE.Group(), wd = this.m.wood, bar = (a, b, r = .018) => { const A = V(...a), C = V(...b), m = new THREE.Mesh(new THREE.CylinderGeometry(r, r * 1.2, A.distanceTo(C), 8), wd); m.position.copy(A).lerp(C, .5); m.quaternion.setFromUnitVectors(V(0, 1, 0), C.sub(A).normalize()); m.castShadow = true; e.add(m); };
    bar([-.3, 0, .1], [-.05, 1.75, -.1]); bar([.3, 0, .1], [.05, 1.75, -.1]); bar([0, 0, -.7], [0, 1.7, -.11]); bar([-.3, .86, .05], [.3, .86, .05], .022); const t = new THREE.TextureLoader().load('painting.jpg'); t.colorSpace = THREE.SRGBColorSpace; const pn = new THREE.Mesh(B(.39, .457, .02), [wd, wd, wd, wd, new THREE.MeshStandardMaterial({ map: t, roughness: .45 }), wd]); pn.position.set(0, 1.12, .045); pn.rotation.x = -.1; pn.castShadow = true; e.add(pn); e.position.set(9.2, 0, 9.2); e.rotation.y = -0.3; this.scene.add(e); this.col.push([9.2, 9.2, .35]);
  }
  boats() {
    this.bo = []; const mk = (x, z, r, L, sail) => { const g = new THREE.Group(), N = 24, M = 8, P = [], I = []; for (let i = 0; i <= N; i++) for (let j = 0; j <= M; j++) { const u = i / N * 2 - 1, v = j / M * 2 - 1, w = .22 * L * Math.pow(1 - Math.pow(Math.abs(u), 2.6), .6) + .02, y = -.35 + .75 * Math.pow(Math.abs(v), 2.4) + .28 * u * u; P.push(w * v, y, u * L / 2); if (i < N && j < M) { const k = i * (M + 1) + j; I.push(k, k + 1, k + M + 1, k + 1, k + M + 2, k + M + 1); } } const h = new THREE.BufferGeometry(); h.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); h.setIndex(I); h.computeVertexNormals(); const H = new THREE.Mesh(h, this.m.hull); H.castShadow = H.receiveShadow = true; g.add(H);
      for (const q of [-.22, .05, .28]) { const b = new THREE.Mesh(B(.36 * L, .05, .28), this.m.wood); b.position.set(0, .18, q * L); g.add(b); } if (sail) { const m = new THREE.Mesh(new THREE.CylinderGeometry(.05, .08, 6, 8), this.m.wood); m.position.set(0, 3, L * .12); m.castShadow = true; g.add(m); const s = new THREE.Mesh(new THREE.CylinderGeometry(.16, .2, 4.2, 10), this.m.sail); s.position.set(0, 3.1, L * .12 - .2); s.castShadow = true; g.add(s); } g.position.set(x, WY + .2, z); g.rotation.y = r; this.scene.add(g); this.bo.push(g); };
    mk(-3.0, 16, .06, 5.2); mk(3.1, 2, -.05, 6.5, true); mk(-3.1, -36, .03, 6, false); mk(3.0, -44, .08, 5); mk(3.0, -80, 0, 7, true); mk(-3.0, -92, -.04, 5.2);
  }
  mill() { const x = 62, z = -96; this.put('brickB', new THREE.CylinderGeometry(3.4, 4.6, 9, 8), x, 4.5, z); this.put('wood', new THREE.CylinderGeometry(2.3, 3.3, 6, 8), x, 12, z); this.put('slate', new THREE.SphereGeometry(2.5, 14, 8, 0, 6.3, 0, 1.6), x, 15, z); const g = this.sails = new THREE.Group(); for (let i = 0; i < 4; i++) { const a = new THREE.Group(), b = new THREE.Mesh(B(.22, 9, .16), this.m.wood); b.position.y = 4.5; const s = new THREE.Mesh(B(1.5, 7.2, .05), this.m.sail); s.position.set(.75, 5, 0); a.add(b, s); a.rotation.z = i * Math.PI / 2; g.add(a); } g.position.set(x - 3, 15, z + 1.4); g.rotation.y = -1.1; this.scene.add(g); }
  lindens() {
    const q = this.hi ? 1 : .6, lin = () => { const L = [], C = []; for (let k = 0; k < 12; k++) { const a = rnd() * 6.28, r = rnd() * 1.25; C.push(V(Math.cos(a) * r, 3.6 + rnd() * 2.9, Math.sin(a) * r)); } for (let i = 0; i < 300 * q; i++) { const c = C[i % 12], d = V(rnd() - .5, rnd() - .45, rnd() - .5).normalize().multiplyScalar(.65 + rnd() * .45); L.push(card(c.clone().add(d), (.95 + rnd() * .5) / Math.sqrt(q), V(0, 4.2, 0).lerp(c, .5))); } return [mergeGeometries(L), trunk(.17, .09, 4.2, .08)]; }, far = () => { const L = []; for (let i = 0; i < 60; i++) { const d = V(rnd() - .5, rnd() - .4, rnd() - .5).normalize().multiplyScalar(2.3); L.push(card(d.add(V(0, 5, 0)), 2.6, V(0, 4.5, 0))); } return [mergeGeometries(L), trunk(.3, .15, 4)]; };
    const S = { oak: [], far: [] }; for (const s of [-1, 1]) for (let z = Z0 - 9; z > Z1 + 4; z -= 8.6) { if (BRIDGES.some(b => Math.abs(b - z) < 4.6)) continue; const x = s * (CW + 1.5); S.oak.push([x, 0, z + rnd(), .85 + rnd() * .3]); this.col.push([x, z + .5, .3]); }
    for (let i = 0; i < 240; i++) { const a = rnd() * 6.28, r = 130 + rnd() * 330; S.far.push([Math.cos(a) * r, -.4, Math.sin(a) * r - 30, .8 + rnd() * .8]); } this.plant({ oak: lin, far }, S);
  }
  update(dt, cam, who, dist) { super.update(dt, cam, who, dist); this.bo.forEach((b, i) => { b.position.y = WY + .2 + Math.sin(this.t * .9 + i * 2) * .018; b.rotation.z = Math.sin(this.t * .7 + i) * .018; }); this.sails.rotation.z = -this.t * .5; }
}
