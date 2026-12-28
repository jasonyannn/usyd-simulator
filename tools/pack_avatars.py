"""Pack build_avatars.py output into assets/avatars.js (geometry + a tintable texture atlas).

python3 tools/pack_avatars.py <dir with m_*_tex texture folders> <build out dir> <assets/avatars.js>     (needs pillow, numpy)
Textures are turned into light/shadow maps so the game can multiply in any skin, hair or cloth colour.
"""
import sys, os, json, base64, io, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SRC, BUILD, OUT = sys.argv[1:4]
A = 2048
CELL = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'atlas_cells.json')))
atlas = np.zeros((A, A, 4), np.uint8)


def tex(model, name): return Image.open(f'{SRC}/m_{model}_tex/{name}.png').convert('RGBA')


def put(name, im):
    x, y, w, h = CELL[name]
    if isinstance(im, np.ndarray): im = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))
    atlas[y:y + h, x:x + w] = np.asarray(im.convert('RGBA').resize((w, h), Image.LANCZOS))


def gray(im, p=92, lo=.0, gamma=1.0, contrast=1.0):
    """Cloth -> luminance normalised so its lit areas are white."""
    a = np.asarray(im, float); l = a[..., :3] @ [.3, .59, .11]; m = a[..., 3] > 128
    k = np.clip(l / max(np.percentile(l[m], p), 1), 0, 1) ** gamma; k = 1 - (1 - k) * contrast; k = np.maximum(k, lo)
    return np.dstack([k * 255, k * 255, k * 255, np.full_like(k, 255)])


def skin(im, ref, socks=False):
    a = np.asarray(im, float); r = a[..., :3] / ref; r = 1 - (1 - np.clip(r, 0, 1.0)) * .85
    dark = np.asarray(Image.fromarray((((r.min(2) < .5) & socks) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9))) > 0; r[dark] = (1, .985, .97)      # paint out socks
    return np.dstack([np.clip(r, 0, 1) * 255, np.full(a.shape[:2], 255.)])


def ink(im, col, gain=1.0):
    a = np.asarray(im, float); al = np.clip(a[..., 3] * gain, 0, 255); o = np.zeros_like(a); o[..., :3] = col; o[..., 3] = al; return o


face = {s: tex('Base_' + n, f'{s}00_000_00_Face_00') for s, n in (('M', 'Male'), ('F', 'Female'))}
for s in 'MF':
    n = 'Base_Male' if s == 'M' else 'Base_Female'
    ref = np.percentile(np.asarray(face[s], float)[..., :3].reshape(-1, 3), 70, 0)
    put('face' + s, skin(face[s], ref)); put('body' + s, skin(tex(n, [t for t in ('M00_001_00_Body_00', 'F00_001_01_Body_00', 'F00_001_00_Body_00', 'F00_001_Body_00') if os.path.exists(f'{SRC}/m_{n}_tex/{t}.png')][0]), ref, True))
    put('brow' + s, ink(tex(n, f'{s}00_000_00_FaceBrow_00').crop((0, 0, 1024, 256)), (255, 255, 255), 2.2 if s == 'M' else 1.5))
    put('line' + s, ink(tex(n, f'{s}00_000_00_FaceEyeline_00').crop((0, 0, 1024, 256)), (38, 24, 32), 1.3))
    put('lash' + s, ink(tex(n, f'{s}00_000_00_FaceEyelash_00').crop((0, 0, 1024, 256)), (38, 24, 32), 1.5))
put('hoodie', gray(tex('HairSample_Male', 'M00_006_01_Tops_01'), 85, .45, 1.0, 1.25)); put('dress', gray(tex('HairSample_Female', 'F00_002_01_Tops_01'), 85, .45, 1.0, 1.25))
put('pants', gray(tex('Base_Male', 'M00_001_01_Bottoms_01'), 97, .30, .8)); put('skirt', gray(tex('Base_Female', 'F00_001_01_Bottoms_01'), 97, .30, .8))
put('shoes', gray(tex('HairSample_Female', 'F00_002_01_Shoes_01'), 80, .5)); put('mouth', tex('Base_Male', 'M00_000_00_FaceMouth_00'))

# plain cloth: the hoodie without its pocket, neckline and rib stitching
h = gray(tex('HairSample_Male', 'M00_006_01_Tops_01').resize((512, 512), Image.LANCZOS), 85, .5); im = Image.fromarray(h.astype(np.uint8))
bl = im.filter(ImageFilter.GaussianBlur(14)); mk = Image.new('L', (512, 512), 0); d = ImageDraw.Draw(mk); d.rectangle((165, 350, 347, 478), fill=255); mk = mk.filter(ImageFilter.GaussianBlur(9)); im.paste(bl, (0, 0), mk); put('plain', im)

# hair: soft strands with an anime highlight band
H, W = 512, 256; r = np.random.default_rng(3); x = np.linspace(0, 1, W); st = np.zeros(W)
for f in (9, 17, 31, 57): st += np.sin(x * f * 6.283 + r.uniform(0, 6)) * (9 / f) ** .5
st = st / np.abs(st).max(); y = np.linspace(0, 1, H)[:, None]
b = .80 + .07 * st[None] - .16 * np.clip((y - .62) / .38, 0, 1) - .10 * np.clip((.12 - y) / .12, 0, 1); hl = np.exp(-(((y - .30) + .035 * st[None]) / .045) ** 2); b = np.clip(b + .24 * hl, 0, 1)
put('hair', np.dstack([b * 255] * 3 + [np.full((H, W), 255.)]))
sc = np.asarray(tex('Base_Male', 'M00_000_HairBack_00'), float); g = sc[..., :3].mean(2); g = np.clip(.50 + .42 * (g / 190 - .6), .4, .95) * 255; put('scalp', np.dstack([g, g, g, np.clip(sc[..., 3] * 1.3, 0, 255)]))

# eyes: repaint the iris inside the original outline, in greys so any eye colour works
ir = tex('Base_Male', 'M00_000_00_EyeIris_00'); a = np.asarray(ir, float); al = a[..., 3]; o = np.zeros_like(a); o[..., 3] = np.clip(al * 1.4, 0, 255); hh, ww = al.shape
for lo, hi in ((0, ww // 2), (ww // 2, ww)):
    q = al[:, lo:hi] > 128; ys, xs = np.nonzero(q); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max(); Y, X = np.mgrid[0:hh, 0:hi - lo]; v = (Y - y0) / (y1 - y0); u = (X - x0) / (x1 - x0) * 2 - 1; R = np.hypot(u, v * 2 - 1)
    c = .34 + .66 * np.clip((v - .18) / .62, 0, 1) ** 1.1; c = np.where(R > .86, c * .42, c); pu = np.hypot(u / .40, (v * 2 - 1.0) / .44); c = np.where(pu < 1, .10, c)
    c = np.maximum(c, 1.0 * (np.hypot(u / .5, (v - .84) / .10) < 1)); o[:, lo:hi, :3] = (np.clip(c, 0, 1) * 255)[..., None]
put('iris', o)
hi = np.zeros((256, 512, 4)); s0 = np.asarray(tex('Base_Male', 'M00_000_00_EyeHighlight_00').resize((512, 256)), float); hi[..., :3] = 255; hi[..., 3] = np.clip(s0[..., 3] * 2.0, 0, 255); put('shine', hi)
yy = np.linspace(0, 1, 256)[:, None] * np.ones((1, 512)); wv = np.clip((yy - .28) / .2, 0, 1); put('white_eye', np.dstack([200 + 52 * wv, 198 + 54 * wv, 214 + 41 * wv, np.full_like(wv, 255)]))

# short beard, painted in the face's own layout (frontal: mouth at .5,.765)
S = 1024; m = Image.new('L', (S, S), 0); d = ImageDraw.Draw(m); X = np.linspace(0, 1, 60)
jaw = [(x_ * S, (.565 + .285 * (1 - abs(x_ - .5) / .40) ** .62 if abs(x_ - .5) < .40 else .565) * S) for x_ in np.linspace(.10, .90, 60)]
d.polygon(jaw + [(S * .9, S * .56), (S * .9, S * 1), (S * .1, S * 1), (S * .1, S * .56)], fill=255)
d.ellipse((S * .430, S * .748, S * .570, S * .800), fill=0)                              # clear of the lips
for sd in (-1, 1): d.polygon([(S * (.5 + sd * .012), S * .728), (S * (.5 + sd * .075), S * .738), (S * (.5 + sd * .118), S * .775), (S * (.5 + sd * .112), S * .80), (S * (.5 + sd * .07), S * .756), (S * (.5 + sd * .012), S * .745)], fill=255)
for sd in (-1, 1): d.line([(S * (.5 + sd * .112), S * .775), (S * (.5 + sd * .118), S * .87)], fill=255, width=24)
m = m.filter(ImageFilter.GaussianBlur(3)); n = np.random.default_rng(1).normal(0, 1, (S, S)); n = np.asarray(Image.fromarray(((n * 40 + 128).clip(0, 255)).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2)), float) / 255
g = .86 + (n - .5) * .5; put('beard', np.dstack([g * 255] * 3 + [np.asarray(m, float)]))

# puffer panel: one down-filled baffle with stitched, puckered seams
h_, w_ = 256, 512; Y, X = np.mgrid[0:h_, 0:w_]; v = Y / (h_ - 1); u = X / w_; r = np.random.default_rng(5); sh = np.ones((h_, w_))
sh -= .34 * np.exp(-((1 - v) / .10) ** 1.3) + .16 * np.exp(-(v / .06) ** 1.3)            # shade under and above each seam
for i in range(34):                                                                    # puckers fanning out from the stitching
    c = r.uniform(0, 1); ln = r.uniform(.12, .42); top = r.random() < .5; vv = v if top else 1 - v; k = r.uniform(-.10, .10); wd = r.uniform(.004, .010)
    dd = (u - c - k * vv + .5) % 1 - .5; f = np.clip(1 - vv / ln, 0, 1); sh -= .22 * f * np.exp(-(dd / wd) ** 2); sh += .10 * f * np.exp(-((dd - wd * 1.8) / wd) ** 2)
sh += .07 * np.exp(-((v - .30) / .10) ** 2); st = ((X // 7) % 2 == 0) & ((np.abs(Y - 5) < 2) | (np.abs(Y - 250) < 2)); sh = np.where(st, sh * .82, sh)
sh = np.clip(sh, .42, 1); put('puff', np.dstack([sh * 255] * 3 + [np.full_like(sh, 255)]))


def font(sz):
    for f in ('/System/Library/Fonts/HelveticaNeue.ttc', '/System/Library/Fonts/Helvetica.ttc'):
        try: return ImageFont.truetype(f, sz, index=1)
        except Exception: pass
    return ImageFont.load_default()


# chest embroidery: stacked wordmark beside three quarter arcs
im = Image.new('RGBA', (1024, 512), (255, 255, 255, 0)); d = ImageDraw.Draw(im); f = font(158)
for i, t in enumerate(('THE', 'NORTH', 'FACE')): w = d.textlength(t, font=f); d.text((600 - w, 14 + i * 158), t, font=f, fill=(255, 255, 255, 255), stroke_width=3)
cx, cy = 632, 480
for r0, r1 in ((366, 268), (238, 158), (128, 0)):
    d.pieslice((cx - r0, cy - r0, cx + r0, cy + r0), 270, 360, fill=(255, 255, 255, 255))
    if r1: d.pieslice((cx - r1, cy - r1, cx + r1, cy + r1), 270, 360, fill=(255, 255, 255, 0))
put('logo', im)
im = Image.new('RGBA', (512, 512), (255, 255, 255, 0)); d = ImageDraw.Draw(im); f = font(250)
for i, t in enumerate(('US', 'YD')): w = d.textlength(t, font=f); d.text((256 - w / 2, 10 + i * 225), t, font=f, fill=(255, 255, 255, 255), stroke_width=6)
put('print', im)
im = Image.new('RGBA', (512, 512), (255, 255, 255, 0)); d = ImageDraw.Draw(im); f = font(500); w = d.textlength('S', font=f); d.text((256 - w / 2, -62), 'S', font=f, fill=(255, 255, 255, 255), stroke_width=16); put('letter', im)
put('plainflat', np.full((256, 256, 4), 255)); put('white', np.full((256, 256, 4), 255))

# bleed colour under transparent texels so mipmaps don't pull in black fringes
im = Image.fromarray(atlas); a = atlas.astype(float); al = a[..., 3:] / 255; pm = Image.fromarray((a[..., :3] * al).astype(np.uint8)); acc = np.asarray(pm.filter(ImageFilter.GaussianBlur(6)), float); aw = np.asarray(Image.fromarray(atlas[..., 3]).filter(ImageFilter.GaussianBlur(6)), float)[..., None] / 255
fill = np.where(aw > .004, acc / np.maximum(aw, .004), 255); a[..., :3] = np.where(al > .02, a[..., :3], np.clip(fill, 0, 255)); im = Image.fromarray(a.astype(np.uint8)); im.save(f'{BUILD}/atlas.png')
buf = io.BytesIO(); im.save(buf, 'WEBP', quality=82, alpha_quality=90, method=6, exact=True)

# ---------------- geometry: int16 positions, int8 normals, uint16 uvs, two bone influences
z = np.load(f'{BUILD}/parts.npz'); names = sorted({k.rsplit('|', 1)[0] for k in z.files}); blob = bytearray(); idx = {}
def add(a):
    while len(blob) % 4: blob.append(0)
    o = len(blob); blob.extend(a.tobytes()); return o
PS = 16000
for n in names:
    v, nr, uv, w, f = (z[f'{n}|{k}'] for k in ('v', 'n', 'uv', 'w', 'f')); assert np.abs(v).max() < 2.04 and len(v) < 65536
    b = np.argsort(-w, 1)[:, :2]; w2 = np.take_along_axis(w, b, 1); w2 = w2 / w2.sum(1, keepdims=True)
    sk = np.stack([b[:, 0], b[:, 1], np.round(w2[:, 0] * 255)], 1).astype(np.uint8)
    e = [len(v), len(f), add(np.round(v * PS).astype('<i2')), add(np.round(np.clip(nr, -1, 1) * 127).astype('i1')), add(np.round(np.clip(uv, 0, 1) * 65535).astype('<u2')), add(sk), add(f.astype('<u2'))]
    ks = sorted(k.split('key_')[1] for k in z.files if k.startswith(n + '|key_'))
    if ks: e.append({k: add(np.round(z[f'{n}|key_{k}'] * PS * 8).clip(-32767, 32767).astype('<i2')) for k in ks if np.abs(z[f'{n}|key_{k}']).max() > 1e-4})
    idx[n.replace('|', '/')] = e
meta = json.load(open(f'{BUILD}/meta.json')); meta.pop('tris'); r_ = lambda o: {k: r_(v) for k, v in o.items()} if isinstance(o, dict) else [r_(v) for v in o] if isinstance(o, list) else round(o, 5)
js = '// Generated by tools/build_avatars.py + tools/pack_avatars.py. Base meshes: VRoid Project sample models (CC0).\nwindow.AVATARS=' + json.dumps(dict(meta=r_(meta), scale=PS, parts=idx), separators=(',', ':')) + ';\nAVATARS.atlas="data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode() + '";\nAVATARS.bin="' + base64.b64encode(bytes(blob)).decode() + '";\n'
os.makedirs(os.path.dirname(OUT), exist_ok=True); open(OUT, 'w').write(js); print('atlas', len(buf.getvalue()) // 1024, 'KB  geometry', len(blob) // 1024, 'KB  js', len(js) // 1024, 'KB  parts', len(names))
