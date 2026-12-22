"""Raj, five brick buildings. Every wall is laid brick by brick.
Names: wave, wave-in, wave-line, library, desert, kiln, corner"""
from kit import *
import numpy as np

BW, BD, BH = .22, .105, .055      # one brick
PX, PZ = .232, .066               # pitch with joints


def brickmat(name='brick', a='#b0906a', b='#d9c199', c='#86604a', rough=.86):
    """Colour comes from a per-brick value, so no two neighbours match."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b0 = N['Principled BSDF']
    at = N.new('ShaderNodeAttribute'); at.attribute_name = 'tone'
    r = N.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].color = (*lin(c), 1)
    r.color_ramp.elements[0].position = 0
    r.color_ramp.elements[1].color = (*lin(b), 1)
    r.color_ramp.elements[1].position = 1
    e = r.color_ramp.elements.new(.22); e.color = (*lin(a), 1)
    tc = N.new('ShaderNodeTexCoord')
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 26; n.inputs['Detail'].default_value = 8
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = .55
    r2 = N.new('ShaderNodeValToRGB'); r2.color_ramp.elements[0].position = .3; r2.color_ramp.elements[0].color = (.52, .5, .48, 1); r2.color_ramp.elements[1].position = .62
    L.new(at.outputs['Fac'], r.inputs[0]); L.new(tc.outputs['Object'], n.inputs['Vector']); L.new(n.outputs[0], r2.inputs[0])
    L.new(r.outputs[0], mx.inputs[6]); L.new(r2.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], b0.inputs['Base Color'])
    b0.inputs['Roughness'].default_value = rough
    n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 90; n2.inputs['Detail'].default_value = 6
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = .004
    L.new(tc.outputs['Object'], n2.inputs['Vector']); L.new(n2.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b0.inputs['Normal'])
    return m


def template(bev):
    v, idx = [], {}
    cs = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    for c in cs:
        for a in range(3):
            idx[c, a] = len(v); v.append((c, a))
    f = []
    for a in range(3):
        o = [i for i in range(3) if i != a]
        for s in (-1, 1):
            q = []
            for u, w in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                c = [0, 0, 0]; c[a] = s; c[o[0]] = u; c[o[1]] = w; q.append(idx[tuple(c), a])
            f.append(q)
        for s in (-1, 1):
            for t in (-1, 1):
                c1, c2 = [0] * 3, [0] * 3
                c1[a], c2[a] = -1, 1
                for c in (c1, c2): c[o[0]] = s; c[o[1]] = t
                c1, c2 = tuple(c1), tuple(c2)
                f.append([idx[c1, o[0]], idx[c1, o[1]], idx[c2, o[1]], idx[c2, o[0]]])
    tri = [[idx[c, 0], idx[c, 1], idx[c, 2]] for c in cs]
    pt = lambda i: np.array(v[i][0], float) - .1 * np.array([0 if q == v[i][1] else v[i][0][q] for q in range(3)])     # a unit brick with its bevel
    def out(q):                                                                      # every face winds so that it looks outward
        a, b, c = [pt(i) for i in q[:3]]
        return q if np.cross(b - a, c - b) @ sum(pt(i) for i in q) > 0 else q[::-1]
    f = [out(q) for q in f]; tri = [out(q) for q in tri]
    return v, f, tri


def bricks(name, items, m, size=(BW, BD, BH), bev=.0035, seed=1, jitter=1.0):
    """items: (x, y, z, yaw[, tone[, length scale[, pitch[, roll]]]])"""
    v, f, tri = template(bev)
    rng = np.random.default_rng(seed)
    k = len(items)
    it = np.zeros((k, 8)); it[:, 4] = -1; it[:, 5] = 1
    for i, t in enumerate(items): it[i, :len(t)] = t
    C = np.array([c for c, a in v], float); A = np.array([a for c, a in v])
    half = np.array(size) / 2
    shr = np.ones((24, 3)); shr[np.arange(24), A] = 0           # the two axes that step back by the bevel
    loc = np.repeat((C * half)[None], k, 0)
    loc[:, :, 0] *= it[:, 5][:, None]
    loc -= C[None] * shr[None] * bev
    loc *= 1 + rng.normal(0, .006 * jitter, (k, 1, 3))
    yaw = it[:, 3] + rng.normal(0, .008 * jitter, k); p = it[:, 6] + rng.normal(0, .004 * jitter, k); ro = it[:, 7]
    cy, sy, cp, sp, cr, sr = np.cos(yaw), np.sin(yaw), np.cos(p), np.sin(p), np.cos(ro), np.sin(ro)
    def turn(q):
        x, y, z = q[..., 0], q[..., 1], q[..., 2]
        x, z = x * cp[:, None] + z * sp[:, None], -x * sp[:, None] + z * cp[:, None]
        y, z = y * cr[:, None] - z * sr[:, None], y * sr[:, None] + z * cr[:, None]
        return x * cy[:, None] - y * sy[:, None], x * sy[:, None] + y * cy[:, None], z
    X, Y, z = turn(loc)
    face = np.zeros((24, 3)); face[np.arange(24), A] = C[np.arange(24), A]           # every corner looks the way its big face looks
    nrm = np.stack(turn(np.repeat(face[None], k, 0)), -1).reshape(-1, 3)
    P = np.stack([X + it[:, 0:1], Y + it[:, 1:2] + rng.normal(0, .0016 * jitter, (k, 1)), z + it[:, 2:3]], -1).reshape(-1, 3)
    off = (np.arange(k) * 24)[:, None, None]
    Q = (np.array(f)[None] + off).reshape(-1, 4); T = (np.array(tri)[None] + off).reshape(-1, 3)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(P)); me.vertices.foreach_set('co', P.ravel())
    me.loops.add(Q.size + T.size); me.loops.foreach_set('vertex_index', np.concatenate([Q.ravel(), T.ravel()]))
    me.polygons.add(len(Q) + len(T))
    me.polygons.foreach_set('loop_start', np.concatenate([np.arange(len(Q)) * 4, Q.size + np.arange(len(T)) * 3]))
    me.update(calc_edges=True)
    me.normals_split_custom_set_from_vertices(nrm.astype(np.float32))      # flat faces, soft edges
    tone = np.where(it[:, 4] < 0, np.clip(rng.beta(2.6, 2, k), 0, 1), it[:, 4])
    tone[(rng.random(k) < .035) & (it[:, 4] < 0)] = 0
    at = me.attributes.new('tone', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.repeat(tone, 24))
    print(name, k, 'bricks', flush=True)
    return link(bpy.data.objects.new(name, me), m)


def sky(top, hor, strength=1.0, gnd=None):
    nt = bpy.context.scene.world.node_tree; N, L = nt.nodes, nt.links
    tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); r = N.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].position = .49; r.color_ramp.elements[0].color = (*lin(gnd or hor), 1)
    r.color_ramp.elements[1].position = .85; r.color_ramp.elements[1].color = (*lin(top), 1)
    e = r.color_ramp.elements.new(.5); e.color = (*lin(hor), 1)
    mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -1; mr.inputs[2].default_value = 1
    L.new(tc.outputs['Generated'], sx.inputs[0]); L.new(sx.outputs[2], mr.inputs[0]); L.new(mr.outputs[0], r.inputs[0])
    bg = N['Background']; L.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = strength


def tree(loc, h=6, r=2, n=9000, lean=0, col=('#40592a', '#8a9c4a'), seed=5, leaf=.09, trunk=.1, green=1):
    bark = mat('bark', '#6d6355', .9, bump=.5, color2='#a39a87', nscale=5)
    rng = np.random.default_rng(seed); parts = []
    parts.append(tube('tr', [(0, 0, 0), (.06 + lean * .2, .02, h * .22), (-.05 + lean * .5, .03, h * .42), (lean, 0, h * .7)], trunk, bark, taper=lambda t: 1.25 - .75 * t))
    cen = []
    for i in range(13):
        a = i * 2.4; q = r * (.45 + .5 * rng.random()); z = h * (.52 + .42 * rng.random())
        c = (lean + q * math.cos(a), q * math.sin(a), z); cen.append(c)
        parts.append(tube('br', [(lean * .6, 0, h * .38), (lean + c[0] * .4, c[1] * .4, h * .5), c], trunk * .32, bark, taper=lambda t: 1.1 - .8 * t))
    cen.append((lean, 0, h * .92))
    V, F = [], []
    d = rng.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]
    for k in range(n):
        c = cen[k % len(cen)]; q = r * .56 * rng.uniform(.3, 1.05)
        p = np.array(c) + d[k] * q * np.array([1, 1, .8]); u = rng.normal(size=3); u /= np.linalg.norm(u)
        w = np.cross(u, d[k] + rng.normal(size=3) * .6); w /= np.linalg.norm(w) + 1e-6
        L, B = leaf * rng.uniform(.6, 1.25), leaf * .42; i0 = len(V)
        V += [tuple(p - u * L), tuple(p + w * B), tuple(p + u * L), tuple(p - w * B)]; F.append((i0, i0 + 1, i0 + 2, i0 + 3))
    if green: parts.append(mesh('leaves', V, F, mat('lf', col[0], .5, color2=col[1], nscale=1.2, sss=0), smooth=False))
    for o in parts: o.location = loc
    return parts


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ 1. the wave house
def eye(x, z, cx, cz, w, h, lean=0):
    """0 outside, 1 at the heart of an almond-shaped opening"""
    dx = (x - cx - lean * (z - cz)) / w; dz = (z - cz) / h
    return 1 - np.sqrt(dx * dx + dz * dz * (1 + .5 * abs(dx)))


def wave_angle(x, z):
    e = max(eye(x, z, -2.35, 5.4, 1.75, 2.7, -.18), eye(x, z, 1.55, 6.9, 1.6, 2.9, -.18), eye(x, z, 3.9, 3.9, 1.1, 1.8, -.18))
    o = float(smooth(-.5, .2, e))
    ripple = .16 * math.sin(x * 1.5 + 1.1 * math.sin(z * .6) + z * .5)
    return o * math.radians(88) + ripple * (1 - o), o


def wave_wall(X0=-5, X1=5, Z0=3.0, Z1=10.6, y=0):
    it = []
    for j in range(int((Z1 - Z0) / PZ)):
        z = Z0 + (j + .5) * PZ
        for i in range(int((X1 - X0) / PX) + 1):
            x = X0 + (i + .25 + .5 * (j % 2)) * PX
            if x > X1 - .05 or x < X0 + .05: continue
            a, o = wave_angle(x, z)
            it.append((x, y - .05 * o + .05 * math.sin(x * 1.5 + z * .5) * (1 - o), z, a))
    return it


def wave():
    reset(2000, 1250, 150, exposure=.95)
    sky('#1f3f8f', '#b9c4e6', .62, '#7f88a8')
    bm = brickmat()
    bricks('front', wave_wall(), bm)
    # structure behind: slabs and the warm rooms
    conc = mat('conc', '#b9b7b1', .8, bump=.1); pl = mat('pl', '#dcd9d3', .9)
    warm = mat('warm', '#f2dcc0', .85); wood = mat('wood', '#7b5233', .5, color2='#a87449', nscale=3)
    dark = mat('dark', '#23262a', .45, metal=.5)
    for z in (3.0, 6.7, 10.35): box('slab', (10, 6, .28), (0, 3.2, z), conc)
    box('back', (10, .2, 8), (0, 6.1, 6.8), warm); box('capt', (10.1, .5, .16), (0, .05, 10.68), conc)
    for x in (-4.95, 5 - .05): box('side', (.12, 6, 7.5), (x, 3.2, 6.85), warm)
    box('mid', (.16, 5, 3.4), (.1, 3.6, 5), warm); box('mid', (.16, 5, 3.4), (-.6, 3.6, 8.6), warm)
    for x, z in ((-2.6, 5.9), (2.8, 5.9), (-2.8, 9.7), (2.2, 9.7)):
        area((x, 2.6, z), (x, 2.4, 0), 2.4, 620, '#ffbd7c')
    for x, z in ((-1.6, 3.14), (3.4, 3.14), (1.3, 6.84), (-3.6, 6.84)):
        lathe('pot', [(0, 0), (.2, 0), (.26, .4), (.24, .42), (.2, .4)], pl, 32).location = (x, 1.0, z)
        tree((x, 1.0, z + .3), 1.5, .5, 700, seed=int(x * 9) % 50, leaf=.11, trunk=.02)
    for x, z in ((-3, 3.14), (2.2, 6.84)):
        box('shelf', (2.2, .3, 2.2), (x, 5.8, z + 1.1), wood)
    # street level: brick piers, a recessed door of slats and a lit entrance
    g = []
    for j in range(int(2.86 / PZ)):
        z = (j + .5) * PZ
        for i in range(int(10 / PX) + 1):
            x = -5 + (i + .25 + .5 * (j % 2)) * PX
            if x > 4.95 or -4 < x < -1.1 or .35 < x < 3.6: continue
            g.append((x, 0, z, 0))
    bricks('ground', g, bm, seed=4)
    for i in range(46): box('sl', (.04, .05, 2.8), (.4 + i * .0705, .45, 1.42), wood)
    box('gb', (3.4, .05, 2.86), (2, .52, 1.43), dark)
    box('rec', (3, .1, 2.86), (-2.55, 2.4, 1.43), warm); box('recs', (.1, 2.4, 2.86), (-4.05, 1.2, 1.43), warm); box('recs', (.1, 2.4, 2.86), (-1.05, 1.2, 1.43), warm)
    box('door', (1.15, .08, 2.45), (-2.1, 2.3, 1.22), wood); box('hd', (.03, .06, .9), (-2.55, 2.22, 1.2), dark)
    area((-2.6, 1.1, 2.8), (-2.6, 1.3, 0), 1.4, 70, '#ffbe82')
    for i in range(3): box('st', (2.9, .36, .12), (-2.55, .1 + i * .36, .06 + i * .02), conc)
    # neighbours, street, water channel and plane trees
    n1 = mat('n1', '#a9a7a5', .9, bump=.15, color2='#9a9998', nscale=.6); n2 = mat('n2', '#b9b0a4', .9, bump=.15)
    box('nl', (9, 7, 8.6), (-9.55, 3.55, 4.3), n1); box('nr', (9, 7, 9.7), (9.55, 3.45, 4.85), n2)
    glass = mat('gl', '#2a3350', .08, metal=.6)
    for x, z in ((-7.2, 5.9), (-10.4, 5.9), (-7.2, 2.6), (7.3, 7.3), (10.2, 7.3), (7.3, 4.0), (10.2, 4.0)):
        s = 1 if x > 0 else 0
        box('w', (1.5, .1, 1.7), (x, .02 if x < 0 else -.08, z), glass); box('sill', (1.7, .25, .07), (x, 0 if x < 0 else -.1, z - .9), conc)
    pave = mat('pave', '#8f8d8b', .62, bump=.2, color2='#7d7b7a', nscale=1.5); asph = mat('asph', '#33353a', .3, bump=.25, bscale=60, color2='#3e4045', nscale=.7)
    box('pave', (60, 3.2, .2), (0, -1.5, -.1), pave)
    for i in range(-24, 25): box('jt', (.012, 3.2, .003), (i * .9, -1.5, .0), dark)
    box('curb', (60, .16, .24), (0, -3.1, -.09), conc); box('ch', (60, .5, .02), (0, -3.42, -.3), mat('wat', '#3a4650', .05)); box('curb', (60, .14, .2), (0, -3.74, -.13), conc)
    box('road', (60, 14, .1), (0, -10.8, -.16), asph)
    tree((-6.9, -2.4, 0), 8.2, 2.3, 11000, .4, seed=3); tree((7.2, -2.5, 0), 7.6, 2.1, 9500, -.3, seed=8)
    area((0, -16, 13), (0, 0, 5), 14, 900, '#aebcff')
    camera((-1.6, -15.6, 1.7), (-.2, 0, 1.7), 27, shift=(0, .19))
    render('raj-wave')


def wave_in():
    """The living room behind the wall, four in the afternoon"""
    reset(1800, 1200, 220, exposure=1.1)
    sky('#7fa8e0', '#e6eef4', 1.2, '#c9c2b6')
    bm = brickmat()
    W = []
    for t in wave_wall(-5, 5, 0, 3.7, 0):
        x, _, z = t[:3]
        a, o = wave_angle(x * .8 - 1.2, z * 1.15 + 3.7)
        W.append((x, 0, z, -min(a, math.radians(76))))
    bricks('w', W, bm)
    pl = mat('pl', '#e9e6df', .92, bump=.05, bscale=5); conc = mat('fl', '#bdb8ae', .32, bump=.04, color2='#a9a49a', nscale=1.2)
    box('floor', (10, 7, .1), (0, 3.4, -.05), conc); box('ceil', (10, 7, .1), (0, 3.4, 3.75), pl)
    box('back', (10, .1, 3.8), (0, 6.8, 1.85), pl); box('l', (.1, 7, 3.8), (-5, 3.4, 1.85), pl); box('r', (.1, 7, 3.8), (5, 3.4, 1.85), pl)
    wood = mat('wood', '#6f4a2e', .45, color2='#9a6a42', nscale=3); blue = mat('blue', '#2447d8', .95, sheen=.6, bump=.2, bscale=120)
    cr = mat('cr', '#d9d4c8', .95, sheen=.5, bump=.2, bscale=140)
    # low sofa along the wall, a table, one blue chair
    box('sb', (3.4, 1, .16), (-1.4, 1.35, .18), wood, .01); 
    for i in range(3): box('sc', (1.1, .92, .24), (-2.52 + i * 1.12, 1.35, .38), cr, .07, seg=5)
    for i in range(3): box('sk', (1.08, .24, .5), (-2.52 + i * 1.12, 1.0, .7), cr, .09, (math.radians(12), 0, 0), 5)
    box('tb', (1.5, .75, .05), (-1.2, 2.75, .36), wood, .01)
    for a in ((-.6, -.28), (.6, -.28), (-.6, .28), (.6, .28)): box('tl', (.05, .05, .34), (-1.2 + a[0], 2.75 + a[1], .17), wood)
    lathe('bowl', [(0, 0), (.1, 0), (.2, .08), (.19, .085), (.09, .02), (0, .02)], mat('bw', '#1c2a6b', .15, coat=1), 48).location = (-1.5, 2.7, .39)
    for p, r in (((1.9, 2.0, 0), -.5),):
        s = box('cs', (.74, .72, .14), (p[0], p[1], .42), blue, .06, (0, 0, r), 5); box('cb', (.74, .13, .56), (p[0] + .3 * math.sin(r) * -1, p[1] - .33, .76), blue, .06, (math.radians(14), 0, r), 5)
        for a in ((-.3, -.28), (.3, -.28), (-.3, .28), (.3, .28)): box('cl', (.035, .035, .4), (p[0] + a[0], p[1] + a[1], .2), wood)
    lathe('pot', [(0, 0), (.24, 0), (.3, .5), (.28, .52), (.22, .48)], pl, 40).location = (3.7, 1.2, 0)
    tree((3.7, 1.2, .4), 2.4, .75, 1500, seed=11, leaf=.13, trunk=.03)
    box('rug', (4.6, 2.8, .02), (-.6, 2.5, .01), mat('rug', '#c9c0ae', .97, sheen=.6, bump=.4, bscale=60))
    sun(11, -104, 22, '#ffd6a0', .5)
    area((0, -5, 4), (0, 2, 1), 7, 420, '#dfe9ff'); area((3.2, 5.2, 3.5), (-1, 2.6, 0), 3, 150, '#fff0dd')
    camera((3.55, 6.3, 1.5), (-1.0, 0.2, 1.42), 21)
    render('raj-wave-in')


def wave_line():
    """The last course, laid to a chalk line"""
    reset(1800, 1200, 170, exposure=.1)
    sky('#cfdbe4', '#e6e9e8', .95, '#dfe2e1')
    bm = brickmat()
    mor = mat('mor', '#c6bfb2', .95, bump=.7, bscale=40)
    it = []; rng = random.Random(4)
    for j in range(22):
        z = (j + .5) * PZ - 21 * PZ
        for i in range(-10, 26):
            x = (i + .5 * (j % 2)) * PX
            if j == 21 and x > .52: continue
            if j == 20 and x > 2.6: continue
            a = math.radians(24 + 24 * math.sin(x * 1.5 + j * .28 - 1.1))
            it.append((x, 0, z, a))
    # one brick on its way
    it.append((1.36, -.02, .034, math.radians(6), .5)); it.append((1.62, .0, .034, math.radians(-9), .8))
    bricks('w', it, bm, bev=.004)
    for j in range(22):
        box('m', (12, .06, .013), (1, 0, j * PZ - 21 * PZ), mor)
    box('mt', (.9, .07, .014), (.98, 0, .003), mor)
    blue = mat('bl', '#1f4bff', .6, bump=.2, bscale=400)
    tube('line', [(-4, -.145, .062), (0, -.1455, .0605), (4, -.145, .062)], .0022, blue)
    # trowel
    st = mat('st', '#c9ced2', .28, metal=1, bump=.05); wd = mat('wd', '#8a5a34', .4, color2='#b07c4c', nscale=8)
    t = mesh('tr', [(0, 0, 0), (.07, -.055, 0), (.2, 0, 0), (.07, .055, 0)], [(0, 1, 2, 3)], st, smooth=False); so = t.modifiers.new('s', 'SOLIDIFY'); so.thickness = .0018
    h = tube('hd', [(-.17, 0, .055), (-.1, 0, .053), (-.04, 0, .05)], .013, wd, taper=lambda q: .8 + .5 * math.sin(q * 3)); s = tube('sh', [(-.05, 0, .05), (-.02, 0, .045), (0, 0, .004), (.04, 0, .002)], .0045, st)
    for o in (t, h, s): o.location = (.86, -.03, .016); o.rotation_euler = (0, 0, math.radians(188))
    sun(33, -158, 6.5, '#ffe2bd', .5)
    area((2, -3, 2), (0, 0, -.3), 3, 24, '#dfe9ff')
    camera((-.62, -1.25, .42), (.62, 0, -.06), 38, fstop=5.6, focus=(.45, -.1, .03))
    render('raj-wave-line')


# ------------------------------------------------------------------ 2. the reed library: sun through an open screen
def library():
    reset(2000, 1250, 220, exposure=.65)
    sky('#86aede', '#e9eef0', 1.0, '#b9b0a0')
    bm = brickmat(a='#b99a72', b='#dfc8a2', c='#94705a')
    # screen on the left (x = -5), running along y; each brick turned a little more than the last
    it = []
    for j in range(int(5.6 / PZ)):
        z = (j + .5) * PZ
        for i in range(int(17 / .3)):
            y = -3 + (i + .5 * (j % 2)) * .3
            if j % 2 and False: continue
            k = .5 + .5 * math.sin(y * .75 + z * 1.0) * math.cos(z * .55 - .6)
            a = math.radians(90) + math.radians(8 + 64 * k)
            it.append((-5, y, z, a))
    bricks('screen', it, bm)
    # vaulted ceiling: brick laid across, three bays
    cv = []; R = 1.95
    for b in range(4):
        cx = -3.15 + b * 3.95
        for s in range(int(math.pi * R / PZ)):
            t = (s + .5) * PZ / R
            for i in range(int(17 / PX)):
                y = -3 + (i + .5 * (s % 2)) * PX
                cv.append((cx - R * math.cos(t), y, 5.62 + .62 * R * math.sin(t), math.pi / 2, -1, 1, 0, 0))
    bricks('vault', cv, bm, size=(BW, .06, BD), seed=9)
    pl = mat('pl', '#e4ded2', .92, bump=.06, bscale=5); fl = mat('fl', '#c4bbaa', .24, bump=.03, color2='#afa695', nscale=.9)
    box('floor', (20, 18, .1), (3, 5.5, -.05), fl)
    for b in range(4): box('beam', (.3, 18, .5), (-5.12 + .0 + b * 3.95, 5.5, 5.45), pl)
    box('endw', (18, .2, 8), (3, 14.1, 4), pl); box('right', (.2, 18, 8), (8.7, 5.5, 4), pl)
    for y in (0, 4.6, 9.2, 13.8):
        for b in (1, 2):
            if y < 5 and b == 1 or y < 1: continue
            box('col', (.28, .3, 5.3), (-5.12 + b * 3.95, y, 2.65), pl)
    wood = mat('wood', '#7a5130', .4, color2='#a57346', nscale=2.4); dk = mat('dk', '#2b2f36', .5)
    cols = [mat('b%d' % i, c, .7) for i, c in enumerate(['#1f3fb8', '#8c3b2c', '#d8c9a4', '#33563f', '#c98f3e', '#e8e2d2', '#3a2a2a', '#5c7fc0', '#b5b0a4'])]
    rng = random.Random(7)
    # shelves along the right and at the far end
    def shelf(x, y, L, rot):
        H = 4.2
        for k in range(12):
            z = .1 + k * .36
            if z > H: break
            sx, sy = (.32, L) if rot else (L, .32)
            box('sh', (sx, sy, .035), (x, y, z), wood)
            q = -L / 2 + .06
            while q < L / 2 - .1:
                w = rng.uniform(.025, .06); h = rng.uniform(.2, .3)
                if rng.random() < .93:
                    c = cols[rng.randrange(9)]
                    box('bk', (.2, w, h) if rot else (w, .2, h), (x - (.03 if rot else 0), y + q, z + .02 + h / 2) if rot else (x + q, y - .03, z + .02 + h / 2), c)
                q += w + .003
        for q in np.arange(-L / 2, L / 2 + .01, 1.5):
            box('up', (.34, .035, H) if rot else (.035, .34, H), (x, y + q, H / 2) if rot else (x + q, y, H / 2), wood)
    shelf(5.4, 6.5, 12, 1); shelf(.4, 13.75, 10.4, 0)
    # long tables and stools
    for y in (3.2, 8.2):
        box('tt', (1.0, 3.6, .06), (.55, y, .75), wood, .008)
        for a in (-1.6, 1.6): box('tl', (.9, .06, .74), (.55, y + a, .37), wood)
        for a in (-1.2, -.4, .4, 1.2):
            for s in (-.78, .78):
                lathe('st', [(0, .43), (.17, .43), (.175, .46), (.17, .48), (0, .48)], wood, 24).location = (.55 + s, y + a, 0)
                for q in range(3): 
                    t = q * 2.09; box('sg', (.025, .025, .44), (.55 + s + .11 * math.cos(t), y + a + .11 * math.sin(t), .22), dk)
        lathe('lamp', [(.0, .3), (.16, .2), (.17, .19), (.0, .28)], mat('lb', '#1f4bff', .35, coat=.6), 32).location = (.55, y - .6, 1.2)
        tube('lc', [(.55, y - .6, 1.5), (.55, y - .6, 5.5)], .006, dk)
        for q in range(4):
            box('ob', (.26, .19, .025), (.4 + rng.uniform(-.1, .3), y - 1.2 + q * .75, .795), cols[rng.randrange(9)], 0, (0, 0, rng.uniform(-.5, .5)))
    sun(33, 196, 10, '#ffdca8', .45)
    area((-7.5, 5, 3), (0, 6, 1.5), 9, 420, '#dce8ff')
    area((3, 3, 5.2), (1, 7, 0), 4, 60, '#ffe9cc')
    camera((-1.55, -2.5, 1.55), (-.35, 7, 2.35), 21)
    render('raj-library')


# ------------------------------------------------------------------ 3. the desert room
def desert():
    reset(2000, 1250, 140, exposure=.12)
    sky('#5f8fc9', '#e9dfd2', .85, '#cda77c')
    bm = brickmat(a='#bb9465', b='#dfbd90', c='#9a6f4d')
    H, R = 9.4, 3.5
    it = []
    for j in range(int(H / PZ)):
        z = (j + .5) * PZ; u = z / H
        r = R * (1 - .16 * u - .34 * u ** 5) + .18 * (1 - u) ** 3
        n = int(2 * math.pi * r / .245)
        for i in range(n):
            t = 2 * math.pi * (i + .5 * (j % 2)) / n
            # a doorway that leans open like a curtain
            d = (t - math.radians(248) + math.pi) % (2 * math.pi) - math.pi
            w = .56 * math.sqrt(max(0, 1 - (z / 4.6) ** 2.4)) / r * 1.55
            if abs(d) < w: continue
            near = math.exp(-max(0, abs(d) * r - w * r) * 1.5) * (z < 5.4)
            tw = .5 + .5 * math.sin(t * 5 + z * 1.15)
            a = math.radians(6 + 50 * tw * smooth(.8, 5, z)) + math.radians(60) * near * (1 if d > 0 else -1) * .7
            it.append((r * math.cos(t), r * math.sin(t), z, t + math.pi / 2 + a))
    bricks('tower', it, bm)
    # inner shell so the inside is dark and calm, with an oculus
    im = mat('in', '#cda680', .9); V, F = [], []; m0, k0 = 120, 40
    for i in range(m0):
        t = 2 * math.pi * i / m0
        for j in range(k0 + 1):
            z = 9.2 * j / k0; u = z / H; q = (R * (1 - .16 * u - .34 * u ** 5) + .18 * (1 - u) ** 3) - .16; V.append((q * math.cos(t), q * math.sin(t), z))
    for i in range(m0):
        t = math.degrees(2 * math.pi * (i + .5) / m0)
        for j in range(k0):
            z = 9.2 * (j + .5) / k0
            if abs(t - 248) < 19 * math.sqrt(max(0, 1 - (z / 4.75) ** 2.4)): continue
            q = (i + 1) % m0; F.append((i * (k0 + 1) + j, q * (k0 + 1) + j, q * (k0 + 1) + j + 1, i * (k0 + 1) + j + 1))
    mesh('in', V, F, im)
    box('bench', (1.6, .5, .45), (.55, 1.9, .22), im, .02, (0, 0, -.4))
    point((.4, .6, 3.4), 300, '#ffcb96', .5)
    # ground: ripples and dunes
    sand = mat('sand', '#d9b185', .95, color2='#cfa273', nscale=.25, bump=.25, bscale=9, coords='Object')
    n = 260; V, F = [], []
    for a in range(n):
        for b in range(n):
            x = -70 + 140 * a / (n - 1); y = -26 + 170 * (b / (n - 1)) ** 1.6
            far = smooth(14, 70, math.hypot(x, y))
            z = 7.5 * far * (noise.noise(Vector((x * .021 + 3, y * .03, 0))) + .18) + .22 * noise.noise(Vector((x * .16, y * .16, 4))) * smooth(4.5, 11, math.hypot(x, y))
            V.append((x, y, z - .02))
    for a in range(n - 1):
        for b in range(n - 1): F.append((a * n + b, (a + 1) * n + b, (a + 1) * n + b + 1, a * n + b + 1))
    g = mesh('g', V, F, sand)
    nt = sand.node_tree; wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 1.5; wv.inputs['Distortion'].default_value = 5; wv.inputs['Detail'].default_value = 3
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .35; bp.inputs['Distance'].default_value = .08
    tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], wv.inputs['Vector']); nt.links.new(wv.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], nt.nodes['Principled BSDF'].inputs['Normal'])
    # a brick path and a low wall that follows it
    pth = []
    for j in range(150):
        y = -2.9 - j * .125
        cx = -1.25 + .9 * math.sin((y + 3) * .16) - .03 * (y + 3)
        for i in range(-4, 5): pth.append((cx + (i + .5 * (j % 2)) * PX, y, .03, 0, -1, 1))
    bricks('path', pth, bm, seed=6)
    # far mountains
    mt = mat('mt', '#8e9ab5', 1); mt2 = mat('mt2', '#a9aebd', 1)
    for k, (yy, hh, m, sd) in enumerate(((190, 30, mt, 2), (240, 42, mt2, 9))):
        V, F = [], []
        for i in range(400):
            x = -420 + 840 * i / 399; h = hh * (.35 + .65 * abs(noise.fractal(Vector((x * .013 + sd, 0, sd)), 1, 2, 6)) * 1.6)
            V += [(x, yy, -5), (x, yy, h)]
        for i in range(399): F.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
        mesh('mt', V, F, m)
    sun(19, -28, 5.6, '#ffd2a0', .5)
    camera((-5.0, -15.2, 1.7), (.35, 0, 1.7), 27, shift=(0, .15))
    render('raj-desert')


# ------------------------------------------------------------------ 4. the kiln yard: five catenary vaults
def kiln():
    reset(2000, 1250, 150, exposure=.15)
    sky('#6f9fd8', '#eaeae4', .95, '#b7a68c')
    bm = brickmat(a='#b08a66', b='#d6b48a', c='#7a5442')
    x = -8.6; dk = mat('fl', '#b7a58b', .8, bump=.2, color2='#a59479', nscale=1); pl = mat('pl', '#dccdb4', .92)
    wood = mat('wood', '#6d4a2f', .5, color2='#96683f', nscale=3); it = []
    mor = mat('mor', '#b59c7c', .95)
    pots = [mat('p1', '#b0663f', .8, bump=.2), mat('p2', '#c98b5a', .85, bump=.2), mat('p3', '#2a4fd0', .18, coat=1), mat('p4', '#e5dccb', .5), mat('p5', '#1f9c94', .2, coat=1)]
    rng = random.Random(3)
    for k, (w, h, d) in enumerate(((3.0, 4.4, 8), (4.1, 6.5, 9), (2.7, 3.7, 7.5), (3.6, 5.5, 9), (2.8, 4.1, 8))):
        cx = x + w / 2; x += w + .06
        # walk the catenary at brick pitch
        c = w / 2.6; q = math.cosh(w / 2 / c) - 1
        P = [(-w / 2 + w * t / 400, h * (1 - (math.cosh((-w / 2 + w * t / 400) / c) - 1) / q)) for t in range(401)]
        s, last, row = 0, 0, 0
        for a, b in zip(P, P[1:]):
            s += math.dist(a, b)
            if s - last >= PZ:
                last = s; row += 1; an = math.atan2(b[1] - a[1], b[0] - a[0])
                for i in range(int(d / PX)):
                    y = (i + .5 * (row % 2)) * PX
                    if y > .8 and rng.random() < .0: continue
                    edge = i == 0
                    it.append((cx + a[0], y - (.06 if row % 2 and edge else 0), a[1], math.pi / 2, -1, 1, 0, -an))
        V = [(cx + a[0], y, a[1]) for a in P[::8] for y in (.02, d)]; k9 = len(V) // 2
        mesh('sheet', V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(k9 - 1)], mor)
        # a back wall with a round window, and light inside
        lo = [q for q in P if q[1] < h * .6]; plate2d('bk', [(u * .985, v) for u, v in lo], [], .1, pl).location = (cx, d - .6, 0)
        area((cx, d * .55, h * .72), (cx, d * .35, 0), w * .5, 46 * h, '#ffc58a')
        # shelves of pots
        for z in (.5, 1.1, 1.7, 2.3):
            if z > h * .5: break
            ww = w * .62 * (1 - .35 * z / h)
            box('s', (ww, .4, .04), (cx, d * .5, z), wood)
            for u in range(int(ww / .3)):
                m = pots[rng.randrange(5)]; r = rng.uniform(.07, .12); hh = rng.uniform(.16, .32)
                lathe('pt', [(0, 0), (r * .6, 0), (r, hh * .5), (r * .55, hh * .85), (r * .7, hh)], m, 20).location = (cx - ww / 2 + .16 + u * .3, d * .5, z + .02)
    bricks('vaults', it, bm, size=(BW, .058, BD), seed=2)
    box('gd', (90, 60, .1), (0, 8, -.05), dk)
    box('st', (17.6, 1.6, .16), (-.2, -.6, .08), mat('cc', '#c9bfae', .85, bump=.1))
    for i in range(34):
        m = pots[(0, 1, 0, 1, 2, 3, 0, 4)[rng.randrange(8)]]; r = rng.uniform(.12, .3); h = r * rng.uniform(1.6, 2.6)
        px, py = rng.uniform(1.4, 8.2), rng.uniform(-3.6, -1.7)
        lathe('jar', [(0, 0), (r * .55, 0), (r * .9, h * .3), (r, h * .55), (r * .6, h * .85), (r * .5, h * .93), (r * .62, h), (r * .5, h), (r * .4, h * .9)], m, 40).location = (px, py, 0)
    box('wall', (50, .3, 2.6), (0, 15, 1.3), pl)
    tree((-10.6, 1.5, 0), 7.5, 2.4, 11000, .3, seed=13, col=('#4b6033', '#98a65a')); tree((11.4, 5, 0), 6.5, 2.0, 8000, seed=21, col=('#4b6033', '#98a65a'))
    sun(36, -58, 5.0, '#ffe3bd', .5)
    camera((3.6, -13.2, 1.65), (-.5, 2, 2.75), 25)
    render('raj-kiln')


# ------------------------------------------------------------------ 5. the round corner in Tehran
def corner():
    reset(2000, 1250, 150, exposure=.3)
    sky('#5b90d6', '#dfe9ef', .95, '#9a9a98')
    bm = brickmat(a='#cdb795', b='#eadcc0', c='#a88f72')
    R, LX, LY = 3.4, 9.5, 11
    def path(s):       # left wing, round corner, right wing: position and facing angle
        if s < LX: return (-LX - R * 0 + s - R, 0, 0)
        q = (s - LX) / R
        if q < math.pi / 2: return (-R + R * math.sin(q) - 0, R - R * math.cos(q), q)
        return (0, R + (s - LX - R * math.pi / 2), math.pi / 2)
    total = LX + R * math.pi / 2 + LY
    fl = 3.3; nf = 6; it = []
    glass = mat('gl', '#5f7fa0', .04, metal=.85); conc = mat('cc', '#d5d1c8', .8, bump=.08); wood = mat('wd', '#80583a', .5)
    def hole(s, f):    # tall windows, shuffled floor by floor
        o = [.35, 1.45, .8, 1.9, .1, 1.2][f % 6]
        u = (s + o) % 2.9
        return .55 < u < 1.75
    for j in range(int((nf * fl + 1.0) / PZ)):
        z = 3.9 + (j + .5) * PZ; f = int((z - 3.9) // fl); zz = (z - 3.9) - f * fl
        for i in range(int(total / PX)):
            s = (i + .5 * (j % 2)) * PX
            x, y, a = path(s)
            if f < nf and .55 < zz < 2.85 and hole(s, f): continue
            o = [.35, 1.45, .8, 1.9, .1, 1.2][min(f, 5)]; q = ((s + o - 1.75) % 2.9) / 1.7       # 0..1 across a pier
            band = zz < .5 or zz > 2.9 or f >= nf
            tw = 0 if band else math.radians(62) * math.sin(math.pi * min(q, 1)) ** 1.5
            out = .05 if band and j % 2 and not f >= nf else 0
            it.append((x + out * math.sin(a), y - out * math.cos(a), z, a + tw))
    bricks('t', it, bm)
    # the building behind the skin, glass set back
    def ring(name, off, z0, z1, m, n=48):
        P = []
        for i in range(n + 1):
            s = total * i / n; x, y, a = path(s); P.append((x - off * math.sin(a), y + off * math.cos(a)))
        # keep the ends square
        V = [(x, y, z0) for x, y in P] + [(x, y, z1) for x, y in P]; k = n + 1
        mesh(name, V, [(i, i + 1, i + 1 + k, i + k) for i in range(n)], m, smooth=False)
    ring('g', .42, 3.9, 3.9 + nf * fl + .6, glass, 160)
    for f in range(nf + 1):
        n = 90; P = []
        for i in range(n + 1):
            x, y, a = path(total * i / n); P.append((x - .06 * math.sin(a), y + .06 * math.cos(a)))
        P += [(-9, R + LY), (-LX - R, 9)]
        c = plate2d('slab', P, [], .22, conc); c.rotation_euler = (0, 0, 0); c.location.z = 3.9 + f * fl + (0 if f < nf else .95)
    # frames in the openings
    fr = mat('fr', '#23272b', .4, metal=.4)
    for f in range(nf):
        o = [.35, 1.45, .8, 1.9, .1, 1.2][f % 6]; s = .55 - o
        while s < total:
            for e in (s, s + .6, s + 1.2):
                if 0 < e < total:
                    x, y, a = path(e); box('fr', (.05, .28, 2.35), (x - .22 * math.sin(a), y + .22 * math.cos(a), 3.9 + f * fl + 1.7), fr, 0, (0, 0, a))
            s += 2.9
    # street floor: glass and round columns
    ring('sg', 1.5, 0, 3.8, glass, 60); point((-3, 4, 2.5), 300, '#ffc98f', .5)
    for s in np.arange(.5, total, 2.9):
        x, y, a = path(s); lathe('col', [(.2, 0), (.2, 3.8)], conc, 32).location = (x - .4 * math.sin(a), y + .4 * math.cos(a), 0)
    # city
    n1 = mat('n1', '#c4c0b8', .9, bump=.1); n2 = mat('n2', '#b5b7b9', .9, bump=.1)
    box('b1', (14, 14, 17), (-20.5, 7.3, 8.5), n1); box('b2', (14, 16, 14), (-7, 23, 7), n2); box('b3', (16, 14, 20), (22, 34, 10), n1)
    for f in range(4):
        for i in range(4): box('w', (1.6, .1, 1.7), (-25.6 + i * 3.3, .28, 4.6 + f * 3.3), glass)
    pave = mat('pave', '#a5a3a0', .8, bump=.2, color2='#979592', nscale=1.4); asph = mat('as', '#4a4c50', .7, bump=.3, bscale=50)
    box('road', (160, 160, .1), (0, 0, -.2), asph); box('pv', (30, 24, .2), (-11.8, 8.8, -.1), pave, .4)
    for i in range(6): box('zb', (.5, 3.4, .01), (4.6 + .0, -6 + 0, -.14), n2) if i == 0 else box('zb', (.5, 3.6, .012), (3.8 + i * 1.0, -5.6, -.144), mat('zz', '#e2e2de', .7))
    tree((-8.6, -1.9, 0), 6.6, 1.8, 8000, .2, seed=31); tree((1.9, 9.4, 0), 6.2, 1.7, 7000, seed=17)
    sun(38, -62, 5.4, '#fff0d6', .5)
    camera((11, -25.5, 1.65), (-2.4, 3, 1.65), 25, shift=(0, .285))
    render('raj-corner')


for n, f in {'wave': wave, 'wave-in': wave_in, 'wave-line': wave_line, 'library': library, 'desert': desert, 'kiln': kiln, 'corner': corner}.items():
    if wanted(n):
        f()
