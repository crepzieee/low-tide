import sys, numpy as np, bl
O, BL = sys.argv[1:3]; h = np.fromfile(f'{O}/height.bin', np.float32).reshape(641, 641); bl.reset()
gz, gx = np.gradient(h); C = 64
for cz in range(10):
    for cx in range(10):
        s = slice(cz * C, cz * C + C + 1), slice(cx * C, cx * C + C + 1)
        Z, X = np.mgrid[s[0], s[1]]; v = np.stack([X.ravel() - 320., h[s].ravel(), Z.ravel() - 340.], 1); n = C + 1
        i = (np.arange(C)[:, None] * n + np.arange(C)[None]).ravel(); f = np.concatenate([np.stack([i, i + n, i + 1], 1), np.stack([i + 1, i + n, i + n + 1], 1)])
        o = bl.mesh(f't_{cx}_{cz}', v, f, 'terrain'); nn = np.stack([-gx[s].ravel(), gz[s].ravel(), np.ones(n * n)], 1); nn /= np.linalg.norm(nn, axis=1, keepdims=True)
        o.data.normals_split_custom_set_from_vertices(nn.tolist())
bl.export(f'{O}/terrain.glb'); bl.save(f'{BL}/terrain.blend')
