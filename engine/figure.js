// A figure: loads a GLB, gives it living skin, eyes, hair and cloth, and animates it. Shared by every portrait.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const clamp = THREE.MathUtils.clamp, lerp = THREE.MathUtils.lerp, smooth = THREE.MathUtils.smoothstep;
const damp = THREE.MathUtils.damp;

// ---- materials --------------------------------------------------------------
function skinify(m, wrap = [0.30, 0.13, 0.08]) {
  const s = new THREE.MeshPhysicalMaterial();
  THREE.MeshStandardMaterial.prototype.copy.call(s, m);
  s.sheen = 0.25; s.sheenRoughness = 0.5; s.sheenColor = new THREE.Color(0.9, 0.55, 0.42);
  s.specularIntensity = 0.75;
  s.onBeforeCompile = sh => {
    // light bleeds past the terminator, red furthest: a cheap stand-in for subsurface scattering
    sh.fragmentShader = sh.fragmentShader.replace('#include <lights_physical_pars_fragment>',
      THREE.ShaderChunk.lights_physical_pars_fragment.replace(
        'vec3 irradiance = dotNL * directLight.color;',
        `float dRaw = dot( geometryNormal, directLight.direction );
         vec3 wr = vec3(${wrap.join(',')});
         vec3 soft = clamp( ( dRaw + wr ) / ( 1.0 + wr ), 0.0, 1.0 ); soft *= soft * ( 3.0 - 2.0 * soft ) * 0.35 + 0.65;
         vec3 irradiance = dotNL * directLight.color;
         vec3 irrSoft = soft * directLight.color;`)
        .replace('reflectedLight.directDiffuse += irradiance * BRDF_Lambert', 'reflectedLight.directDiffuse += irrSoft * BRDF_Lambert'));
  };
  return s;
}
// hands carry no texture: fine skin relief is computed from the resting position
function handify(m) {
  const prev = m.onBeforeCompile;
  m.onBeforeCompile = sh => {
    prev(sh);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vRest;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvRest = position;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
      varying vec3 vRest;
      float hh( vec3 p ){ p = fract( p * 0.3183099 + 0.1 ); p *= 17.0; return fract( p.x * p.y * p.z * ( p.x + p.y + p.z ) ); }
      float hn( vec3 x ){ vec3 i = floor( x ), f = fract( x ); f = f * f * ( 3.0 - 2.0 * f ); return mix( mix( mix( hh( i ), hh( i + vec3( 1, 0, 0 ) ), f.x ), mix( hh( i + vec3( 0, 1, 0 ) ), hh( i + vec3( 1, 1, 0 ) ), f.x ), f.y ), mix( mix( hh( i + vec3( 0, 0, 1 ) ), hh( i + vec3( 1, 0, 1 ) ), f.x ), mix( hh( i + vec3( 0, 1, 1 ) ), hh( i + vec3( 1, 1, 1 ) ), f.x ), f.y ), f.z ); }`)
      .replace('#include <color_fragment>', `#include <color_fragment>
        diffuseColor.rgb *= 0.93 + 0.14 * hn( vRest * 160.0 ); diffuseColor.r *= 0.97 + 0.07 * hn( vRest * 420.0 );`)
      .replace('#include <normal_fragment_maps>', `
        float rl = ( abs( hn( vRest * 1100.0 ) - 0.5 ) + 0.6 * abs( hn( vRest * vec3( 620.0, 1500.0, 620.0 ) ) - 0.5 ) ) * 0.00020 / ( 1.0 + dot( vViewPosition, vViewPosition ) * 1.5 );
        vec3 sX = dFdx( - vViewPosition ), sY = dFdy( - vViewPosition ), r1 = cross( sY, normal ), r2 = cross( normal, sX ); float det = dot( sX, r1 ) * faceDirection;
        normal = normalize( abs( det ) * normal - sign( det ) * ( dFdx( rl ) * r1 + dFdy( rl ) * r2 ) );`);
  };
  m.roughness = 0.5; m.customProgramCacheKey = () => 'hands'; return m;
}
function clothify(m, sheen, col) {
  const s = new THREE.MeshPhysicalMaterial();
  THREE.MeshStandardMaterial.prototype.copy.call(s, m);
  s.sheen = sheen; s.sheenRoughness = 0.45; s.sheenColor = new THREE.Color(...col);
  return s;
}
function hairify(m, u) {
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', `#include <common>
        #ifndef USE_TANGENT
        attribute vec4 tangent;
        #endif
        varying vec3 vHT; uniform vec3 uSway; uniform float uTime;`)
      .replace('#include <skinning_vertex>', `#include <skinning_vertex>
        float loose = 1.0 - skinWeight.x; loose *= loose;
        transformed += uSway * loose;
        transformed.x += loose * 0.004 * sin( uTime * 1.7 + position.y * 9.0 + position.x * 20.0 );`)
      .replace('#include <skinnormal_vertex>', `#include <skinnormal_vertex>
        vec4 hT = vec4( tangent.xyz, 0.0 );
        hT = boneMatX * hT * skinWeight.x + boneMatY * hT * skinWeight.y + boneMatZ * hT * skinWeight.z + boneMatW * hT * skinWeight.w;
        vHT = normalize( normalMatrix * hT.xyz );`);
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vHT;')
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
        #if NUM_DIR_LIGHTS > 0
        {
          vec3 L = directionalLights[0].direction, E = normalize( vViewPosition ), T = normalize( vHT );
          float jit = ( vColor.r - 0.35 ) * 0.25;
          vec3 H = normalize( L + E );
          float a = dot( normalize( T + normal * ( 0.08 + jit ) ), H ), b = dot( normalize( T - normal * ( 0.12 - jit ) ), H );
          float s1 = pow( max( 0.0, 1.0 - a * a ), 90.0 ), s2 = pow( max( 0.0, 1.0 - b * b ), 22.0 );
          float dl = dot( diffuseColor.rgb, vec3( 1.0 ) ), sl = dot( directionalLights[0].color, vec3( 1.0 ) );
          float lit = clamp( dot( reflectedLight.directDiffuse, vec3( 1.0 ) ) * 9.4 / max( 1e-4, dl * sl ), 0.0, 1.0 );
          reflectedLight.directSpecular = directionalLights[0].color * lit * ( s1 * vec3( 0.030, 0.022, 0.016 ) + s2 * diffuseColor.rgb * 1.1 );
          reflectedLight.indirectSpecular *= vec3( 0.10, 0.07, 0.05 );
        }
        #endif`);
  };
}

// ---- hair: every strand in the file becomes a smooth curve with finer siblings, plus short soft hairs at the brow
function growHair(mesh, hi) {
  const g = mesh.geometry, P = g.attributes.position, N = g.attributes.normal, C = g.attributes.color, SI = g.attributes.skinIndex, SW = g.attributes.skinWeight;
  const R = mesh.userData.pts || 27, short = R < 20; // points per strand, as written by the build; short hair keeps its own length
  const S = P.count / (R * 2) | 0, M = short ? (hi ? 12 : 9) : Math.max(hi ? 40 : 30, R > 50 ? Math.round(R * (hi ? 1.25 : 0.8)) : 0), snug = mesh.userData.snug ?? 1, kids = hi ? 2 : 1.35; let sd = 5; const rn = () => ((sd = (sd * 16807) % 2147483647) / 2147483647), ga = () => (rn() + rn() + rn() - 1.5) * 1.15;
  const jobs = []; for (let s = 0; s < S; s++) { const b = s * R * 2, y = P.getY(b), z = P.getZ(b); jobs.push([s, 0]); if (rn() < kids - 1 + 0.001) jobs.push([s, 1]); if (!short && z > 0.075 && y > 1.45 && rn() < (hi ? 0.95 : 0.6)) jobs.push([s, 2]); }
  const n = jobs.length * M * 2, pos = new Float32Array(n * 3), nor = new Int16Array(n * 3), tan = new Int16Array(n * 4), col = new Uint8Array(n * 4), si = new Uint8Array(n * 4), sw = new Uint8Array(n * 4), idx = new Uint32Array(jobs.length * (M - 1) * 6);
  const c = Array.from({ length: R }, () => V()), w = new Float32Array(R), nn = Array.from({ length: R }, () => V()), a = V(), b = V(), p = V(), t = V(), q = V(), bn = V(), prev = V(); let v = 0, ii = 0;
  const cr = (o, f) => { const i = Math.min(R - 2, Math.floor(f)), u = f - i, A = c[Math.max(0, i - 1)], B = c[i], D = c[i + 1], E = c[Math.min(R - 1, i + 2)], u2 = u * u, u3 = u2 * u; const w0 = (-u3 + 2 * u2 - u) / 2, w1 = (3 * u3 - 5 * u2 + 2) / 2, w2 = (-3 * u3 + 4 * u2 + u) / 2, w3 = (u3 - u2) / 2; return o.set(0, 0, 0).addScaledVector(A, w0).addScaledVector(B, w1).addScaledVector(D, w2).addScaledVector(E, w3); };
  for (const [s, kind] of jobs) {
    const o = s * R * 2; for (let i = 0; i < R; i++) { a.fromBufferAttribute(P, o + i * 2); b.fromBufferAttribute(P, o + i * 2 + 1); c[i].copy(a).add(b).multiplyScalar(0.5); w[i] = a.distanceTo(b) * 0.5; nn[i].fromBufferAttribute(N, o + i * 2).normalize(); }
    const len = kind === 2 ? 0.05 + rn() * 0.14 : 1, off = kind ? ga() * 0.0042 * snug : 0, lift = kind === 1 ? Math.abs(ga()) * 0.0022 : 0, back = kind === 2 ? 0.0015 + rn() * 0.0065 : 0, thin = kind === 2 ? 0.32 : hi ? 0.60 : 0.80, shade = kind ? 0.75 + rn() * 0.6 : 1, wa = kind ? rn() * 0.0022 : 0.0006, wf = 5 + rn() * 8, wp = rn() * 6.28;
    for (let k = 0; k < M; k++) {
      const u = k / (M - 1), f = u * len * (R - 1), i = Math.min(R - 2, Math.floor(f)), e = f - i; cr(p, f); cr(q, Math.min(R - 1, f + 0.05)); cr(t, Math.max(0, f - 0.05)); t.subVectors(q, t).normalize(); const nm = a.copy(nn[i]).lerp(nn[i + 1], e).addScaledVector(t, 0).normalize(); bn.crossVectors(t, nm).normalize();
      p.addScaledVector(bn, off * (0.45 + 0.55 * u) + Math.sin(u * wf + wp) * wa * u).addScaledVector(nm, lift * Math.min(1, u * 4) + (kind === 2 ? 0.0006 : 0)); if (back) p.addScaledVector(t, -back * (1 - u));
      const W = (w[i] * (1 - e) + w[i + 1] * e) * thin * Math.min(1, 0.25 + u * 8) * (kind === 2 ? 1 - u * 0.9 : 1), fr = o + Math.round(f) * 2;
      for (const sg of [-1, 1]) { pos[v * 3] = p.x + bn.x * W * sg; pos[v * 3 + 1] = p.y + bn.y * W * sg; pos[v * 3 + 2] = p.z + bn.z * W * sg;
        // rounded normals across the ribbon make each strand read as a cylinder
        q.copy(nm).addScaledVector(bn, sg * 0.55).normalize(); nor[v * 3] = q.x * 32767; nor[v * 3 + 1] = q.y * 32767; nor[v * 3 + 2] = q.z * 32767; tan[v * 4] = t.x * 32767; tan[v * 4 + 1] = t.y * 32767; tan[v * 4 + 2] = t.z * 32767; tan[v * 4 + 3] = 32767;
        for (let h = 0; h < 3; h++) col[v * 4 + h] = Math.min(255, C.getComponent(fr, h) * 255 * shade); col[v * 4 + 3] = 255; for (let h = 0; h < 4; h++) { si[v * 4 + h] = SI.getComponent(fr, h); sw[v * 4 + h] = Math.round(SW.getComponent(fr, h) * 255); } v++; }
      if (k < M - 1) { const x = v - 2; idx[ii++] = x; idx[ii++] = x + 2; idx[ii++] = x + 1; idx[ii++] = x + 1; idx[ii++] = x + 2; idx[ii++] = x + 3; }
    }
  }
  const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.BufferAttribute(pos, 3)); G.setAttribute('normal', new THREE.BufferAttribute(nor, 3, true)); G.setAttribute('tangent', new THREE.BufferAttribute(tan, 4, true)); G.setAttribute('color', new THREE.BufferAttribute(col, 4, true)); G.setAttribute('skinIndex', new THREE.BufferAttribute(si, 4)); G.setAttribute('skinWeight', new THREE.BufferAttribute(sw, 4, true)); G.setIndex(new THREE.BufferAttribute(idx, 1));
  const m = new THREE.SkinnedMesh(G, mesh.material); m.name = 'fig_hair_fine'; m.bind(mesh.skeleton, mesh.bindMatrix); m.frustumCulled = false; m.receiveShadow = true; mesh.parent.add(m);
  // the coarse strands stay only to cast the shadow
  mesh.material = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false, side: snug < 1 ? THREE.DoubleSide : THREE.FrontSide }); mesh.castShadow = true; g.setDrawRange(0, Math.floor(S * (snug < 1 ? 1 : 0.5)) * (R - 1) * 6); return m;
}

// ---- skirt: position based cloth, resampled into a dense pleated surface ----
class Skirt {
  constructor(src, root, material, dense) {
    const { nu, nv } = src.userData; this.nu = nu; this.nv = nv; this.root = root;
    const p = src.geometry.attributes.position, n = nu * (nv + 1);
    this.rest = new Float32Array(n * 3);
    for (let j = 0; j <= nv; j++) for (let i = 0; i < nu; i++) {
      const s = j * (nu + 1) + i, d = (j * nu + i) * 3;
      this.rest[d] = p.getX(s) - root.x; this.rest[d + 1] = p.getY(s) - root.y; this.rest[d + 2] = p.getZ(s) - root.z;
    }
    this.x = new Float32Array(n * 3); this.o = new Float32Array(n * 3); this.g = new Float32Array(n * 3); this.n = n;
    this.lv = new Float32Array(n); this.lh = new Float32Array(n);
    const R = this.rest, D = (a, b) => Math.hypot(R[a * 3] - R[b * 3], R[a * 3 + 1] - R[b * 3 + 1], R[a * 3 + 2] - R[b * 3 + 2]);
    for (let j = 0; j <= nv; j++) for (let i = 0; i < nu; i++) {
      const a = j * nu + i; this.lh[a] = D(a, j * nu + (i + 1) % nu); if (j < nv) this.lv[a] = D(a, a + nu);
    }
    // dense render surface
    const RU = this.RU = dense ? 320 : 240, RV = this.RV = dense ? 64 : 48, g = new THREE.BufferGeometry(), c = (RU + 1) * (RV + 1);
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(c * 3), 3).setUsage(THREE.DynamicDrawUsage));
    g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(c * 3), 3).setUsage(THREE.DynamicDrawUsage));
    const uv = new Float32Array(c * 2), idx = [];
    this.pl = new Float32Array(RU + 1);
    for (let i = 0; i <= RU; i++) { const u = i / RU * Math.PI * 2; this.pl[i] = Math.sin(u * 22 + 1.3 * Math.sin(u * 3)) * 0.62 + Math.sin(u * 13 + 2 * Math.sin(u * 2)) * 0.5; }
    for (let j = 0; j <= RV; j++) for (let i = 0; i <= RU; i++) {
      const k = j * (RU + 1) + i; uv[k * 2] = i / RU * 3; uv[k * 2 + 1] = j / RV * 1.6;
      if (j < RV && i < RU) idx.push(k, k + RU + 1, k + RU + 2, k, k + RU + 2, k + 1);
    }
    g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setIndex(idx);
    this.mesh = new THREE.Mesh(g, material); this.mesh.castShadow = this.mesh.receiveShadow = true; this.mesh.frustumCulled = false;
    this.first = true; this.acc = 0; this.t = 0;
  }
  goals(mat, spineMat) {
    const e = mat.elements, R = this.rest, g = this.g;
    for (let i = 0; i < this.n; i++) {
      const a = R[i * 3], b = R[i * 3 + 1], c = R[i * 3 + 2];
      g[i * 3] = e[0] * a + e[4] * b + e[8] * c + e[12]; g[i * 3 + 1] = e[1] * a + e[5] * b + e[9] * c + e[13]; g[i * 3 + 2] = e[2] * a + e[6] * b + e[10] * c + e[14];
    }
  }
  reset() { this.first = true; }
  // caps: [ax,ay,az,bx,by,bz,ra,rb]
  update(dt, mat, caps, ground, wind) {
    this.goals(mat); const { x, o, g, n, nu, nv } = this;
    if (this.first) { x.set(g); o.set(g); this.first = false; }
    this.acc = Math.min(this.acc + dt, 0.05); const h = 1 / 60;
    while (this.acc >= h) { this.acc -= h; this.t += h; this.step(h, caps, ground, wind); }
    this.render();
  }
  step(h, caps, ground, wind) {
    const { x, o, g, n, nu, nv, lh, lv } = this, gy = -9.8 * h * h;
    for (let i = nu * 2; i < n; i++) {
      const j = (i / nu | 0) / nv, k = i * 3, f = 0.965;
      const wx = wind.x * (0.6 + 0.4 * Math.sin(this.t * 1.9 + x[k] * 3)) * h * h * j, wz = wind.z * (0.6 + 0.4 * Math.sin(this.t * 1.6 + x[k + 2] * 3)) * h * h * j;
      const vx = (x[k] - o[k]) * f + wx, vy = (x[k + 1] - o[k + 1]) * f + gy, vz = (x[k + 2] - o[k + 2]) * f + wz;
      o[k] = x[k]; o[k + 1] = x[k + 1]; o[k + 2] = x[k + 2];
      const s = lerp(0.30, 0.035, Math.min(1, j * 1.7)); // petticoat stiffness eases toward the hem
      x[k] += vx; x[k + 1] += vy; x[k + 2] += vz;
      x[k] += (g[k] - x[k]) * s; x[k + 1] += (g[k + 1] - x[k + 1]) * s * 1.4; x[k + 2] += (g[k + 2] - x[k + 2]) * s;
    }
    for (let k = 0; k < nu * 6; k++) { x[k] = g[k]; o[k] = g[k]; }
    for (let it = 0; it < 4; it++) {
      for (let j = 1; j < nv; j++) for (let i = 0; i < nu; i++) { // vertical
        const a = (j * nu + i) * 3, b = a + nu * 3; let dx = x[b] - x[a], dy = x[b + 1] - x[a + 1], dz = x[b + 2] - x[a + 2];
        const l = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1e-6, d = (l - lv[j * nu + i]) / l, wa = j < 2 ? 0 : 0.5, wb = 1 - wa;
        x[a] += dx * d * wa; x[a + 1] += dy * d * wa; x[a + 2] += dz * d * wa; x[b] -= dx * d * wb; x[b + 1] -= dy * d * wb; x[b + 2] -= dz * d * wb;
      }
      for (let j = 2; j <= nv; j++) for (let i = 0; i < nu; i++) { // around: resists stretch, folds easily
        const q = j * nu + i, a = q * 3, b = (j * nu + (i + 1) % nu) * 3; let dx = x[b] - x[a], dy = x[b + 1] - x[a + 1], dz = x[b + 2] - x[a + 2];
        const l = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1e-6; let d = (l - lh[q]) / l; d *= d > 0 ? 0.45 : 0.12;
        x[a] += dx * d; x[a + 1] += dy * d; x[a + 2] += dz * d; x[b] -= dx * d; x[b + 1] -= dy * d; x[b + 2] -= dz * d;
      }
      for (let i = nu * 2; i < n; i++) {
        const k = i * 3;
        for (const c of caps) {
          const abx = c[3] - c[0], aby = c[4] - c[1], abz = c[5] - c[2], px = x[k] - c[0], py = x[k + 1] - c[1], pz = x[k + 2] - c[2];
          const t = clamp((px * abx + py * aby + pz * abz) / (abx * abx + aby * aby + abz * abz), 0, 1), r = lerp(c[6], c[7], t);
          const dx = px - abx * t, dy = py - aby * t, dz = pz - abz * t, l2 = dx * dx + dy * dy + dz * dz;
          if (l2 < r * r) { const l = Math.sqrt(l2) || 1e-6, d = (r - l) / l; x[k] += dx * d; x[k + 1] += dy * d; x[k + 2] += dz * d; }
        }
        const gh = ground(x[k], x[k + 2]) + 0.012; if (x[k + 1] < gh) { x[k + 1] = gh; o[k] = lerp(o[k], x[k], 0.5); o[k + 2] = lerp(o[k + 2], x[k + 2], 0.5); }
      }
    }
  }
  render() {
    const { x, nu, nv, RU, RV } = this, P = this.mesh.geometry.attributes.position.array, N = this.mesh.geometry.attributes.normal.array;
    const row = this.row || (this.row = new Float32Array((nv + 1) * (RU + 1) * 3));
    for (let i = 0; i <= RU; i++) {
      const f = i / RU * nu, i1 = Math.floor(f), t = f - i1, a = (i1 - 1 + nu) % nu, b = i1 % nu, c = (i1 + 1) % nu, d = (i1 + 2) % nu, t2 = t * t, t3 = t2 * t;
      const w0 = (-t3 + 2 * t2 - t) / 2, w1 = (3 * t3 - 5 * t2 + 2) / 2, w2 = (-3 * t3 + 4 * t2 + t) / 2, w3 = (t3 - t2) / 2;
      for (let j = 0; j <= nv; j++) { const o = (j * (RU + 1) + i) * 3, r = j * nu; for (let q = 0; q < 3; q++) row[o + q] = x[(r + a) * 3 + q] * w0 + x[(r + b) * 3 + q] * w1 + x[(r + c) * 3 + q] * w2 + x[(r + d) * 3 + q] * w3; }
    }
    const W = (RU + 1) * 3;
    for (let j = 0; j <= RV; j++) {
      const f = j / RV * nv, j1 = Math.min(nv - 1, Math.floor(f)), t = f - j1, r0 = Math.max(0, j1 - 1) * W, r1 = j1 * W, r2 = (j1 + 1) * W, r3 = Math.min(nv, j1 + 2) * W, t2 = t * t, t3 = t2 * t;
      const w0 = (-t3 + 2 * t2 - t) / 2, w1 = (3 * t3 - 5 * t2 + 2) / 2, w2 = (-3 * t3 + 4 * t2 + t) / 2, w3 = (t3 - t2) / 2, o = j * W;
      for (let i = 0; i < W; i++) P[o + i] = row[r0 + i] * w0 + row[r1 + i] * w1 + row[r2 + i] * w2 + row[r3 + i] * w3;
    }
    const norm = () => {
      for (let j = 0; j <= RV; j++) for (let i = 0; i <= RU; i++) {
        const k = (j * (RU + 1) + i) * 3, l = (j * (RU + 1) + (i + RU - 1) % RU) * 3, r = (j * (RU + 1) + (i + 1) % RU) * 3, u = Math.max(0, j - 1) * W + i * 3, d = Math.min(RV, j + 1) * W + i * 3;
        const ax = P[r] - P[l], ay = P[r + 1] - P[l + 1], az = P[r + 2] - P[l + 2], bx = P[d] - P[u], by = P[d + 1] - P[u + 1], bz = P[d + 2] - P[u + 2];
        const nx = by * az - bz * ay, ny = bz * ax - bx * az, nz = bx * ay - by * ax, s = 1 / (Math.sqrt(nx * nx + ny * ny + nz * nz) || 1);
        N[k] = nx * s; N[k + 1] = ny * s; N[k + 2] = nz * s;
      }
    };
    norm();
    for (let j = 0; j <= RV; j++) { const a = 0.006 + 0.026 * Math.pow(j / RV, 0.8); for (let i = 0; i <= RU; i++) { const k = (j * (RU + 1) + i) * 3, d = this.pl[i % RU] * a; P[k] += N[k] * d; P[k + 1] += N[k + 1] * d * 0.2; P[k + 2] += N[k + 2] * d; } }
    norm();
    this.mesh.geometry.attributes.position.needsUpdate = this.mesh.geometry.attributes.normal.needsUpdate = true;
  }
}

// ---- the figure -------------------------------------------------------------
export class Figure {
  static async load(url, opt = {}) {
    const loader = new GLTFLoader();
    const gltf = opt.buffer ? await loader.parseAsync(opt.buffer, '') : await loader.loadAsync(url, opt.onProgress);
    return new Figure(gltf, opt);
  }
  constructor(gltf, { scene, ground = () => 0, dense = true, style = {} } = {}) { this.style = style;
    this.group = new THREE.Group(); this.model = gltf.scene; this.group.add(this.model); scene.add(this.group);
    this.ground = ground; this.uni = { uSway: { value: V() }, uTime: { value: 0 } };
    this.b = {}; this.rest = {}; this.morphs = {}; let skirtSrc;
    this.model.updateMatrixWorld(true);
    this.model.traverse(o => {
      if (o.isBone || o.name.startsWith('eye_')) { this.b[o.name] = o; this.rest[o.name] = o.getWorldPosition(V()); o.userData.p0 = o.position.clone(); }
      if (!o.isMesh) return;
      o.castShadow = o.receiveShadow = true; o.frustumCulled = false;
      const n = o.material.name;
      if (n === 'skin') { o.material = skinify(o.material); }
      else if (n === 'hands') { const nm = this.skinN; o.material = handify(skinify(o.material)); }
      else if (n === 'eye') { const m = new THREE.MeshPhysicalMaterial({ map: o.material.map, roughness: 0.35, clearcoat: 1, clearcoatRoughness: 0.02 }); m.name = 'eye'; o.material = m; o.castShadow = false; }
      else if (n === 'hair') { hairify(o.material, o.userData.pts < 20 ? { uSway: { value: V() }, uTime: this.uni.uTime } : this.uni); }
      else if (n === 'coat') o.material = clothify(o.material, 0.35, [0.42, 0.52, 0.52]);
      else if (n === 'jacket') o.material = clothify(o.material, 0.5, [0.75, 0.48, 0.16]);
      else if (n === 'linen') o.material = clothify(o.material, 0.3, [1, 0.97, 0.9]);
      else if (n === 'turban') o.material = clothify(o.material, 0.55, [0.35, 0.5, 0.95]);
      else if (n === 'tail') { o.material = clothify(o.material, 0.45, [0.9, 0.8, 0.5]); if (o.name === 'fig_tail') swayify(o.material, this.uni); }
      else if (n === 'pearl') { o.material = new THREE.MeshPhysicalMaterial({ color: 0xe9e4da, metalness: 0.25, roughness: 0.2, clearcoat: 1, clearcoatRoughness: 0.06, iridescence: 0.55, iridescenceIOR: 1.6, iridescenceThicknessRange: [180, 420] }); o.material.name = 'pearl'; }
      else if (n === 'satin') o.material = clothify(o.material, 0.6, [0.9, 0.55, 0.2]);
      else if (n === 'gown') o.material = clothify(o.material, 0.35, [0.22, 0.24, 0.14]);
      else if (n === 'bodice') o.material = clothify(o.material, 0.35, [0.22, 0.24, 0.14]);
      else if (n === 'shawl') o.material = clothify(o.material, 0.6, [0.5, 0.42, 0.22]);
      else if (n === 'veil') { o.castShadow = false; o.renderOrder = 5; o.material.depthWrite = false; veilify(o.material); }
      if (n === 'fur') { o.receiveShadow = false; o.material = clothify(o.material, 0.4, [0.5, 0.46, 0.38]); o.material.side = THREE.DoubleSide; o.material.emissive.setRGB(0.025, 0.020, 0.014); }   // short hairs would shadow themselves grey
      if (o.name === 'fig_lashes') o.castShadow = false;
      if (o.name === 'fig_skirt') skirtSrc = o;
      if (o.morphTargetDictionary) for (const k in o.morphTargetDictionary) (this.morphs[k] ||= []).push([o, o.morphTargetDictionary[k]]);
    });
    if (this.model.getObjectByName('fig_hair')) growHair(this.model.getObjectByName('fig_hair'), dense); this.drops = ['pearl_L', 'pearl_R'].map(n => this.model.getObjectByName(n)).filter(Boolean); this.dA = { x: 0, z: 0 }; this.dV = { x: 0, z: 0 };
    if (skirtSrc) { skirtSrc.visible = false; this.skirt = new Skirt(skirtSrc, this.rest.root, skirtSrc.material, dense); scene.add(this.skirt.mesh); }
    const B = this.rest, L = (a, b) => B[a].distanceTo(B[b]);
    this.len = { ua: L('upperarm01_L', 'lowerarm01_L'), la: L('lowerarm01_L', 'wrist_L'), ul: L('upperleg01_L', 'lowerleg01_L'), ll: L('lowerleg01_L', 'foot_L') };
    this.ankle = B.foot_L.y; this.reach = (this.len.ua + this.len.la) * 0.965; this.phase = 0; this.speed = 0; this.yaw = 0; this.pos = V(); this.vel = V(); this.idle = 1; this.t = 0; this.smile0 = (this.style.smile ?? 0.06); this.smile = this.smileT = this.smile0;
    this.blinkT = 1.5; this.bl = 0; this.gaze = { x: 0, y: 0 }; this.head = { x: 0, y: 0 }; this.sac = V(); this.sacT = 0; this.hairV = V(); this.hairP = V(); this.sit = 0; this.pose = 0; this.curtsy = 0;
    this.lookAt = null; this.wind = V(0.6, 0, 0.3); this.yb = 0; this.gy = 0;
  }
  setMorph(k, v) { for (const [m, i] of this.morphs[k] || []) m.morphTargetInfluences[i] = v; }
  place(x, z, yaw) { this.pos.set(x, this.ground(x, z), z); this.gy = this.pos.y; this.yaw = yaw; this.speed = 0; this.skirt?.reset(); }
  // two-bone IK in the parent's rest-aligned frame. All bones rest with identity rotation.
  ik(up, up2, mid, mid2, end, target, pole, la, lb) {
    const b = this.b, S = b[up], par = S.parent; par.updateWorldMatrix(true, false);
    const inv = _m.copy(par.matrixWorld).invert(), s = _a.copy(S.position), t = _b.copy(target).applyMatrix4(inv), p = _c.copy(pole).transformDirection(inv);
    const d = _d.subVectors(t, s), D = clamp(d.length(), 0.05, (la + lb) * 0.9995); d.normalize();
    const ca = clamp((la * la + D * D - lb * lb) / (2 * la * D), -1, 1), h = la * Math.sqrt(1 - ca * ca);
    p.addScaledVector(d, -p.dot(d)).normalize();
    const kn = _e.copy(s).addScaledVector(d, la * ca).addScaledVector(p, h), hand = _f.copy(s).addScaledVector(d, D);
    const r1 = _g.subVectors(this.rest[mid], this.rest[up]).normalize(), r2 = _h.subVectors(this.rest[end], this.rest[mid]).normalize();
    S.quaternion.setFromUnitVectors(r1, _i.subVectors(kn, s).normalize());
    b[up2].quaternion.identity();
    const q = _q.copy(S.quaternion).invert(); const lo = _i.subVectors(hand, kn).normalize().applyQuaternion(q);
    b[mid].quaternion.setFromUnitVectors(r2, lo); b[mid2].quaternion.identity();
  }
  update(dt, cam) {
    dt = Math.min(dt, 0.05); this.t += dt; const t = this.t, b = this.b, R = this.rest, E = (n, x, y, z) => b[n].rotation.set(x, y, z);
    this.uni.uTime.value = t;
    const sp = this.speed, moving = smooth(sp, 0.05, 0.6); this.idle = damp(this.idle, 1 - moving, 5, dt); const w = 1 - this.idle;
    // gait: stride grows with speed, cadence follows so the feet never slide
    const stride = lerp(0.44, 0.95, clamp((sp - 0.4) / 2.2, 0, 1)), run = smooth(sp, 1.7, 2.8); this.phase = (this.phase + dt * sp / (stride * 2)) % 1;
    const ph = this.phase * Math.PI * 2, man = !!this.style.man;
    this.gy = damp(this.gy, this.ground(this.pos.x, this.pos.z), 14, dt);
    this.group.position.set(this.pos.x, this.gy, this.pos.z); this.group.rotation.y = this.yaw;
    const breathe = Math.sin(t * 1.55) , shift = Math.sin(t * 0.37) * this.idle, cy = Math.sin(clamp(this.curtsy, 0, 1) * Math.PI);
    // pelvis
    const bob = -0.012 * w + 0.016 * w * Math.cos(ph * 2) * (1 + run), rt = b.root, p0 = rt.userData.p0;
    let need = 0; const LL = (this.len.ul + this.len.ll) * 0.992, dt0 = lerp(0.62, 0.45, run);
    for (const o of [0, 0.5]) { const c = (this.phase + o) % 1; if (c < dt0 * 0.78) { const zz = lerp(0.5, -0.5, c / dt0) * stride * 2 * dt0 * w; need = Math.max(need, LL - Math.sqrt(LL * LL - zz * zz)); } }
    this.drop = damp(this.drop || 0, need, 16, dt);
    rt.position.set(p0.x + (0.020 * Math.sin(ph) * w) + shift * 0.014, p0.y + bob * 0.5 - this.drop - 0.006 - cy * (man ? 0.02 : 0.17), p0.z - 0.01);
    E('root', 0.02 * w + run * 0.05, 0.075 * (man ? 0.6 : 1) * w * Math.sin(ph + 1.57), -0.03 * (man ? 0.5 : 1) * w * Math.sin(ph) - shift * 0.018);
    // spine counter-rotates, ribcage breathes
    const sy = -0.05 * w * Math.sin(ph + 1.57), sz = 0.018 * w * Math.sin(ph) + shift * 0.012, lean = cy * (man ? 0.24 : 0.07);
    E('spine05', lean, sy * 0.4, sz); E('spine04', lean, sy * 0.5, sz * 0.8); E('spine03', lean, sy * 0.6, sz * 0.4); E('spine02', -0.012 * breathe, sy * 0.6, 0); E('spine01', -0.008 * breathe, sy * 0.5, 0);
    for (const s of ['L', 'R']) { const k = s === 'L' ? 1 : -1; E('clavicle_' + s, 0, 0.05 * w * Math.sin(ph) , (0.018 * breathe) * k - 0.05 * k); }
    this.group.updateMatrixWorld(true);
    // legs
    const side = _s.set(Math.cos(this.yaw), 0, -Math.sin(this.yaw)), fwd = _w.set(Math.sin(this.yaw), 0, Math.cos(this.yaw)); this.caps = [];
    for (const s of ['L', 'R']) {
      const k = s === 'L' ? 1 : -1, c = (this.phase + (k > 0 ? 0 : 0.5)) % 1, duty = lerp(0.62, 0.45, run); let z, y = 0, pitch = 0;
      if (c < duty) { const u = c / duty; z = lerp(0.5, -0.5, u) * stride * 2 * duty; pitch = -0.32 * (1 - smooth(u, 0, 0.22)) + 0.6 * smooth(u, 0.6, 1) ; y = 0.055 * smooth(u, 0.65, 1); }
      else { const u = (c - duty) / (1 - duty), e = u * u * (3 - 2 * u); z = lerp(-0.5, 0.5, e) * stride * 2 * duty; y = 0.055 * (1 - smooth(u, 0, 0.5)) + Math.sin(u * Math.PI) * (0.06 + 0.10 * run); pitch = lerp(0.6, -0.32, smooth(u, 0, 0.85)); }
      const wd = lerp(0.085, 0.05, w) + (man ? 0.035 : 0.01), fz = z * w + (k > 0 ? 0.02 : -0.03) * this.idle;
      const tgt = _t.copy(this.group.position).addScaledVector(side, k * wd).addScaledVector(fwd, fz);
      tgt.y = lerp(this.gy, this.ground(tgt.x, tgt.z), 0.85) + this.ankle + y * w; pitch *= w;
      const pole = _p.copy(fwd).addScaledVector(side, k * 0.12);
      this.ik('upperleg01_' + s, 'upperleg02_' + s, 'lowerleg01_' + s, 'lowerleg02_' + s, 'foot_' + s, tgt, pole, this.len.ul, this.len.ll);
      b['upperleg01_' + s].updateMatrixWorld(true);
      const f = b['foot_' + s]; f.parent.getWorldQuaternion(_q).invert(); _q2.setFromEuler(_eu.set(0, this.yaw, 0)).multiply(_q3.setFromEuler(_eu.set(pitch, k * 0.10, 0))); f.quaternion.copy(_q).multiply(_q2);
      const A = b['upperleg01_' + s].getWorldPosition(V()), K = b['lowerleg01_' + s].getWorldPosition(V()), F = f.getWorldPosition(V()), T = _p.set(0, -0.045, 0.16).applyQuaternion(_q2).add(F);
      this.caps.push([A.x, A.y, A.z, K.x, K.y, K.z, 0.105, 0.075], [K.x, K.y, K.z, F.x, F.y, F.z, 0.075, 0.06], [F.x, F.y - 0.03, F.z, T.x, T.y, T.z, 0.06, 0.055]);
    }
    // arms: folded as in the portrait when still, a soft swing when walking
    const chest = b.spine02; chest.updateWorldMatrix(true, false);
    for (const s of ['L', 'R']) {
      const k = s === 'L' ? 1 : -1, sw = Math.sin(ph + (k > 0 ? 1.57 : -1.57)), SH = R['upperarm01_' + s];
      const walkP = _t.set(SH.x + k * (man ? 0.075 : 0.095), SH.y - (man ? this.reach : 0.475) + 0.012 * Math.abs(sw), 0.045 + -sw * (0.125 + 0.1 * run)), foldP = k > 0 ? _u.set(0.022, SH.y - 0.345 + breathe * 0.002, 0.205) : _u.set(-0.03, SH.y - 0.315 + breathe * 0.002, 0.262);
      const hd = this.style.hold?.[s], hold = hd ? (hd.idle ? this.idle : 1) : 0, curt = _v.set(SH.x + k * 0.20, SH.y - 0.44, 0.03), fold = hd ? hold * (1 - cy) : man ? 0 : this.idle * (1 - cy);
      if (hd) foldP.set(...hd.p).add(R.spine01);   // a hand the portrait keeps occupied
      if (!hd || hd.idle) { foldP.y += (hd?.lift ?? 0.125) * this.pose; foldP.z += 0.02 * this.pose; } walkP.lerp(foldP, fold * fold * (3 - 2 * fold)).lerp(curt, man || hd ? 0 : cy);
      const tg = walkP.applyMatrix4(b.spine01.matrixWorld.clone().multiply(_m.makeTranslation(-R.spine01.x, -R.spine01.y, -R.spine01.z)));
      const el = hd?.elbow || [0.9, -0.35, -0.9], pole = _p.copy(side).multiplyScalar(k * lerp(0.55, el[0], fold)).addScaledVector(fwd, lerp(-0.9, el[2], fold)).add(_v.set(0, el[1] * fold, 0));   // which way the elbow points
      this.ik('upperarm01_' + s, 'upperarm02_' + s, 'lowerarm01_' + s, 'lowerarm02_' + s, 'wrist_' + s, tg, pole, this.len.ua, this.len.la);
      const tw = lerp(0.35, 1.15, fold) * k, fa = _g.subVectors(R['wrist_' + s], R['lowerarm01_' + s]).normalize();
      b['lowerarm02_' + s].quaternion.setFromAxisAngle(fa, tw * 0.6 * (k > 0 ? 1 : 1)); b['wrist_' + s].quaternion.setFromAxisAngle(fa, tw * 0.5).multiply(_q3.setFromEuler(_eu.set(0, -0.12 * k * fold, lerp(-0.05, 0.12, fold) * k)));
      this.orientHand(s, k, 1 - cy * (man || this.style.hold ? 0 : 1) * 0.6, fold);
      const curl = this.style.hold?.[s]?.curl ?? lerp(0.24, k > 0 ? 0.15 : 0.19, fold);
      for (let f = 1; f <= 5; f++) for (let j = 1; j <= 3; j++) { const q = b[`finger${f}-${j}_${s}`]; if (!q) continue; if (f === 1) q.rotation.set(0, -0.10 * k, -0.12 * k * (j > 1 ? 1 : .5)); else { const c = curl * (0.75 + f * 0.09) * (j === 1 ? 0.7 : 1); const ax = this.fingerAxis(s, f); q.quaternion.setFromAxisAngle(ax, -c * k); if (j === 1) q.quaternion.multiply(this.fc[s + f]); } }
    }
    // head and eyes: she notices whoever is watching
    let gx = 0, gy = 0;
    if (cam && this.lookAt !== false) {
      b.neck01.updateWorldMatrix(true, false); const h = b.head.getWorldPosition(V()); h.y += 0.09; const d = (this.lookAt || cam).clone().sub(h), dist = d.length(); d.applyAxisAngle(_v.set(0, 1, 0), -this.yaw).normalize();
      const ang = Math.atan2(d.x, d.z), front = 1 - smooth(Math.abs(ang), 1.25, 1.75); gx = ang * front; gy = Math.asin(clamp(d.y, -1, 1)) * front; if (dist > 14) gx = gy = 0;
    }
    const near = this.pose > 0.5 ? (this.near ?? 0.44) : lerp(0.42, 0.72, this.idle), hx = clamp(gx * near, -0.75, 0.75), hy = this.pose > 0.5 ? (this.style.nod ?? -0.11) : clamp(gy * 0.55, -0.35, 0.4);
    this.head.x = damp(this.head.x, hx, 2.6, dt); this.head.y = damp(this.head.y, hy, 2.6, dt);
    if (this.pose > 0.001) { this.head.x = lerp(this.head.x, this.style.turn ?? 0.24, this.pose * 0.2); this.head.y = lerp(this.head.y, this.style.nod ?? -0.11, this.pose * 0.2); }
    const nod = -this.head.y + 0.02 * Math.sin(ph * 2) * w + cy * (man ? 0.10 : 0.28) + 0.008 * Math.sin(t * 0.6), hz = 0.03 * Math.sin(t * 0.43) * this.idle - this.head.x * 0.07;
    E('neck01', nod * 0.18, this.head.x * 0.18, 0); E('neck02', nod * 0.18, this.head.x * 0.2, 0); E('neck03', nod * 0.2, this.head.x * 0.22, hz * 0.4); E('head', nod * 0.44 + (this.headTilt || 0), this.head.x * 0.4 + 0.012 * Math.sin(t * 0.31), hz);
    if ((this.sacT -= dt) < 0) { this.sacT = 0.6 + Math.random() * 2.4; const big = Math.random() < 0.25 ? 3 : 1; this.sac.set((Math.random() - 0.5) * 0.035 * big, (Math.random() - 0.5) * 0.022 * big, 0); }
    this.gaze.x = damp(this.gaze.x, clamp(gx - this.head.x, -0.55, 0.55) + this.sac.x, 24, dt); this.gaze.y = damp(this.gaze.y, clamp(gy - this.head.y, -0.3, 0.3) + this.sac.y, 24, dt);
    for (const s of ['L', 'R']) b['eye_' + s]?.rotation.set(-this.gaze.y, this.gaze.x * (1 - 0.25 * this.pose) + (s === 'L' ? -0.02 : 0.02), 0);
    // blink, smile
    if ((this.blinkT -= dt) < 0) { this.bl = 1e-4; this.blinkT = Math.random() < 0.15 ? 0.35 : 2.2 + Math.random() * 3.6; }
    let bk = 0; if (this.bl > 0) { this.bl += dt / 0.24; bk = this.bl < 0.35 ? this.bl / 0.35 : 1 - (this.bl - 0.35) / 0.65; if (this.bl >= 1) { this.bl = 0; bk = 0; } }
    this.smile = damp(this.smile, this.smileT + 0.05 * Math.sin(t * 0.23), 1.6, dt);
    this.setMorph('blink', clamp(smooth(bk, 0, 1) + 0.05 + clamp(-this.gaze.y, 0, 0.3) * 0.7, 0, 1)); this.setMorph('smile', this.smile); this.setMorph('browUp', 0.06 + 0.06 * Math.sin(t * 0.5) + cy * .2);
    // hair lags behind the head
    const hv = _v.set(Math.sin(this.yaw) * sp, 0, Math.cos(this.yaw) * sp), acc = _u.subVectors(this.hairV, hv).multiplyScalar(0.02); this.hairV.lerp(hv, 1 - Math.exp(-6 * dt));
    acc.addScaledVector(this.wind, 0.004 * (1 + Math.sin(t * 1.3))).addScaledVector(hv, -0.010); acc.applyAxisAngle(_p.set(0, 1, 0), -this.yaw); acc.y = 0; this.hairP.lerp(acc, 1 - Math.exp(-7 * dt)); this.uni.uSway.value.copy(this.hairP);
    // earrings are little pendulums pushed by every turn of the head and every step
    if (this.drops.length) { const hy = this.yaw + this.head.x, wy = clamp((hy - (this.hy0 ?? hy)) / Math.max(dt, 1e-3), -6, 6); this.hy0 = hy; const ax = clamp((sp - (this.sp0 ?? sp)) / Math.max(dt, 1e-3), -8, 8); this.sp0 = sp;
      const n = 3, h2 = dt / n; for (let i = 0; i < n; i++) { this.dV.x += (-150 * this.dA.x - 3.2 * this.dV.x + ax * 5 + 9 * w * Math.sin(ph * 2)) * h2; this.dV.z += (-150 * this.dA.z - 3.2 * this.dV.z - wy * 14 + 7 * w * Math.sin(ph)) * h2; this.dA.x = clamp(this.dA.x + this.dV.x * h2, -0.6, 0.6); this.dA.z = clamp(this.dA.z + this.dV.z * h2, -0.6, 0.6); }
      for (const d of this.drops) d.rotation.set(-b.head.rotation.x - nod * 0.56 + this.dA.x, 0, -hz + this.dA.z); }
    this.group.updateMatrixWorld(true);
    this.skirt?.update(dt, b.root.matrixWorld, this.caps, this.ground, this.wind);
  }
  // lay the hand along a chosen direction with its back outward; the forearm takes half the twist
  orientHand(s, k, w, fold) {
    const b = this.b, R = this.rest, W = b['wrist_' + s], A = b['lowerarm02_' + s]; this.hb ||= {};
    const basis = (F, D) => { const X = F.clone().normalize(), Z = V().crossVectors(X, D).normalize(), Y = V().crossVectors(Z, X); return new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(X, Y, Z)); };
    if (!this.hb[s]) { const F = V().subVectors(R['finger3-2_' + s], R['wrist_' + s]), ac = V().subVectors(R['finger2-1_' + s], R['finger5-1_' + s]), D = V().crossVectors(F, ac); if (D.x * k + D.y * 0.5 < 0) D.negate(); this.hb[s] = { rest: basis(F, D).invert(), fold: k > 0 ? basis(V(-0.90, -0.24, 0.10), V(-0.1, 0.55, 0.80)) : basis(V(0.86, -0.36, 0.06), V(0.18, 0.50, 0.85)), down: basis(V(k * 0.06, -0.97, 0.16), V(k * 0.93, 0.03, 0.30)), axis: V().subVectors(R['wrist_' + s], R['lowerarm01_' + s]).normalize() }; }
    if (this.style.hold?.[s] && !this.hb[s].held) { const h = this.style.hold[s]; this.hb[s].fold = basis(V(...h.F), V(...h.D)); this.hb[s].held = true; }
    const H = this.hb[s]; A.updateWorldMatrix(true, false); const want = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, this.yaw, 0)).multiply(new THREE.Quaternion().copy(H.down).slerp(H.fold, fold)).multiply(H.rest);
    const q = A.getWorldQuaternion(new THREE.Quaternion()).invert().multiply(want), t = q.x * H.axis.x + q.y * H.axis.y + q.z * H.axis.z, tw = new THREE.Quaternion(H.axis.x * t, H.axis.y * t, H.axis.z * t, q.w).normalize(), half = new THREE.Quaternion().slerp(tw, 0.5 * w);
    W.quaternion.slerp(half.clone().invert().multiply(q), w); A.quaternion.multiply(half);
  }
  fingerAxis(s, f) { const K = s + f; this.fa ||= {}; if (!this.fa[K]) { const R = this.rest, a = R[`finger${f}-1_${s}`], d = V().subVectors(R[`finger${f}-3_${s}`], a).normalize(), across = V().subVectors(R[`finger2-1_${s}`], R[`finger5-1_${s}`]).normalize(); this.fa[K] = across.addScaledVector(d, -across.dot(d)).normalize(); const md = V().subVectors(R[`finger3-3_${s}`], R[`finger3-1_${s}`]).normalize().lerp(d, 0.16).normalize(); (this.fc ||= {})[K] = new THREE.Quaternion().setFromUnitVectors(d, md); } return this.fa[K]; }
}
// long hanging cloth: the free end trails behind the head and stirs in the wind
function swayify(m, u) {
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform vec3 uSway; uniform float uTime;')
      .replace('#include <skinning_vertex>', `#include <skinning_vertex>
        float loose = smoothstep( 0.10, 1.0, uv.y ); loose *= loose;
        transformed += uSway * loose * 1.3;
        transformed.x += loose * 0.007 * sin( uTime * 1.5 + position.y * 5.0 ); transformed.z -= loose * 0.005 * ( 1.0 + sin( uTime * 1.1 + position.y * 7.0 ) );`);
  };
}
function veilify(m) {
  m.onBeforeCompile = sh => {
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vVu;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvVu = uv;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vVu;')
      .replace('#include <opaque_fragment>', `float rim = pow( 1.0 - abs( dot( normalize( vViewPosition ), normal ) ), 2.5 );
        float hem = smoothstep( 0.006, 0.002, min( vVu.x, 1.0 - vVu.x ) ) * smoothstep( 0.25, 0.32, vVu.y );
        diffuseColor.a = clamp( 0.09 + rim * 0.30 + hem * 0.35, 0.0, 0.7 ) * smoothstep( 1.0, 0.72, vVu.y );
        #include <opaque_fragment>`);
  };
}
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _q3 = new THREE.Quaternion(), _eu = new THREE.Euler();
const [_a, _b, _c, _d, _e, _f, _g, _h, _i, _p, _s, _t, _u, _v, _w] = Array.from({ length: 15 }, () => V());
