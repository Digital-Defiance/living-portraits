// Runs one portrait: scene, camera, input and the view that lines the figure up with the painting.
// A page calls run({ World, start, orb, port, lines, model }).
import * as THREE from 'three';
import { patchFog } from './world.js';
import { Figure } from './figure.js';
export async function run(cfg) {
const NM = cfg.name, she = cfg.pron || 'her';
document.body.insertAdjacentHTML('afterbegin', `<div id="vig"></div><img id="paint" src="painting.jpg" alt="${cfg.alt}"><a id="home" href="../">Gallery</a><div id="hint" role="status"></div>
<label id="mix">Living <input id="mixr" type="range" min="0" max="100" value="0" aria-label="Fade between the living figure and the painting"> Painted</label><div id="stick" aria-hidden="true"><i></i></div>
<div id="bar"><button id="bP" aria-pressed="false">Portrait</button><button id="bS" aria-pressed="false">Smile</button><button id="bC">${cfg.bow || 'Curtsy'}</button><button id="bT">${cfg.hours?.dusk || 'Dusk'}</button></div>`);
const $ = id => document.getElementById(id), { clamp, damp, lerp } = THREE.MathUtils, Q = new URLSearchParams(location.search);
const touch = matchMedia('(pointer:coarse)').matches, hi = Q.has('hi') ? Q.get('hi') !== '0' : !touch;
patchFog();
const say = (t, ms = 6500) => { const h = $('hint'); h.textContent = t; h.style.opacity = 1; clearTimeout(say.t); say.t = setTimeout(() => h.style.opacity = 0, ms); };
let renderer;
try { renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' }); } catch (e) { $('pt').textContent = 'This browser cannot start 3D graphics (WebGL).'; throw e; }
let dpr = Math.min(devicePixelRatio || 1, hi ? 2 : 2.25); renderer.setPixelRatio(dpr); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.toneMapping = THREE.ACESFilmicToneMapping; document.body.prepend(renderer.domElement);
const cv = renderer.domElement, scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(42, 1, 0.08, 3200);

async function fetchModel() {
  // parts.json lists the model file, or several parts; parts marked b64 are base64 text (for hosts that only serve text)
  const list = await (await fetch(cfg.model || 'parts.json')).json(), total = list.reduce((a, p) => a + p.bytes, 0), out = new Uint8Array(total); let done = 0;
  const offs = []; list.reduce((a, p, i) => (offs[i] = a, a + p.bytes), 0);
  await Promise.all(list.map(async (p, i) => {
    const r = await fetch(p.file); if (!r.ok) throw new Error('model ' + r.status); let o = offs[i];
    if (p.b64) { const t = atob(await r.text()); for (let k = 0; k < t.length; k++) out[o + k] = t.charCodeAt(k); done += t.length; $('pb').style.width = done / total * 90 + '%'; return; }
    if (r.body?.getReader) { const rd = r.body.getReader(); for (; ;) { const { value, done: d } = await rd.read(); if (d) break; out.set(value, o); o += value.length; done += value.length; $('pb').style.width = done / total * 90 + '%'; } } else { const b = new Uint8Array(await r.arrayBuffer()); out.set(b, o); done += b.length; }
  }));
  return out.buffer;
}
let world, lisa;
try {
  const buf = await fetchModel(); $('pt').textContent = cfg.lines.build; await new Promise(r => setTimeout(r, 30));
  world = new cfg.World(scene, renderer, { hi }); lisa = await Figure.load(null, { scene, buffer: buf, ground: world.ground, dense: hi, style: cfg.style });
} catch (e) { $('pt').textContent = 'The model could not be loaded. Reload the page to try again.'; throw e; }

// ---- state
const START = cfg.start; lisa.place(...START);
const orb = { yaw: 0.35, pitch: 0.10, dist: 2.6, tDist: 4.4, h: 1.18, ...cfg.orb }; let portrait = false, pk = 0, last = 0, idleCam = 0;
const mv = { x: 0, y: 0 }, key = {};
// framing solved from the painting: her face sits at the same place and size as on the panel
const PORT = { ...cfg.port, eye: new THREE.Vector3() };
function resize() { const w = innerWidth, h = innerHeight; renderer.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); layoutPainting(); }
function panel() { const w = innerWidth, h = innerHeight, A = PORT.A, ph = Math.min(h, w / A); return { w: ph * A, h: ph, x: (w - ph * A) / 2, y: (h - ph) / 2 }; }
function layoutPainting() { const p = panel(), s = $('paint').style; s.left = p.x + 'px'; s.top = p.y + 'px'; s.width = p.w + 'px'; s.height = p.h + 'px'; }
addEventListener('resize', resize); resize();
function setPortrait(v) { portrait = v; document.body.classList.toggle('portrait', v); $('bP').setAttribute('aria-pressed', v); $('mixr').value = 0; $('paint').style.opacity = 0; if (v) { lisa.place(...START); lisa.yaw = PORT.yaw; lisa.lookAt = null; say(cfg.lines.portrait); } else { Object.assign(orb, { pitch: 0.08, tDist: 4, yaw: cfg.orb?.yaw ?? 0.3 }); } }
$('mixr').oninput = e => $('paint').style.opacity = e.target.value / 100;
$('bP').onclick = () => setPortrait(!portrait);
$('bS').onclick = () => { const on = $('bS').getAttribute('aria-pressed') !== 'true'; $('bS').setAttribute('aria-pressed', on); lisa.smileT = on ? (cfg.smile ?? 0.62) : lisa.smile0; };
const curtsy = () => { if (!lisa.curtsy && lisa.speed < 0.2) lisa.curtsy = 0.001; }; $('bC').onclick = curtsy;
const times = ['golden', 'dusk', 'morning'], names = { golden: 'Afternoon', dusk: 'Dusk', morning: 'Morning', ...cfg.hours }; $('bT').onclick = () => { const i = (times.indexOf(world.time) + 1) % 3; world.setTime(times[i]); $('bT').textContent = names[times[(i + 1) % 3]]; };

// ---- input
addEventListener('keydown', e => { key[e.code] = 1; if (/Arrow|Space/.test(e.code) && e.target.tagName !== 'INPUT') e.preventDefault(); if (e.repeat) return; if (e.code === 'KeyP') setPortrait(!portrait); if (e.code === 'KeyC') curtsy(); if (e.code === 'KeyE') $('bS').click(); if (e.code === 'KeyT') $('bT').click(); });
addEventListener('keyup', e => key[e.code] = 0); addEventListener('blur', () => { for (const k in key) key[k] = 0; });
const st = $('stick'), nub = st.firstElementChild; let sid = null; const setS = e => { const r = st.getBoundingClientRect(); let x = (e.clientX - r.left - 62) / 48, y = (e.clientY - r.top - 62) / 48; const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } mv.x = x; mv.y = -y; nub.style.transform = `translate(${x * 40}px,${y * 40}px)`; };
st.addEventListener('pointerdown', e => { sid = e.pointerId; st.setPointerCapture(sid); setS(e); }); st.addEventListener('pointermove', e => e.pointerId === sid && setS(e)); for (const t of ['pointerup', 'pointercancel']) st.addEventListener(t, () => { sid = null; mv.x = mv.y = 0; nub.style.transform = ''; });
const ptr = new Map(); let pinch = 0;
cv.addEventListener('pointerdown', e => { ptr.set(e.pointerId, [e.clientX, e.clientY]); try { cv.setPointerCapture(e.pointerId); } catch { } });
cv.addEventListener('pointermove', e => { const p = ptr.get(e.pointerId); if (!p) return; const dx = e.clientX - p[0], dy = e.clientY - p[1]; p[0] = e.clientX; p[1] = e.clientY; idleCam = 0; if (ptr.size === 1) { orb.yaw -= dx * 0.0062; orb.pitch = clamp(orb.pitch + dy * 0.0045, -0.32, 1.25); } else { const [a, b] = [...ptr.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pinch) orb.tDist = clamp(orb.tDist * pinch / d, 0.62, 16); pinch = d; } });
for (const t of ['pointerup', 'pointercancel']) cv.addEventListener(t, e => { ptr.delete(e.pointerId); pinch = 0; });
cv.addEventListener('wheel', e => { e.preventDefault(); orb.tDist = clamp(orb.tDist * Math.exp(e.deltaY * 0.0011), 0.62, 16); }, { passive: false });

// ---- loop
const v9 = new THREE.Vector3(), tgt = new THREE.Vector3(), cp = new THREE.Vector3(), lp = new THREE.Vector3(), a1 = new THREE.Vector3(), a2 = new THREE.Vector3(), smoothY = { v: lisa.pos.y };
function step(dt) {
  let ix = mv.x + (key.KeyD || key.ArrowRight ? 1 : 0) - (key.KeyA || key.ArrowLeft ? 1 : 0), iy = mv.y + (key.KeyW || key.ArrowUp ? 1 : 0) - (key.KeyS || key.ArrowDown ? 1 : 0); let m = Math.min(1, Math.hypot(ix, iy)); if (portrait && m > 0.2) setPortrait(false);
  if (lisa.curtsy) { lisa.curtsy += dt / 2.6; if (lisa.curtsy >= 1) lisa.curtsy = 0; m = 0; }
  const fast = key.ShiftLeft || key.ShiftRight || (sid !== null && m > 0.97), want = m < 0.1 ? 0 : lerp(0.5, 1.25, m) * (fast ? 1.75 : 1); lisa.speed = damp(lisa.speed, want, want ? 4.5 : 7, dt); if (lisa.speed < 0.02) lisa.speed = 0;
  if (want) { const dir = Math.atan2(ix, iy), face = orb.yaw + Math.PI - dir; let d = Math.atan2(Math.sin(face - lisa.yaw), Math.cos(face - lisa.yaw)); lisa.yaw += clamp(d * 5, -3.2, 3.2) * dt * (1 - Math.min(0.4, lisa.speed * 0.12)); if (Math.abs(d) > 1.8) lisa.speed *= 0.94; const back = Math.atan2(Math.sin(lisa.yaw + Math.PI - orb.yaw), Math.cos(lisa.yaw + Math.PI - orb.yaw)); if (!ptr.size && Math.abs(ix) > 0.15 && Math.abs(back) < 2.4) orb.yaw += back * dt * 0.55; }
  if (lisa.speed > 0) { const nx = lisa.pos.x + Math.sin(lisa.yaw) * lisa.speed * dt, nz = lisa.pos.z + Math.cos(lisa.yaw) * lisa.speed * dt, up = (x, z) => world.ground(x, z) - world.ground(lisa.pos.x, lisa.pos.z) < 0.30; const ok = (x, z) => !world.blocked(x, z) && up(x, z); if (ok(nx, nz)) lisa.pos.set(nx, 0, nz); else if (ok(nx, lisa.pos.z)) lisa.pos.x = nx; else if (ok(lisa.pos.x, nz)) lisa.pos.z = nz; else lisa.speed = damp(lisa.speed, 0, 10, dt); }
  lisa.pos.y = world.ground(lisa.pos.x, lisa.pos.z);
  // camera
  pk = damp(pk, portrait ? 1 : 0, 3.2, dt); lisa.pose = pk; orb.dist = damp(orb.dist, orb.tDist, 5, dt); smoothY.v = damp(smoothY.v, lisa.pos.y, 7, dt);
  const near = 1 - THREE.MathUtils.smoothstep(orb.dist, 0.8, 3.0); tgt.set(lisa.pos.x, smoothY.v + lerp(1.12, 1.45, near), lisa.pos.z); const cy = Math.cos(orb.pitch);
  cp.set(Math.sin(orb.yaw) * cy, Math.sin(orb.pitch), Math.cos(orb.yaw) * cy); let D = orb.dist; for (const b of world.boxes) { if (b.top < tgt.y || (b.w < 1 || b.d < 1)) continue; const c = Math.cos(b.r), s = Math.sin(b.r); for (let t = 0.4; t < D; t += 0.25) { const dx = tgt.x + cp.x * t - b.x, dz = tgt.z + cp.z * t - b.z; if (tgt.y + cp.y * t < b.top + .5 && Math.abs(dx * c - dz * s) < b.w / 2 + .35 && Math.abs(dx * s + dz * c) < b.d / 2 + .35) { D = Math.max(0.6, t - 0.3); break; } } }
  a1.copy(tgt).addScaledVector(cp, D); a1.y = Math.max(a1.y, world.ground(a1.x, a1.z) + 0.25); a2.copy(tgt);
  if (pk > 0.001) { const P = PORT, e = pk * pk * (3 - 2 * pk), W = P.H * P.A; lisa.b.eye_L.getWorldPosition(lp); lisa.b.eye_R.getWorldPosition(v9); lp.add(v9).multiplyScalar(0.5); if (P.eye.lengthSq() === 0 || P.eye.distanceTo(lp) > 0.5) P.eye.copy(lp); P.eye.lerp(lp, 1 - Math.exp(-1.5 * dt));
    v9.set(P.eye.x + (0.5 - P.ex) * W, P.eye.y + (P.ey - 0.5) * P.H, P.eye.z + P.D); a1.lerp(v9, e); v9.z -= P.D; a2.lerp(v9, e); }
  cam.position.copy(a1); cam.lookAt(a2); const wide = cam.aspect < 1 ? 1 + (1 - cam.aspect) * 0.32 : 1; let fov = 42 * wide; if (pk > 0) { const p = panel(); fov = lerp(fov, 2 * Math.atan(PORT.H / 2 / PORT.D * innerHeight / p.h) * 180 / Math.PI, pk); } if (Math.abs(cam.fov - fov) > 0.01) { cam.fov = fov; cam.updateProjectionMatrix(); }
  cam.updateMatrixWorld(); lisa.update(dt, cam.position); world.update(dt, cam, lisa.pos, cam.position.distanceTo(tgt));
}
// hold the frame rate: lower the resolution when the device struggles, raise it when there is room
let slow = 0, fc = 0, ft = 0, econ = 0; const top = dpr, setR = v => { dpr = v; renderer.setPixelRatio(v); resize(); };
function tune(dt) {
  ft += dt; if (++fc < 45) return; const f = fc / ft; fc = ft = 0;
  if (f < 34) { if (econ < 3) world.economy(++econ); else if (dpr > 1.3) { setR(Math.max(1.3, dpr * 0.87)); slow++; } } // scenery gives way first, her sharpness last
  else if (f > 56 && slow < 2 && dpr < top) setR(Math.min(top, dpr * 1.08));
}
function frame(now) { const dt = Math.min(0.05, (now - last) / 1000 || 0.016); if (!document.hidden && last && now - last < 500) tune((now - last) / 1000); last = now; step(dt); renderer.render(scene, cam); if (!Q.has('shot')) requestAnimationFrame(frame); }
window.__app = { lisa, world, orb, step, cam, setPortrait, key, mv, renderer, scene, PORT, say };
lisa.near = PORT.near; if (Q.has('shot')) { // still frame for checks
  if (Q.has('time')) world.setTime(Q.get('time')); if (Q.has('at')) lisa.place(...Q.get('at').split(',').map(Number)); smoothY.v = lisa.pos.y; if (Q.has('orb')) { const o = Q.get('orb').split(',').map(Number); orb.yaw = o[0]; orb.pitch = o[1]; orb.dist = orb.tDist = o[2]; } if (Q.has('portrait')) { setPortrait(true); pk = 1; } if (Q.has('walk')) mv.y = Number(Q.get('walk')); if (Q.has('smile')) $('bS').click(); if (Q.has('mix')) $('paint').style.opacity = Q.get('mix'); if (Q.has('noui')) for (const i of ['bar', 'mix', 'hint', 'stick']) $(i).remove(); if (Q.has('curtsy')) lisa.curtsy = 0.02;
  for (let i = 0; i < Number(Q.get('n') || 60); i++) step(1 / 30); await new Promise(r => setTimeout(r, 2500)); lisa.setMorph('blink', 0.06); $('load').remove(); renderer.render(scene, cam); renderer.render(scene, cam); console.warn('tris', renderer.info.render.triangles, 'calls', renderer.info.render.calls); document.title = 'done';
} else { $('pb').style.width = '100%'; lisa.near = PORT.near; step(0.016); renderer.compile(scene, cam); requestAnimationFrame(frame); setTimeout(() => { $('load').style.opacity = 0; $('load').style.pointerEvents = 'none'; setTimeout(() => $('load').remove(), 1200); say(touch ? `Left thumb walks ${she}. Drag to look around, pinch to come closer.` : 'W A S D or arrows to walk, Shift to hurry. Drag to look, scroll to come closer.'); }, 500); }
}
