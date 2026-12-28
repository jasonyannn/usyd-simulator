"""Build the game's character parts in Blender (5.2+) from pixiv VRoid's CC0 sample models.

blender -b --factory-startup -P tools/build_avatars.py -- <dir with .blend imports of the VRMs> <out dir>
Then run tools/pack_avatars.py to make the texture atlas and assets/avatars.js. See tools/README.md.

Everything is worked out in the game's space: +Y up, characters face +Z, metres, their left is +X.
"""
import bpy, bmesh, sys, os, json, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

SRC, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)
A = 2048
CELL = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'atlas_cells.json')))
BONES = ['body', 'head', 'armL', 'elL', 'armR', 'elR', 'hipL', 'kneeL', 'hipR', 'kneeR']
SCALE = {'M': 1.05, 'F': 1.10}   # VRoid metres -> game metres


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def cell(uv, name):
    x, y, w, h = CELL[name]
    uv = np.asarray(uv, float)
    p = 1.0 / 256
    u = np.clip(uv[:, 0], p, 1 - p); v = np.clip(uv[:, 1], p, 1 - p)
    return np.stack([(x + u * w) / A, 1 - (y + (1 - v) * h) / A], 1)


# ------------------------------------------------------------------ source models
def canon(n):
    if '_L_' in n: return n.split('_L_')[1] + 'L'
    if '_R_' in n: return n.split('_R_')[1] + 'R'
    return n.split('_C_')[1] if '_C_' in n else n


class Model:
    def __init__(s, name, sex):
        s.name, s.sex = name, sex
        with bpy.data.libraries.load(f'{SRC}/m_{name}.blend') as (a, b): b.objects = a.objects
        s.obs = {}
        for o in b.objects:
            bpy.context.scene.collection.objects.link(o)
            if o.type in ('MESH', 'ARMATURE'): s.obs['ARM' if o.type == 'ARMATURE' else o.name.split('.')[0]] = o
        bpy.context.view_layer.update()
        arm = s.obs['ARM']; mw = arm.matrix_world; k = SCALE[sex]
        s.head, s.parent, s.map = {}, {}, {}
        for bn in arm.data.bones:
            if 'J_Bip' in bn.name and not bn.name.endswith('_end'):
                p = mw @ bn.head_local; c = canon(bn.name)
                s.head[c] = np.array([-p.x, p.z, p.y]) * k
                q = bn.parent
                while q and 'J_Bip' not in q.name: q = q.parent
                s.parent[c] = canon(q.name) if q else None
        for bn in arm.data.bones:
            q = bn
            while q and ('J_Bip' not in q.name or q.name.endswith('_end')): q = q.parent
            s.map[bn.name] = canon(q.name) if q else 'Hips'
        s.names = list(s.head)

    def get(s, ob, mats, target=None, keep=None, cut=None, keys=()):
        """Extract the faces using material(s) `mats` as a dict, optionally decimated to `target` tris."""
        src = s.obs[ob]; me = src.data; k = SCALE[s.sex]
        o = src.copy(); o.data = me.copy(); bpy.context.scene.collection.objects.link(o)
        o.modifiers.clear(); o.parent = None; o.matrix_world = src.matrix_world.copy()
        idx = {i for i, m in enumerate(me.materials) if any(q in m.name for q in mats)}
        kc = {}
        if keys:
            base = np.empty(len(me.vertices) * 3); me.shape_keys.key_blocks[0].data.foreach_get('co', base)
            for nm, ki in keys:
                a = np.empty(len(me.vertices) * 3); me.shape_keys.key_blocks[ki + 1].data.foreach_get('co', a)
                kc[nm] = (a - base).reshape(-1, 3)
        if o.data.shape_keys: o.shape_key_clear()
        bm = bmesh.new(); bm.from_mesh(o.data)
        oi = bm.verts.layers.int.new('oi')
        for v in bm.verts: v[oi] = v.index
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index not in idx], context='FACES')
        if not keys: bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        mwm = o.matrix_world
        if keep: 
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(*[c * k for c in (lambda p: (-p.x, p.z, p.y))(mwm @ f.calc_center_median())])], context='FACES')
        if cut:   # keep everything above a height
            z = cut / k
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=mwm.inverted() @ Vector((0, 0, z)), plane_no=mwm.inverted().to_3x3() @ Vector((0, 0, -1)), clear_outer=True)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        n0 = len(bm.faces)
        bm.to_mesh(o.data); bm.free()
        if target and target < n0:
            hi = o.data; hi_v = np.empty(len(hi.vertices) * 3); hi.vertices.foreach_get('co', hi_v)
            hi_n = np.empty(len(hi.vertices) * 3); hi.vertices.foreach_get('normal', hi_n)
            hi_v = hi_v.reshape(-1, 3); hi_n = hi_n.reshape(-1, 3)
            d = o.modifiers.new('d', 'DECIMATE'); d.ratio = target / n0
            dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
            o.modifiers.clear(); o.data = new
            kd = KDTree(len(hi_v))
            for i, c in enumerate(hi_v): kd.insert(c, i)
            kd.balance()
            nn = np.array([hi_n[kd.find(v.co)[1]] for v in new.vertices])
        else:
            nn = np.array([v.normal[:] for v in o.data.vertices])
        me2 = o.data; me2.calc_loop_triangles()
        uvl = me2.uv_layers[0].data if me2.uv_layers else None
        seen, V, F = {}, [], []
        for t in me2.loop_triangles:
            f = []
            for li in t.loops:
                vi = me2.loops[li].vertex_index; uv = uvl[li].uv
                key = (vi, round(uv[0], 4), round(uv[1], 4))
                if key not in seen: seen[key] = len(V); V.append((vi, uv[0], uv[1]))
                f.append(seen[key])
            F.append(f)
        vi = np.array([v[0] for v in V]); uv = np.array([v[1:] for v in V])
        co = np.array([(mwm @ v.co)[:] for v in me2.vertices])[vi]
        R = np.array(mwm.to_3x3()); nr = nn[vi] @ R.T
        W = np.zeros((len(vi), len(s.names))); gn = [g.name for g in src.vertex_groups]
        ix = {n: i for i, n in enumerate(s.names)}
        vw = [[(ix[s.map[gn[g.group]]], g.weight) for g in v.groups if gn[g.group] in s.map] for v in me2.vertices]
        for i, q in enumerate(vi):
            for b, w in vw[q]: W[i, b] += w
        W[W.sum(1) == 0, ix['Hips']] = 1; W /= W.sum(1, keepdims=True)
        g = lambda p: np.stack([-p[:, 0], p[:, 2], p[:, 1]], 1)
        r = dict(v=g(co) * k, n=g(nr), uv=uv, f=np.array(F, int), w=W, names=s.names)
        if keys:
            oia = np.empty(len(me2.vertices), 'i4'); me2.attributes['oi'].data.foreach_get('value', oia)
            r['keys'] = {q: g((kc[q] @ R.T)[oia[vi]]) * k for q in kc}
        bpy.data.objects.remove(o)
        return r


def part(v, f, uv, w=None, n=None, bone=None):
    v = np.asarray(v, float); f = np.asarray(f, int)
    if w is None: w = np.zeros((len(v), 10)); w[:, BONES.index(bone or 'body')] = 1
    p = dict(v=v, f=f, uv=np.asarray(uv, float), w=w); p['n'] = normals(v, f) if n is None else n
    return p


def normals(v, f):
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); n = np.zeros_like(v)
    key = np.round(v, 5); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel()
    acc = np.zeros((inv.max() + 1, 3))
    for i in range(3): np.add.at(acc, inv[f[:, i]], fn)
    n = acc[inv]; return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)


def sub(p, mask):
    """Keep faces where mask(face) is true."""
    f = p['f'][mask]; u, inv = np.unique(f, return_inverse=True); q = dict(p)
    for k in ('v', 'n', 'uv', 'w'): q[k] = p[k][u]
    if 'keys' in p: q['keys'] = {k: a[u] for k, a in p['keys'].items()}
    q['f'] = inv.reshape(-1, 3); return q


def clampy(p, y, below=False, mask=None):
    """Cut a part straight across at height y by flattening whatever crosses it."""
    q = dict(p); v = q['v'].copy(); m = np.ones(len(v), bool) if mask is None else mask
    o = m & ((v[:, 1] > y) if below else (v[:, 1] < y)); v[o, 1] = y; q['v'] = v; return sub(q, ~o[q['f']].all(1))


def join(*ps):
    o = 0; F = []
    for p in ps: F.append(p['f'] + o); o += len(p['v'])
    return dict(v=np.concatenate([p['v'] for p in ps]), n=np.concatenate([p['n'] for p in ps]), uv=np.concatenate([p['uv'] for p in ps]),
                w=np.concatenate([p['w'] for p in ps]), f=np.concatenate(F))


def fc(p): return p['v'][p['f']].mean(1)


# ------------------------------------------------------------------ fit + pose
def kind(b):
    if any(q in b for q in ('Arm', 'Hand', 'Thumb', 'Index', 'Middle', 'Ring', 'Little')): return 'arm'
    if any(q in b for q in ('Leg', 'Foot', 'Toe')): return 'leg'
    return 'torso'


def refit(p, a, b, girth):
    """Move a part from model a's T-pose skeleton to model b's, bone by bone."""
    if a.sex == b.sex and a.head['Hips'][1] == b.head['Hips'][1]: return dict(p)
    arm = (b.head['HandL'][0] - b.head['UpperArmL'][0]) / (a.head['HandL'][0] - a.head['UpperArmL'][0])
    leg = (b.head['UpperLegL'][1] - b.head['FootL'][1]) / (a.head['UpperLegL'][1] - a.head['FootL'][1])
    tor = (b.head['Neck'][1] - b.head['Hips'][1]) / (a.head['Neck'][1] - a.head['Hips'][1])
    S = {'arm': (arm, girth[0], girth[0]), 'leg': (girth[1], leg, girth[1]), 'torso': (girth[2], tor, girth[2])}
    out = np.zeros_like(p['v'])
    for i, nm in enumerate(p['names']):
        w = p['w'][:, i:i + 1]
        if w.max() <= 0: continue
        s = np.array(S[kind(nm)])
        if nm.startswith(('Foot', 'Toe')): s = np.array([girth[1]] * 3)
        out += w * ((p['v'] - a.head[nm]) * s + b.head[nm])
    q = dict(p); q['v'] = out; q['n'] = normals(out, p['f']) if len(p['f']) else p['n']
    q['w'] = remap(p, b); q['names'] = b.names
    return q


def remap(p, b):
    W = np.zeros((len(p['v']), len(b.names)))
    for i, nm in enumerate(p['names']): W[:, b.names.index(nm) if nm in b.names else 0] += p['w'][:, i]
    return W


def Rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


ARM_DOWN = math.radians(80)


def fk(m):
    """Arms down, relaxed fingers. Returns per-bone (R, t)."""
    M = {}
    for b in m.names:   # parents come first
        s = 1 if b.endswith('L') else -1; a = 0
        if b.startswith('Shoulder'): a = math.radians(5)
        elif b.startswith('UpperArm'): a = ARM_DOWN - math.radians(5)
        elif b.startswith('LowerArm'): a = math.radians(3)
        elif b[:-1][-1] in '123' and not b.startswith('Thumb'): a = math.radians((10, 18, 14)[int(b[:-1][-1]) - 1])
        R = Rz(-s * a); h = m.head[b]; t = h - R @ h; pr = m.parent[b]
        if pr in M: R0, t0 = M[pr]; M[b] = (R0 @ R, R0 @ t + t0)
        else: M[b] = (R, t)
    return M


def pose(p, m):
    M = fk(m); v = np.zeros_like(p['v']); n = np.zeros_like(v)
    for i, nm in enumerate(p['names']):
        w = p['w'][:, i:i + 1]
        if w.max() > 0: R, t = M[nm]; v += w * (p['v'] @ R.T + t); n += w * (p['n'] @ R.T)
    W = np.zeros((len(v), 10))
    for i, nm in enumerate(p['names']):
        s = nm[-1]; k = kind(nm)
        b = {'arm': 'arm' if nm.startswith('UpperArm') else 'el', 'leg': 'hip' if nm.startswith('UpperLeg') else 'knee'}.get(k)
        W[:, BONES.index(b + s) if b else 1 if nm == 'Head' else 0] += p['w'][:, i]
    q = dict(p); q['v'] = v; q['n'] = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); q['w'] = W; q.pop('names'); return q


def joints(m):
    M = fk(m); J = {}
    for b, s in (('body', 'Hips'), ('head', 'Head'), ('armL', 'UpperArmL'), ('elL', 'LowerArmL'), ('armR', 'UpperArmR'), ('elR', 'LowerArmR'),
                 ('hipL', 'UpperLegL'), ('kneeL', 'LowerLegL'), ('hipR', 'UpperLegR'), ('kneeR', 'LowerLegR'), ('handL', 'HandL'), ('handR', 'HandR'), ('neck', 'Neck')):
        R, t = M[s]; J[b] = R @ m.head[s] + t
    return J


# ------------------------------------------------------------------ geometry helpers
def grid_faces(nu, nv, flip=False):
    F = []
    for j in range(nv - 1):
        for i in range(nu - 1):
            a, b, c, d = j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i
            F += [(a, c, b), (a, d, c)] if flip else [(a, b, c), (a, c, d)]
    return np.array(F)


def outward(p, centre):
    """Flip faces if they mostly point at the centre line."""
    c = fc(p); fn = np.cross(p['v'][p['f'][:, 1]] - p['v'][p['f'][:, 0]], p['v'][p['f'][:, 2]] - p['v'][p['f'][:, 0]])
    if (fn * (c - centre(c))).sum() < 0: p['f'] = p['f'][:, ::-1]
    p['n'] = normals(p['v'], p['f']); return p


def bvh(*ps): 
    q = join(*[{k: p[k] for k in ('v', 'n', 'uv', 'w', 'f')} for p in ps]); return BVHTree.FromPolygons(q['v'].tolist(), q['f'].tolist())


def decal(tree, ys, left, right, nx, off, side=1, uvcell='white', uvr=(0, 0, 1, 1), bone='body', ymap=None):
    """A strip that hugs the surface: x runs left(y)..right(y); side 1 = front, -1 = back."""
    V, U = [], []
    for j, y in enumerate(ys):
        last = None
        for i in range(nx):
            t = i / (nx - 1); x = left(y) * (1 - t) + right(y) * t
            h = tree.ray_cast(Vector((x, y, side * 1.0)), Vector((0, 0, -side)))
            z = h[0].z if h[0] else last
            if z is None: z = side * .1
            last = z; V.append((x, y, z + side * off))
            U.append((uvr[0] + (t if side > 0 else 1 - t) * uvr[2], uvr[1] + j / (len(ys) - 1) * uvr[3]))
    p = part(V, grid_faces(nx, len(ys), side < 0), cell(np.array(U), uvcell), bone=bone)
    return p


def tube(path, rad, seg, uvcell, bone=None, w=None, flat=1.0, vr=(0, 1), cap=True, up=(0, 0, 1)):
    path = np.array(path, float); n = len(path); V, U = [], []
    for i in range(n):
        d = path[min(i + 1, n - 1)] - path[max(i - 1, 0)]; d /= np.linalg.norm(d) + 1e-9
        a = np.cross(d, up); 
        if np.linalg.norm(a) < 1e-3: a = np.cross(d, (1, 0, 0))
        a /= np.linalg.norm(a); b = np.cross(d, a)
        for k in range(seg + 1):
            t = 2 * math.pi * k / seg; r = rad[i]
            V.append(path[i] + a * math.cos(t) * r + b * math.sin(t) * r * flat); U.append((k / seg, 1 - (vr[0] + (vr[1] - vr[0]) * i / (n - 1))))
    p = part(V, grid_faces(seg + 1, n), cell(np.array(U), uvcell), bone=bone, w=w)
    ax = lambda c: path[np.argmin(((c[:, None] - path[None]) ** 2).sum(2), 1)]
    return outward(p, ax)


# ------------------------------------------------------------------ load
bpy.ops.wm.read_factory_settings(use_empty=True)
M = Model('Base_Male', 'M'); F = Model('Base_Female', 'F'); HM = Model('HairSample_Male', 'M'); HF = Model('HairSample_Female', 'F')
SEX = {'M': M, 'F': F}
# girth ratios (arm, leg, torso) when dressing the other body
G_MF = (.90, 1.0, .90); G_FM = (1.12, 1.0, 1.10)
parts = {'M': {}, 'F': {}}; hair = {}; meta = {'joints': {}, 'tris': {}}
J = {s: joints(m) for s, m in SEX.items()}

# ---- bare skin
for s, m in SEX.items():
    p = m.get('Body', ['Body_00_SKIN'])
    dom = np.array([kind(n) for n in p['names']]); ix = {n: i for i, n in enumerate(p['names'])}
    fw = p['w'][p['f']].mean(1); c = fc(p)
    g = lambda *ns: sum(fw[:, ix[n]] for n in ns)
    up = g('UpperArmL', 'UpperArmR'); lo = g('LowerArmL', 'LowerArmR'); arm = fw[:, dom == 'arm'].sum(1); leg = fw[:, dom == 'leg'].sum(1)
    hd = g('Head'); nk = g('Neck')
    skin = lambda mask: (lambda q: q.update(uv=cell(q['uv'], 'body' + s)) or pose(q, m))(sub(p, mask))
    P = parts[s]; h = m.head
    hands = arm - up - lo > .5
    P['skinUpperArm'] = skin((arm > .5) & (np.abs(c[:, 0]) < abs(h['LowerArmL'][0]) + .01) & ~hands)
    P['skinForearm'] = skin((arm > .5) & (np.abs(c[:, 0]) >= abs(h['LowerArmL'][0]) - .03) & ~hands)
    P['skinNeck'] = skin((arm < .5) & (hd < .97) & (c[:, 1] > h['Neck'][1] - .11) & (leg < .1))
    P['skinScalp'] = skin((hd >= .97))
    axis = np.hypot(c[:, 0], c[:, 2] - h['Neck'][2])
    column = (arm < .5) & (hd < .97) & (leg < .1) & (c[:, 1] > h['Neck'][1] - .05) & (axis < .085)
    P['skinNeckCol'] = skin(column)
    # cloth over the collarbones, closing the wide neckline left once the hood is gone
    q = skin((arm < .75) & (hd < .5) & (leg < .1) & (c[:, 1] > h['Neck'][1] - .10) & (axis < .175) & ~((axis < .066) & (c[:, 1] > h['Neck'][1] - .012)))
    q['v'] = q['v'] + q['n'] * .007; q['uv'] = cell(np.full((len(q['v']), 2), .5), 'plainflat'); P['yokeFill'] = q
    kneeY = h['LowerLegL'][1]
    P['skinThigh'] = clampy(skin((leg > .5) & (c[:, 1] > kneeY - .02) & (c[:, 1] < h['UpperLegL'][1] - .07)), h['UpperLegL'][1] - .125, below=True)
    P['skinKnee'] = clampy(skin((leg > .5) & (c[:, 1] > kneeY - .02) & (c[:, 1] < kneeY + .16)), kneeY + .10, below=True)
    P['skinShin'] = skin((leg > .5) & (c[:, 1] <= kneeY + .02) & (c[:, 1] > .10))
    q = clampy(skin((leg > .5) & (c[:, 1] < .24) & (c[:, 1] > .075)), .195, below=True); q['v'] = q['v'] + q['n'] * .004; q['uv'] = cell(np.full((len(q['v']), 2), .5), 'plainflat'); P['sock'] = q
    # hands are over half the body's triangles: thin them out
    lim = abs(h['HandL'][0]) - .012
    H = m.get('Body', ['Body_00_SKIN'], keep=lambda x, y, z: abs(x) > lim, target=900)
    H['uv'] = cell(H['uv'], 'body' + s); P['skinHand'] = pose(H, m)

# ---- clothes from the samples, fitted to both bodies
T = {}
T['hood_all'] = (HM, HM.get('Body', ['Tops_01_CLOTH'], target=2300), 'hoodie')
T['pants'] = (M, M.get('Body', ['Bottoms_01_CLOTH'], target=950), 'pants')
T['shorts'] = (M, M.get('Body', ['Bottoms_01_CLOTH'], cut=M.head['LowerLegL'][1] + .075), 'pants')
T['under'] = (M, M.get('Body', ['Bottoms_01_CLOTH'], cut=M.head['UpperLegL'][1] - .15), 'pants')
T['skirt'] = (F, F.get('Body', ['Bottoms_01_CLOTH']), 'skirt')
T['dress'] = (HF, HF.get('Body', ['Tops_01_CLOTH'], target=1700), 'dress')
T['shoes'] = (HF, HF.get('Body', ['Shoes_01_CLOTH']), 'shoes')
raw = {}
for nm, (a, p, ce) in T.items():
    for s, b in SEX.items():
        girth = (1, 1, 1) if a.sex == s else G_MF if s == 'F' else G_FM
        if nm == 'shoes' and s == 'M': girth = (1, 1.12, 1)
        if nm in ('pants', 'shorts') and s == 'F': girth = (1, .97, .97)
        q = refit(p, a, b, girth) if a.sex != s else dict(p, w=remap(p, b), names=b.names)
        q['uv0'] = q['uv']; raw[nm, s] = q
        r = pose(q, b); r['uv'] = cell(q['uv'], ce); r['uv0'] = q['uv']; parts[s][nm] = r

for s in 'MF':
    P = parts[s]; j = J[s]
    # skirts swing with the thighs, more towards the hem
    for nm in ('skirt', 'dress'):
        p = P[nm]; v = p['v']; leg = p['w'][:, 6:].sum(1) > -1
        if nm == 'skirt': wy = j['hipL'][1] + .06; v[:, 1] = np.where(v[:, 1] < wy, wy + (v[:, 1] - wy) * 1.42, v[:, 1])
        t = .62 * smooth(j['hipL'][1] + .06, j['kneeL'][1] + .05, v[:, 1]) if False else .62 * np.clip((j['hipL'][1] + .05 - v[:, 1]) / (j['hipL'][1] - j['kneeL'][1]), 0, 1)
        t = np.where(p['w'][:, 2:6].sum(1) > .3, 0, t); L = smooth(-.10, .10, v[:, 0]); W = p['w'].copy(); keep = t > 0
        W[keep] = 0; W[keep, 0] = 1 - t[keep]; W[keep, 6] = (t * L)[keep]; W[keep, 8] = (t * (1 - L))[keep]; p['w'] = W

    # hoodie = hood + top; the top alone is the base for every other fitted garment
    p = P['hood_all']; uv = p['uv0'][p['f']].mean(1); c = fc(p)
    hood = (uv[:, 1] > .545) & (np.abs(uv[:, 0] - .5) < .275)
    P['hood'] = sub(p, hood); strs = ~hood & (c[:, 2] > j['armL'][2] + .05) & (uv[:, 1] < .62) & (uv[:, 1] > .36) & (np.abs(np.abs(uv[:, 0] - .5) - .155) < .024) & (p['w'][p['f']].mean(1)[:, 2:6].sum(1) < .2)
    P['drawstring'] = sub(p, strs); P['drawstring']['uv'] = cell(np.full((len(P['drawstring']['v']), 2), .5), 'plainflat'); top = sub(p, ~hood & ~strs); P['hoodieTop'] = top; print('@@ strings', s, strs.sum())
    f0 = sub(dict(top, uv0=top['uv']), np.ones(len(top['f']), bool))
    plain = dict(top); x, y, w, h_ = CELL['hoodie']; X, Y, _, _ = CELL['plain']
    plain['uv'] = top['uv'] + np.array([(X - x) / A, -(Y - y) / A])
    tu = sub(p, ~hood & ~strs)['uv0'][top['f']].mean(1) if False else p['uv0'][p['f'][~hood & ~strs]].mean(1); slv = (np.abs(tu[:, 0] - .5) > .215) & (tu[:, 1] > .57)   # sleeves are their own UV islands
    tw = plain['w'][:, 2:6].sum(1)
    hem = plain['v'][tw < .3][:, 1].min()
    q = P['pants']; v = q['v']; c0 = v[v[:, 1] < .16]
    for sd in (1, -1):   # trouser hems drape over the shoe
        a = c0[c0[:, 0] * sd > 0].mean(0); m_ = v[:, 0] * sd > 0; k = 1 + (.30 if s == 'F' else .14) * (1 - smooth(.07, .30, v[m_, 1])); v[m_, 0] = a[0] + (v[m_, 0] - a[0]) * k; v[m_, 2] = a[2] + .010 * (k - 1) / .3 + (v[m_, 2] - a[2]) * k
    # bottoms tuck in under the top's hem
    for nm in ('pants', 'shorts', 'under', 'skirt'):
        q = P[nm]; v = q['v']; k = 1 - (.20 if nm == 'skirt' else .12) * smooth(hem - .06, hem + .03, v[:, 1]); v[:, 0] *= k; v[:, 2] = j['body'][2] + (v[:, 2] - j['body'][2]) * k; q['n'] = normals(v, q['f'])
    skinb = parts[s]
    fb = join(*[{k: skinb[q][k] for k in ('v', 'n', 'uv', 'w', 'f')} for q in ('skinUpperArm', 'skinForearm')])

    def slim(p, torso, sleeve):
        """Pull a garment in towards its own axis: torso axis is x=0, sleeve axis runs along the arm."""
        v = p['v'].copy(); aw = p['w'][:, 2:6].sum(1); yy = v[:, 1]
        z0 = j['body'][2] - .0
        v[:, 0] = np.where(aw < .5, v[:, 0] * (torso + (1 - torso) * smooth(j['armL'][1] - .16, j['armL'][1] - .02, yy)), v[:, 0])
        v[:, 2] = np.where(aw < .5, z0 + (v[:, 2] - z0) * (torso + (1 - torso) * smooth(j['armL'][1] - .16, j['armL'][1], yy)), v[:, 2])
        for sd, a, e, hnd in ((1, 'armL', 'elL', 'handL'), (-1, 'armR', 'elR', 'handR')):
            m_ = (aw >= .5) & (v[:, 0] * sd > 0); y_ = v[m_, 1]
            pts = np.array([j[hnd], j[e], j[a]]); ax = np.interp(y_, pts[:, 1], pts[:, 0]); az = np.interp(y_, pts[:, 1], pts[:, 2])
            k = sleeve + (1 - sleeve) * smooth(j[a][1] - .09, j[a][1], y_)
            v[m_, 0] = ax + (v[m_, 0] - ax) * k; v[m_, 2] = az + (v[m_, 2] - az) * k
        q = dict(p); q['v'] = v; q['n'] = normals(v, p['f']); return q

    def split(p, nm):
        P[nm + 'Body'] = sub(p, ~slv); P[nm + 'Sleeve'] = sub(p, slv)

    split(slim(plain, .93, .86), 'top')
    # t-shirt: closer fit, sleeves cut above the elbow
    cuty = j['elL'][1] + .085; q = slim(plain, .86, .92); q = clampy(q, cuty, mask=q['w'][:, 2:6].sum(1) > .5); q['n'] = normals(q['v'], q['f']); P['tee'] = q

    # ---- collars, plackets, badges: strips laid on the surface
    nY = j['neck'][1]; neckc = np.array([0, nY, j['neck'][2]])
    base = P['topBody']; tr = bvh(base, P['yokeFill']); trT = bvh(P['tee'], P['yokeFill']); trH = bvh(P['hoodieTop'], P['hood'])

    def collar(rx, rz, y0, y1, flare, seg=22, open_=0.0, thick=.006, lean=0.0, cellname='white', dz=0):
        """Standing band around the neck, optionally open at the front."""
        V, U = [], []; prof = [(0, 0), (.5, .012 * flare), (1, 0), (1, -thick), (0, -thick)]
        a0 = math.pi / 2 + open_; a1 = math.pi / 2 + 2 * math.pi - open_
        for q_, (t, o) in enumerate(prof):
            for i in range(seg + 1):
                a = a0 + (a1 - a0) * i / seg; ca, sa = math.cos(a), math.sin(a)
                yy = y0 + (y1 - y0) * t - .028 * max(sa, 0) * (1 - t * .5) + .012 * max(-sa, 0)
                V.append((ca * (rx + o - lean * t), yy, neckc[2] + dz + sa * (rz + o - lean * t))); U.append((i / seg, t))
        q = part(V, grid_faces(seg + 1, len(prof)), cell(np.array(U), cellname)); return outward(q, lambda c: np.stack([0 * c[:, 0], c[:, 1], 0 * c[:, 0] + neckc[2] + dz], 1))
    kx = 1 if s == 'M' else .93
    P['crew'] = collar(.084 * kx, .083 * kx, nY - .042, nY + .010, 1, lean=.017)
    P['collarBand'] = collar(.074 * kx, .074 * kx, nY - .025, nY + .038, .6, open_=.22, lean=.012)
    P['ribCollar'] = collar(.085 * kx, .084 * kx, nY - .042, nY + .024, 1.2, lean=.018)
    yT, yB = nY - .035, hem + .012
    ys = np.linspace(yB, yT, 16); wV = lambda y: .012 + .062 * smooth(yB + .16, yT, y)
    ys_ = np.linspace(hem + .05, yT, 18)
    P['shirtPanel'] = decal(tr, ys, lambda y: -wV(y), wV, 8, .007, uvcell='plainflat')
    P['openPanel'] = decal(tr, ys_, lambda y: -.034 - .02 * smooth(yB, yT, y), lambda y: .034 + .02 * smooth(yB, yT, y), 7, .007, uvcell='plainflat')
    lap = []
    for sd in (-1, 1):
        ys2 = np.linspace(yB + .17, yT + .012, 10)
        ed = lambda y, o, sd=sd: sd * (wV(y) - .003 + o * (.012 + .040 * math.sin(math.pi * min(1, max(0, (y - ys2[0]) / (ys2[-1] - ys2[0]))) ** .8)))
        lap.append(decal(tr, ys2, lambda y: min(ed(y, 0), ed(y, 1)), lambda y: max(ed(y, 0), ed(y, 1)), 4, .010, uvcell='plainflat'))
    P['lapels'] = join(*lap)
    P['tie'] = join(decal(tr, np.linspace(yB + .20, yT - .012, 9), lambda y: -.011 - .013 * smooth(yT, yB + .22, y) * smooth(yB + .195, yB + .235, y), lambda y: .011 + .013 * smooth(yT, yB + .22, y) * smooth(yB + .195, yB + .235, y), 3, .009),
                    decal(tr, np.linspace(yT - .02, yT + .006, 3), lambda y: -.016, lambda y: .016, 3, .014))
    P['buttons'] = join(*[decal(tr, np.linspace(yB + .13 - k * .075, yB + .142 - k * .075, 3), lambda y: .012, lambda y: .024, 3, .012) for k in range(2)])
    P['zip'] = decal(tr, np.linspace(hem + .05, yT + .01, 14), lambda y: -.0055, lambda y: .0055, 2, .006)
    P['placket'] = decal(tr, np.linspace(yB + .22, yT + .004, 8), lambda y: -.013, lambda y: .013, 3, .006)
    P['letter'] = decal(tr, np.linspace(nY - .20, nY - .115, 4), lambda y: .045, lambda y: .125, 4, .005, uvcell='letter')
    P['print'] = decal(trT, np.linspace(nY - .30, nY - .12, 7), lambda y: -.085, lambda y: .085, 7, .004, uvcell='print')
    # varsity / jacket ribs: the hem and cuffs of the top, picked out by height
    def bandring(p, y0, y1, off, sd=0, seg=30, nr=4):
        if sd: p = sub(p, p['v'][p['f'][:, 0], 0] * sd > 0)
        far = .13 if sd else .4; tree = bvh(p); q = p['v'][(p['v'][:, 1] < y1 + .01) & ((p['v'][:, 0] * sd > 0) if sd else True)]; c0 = np.array([(q[:, 0].max() + q[:, 0].min()) / 2, 0, (q[:, 2].max() + q[:, 2].min()) / 2]); V, U = [], []
        for r_ in range(nr):
            y = y0 + (y1 - y0) * r_ / (nr - 1); o = off if 0 < r_ < nr - 1 else 0
            for i in range(seg + 1):
                a = 2 * math.pi * i / seg; d = Vector((math.cos(a), 0, math.sin(a))); ce = Vector((c0[0], max(y, y0 + .008), c0[2])); h = tree.ray_cast(ce + d * far, -d, far)
                rr = (Vector((h[0].x, 0, h[0].z)) - Vector((c0[0], 0, c0[2]))).length if h[0] else .05
                V.append((c0[0] + d.x * (rr + o + .002), y, c0[2] + d.z * (rr + o + .002))); U.append((i / seg, r_ / (nr - 1)))
        w = np.zeros((len(V), 10)); w[:, 0 if not sd else 3 if sd > 0 else 5] = 1
        return outward(part(V, grid_faces(seg + 1, nr), cell(np.array(U), 'plainflat'), w=w), lambda c: np.stack([0 * c[:, 0] + c0[0], c[:, 1], 0 * c[:, 0] + c0[2]], 1))
    P['topHem'] = bandring(P['topBody'], hem - .004, hem + .048, .005)
    cy = np.quantile(P['topSleeve']['v'][:, 1], .02); P['topCuff'] = join(*[bandring(P['topSleeve'], cy - .004, cy + .036, .004, sd, 14) for sd in (1, -1)]); P['topSleeve'] = clampy(P['topSleeve'], cy + .004)

    # kurta skirt: a flared tube from the hem to the knee with side slits
    V, U, W = [], [], []; n = 28; tb = P['topHem']['v']; rx = np.abs(tb[:, 0]).max(); zc = (tb[:, 2].max() + tb[:, 2].min()) / 2; rz = (tb[:, 2].max() - tb[:, 2].min()) / 2
    kb = j['kneeL'][1] + .06; ktop = hem + .13; nr = 8; rx = np.abs(tb[:, 0]).max() * 1.0
    for r_ in range(nr):
        t = r_ / (nr - 1); y = ktop + (kb - ktop) * t
        for i in range(n + 1):
            a = 2 * math.pi * i / n; fold = 1 + .035 * t * math.sin(a * 7)
            x = math.cos(a) * rx * (1.0 + .16 * t) * fold; z = zc + math.sin(a) * rz * (1.02 + .20 * t) * fold
            V.append((x, y, z)); U.append((i / n * .9 + .05, .45 - t * .4)); q_ = .55 * t; Lw = float(smooth(-.09, .09, x)); w = np.zeros(10); w[0] = 1 - q_; w[6] = q_ * Lw; w[8] = q_ * (1 - Lw); W.append(w)
    P['kurtaSkirt'] = outward(part(V, grid_faces(n + 1, nr), cell(np.array(U), 'dress'), w=np.array(W)), lambda c: np.stack([0 * c[:, 0], c[:, 1], 0 * c[:, 0] + zc], 1))

    # ---- puffers, modelled as stacked down baffles
    def puffer(rows, ytop, ybot, ease, amp, cellname='puff', seg=32, yoke=None, boxy=0.0, boost=1.0):
        """Torso: each baffle is a pillow between two stitched seams. yoke = height above which the panel is flat."""
        src = join(*[{k: q[k] for k in ('v', 'n', 'uv', 'w', 'f')} for q in (P['topBody'],)]); v = src['v']
        sh = j['armL']; 
        def ring(y):
            b = v[(np.abs(v[:, 1] - min(max(y, hem + .02), sh[1] - .10)) < .03)]
            ax = np.abs(b[:, 0]).max(); zf, zb = b[:, 2].max(), b[:, 2].min(); return ax, (zf - zb) / 2, (zf + zb) / 2
        ym = np.linspace(ybot, sh[1] - .10, 9); R = np.array([ring(y) for y in ym]); mid = np.median(R, 0); R[:, 0] = np.minimum(R[:, 0], mid[0] * .97); R[:, 1] = np.minimum(R[:, 1], mid[1]); R[:, 2] = mid[2]; R[:, 0] = R[:, 0] * (1 - boxy) + min(mid[0], sh[0] + .02) * boxy
        nx, nz = .070 * kx, .068 * kx
        V, U, vis = [], [], []; K = 5; tot = rows * K + 1
        for r_ in range(tot):
            t = r_ / (tot - 1); y = ybot + (ytop - ybot) * t; b_ = min(r_ // K, rows - 1); u_ = (r_ - b_ * K) / K
            bul = (math.sin(math.pi * u_) ** .55 if 0 < u_ < 1 else 0)
            a_, d_, c_ = [np.interp(y, ym, R[:, q]) for q in range(3)]
            shy = smooth(sh[1] - .06, ytop, y) ; wide = (sh[0] + .012) if s == 'M' else (sh[0] + .010)
            ax = (a_ + ease) * (1 - smooth(ym[-1], sh[1] - .03, y)) + (wide + .012 + ease * .35) * smooth(ym[-1], sh[1] - .03, y)
            # shoulders slope in to the neck
            tt = np.clip((y - (sh[1] - .025)) / (ytop - sh[1] + .025), 0, 1); ax = ax + (nx + .012 - ax) * (tt ** 1.35)
            dz = (d_ + ease * .85); dz = dz + (nz + .012 - dz) * (np.clip((y - (sh[1] - .09)) / (ytop - sh[1] + .09), 0, 1) ** 1.7); cz = c_ + (neckc[2] - c_) * smooth(sh[1] - .1, ytop, y)
            gather = 1 - .07 * (1 - smooth(0, 1.1 / rows, t)); ax *= gather; dz *= gather
            for i in range(seg + 1):
                th = 2 * math.pi * i / seg + math.pi / 2; ca, sa = math.cos(th), math.sin(th); e = 2 / 2.35
                X = math.copysign(abs(ca) ** e, ca); Z = math.copysign(abs(sa) ** e, sa)
                puck = 1 + .10 * math.sin(i * 2.4 + b_ * 1.9) * (1 if i not in (0, seg) else 0)
                dent = 1 - .55 * math.exp(-((min(i, seg - i)) / 1.1) ** 2)       # pinched in at the zip
                o = amp * bul * puck * dent * (.55 if tt > 0 else 1)
                V.append((X * (ax + o), y - .004 * bul, cz + Z * (dz + o))); U.append(((i / seg * 2) % 1.0001 if i < seg else 1.0, u_ if r_ < tot - 1 else 1)); 
        V = np.array(V).reshape(tot, seg + 1, 3); U = np.array(U).reshape(tot, seg + 1, 2)
        # one strip per baffle so each gets the whole stitched-panel texture
        ps = []
        for b_ in range(rows):
            vv = V[b_ * K:(b_ + 1) * K + 1]; h2 = seg // 2
            for lo_, hi_ in ((0, h2), (h2, seg)):
                q = vv[:, lo_:hi_ + 1]; uu = np.stack(np.meshgrid(np.linspace(0, 1, hi_ - lo_ + 1), np.linspace(0, 1, K + 1)), -1)
                pp = part(q.reshape(-1, 3), grid_faces(hi_ - lo_ + 1, K + 1), cell(uu.reshape(-1, 2), cellname)); pp['b'] = b_; ps.append(pp)
        full = join(*ps); full = outward(full, lambda c: np.stack([0 * c[:, 0], c[:, 1], 0 * c[:, 0] + neckc[2]], 1)); return full, V

    def sleeve(sd, rows, r0, r1, amp, K=5, seg=14, cellname='puff'):
        a, e, h_ = (j[k + ('L' if sd > 0 else 'R')] for k in ('arm', 'el', 'hand'))
        L1 = np.linalg.norm(e - a); L2 = np.linalg.norm(h_ - e) - .008; start = -.045; L = L1 + L2 - start; ps = []
        d1 = (e - a) / L1; d2 = (h_ - e) / np.linalg.norm(h_ - e); inward = np.array([-sd * .012, 0, 0])
        for b_ in range(rows):
            V, U, W = [], [], []
            for r_ in range(K + 1):
                u_ = r_ / K; t = (b_ + u_) / rows; l = start + L * t
                c = a + d1 * l if l < L1 else e + d2 * (l - L1)
                m_ = smooth(L1 - .05, L1 + .05, l); d = d1 * (1 - m_) + d2 * m_; d /= np.linalg.norm(d)
                x_ = np.cross(d, (0, 0, 1)); x_ /= np.linalg.norm(x_); z_ = np.cross(x_, d)
                bul = math.sin(math.pi * u_) ** .55 if 0 < u_ < 1 else 0
                cap = math.sqrt(max(0, 1 - (1 - min(1, (l - start) / .062)) ** 2)) if l < start + .062 else 1
                r = (r0 + (r1 - r0) * t)
                for i in range(seg + 1):
                    th = 2 * math.pi * i / seg; o = amp * bul * (1 + .16 * math.sin(i * 2.7 + b_ * 2.1) * (0 if i in (0, seg) else 1))
                    V.append(c + inward * (1 - smooth(0, .12, l)) + (x_ * math.cos(th) + z_ * math.sin(th) * 1.06) * max(.002, (r + o) * cap)); U.append((i / seg, u_)); w = np.zeros(10); w[2 if sd > 0 else 4] = 1 - m_; w[3 if sd > 0 else 5] = m_; W.append(w)
            ps.append(part(V, grid_faces(seg + 1, K + 1), cell(np.array(U), cellname), w=np.array(W)))
        for q in ps: outward(q, lambda c: a + np.clip(((c - a) @ (h_ - a)) / ((h_ - a) @ (h_ - a)), 0, 1)[:, None] * (h_ - a))
        return ps

    def pcollar(rx, rz, y0, y1, rows, amp, open_=.16, seg=22, cellname='puff'):
        ps = []; K = 4
        for lay, sgn in (('o', 1), ('i', -1)):
            for b_ in range(rows if sgn > 0 else 1):
                V, U = [], []; kk = K if sgn > 0 else 2
                for r_ in range(kk + 1):
                    u_ = r_ / kk; t = (b_ + u_) / (rows if sgn > 0 else 1); bul = math.sin(math.pi * u_) ** .6 if 0 < u_ < 1 else 0
                    o = amp * bul if sgn > 0 else -.016 * min(1, 6 * (1 - t) if t > .5 else 1)
                    for i in range(seg + 1):
                        a = math.pi / 2 + open_ + (2 * math.pi - 2 * open_) * i / seg; ca, sa = math.cos(a), math.sin(a)
                        yy = y0 + (y1 - y0) * t - .020 * max(sa, 0) - .012 * max(sa, 0) * t
                        V.append((ca * (rx + o + .006 * t), yy, neckc[2] + .004 + sa * (rz + o + .006 * t))); U.append((i / seg, u_))
                q = part(V, grid_faces(seg + 1, kk + 1, sgn < 0), cell(np.array(U), cellname)); ps.append(q)
        for q in ps[:-1]: outward(q, lambda c: np.stack([0 * c[:, 0], c[:, 1], 0 * c[:, 0] + neckc[2]], 1))
        return join(*ps)

    ks = 1 if s == 'M' else .9
    ytop = nY - .004
    body, _ = puffer(7, ytop, hem + .045, .010 * ks, .021 * ks); P['pufBody'] = body
    P['pufSleeve'] = join(*sleeve(1, 8, .058 * ks, .044 * ks, .014 * ks), *sleeve(-1, 8, .058 * ks, .044 * ks, .014 * ks))
    P['pufCollar'] = pcollar(.078 * kx, .078 * kx, nY - .025, nY + .058, 2, .013)
    tp = bvh(body); zt = nY - .012
    P['pufZip'] = decal(tp, np.linspace(hem + .048, zt, 30), lambda y: -.008, lambda y: .008, 3, .003)
    P['pufPull'] = decal(tp, np.linspace(zt - .045, zt - .012, 3), lambda y: -.005, lambda y: .005, 2, .010)
    # Nuptse-style: boxier, fewer and bigger baffles, contrast shoulder yoke
    body, _ = puffer(6, ytop, hem + .075, .016 * ks, .030 * ks, boxy=.7)
    c = fc(body); rows_y = np.linspace(hem + .075, ytop, 7); yk = rows_y[4]
    nf = len(body['f']) // 6; row = np.arange(len(body['f'])) // nf
    P['nupBody'] = sub(body, row < 4); P['nupYoke'] = sub(body, row >= 4)
    SL, SR = sleeve(1, 6, .062 * ks, .046 * ks, .019 * ks), sleeve(-1, 6, .062 * ks, .046 * ks, .019 * ks)
    P['nupSleeve'] = join(*SL[2:], *SR[2:]); P['nupCap'] = join(*SL[:2], *SR[:2])
    P['nupCollar'] = pcollar(.080 * kx, .080 * kx, nY - .025, nY + .066, 2, .016)
    tn = bvh(body)
    P['nupZip'] = decal(tn, np.linspace(hem + .078, zt, 30), lambda y: -.008, lambda y: .008, 3, .003)
    P['nupPull'] = decal(tn, np.linspace(zt - .045, zt - .012, 3), lambda y: -.005, lambda y: .005, 2, .010)
    lw = .078 * ks; lh = lw * .5; ly = yk + .045
    P['nupLogo'] = join(decal(tn, np.linspace(ly, ly + lh, 5), lambda y: .040, lambda y: .040 + lw, 6, .004, uvcell='logo'),
                        decal(tn, np.linspace(ly + .03, ly + .03 + lh, 5), lambda y: -.050 - lw, lambda y: -.050, 6, .004, side=-1, uvcell='logo'))
    # backpack, with straps that follow whichever top is worn
    def pack(tree, nm):
        zb = min((tree.ray_cast(Vector((x, y, -1)), Vector((0, 0, 1)))[0] or Vector((0, 0, 0))).z for x in (-.08, 0, .08) for y in (nY - .12, nY - .25, nY - .36))
        def rbox(cx, cy, cz, sx, sy, sz, e=4.0, nu=18, nv=11):
            V, U = [], []
            pw = lambda t, e: math.copysign(abs(t) ** (2 / e), t)
            for q in range(nv):
                ph = -math.pi / 2 + math.pi * q / (nv - 1)
                for i in range(nu + 1):
                    th = 2 * math.pi * i / nu; V.append((cx + sx * pw(math.cos(ph), e) * pw(math.cos(th), e), cy + sy * pw(math.sin(ph), e), cz + sz * pw(math.cos(ph), e) * pw(math.sin(th), e))); U.append((i / nu, q / (nv - 1)))
            return outward(part(V, grid_faces(nu + 1, nv), cell(np.array(U), 'white')), lambda c: np.array([[cx, cy, cz]]))
        P[nm] = rbox(0, nY - .235, zb - .062, .145 * kx, .205, .072)
        P[nm + 'Trim'] = join(rbox(0, nY - .305, zb - .132, .112 * kx, .100, .030), *[decal(tree, np.linspace(nY - .36, nY - .015, 14), lambda y, sd=sd: sd * (.092 * kx - .012 * smooth(nY - .1, nY, y) + .050 * (1 - smooth(nY - .36, nY - .20, y))) - .019, lambda y, sd=sd: sd * (.092 * kx - .012 * smooth(nY - .1, nY, y) + .050 * (1 - smooth(nY - .36, nY - .20, y))) + .019, 4, .009) for sd in (-1, 1)])
    pack(bvh(P['topBody'], P['hood']), 'pack'); pack(bvh(body), 'packPuf')
    # lanyard
    ln = lambda y: .004 + .055 * smooth(nY - .27, nY - .02, y)
    P['lanyard'] = join(*[decal(tr, np.linspace(nY - .27, nY - .03, 10), lambda y, sd=sd: sd * ln(y) - .006, lambda y, sd=sd: sd * ln(y) + .006, 2, .014) for sd in (-1, 1)])
    P['idcard'] = decal(tr, np.linspace(nY - .36, nY - .27, 3), lambda y: -.032, lambda y: .032, 3, .016)
    P['vis'] = None; del P['vis']
    P['visVest'] = sub(slim(plain, 1.0, 1.0), (plain['w'][plain['f']].mean(1)[:, 2:6].sum(1) < .35)); q = P['visVest']; q['v'] = q['v'] + q['n'] * .008
    P['visTape'] = join(*[decal(bvh(q), np.linspace(y_, y_ + .035, 2), lambda y: -.13 * kx, lambda y: .13 * kx, 9, .004, side=sd) for y_ in (nY - .24, nY - .36) for sd in (1, -1)])
    del P['hood_all']

# ------------------------------------------------------------------ faces with blink / smile / talk shapes
KEYS = (('blink', 11), ('smile', 34), ('brow', 6), ('talk', 28), ('wide', 21), ('eyefun', 14), ('lift', 10), ('soft', 7))
for s, m in SEX.items():
    j = J[s]['head']
    for nm, mat, ce in (('Skin', 'Face_00_SKIN', 'face' + s), ('Mouth', 'FaceMouth', 'mouth'), ('Iris', 'EyeIris', 'iris'), ('Shine', 'EyeHighlight', 'shine'), ('White', 'EyeWhite', 'white_eye'),
                        ('Line', 'FaceEyeline', 'line' + s), ('Lash', 'FaceEyelash', 'lash' + s), ('Brow', 'FaceBrow', 'brow' + s)):
        p = m.get('Face', [mat], keys=KEYS); q = pose(p, m); q['keys'] = p['keys']; q['uv0'] = p['uv']; q['uv'] = cell(p['uv'], ce)
        K_ = q['keys']; wide = .50 if s == 'M' else .25; q['v'] = q['v'] + K_['wide'] * wide + K_['lift'] * .25 + K_['soft'] * (.55 if s == 'F' else .2); K_['blink'] = K_['blink'] - K_['wide'] * wide
        K_['smile'] = K_['smile'] + .8 * K_['brow'] + .22 * K_['eyefun']
        for k in ('wide', 'brow', 'eyefun', 'lift', 'soft'): K_.pop(k)
        if nm == 'Skin':  # anime faces shade like a smooth ball, not like real cheekbones
            c = np.array([0, q['v'][:, 1].mean() + .01, j[2] + .015]); d = (q['v'] - c) * np.array([1, .75, 1.0]); d /= np.linalg.norm(d, axis=1, keepdims=True); q['n'] = d * .88 + q['n'] * .12; q['n'] /= np.linalg.norm(q['n'], axis=1, keepdims=True)
            b = {k: q[k] for k in q}; b['uv'] = cell(p['uv'], 'beard'); b['v'] = q['v'] + normals(q['v'], q['f']) * .0022; b['f'] = q['f'][p['uv'][q['f']].mean(1)[:, 1] < .52]; b['uv0'] = b['uv']; parts[s]['faceBeard'] = sub(b, np.ones(len(b['f']), bool))
        elif nm != 'Mouth':
            d = q['v'] - np.array([0, q['v'][:, 1].mean(), j[2]]); q['n'] = d / np.linalg.norm(d, axis=1, keepdims=True)
        q.pop('uv0', 0); parts[s]['face' + nm] = q
    parts[s]['faceBeard'].pop('uv0', 0)
fbox = {s: (parts[s]['faceSkin']['v'].min(0), parts[s]['faceSkin']['v'].max(0)) for s in 'MF'}

# ------------------------------------------------------------------ hair (stored once, in the female head's space)
def to_f(v, box):
    a0, a1 = box; b0, b1 = fbox['F']; k = (b1 - b0) / (a1 - a0); return (v - (a0 + a1) / 2) * k + (b0 + b1) / 2


hm = {'D': Model('AvatarSample_D', 'F'), 'P': Model('AvatarSample_F', 'F'), 'L': Model('Sendagaya_Shino', 'F'), 'S': Model('Sakurada_Fumiriya', 'M'), 'T': HF, 'K': HM}


def load_hair(k, mats, target, sel=None):
    m = hm[k]; ob = next(n for n in m.obs if n.startswith('Hair'))
    f = m.get('Face', ['Face_00_SKIN']); box = (f['v'].min(0), f['v'].max(0)); g = m.obs[ob].data
    # choose whole locks before thinning
    p = m.get(ob, mats, target=None); p['v'] = to_f(p['v'], box); lab = islands(p); keep = np.ones(len(p['f']), bool)
    if sel:
        for l in np.unique(lab):
            v = p['v'][p['f'][lab == l]].reshape(-1, 3)
            if not sel(v.min(0) - C, v.max(0) - C, v.mean(0) - C): keep[lab == l] = False
    return thin(sub(p, keep), target)


def islands(p):
    _, inv = np.unique(np.round(p['v'], 5), axis=0, return_inverse=True); inv = inv.ravel(); par = list(range(inv.max() + 1))
    def fd(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for a, b, c in inv[p['f']]: par[fd(a)] = fd(b); par[fd(b)] = fd(c)
    return np.array([fd(inv[f[0]]) for f in p['f']])


def thin(p, target):
    """Collapse-decimate, keeping the dense mesh's smooth normals."""
    me = bpy.data.meshes.new('t'); me.from_pydata(p['v'].tolist(), [], p['f'].tolist()); ul = me.uv_layers.new(); ul.data.foreach_set('uv', p['uv'][p['f'].ravel()].astype('f').ravel())
    o = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(o)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    kd = KDTree(len(me.vertices)); nn = [v.normal.copy() for v in me.vertices]
    for v in me.vertices: kd.insert(v.co, v.index)
    kd.balance()
    if target < len(me.polygons):
        o.modifiers.new('d', 'DECIMATE').ratio = target / len(me.polygons); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    seen, V, U, N, Fc = {}, [], [], [], []; uvl = me.uv_layers[0].data; me.calc_loop_triangles()
    for t in me.loop_triangles:
        f = []
        for li in t.loops:
            vi = me.loops[li].vertex_index; uv = uvl[li].uv; k = (vi, round(uv[0], 2), round(uv[1], 2))
            if k not in seen: co = me.vertices[vi].co; seen[k] = len(V); V.append(co[:]); U.append(uv[:]); N.append(nn[kd.find(co)[1]][:])
            f.append(seen[k])
        Fc.append(f)
    bpy.data.objects.remove(o); return part(V, Fc, np.array(U), n=np.array(N), bone='head')


HB = {}
for s, m in SEX.items():
    p = m.get('Body', ['HairBack']); q = pose(p, m); q['uv'] = cell(p['uv'], 'scalp'); q['v'] = q['v'] + q['n'] * .002; parts[s]['hairBack'] = q
b0, b1 = fbox['F']; C = np.array([0, b1[1] - .085, J['F']['head'][2] + .000]); R0 = np.array([(b1[0] - b0[0]) / 2 * .97, .115, .118])
hair_uv = lambda p: dict(p, uv=cell(p['uv'], 'hair'))
print('@@ head centre', C, 'face box', b0, b1)
meta['headC'] = C.tolist(); meta['faceBox'] = {s: [fbox[s][0].tolist(), fbox[s][1].tolist()] for s in fbox}


def lock(pts, w, t=.35, n=7, seg=6, taper=1.0, st=.55):
    """A pointed, slightly flattened strand through control points (relative to the head centre)."""
    P_ = np.array(pts, float) + C; k = len(P_); T_ = np.linspace(0, k - 1, n); path = []
    for x in T_:   # Catmull-Rom
        i = min(int(x), k - 2); u = x - i; a, b, c, d = P_[max(i - 1, 0)], P_[i], P_[i + 1], P_[min(i + 2, k - 1)]
        path.append(.5 * ((2 * b) + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (-a + 3 * b - 3 * c + d) * u ** 3))
    path = np.array(path); V, U = [], []
    for i, q in enumerate(path):
        s_ = i / (n - 1); d = path[min(i + 1, n - 1)] - path[max(i - 1, 0)]; d /= np.linalg.norm(d) + 1e-9
        o = q - C; o = o - d * (o @ d); o /= np.linalg.norm(o) + 1e-9; x = np.cross(d, o)
        r = w * (st + (1 - st) * math.sin(min(1, s_ * 2.2) * math.pi / 2)) * (1 - max(0, (s_ - .45) / .55) ** (1.8 / taper)) + .0006
        for e in range(seg + 1):
            a = 2 * math.pi * e / seg; V.append(q + x * math.cos(a) * r + o * math.sin(a) * r * t); U.append((.15 + .7 * abs((e / seg) * 2 - 1), 1 - s_))
    p = part(V, grid_faces(seg + 1, n), np.array(U), bone='head'); return outward(p, lambda c: path[np.argmin(((c[:, None] - path[None]) ** 2).sum(2), 1)])


def on(az, el, r=1.0):
    """Point on the skull ellipsoid; az 0 = front, + towards the character's left; el 90 = crown."""
    a, e = math.radians(az), math.radians(el); return np.array([math.sin(a) * math.cos(e) * R0[0], math.sin(e) * R0[1], math.cos(a) * math.cos(e) * R0[2]]) * r


def blobs(centres, rad, vox, target):
    me = bpy.data.meshes.new('b'); bm = bmesh.new()
    for c, r in zip(centres, rad):
        g = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r); bmesh.ops.translate(bm, verts=g['verts'], vec=Vector((c + C).tolist()))
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('b', me); bpy.context.scene.collection.objects.link(o)
    r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = vox; d = o.modifiers.new('s', 'SMOOTH'); d.iterations = 2; dg = bpy.context.evaluated_depsgraph_get(); m2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = m2
    bm = bmesh.new(); bm.from_mesh(m2); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(m2); bm.free()
    v = np.array([q.co[:] for q in m2.vertices]); f = np.array([q.vertices[:] for q in m2.polygons]); lab = None
    p = part(v, f, np.stack([.5 + .4 * np.sin(v[:, 0] * 90), .46 + .05 * np.sin(v[:, 1] * 70)], 1)); L = islands(p); big = max(np.unique(L), key=lambda l: v[f[L == l]].reshape(-1, 3).ptp(0).sum() if hasattr(v, 'ptp') else np.ptp(v[f[L == l]].reshape(-1, 3), 0).sum()); p = sub(p, L == big)
    bpy.data.objects.remove(o); return thin(p, target)


N_ = 2300
def ahoge(lo, hi, c):
    return lo[1] > .085 and hi[1] > .125
noears = lambda lo, hi, c: hi[1] < .13
short = load_hair('K', ['HAIR'], N_, lambda lo, hi, c: not ahoge(lo, hi, c))
side = load_hair('S', ['HAIR'], N_ + 200)
longh = load_hair('L', ['HAIR_01'], N_ + 300); bob = load_hair('D', ['HAIR_01'], N_); pix = load_hair('P', ['HAIR_01', 'HAIR_02'], N_, lambda lo, hi, c: not (lo[1] > .075 and hi[1] - lo[1] < .07))
tail_sel = lambda lo, hi, c: abs(c[0]) > .098
twin = load_hair('T', ['HAIR_01'], N_ + 200, noears); tied = load_hair('T', ['HAIR_01'], 1700, lambda lo, hi, c: noears(lo, hi, c) and not tail_sel(lo, hi, c))
front = lambda lo, hi, c: c[2] > .045 and abs(c[0]) < .075          # the fringe
kback = load_hair('K', ['HAIR'], 1700, lambda lo, hi, c: not front(lo, hi, c) and not ahoge(lo, hi, c))
tiedback = load_hair('T', ['HAIR_01'], 1300, lambda lo, hi, c: noears(lo, hi, c) and not tail_sel(lo, hi, c) and not front(lo, hi, c) and lo[1] > -.10)
stop = load_hair('S', ['HAIR'], 1500, lambda lo, hi, c: hi[1] > .075 and c[1] > .02)


def curtain(length, w, sweep, y_end):
    L = []
    for sd in (-1, 1):
        for i, a in enumerate((3, 15, 29, 45, 63)):
            k = i / 4; e = on(sd * (a + sweep * (1 - .35 * k)), y_end[0] + (y_end[1] - y_end[0]) * k, 1.235 - .10 * k)
            L.append(lock([on(sd * 2.5, 78 - 7 * i, 1.03), on(sd * (a * .7 + 5), 60 - 3 * i, 1.17), on(sd * (a + sweep * .45), 34 - 4 * i, 1.20 - .01 * i), e], w, n=8, t=.42))
    return L


def nape(n, length, w, spread=75, flick=.02):
    return [lock([on(180 + a, 10, 1.05), on(180 + a, -25, 1.10), on(180 + a, -40, 1.06) + np.array([0, -length * .45, -.004]), on(180 + a * 1.08, -40, 1.08) + np.array([math.sin(math.radians(180 + a)) * flick, -length, -flick * .8])], w, t=.4) for a in np.linspace(-spread, spread, n)]


def spikes():
    L = []
    for el, n, ln, up in ((72, 6, .055, .5), (48, 11, .062, .35), (24, 13, .055, .1)):
        for i in range(n):
            az = 360 * i / n + el; fr = math.cos(math.radians(az)) > .55
            if el < 30 and fr: continue
            r = on(az, el, 1.0); d = r / np.linalg.norm(r); d = d + np.array([0, up, -.10]); d /= np.linalg.norm(d); j_ = rng.uniform(.8, 1.25)
            L.append(lock([on(az, min(88, el + 26), 1.0), r * 1.07, r * 1.08 + d * ln * j_], .027, t=.55, n=6))
    for a in (-46, -28, -10, 9, 27, 45): L.append(lock([on(a * .6, 66, 1.02), on(a * .9, 45, 1.13), on(a + 7, 18, 1.16), on(a + 12, 3 + abs(a) * .1 + rng.uniform(-4, 5), 1.13)], .021, t=.4))
    for sd in (-1, 1): L.append(lock([on(sd * 62, 48, 1.03), on(sd * 70, 20, 1.09), on(sd * 74, -22, 1.05)], .022, t=.4))
    return L


def tailp(root, dirs, w, n=5):
    L = []
    for i in range(n):
        o = np.array([math.cos(i * 2 * math.pi / n), 0, math.sin(i * 2 * math.pi / n)]) * w * .55
        L.append(lock([np.array(root), np.array(root) + dirs[0] + o, np.array(root) + dirs[1] + o * 1.5, np.array(root) + dirs[2] + o * .9], w, t=.7, n=10, st=.30))
    return L


def ball(c, r, sq=(1, 1, 1)):
    V, U = [], []
    for q in range(8):
        ph = -math.pi / 2 + math.pi * q / 7
        for i in range(13):
            th = 2 * math.pi * i / 12; k = 1 + .05 * math.sin(th * 3 + ph * 4); V.append(C + c + np.array([math.cos(ph) * math.cos(th) * sq[0], math.sin(ph) * sq[1], math.cos(ph) * math.sin(th) * sq[2]]) * r * k); U.append((i / 12, q / 7))
    return outward(part(V, grid_faces(13, 8), np.array(U), bone='head'), lambda c_: np.array([C + c]))


def band(c, r, th=.006, axis='y'):
    pts = [np.array(c) + (np.array([math.cos(a) * r, 0, math.sin(a) * r]) if axis == 'y' else np.array([0, math.cos(a) * r, math.sin(a) * r]) if axis == 'x' else np.array([math.cos(a) * r, math.sin(a) * r, 0])) for a in np.linspace(0, 2 * math.pi, 13)]
    return tube(np.array(pts) + C, [th] * 13, 5, 'white', 'head')


fringe_soft = [lock([on(a * .4, 74, 1.02), on(a * .8, 50, 1.12), on(a, 22, 1.15), on(a * 1.08, 4 + abs(a) * -.25, 1.11)], .021, t=.4) for a in (-52, -36, -19, -3, 13, 30, 48)]
for sd in (-1, 1): fringe_soft.append(lock([on(sd * 58, 52, 1.03), on(sd * 68, 15, 1.10), on(sd * 70, -28, 1.06), on(sd * 68, -28, 1.02) + np.array([0, -.055, 0])], .016, t=.45))
P2 = lambda *a: join(*[{k: q[k] for k in ('v', 'n', 'uv', 'w', 'f')} for q in a])
H = {
    'Short': short, 'Side part': side, 'Long': longh, 'Bob': bob, 'Pixie': pix, 'Twin tails': twin,
    'Middle part': P2(kback, *curtain(0, .026, 9, (-4, -34))), 'Curtains': P2(kback, *curtain(0, .027, 14, (-24, -52))),
    'Undercut': stop, 'Mullet': P2(short, *nape(9, .085, .024)), 'Wolf cut': P2(pix, *nape(11, .105, .024, 95, .035)),
    'Man bun': P2(tiedback, ball(np.array([0, .098, -.088]), .036, (1.1, .9, 1))), 'Bun': P2(tied, ball(np.array([0, .125, -.070]), .046, (1.1, .9, 1))),
    'Ponytail': P2(tied, *tailp((0, .085, -.105), [np.array([0, .004, -.055]), np.array([0, -.12, -.080]), np.array([0, -.29, -.05])], .030)),
    'Braids': P2(tied, *[ball(np.array([sd * (.098 + .004 * k), -.075 - k * .034, .030 + .003 * k]), .0235 - k * .0012, (1.05, .92, .85)) for sd in (-1, 1) for k in range(7)]),
    'Spiky': P2(thin(kback, 1000), *spikes()),
}
cc, rr = [], []
for i in range(120):   # Fibonacci cap for the curls
    y = 1 - 2 * (i + .5) / 120; a = i * 2.39996; el = math.degrees(math.asin(y)); az = math.degrees(a) % 360; az = az - 360 if az > 180 else az
    if el < -35 or (abs(az) < 62 and el < 26) or (abs(az) < 95 and el < -14): continue
    cc.append(on(az, el, 1.05 + .05 * math.sin(i * 1.7))); rr.append(.027 + .006 * math.sin(i * 2.9))
H['Curly'] = P2(blobs(cc, rr, .0075, 2300))
cc, rr = [], []
for i in range(210):
    y = 1 - 2 * (i + .5) / 210; a = i * 2.39996; el = math.degrees(math.asin(y)); az = math.degrees(a) % 360; az = az - 360 if az > 180 else az
    if el < -30 or (abs(az) < 58 and el < 30) or (abs(az) < 84 and el < -12): continue
    cc.append(on(az, el, 1.36) + np.array([0, .008, -.008])); rr.append(.034 + .004 * math.sin(i * 2.9)); 
cc.append(np.array([0, .03, -.035])); rr.append(.115)
H['Afro'] = blobs(cc, rr, .0085, 1700)
for k, p in H.items(): hair[k] = hair_uv(p)
hair['Buzz'] = None
hair['_tieBun'] = band((0, .098, -.070), .017); hair['_tieMan'] = band((0, .082, -.072), .014); hair['_tiePony'] = band((0, .092, -.116), .019, axis='z')
hair['_tieBraid'] = P2(*[band((sd * .124, -.292, .050), .012) for sd in (-1, 1)])
# hats
V, U = [], []
def dome(r, y0, el0, seg=20, nr=8, bump=0):
    V, U = [], []
    for q in range(nr):
        e = el0 + (90 - el0) * q / (nr - 1)
        for i in range(seg + 1): a = 360 * i / seg; V.append(C + on(a, e, r) * np.array([1, 1, 1.03]) + np.array([0, y0, -.004])); U.append((i / seg, q / (nr - 1)))
    return outward(part(V, grid_faces(seg + 1, nr), cell(np.array(U), 'white'), bone='head'), lambda c: np.array([C]))
hair['_capDome'] = dome(1.24, .010, 7); br = []
for q in range(5):
    for i in range(13):
        a = math.radians(-62 + 124 * i / 12); k = q / 4; e = on(math.degrees(a), 9, 1.24); e = e * np.array([1, 1, 1.03]) + np.array([0, .012 - .010 * k - .030 * k * abs(math.sin(a)) ** 2, -.004 + .105 * k * math.cos(a) ** .7]); br.append(C + e)
hair['_capBrim'] = part(br, grid_faces(13, 5), cell(np.zeros((65, 2)) + .5, 'white'), bone='head'); hair['_capBrim'] = outward(hair['_capBrim'], lambda c: c - np.array([0, 1, 0]))
hair['_beanie'] = dome(1.26, .016, 16, nr=9)
bb = [];
for t, o in ((0, 1.27), (.15, 1.33), (.85, 1.33), (1, 1.27)):
    for i in range(41): bb.append(C + on(360 * i / 40, 4 + 22 * t, o * (1 + (.012 if i % 2 else 0))) * np.array([1, 1, 1.03]) + np.array([0, .014, -.004]))
hair['_beanieFold'] = outward(part(bb, grid_faces(41, 4), cell(np.zeros((164, 2)) + .5, 'white'), bone='head'), lambda c: np.array([C]))

# ------------------------------------------------------------------ write
meta['joints'] = {s: {k: v.tolist() for k, v in J[s].items()} for s in J}
save = {}
for grp, d in (('M', parts['M']), ('F', parts['F']), ('H', hair)):
    for nm, p in d.items():
        if p is None: continue
        for k in ('v', 'n', 'uv', 'w', 'f'): save[f'{grp}|{nm}|{k}'] = p[k]
        for k, a in p.get('keys', {}).items(): save[f'{grp}|{nm}|key_{k}'] = a
        meta['tris'][f'{grp}/{nm}'] = len(p['f'])
        assert np.isfinite(p['v']).all() and len(p['f']), nm
np.savez(f'{OUT}/parts.npz', **save); json.dump(meta, open(f'{OUT}/meta.json', 'w'), indent=1)
print('@@ tris', meta['tris']); print('@@ joints', {s: {k: np.round(v, 3).tolist() for k, v in J[s].items()} for s in J})
