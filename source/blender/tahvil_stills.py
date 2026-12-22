"""Tahvil: five pictures from the bench and one from the new-year table.
Names: blueing, lapis, spring, gears, haftsin"""
from kit import *
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))


def gear(name, n, r, dep, th, m, spokes=5, hub=.22, bore=.07, rim=.86, wire=0):
    """a flat toothed wheel with open spokes, bevelled so edges catch light"""
    out = []
    for i in range(n):
        a, w = i / n * 2 * math.pi, 2 * math.pi / n
        for f, R in ((0, r - dep), (.16, r - dep * .25), (.27, r), (.43, r), (.54, r - dep * .25), (.7, r - dep)): out.append((R * math.cos(a + w * f), R * math.sin(a + w * f)))
    holes = [[(bore * r * math.cos(-t / 24 * 2 * math.pi), bore * r * math.sin(-t / 24 * 2 * math.pi)) for t in range(24)]]
    for i in range(spokes):
        a, b = i / spokes * 2 * math.pi, 2 * math.pi / spokes; ro, ri = (r - dep) * rim, r * hub; g1, g2 = .055 * r / ro, .055 * r / ri
        p = [(ro * math.cos(t), ro * math.sin(t)) for t in np.linspace(a + g1, a + b - g1, 16)] + [(ri * math.cos(t), ri * math.sin(t)) for t in np.linspace(a + b - g2, a + g2, 10)]
        holes.append(p[::-1])
    return plate2d(name, out, holes, th, m, bevel=th * .16)


def curve(p, n=8):
    """the same outline, rounded (Catmull-Rom)"""
    P = [np.array(q, float) for q in [p[0]] + list(p) + [p[-1]]]; out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for k in range(n): t = k / n; q = .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3); out.append((max(0, q[0]), q[1]))
    return out + [tuple(p[-1])]


def bench(col='#28324a', rough=.5):
    m = mat('bench', col, rough, bump=.05, bscale=9); box('floor', (60, 60, .2), (0, 0, -.1), m); return m


def spun(name, col, rough=.28):
    m = mat(name, col, rough, metal=1); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Anisotropic'].default_value = .75; return m


def blueing():
    reset(1800, 1200, 90, exposure=.1); world('#aebbd2', .35); random.seed(5)
    bench('#1a2340', .42); area((-5, 6, 7), (0, 0, 0), 5, 650, '#fff3e2'); area((6, 2, 4), (0, 0, 0), 3, 260, '#9db8ff'); area((0, -7, 5), (0, 0, 0), 4, 160)
    tray = spun('tray', '#d8c39c', .36); lathe('t', [(0, .02), (4.1, .02), (4.22, .12), (4.3, .42), (4.42, .42), (4.42, 0), (0, 0)], tray, 220)
    # the colours steel passes through as it is warmed: straw, bronze, purple, blue, sky
    ramp = ['#cfd3d8', '#d8c58b', '#c9973f', '#a65a2b', '#7a2f52', '#4a2a86', '#2338b4', '#2f62d6', '#6f9fe0']
    for i, c in enumerate(ramp):
        m = mat('s%d' % i, c, .2, metal=1); a = math.radians(200 - i * 27.5)
        for ring, R in ((0, 3.3), (1, 2.35)):
            x, y = R * math.cos(a), R * math.sin(a); s = 1 if ring == 0 else .8
            o = lathe('sc', [(0, 0), (.36, 0), (.36, .015), (.36, .1), (.355, .108), (.325, .152), (.315, .16), (.3, .16), (0, .16)], m, 60); o.location = (x, y, .03); o.scale = (s, s, s)
            b = box('slot', (.62 * s, .07 * s, .08), (x, y, .155 * s), mat('dark%d%d' % (i, ring), '#0a0f1e', .6), rot=(0, 0, random.uniform(0, 3)))
    m = mat('hand', '#2442c4', .17, metal=1)
    for k, (L, rz, x, y) in enumerate(((2.5, .35, -.55, -.35), (1.7, 1.25, .75, -.75))):
        P = [(-.03, 0), (-.13, L * .3), (0, L), (.13, L * .3), (.03, 0), (.05, -.5), (-.05, -.5)]; v = [(px, py, 0) for px, py in P] + [(0, L * .3, .07), (0, 0, .06)]
        f = [(0, 1, 7, 8), (1, 2, 7), (2, 3, 7), (3, 4, 8, 7), (4, 5, 8), (5, 6, 8), (6, 0, 8), (6, 5, 4, 3, 2, 1, 0)]
        o = mesh('hand', v, f, m, smooth=False); o.location = (x, y, .06); o.rotation_euler = (0, 0, rz - 1.4)
    tw = spun('tw', '#c9d1db', .3)
    for s in (1, -1): tube('tw', [(2.05, -.95 + s * .02, .16), (3.2, -1.6 + s * .11, .5), (5, -2.7 + s * .28, 1.15), (7.5, -4.3 + s * .1, 1.9)], .1, tw, taper=lambda t: .35 + t * 1.5)
    camera((1.2, -9.4, 6.4), (.25, -.05, 0), 56, fstop=2, focus=(-.1, .4, .2)); render('blueing')


def lapis():
    reset(1800, 1200, 90, exposure=.05); world('#c9d3e2', .5); random.seed(9); bench('#c4ccd6', .6)
    area((-5, 5, 7), (0, 0, 0), 4, 720, '#fff4e6'); area((6, -1, 5), (0, 0, 0), 4, 240, '#bcd0ff')
    m = bpy.data.materials.new('lap'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = .22; b.inputs['Coat Weight'].default_value = .5
    tc = N.new('ShaderNodeTexCoord')
    def ns(s, d, dist=0): n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = s; n.inputs['Detail'].default_value = d; n.inputs['Distortion'].default_value = dist; L.new(tc.outputs['Object'], n.inputs[0]); return n
    def rp(src, st): r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; [e.new(.5) for _ in st[2:]]; [(setattr(e[i], 'position', p), setattr(e[i], 'color', (*lin(c), 1))) for i, (p, c) in enumerate(st)]; L.new(src.outputs[0], r.inputs[0]); return r
    a = rp(ns(1.3, 9, 1.2), [(.3, '#0b1a4d'), (.47, '#1a3a94'), (.6, '#2a52b4'), (.74, '#c9d3e6')]); g = rp(ns(26, 3), [(.0, '#000000'), (.69, '#000000'), (.72, '#ffffff'), (1, '#ffffff')])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(g.outputs[0], mx.inputs[0]); L.new(a.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*lin('#e0b85c'), 1); L.new(mx.outputs[2], b.inputs['Base Color']); L.new(g.outputs[0], b.inputs['Metallic'])
    # a sawn slab with three dials already cut from it
    rng = random.Random(3); out = [((4.3 + .55 * noise.noise(Vector((math.cos(t) * 1.7, math.sin(t) * 1.7, 4))) * 2.2) * math.cos(t) * 1.12, (2.6 + .5 * noise.noise(Vector((math.cos(t) * 2, math.sin(t) * 2, 9))) * 2) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 140, endpoint=False)]
    C = [(-2.5, .25), (.2, .35)]; holes = [[(cx + 1.1 * math.cos(-t), cy + 1.1 * math.sin(-t)) for t in np.linspace(0, 2 * math.pi, 96, endpoint=False)] for cx, cy in C]
    o = plate2d('slab', out, holes, .34, m, bevel=.025); o.location = (-.6, .9, 0)
    for i, (x, y, z, rx, ry) in enumerate(((2.35, -2.0, .03, 0, 0), (-1.1, -2.55, .03, 0, 0), (4.75, -.55, .52, .42, .3))):
        ho = [(.33 * math.cos(-t), -.54 + .33 * math.sin(-t)) for t in np.linspace(0, 2 * math.pi, 60, endpoint=False)]
        d = plate2d('dial', [(1.06 * math.cos(t), 1.06 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 120, endpoint=False)], [ho], .07, m, bevel=.012); d.location = (x, y, z); d.rotation_euler = (rx, ry, i * 2.1)
    for i in range(170): o = ball('dust', m, rng.uniform(.01, .034), 2, .05, seed=i); o.location = (rng.gauss(0, 2.7), rng.gauss(-1.5, 1.1), .015)
    r = ball('raw', m, 1.3, 5, .55, 1.2, seed=4); r.location = (4.9, 2.4, .85); r.scale = (1.2, .9, .85)
    camera((.5, -9.6, 6.6), (.75, .05, .1), 47, fstop=2.8, focus=(.8, -1.2, .1)); render('lapis')


def spring():
    reset(1800, 1200, 96, exposure=.05); world('#8fa2c4', .3); random.seed(2); bench('#0f1833', .36)
    area((-4, 5, 6), (0, 0, 0), 3.4, 420, '#fff2df'); area((6, 1, 3), (0, 0, 0), 3, 230, '#8fb0ff'); area((0, -6, 2.2), (0, 0, .3), 3, 60)
    gd = spun('gold', '#e4b76c', .24); st = spun('st', '#d5dbe3', .22); bl = mat('bl', '#2a4be0', .16, metal=1); rub = mat('rub', '#c4123f', .04, coat=1, sss=.2)
    e = bpy.data.objects.new('e', None); link(e); before = set(bpy.data.objects)
    lathe('rim', [(2.0, .3), (2.35, .3), (2.38, .33), (2.38, .55), (2.35, .58), (2.0, .58), (1.97, .55), (1.97, .33), (2.0, .3)], gd, 200)
    for k in range(3):
        a = k * 2 * math.pi / 3; b = box('arm', (2.02, .2, .12), (math.cos(a) * 1.0, math.sin(a) * 1.0, .42), gd, .03, rot=(0, 0, a))
    for k in range(16):
        a = (k + .5) * math.pi / 8; s = lathe('scr', [(0, 0), (.09, 0), (.09, .16), (.075, .19), (0, .19)], gd, 24); s.location = (2.37 * math.cos(a), 2.37 * math.sin(a), .44); s.rotation_euler = (0, math.pi / 2, a)
    lathe('hub', [(0, .1), (.3, .1), (.34, .3), (.34, .62), (.2, .68), (.16, .95), (0, .98)], st, 80); j = lathe('jw', [(0, .9), (.13, .9), (.13, 1.02), (.08, 1.05), (0, 1.03)], rub, 50)
    pts = [((.3 + 1.42 * t) * math.cos(t * 11 * 2 * math.pi), (.3 + 1.42 * t) * math.sin(t * 11 * 2 * math.pi), .8 + .03 * math.sin(t * 9)) for t in np.linspace(0, 1, 900)]
    # the last turn lifts and sweeps back over the coil (a Breguet overcoil)
    lx = [(math.cos(q) * R, math.sin(q) * R, z) for q, R, z in ((.35, 1.7, .86), (.75, 1.66, .98), (1.2, 1.5, 1.12), (1.8, 1.24, 1.16), (2.5, 1.0, 1.16))]; tube('hs', pts + lx, .021, bl, res=3)
    for o in set(bpy.data.objects) - before: o.parent = e
    e.rotation_euler = (math.radians(9), math.radians(-7), 0); e.location = (-.2, 0, .1)
    tw = spun('tw', '#c9d1db', .28)
    for s in (1, -1): tube('tw', [(1.55, 1.0 + s * .03, 1.28), (2.6, 1.7 + s * .14, 1.8), (4.2, 2.9 + s * .3, 2.6), (7, 5 + s * .1, 4)], .1, tw, taper=lambda t: .3 + t * 1.5)
    for x, y, r in ((-4.2, 2.2, .3), (3.9, -1.5, .24), (-3.6, -1.8, .2)):
        o = lathe('sc', [(0, 0), (r, 0), (r, r * .4), (r * .85, r * .5), (0, r * .5)], bl, 50); o.location = (x, y, 0); box('sl', (r * 1.8, r * .2, .06), (x, y, r * .5), mat('dk', '#070b18', .7), rot=(0, 0, x))
    camera((-1.6, -6.2, 3.7), (.25, .1, .6), 60, fstop=1.2, focus=(.2, -.5, .85)); render('spring')


def gears():
    reset(1800, 1200, 90, exposure=.05); world('#9fb0cc', .35); random.seed(14); bench('#d0d6de', .55)
    area((-5, 6, 6), (0, 0, 0), 4, 620, '#fff1dc'); area((6, 0, 3), (0, 0, 0), 3, 240, '#a7c0ff')
    gd, br, st = spun('gd', '#e7bd74', .26), spun('br', '#c99a58', .34), spun('st', '#d3dae2', .24); ru = mat('ru', '#c4123f', .05, coat=1)
    S = [(84, 1.9, gd, -1.9, .5, 6), (60, 1.3, br, 1.35, 1.1, 5), (48, 1.0, st, .45, -1.15, 4), (72, 1.55, gd, 3.6, -.55, 5), (36, .75, br, -.65, -2.35, 4), (54, 1.15, st, -3.9, -1.6, 5), (40, .85, gd, 2.3, -2.55, 4), (66, 1.45, br, -4.7, 2.2, 6), (30, .6, gd, -2.3, -2.0, 3), (90, 2.0, st, 1.5, 3.9, 6), (44, .9, gd, 4.9, 2.2, 4)]
    for i, (n, r, m, x, y, sp) in enumerate(S):
        o = gear('g', n, r, r * .1, .11, m, sp); o.location = (x, y, .02 + (i % 3) * .015); o.rotation_euler = (0, 0, random.random() * 3)
        if i % 3 == 0: o.rotation_euler = (random.uniform(-.09, .09), random.uniform(-.09, .09), random.random() * 3); o.location.z = .2
        ax = lathe('ax', [(0, -.1), (.07 * r + .02, -.1), (.07 * r + .02, .34), (.035 * r, .4), (.02 * r, .75), (0, .77)], st, 24); ax.location = o.location
        pn = gear('p', 12, r * .22, r * .04, .2, st, 0, bore=.3); pn.location = (x, y, o.location.z + .11)
    for i in range(12): o = lathe('ru', [(.045, 0), (.13, 0), (.15, .03), (.15, .09), (.12, .12), (.045, .06)], ru, 40); o.location = (random.uniform(-3.4, 3.4), random.uniform(-3.3, .2), .02)
    camera((.9, -8.2, 3.5), (0, -.35, .1), 74, fstop=1.0, focus=(-.3, -1.4, .15)); render('gears')


def haftsin():
    reset(2000, 1250, 110, exposure=.12); world('#dfe7f3', .55); random.seed(21); noise.seed_set(3)
    cloth = mat('cloth', '#eef1f5', .85, bump=.12, bscale=3); V, F = [], []; n = 90
    for j in range(n):
        for i in range(n): x, y = (i / (n - 1) - .5) * 24, (j / (n - 1) - .5) * 16; V.append((x, y, .05 * noise.noise(Vector((x * .5, y * .8, 0))) + .03 * noise.noise(Vector((x * 1.7, y * .6, 3)))))
    for j in range(n - 1):
        for i in range(n - 1): F.append((j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i))
    mesh('cloth', V, F, cloth); box('wall', (30, .2, 14), (0, 7.5, 6), mat('wall', '#22397c', .9))
    area((-8, -2, 8), (0, 0, .5), 4.5, 1350, '#fff0d8'); area((8, 1, 6), (0, 0, 1), 4, 380, '#a9c0ff')
    gl = mat('glass', '#ffffff', .01, trans=1, ior=1.45); wat = mat('water', '#eaf6ff', .0, trans=1, ior=1.33)
    # the watch in its box
    lap, inn = mat('lap', '#14255e', .3, coat=.6), mat('inn', '#e9edf3', .8, bump=.05); B = bpy.data.objects.new('B', None); link(B); bf = set(bpy.data.objects)
    box('b1', (3.3, 3.3, .9), (0, 0, .45), lap, .08, seg=5); box('b2', (2.95, 2.95, .1), (0, 0, .9), inn, .03); cu = ball('cu', inn, 1, 4); cu.scale = (1.25, 1.3, .36); cu.location = (0, 0, .95)
    ld = box('lid', (3.3, .5, 3.3), (0, 1.95, 2.3), lap, .08, rot=(math.radians(-14), 0, 0), seg=5); l2 = box('lid2', (2.95, .06, 2.95), (0, 1.7, 2.24), inn, .02, rot=(math.radians(-14), 0, 0))
    m = bpy.data.materials.new('face'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; im = N.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(HERE, 'tahvil_face.png')); bs = N['Principled BSDF']; L.new(im.outputs[0], bs.inputs['Base Color']); L.new(im.outputs[1], bs.inputs['Alpha']); bs.inputs['Roughness'].default_value = .16; bs.inputs['Coat Weight'].default_value = .8
    w = 2.9; p = mesh('face', [(-w / 2, -w / 2, 0), (w / 2, -w / 2, 0), (w / 2, w / 2, 0), (-w / 2, w / 2, 0)], [(0, 1, 2, 3)], m, smooth=False); uv = p.data.uv_layers.new(); [setattr(uv.data[i], 'uv', c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; p.location = (0, -.06, 1.36); p.rotation_euler = (math.radians(9), 0, 0)
    for o in set(bpy.data.objects) - bf: o.parent = B
    B.rotation_euler = (0, 0, math.radians(-13)); B.location = (.5, -1.7, .03)
    # sabzeh: sprouted wheat tied with a ribbon
    dish = mat('dish', '#2b9da6', .12, coat=1); lathe('ds', [(0, .05), (1.15, .05), (1.6, .22), (1.66, .5), (1.6, .52), (1.5, .3), (0, .28)], dish, 120).location = (-4.1, 1.7, 0)
    gm = [mat('gr%d' % i, c, .5, sss=.2, sss_r=(.4, 1, .2)) for i, c in enumerate(('#4f9a2c', '#6fb63a', '#3d8226'))]; blades = []
    for k in range(9):
        a, h, b = random.uniform(0, 6.3), random.uniform(1.5, 2.1), random.uniform(.1, .5); w0 = .045
        V = []; F = [];
        for i in range(7): t = i / 6; x = b * t * t; z = h * t * (1 - .1 * b * t); ww = w0 * (1 - t ** 3); V += [(x, -ww, z), (x + .012, 0, z), (x, ww, z)]
        for i in range(6): F += [(i * 3, i * 3 + 1, i * 3 + 4, i * 3 + 3), (i * 3 + 1, i * 3 + 2, i * 3 + 5, i * 3 + 4)]
        blades.append(mesh('bl', V, F, gm[k % 3]))
    for i in range(1500): a, r = random.uniform(0, 6.3), 1.38 * math.sqrt(random.random()); dup(random.choice(blades), (-4.1 + r * math.cos(a), 1.7 + r * math.sin(a), .25), (random.uniform(-.12, .12), random.uniform(-.12, .12), random.uniform(0, 6.3)), random.uniform(.8, 1.12))
    [hide(b) for b in blades]; rib = mat('rib', '#c4183f', .35, sss=.1); lathe('rb', [(1.43, .95), (1.47, .95), (1.49, 1.05), (1.47, 1.17), (1.43, 1.17)], rib, 100).location = (-4.1, 1.7, 0)
    # apples, coins, garlic-white eggs, candles, a goldfish
    ap = mat('ap', '#c21a2b', .18, coat=.7, color2='#d9502a', nscale=2.6, sss=.1); stem = mat('stm', '#4a321c', .7)
    for x, y, s, r in ((-2.3, -2.4, .78, .3), (-3.65, -1.75, .72, 1.4), (-2.75, -.95, .7, 2.2)):
        o = lathe('ap', [(0, .28), (.1, .2), (.35, .08), (.68, .14), (.95, .55), (.98, .95), (.8, 1.32), (.48, 1.47), (.2, 1.42), (.06, 1.28), (0, 1.22)], ap, 90, .05, r); o.scale = (s, s, s); o.location = (x, y, -.04); o.rotation_euler = (random.uniform(-.15, .15), random.uniform(-.15, .15), r); tube('st', [(x, y, 1.18 * s), (x + .04, y, 1.45 * s), (x + .14, y, 1.75 * s)], .035, stem)
    co = spun('coin', '#e3b252', .28)
    for i in range(26): o = lathe('co', [(0, 0), (.33, 0), (.36, .02), (.36, .06), (.33, .08), (.3, .06), (0, .06)], co, 50); k = i % 13; o.location = (4.0 + random.gauss(0, .5), -2.3 + random.gauss(0, .42), .04 + .035 * (i // 6)); o.rotation_euler = (random.uniform(-.12, .12), random.uniform(-.12, .12), 0)
    wax = mat('wax', '#f3f5fa', .4, sss=.6, sss_r=(1, .7, .5), sss_s=.3); fl = bpy.data.materials.new('fl'); fl.use_nodes = True; q = fl.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value = (0, 0, 0, 1); q.inputs['Emission Color'].default_value = (1, .5, .12, 1); q.inputs['Emission Strength'].default_value = 1.9; core = fl.copy(); core.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (1, .86, .5, 1)
    sil = spun('sil', '#dbe1e8', .18)
    for x, y, h in ((3.1, 2.3, 2.45), (4.3, 2.75, 1.85)):
        lathe('ch', [(0, 0), (.7, 0), (.72, .06), (.3, .16), (.12, .3), (.1, .75), (.22, .85), (.36, .95), (.36, 1.02), (0, 1.02)], sil, 80).location = (x, y, 0); lathe('wx', [(0, 1), (.21, 1), (.2, 1 + h), (.1, 1.02 + h), (0, 1 + h)], wax, 50).location = (x, y, 0); tube('wick', [(x, y, h + 1), (x + .01, y, h + 1.1), (x + .03, y, h + 1.17)], .014, stem); FL = curve([(0, 0), (.06, .05), (.095, .15), (.08, .28), (.04, .44), (0, .6)]); lathe('f', FL, fl, 40).location = (x, y, h + 1.06); lathe('fc', [(a * .55, b * .55) for a, b in FL], core, 40).location = (x - .02, y - .12, h + 1.09); point((x, y, h + 1.35), 26, '#ffb060', .12)
    lathe('bw', curve([(0, .06), (.7, .06), (1.15, .4), (1.38, 1.0), (1.2, 1.62), (.98, 1.86), (1.04, 1.95), (.98, 1.95), (.92, 1.86), (1.14, 1.6), (1.31, 1.0), (1.09, .45), (.66, .12), (0, .12)]), gl, 140).location = (6.1, .4, 0); lathe('wt', curve([(0, .125), (.655, .125), (1.085, .455), (1.3, 1.0), (1.17, 1.5)]) + [(0, 1.5)], wat, 140).location = (6.1, .4, 0)
    fi = mat('fish', '#ef5a1c', .25, coat=.8, sss=.3, sss_r=(1, .3, .1)); b = ball('fi', fi, .2, 4); b.scale = (2.0, .75, 1); b.location = (6.05, .3, .95); b.rotation_euler = (0, .12, .5); t = mesh('tl', [(0, 0, 0), (.42, .08, .26), (.34, 0, 0), (.42, -.06, -.22)], [(0, 1, 2), (0, 2, 3)], fi, smooth=False); t.location = (6.05 - .33, .3 - .18, 1.0); t.rotation_euler = (0, 0, math.pi + .5)
    eg = [mat('e%d' % i, c, .3, coat=.5, sss=.2) for i, c in enumerate(('#2747c8', '#f4f6f8', '#2b9da6'))]
    for i, (x, y) in enumerate(((-.9, 1.9), (0, 2.45), (.75, 1.85))): o = ball('eg', eg[i], .52, 4); o.scale = (.8, .8, 1.05); o.location = (x - 1.2, y + .3, .5); o.rotation_euler = (.1 * i, .15, 0)
    camera((.4, -13.4, 5.6), (.85, .1, 1.35), 47, fstop=3.2, focus=(.5, -1.9, 1.3)); render('haftsin')


for f in (blueing, lapis, spring, gears, haftsin):
    if wanted(f.__name__): f()
