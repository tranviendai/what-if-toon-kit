// Gives the people (boss, kofi, maya ...) the skeleton, the poses and the face of the hero.
// Their files hold one painted figure without bones. Here it is cut into its pieces: the painted face makes room for the hero's
// face, the clothes become the hero's clothes in the same colours, and every other point follows the nearest point of the hero.
import * as THREE from './three.js';
const { Vector3: V3 } = THREE, FACE = /^(Line|Tongue|Tear)/, done = {};
export const PEOPLE = 'boss doug friend_beanie friend_red girl kofi lin maya mom omar raj rosa tess'.split(' ');
const list = o => { const a = []; o.traverse(x => a.push(x)); return a; };

/** Points that hang together, as lists of point numbers */
function pieces(pos, index) {
  const n = pos.length / 3, up = [...Array(n).keys()], top = i => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; }, seen = new Map(), out = {};
  for (let i = 0; i < n; i++) { const k = [0, 1, 2].map(j => pos[i * 3 + j].toFixed(4)).join(); if (seen.has(k)) up[top(i)] = top(seen.get(k)); else seen.set(k, i); }
  for (let i = 0; i < index.length; i += 3) { up[top(index[i])] = top(index[i + 1]); up[top(index[i + 1])] = top(index[i + 2]); }
  for (let i = 0; i < n; i++) (out[top(i)] ??= []).push(i); return Object.values(out);
}

/** What each point belongs to: Person (stays), White and Rim (the eyes), '' (painted face or clothes: the hero's take over) */
function sortPieces(pos, index, color) {
  const kind = Array(pos.length / 3).fill('Person'), onHead = new Set(), clothes = {}; let mouth = null;
  for (const c of pieces(pos, index)) {
    const lo = [9, 9, 9], hi = [-9, -9, -9], count = {}; let light = 0, main = [1, 1, 1];
    for (const i of c) for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], pos[i * 3 + k]); hi[k] = Math.max(hi[k], pos[i * 3 + k]); }
    for (const i of c) { const q = [color.getX(i), color.getY(i), color.getZ(i)], sum = q[0] + q[1] + q[2]; if ((count[q] = (count[q] || 0) + 1) > c.length * .15 && sum > light) { light = sum; main = q; } }      // the brightest colour that is used a lot
    const wide = hi[0] - lo[0], high = hi[2] - lo[2], set = name => { for (const i of c) kind[i] = name; };
    if (lo[2] > 1.03 && hi[2] < 1.45 && hi[1] < -.2 && c.length < 90 && wide < .2) { set(high < .135 ? '' : light > 2.7 ? 'White' : 'Rim'); if (high < .135 && c.length > 55 && c.length < 70 && hi[2] < 1.16 && wide > .06) mouth = [(lo[2] + hi[2]) / 2, wide]; }
    else if (lo[2] > .25 && hi[2] < .97 && wide > .7) { clothes.Jacket = main; set(''); }
    else if (lo[2] > .05 && hi[2] < .55 && wide > .4 && wide < .6) { clothes.Trousers = main; set(''); }
    else if (hi[2] < .13) { clothes.Shoes = main; set(''); }
    if (lo[2] > .86 && high > .16) for (const i of c) onHead.add(i);
  }
  return { kind, onHead, clothes, mouth };
}

/** Bones and weights for every point: the head for all that sits on it, else the same as the nearest point of the hero */
function bind(pos, kind, onHead, meshes, joints) {
  const n = pos.length / 3, J = new Uint8Array(n * 4), W = new Float32Array(n * 4), head = joints.indexOf('head'), chest = joints.indexOf('chest'), near = [], v = new V3();
  for (const m of meshes) if (!FACE.test(m.name) && !/Scarf/.test(m.name)) { const p = m.geometry.attributes.position; m.skeleton.update(); for (let i = 0; i < p.count; i++) { m.applyBoneTransform(i, v.fromBufferAttribute(p, i)); near.push([v.x, v.y, v.z, m, i]); } }
  for (let i = 0; i < n; i++) {
    const [x, y, z] = [pos[i * 3], pos[i * 3 + 1], pos[i * 3 + 2]]; if (onHead.has(i) || kind[i] !== 'Person' || z > .97) { J[i * 4] = head; W[i * 4] = 1; continue; }
    let best = near[0], d = 9; for (const q of near) { const e = (q[0] - x) ** 2 + (q[1] - y) ** 2 + (q[2] - z) ** 2; if (e < d) { d = e; best = q; } }
    const { skinIndex, skinWeight } = best[3].geometry.attributes; for (let k = 0; k < 4; k++) { const j = skinIndex.getComponent(best[4], k); J[i * 4 + k] = joints[j].startsWith('scarf') ? chest : j; W[i * 4 + k] = skinWeight.getComponent(best[4], k); }
  }
  return [J, W];
}

/** The hero's mouth goes to the place and the width of the person's own mouth (below a moustache, above a beard) */
function moveMouth(m, [height, wide]) {
  const up = height - 1.0975, s = Math.min(1, wide / .126); if (Math.abs(up) < .004 && s > .97) return;
  const g = m.geometry = m.geometry.clone(), a = g.attributes.position, b = a.clone(), shapes = g.morphAttributes.position = g.morphAttributes.position.map(q => q.clone());
  for (let i = 0; i < a.count; i++) if (a.getZ(i) < 1.155) { b.setXYZ(i, a.getX(i) * s, a.getY(i) - .004, 1.0975 + (a.getZ(i) - 1.0975) * s + up); for (const q of shapes) q.setXYZ(i, q.getX(i) * s, q.getY(i), q.getZ(i) * s); }
  g.setAttribute('position', b);
}

/** figure: the painted person. hero: a fresh copy of the hero, which is changed into that person and returned */
export function rigPerson(figure, hero, id, toon) {
  hero.rotation.set(0, 0, 0); figure.rotation.set(0, 0, 0); const { joints, poses } = hero.userData, bones = joints.map(n => list(hero).find(o => o.isBone && o.name === THREE.PropertyBinding.sanitizeNodeName(n))), rest = bones.map(b => [b.quaternion.clone(), b.position.clone()]);
  bones.forEach((b, i) => { b.quaternion.fromArray(poses.idle, i * 7); b.position.fromArray(poses.idle, i * 7 + 4); }); hero.updateMatrixWorld(true); figure.updateMatrixWorld(true);        // the figures stand like the hero in `idle`
  const meshes = list(hero).filter(o => o.isSkinnedMesh), src = list(figure).find(o => o.isMesh), A = src.geometry.attributes, index = src.geometry.index.array, pos = new Float32Array(A.position.count * 3), v = new V3();
  for (let i = 0; i < A.position.count; i++) v.fromBufferAttribute(A.position, i).applyMatrix4(src.matrixWorld).toArray(pos, i * 3);
  const made = done[id] ??= (() => { const s = sortPieces(pos, index, A.color); return { ...s, skin: bind(pos, s.kind, s.onHead, meshes, joints) }; })(), skeleton = new THREE.Skeleton(bones);
  for (const name of ['Person', 'Rim', 'White']) {
    const g = new THREE.BufferGeometry(), ix = []; for (const a in A) g.setAttribute(a, A[a]); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('skinIndex', new THREE.BufferAttribute(made.skin[0], 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(made.skin[1], 4));
    for (let i = 0; i < index.length; i += 3) if (made.kind[index[i]] === name) ix.push(index[i], index[i + 1], index[i + 2]); g.setIndex(ix);
    const m = new THREE.SkinnedMesh(g); m.name = name; m.userData.ink = name === 'Person' ? .0085 : 0; hero.add(m); m.updateMatrixWorld(true); m.bind(skeleton, new THREE.Matrix4());
  }
  for (const m of meshes) {
    if (FACE.test(m.name)) { if (made.mouth) moveMouth(m, made.mouth); continue; }
    const c = made.clothes[m.name] || (m.name === 'Sole' && made.clothes.Shoes ? [.86, .88, .92] : null); if (!c) { m.removeFromParent(); continue; }
    m.userData.material = toon('#' + new THREE.Color(...c).getHexString(THREE.LinearSRGBColorSpace));
  }
  bones.forEach((b, i) => { b.quaternion.copy(rest[i][0]); b.position.copy(rest[i][1]); }); return hero;
}
/** Eye rim, eye white and pupil lie less than a millimetre apart. Drawn a few millimetres nearer to the camera in this order, they never flicker */
export function layerFace(top) { for (const x of list(top)) if (x.material?.uniforms) x.material.uniforms.uLift.value = FACE.test(x.name) ? .012 : x.name === 'White' ? .004 : 0; }
