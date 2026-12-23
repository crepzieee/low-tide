// Collision against the real model triangles. Each model gets one search tree, shared by all its copies.
import * as T from 'three';
import { MeshBVH } from 'three-mesh-bvh';
const V3 = T.Vector3, UP = new V3(0, 1, 0), DOWN = new V3(0, -1, 0);

export class Colliders {
  constructor(world) { this.w = world; this.trees = {}; this.items = []; this.poles = []; this.near = []; this.at = new V3(1e9, 0, 0); this.tp = new V3(); this.cp = new V3(); this.ray = new T.Ray(); this.box = new T.Box3(); this.seg = new T.Line3(); }
  tree(n) {
    if (this.trees[n]) return this.trees[n];
    const e = this.w.geo[n], q = e.g.attributes.position.array, c = e.g.attributes.position.count, p = new Float32Array(c * 3); for (let i = 0; i < c; i++) for (let k = 0; k < 3; k++) p[i * 3 + k] = e.lo[k] + q[i * 4 + k] / 65535 * e.sc;
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(p, 3)); g.setIndex(new T.BufferAttribute(e.g.index.array.slice(), 1)); return this.trees[n] = new MeshBVH(g, { targetLeafSize: 8 });
  }
  add(n, m, surf) {
    const e = this.w.geo[n], b = e.g.boundingSphere, c = b.center.clone().applyMatrix4(e.deq).applyMatrix4(m), s = m.getMaxScaleOnAxis(); const it = { n, m: m.clone(), i: m.clone().invert(), s, c, r: b.radius * e.sc * s, surf, on: true }; this.items.push(it); this.at.x = 1e9; return it;
  }
  pole(x, y, z, r, h) { this.poles.push({ x, y, z, r, h }); }
  /** Only models within reach of the player are tested. */
  refresh(p) { if (p.distanceToSquared(this.at) < 9) return; this.at.copy(p); this.near = this.items.filter(i => i.dyn || i.c.distanceTo(p) < i.r + 9); }

  /** First hit along a ray: {y, d, n, surf, p}. */
  cast(o, dir, far, list = this.near) {
    let best = null; for (const it of list) {
      if (!it.on) continue; const t = this.tp.copy(it.c).sub(o), along = t.dot(dir); if (along < -it.r || along > far + it.r || t.lengthSq() - along * along > it.r * it.r) continue;
      this.ray.origin.copy(o).applyMatrix4(it.i); this.ray.direction.copy(dir).transformDirection(it.i); const h = this.tree(it.n).raycastFirst(this.ray, T.DoubleSide, 0, far / it.s); if (!h) continue; const d = h.distance * it.s; if (d < far && (!best || d < best.d)) best = { d, it, n: h.face.normal };
    }
    if (best) { best.p = o.clone().addScaledVector(dir, best.d); best.n = best.n.clone().transformDirection(best.it.m); if (best.n.dot(dir) > 0) best.n.negate(); best.surf = best.it.surf; } return best;
  }
  /** Settles a point on whatever is under it. */
  drop(q, far = 14) { const l = this.items.filter(i => Math.hypot(i.c.x - q.x, i.c.z - q.z) < i.r + 1), h = this.cast(q, DOWN, far, l), g = this.w.ground(q.x, q.z); return new V3(q.x, h ? (g < q.y ? Math.max(h.p.y, g) : h.p.y) : g, q.z); }

  /** Highest walkable thing between the feet minus `down` and plus `up`. */
  floor(p, up, down) {
    const g = this.w.ground(p.x, p.z); let y = g, surf = 'sand', n = UP, it = null, o = new V3(); const F = this.ice?.(p); if (F != null && F > y && F < p.y + up + .3) { y = F; surf = 'rock'; }
    for (const [x, z] of [[0, 0], [.16, 0], [-.16, 0], [0, .16], [0, -.16]]) { o.set(p.x + x, p.y + up, p.z + z); const h = this.cast(o, DOWN, up + down); if (h && h.n.y > .55 && h.p.y > y) { y = h.p.y; surf = h.surf; n = h.n; it = h.it; } } return { y, surf, n, it };
  }
  headroom(p, h) { return this.cast(new V3(p.x, p.y + .9, p.z), UP, h) ; }

  /** Pushes a swimmer's ball out of whatever it touches, in every direction. */
  ball(p, up, r) {
    const c = this.bc ||= new V3(), q = this.bq ||= new V3(); let hit = false; for (let pass = 0; pass < 3; pass++) { let moved = false; for (const it of this.near) {
      if (!it.on || Math.hypot(it.c.x - p.x, it.c.y - p.y - up, it.c.z - p.z) > it.r + r) continue; c.set(p.x, p.y + up, p.z).applyMatrix4(it.i); const R = r / it.s, b = this.box; b.makeEmpty(); b.expandByPoint(c); b.expandByScalar(R); const x0 = c.x, y0 = c.y, z0 = c.z;
      this.tree(it.n).shapecast({ intersectsBounds: a => a.intersectsBox(b), intersectsTriangle: t => { t.closestPointToPoint(c, q); const d = q.distanceTo(c); if (d < R) { if (d < 1e-5) { t.getNormal(q); c.addScaledVector(q, R); } else c.addScaledVector(q.sub(c), -(R - d) / d); } return false; } });
      if (Math.abs(c.x - x0) + Math.abs(c.y - y0) + Math.abs(c.z - z0) > 1e-6) { c.applyMatrix4(it.m); p.x = c.x; p.y = c.y - up; p.z = c.z; moved = hit = true; } }
      for (const c of this.poles) { const x = p.x - c.x, z = p.z - c.z, d = Math.hypot(x, z), k = c.r + r; if (d < k && p.y < c.y + c.h && p.y > c.y - 2 && d > 1e-4) { p.x = c.x + x / d * k; p.z = c.z + z / d * k; } } if (!moved) break; } return hit;
  }
  /** Pushes an upright capsule out of everything. Feet are left free so stairs and ledges are simply walked up. */
  push(p, r = .3, lo = .75, hi = 1.45) {
    const hit = new V3(); for (let pass = 0; pass < 3; pass++) {
      let moved = false;
      for (const it of this.near) {
        if (!it.on || Math.hypot(it.c.x - p.x, it.c.y - p.y - 1, it.c.z - p.z) > it.r + 1.5) continue; const s = this.seg, R = r / it.s; s.start.set(p.x, p.y + lo, p.z).applyMatrix4(it.i); s.end.set(p.x, p.y + hi, p.z).applyMatrix4(it.i); const b = this.box; b.makeEmpty(); b.expandByPoint(s.start); b.expandByPoint(s.end); b.expandByScalar(R);
        this.tree(it.n).shapecast({ intersectsBounds: q => q.intersectsBox(b), intersectsTriangle: t => { const d = t.closestPointToSegment(s, this.tp, this.cp); if (d < R) { const v = this.cp.sub(this.tp); if (v.lengthSq() < 1e-10) t.getNormal(v); v.normalize().multiplyScalar(R - d); s.start.add(v); s.end.add(v); } return false; } });
        hit.copy(s.end).applyMatrix4(it.m).sub(this.tp.set(p.x, p.y + hi, p.z)); if (hit.lengthSq() > 1e-8) { p.x += hit.x; p.z += hit.z; if (hit.y < 0) p.vyCap = true; moved = true; }
      }
      for (const c of this.poles) { const x = p.x - c.x, z = p.z - c.z, d = Math.hypot(x, z), k = c.r + r; if (d < k && p.y < c.y + c.h && p.y > c.y - 2 && d > 1e-4) { p.x = c.x + x / d * k; p.z = c.z + z / d * k; } } if (!moved) break;
    }
  }
}
