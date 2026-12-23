"""1K WebP textures, looping ocean atlases and the height map for the browser build."""
import sys, numpy as np
from PIL import Image
S, B, H, O = sys.argv[1:5]
L = lambda n: Image.open(f'{S}/{n}.png')
for n, s in (('sand', 1024), ('rock', 1024), ('timber', 1024), ('crust', 1024), ('ground', 512)):
    a = np.asarray(L(n + '_a')); nn = np.asarray(L(n + '_n')); rs = lambda x: Image.fromarray(x).resize((s, s), Image.LANCZOS)
    rs(a[..., :3]).save(f'{O}/{n}_a.webp', quality=84, method=6)
    rs(np.dstack([nn[..., 0], nn[..., 1], a[..., 3]])).save(f'{O}/{n}_n.webp', quality=88, method=6)
Image.fromarray(np.asarray(L('noise'))[..., :3]).resize((512, 512), Image.LANCZOS).save(f'{O}/noise.webp', quality=93, method=6)
Image.fromarray(np.asarray(L('foam'))[..., :3]).resize((512, 512), Image.LANCZOS).save(f'{O}/foam.webp', quality=88, method=6)
Image.fromarray(np.asarray(L('mask'))).save(f'{O}/mask.png') if False else None
m = np.asarray(L('mask')); Image.fromarray(m[..., [0, 1, 3]]).save(f'{O}/mask.webp', quality=92, method=6)
d = np.fromfile(f'{B}/ocean_d.bin', np.float16).reshape(64, 256, 256, 4).astype(np.float32); s = np.fromfile(f'{B}/ocean_s.bin', np.float16).reshape(64, 256, 256, 4).astype(np.float32)
half = lambda x: x.reshape(64, 128, 2, 128, 2, -1).mean((2, 4)); d, s = half(d)[::2], half(s)[::2]   # 32 frames, 128 px
def atlas(x): return x.reshape(4, 8, 128, 128, 3).transpose(0, 2, 1, 3, 4).reshape(512, 1024, 3)
Image.fromarray(atlas(np.clip(d[..., :3] / 3.2 * .5 + .5, 0, 1) * 255).round().astype(np.uint8)).save(f'{O}/ocean_d.webp', lossless=True, method=6)
Image.fromarray(atlas(np.clip(np.dstack if False else np.stack([s[..., 0] / 1.2 * .5 + .5, s[..., 1] / 1.2 * .5 + .5, s[..., 2]], -1), 0, 1) * 255).round().astype(np.uint8)).save(f'{O}/ocean_s.webp', quality=92, method=6)
h = np.fromfile(H, np.float32).reshape(641, 641); q = np.round((h + 40) / 100 * 65535).astype(np.uint16)
# heights travel as delta-coded 16 bit numbers in JSON: exact in every browser, unlike reading pixels back
import json, base64
d = np.diff(np.concatenate([np.zeros((641, 1), np.int32), q.astype(np.int32)], 1), axis=1).astype(np.int16).view(np.uint16)
json.dump(dict(n=641, lo=-40, span=100, d=base64.b64encode(np.concatenate([(d & 255).ravel(), (d >> 8).ravel()]).astype(np.uint8).tobytes()).decode()), open(f'{O}/height.json', 'w'), separators=(',', ':'))
