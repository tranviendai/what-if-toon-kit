// The browser twin of kit/toon.py: same names (in camelCase), same numbers (metres, Z is up, degrees, seconds), no Blender.
// Nothing here plays: render(t) draws the picture of second t, always the same one.
import * as THREE from './three.js';
import { PEOPLE, rigPerson, layerFace } from './people.js';
export { THREE };
const { Vector3: V3, Quaternion: Quat, Matrix4 } = THREE, rad = Math.PI / 180, TAU = Math.PI * 2;
export const YELLOW = '#FFD23F', BLUE = '#4CC9FF', RED = '#FF5A4F', WHITE = '#FFFFFF', INK = '#15181F', EP = {}, SFX = [];
export const FACES = 'neutral smirk happy surprised sad sleepy blink'.split(' ');
const SKIES = { day: ['#4FA9EC', '#CDEBFB'], dusk: ['#5A4B9A', '#FFB27A'], night: ['#0B1330', '#2C3F78'], studio: ['#2A3350', '#46557F'], deep: ['#050A18', '#13294F'], paper: ['#E9DFC9', '#F6EFE0'] };
export const TINTS = { day: [1, 1, 1], dusk: [1, .80, .68], night: [.36, .44, .74], studio: [1, 1, 1], deep: [.55, .7, 1], paper: [1, .97, .9] };
const S = { tick: [], shots: [], shakes: [], hud: [], holds: [], sky: [], tint: [], lamps: [], reach: [], light: null };
const v3 = a => a.isVector3 ? a.clone() : new V3(...a), vec = a => a.isVector3 ? a.toArray() : typeof a === 'number' ? [a, a, a] : [...a], clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), smooth = u => u * u * (3 - 2 * u), lerp = (a, b, u) => a + (b - a) * u;
function dice(seed) { let s = Math.round(seed) >>> 0 || 1; const r = () => { s = s + 0x6D2B79F5 | 0; let x = Math.imul(s ^ s >>> 15, 1 | s); x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x; return ((x ^ x >>> 14) >>> 0) / 4294967296; }; return (a = 0, b = 1) => a + (b - a) * r(); }

// ───────── keys: key(o, 'location' | 'rotation' | 'scale', second, value, how)
const EASE = { LINEAR: u => u, CONSTANT: () => 0, QUAD_OUT: u => 1 - (1 - u) ** 2, FALL: u => u * u, BACK: u => 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2, BOUNCE: u => { const n = 7.5625; return u < .3636 ? n * u * u : u < .7273 ? n * (u -= .5455) * u + .75 : u < .9091 ? n * (u -= .8182) * u + .9375 : n * (u -= .9545) * u + .984; } };
function put(list, t, v, how) { const i = list.findIndex(k => Math.abs(k.t - t) < 1e-4); if (i >= 0) list.splice(i, 1); list.push({ t, v, how }); list.sort((a, b) => a.t - b.t); }
function at(list, t) {
  if (t <= list[0].t) return list[0].v; const n = list.length; if (t >= list[n - 1].t) return list[n - 1].v; let i = n - 1; while (list[i].t > t) i--;
  const a = list[i], b = list[i + 1], u = (a.how ? EASE[a.how] : smooth)((t - a.t) / (b.t - a.t)); return a.v.map((x, j) => lerp(x, b.v[j], u));
}
const base = (o, p) => p === 'rotation' ? [o.rotation.x / rad, o.rotation.y / rad, o.rotation.z / rad] : (p === 'location' ? o.position : o.scale).toArray();
export function key(o, path, t, value, how) { const k = o.userData.keys ??= {}, v = value === undefined ? now(o, path, t) : vec(value); put(k[path] ??= [], t, v, how); }
export function now(o, path, t) { const k = o.userData.keys?.[path]; return k ? [...at(k, t)] : base(o, path); }
function setKeys(o, t) { const k = o.userData.keys; if (!k) return; if (k.location) o.position.set(...at(k.location, t)); if (k.scale) o.scale.set(...at(k.scale, t)); if (k.rotation) o.rotation.set(...at(k.rotation, t).map(d => d * rad)); }

// ───────── look: two tones by a fixed light, and an ink outline
const LAMPS = 4, four = () => Array.from({ length: LAMPS }, () => new THREE.Vector4());
const shared = Object.fromEntries(Object.entries({ uTint: new THREE.Color(1, 1, 1), uSun: new V3(-.45, -.62, .64), uLit: new V3(1, 1, 1), uShade: new V3(.60, .64, .76), uEye: new V3(), uFog: new V3(), uFogAt: new THREE.Vector2(1e6, 2e6), uRim: 0, uShadow: 0, uMap: null, uMapAt: new Matrix4(), uLamp: four(), uLampC: four() }).map(([k, value]) => [k, { value }])), VERT = `
#include <common>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
attribute vec4 color; attribute vec3 _smooth; uniform float uInk, uLift; uniform vec3 uEye; varying vec3 vN; varying vec3 vC; varying vec3 vP;
void main() {
  vC = color.rgb; vec3 objectNormal = uInk > 0. ? _smooth : normal;
  #include <skinbase_vertex>
  #include <skinnormal_vertex>
  vN = mat3(modelMatrix) * objectNormal; vec3 transformed = position;
  #include <morphtarget_vertex>
  if (uInk > 0. && dot(_smooth, _smooth) > 0.) transformed += normalize(_smooth) * uInk;
  #include <skinning_vertex>
  vec4 p = modelMatrix * vec4(transformed, 1.); vP = p.xyz; gl_Position = projectionMatrix * viewMatrix * p;
  if (uLift > 0.) { vec4 q = projectionMatrix * viewMatrix * vec4(vP + normalize(uEye - vP) * uLift, 1.); gl_Position.z = q.z / q.w * gl_Position.w; }      // lies a little in front, but looks the same
}`, FRAG = `
uniform vec3 uTint, uColor, uSun, uLit, uShade, uEye, uFog; uniform vec2 uFogAt; uniform float uInk, uUse, uFade, uGlow, uRim, uShadow; uniform sampler2D uMap; uniform mat4 uMapAt; uniform vec4 uLamp[4], uLampC[4]; varying vec3 vN; varying vec3 vC; varying vec3 vP;
vec3 lin(vec3 c) { return mix(c / 12.92, pow((c + .055) / 1.055, vec3(2.4)), step(.04045, c)); }
vec3 out_(vec3 c) { return mix(c * 12.92, 1.055 * pow(max(c, vec3(1e-5)), vec3(1. / 2.4)) - .055, step(.0031308, c)); }
float sunlight(vec3 n) {                                       // 1 = the sun reaches this point, 0 = something stands in between
  if (uShadow < .5) return 1.; vec3 q = (uMapAt * vec4(vP + n * .022, 1.)).xyz * .5 + .5; if (min(q.x, q.y) < .01 || max(q.x, q.y) > .99 || q.z > 1.) return 1.; float s = 0.;
  for (int i = -2; i <= 2; i++) for (int j = -2; j <= 2; j++) s += step(q.z - .0012, texture2D(uMap, q.xy + vec2(float(i), float(j)) * .00036).r);
  return smoothstep(.25, .75, s / 25.);
}
void main() {
  float fog = smoothstep(uFogAt.x, uFogAt.y, distance(vP, uEye)); if (uInk > 0.) { gl_FragColor = vec4(mix(uColor, uFog, fog), uFade); return; }
  vec3 n = normalize(vN) * (gl_FrontFacing ? 1. : -1.), c = lin(uUse > .5 ? uColor : vC), light = mix(uShade, uLit, min(smoothstep(.02, .045, dot(n, normalize(uSun))), sunlight(n)));
  for (int i = 0; i < 4; i++) { vec3 w = uLamp[i].xyz - vP; float k = length(w), f = clamp(1. - k / max(uLamp[i].w, .001), 0., 1.); light += uLampC[i].rgb * f * f * smoothstep(-.05, .12, dot(n, w / max(k, .001))); }
  float rim = uRim * smoothstep(.62, .80, 1. - max(dot(n, normalize(uEye - vP)), 0.)) * smoothstep(-.25, .25, n.z);
  gl_FragColor = vec4(mix(out_((uGlow > 0. ? c * uGlow : c * light + (c * .5 + .5) * rim) * uTint), uFog, fog), uFade);
}`;
const srgb = c => new THREE.Color().setStyle(c, THREE.LinearSRGBColorSpace);        // the shader does the colour maths itself
export function toon(color) { return new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, side: THREE.DoubleSide, uniforms: { ...shared, uInk: { value: 0 }, uLift: { value: 0 }, uGlow: { value: 0 }, uFade: { value: 1 }, uUse: { value: color ? 1 : 0 }, uColor: { value: srgb(color || WHITE) } } }); }
const inkMat = w => new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, side: THREE.BackSide, uniforms: { ...shared, uInk: { value: w }, uGlow: { value: 0 }, uFade: { value: 1 }, uUse: { value: 1 }, uColor: { value: srgb(INK) } } });
export const flat = (color, alpha = 1) => new THREE.MeshBasicMaterial({ color, transparent: true, opacity: alpha, depthWrite: false, side: THREE.DoubleSide });
/** Ink outline around a mesh, width in metres. Works on any three.js geometry. */
export function outline(m, width = .008) {
  const g = m.geometry; if (width <= 0) return m; if (!g.attributes._smooth) g.setAttribute('_smooth', smoothNormals(g)); if (!g.attributes.color) g.setAttribute('color', new THREE.BufferAttribute(new Uint8Array(g.attributes.position.count * 4).fill(255), 4, true));
  const k = m.isSkinnedMesh ? new THREE.SkinnedMesh(g, inkMat(width)) : new THREE.Mesh(g, inkMat(width / m.scale.x)); if (m.isSkinnedMesh) { k.bind(m.skeleton, m.bindMatrix); k.frustumCulled = false; }
  k.userData.ink = true; m.add(k); return m;
}
function smoothNormals(g) {
  const p = g.attributes.position, n = g.attributes.normal, sum = new Map(), id = i => `${p.getX(i).toFixed(4)},${p.getY(i).toFixed(4)},${p.getZ(i).toFixed(4)}`, out = new Float32Array(p.count * 3);
  for (let i = 0; i < p.count; i++) { const k = id(i), v = sum.get(k) || sum.set(k, new V3()).get(k); v.x += n.getX(i); v.y += n.getY(i); v.z += n.getZ(i); }
  for (let i = 0; i < p.count; i++) sum.get(id(i)).clone().normalize().toArray(out, i * 3); return new THREE.BufferAttribute(out, 3);
}
const flatten = (o, a = []) => { o.traverse(x => a.push(x)); return a; };
/** colour(hero, 'Jacket', '#4C8DF0') changes one part; colour(prop, '#FF8800') paints everything */
export function colour(o, nameOrColor, next) { for (const x of flatten(o)) if (x.material?.uniforms && !x.userData.ink && (!next || x.name.split('.')[0] === nameOrColor || x.userData.part === nameOrColor)) { x.material.uniforms.uUse.value = 1; x.material.uniforms.uColor.value = srgb(next || nameOrColor); } }

/** repaint(robot, '#FFC93A') gives a model a new color but keeps its light and dark parts, its eyes and its screen */
export function repaint(o, color) {
  const [r, g, b] = srgb(color).toArray();
  for (const x of flatten(o)) {
    const old = x.geometry?.attributes.color; if (!old || !x.material?.uniforms || x.userData.ink) continue; const c = old.clone(); x.geometry = x.geometry.clone(); x.geometry.setAttribute('color', c);
    for (let i = 0; i < c.count; i++) { const R = c.getX(i), G = c.getY(i), B = c.getZ(i), m = (R + G + B) / 3, k = Math.min(1, m * 1.25); if (m > .3 && B - R < .3) c.setXYZ(i, k * r, k * g, k * b); }
  }
}
/** sky('day' | 'dusk' | 'night' | 'studio' | 'deep' | 'paper'), with a second: the sky changes then */
export function sky(name = 'day', t) { put(S.sky, t ?? 0, SKIES[name].flatMap(c => new THREE.Color(c).toArray())); if (t === undefined) tint(TINTS[name], 0); }
export function tint(color, t = 0) { put(S.tint, t, typeof color === 'string' ? new THREE.Color(color).toArray() : [...color]); }

// ───────── light (browser way only)
const rgb = c => typeof c === 'string' ? srgb(c).toArray() : [...c];
/** Real shadows and light. light() alone looks good. With a second the colours and the sun move there: light({sun: [-1, -.3, .4], lit: '#FFD9A8'}, 5)
 *  sun: where it stands, seen from the scene. lit, shade: colour of the two sides ('#...' or [r, g, b], 1 = unchanged). fog: colour, fogAt: [near, far] in metres.
 *  bloom, rim, vignette (dark edges, off unless you ask): 0 to 1. range: metres around the picture centre that throw shadows; around: another centre, a point or an object. */
export function light({ sun, lit, shade, fog, ...rest } = {}, t = 0) {
  const L = S.light ??= { sun: [], lit: [], shade: [], fog: [], bloom: .2, vignette: 0, rim: .1, range: 5, fogAt: [12, 60] }; Object.assign(L, rest);
  for (const [k, v, first] of [['sun', sun, [-.45, -.62, .64]], ['lit', lit && rgb(lit), [1, 1, 1]], ['shade', shade && rgb(shade), [.50, .54, .70]], ['fog', fog && rgb(fog)]]) if (v) put(L[k], t, v); else if (first && !L[k].length) put(L[k], 0, first);
}
/** A lamp, up to four: lamp([0, -1, 2], '#FFB45A', 3). Its scale is its power, so key(o, 'scale', t, 0.001) switches it off */
export function lamp(at_, color = '#FFD9A0', radius = 3, power = .6) { if (S.lamps.length === LAMPS) throw Error('Four lamps are the most.'); const o = wrap('lamp', at_, 0, power); o.userData.lamp = { c: srgb(color), radius }; root3.add(o); S.lamps.push(o); return o; }
/** Shines by itself, not touched by shadow: glow(ball(.2, {color: '#FFE38A'})) */
export function glow(o, power = 1.2) { for (const x of flatten(o)) if (x.material?.uniforms && !x.userData.ink) x.material.uniforms.uGlow.value = power; return o; }
const MAP = 3072; let map, depth, sunCam, small, soft;
function setLight(t) {
  const u = shared, L = S.light; u.uEye.value.copy(cam.position);
  S.lamps.forEach((o, i) => { const { c, radius } = o.userData.lamp, k = o.visible ? o.scale.x : 0; u.uLamp.value[i].set(...o.getWorldPosition(new V3()), radius); u.uLampC.value[i].set(c.r * k, c.g * k, c.b * k, 1); });
  if (!L) return; u.uSun.value.set(...at(L.sun, t)); u.uLit.value.set(...at(L.lit, t)); u.uShade.value.set(...at(L.shade, t)); u.uRim.value = L.rim; if (L.fog.length) { u.uFog.value.set(...at(L.fog, t)); u.uFogAt.value.set(...L.fogAt); }
  map ??= new THREE.WebGLRenderTarget(MAP, MAP, { type: THREE.FloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); depth ??= new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: 'void main() { gl_FragColor = vec4(gl_FragCoord.z, 0., 0., 1.); }', side: THREE.DoubleSide, uniforms: { uInk: { value: 0 } } });
  const R = L.range, c = L.around?.isObject3D ? L.around.getWorldPosition(new V3()) : L.around ? v3(L.around) : cam.position.clone().add(cam.getWorldDirection(new V3()).multiplyScalar(R * .9)); sunCam ??= new THREE.OrthographicCamera(); Object.assign(sunCam, { left: -R, right: R, top: R, bottom: -R, near: 1, far: 80 }); sunCam.up.set(0, 0, 1);
  sunCam.position.copy(c).addScaledVector(u.uSun.value.clone().normalize(), 40); sunCam.lookAt(c); sunCam.updateProjectionMatrix(); sunCam.updateMatrixWorld(true);
  const off = flatten(root3).filter(o => o.isMesh && o.visible && (o.userData.ink || o.material.transparent)); for (const o of off) o.visible = false;         // outlines, glass and flat effects throw no shadow
  u.uShadow.value = 0; u.uMap.value = null; root3.overrideMaterial = depth; gl.setRenderTarget(map); gl.setClearColor(0xffffff, 1); gl.clear(); gl.render(root3, sunCam); gl.setRenderTarget(null); gl.setClearColor(0, 0); root3.overrideMaterial = null; for (const o of off) o.visible = true;
  u.uMap.value = map.texture; u.uMapAt.value.multiplyMatrices(sunCam.projectionMatrix, sunCam.matrixWorldInverse); u.uShadow.value = 1;
}
function finishPicture(c, W, H) {
  const { bloom, vignette } = S.light, w = Math.round(W / 4), h = Math.round(H / 4), m = 24;
  if (bloom) {                                                                 // the picture, small and blurred, on top of itself. The margin m keeps the edges as bright as the middle
    small ??= Object.assign(document.createElement('canvas'), { width: w + 2 * m, height: h + 2 * m }); const s = small.getContext('2d'); s.drawImage(view, 0, 0, small.width, small.height); s.drawImage(view, m, m, w, h);
    soft ??= Object.assign(document.createElement('canvas'), { width: w, height: h }); const b = soft.getContext('2d'); b.globalCompositeOperation = 'copy'; b.filter = 'brightness(.92) contrast(1.9) blur(7px)'; b.drawImage(small, -m, -m);
    c.save(); c.globalCompositeOperation = 'screen'; c.globalAlpha = bloom; c.drawImage(soft, 0, 0, W, H); c.restore();
  }
  if (vignette) { const d = Math.max(W, H) / 1.78, g = c.createRadialGradient(W / 2, H / 2, d * .45, W / 2, H / 2, d * 1.08); g.addColorStop(0, 'rgba(8,10,30,0)'); g.addColorStop(1, `rgba(8,10,30,${vignette})`); c.fillStyle = g; c.fillRect(0, 0, W, H); }
}

// ───────── models
const HOME = new URL('../../', import.meta.url).href;          // the kit's folder, also when it lies in a folder of a website
const read = (id, kind) => files[id] ??= fetch(`${HOME}models/${kind}/${id}.glb.gz`).then(x => { if (!x.ok) throw Error(`models/${kind}/${id}.glb.gz is missing`); return x.arrayBuffer(); }).then(b => new DataView(b).getUint16(0) === 0x1f8b ? new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : b), open = async (id, kind) => (await loader.parseAsync((await read(id, kind)).slice(0), '')).scene.children[0];
const root3 = new THREE.Scene(), loader = new THREE.GLTFLoader(), files = {}; root3.rotation.set(0, 0, 0);
const wrap = (name, at_ = [0, 0, 0], turn_ = 0, size = 1) => { const r = new THREE.Group(); r.name = name; r.rotation.order = 'ZYX'; r.position.set(...vec(at_)); r.rotation.z = turn_ * rad; r.scale.setScalar(size); return r; };
/** Bring a model: const hero = await use('hero', {at: [0, 0, 0], turn: 30, size: 1}). Parts that move: part(cup, 'mug') */
export async function use(id, { at: at_ = [0, 0, 0], turn: turn_ = 0, size = 1, shadow } = {}) {
  const m = EP.models.find(x => x.id === id), r = wrap(id, at_, turn_, size); let box = .3;
  if (m?.js) { const made = await (await import(`${HOME}models/${m.kind}/${id}.js`)).default(); r.add(made); }                 // a model made only with code
  else if (m) {
    const person = PEOPLE.includes(id), figure = await open(id, m.kind), top = person ? rigPerson(figure, await open('hero', 'characters'), id, toon) : figure, rig = top.userData.joints ? top.userData : null; top.rotation.set(0, 0, 0); r.add(top);
    for (const x of flatten(top)) { if (x.isMesh) { x.material = x.userData.material || toon(); delete x.userData.material; x.frustumCulled = false; } } if (person) layerFace(top);
    top.updateMatrixWorld(true); for (const x of flatten(top)) if (x.isMesh) { const w = (x.userData.ink || 0) * .85; x.userData.ink = false; outline(x, w); }
    if (rig) { const bones = rig.joints.map(n => flatten(top).find(o => o.isBone && o.name === THREE.PropertyBinding.sanitizeNodeName(n))); r.userData.rig = { joints: rig.joints, bones, rest: bones.map(b => b.quaternion.clone()), poses: rig.poses, moves: [], face: [], extra: [], mesh: flatten(top).filter(o => o.morphTargetDictionary), eyes: flatten(top).filter(o => /^(White|Rim)$/.test(o.name)) }; pose(r, 0, 'idle', 0); face(r, 0, 'neutral'); }
    for (const x of flatten(top)) { x.rotation.order = 'ZYX'; } const b = new THREE.Box3().setFromObject(top); box = Math.max(Math.abs(b.min.x), Math.abs(b.max.x));
  } else throw Error(`No model "${id}". See MODELS.md or make it with the make-model skill.`);
  root3.add(r); if (shadow ?? m.kind === 'characters') { const o = new THREE.Mesh(new THREE.CircleGeometry(r.userData.rig ? .34 : clamp(box * .62, .12, .42), 48), flat('#1A2238', .28)); o.scale.y = .6; o.position.z = r.position.z + .012; root3.add(o); r.userData.blob = o; S.tick.push(() => { o.position.x = r.position.x; o.position.y = r.position.y; }); }
  return r;
}
export function part(o, name) { const x = flatten(o).find(x => x !== o && x.name === name); if (!x) throw Error(`${o.name} has no part "${name}": ` + flatten(o).map(x => x.name).filter(Boolean).join(', ')); return x; }

// ───────── moving
export function move(o, t0, t1, to, { start, how } = {}) { key(o, 'location', t0, start || now(o, 'location', t0), how); key(o, 'location', t1, to); }
/** turn(o, t0, t1, degrees, axis): axis 0 = x, 1 = y, 2 = z (standing up) */
export function turn(o, t0, t1, degrees, axis = 2) { const a = now(o, 'rotation', t0); key(o, 'rotation', t0, a); const b = [...a]; b[axis] = degrees; key(o, 'rotation', t1, b); }
export function squash(o, t, amount = .2, dur = .3) { const s = o.userData.size0 ??= o.scale.toArray(); for (const [q, k] of [[0, 0], [.25, amount], [.6, -amount * .45], [1, 0]]) key(o, 'scale', t + q * dur, [s[0] * (1 + k * .6), s[1] * (1 + k * .6), s[2] * (1 - k)]); }
export function hop(o, t, height = .25, times = 1, dur = .42) { for (let i = 0; i < times; i++) { const a = t + i * dur, p = now(o, 'location', a); key(o, 'location', a, p); key(o, 'location', a + dur * .45, [p[0], p[1], p[2] + height]); key(o, 'location', a + dur * .9, p); squash(o, a + dur * .9, .10); } }
export function popIn(o, t, dur = .35, sound = 'pop') { const s = o.userData.size0 ??= o.scale.toArray(); show(o, t); for (const [q, k] of [[0, .01], [.55, 1.16], [.8, .95], [1, 1]]) key(o, 'scale', t + q * dur, s.map(x => x * k)); if (sound) sfx(t, sound); }
export function hide(o, t, value = true) { const l = o.userData.hide ??= []; if (!l.length && t > 0) l.push([-1, !value]); l.push([t, value]); l.sort((a, b) => a[0] - b[0]); if (!S.hidden) { S.hidden = new Set(); } S.hidden.add(o); }
export const show = (o, t) => hide(o, t, false);
export function idle(o, t0, t1, amount = .012) { const s = o.userData.size0 ??= o.scale.toArray(); let k = 0; for (let t = t0; t < t1; t += .9) key(o, 'scale', t, [s[0], s[1], s[2] * (1 + amount * (k++ % 2))]); key(o, 'scale', t1, s); }
const span = (o, t0, t1) => S.tick.push(t => { o.visible = t >= t0 - 1e-4 && t < t1; });

// ───────── hero, hoodie_kid, robot and the people
const rigOf = o => { if (!o.userData.rig) throw Error(`${o.name} has no poses. hero, hoodie_kid, robot and the people in MODELS.md do.`); return o.userData.rig; };
/** Take a pose at second t, moving from the last one during `blend` seconds. Poses are listed in MODELS.md */
export function pose(o, t, name, blend = .22, mirror = false) { const r = rigOf(o), k = name + (mirror ? '~' : ''); if (!r.poses[k]) throw Error(`No pose "${name}". Poses: ` + Object.keys(r.poses).filter(x => !x.endsWith('~')).join(', ')); r.moves.push({ t, blend, pose: r.poses[k] }); r.moves.sort((a, b) => a.t - b.t); }
/** Turn only the head, in degrees: side > 0 is its own left, up > 0 looks up. A later pose() resets it */
export function look(o, t, side = 0, up = 0, blend = .2) { const r = rigOf(o); r.moves.push({ t, blend, side, up }); r.moves.sort((a, b) => a.t - b.t); }
export function walk(o, t0, t1, to, step = .34, carry = false) {
  const a = now(o, 'location', t0), b = vec(to), ang = Math.atan2(b[0] - a[0], -(b[1] - a[1])) / rad, n = Math.max(2, Math.round((t1 - t0) / step)), r0 = now(o, 'rotation', t0)[2], d = (t1 - t0) / n;
  turn(o, t0 - .15, t0 + .1, ang); key(o, 'location', t0, a, 'LINEAR'); key(o, 'location', t1, b); for (let i = 0; i < n; i++) { pose(o, t0 + (i + .5) * d, carry ? 'carry' : 'walk', i ? d * .98 : .15, !!(i % 2)); sfx(t0 + (i + .5) * d, 'step', .5); }
  pose(o, t1 + .15, carry ? 'hold_cup' : 'idle'); turn(o, t1, t1 + .25, r0);
}
export function face(o, t, name, blend = .09) { const r = rigOf(o); if (name !== 'neutral' && r.mesh[0].morphTargetDictionary[name] === undefined) throw Error(`No face "${name}". Faces: ` + FACES.join(', ')); r.face.push({ t, blend, name }); r.face.sort((a, b) => a.t - b.t); }
export function blink(o, ...times) { for (const t of times) rigOf(o).extra.push({ name: 'blink', keys: [[t - .07, 0], [t, 1], [t + .05, 1], [t + .12, 0]] }); }
/** Mouth moves on words: talk(robot, words('a5')) */
export function talk(o, list) { for (const [w, a, b] of list) { const n = Math.max(1, Math.round((b - a) / .13)), v = [...w.toUpperCase()].filter(c => 'AEIOU'.includes(c)); if (!v.length) v.push('A'); for (let i = 0; i < n; i++) { const c = a + (i + .5) * (b - a) / n; rigOf(o).extra.push({ name: 'talk_' + { A: 'A', E: 'E', I: 'E', O: 'O', U: 'O' }[v[Math.min(i, v.length - 1)]], keys: [[c - .07, 0], [c, .9], [c + .07, 0]] }); } } }
const qa = new Quat(), qb = new Quat(), qc = new Quat();
function setRig(o, t) {
  const r = o.userData.rig, h = r.joints.indexOf('head'), first = r.moves.find(m => m.pose).pose, q = [], p = []; let last = first;
  for (let i = 0; i < r.joints.length; i++) { q[i] = new Quat().fromArray(first, i * 7); p[i] = new V3().fromArray(first, i * 7 + 4); }
  for (const m of r.moves) {
    const u = m.blend ? smooth(clamp((t - m.t + m.blend) / m.blend)) : +(t >= m.t); if (t < m.t - m.blend) continue;
    if (m.pose) { last = m.pose; if (u > 0) for (let i = 0; i < r.joints.length; i++) { q[i].slerp(qa.fromArray(last, i * 7), u); p[i].lerp(new V3().fromArray(last, i * 7 + 4), u); } }
    else { qb.setFromAxisAngle(new V3(0, 0, 1), m.side * rad).multiply(qc.setFromAxisAngle(new V3(1, 0, 0), -m.up * rad)); const w = r.restWorld ??= restWorld(r, h); q[h].slerp(w.up.clone().invert().multiply(qb).multiply(w.up).multiply(qa.fromArray(last, h * 7)), u); }
  }
  r.bones.forEach((b, i) => { b.quaternion.copy(q[i]); b.position.copy(p[i]); });
  const W = {}; for (const e of r.face) { const u = e.blend && e.t > 0 ? clamp((t - e.t + e.blend) / e.blend) : +(t >= e.t); if (u <= 0) continue; for (const k in W) W[k] *= 1 - u; W[e.name] = (W[e.name] || 0) + u; }
  for (const e of r.extra) { const k = e.keys; if (t < k[0][0] || t > k.at(-1)[0]) continue; let i = 0; while (i < k.length - 2 && k[i + 1][0] < t) i++; W[e.name] = Math.max(W[e.name] || 0, lerp(k[i][1], k[i + 1][1], smooth(clamp((t - k[i][0]) / (k[i + 1][0] - k[i][0]))))); }
  for (const m of r.eyes) m.visible = (W.happy || 0) + (W.blink || 0) < .45;           // closed eyes show no white
  for (const m of r.mesh) for (const k in m.morphTargetDictionary) { m.morphTargetInfluences[m.morphTargetDictionary[k]] = W[k] || 0; for (const c of m.children) if (c.morphTargetInfluences) c.morphTargetInfluences[m.morphTargetDictionary[k]] = W[k] || 0; }
}
function restWorld(r, h) { const up = new Quat(); for (let b = r.bones[h].parent; b?.isBone; b = b.parent) up.premultiply(r.rest[r.bones.indexOf(b)]); return { up }; }
/** From t0 to t1 a hand or foot stays at a place, whatever the pose does: reach(kofi, 'hand.R', 1, 3, cup). Limbs: hand.L, hand.R, foot.L, foot.R (its own left and right).
 *  to: a point, an object (moves with it, `at` metres beside its centre), or a function of time. It gets there at t0, `blend` seconds after it leaves the pose. */
export function reach(o, limb, t0, t1, to, { at: at_ = [0, 0, 0], blend = .25 } = {}) { rigOf(o); if (!/^(hand|foot)\.[LR]$/.test(limb)) throw Error(`No limb "${limb}". Use hand.L, hand.R, foot.L or foot.R`); S.reach.push({ o, limb, t0, t1, to, at: v3(at_), blend }); }
const place = o => o.getWorldPosition(new V3());
function spin(bone, q) { const up = bone.parent.getWorldQuaternion(new Quat()), own = bone.getWorldQuaternion(new Quat()); bone.quaternion.copy(up.invert().multiply(q).multiply(own)); bone.updateMatrixWorld(true); }
function setReach({ o, limb, t0, t1, to, at: beside, blend }, t) {
  const w = smooth(clamp((t - t0 + blend) / blend)) * (1 - smooth(clamp((t - t1) / blend))); if (!(w > 0) || !o.visible) return; const r = rigOf(o), [kind, side] = limb.split('.'), hand = kind === 'hand', [A, B, C] = (hand ? ['upper_arm', 'forearm', 'middle1'] : ['thigh', 'shin', 'foot']).map(n => r.bones[r.joints.indexOf(`${n}.${side}`)]);
  const foot = C.getWorldQuaternion(new Quat()), a = place(A), b = place(B), c = place(C), goal = c.clone().lerp((to.isObject3D ? place(to) : v3(typeof to === 'function' ? to(t) : to)).add(beside), w), l1 = a.distanceTo(b), l2 = b.distanceTo(c), d = clamp(a.distanceTo(goal), Math.abs(l1 - l2) + .02, l1 + l2 - .004);
  const axis = b.clone().sub(a).cross(c.clone().sub(a)); if (axis.length() < 1e-4) axis.set(1, 0, 0).applyQuaternion(o.quaternion); axis.normalize();
  spin(B, new Quat().setFromAxisAngle(axis, a.clone().sub(b).angleTo(c.clone().sub(b)) - Math.acos(clamp((l1 * l1 + l2 * l2 - d * d) / (2 * l1 * l2), -1, 1))));          // bend the elbow or knee until the length fits
  spin(A, new Quat().setFromUnitVectors(place(C).sub(a).normalize(), goal.clone().sub(a).normalize()));                                                                  // then turn the whole limb to the place
  if (!hand) { C.quaternion.copy(C.parent.getWorldQuaternion(new Quat()).invert().multiply(foot)); C.updateMatrixWorld(true); }                                                  // the sole stays flat
}
/** From t0 to t1 the prop stays in the hands ('both', 'L' or 'R'). Tilt it with turn(prop, t0, t1, degrees, 0) */
export function hold(prop, o, t0, t1, { hand = 'both', at: at_ = [0, 0, 0] } = {}) { S.holds.push({ prop, o, t0, t1, hand, at: v3(at_) }); }
function handPoint(h) { const r = rigOf(h.o), s = h.hand === 'both' ? ['L', 'R'] : [h.hand], w = new V3(); for (const x of s) w.add(r.bones[r.joints.indexOf('middle1.' + x)].getWorldPosition(new V3())); w.divideScalar(s.length); return w.add(h.at.clone().transformDirection(h.o.matrixWorld).multiplyScalar(h.at.length() * h.o.scale.x)); }

// ───────── camera and screen
/** One camera shot: shot(t0, t1, eye, look, {toEye, toLook, lens, toLens, whip}). It always drifts a little. */
export function shot(t0, t1, eye, look_, { toEye, toLook, lens = 35, toLens, whip = false } = {}) { const e = v3(eye), l = v3(look_); S.shots.push({ t0, t1, e, l, e2: toEye ? v3(toEye) : e.clone().lerp(l, .07), l2: toLook ? v3(toLook) : l, z: lens, z2: toLens || lens, whip }); if (whip) sfx(Math.max(0, t0 - .05), 'whoosh', .7); }
export function shake(t, power = .12, dur = .45) { S.shakes.push([t, power, dur]); }
const cam = new THREE.PerspectiveCamera(40, 16 / 9, .04, 900); cam.up.set(0, 0, 1);
function setCamera(t) {
  const sh = S.shots; let s = sh[0]; for (const x of sh) if (x.t0 <= t + 1e-4) s = x; const u = smooth(clamp((t - s.t0) / Math.max(.01, s.t1 - s.t0))), e = s.e.clone().lerp(s.e2, u), l = s.l.clone().lerp(s.l2, u);
  if (s.whip && t - s.t0 < .22) l.add(l.clone().sub(e).cross(new V3(0, 0, 1)).multiplyScalar((1 - (t - s.t0) / .22) ** 3 * 1.3));
  for (const [a, p, d] of S.shakes) if (a <= t && t < a + d) { const k = p * (1 - (t - a) / d) ** 2; e.add(new V3(Math.sin(t * 91) * k * .5, 0, Math.sin(t * 73 + 1) * k)); l.add(new V3(Math.sin(t * 83 + 2) * k * .5, 0, Math.sin(t * 67) * k)); }
  const [w, h] = EP.size, z = lerp(s.z, s.z2, u); cam.aspect = w / h; cam.fov = 2 * Math.atan(18 * h / Math.max(w, h) / z) / rad; cam.updateProjectionMatrix(); cam.position.copy(e); cam.lookAt(l); cam.updateMatrixWorld(true); for (const o of S.facing || []) { o.quaternion.copy(cam.quaternion); o.updateMatrixWorld(); }
}
// Things on the screen: x and y from -1 to 1, sizes as a part of the picture height. draw(ctx, t) gets a canvas moved to that place.
let view, ctx, gl;
function hud(t0, t1, x, y, draw, target) { S.hud.push({ t0, t1, x, y, draw, target }); }
const pop = u => u < .08 ? lerp(.7, 1.08, u / .08) : u < .15 ? lerp(1.08, 1, (u - .08) / .07) : 1;
function letters(c, body, x, y, size, color, align = 'center') { c.font = `700 ${size}px Inter`; c.textAlign = align; c.textBaseline = 'middle'; c.lineJoin = 'round'; c.letterSpacing = `${-size * .02}px`; c.lineWidth = size * .2; c.strokeStyle = INK; c.strokeText(body, x, y); c.fillStyle = color; c.fillText(body, x, y); }
export function text(t0, t1, body, { x = 0, y = 0, size = .1, color = WHITE } = {}) { hud(t0, t1, x, y, (c, t, H) => { c.scale(pop(t - t0), pop(t - t0)); letters(c, body, 0, 0, size * H, color); }); }
/** ALL CAPS words; words in `hot` get the colour. Two to four words at a time read best. */
export function caption(t0, t1, body, { hot = '', color = YELLOW, y = EP.size[1] > EP.size[0] ? -.42 : -.70, size = .10 } = {}) {
  const clean = w => w.replace(/^[.,!?]+|[.,!?]+$/g, ''), H0 = new Set(hot.toUpperCase().split(/\s+/).map(clean)), W = body.toUpperCase().split(' ');
  hud(t0, t1, 0, y, (c, t, H, w) => { let s = size * (EP.size[1] > EP.size[0] ? 1.25 : 1) * H * .98; c.font = `700 ${s}px Inter`; c.letterSpacing = `${-s * .02}px`; const full = c.measureText(W.join(' ')).width; s *= Math.min(1, w * (EP.size[1] > EP.size[0] ? .74 : .86) / full); c.font = `700 ${s}px Inter`; c.letterSpacing = `${-s * .02}px`; c.scale(pop(t - t0), pop(t - t0)); let x = -c.measureText(W.join(' ')).width / 2; for (const k of W) { letters(c, k, x, 0, s, H0.has(clean(k)) ? color : WHITE, 'left'); x += c.measureText(k + ' ').width; } });
}
/** Word-synced captions: captions(words('a1'), {hot: 'coffee'}) */
export function captions(list, { per = 3, ...k } = {}) { const stop = w => '.!?,:'.includes(w[0].at(-1)); let i = 0; while (i < list.length) { let n = i + 1; while (n < list.length && n - i < per && !stop(list[n - 1])) n++; if (n === list.length - 1 && !stop(list[n - 1])) n++; caption(list[i][1], n < list.length ? list[n][1] : Math.min(list[n - 1][2] + .35, ...Object.values(EP.timing).map(l => l.start).filter(x => x >= list[n - 1][2] - .01)), list.slice(i, n).map(w => w[0]).join(' '), k); i = n; } }

// ───────── effects
export function sfx(t, name, volume = 1) { SFX.push([Math.round(Math.max(0, t) * 1000) / 1000, name, volume]); }
export function flash(t, dur = .12, color = WHITE, power = .85) { hud(t - .04, t + dur, 0, 0, (c, x, H, w) => { c.globalAlpha = power * (x < t ? (x - t + .04) / .04 : 1 - (x - t) / dur); c.fillStyle = color; c.fillRect(-w, -H, w * 2, H * 2); }); }
export function dust(t, at_ = [0, 0, 0], size = 1, n = 14, color = '#E9DCC3') {
  const r = dice(t * 100); for (let i = 0; i < n; i++) { const a = i * TAU / n + r(-.15, .15), s = r(.16, .30) * size, d = r(.9, 1.5) * size, end_ = r(.6, .85), up = r(0, .25) * Math.min(1, size), o = outline(ball(s, { color, seg: 16 }), .012 * size), A = v3(at_);
    key(o, 'location', t, A.clone().add(new V3(Math.cos(a) * .2 * size, Math.sin(a) * .15 * size, s * .5))); key(o, 'location', t + .5, A.clone().add(new V3(Math.cos(a) * d, Math.sin(a) * d * .8, s * .9 + up))); key(o, 'scale', t, .2); key(o, 'scale', t + .14, 1); key(o, 'scale', t + end_, .01); span(o, t, t + end_); }
}
export function debris(t, at_ = [0, 0, 0], size = 1, n = 10, color = '#6B7183') {
  const r = dice(t * 77); for (let i = 0; i < n; i++) { const s = r(.05, .13) * size, o = outline(block([s, s, s], { color, bevel: .1 * s }), .008 * Math.min(1, size * 2)), a = r(0, TAU), d = r(.6, 1.8) * size, h = r(.6, 1.5) * size, T_ = r(.55, .85), sx = r(4, 9), sy = r(4, 9), A = v3(at_);
    S.tick.push(x => { const u = clamp((x - t) / T_); o.visible = x >= t && x < t + T_ + .5; o.position.set(A.x + Math.cos(a) * d * u, A.y + Math.sin(a) * d * u, A.z + s / 2 + 4 * h * u * (1 - u)); o.rotation.set(sx * u, sy * u, 0); }); }
}
/** Rings that run outwards: flat on the ground, or with facing = true turned to the camera */
export function shockwave(t, at_ = [0, 0, 0], size = 3, dur = .55, color = WHITE, rings = 2, facing = false) { for (let i = 0; i < rings; i++) { const m = flat(color, .9), o = new THREE.Mesh(new THREE.RingGeometry(.86, 1, 64), m), a = t + i * (facing ? .16 : .09); if (facing) (S.facing ??= []).push(o); root3.add(o); o.position.set(...vec(at_)); o.position.z += .03 + i * .01; S.tick.push(x => { const u = (x - a) / dur; o.visible = u >= 0 && u < 1; o.scale.setScalar(lerp(.1, size, 1 - (1 - clamp(u)) ** 2)); m.opacity = .9 * (1 - smooth(clamp(u))); }); } }
export function speedLines(t0, t1, color = WHITE, n = 34, inner = .42) { hud(t0, t1, 0, 0, (c, t, H) => { const r = dice(1 + Math.floor((t - t0) * 15 + .01) % 4 * 97 + t0 * 50), asp = Math.sqrt(EP.size[0] / EP.size[1]); c.fillStyle = color; c.globalAlpha = .8; for (let i = 0; i < n; i++) { const a = r(0, TAU), w = r(.008, .028) * H, q = inner * r(.9, 1.35) * H, x = Math.cos(a) * asp, y = Math.sin(a), k = Math.hypot(x, y); c.beginPath(); c.moveTo(x * q, y * q); c.lineTo(x * 1.6 * H - y / k * w, y * 1.6 * H + x / k * w); c.lineTo(x * 1.6 * H + y / k * w, y * 1.6 * H - x / k * w); c.fill(); } }); }
/** Circle around a model, which it follows: focusRing(1, 2, donut); or around a place: focusRing(1, 2, [.3, .1]) */
export function focusRing(t0, t1, target, { r = .12, color = YELLOW } = {}) { const xy = Array.isArray(target) ? target : [0, 0]; hud(t0, t1, xy[0], xy[1], (c, t, H) => { const u = t - t0, k = u < .18 ? lerp(2.2, .92, smooth(u / .18)) : u < .28 ? lerp(.92, 1, (u - .18) / .1) : 1 + .035 * (1 - Math.cos((u - .28) * 10)); c.beginPath(); c.arc(0, 0, r * H * k * .94, 0, TAU); c.lineWidth = r * H * .12; c.strokeStyle = color; c.stroke(); }, Array.isArray(target) ? null : target); sfx(t0, 'tick'); }
/** Bouncing arrow whose tip is at x, y; angle 0 points right, 90 up */
export function arrow(t0, t1, x, y, { angle = 0, size = .2, color = RED } = {}) { hud(t0, t1, x, y, (c, t, H) => { c.rotate(-angle * rad); c.translate(-size * H * .25 * (.5 - .5 * Math.cos((t - t0) * TAU * 2)), 0); c.scale(size * H, size * H); c.beginPath(); for (const [a, b] of [[0, 0], [-.42, .34], [-.42, .13], [-1, .13], [-1, -.13], [-.42, -.13], [-.42, -.34]]) c.lineTo(a, b); c.closePath(); c.lineWidth = .1; c.lineJoin = 'round'; c.strokeStyle = INK; c.stroke(); c.fillStyle = color; c.fill(); }); }
export function counter(t0, t1, from, to, { x = 0, y = .45, size = .16, color = YELLOW, form = v => Math.round(v).toLocaleString('en-US'), hold: rest = 1 } = {}) { hud(t0, t1 + rest, x, y, (c, t, H) => letters(c, form(lerp(from, to, 1 - (1 - clamp((t - t0) / (t1 - t0))) ** 3)), 0, 0, size * H, color)); sfx(t1, 'ding', .6); }
export function gauge(t0, t1, value = 1, { x = -.86, y = 0, color = RED, height = .6, label = '' } = {}) { hud(t0, t1, x, y, (c, t, H) => { const w = .055 * H, h = height * H, g = .01 * H, v = lerp(.02, value, smooth(clamp((t - t0) / ((t1 - t0) * .7)))); c.fillStyle = INK; c.fillRect(-w / 2 - g, -h / 2 - g, w + 2 * g, h + 2 * g); c.fillStyle = '#3A4256'; c.fillRect(-w / 2, -h / 2, w, h); c.fillStyle = color; c.fillRect(-w / 2, h / 2 - h * v, w, h * v); if (label) letters(c, label.toUpperCase(), 0, -h / 2 - .05 * H, .035 * H, WHITE); }); }

// ───────── building models with code. Options: {color, at, rot (degrees), scale, line}
function shape(g, { color = WHITE, at: at_ = [0, 0, 0], rot = [0, 0, 0], scale = 1, line = 0 } = {}) { const m = new THREE.Mesh(g, toon(color)); g.setAttribute('color', new THREE.BufferAttribute(new Uint8Array(g.attributes.position.count * 4).fill(255), 4, true)); g.setAttribute('_smooth', smoothNormals(g)); m.rotation.order = 'ZYX'; m.position.set(...vec(at_)); m.rotation.set(...rot.map(d => d * rad)); m.scale.set(...vec(scale)); m.frustumCulled = false; root3.add(m); return line ? outline(m, line) : m; }
export const ball = (r = .5, k = {}) => shape(new THREE.SphereGeometry(r, k.seg || 32, (k.seg || 32) / 2).rotateX(Math.PI / 2), k);
export function block(size = [1, 1, 1], k = {}) { const b = Math.min(k.bevel ?? .03, Math.min(...size) * .45), [x, y, z] = size, s = new THREE.Shape(), w = x / 2 - b, h = y / 2 - b, c = b || 1e-5; s.moveTo(-w, -h - c); s.lineTo(w, -h - c); s.absarc(w, -h, c, -Math.PI / 2, 0); s.lineTo(w + c, h); s.absarc(w, h, c, 0, Math.PI / 2); s.lineTo(-w, h + c); s.absarc(-w, h, c, Math.PI / 2, Math.PI); s.lineTo(-w - c, -h); s.absarc(-w, -h, c, Math.PI, Math.PI * 1.5); if (!b) return shape(new THREE.BoxGeometry(x, y, z), k); const g = new THREE.ExtrudeGeometry(s, { depth: z - 2 * b, bevelThickness: b, bevelSize: b * .999, bevelOffset: -b, bevelSegments: 3, curveSegments: 4 }); return shape(g.translate(0, 0, b - z / 2), k); }
export function tube(r = .3, height = 1, k = {}) { const r2 = k.r2 ?? r, b = Math.min(k.bevel ?? .02, height * .45, r * .45), pts = [[0, -height / 2], [r - b, -height / 2], [r, -height / 2 + b], [r2, height / 2 - b], [Math.max(r2 - b, 0), height / 2], [0, height / 2]].map(p => new THREE.Vector2(...p)); return shape(new THREE.LatheGeometry(pts, k.seg || 40).rotateX(Math.PI / 2), k); }
export const ring = (r = .5, thick = .18, k = {}) => shape(new THREE.TorusGeometry(r, thick, 24, k.seg || 64, TAU * (k.partOf ?? 1)), k);
export function group(name, ...objs) { const g = wrap(name); for (const o of objs.flat()) g.add(o); root3.add(g); return g; }
export function eyes({ at: at_ = [0, -.5, .3], gap = .16, r = .05, look: lk = [0, 0] } = {}) { return [-1, 1].flatMap(s => { const p = v3(at_).add(new V3(s * gap, 0, 0)); return [ball(r, { at: p, scale: [1, .45, 1.2], line: .006 }), ball(r * .5, { color: INK, at: p.clone().add(new V3(lk[0] * r, -r * .42, lk[1] * r)), scale: [1, .4, 1.2] })]; }); }

// ───────── the video
export async function load(slug, canvas) { const get = async u => { const r = await fetch(u); if (!r.ok) throw Error(`${u} is missing`); return r.json(); }; Object.assign(EP, await get(`/videos/${slug}/script.json`)); EP.models = await get('/models/index.json'); EP.timing = Object.fromEntries((await get(`/videos/${slug}/voice/timing.json`)).map(l => [l.id, l])); [canvas.width, canvas.height] = EP.size ??= [1920, 1080]; view = canvas; ctx = canvas.getContext('2d'); }
export function begin(name = 'day') { sky(name); }
export const words = line => EP.timing[line].words;
/** Second at which a line, or a word in it, is spoken. Hang everything on this. */
export function T(line, word) { const l = EP.timing[line]; if (!l) throw Error(`No line "${line}" in script.json`); if (!word) return l.start; const w = l.words.find(w => w[0].toLowerCase().replace(/^[.,!?:;"]+|[.,!?:;"]+$/g, '') === word.toLowerCase()); if (!w) throw Error(`Line ${line} has no word "${word}"`); return w[1]; }
export const end = line => EP.timing[line].end;
export async function finish(quality = 1) {
  if (!S.shots.length) throw Error('The scene has no shot(...).'); if (S.light) flatten(root3).forEach(o => { if (o.userData.blob) { o.userData.blob.removeFromParent(); delete o.userData.blob; } }); S.shots.sort((a, b) => a.t0 - b.t0); if (!S.sky.length) sky('day'); gl = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true }); gl.setClearColor(0, 0); gl.outputColorSpace = THREE.SRGBColorSpace; gl.setSize(EP.size[0] * quality, EP.size[1] * quality, false); S.all = flatten(root3); }
export function render(t) {
  t += 1e-5; for (const f of S.tick) f(t); for (const o of S.all) { setKeys(o, t); if (o.userData.rig) setRig(o, t); }
  for (const o of S.hidden || []) { let v = false; for (const [a, x] of o.userData.hide) if (a <= t + 1e-3) v = x; o.visible = !v; if (o.userData.blob) o.userData.blob.visible = !v; }
  root3.updateMatrixWorld(true); for (const x of S.reach) setReach(x, t); let last = new Map(); for (const h of S.holds) { if (t < h.t0 - 1e-3) continue; const b = last.get(h.prop); if (!b || h.t0 > b.t0) last.set(h.prop, h); }
  for (const [prop, h] of last) { let w; if (t <= h.t1) w = handPoint(h); else { const k = prop.userData.keys?.location?.some(x => x.t > h.t1 && x.t <= t); if (k) continue; w = h.rest ??= restPoint(h, t); } prop.position.copy(prop.parent.worldToLocal(w.clone())); }
  root3.updateMatrixWorld(true); setCamera(t); shared.uTint.value.setRGB(...at(S.tint, t)); setLight(t);
  const [W, H] = EP.size, c = ctx, s = at(S.sky, t), css = a => '#' + new THREE.Color(...a).getHexString(), g = c.createLinearGradient(0, 0, 0, H); const el = y => new V3(0, y, .5).unproject(cam).sub(cam.position).normalize().z; for (let i = 0; i <= 6; i++) { const u = clamp((el(1 - i / 3) + .05) / .6); g.addColorStop(i / 6, css([0, 1, 2].map(j => lerp(s[3 + j], s[j], u)))); }
  c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.fillStyle = g; c.fillRect(0, 0, W, H); gl.render(root3, cam); c.imageSmoothingQuality = 'high'; c.drawImage(gl.domElement, 0, 0, W, H); if (S.light) finishPicture(c, W, H);
  for (const h of S.hud) { if (t < h.t0 || t >= h.t1) continue; let { x, y } = h; if (h.target) { const p = h.target.getWorldPosition(new V3()).project(cam); x = p.x; y = p.y; } c.save(); c.translate((x + 1) / 2 * W, (1 - y) / 2 * H); h.draw(c, t, H, W); c.restore(); }
}
function restPoint(h, now_) { const at_ = t => { for (const o of S.all) if (o === h.o || h.o.parent === o) setKeys(o, t); setKeys(h.o, t); setRig(h.o, t); root3.updateMatrixWorld(true); for (const x of S.reach) if (x.o === h.o) setReach(x, t); }; at_(h.t1); const p = handPoint(h); at_(now_); return p; }

// ───────── one model on a stage, for the model page (index.html)
/** const v = viewer(canvas, models); await v.show('hero'); v.pose('wave'); v.face('happy'). Drag turns, wheel or pinch zooms */
export function viewer(canvas, models, views = {}) {
  EP.models = models; gl = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true }); gl.setClearColor(0, 0); const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const floor = new THREE.Mesh(new THREE.CircleGeometry(1, 72), flat('#000000', .09)), mid = new V3(), hands = new Map(); root3.add(floor);
  let o, m, call = 0, az = 25, el = 14, zoom = 1, far = 5, last = 0, spin = true, act = 'idle', stepAt = 0, seen = true, ready = false, t = 1, grow = 1, big = 1, low = 0;
  const r0 = () => o.userData.rig, drop = x => { x.removeFromParent(); for (const y of flatten(x)) if (y.isMesh) { y.geometry.dispose(); y.material.dispose(); } };
  function frame(ms) {
    requestAnimationFrame(frame); const dt = Math.min(.05, (ms - last) / 1000); last = ms; if (!seen || !o) return; t += dt; const W = canvas.clientWidth, H = canvas.clientHeight, k = Math.min(2, devicePixelRatio || 1); if (!W || !H) return;
    if (canvas.width !== Math.round(W * k) || canvas.height !== Math.round(H * k)) { gl.setPixelRatio(k); gl.setSize(W, H, false); }
    if (spin && !calm && !hands.size) az += dt * (m.kind === 'environments' ? Math.cos(t * .5) * 7 : r0() ? Math.cos(t * .8) * 24 : 22);
    const r = o.userData.rig; if (r) {
      if (act === 'walk' && t > stepAt) { stepAt = t + .34; pose(o, stepAt, 'walk', .33, r.odd = !r.odd); } if (t > (r.wink ??= t + 2)) { r.extra = []; blink(o, t + .1); r.wink = t + 2.5 + Math.random() * 2; }
      if (r.moves.length > 6) r.moves.splice(0, r.moves.length - 4); if (r.face.length > 6) r.face.splice(0, r.face.length - 4); setRig(o, t);
    }
    big += (grow - big) * Math.min(1, dt * 9); o.scale.set(big, big, big * (r && !calm ? 1 + .008 * Math.sin(t * 2.6) : 1)); o.position.z = low * (1 - big);           // the feet stay on the floor
    const a = az * rad, e = el * rad, d = far * zoom * Math.max(1, 1.15 / (W / H)); cam.aspect = W / H; cam.fov = 30; cam.near = d / 200; cam.far = d * 30; cam.updateProjectionMatrix();
    cam.position.set(mid.x + d * Math.sin(a) * Math.cos(e), mid.y - d * Math.cos(a) * Math.cos(e), mid.z + d * Math.sin(e)); cam.lookAt(mid); cam.updateMatrixWorld(true); shared.uEye.value.copy(cam.position); shared.uSun.value.set(-.45, -.62, .64).applyAxisAngle(new V3(0, 0, 1), a);
    root3.updateMatrixWorld(true); gl.render(root3, cam); ready = true;
  }
  let gap = 0; const two = () => { const [p, q] = [...hands.values()]; return Math.hypot(p.x - q.x, p.y - q.y); }, near = k => { zoom = clamp(zoom * k, .35, 2.2); };
  canvas.addEventListener('pointerdown', e => { canvas.setPointerCapture(e.pointerId); hands.set(e.pointerId, { x: e.clientX, y: e.clientY }); if (hands.size === 2) gap = two(); });
  canvas.addEventListener('pointermove', e => { const p = hands.get(e.pointerId); if (!p) return; const dx = e.clientX - p.x, dy = e.clientY - p.y; p.x = e.clientX; p.y = e.clientY; if (hands.size === 2) { const g = two(); near(gap / g); gap = g; } else { az -= dx * .45; el = clamp(el + dy * .3, -8, 80); spin = false; } });
  for (const n of ['pointerup', 'pointercancel']) canvas.addEventListener(n, e => hands.delete(e.pointerId));
  canvas.addEventListener('wheel', e => { if (!e.ctrlKey && !e.altKey) return; e.preventDefault(); near(Math.exp(e.deltaY * .004)); }, { passive: false });      // a plain wheel scrolls the page
  new IntersectionObserver(l => { seen = l.at(-1).isIntersecting; }).observe(canvas); requestAnimationFrame(frame);
  return {
    async show(id) {
      const mine = ++call, n = await use(id, { shadow: false }); if (mine !== call) { drop(n); return false; } if (o) drop(o); o = n; m = models.find(x => x.id === id); act = 'idle'; ready = false; grow = big = 1; if (o.userData.rig) { t = 3; setRig(o, t); } o.updateMatrixWorld(true);
      const b = new THREE.Box3().setFromObject(o), s = b.getSize(new V3()), place_ = m.kind === 'environments'; b.getCenter(mid); far = Math.max(s.length() * (place_ ? 1.5 : 1.9), .2); az = o.userData.rig ? 0 : 25; el = place_ ? 24 : 14; zoom = 1; spin = true; const w = views[id]; if (w) { mid.set(...w[1]); const q = v3(w[0]).sub(mid); far = q.length() * 1.15; az = Math.atan2(q.x, -q.y) / rad; el = Math.asin(q.z / q.length()) / rad; }
      low = b.min.z; floor.visible = !place_; floor.position.set(mid.x, mid.y, b.min.z - s.z * .004 - .002); floor.scale.set(Math.max(s.x, s.y) * .52, Math.max(s.x, s.y) * .52, 1); return !!o.userData.rig;
    },
    pose(name) { act = name; stepAt = 0; pose(o, t + .25, name, .25); }, face(name) { face(o, t + .12, name, .12); }, colour(name, c) { colour(o, name, c); }, size(k) { grow = k; }, get model() { return o; }, zoom: near, turn(d) { az += d; spin = false; }, spin() { spin = !spin; return spin; }, get ready() { return ready; }
  };
}
