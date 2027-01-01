// World kit (light, sky, fog, materials, houses, planting) and the first world built with it: Lisa's valley.
import * as THREE from 'three';
import { mergeGeometries, toCreasedNormals } from 'three/addons/utils/BufferGeometryUtils.js';
const { clamp, lerp, smoothstep: ss } = THREE.MathUtils;
let seed = 11; export const rnd = () => ((seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296);
// ---- noise
const PERM = new Uint8Array(512); { const p = [...Array(256).keys()]; for (let i = 255; i > 0; i--) { const j = rnd() * (i + 1) | 0;[p[i], p[j]] = [p[j], p[i]]; } for (let i = 0; i < 512; i++) PERM[i] = p[i & 255]; }
export function noise(x, y) {
  const X = Math.floor(x), Y = Math.floor(y), fx = x - X, fy = y - Y, u = fx * fx * fx * (fx * (fx * 6 - 15) + 10), v = fy * fy * fy * (fy * (fy * 6 - 15) + 10);
  const g = (a, b, dx, dy) => { const h = PERM[PERM[a & 255] + (b & 255)] / 255 * Math.PI * 2; return Math.cos(h) * dx + Math.sin(h) * dy; };
  return lerp(lerp(g(X, Y, fx, fy), g(X + 1, Y, fx - 1, fy), u), lerp(g(X, Y + 1, fx, fy - 1), g(X + 1, Y + 1, fx - 1, fy - 1), u), v) * 1.5;
}
export const fbm = (x, y, o = 4) => { let a = 0, s = 1, n = 0; for (let i = 0; i < o; i++) { a += s * noise(x, y); n += s; s *= 0.5; x = x * 2.03 + 17; y = y * 2.03 + 9; } return a / n; };
export const ridge = (x, y, o = 5) => { let a = 0, s = 1, n = 0, p = 1; for (let i = 0; i < o; i++) { let r = 1 - Math.abs(noise(x, y)); r *= r; a += s * r * p; p = clamp(r * 1.6, 0, 1); n += s; s *= 0.52; x = x * 2.1 + 5; y = y * 2.1 + 3; } return a / n; };
// ---- layout
export const TERRACE = 16, HALF = 160;
const BR = { x: 30, z0: -70, z1: -94, w: 2.1 };
export const v2 = a => new THREE.CatmullRomCurve3(a.map(([x, z]) => new THREE.Vector3(x, 0, z)), false, 'centripetal');
const PATH = v2([[-6.7, -4.2], [-7, -9], [-14, -15], [-29, -15], [-40, -23], [-36, -34], [-20, -37], [-8, -42], [-12, -52], [-26, -57], [-24, -64], [-6, -60], [14, -58], [28, -63], [30, -72], [30, -92], [33, -102], [46, -112], [44, -126], [26, -131], [4, -122], [-22, -112], [-46, -122], [-60, -138]]).getSpacedPoints(520);
const RIVER = v2([[190, -40], [120, -62], [70, -76], [30, -82], [-14, -84], [-50, -92], [-90, -112], [-150, -150], [-230, -190]]).getSpacedPoints(420);
export const HALFW = HALF;
export function nearest(L, x, z) { let b = 1e9, k = 0; for (let i = 0; i < L.length; i += 6) { const d = (L[i].x - x) ** 2 + (L[i].z - z) ** 2; if (d < b) { b = d; k = i; } } for (let i = Math.max(0, k - 6); i < Math.min(L.length, k + 7); i++) { const d = (L[i].x - x) ** 2 + (L[i].z - z) ** 2; if (d < b) { b = d; k = i; } } return [Math.sqrt(b), k]; }
function base(x, z) {
  const hillR = Math.hypot(x * 0.8, (z - 12) * (z > 12 ? 0.45 : 1.02));
  let h = 3.2 + fbm(x * 0.016, z * 0.016, 4) * 5 + 15.6 * (1 - ss(hillR, 15, 62)) ** 1.3;
  const rd = Math.hypot(Math.max(0, Math.abs(x) - 9.6), Math.max(0, -5 - z, z - 25)); h = lerp(TERRACE - 0.62, Math.min(h, TERRACE - 0.62 - rd * (z < 0 ? 0.26 : 0.06)), ss(rd, 0, 9)); if (rd > 45) h = Math.max(h, 0.9 + fbm(x * 0.016, z * 0.016, 4) * 4);
  const far = Math.hypot(x, z + 40), m = ss(far, 150, 420);
  if (m > 0) {
    const wx = x + fbm(x * 0.006, z * 0.006, 3) * 60, wz = z + fbm(x * 0.006 + 9, z * 0.006, 3) * 60, r = ridge(wx * 0.0062, wz * 0.0062);
    const valley = z > 60 ? 0.35 : 1, gapL = 1 - 0.75 * Math.exp(-(((x + 170) / 70) ** 2)) * (z < 0 ? 1 : 0); h += m * valley * gapL * (Math.pow(r, 1.7) * 205 + 14 * fbm(x * 0.03, z * 0.03, 3) + 8) + ss(far, 380, 800) * 60 * valley;
  }
  const lake = 1 - ss(Math.hypot((x + 175) * 0.8, z + 190), 45, 85); h = lerp(h, -4, lake);
  return h;
}
const pathH = []; { let raw = PATH.map(p => base(p.x, p.z)); for (let n = 0; n < 40; n++) raw = raw.map((h, i) => i < 1 || i > raw.length - 2 ? h : (raw[i - 1] + 2 * h + raw[i + 1]) / 4); raw.forEach((h, i) => { let v = Math.max(h, 1.0); const d = Math.min(Math.abs(PATH[i].z - BR.z0), Math.abs(PATH[i].z - BR.z1)); if (Math.abs(PATH[i].x - 30) < 5 && d < 10) v = lerp(1.35, v, ss(d, 1, 10)); pathH.push(v); }); }
const wobble = (x, z) => noise(x * 0.35, z * 0.35) * 0.5;
export function rawHeight(x, z, out) {
  let h = base(x, z), pd = 99;
  if (Math.abs(x) < HALF + 10 && Math.abs(z) < HALF + 10) {
    const [d, k] = nearest(PATH, x, z); pd = d + wobble(x, z); const onBr = Math.abs(x - BR.x) < 6 && z < BR.z0 - 1 && z > BR.z1 + 1; if (!onBr) h = lerp(pathH[k], h, ss(d, 1.6, 7));
  }
  const [rd] = nearest(RIVER, x, z), rw = 6.5 + noise(x * 0.05, z * 0.05) * 2; h = lerp(-2.4, h, ss(rd, rw * 0.45, rw + 9)); if (rd < rw + 9 && Math.abs(x - BR.x) < 5 && rd > rw + 1) h = Math.max(h, 0.7);
  if (out) { out[0] = pd; out[1] = rd - rw; } return h;
}
// ---- shared look
export const ATM = { uSunDir: { value: new THREE.Vector3() }, uHor: { value: new THREE.Color() }, uMist: { value: new THREE.Color() }, uGlow: { value: new THREE.Color() }, uDen: { value: 0.0036 }, uTime: { value: 0 } };
export function patchFog() {
  THREE.ShaderChunk.fog_pars_vertex = '#ifdef USE_FOG\n varying vec3 vFogP;\n#endif';
  THREE.ShaderChunk.fog_vertex = '#ifdef USE_FOG\n vFogP = mvPosition.xyz;\n#endif';
  THREE.ShaderChunk.fog_pars_fragment = '#ifdef USE_FOG\n varying vec3 vFogP; uniform vec3 fogColor; uniform float fogDensity;\n#endif';
  // aerial perspective: warm near haze turning blue-green with distance, thicker in the valley
  THREE.ShaderChunk.fog_fragment = `#ifdef USE_FOG
    float fd = length( vFogP ); vec3 fdir = ( vec4( vFogP / max( fd, 1e-3 ), 0.0 ) * viewMatrix ).xyz;
    float fy = cameraPosition.y + fdir.y * fd;
    float dens = fogDensity * mix( 1.0, 0.45, smoothstep( 10.0, 110.0, fy ) );
    float fa = 1.0 - exp( - pow( fd * dens, 1.35 ) );
    vec3 fc = mix( fogColor * vec3( 1.18, 1.06, 0.80 ), fogColor * vec3( 0.60, 0.82, 0.88 ), smoothstep( 40.0, 420.0, fd ) );
    gl_FragColor.rgb = mix( gl_FragColor.rgb, fc, fa * 0.92 );
  #endif`;
}
const TL = new THREE.TextureLoader();
const TEX = new URL('../tex/', import.meta.url).href;
export function tex(n, aniso = 8) { const f = (k, srgb) => { const t = TL.load(`${TEX}${n}_${k}.jpg`); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = aniso; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; }; return { map: f('d', true), normalMap: f('n') }; }

export const card = (P, s, up) => { const g = new THREE.PlaneGeometry(s, s), n = P.clone().sub(up).normalize(); const q = new THREE.Quaternion().setFromEuler(new THREE.Euler((rnd() - .5) * 1.6, rnd() * 6.28, (rnd() - .5) * 0.8)); g.applyQuaternion(q); g.translate(P.x, P.y, P.z); const N = g.attributes.normal; for (let i = 0; i < 4; i++) N.setXYZ(i, n.x, n.y * 0.8 + 0.25, n.z); return g; };
export const V = (x, y, z) => new THREE.Vector3(x, y, z), trunk = (r0, r1, h, bend = 0) => { const g = new THREE.CylinderGeometry(r1, r0, h, 7, 4); g.translate(0, h / 2, 0); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i) / h; p.setX(i, p.getX(i) + Math.sin(y * 3) * bend); } g.computeVertexNormals(); return g; };

export class World {
  constructor(scene, renderer, { hi = true, bare = false } = {}) {
    this.scene = scene; this.r = renderer; this.hi = hi; this.col = []; this.boxes = []; this.t = 0; if (bare) return;
    this.terrain(); this.water(); this.light(); this.mats(); this.terrace(); this.bridge(); this.village(); this.trees(); this.grass(); this.rocks(); this.birds();
    this.setTime('golden');
  }
  raw(x, z, out) { return rawHeight(x, z, out); }
  terrain() {
    const N = this.N = 256, S = HALF * 2 / N, n1 = N + 1; this.S = S; this.H = new Float32Array(n1 * n1); const P = this.P = new Float32Array(n1 * n1), out = [0, 0];
    for (let j = 0; j < n1; j++) for (let i = 0; i < n1; i++) { const k = j * n1 + i; this.H[k] = this.raw(i * S - HALF, j * S - HALF, out); P[k] = out[0]; }
    const mk = (pos, nrm, uvp, idx) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('aPath', new THREE.BufferAttribute(uvp, 1)); g.setIndex(idx); g.computeVertexNormals(); return g; };
    const pos = new Float32Array(n1 * n1 * 3), idx = []; for (let j = 0; j < n1; j++) for (let i = 0; i < n1; i++) { const k = j * n1 + i; pos[k * 3] = i * S - HALF; pos[k * 3 + 1] = this.H[k]; pos[k * 3 + 2] = j * S - HALF; if (i < N && j < N) idx.push(k, k + n1, k + 1, k + 1, k + n1, k + n1 + 1); }
    const near = mk(pos, 0, P, idx);
    const M = this.hi ? 280 : 230, R = 900, m1 = M + 1, fp = new Float32Array(m1 * m1 * 3), fa = new Float32Array(m1 * m1).fill(99), fi = [], w = u => Math.sign(u) * (0.52 * Math.abs(u) + 0.48 * u * u) * R;
    for (let j = 0; j < m1; j++) for (let i = 0; i < m1; i++) { const k = j * m1 + i, x = w(i / M * 2 - 1), z = w(j / M * 2 - 1); let h = this.raw(x, z); const ins = Math.min(HALF - Math.abs(x), HALF - Math.abs(z)); if (ins > 0) h -= Math.min(6, 0.3 + ins * 0.7); fp[k * 3] = x; fp[k * 3 + 1] = h; fp[k * 3 + 2] = z; }
    for (let j = 0; j < M; j++) for (let i = 0; i < M; i++) { const k = j * m1 + i, x = fp[k * 3], z = fp[k * 3 + 2]; if (Math.max(Math.abs(x), Math.abs(z), Math.abs(fp[(k + 1) * 3]), Math.abs(fp[(k + m1) * 3 + 2])) < HALF - 16) continue; fi.push(k, k + m1, k + 1, k + 1, k + m1, k + m1 + 1); }
    const far = mk(fp, 0, fa, fi);
    const g = tex('grass'), d = tex('dirt'), r = tex('rock'), mat = new THREE.MeshStandardMaterial({ roughness: 0.95, metalness: 0 });
    mat.onBeforeCompile = sh => {
      Object.assign(sh.uniforms, { tG: { value: g.map }, tD: { value: d.map }, tR: { value: r.map }, nG: { value: g.normalMap }, nD: { value: d.normalMap }, nR: { value: r.normalMap } });
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute float aPath; varying float vPa; varying vec3 vW, vWN;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvPa = aPath; vW = position; vWN = normal;');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
        varying float vPa; varying vec3 vW, vWN; uniform sampler2D tG, tD, tR, nG, nD, nR;
        float h2( vec2 p ){ p = fract( p * vec2( 123.34, 456.21 ) ); p += dot( p, p + 45.32 ); return fract( p.x * p.y ); }
        float vn( vec2 p ){ vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3.0 - 2.0 * f ); return mix( mix( h2( i ), h2( i + vec2( 1, 0 ) ), f.x ), mix( h2( i + vec2( 0, 1 ) ), h2( i + vec2( 1, 1 ) ), f.x ), f.y ); }
        vec3 wpN; float wR, wD;`)
        .replace('#include <map_fragment>', `
        float sl = 1.0 - normalize( vWN ).y, n1 = vn( vW.xz * 0.045 ), n2 = vn( vW.xz * 0.21 ), n3 = vn( vW.xz * 1.3 );
        float dist = length( vW.xz - cameraPosition.xz );
        wR = clamp( smoothstep( 0.16, 0.36, sl + ( n2 - 0.5 ) * 0.14 ) + smoothstep( 46.0, 95.0, vW.y + n1 * 30.0 ) * 0.8, 0.0, 1.0 );
        wD = 1.0 - smoothstep( 1.0, 2.1, vPa + ( n3 - 0.5 ) * 0.8 ); wD = max( wD, ( 1.0 - smoothstep( 0.15, 1.0, vW.y + n3 * 0.5 ) ) );
        vec3 G = texture2D( tG, vW.xz * 0.33 ).rgb, G2 = texture2D( tG, vW.zx * 0.047 ).rgb; G = mix( G, G2 * 1.1, 0.45 );
        G *= mix( vec3( 0.92, 1.0, 0.60 ), vec3( 0.62, 0.88, 0.52 ), n1 ); G = mix( G, vec3( 0.30, 0.235, 0.09 ), smoothstep( 0.45, 0.95, n2 * 0.6 + n1 * 0.55 ) * 0.38 );
        vec3 D = texture2D( tD, vW.xz * 0.28 ).rgb * vec3( 1.15, 0.92, 0.66 );
        vec3 an = abs( normalize( vWN ) ); vec3 Rk = ( texture2D( tR, vec2( vW.y * 0.022, vW.z * 0.04 ) + n1 ).rgb * an.x + texture2D( tR, vec2( vW.y * 0.022, vW.x * 0.04 ) + n1 ).rgb * an.z + texture2D( tR, vW.xz * 0.055 ).rgb * an.y ) / ( an.x + an.y + an.z );
        Rk *= vec3( 0.95, 0.84, 0.62 );
        vec3 C = mix( G, D, wD ); C = mix( C, Rk, wR * ( 1.0 - wD ) ); ${this.groundGlsl || ''} diffuseColor.rgb = C;`)
        .replace('#include <normal_fragment_maps>', `
        vec3 tn = mix( texture2D( nG, vW.xz * 0.33 ).xyz, texture2D( nD, vW.xz * 0.28 ).xyz, wD ); tn = mix( tn, texture2D( nR, vW.xz * 0.055 + vW.y * 0.04 ).xyz, wR * ( 1.0 - wD ) ) * 2.0 - 1.0;
        float nf = 1.0 / ( 1.0 + dist * 0.012 ); vec3 wn = normalize( vWN + vec3( tn.x, 0.0, -tn.y ) * ( 0.75 + wR * 0.6 ) * nf ); normal = normalize( ( viewMatrix * vec4( wn, 0.0 ) ).xyz );`);
    };
    const a = new THREE.Mesh(near, mat), b = new THREE.Mesh(far, mat); a.receiveShadow = true; this.scene.add(a, b);
  }
  meshH(x, z) {
    const S = this.S, N = this.N, fx = clamp((x + HALF) / S, 0, N - 1e-3), fz = clamp((z + HALF) / S, 0, N - 1e-3), i = fx | 0, j = fz | 0, u = fx - i, v = fz - j, n1 = N + 1, k = j * n1 + i, H = this.H;
    return u + v < 1 ? H[k] + (H[k + 1] - H[k]) * u + (H[k + n1] - H[k]) * v : H[k + n1 + 1] + (H[k + n1] - H[k + n1 + 1]) * (1 - u) + (H[k + 1] - H[k + n1 + 1]) * (1 - v);
  }
  ground = (x, z) => {
    let h = this.meshH(x, z);
    if (Math.abs(x) < 9 && z > -4.6 && z < 11.2) return Math.max(h, TERRACE);
    if (x > -8.3 && x < -5.1 && z <= -4.6 && z > -6.4) return Math.max(h, TERRACE - (Math.ceil((-4.6 - z) / 0.6)) * 0.14);
    if (Math.abs(x - BR.x) < BR.w + 0.4 && z < BR.z0 + 3 && z > BR.z1 - 3) h = Math.max(h, this.deck(z));
    return h;
  };
  deck(z) { const c = (BR.z0 + BR.z1) / 2, t = clamp((z - c) / 15, -1, 1); return 1.2 + 2.1 * (0.5 + 0.5 * Math.cos(t * Math.PI)); }
  blocked(x, z) {
    if (Math.abs(x) > HALF - 8 || Math.abs(z) > HALF - 8) return true;
    const g = this.ground(x, z); if (g < 0.02) return true;
    for (const [cx, cz, r] of this.col) if ((x - cx) ** 2 + (z - cz) ** 2 < (r + 0.28) ** 2) return true;
    for (const b of this.boxes) { const c = Math.cos(b.r), s = Math.sin(b.r), dx = x - b.x, dz = z - b.z, lx = dx * c - dz * s, lz = dx * s + dz * c; if (Math.abs(lx) < b.w / 2 + 0.3 && Math.abs(lz) < b.d / 2 + 0.3 && g < b.top) return true; }
    return false;
  }
  water() {
    const m = this.wm = new THREE.MeshStandardMaterial({ color: 0x1c3a36, roughness: 0.08, metalness: 0.0, transparent: true, opacity: 0.93 });
    m.onBeforeCompile = sh => {
      sh.uniforms.uTime = ATM.uTime; sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW = ( modelMatrix * vec4( position, 1.0 ) ).xyz;');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vW; uniform float uTime;').replace('#include <normal_fragment_maps>', `
        vec2 q = vW.xz; float t = uTime; vec2 g = vec2( 0.0 );
        for ( int i = 0; i < 6; i ++ ) { float fi = float( i ), an = fi * 1.13 + 0.4, k = 0.5 * pow( 1.75, fi ); vec2 d = vec2( cos( an ), sin( an ) ); g += d * cos( dot( q + g * 0.6, d ) * k + t * ( 0.7 + fi * 0.33 ) ) * ${(this.wave ?? 0.032).toFixed(4)}; }
        float fdw = 1.0 / ( 1.0 + length( vViewPosition ) * 0.012 ); normal = normalize( ( viewMatrix * vec4( normalize( vec3( g.x * fdw, 1.0, g.y * fdw ) ), 0.0 ) ).xyz );`);
    };
    const w = new THREE.Mesh(new THREE.PlaneGeometry(1500, 1100).rotateX(-Math.PI / 2), m); w.position.set(0, 0, -350); w.receiveShadow = true; this.scene.add(w);
  }
  light() {
    const s = this.sun = new THREE.DirectionalLight(0xffffff, 3); s.castShadow = true; const q = this.hi ? 2048 : 1536; s.shadow.mapSize.set(q, q); s.shadow.bias = -0.0003; s.shadow.normalBias = 0.012; this.scene.add(s, s.target);
    this.hemi = new THREE.HemisphereLight(0xffffff, 0x554422, 0.55); this.scene.add(this.hemi);
    const U = this.skyU = { top: { value: new THREE.Color() }, mid: { value: new THREE.Color() }, hor: { value: new THREE.Color() }, sunC: { value: new THREE.Color() }, sunD: { value: new THREE.Vector3() }, uTime: ATM.uTime, cl: { value: 1 }, star: { value: 0 } };
    const sky = this.sky = new THREE.Mesh(new THREE.SphereGeometry(1500, 48, 32), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: U,
      vertexShader: 'varying vec3 d; void main(){ d = position; vec4 p = projectionMatrix * modelViewMatrix * vec4( position, 1.0 ); gl_Position = p.xyww; }',
      fragmentShader: `varying vec3 d; uniform vec3 top, mid, hor, sunC, sunD; uniform float uTime, cl, star;
        float h2( vec2 p ){ p = fract( p * vec2( 123.34, 456.21 ) ); p += dot( p, p + 45.32 ); return fract( p.x * p.y ); }
        float vn( vec2 p ){ vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3.0 - 2.0 * f ); return mix( mix( h2( i ), h2( i + vec2( 1, 0 ) ), f.x ), mix( h2( i + vec2( 0, 1 ) ), h2( i + vec2( 1, 1 ) ), f.x ), f.y ); }
        float fb( vec2 p ){ float a = 0.0, s = 0.5; for ( int i = 0; i < 5; i ++ ) { a += s * vn( p ); p = p * 2.07 + 3.1; s *= 0.5; } return a; }
        void main(){ vec3 n = normalize( d ); float y = max( n.y, 0.0 ); vec3 c = mix( hor, mid, smoothstep( 0.0, 0.20, y ) ); c = mix( c, top, smoothstep( 0.14, 0.75, y ) );
          float s = max( dot( n, sunD ), 0.0 ); c += sunC * ( pow( s, 6.0 ) * 0.16 + pow( s, 60.0 ) * 0.3 + smoothstep( 0.9994, 0.9997, s ) * 14.0 * ( 1.0 - step( 0.01, star ) ) );
          vec2 q = n.xz / ( y + 0.16 ) * 0.9 + uTime * 0.0022; float w = fb( q * vec2( 0.8, 1.6 ) + fb( q * 1.6 ) * 0.7 ); float a = smoothstep( 0.46, 0.80, w ) * smoothstep( 0.015, 0.22, y ) * cl;
          vec3 cc = mix( hor * 1.12, vec3( 1.0, 0.96, 0.86 ) * dot( hor, vec3( 0.42 ) ) * 1.15, 0.55 ) + sunC * pow( s, 3.0 ) * 0.10; c = mix( c, cc, a * 0.62 );
          if ( star > 0.0 ) { // stars, a milky band, and the moon where the sun would be
            vec3 a = abs( n ), q3 = n / max( a.x, max( a.y, a.z ) ); vec2 f = a.x > a.y && a.x > a.z ? q3.yz + 3.0 : a.y > a.z ? q3.xz + 7.0 : q3.xy + 11.0; float band = exp( - pow( dot( n, normalize( vec3( 0.55, 0.35, -0.75 ) ) ) * 3.2, 2.0 ) );
            for ( int i = 0; i < 2; i ++ ) { float k = i == 0 ? 34.0 : 95.0; vec2 g = f * k, id = floor( g ); float r = h2( id + 1.7 ); if ( r > ( i == 0 ? 0.86 : 0.80 - band * 0.25 ) ) { vec2 o = vec2( h2( id + 9.1 ), h2( id + 4.3 ) ) * 0.7 + 0.15; float e = length( fract( g ) - o ), b = h2( id + 2.9 ); float tw = 0.75 + 0.25 * sin( uTime * ( 2.0 + b * 4.0 ) + r * 90.0 ); vec3 tint = mix( vec3( 1.0, 0.86, 0.62 ), vec3( 0.72, 0.84, 1.0 ), h2( id + 6.6 ) ); c += star * tint * tw * ( i == 0 ? ( exp( - e * e * 320.0 ) * ( 0.5 + 2.6 * b * b * b ) + exp( - e * e * 24.0 ) * 0.10 * b * b * b ) : exp( - e * e * 130.0 ) * 0.5 * b ) * smoothstep( 0.0, 0.16, y ); } }
            c += star * band * vec3( 0.045, 0.055, 0.085 ) * ( 0.5 + fb( f * 7.0 ) ) * smoothstep( 0.0, 0.3, y );
            float mo = dot( n, sunD ), lit = smoothstep( 0.99935, 0.99945, mo ) * smoothstep( 0.99925, 0.99915, dot( n, normalize( sunD + vec3( 0.018, 0.012, 0.0 ) ) ) ); c += vec3( 1.0, 0.93, 0.74 ) * ( lit * 5.0 + pow( max( mo, 0.0 ), 900.0 ) * 0.22 ); }
          if ( n.y < 0.0 ) c = mix( hor, hor * vec3( 0.30, 0.27, 0.16 ), smoothstep( 0.0, 0.25, -n.y ) );
          gl_FragColor = vec4( c, 1.0 );
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }` })); sky.frustumCulled = false; sky.renderOrder = -10; this.scene.add(sky); this.pm = new THREE.PMREMGenerator(this.r);
  }
  setTime(k) {
    const T = (this.times || { morning: { d: [-0.72, 0.42, 0.60], c: [1, 0.86, 0.66], i: 3.4, top: [0.16, 0.33, 0.42], mid: [0.40, 0.58, 0.58], hor: [0.78, 0.76, 0.60], den: 0.0060, env: 0.62, e: 1.0 },
      golden: { d: [-0.60, 0.56, 0.60], c: [1, 0.86, 0.66], i: 4.0, top: [0.14, 0.27, 0.30], mid: [0.36, 0.50, 0.44], hor: [0.76, 0.70, 0.46], den: 0.0046, env: 0.60, e: 1.0 },
      dusk: { d: [-0.88, 0.17, 0.34], c: [1, 0.50, 0.24], i: 2.6, top: [0.055, 0.10, 0.17], mid: [0.22, 0.25, 0.30], hor: [0.62, 0.38, 0.22], den: 0.0050, env: 0.62, e: 1.05 } })[k];
    const col = a => new THREE.Color().setRGB(...a), U = this.skyU; this.sunDir = new THREE.Vector3(...T.d).normalize(); this.sun.color = col(T.c); this.sun.intensity = T.i;
    U.top.value = col(T.top); U.mid.value = col(T.mid); U.hor.value = col(T.hor); U.sunC.value = col(T.c); U.sunD.value.copy(this.sunDir); U.star.value = T.star || 0; this.onTime?.(k, T);
    this.scene.fog = new THREE.FogExp2(0xffffff, T.den); this.scene.fog.color.copy(col(T.hor)).lerp(col(T.mid), 0.55); this.hemi.color.copy(col(T.mid)); this.hemi.groundColor.setRGB(...(T.gnd || [0.35, 0.25, 0.10]));
    const es = new THREE.Scene(), m = this.sky.clone(); es.add(m); const cl = U.cl.value; this.env?.dispose(); const sc = U.sunC.value.clone(); U.sunC.value.multiplyScalar(0.0); this.env = this.pm.fromScene(es, 0.03, 0.1, 2000); U.sunC.value.copy(sc); this.scene.environment = this.env.texture; this.scene.environmentIntensity = T.env; this.r.toneMappingExposure = T.e; this.time = k;
  }
  mats() {
    const M = (n, c, s = 1, r = 0.9) => { const t = tex(n); const m = new THREE.MeshStandardMaterial({ ...t, roughness: r }); m.color.setRGB(...c); m.userData.s = s; return m; };
    this.m = { stone: M('stone', [1.75, 1.62, 1.40], 0.45), plaster: M('plaster', [2.1, 2.15, 2.0], 0.3), ochre: M('plaster', [1.9, 1.7, 1.3], 0.3), roof: M('roof', [0.95, 1.05, 0.98], 0.5), floor: M('floor', [1.5, 2.3, 2.5], 0.45, 0.62), wood: new THREE.MeshStandardMaterial({ color: 0x3a2414, roughness: 0.8 }), dark: new THREE.MeshStandardMaterial({ color: 0x0c0906, roughness: 1 }), sand: M('plaster', [1.95, 2.15, 2.3], 0.5) }; this.bag = {}; this.V = new THREE.Vector3();
  }
  put(mat, g, x, y, z, ry = 0, off = [0, 0, 0]) { // uv in metres, then move into place
    g = toCreasedNormals(g, 0.62); const p = g.attributes.position, n = g.attributes.normal, uv = new Float32Array(p.count * 2), s = this.m[mat].userData.s || 1;
    for (let i = 0; i < p.count; i++) { const nx = Math.abs(n.getX(i)), ny = Math.abs(n.getY(i)), nz = Math.abs(n.getZ(i)); let u, v; if (ny > 0.75) { u = p.getX(i); v = p.getZ(i); } else if (nx > nz) { u = p.getZ(i); v = p.getY(i) / Math.max(0.3, 1); } else { u = p.getX(i); v = p.getY(i); } uv[i * 2] = u * s; uv[i * 2 + 1] = v * s; }
    g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.translate(...off); g.rotateY(ry); g.translate(x, y, z); (this.bag[mat] ||= []).push(g);
  }
  flush() { for (const k in this.bag) { const m = new THREE.Mesh(mergeGeometries(this.bag[k]), this.m[k]); m.castShadow = m.receiveShadow = true; this.scene.add(m); } this.bag = {}; }
  terrace() {
    const B = (w, h, d) => new THREE.BoxGeometry(w, h, d), T = TERRACE;
    this.put('floor', B(18, 0.3, 15.8), 0, T - 0.15, 3.3); this.put('stone', B(18.3, 5, 0.5), 0, T - 2.75, -4.55); this.put('stone', B(0.5, 5, 16), -9.1, T - 2.75, 3.4); this.put('stone', B(0.5, 5, 16), 9.1, T - 2.75, 3.4);
    for (let i = 1; i <= 4; i++) this.put('stone', B(3.0, 0.5, 0.62), -6.7, T - 0.25 - i * 0.14, -4.3 - i * 0.6);
    // parapet, broken on the left by the steps down to the winding road
    const par = (x0, x1) => { this.put('sand', B(x1 - x0, 0.72, 0.34), (x0 + x1) / 2, T + 0.36, -4.3); this.put('sand', B(x1 - x0 + 0.08, 0.10, 0.52), (x0 + x1) / 2, T + 0.77, -4.3); this.boxes.push({ x: (x0 + x1) / 2, z: -4.3, w: x1 - x0, d: 0.5, r: 0, top: 99 }); };
    par(-9.1, -8.2); par(-5.2, 9.1);
    for (const s of [-1, 1]) { this.put('sand', B(0.34, 0.72, 15), 9.0 * s, T + 0.36, 3.3); this.put('sand', B(0.5, 0.1, 15), 9.0 * s, T + 0.77, 3.3); this.boxes.push({ x: 9 * s, z: 3.3, w: 0.5, d: 15.4, r: 0, top: 99 }); }
    // loggia columns stand on the parapet, as at the edges of the panel
    const prof = [[0.27, 0], [0.27, 0.07], [0.23, 0.10], [0.25, 0.17], [0.20, 0.22], [0.185, 0.27], [0.19, 1.0], [0.165, 2.55], [0.185, 2.60], [0.165, 2.64], [0.20, 2.74], [0.27, 2.84], [0.27, 2.94]].map(a => new THREE.Vector2(...a));
    const xs = [-8.65, -4.75, -1.6, 1.6, 4.75, 8.65]; for (const x of xs) this.put('sand', new THREE.LatheGeometry(prof, 56), x, T + 0.82, -4.3);
    for (let i = 0; i < xs.length - 1; i++) { const a = xs[i], b = xs[i + 1], w = b - a, r = w / 2 - 0.2, sh = new THREE.Shape(); sh.moveTo(-w / 2, 0); sh.lineTo(-w / 2, r + 0.65); sh.lineTo(w / 2, r + 0.65); sh.lineTo(w / 2, 0); sh.lineTo(r, 0); sh.absarc(0, 0, r, 0, Math.PI, false); sh.lineTo(-w / 2, 0); this.put('plaster', new THREE.ExtrudeGeometry(sh, { depth: 0.42, bevelEnabled: false, curveSegments: 20 }), (a + b) / 2, T + 3.76, -4.51); }
    this.put('sand', B(18.2, 0.18, 0.62), 0, T + 6.35, -4.3);
    // palazzo behind
    this.house(0, 18, 30, 12, 8.5, 0, 'ochre', { base: T, door: 1, rows: 2 });
    // easel with the unfinished panel
    const e = new THREE.Group(), wd = this.m.wood, bar = (a, b, r = 0.018) => { const A = new THREE.Vector3(...a), C = new THREE.Vector3(...b), m = new THREE.Mesh(new THREE.CylinderGeometry(r, r * 1.2, A.distanceTo(C), 8), wd); m.position.copy(A).lerp(C, 0.5); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), C.sub(A).normalize()); m.castShadow = true; e.add(m); };
    bar([-0.34, 0, 0.1], [-0.05, 1.85, -0.12]); bar([0.34, 0, 0.1], [0.05, 1.85, -0.12]); bar([0, 0, -0.75], [0, 1.8, -0.13]); bar([-0.34, 0.78, 0.06], [0.34, 0.78, 0.06], 0.022);
    const pt = TL.load('painting.jpg'); pt.colorSpace = THREE.SRGBColorSpace; const pn = new THREE.Mesh(new THREE.BoxGeometry(0.53, 0.77, 0.02), [wd, wd, wd, wd, new THREE.MeshStandardMaterial({ map: pt, roughness: 0.45 }), wd]); pn.position.set(0, 1.19, 0.045); pn.rotation.x = -0.11; pn.castShadow = true; e.add(pn);
    e.position.set(3.6, T, 1.6); e.rotation.y = -0.75; this.scene.add(e); this.col.push([3.6, 1.5, 0.35]);
    // terracotta pots with lemon trees
    this.pots = [[-8.1, 6], [8.1, 6], [-8.1, 1.5], [8.1, -2.6], [-3.2, 10.2], [3.2, 10.2]]; for (const [x, z] of this.pots) { this.put('ochre', new THREE.LatheGeometry([[0, 0], [0.24, 0], [0.34, 0.5], [0.39, 0.52], [0.39, 0.6], [0.33, 0.6], [0.3, 0.52], [0, 0.52]].map(a => new THREE.Vector2(...a)), 22), x, T, z); this.col.push([x, z, 0.4]); }
  }
  house(x, z, w, d, h, r, mat, { base, door = 1, rows = 1, noRoof } = {}) {
    const B = (a, b, c) => new THREE.BoxGeometry(a, b, c); let y = base; if (y === undefined) { y = 1e9; for (const a of [-1, 0, 1]) for (const b of [-1, 0, 1]) y = Math.min(y, this.meshH(x + a * w / 2, z + b * d / 2)); y -= 0.1; }
    this.put(mat, B(w, h + 1, d), x, y, z, r, [0, h / 2 - 0.5, 0]); this.put('stone', B(w + 0.16, 1.7, d + 0.16), x, y, z, r, [0, 0.1, 0]); this.boxes.push({ x, z, w, d, r, top: y + h });
    if (!noRoof) { const rh = Math.min(w, d) * 0.23, ov = 0.45, L = w > d, a = (L ? d : w) / 2 + ov, b = (L ? w : d) / 2 + ov * 0.7, s = new THREE.Shape(); s.moveTo(-a, 0); s.lineTo(0, rh); s.lineTo(a, 0); s.lineTo(a, 0.14); s.lineTo(0, rh + 0.16); s.lineTo(-a, 0.14); const g = new THREE.ExtrudeGeometry(s, { depth: b * 2, bevelEnabled: false }); g.translate(0, 0, -b); if (L) g.rotateY(Math.PI / 2); this.put('roof', g, x, y, z, r, [0, h - 0.06, 0]);
      const gs = new THREE.Shape(); gs.moveTo(-a + ov, 0); gs.lineTo(0, rh * 0.94); gs.lineTo(a - ov, 0); const gg = new THREE.ExtrudeGeometry(gs, { depth: (b - ov * 0.7) * 2 - 0.02, bevelEnabled: false }); gg.translate(0, 0, -(b - ov * 0.7) + 0.01); if (L) gg.rotateY(Math.PI / 2); this.put(mat, gg, x, y, z, r, [0, h - 0.05, 0]); }
    const arch = (aw, ah) => { if (this.square) { const q = new THREE.Shape(); q.moveTo(-aw / 2, 0); q.lineTo(aw / 2, 0); q.lineTo(aw / 2, ah + aw * 0.35); q.lineTo(-aw / 2, ah + aw * 0.35); return q; } const s = new THREE.Shape(); s.moveTo(-aw / 2, 0); s.lineTo(aw / 2, 0); s.lineTo(aw / 2, ah); s.absarc(0, ah, aw / 2, 0, Math.PI, false); return s; };
    const side = (len, off, ang) => { const n = Math.max(1, Math.floor(len / 3.1)); for (let k = 0; k < rows; k++) for (let i = 0; i < n; i++) { const u = (i + 0.5 - n / 2) * len / n, isDoor = k === 0 && door && ang === (this.fr ?? Math.PI) && i === (n / 2 | 0), aw = isDoor ? 1.5 : 0.85, ah = isDoor ? 2.2 : 1.05, yy = isDoor ? 0 : 1.55 + k * (h / rows) * 0.93;
      const fr = new THREE.ExtrudeGeometry(arch(aw + 0.3, ah + (isDoor ? 0 : 0.1)), { depth: 0.12, bevelEnabled: false, curveSegments: 10 }), inn = new THREE.ExtrudeGeometry(arch(aw, ah), { depth: 0.135, bevelEnabled: false, curveSegments: 10 }); for (const [m, g] of [['sand', fr], [isDoor ? 'wood' : 'dark', inn]]) { g.translate(u, yy, off); g.rotateY(ang); this.put(m, g, x, y, z, r); }
      if (!isDoor) for (const q of [-1, 1]) { const g = B(aw * 0.5, ah + 0.25, 0.05); g.translate(u + q * (aw * 0.78 + 0.05), yy + ah / 2 + 0.08, off + 0.10); g.rotateY(ang); this.put(this.m.shut ? 'shut' : 'wood', g, x, y, z, r); } } };
    side(w, d / 2, 0); side(w, d / 2, Math.PI); if (d > 3) { side(d, w / 2, Math.PI / 2); side(d, w / 2, -Math.PI / 2); }
  }
  bridge() {
    const L = 34, c = (BR.z0 + BR.z1) / 2, s = new THREE.Shape(), n = 40, dk = t => this.deck(c + t); s.moveTo(-L / 2, -3); for (let i = 0; i <= n; i++) { const t = -L / 2 + L * i / n; s.lineTo(t, dk(t)); } s.lineTo(L / 2, -3); s.lineTo(-L / 2, -3);
    for (const [o, r] of [[0, 2.55], [-6.6, 2.0], [6.6, 2.0]]) { const p = new THREE.Path(); p.moveTo(o + r, -2.9); p.lineTo(o + r, 0.1); p.absarc(o, 0.1, r, 0, Math.PI, false); p.lineTo(o - r, -2.9); s.holes.push(p); }
    const g = new THREE.ExtrudeGeometry(s, { depth: BR.w * 2, bevelEnabled: false, curveSegments: 18 }); g.translate(0, 0, -BR.w); g.rotateY(Math.PI / 2); this.put('stone', g, BR.x, 0, c);
    for (const q of [-1, 1]) { const p = new THREE.Shape(); for (let i = 0; i <= n; i++) { const t = -L / 2 + L * i / n; i ? p.lineTo(t, dk(t) - 0.1) : p.moveTo(t, dk(t) - 0.1); } for (let i = n; i >= 0; i--) { const t = -L / 2 + L * i / n; p.lineTo(t, dk(t) + 0.72); } const e = new THREE.ExtrudeGeometry(p, { depth: 0.34, bevelEnabled: false }); e.translate(0, 0, -0.17); e.rotateY(Math.PI / 2); this.put('stone', e, BR.x + q * (BR.w + 0.1), 0, c); this.boxes.push({ x: BR.x + q * (BR.w + 0.2), z: c, w: 0.3, d: L, r: 0, top: 99 }); }
  }
  village() {
    const H = [[55, -104, 8, 6, 5.5, 0.3], [62, -114, 7, 7, 7.2, 0.1, 2], [56, -124, 9, 6, 5.2, -0.2], [50, -136, 7, 6, 6.6, 0.4, 2], [36, -140, 9, 6, 5, 0.05], [36, -118, 6, 5.5, 5.2, 0.5], [22, -141, 7, 6, 6.4, -0.15, 2], [70, -126, 8, 6, 5, 0.5], [-62, -30, 10, 7, 5.8, 0.7, 2], [66, -30, 11, 7, 6.2, -0.5, 2], [-48, -78, 8, 6, 4.8, 0.2]];
    H.forEach(([x, z, w, d, h, r, rows = 1], i) => this.house(x, z, w, d, h, r, ['plaster', 'ochre', 'stone'][i % 3], { rows }));
    // church and campanile
    this.house(12, -146, 8, 15, 8.5, 0, 'stone', { rows: 1 }); this.house(19.5, -150, 3.6, 3.6, 19, 0, 'stone', { rows: 4, door: 0 });
    // a well in the square
    const y = this.meshH(38, -127) - 0.05; this.put('stone', new THREE.LatheGeometry([[0.62, 0], [0.95, 0], [0.95, 0.85], [1.02, 0.88], [1.02, 0.98], [0.62, 0.98], [0.62, 0]].map(a => new THREE.Vector2(...a)), 24), 37, y, -122); this.col.push([37, -122, 1]);
    for (const s of [-1, 1]) this.put('wood', new THREE.BoxGeometry(0.12, 2.2, 0.12), 37 + s * 0.85, y + 1.1, -122); this.put('wood', new THREE.BoxGeometry(1.9, 0.12, 0.12), 37, y + 2.2, -122);
    // dry stone walls beside the road
    for (let i = 60; i < 210; i += 1) { if (i % 52 > 30) continue; const p = PATH[i], q = PATH[i + 1], a = Math.atan2(q.x - p.x, q.z - p.z), x = p.x + Math.cos(a) * 3.0, z = p.z - Math.sin(a) * 3.0; this.put('stone', new THREE.BoxGeometry(0.42, 0.95, 1.05), x, this.meshH(x, z) + 0.15 + rnd() * 0.06, z, a); this.col.push([x, z, 0.35]); }
    this.flush();
  }
  leafTex(kind) {
    const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); const n = kind === 'cyp' ? 420 : 170;
    for (let i = 0; i < n; i++) { const a = rnd() * 6.28, r = Math.sqrt(rnd()) * 108, x = 128 + Math.cos(a) * r, y = 128 + Math.sin(a) * r, l = 50 + rnd() * 45; g.save(); g.translate(x, y); g.rotate(kind === 'cyp' ? (rnd() - .5) * 0.9 : rnd() * 6.28); g.fillStyle = `hsl(${kind === 'ol' ? 75 + rnd() * 22 : 78 + rnd() * 26},${kind === 'ol' ? 16 + rnd() * 12 : 34 + rnd() * 18}%,${l * (kind === 'cyp' ? .30 : kind === 'ol' ? .56 : .40)}%)`; g.beginPath(); const w = kind === 'cyp' ? 3.2 : kind === 'ol' ? 3.4 : 6.5, h = kind === 'cyp' ? 15 : kind === 'ol' ? 14 : 11; g.ellipse(0, 0, w, h, 0, 0, 6.28); g.fill(); g.restore(); }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
  }
  trees() {
    const q = this.hi ? 1 : 0.6, kinds = {
      cyp: () => { const L = []; for (let i = 0; i < 210 * q; i++) { const y = Math.pow(rnd(), 0.85), R = 0.72 * Math.pow(Math.sin(Math.min(1, y * 1.02 + 0.06) * Math.PI), 0.55) * (1 - y * 0.55), a = rnd() * 6.28, r = R * (0.72 + rnd() * 0.28); L.push(card(V(Math.cos(a) * r, 0.7 + y * 8.6, Math.sin(a) * r), (0.95 + rnd() * 0.4) / Math.sqrt(q), V(0, 0.4 + y * 8.6, 0))); } return [mergeGeometries(L), trunk(0.16, 0.1, 2)]; },
      ol: () => { const L = [], C = []; for (let k = 0; k < 6; k++) C.push(V((rnd() - .5) * 2.4, 2.2 + rnd() * 1.1, (rnd() - .5) * 2.4)); for (let i = 0; i < 130 * q; i++) { const c = C[i % 6], d = V(rnd() - .5, (rnd() - .4) * 0.8, rnd() - .5).normalize().multiplyScalar(0.55 + rnd() * 0.45); L.push(card(c.clone().add(d), (1.05 + rnd() * .5) / Math.sqrt(q), c.clone().add(V(0, -.6, 0)))); } return [mergeGeometries(L), trunk(0.24, 0.12, 2.3, 0.22)]; },
      oak: () => { const L = [], C = []; for (let k = 0; k < 11; k++) { const a = rnd() * 6.28, r = rnd() * 2.2; C.push(V(Math.cos(a) * r, 4 + rnd() * 3.4 - r * .4, Math.sin(a) * r)); } for (let i = 0; i < 300 * q; i++) { const c = C[i % 11], d = V(rnd() - .5, (rnd() - .4), rnd() - .5).normalize().multiplyScalar(0.9 + rnd() * 0.6); L.push(card(c.clone().add(d), (1.35 + rnd() * .7) / Math.sqrt(q), V(0, 4.6, 0).lerp(c, .5))); } return [mergeGeometries(L), trunk(0.34, 0.16, 5, 0.2)]; },
      far: () => { const L = [], C = []; for (let k = 0; k < 11; k++) { const a = rnd() * 6.28, r = rnd() * 2.2; C.push(V(Math.cos(a) * r, 4 + rnd() * 3.4 - r * .4, Math.sin(a) * r)); } for (let i = 0; i < 72; i++) { const c = C[i % 11], d = V(rnd() - .5, (rnd() - .4), rnd() - .5).normalize().multiplyScalar(0.9 + rnd() * 0.6); L.push(card(c.clone().add(d), 2.5 + rnd() * .9, V(0, 4.6, 0).lerp(c, .5))); } return [mergeGeometries(L), trunk(0.34, 0.16, 5, 0.2)]; },
      lem: () => { const L = []; for (let i = 0; i < 80; i++) { const d = V(rnd() - .5, rnd() - .5, rnd() - .5).normalize().multiplyScalar(0.42 + rnd() * .12); L.push(card(d.add(V(0, 1.65, 0)), 0.38, V(0, 1.5, 0))); } return [mergeGeometries(L), trunk(0.03, 0.022, 1.25).translate(0, 0.5, 0)]; } };
    const spots = { cyp: [], ol: [], oak: [], far: [], lem: this.pots.map(([x, z]) => [x, TERRACE, z, 1]) }; const free = (x, z, m = 3.4) => { if (Math.abs(x) < 11 && z > -8 && z < 26) return false; if (nearest(PATH, x, z)[0] < m) return false; for (const b of this.boxes) if (Math.hypot(x - b.x, z - b.z) < Math.max(b.w, b.d) * .6 + 1.4) return false; return this.meshH(x, z) > 1; }; const add = (k, x, z, s) => { if (!free(x, z)) return; spots[k].push([x, this.meshH(x, z) - 0.12, z, s]); if (Math.abs(x) < HALF && Math.abs(z) < HALF) this.col.push([x, z, k === 'cyp' ? 0.45 : 0.3]); };
    for (let i = 24; i < 170; i += 9) { const p = PATH[i], n = PATH[i + 1], a = Math.atan2(n.x - p.x, n.z - p.z), sd = i % 2 ? 1 : -1; add('cyp', p.x + Math.cos(a) * 4.2 * sd, p.z - Math.sin(a) * 4.2 * sd, 0.8 + rnd() * 0.5); }
    for (const [x, z] of [[-13, 14], [-13, 20], [-18, 24], [13, 14], [13, 20], [18, 24], [64, -104], [66, -135], [28, -150], [4, -140], [-58, -22], [-68, -36], [60, -22], [72, -36], [12, -10], [15, -14]]) add('cyp', x, z, 0.95 + rnd() * 0.5);
    for (let r = 0; r < 7; r++) for (let c = 0; c < 9; c++) { add('ol', 24 + c * 6.5 + rnd() * 2, -14 - r * 6.4 - c * 1.2 + rnd() * 2, 0.85 + rnd() * 0.5); if (c < 6) add('ol', -52 - c * 6.5 + rnd() * 2, 10 - r * 6.4 + rnd() * 2, 0.85 + rnd() * 0.45); }
    for (let i = 0; i < 520; i++) { const x = (rnd() - .5) * 310, z = (rnd() - .5) * 310; if (fbm(x * .02 + 40, z * .02, 3) > -0.02 && Math.hypot(x, z) > 38) add(Math.hypot(x, z + 40) > 95 ? 'far' : 'oak', x, z, 0.7 + rnd() * 0.75); }
    for (let i = 0; i < 420; i++) { const a = rnd() * 6.28, r = 165 + rnd() * 170, x = Math.cos(a) * r, z = Math.sin(a) * r - 20, h = rawHeight(x, z); if (h > 1.5 && h < 42) spots.far.push([x, h - 0.3, z, 0.9 + rnd() * 0.9]); }
    this.plant(kinds, spots);
  }
  // kinds: name -> () => [leaf geometry, trunk geometry]; spots: name -> [x, y, z, scale]
  plant(kinds, spots) {
    const wind = m => { m.onBeforeCompile = sh => { sh.fragmentShader = sh.fragmentShader.replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.directSpecular *= 0.1; reflectedLight.indirectSpecular *= 0.08;'); sh.uniforms.uTime = ATM.uTime; sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform float uTime;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvec3 ip = instanceMatrix[3].xyz; float ws = sin( uTime * 1.3 + ip.x * 0.7 + ip.z * 0.4 + position.y * 0.5 ) * 0.012 * position.y; transformed.x += ws + sin( uTime * 4.0 + position.x * 9.0 + position.y * 7.0 ) * 0.014; transformed.z += ws * 0.6;'); }; return m; };
    const O = new THREE.Object3D(), C = new THREE.Color();
    for (const k in kinds) {
      if (!spots[k].length) continue; const [leaf, tr] = kinds[k](), t = this.leafTex(k), lm = wind(new THREE.MeshStandardMaterial({ map: t, alphaTest: 0.42, side: THREE.DoubleSide, roughness: 0.85 })), bark = new THREE.MeshStandardMaterial({ color: 0x4a3a28, roughness: 1 });
      const cells = new Map(); for (const p of spots[k]) { const c = Math.floor(p[0] / 60) + ',' + Math.floor(p[2] / 60); cells.has(c) ? cells.get(c).push(p) : cells.set(c, [p]); }
      for (const L of cells.values()) {
        const A = new THREE.InstancedMesh(leaf, lm, L.length), B = new THREE.InstancedMesh(tr, bark, L.length); L.forEach(([x, y, z, s], i) => { O.position.set(x, y, z); O.rotation.set(0, rnd() * 6.28, 0); O.scale.set(s * (0.9 + rnd() * .2), s * (0.9 + rnd() * .25), s * (0.9 + rnd() * .2)); O.updateMatrix(); A.setMatrixAt(i, O.matrix); B.setMatrixAt(i, O.matrix); A.setColorAt(i, C.setHSL(0.15 + rnd() * .07, 0.25, (k === 'far' ? 0.42 : 0.66) + rnd() * .2)); });
        A.castShadow = B.castShadow = k !== 'far'; A.receiveShadow = true; this.scene.add(A, B);
      }
    }
  }
  // wheat = true plants the fields (channel b of the map) with tall ripe stalks; otherwise meadow grass everywhere else
  grass(wheat = false) {
    const n = wheat ? (this.hi ? 30000 : 13000) : this.hi ? 26000 : 11000, R = wheat ? (this.hi ? 15 : 10) : this.hi ? 15 : 11, n1 = this.N + 1, d = new Float32Array(n1 * n1 * 4); for (let i = 0; i < n1 * n1; i++) { d[i * 4] = this.H[i]; d[i * 4 + 1] = this.P[i]; if (this.field) d[i * 4 + 2] = this.field((i % n1) * this.S - HALF, (i / n1 | 0) * this.S - HALF); }
    const ht = new THREE.DataTexture(d, n1, n1, THREE.RGBAFormat, THREE.FloatType); ht.needsUpdate = true;
    const g = new THREE.InstancedBufferGeometry(), b = new THREE.PlaneGeometry(1, 1, 1, wheat ? 7 : 3); b.translate(0, .5, 0); g.index = b.index; g.setAttribute('position', b.attributes.position); g.setAttribute('normal', b.attributes.normal); g.setAttribute('uv', b.attributes.uv);
    const o = new Float32Array(n * 4); for (let i = 0; i < n; i++) { o[i * 4] = rnd() * R * 2; o[i * 4 + 1] = rnd() * R * 2; o[i * 4 + 2] = rnd(); o[i * 4 + 3] = rnd(); } g.setAttribute('aO', new THREE.InstancedBufferAttribute(o, 4)); g.instanceCount = n;
    this.gU ||= { uC: { value: new THREE.Vector3() }, uL: { value: new THREE.Vector3() } }; const U = { ...this.gU, uH: { value: ht }, uTime: ATM.uTime, uR: { value: R } }, m = new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: 0.8 });
    m.onBeforeCompile = sh => {
      Object.assign(sh.uniforms, U); sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>
        attribute vec4 aO; uniform vec3 uC, uL; uniform sampler2D uH; uniform float uTime, uR; varying vec3 vGc;
        vec4 hs( vec2 p ){ vec2 f = ( p + ${HALF.toFixed(1)} ) / ${this.S.toFixed(6)}, i = floor( f ), w = f - i; vec4 a = texelFetch( uH, ivec2( i ), 0 ), b = texelFetch( uH, ivec2( i ) + ivec2( 1, 0 ), 0 ), c = texelFetch( uH, ivec2( i ) + ivec2( 0, 1 ), 0 ), d = texelFetch( uH, ivec2( i ) + 1, 0 ); return w.x + w.y < 1.0 ? a + ( b - a ) * w.x + ( c - a ) * w.y : d + ( c - d ) * ( 1.0 - w.x ) + ( b - d ) * ( 1.0 - w.y ); }`)
        .replace('#include <beginnormal_vertex>', 'vec3 objectNormal = normalize( vec3( ( aO.z - 0.5 ) * 0.7, 1.0, ( aO.w - 0.5 ) * 0.7 ) );')
        .replace('#include <begin_vertex>', `
        vec2 w = uC.xz + mod( aO.xy - uC.xz, 2.0 * uR ) - uR; vec4 h = hs( w ); float dc = length( w - uC.xz ) / uR;
        float ok = smoothstep( 1.5, 2.9, h.y + aO.z ) * smoothstep( 0.7, 1.4, h.x ) * ( 1.0 - smoothstep( 0.7, 1.0, dc ) );
        ${this.holes || 'if ( abs( w.x ) < 9.6 && w.y > -6.7 && w.y < 26.0 ) ok = 0.0;'} ok *= ${wheat ? 'smoothstep( 0.45, 0.6, h.z )' : '1.0 - smoothstep( 0.35, 0.5, h.z )'};
        float patchy = 0.55 + 0.45 * sin( w.x * 0.33 + sin( w.y * 0.27 ) * 2.0 ) * sin( w.y * 0.41 );
        float H = ${wheat ? '( 0.86 + 0.24 * aO.z + 0.08 * patchy )' : '( 0.10 + 0.26 * aO.z * aO.z + 0.12 * patchy )'} * ok, an = aO.w * 6.283, y = position.y; float W = ${wheat ? '( 0.0065 + 0.0165 * smoothstep( 0.70, 0.80, y ) * ( 1.0 - smoothstep( 0.90, 1.0, y ) ) )' : '0.011 * ( 1.0 - y * y * 0.92 )'} * step( 0.02, ok ) * ( 1.0 + dc );
        vec2 lean = vec2( cos( an * 3.0 ), sin( an * 3.0 ) ) * ${wheat ? '0.16' : '0.35'} + vec2( 0.16, 0.08 ) * ( 1.0 + sin( uTime * 1.8 + w.x * 0.6 + w.y * 0.4 ) );
        vec2 aw = w - uL.xz; float pl = 1.0 - smoothstep( 0.30, 0.62, length( aw ) ); lean += normalize( aw + 1e-3 ) * pl * 1.5; H *= 1.0 - pl * 0.55;
        vec3 transformed = vec3( w.x + cos( an ) * position.x * W + lean.x * y * y * H, h.x + y * H, w.y + sin( an ) * position.x * W + lean.y * y * y * H );
        vGc = mix( vec3( 0.050, 0.060, 0.016 ), mix( vec3( 0.21, 0.215, 0.055 ), vec3( 0.36, 0.29, 0.10 ), smoothstep( 0.55, 1.0, aO.z * 0.6 + patchy * 0.5 ) ), y );${wheat ? 'vGc = mix( vec3( 0.16, 0.105, 0.022 ), mix( vec3( 0.52, 0.31, 0.05 ), vec3( 0.68, 0.45, 0.10 ), aO.z ), smoothstep( 0.1, 0.9, y ) );' : ''}`);
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vGc;').replace('#include <map_fragment>', 'diffuseColor.rgb = vGc;').replace('#include <normal_fragment_begin>', 'vec3 normal = normalize( vNormal ); vec3 nonPerturbedNormal = normal;');
    };
    m.customProgramCacheKey = () => (wheat ? 'wheat' : 'grass'); // same source text, different shader
    const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.receiveShadow = true; this.scene.add(mesh); (this.gms ||= []).push([mesh, n]);
  }
  // three steps of thrift for slow devices; Lisa herself is never simplified
  economy(k) { for (const [m, n] of this.gms || []) m.geometry.instanceCount = Math.min(n, [0, 6500, 3500, 1800][k]); if (k === 2) { this.sun.shadow.mapSize.set(1024, 1024); this.sun.shadow.map?.dispose(); this.sun.shadow.map = null; } if (k === 3) this.scene.traverse(o => { if (o.isInstancedMesh) o.castShadow = false; }); }
  rocks() {
    const g = new THREE.IcosahedronGeometry(1, 4), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const v = this.V.fromBufferAttribute(p, i), k = 0.72 + 0.32 * noise(v.x * 1.6 + 3, v.y * 1.6 + v.z * 1.3) + 0.12 * noise(v.x * 5, v.z * 5 + v.y * 4); p.setXYZ(i, v.x * k * 1.2, v.y * k * 0.75, v.z * k); } g.computeVertexNormals();
    const uv = g.attributes.uv; for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) * .5 + p.getY(i) * .4, p.getZ(i) * .5 + p.getY(i) * .5); const m = new THREE.InstancedMesh(g, new THREE.MeshStandardMaterial({ ...tex('rock'), color: 0xcdb890, roughness: 0.95 }), 150), O = new THREE.Object3D(); let k = 0;
    while (k < 150) { const r = RIVER[60 + rnd() * 260 | 0], x = k < 95 ? r.x + (rnd() - .5) * 28 : (rnd() - .5) * 240, z = k < 95 ? r.z + (rnd() - .5) * 28 : (rnd() - .5) * 240; if (nearest(PATH, x, z)[0] < 3 || Math.abs(x - 30) < 5 || (Math.abs(x) < 12 && z > -9)) continue; const s = 0.25 + rnd() ** 3 * 1.7; O.position.set(x, this.meshH(x, z) + s * 0.05, z); O.rotation.set(rnd() * .5, rnd() * 6.28, rnd() * .5); O.scale.setScalar(s); O.updateMatrix(); m.setMatrixAt(k++, O.matrix); if (s > .5) this.col.push([x, z, s * .85]); }
    m.castShadow = m.receiveShadow = true; m.frustumCulled = false; this.scene.add(m);
  }
  birds() {
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([0, 0, .25, -.9, 0, -.05, 0, 0, -.18, 0, 0, .25, 0, 0, -.18, .9, 0, -.05]), 3)); g.computeVertexNormals(); const m = new THREE.MeshBasicMaterial({ color: 0x1a1712, side: THREE.DoubleSide });
    m.onBeforeCompile = sh => { sh.uniforms.uTime = ATM.uTime; sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform float uTime;').replace('#include <begin_vertex>', '#include <begin_vertex>\ntransformed.y += abs( position.x ) * sin( uTime * 7.0 + instanceMatrix[3].x ) * 0.55;'); }; this.bd = new THREE.InstancedMesh(g, m, 14); this.bd.frustumCulled = false; this.scene.add(this.bd); this.bO = new THREE.Object3D();
  }
  update(dt, cam, who, dist) {
    this.t += dt; ATM.uTime.value = this.t; this.sky.position.copy(cam.position); if (this.gU) { this.gU.uC.value.copy(who); this.gU.uL.value.copy(who); }
    const h = clamp(dist * 1.2 + 0.7, 1.35, 24), c = this.sun.shadow.camera; if (Math.abs((this.sh || 0) - h) > this.sh * 0.12 || !this.sh) { this.sh = h; c.left = c.bottom = -h; c.right = c.top = h; c.near = 1; c.far = 130; c.updateProjectionMatrix(); this.sun.shadow.normalBias = 0.004 + h * 0.0016; }
    const tx = this.sh * 2 / this.sun.shadow.mapSize.x, T = this.sun.target.position.copy(who); T.y += 0.9; T.x = Math.round(T.x / tx / 4) * tx * 4; T.z = Math.round(T.z / tx / 4) * tx * 4; this.sun.position.copy(T).addScaledVector(this.sunDir, 60);
    if (this.bd) for (let i = 0; i < 14; i++) { const a = this.t * 0.055 + i * 0.13 + (i % 3) * 0.05, r = 60 + (i % 5) * 5; this.bO.position.set(Math.cos(a) * r, 42 + Math.sin(this.t * .3 + i) * 2 + i % 4, -70 + Math.sin(a) * r * .7); this.bO.rotation.set(0, -a, 0); this.bO.scale.setScalar(.6); this.bO.updateMatrix(); this.bd.setMatrixAt(i, this.bO.matrix); } if (this.bd) this.bd.instanceMatrix.needsUpdate = true;
  }
}
