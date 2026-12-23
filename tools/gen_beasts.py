"""Rigged animals for the shore: Khronos sample Fox (model CC0 by PixelMannen, rig and moves CC BY 4.0 by tomkranis) and Quaternius Stag (CC0).
Writes skin, bones and moves sampled at 15 frames a second. usage: gen_beasts.py <Fox.glb> <Stag.gltf> <web/a>"""
import sys, json, struct, base64, os, numpy as np
FOX, STAG, OUT = sys.argv[1:4]
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
def read(p):
    b = open(p, 'rb').read()
    if b[:4] == b'glTF': n = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + n]); bufs = [b[28 + n:]]
    else: g = json.loads(b); bufs = [base64.b64decode(q['uri'].split(',')[1]) for q in g['buffers']]
    def acc(i):
        a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; t = np.dtype(CT[a['componentType']]); n = NC[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride', 0) or t.itemsize * n; raw = np.frombuffer(bufs[v['buffer']], np.uint8)
        r = np.stack([raw[o + k:o + k + st * (a['count'] - 1) + 1:st] for k in range(t.itemsize * n)], 1).copy().view(t).reshape(a['count'], n); return r.astype(np.float32) / np.iinfo(t).max if a.get('normalized') else r
    return g, acc, bufs
b64 = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
def q2m(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])
def trs(t, r, s): m = np.eye(4); m[:3, :3] = q2m(r) * np.asarray(s); m[:3, 3] = t; return m
def pack(p, size, clips, tint=None, turn=0):
    g, acc, bufs = read(p); N = g['nodes']; par = [-1] * len(N)
    for i, n in enumerate(N):
        for c in n.get('children', []): par[c] = i
    sk = g['skins'][0]; J = sk['joints']; IB = acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); node = next(i for i, n in enumerate(N) if 'skin' in n); V = []; I = []; base = 0
    for pr in g['meshes'][N[node]['mesh']]['primitives']:
        a = pr['attributes']; P = acc(a['POSITION']); n = len(P); nr = acc(a['NORMAL']) if 'NORMAL' in a else None; ix = acc(pr['indices']).ravel() if 'indices' in pr else np.arange(n); uv = acc(a['TEXCOORD_0']) if 'TEXCOORD_0' in a else np.zeros((n, 2)); jt = acc(a['JOINTS_0']); wt = acc(a['WEIGHTS_0']).astype(np.float32); wt /= wt.sum(1, keepdims=True)
        c = g['materials'][pr['material']].get('pbrMetallicRoughness', {}).get('baseColorFactor', [1, 1, 1, 1])[:3] if 'material' in pr else [1, 1, 1]
        if nr is None or True:   # smooth normals, welded by place
            k = np.round(P * 1e4 / np.ptp(P)).astype(np.int64); _, inv = np.unique(k, axis=0, return_inverse=True); inv = inv.ravel(); T = ix.reshape(-1, 3); f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); s = np.zeros((inv.max() + 1, 3)); [np.add.at(s, inv[T[:, j]], f) for j in range(3)]; nr = s[inv]; nr /= np.linalg.norm(nr, axis=1, keepdims=True) + 1e-12
        V.append((P, nr, uv, jt, wt, np.tile(c, (n, 1)))); I.append(ix.astype(np.int64) + base); base += n
    P, nr, uv, jt, wt, col = [np.concatenate([v[k] for v in V]) for k in range(6)]; I = np.concatenate(I)
    def pose(an, t):
        L = [[n.get('translation', [0, 0, 0]), n.get('rotation', [0, 0, 0, 1]), n.get('scale', [1, 1, 1])] for n in N]
        if an:
            for c in an['channels']:
                s = an['samplers'][c['sampler']]; k = acc(s['input']).ravel(); v = acc(s['output']); 
                if s.get('interpolation') == 'CUBICSPLINE': v = v.reshape(len(k), 3, -1)[:, 1]
                i = int(np.clip(np.searchsorted(k, t) - 1, 0, max(len(k) - 2, 0))); j = min(i + 1, len(k) - 1); u = 0 if j == i else np.clip((t - k[i]) / (k[j] - k[i]), 0, 1); a, b = v[i], v[j]; w = c['target']['path']
                if w == 'rotation' and a @ b < 0: b = -b
                x = a * (1 - u) + b * u; x = x / np.linalg.norm(x) if w == 'rotation' else x; L[c['target']['node']][dict(translation=0, rotation=1, scale=2).get(w, 0)] = x
        W = [None] * len(N)
        def world(i):
            if W[i] is None: n = N[i]; m = np.array(n['matrix']).reshape(4, 4).T if 'matrix' in n else trs(*L[i]); W[i] = world(par[i]) @ m if par[i] >= 0 else m
            return W[i]
        return np.stack([world(j) @ IB[k] for k, j in enumerate(J)])
    A = {a.get('name', str(i)): a for i, a in enumerate(g['animations'])}; print(os.path.basename(p), 'verts', len(P), 'tris', len(I) // 3, 'joints', len(J), {k: round(float(max(acc(s['input']).max() for s in a['samplers'])), 2) for k, a in A.items()})
    def skin(M): h = np.c_[P, np.ones(len(P))]; return np.einsum('nk,nkij,nj->ni', wt, M[jt.astype(int)], h)[:, :3]
    R = skin(pose(A[clips['idle']], 0)); lo, hi = R.min(0), R.max(0); print(' size', hi - lo); s = size / (hi[1] - lo[1]); F = np.eye(4); c = (lo + hi) / 2; ct, st = np.cos(turn), np.sin(turn); F[:3, :3] = np.array([[ct, 0, st], [0, 1, 0], [-st, 0, ct]]) * s; F[:3, 3] = F[:3, :3] @ -np.array([c[0], lo[1], c[2]])
    out = {}
    for k, nm in clips.items():
        a = A[nm]; T = float(max(acc(q['input']).max() for q in a['samplers'])); n = max(2, round(T * 15)); out[k] = dict(n=n, len=round(T, 3), m=b64(np.stack([(F @ pose(a, T * i / n))[:, :3, :] for i in range(n + 1)]).astype(np.float32)))
    im = None
    if g.get('images') and 'bufferView' in g['images'][0]: v = g['bufferViews'][g['images'][0]['bufferView']]; im = bufs[0][v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]
    _, first, inv = np.unique(np.round(np.c_[P, nr, uv, col] / (np.abs(np.c_[P, nr, uv, col]).max(0) + 1e-9) * 4000).astype(np.int64), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); G = lambda a: a[first]
    return dict(n=len(first), j=len(J), p=b64(G(P).astype(np.float32)), nr=b64(np.round(G(nr) * 127).astype(np.int8)), uv=b64(G(uv).astype(np.float32)), ji=b64(G(jt).astype(np.uint8)), w=b64(np.round(G(wt) * 255).astype(np.uint8)), c=b64(np.round(np.clip(G(col), 0, 1) ** .4545 * 255).astype(np.uint8)), i=b64(inv[I].astype(np.uint16)), clips=out), im
W, im = pack(FOX, .95, dict(idle='Survey', walk='Walk', run='Run')); from io import BytesIO; from PIL import Image
Image.open(BytesIO(im)).convert('RGB').resize((512, 512), Image.LANCZOS).save(f'{OUT}/beast_dog.webp', quality=84)
g = read(STAG)[0]; print([a.get('name') for a in g['animations']])
pick = lambda *k: next(a['name'] for q in k for a in g['animations'] if q.lower() in a['name'].lower())
S, _ = pack(STAG, 2.2, dict(idle='Idle' if any(a['name'] == 'Idle' for a in g['animations']) else pick('idle'), walk=pick('walk'), run=pick('gallop', 'run'), hit=pick('attack_head', 'attack'), die=pick('death')))
json.dump(dict(dog=W, stag=S), open(f'{OUT}/beasts.json', 'w'), separators=(',', ':')); print(os.path.getsize(f'{OUT}/beasts.json'))
