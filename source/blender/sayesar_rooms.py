"""Sayesar: three rooms (stained glass, vaulted pool room, rooftop)."""
from kit import *
import sayesar_courtyard as C

R = random.Random(11)
TAU = 2 * math.pi


def pane(c):
    m = bpy.data.materials.new('p' + c); m.use_nodes = True; nt = m.node_tree
    out = nt.nodes['Material Output']; t = nt.nodes.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (*lin(c), 1)
    g = nt.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .08; mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .05
    nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(g.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0]); return m


def cushion(w, d, h, loc, m, rot=(0, 0, 0), seed=1, sq=.45):
    o = ball('cu', m, 1, 5, 0, 1)
    for v in o.data.vertices:
        x, y, z = v.co
        sx, sy = math.copysign(abs(x) ** sq, x), math.copysign(abs(y) ** sq, y)
        k = noise.noise(Vector((x * 2 + seed, y * 2, z * 2))) * .1
        v.co = (sx * w / 2 * (1 - .05 * abs(sy)), sy * d / 2 * (1 - .05 * abs(sx)), (z + k) * h / 2)
    o.location = loc; o.rotation_euler = rot
    return o


def cloth(w, d, loc, m, amp=.02, seed=0, drop=.0, n=70):
    v, f = [], []
    for i in range(n + 1):
        for j in range(n + 1):
            x, y = (i / n - .5) * w, (j / n - .5) * d
            z = amp * noise.fractal(Vector((x * 2.6 + seed, y * 2.1, 0)), 1, 2, 4) + amp * .6 * math.sin(y * 9 + 3 * noise.noise(Vector((x, y, seed))))
            e = abs(x) - (w / 2 - drop)
            if drop and e > 0: z -= e * 1.0; x = math.copysign(w / 2 - drop + .015 + .02 * math.sin(y * 14), x)
            v.append((x, y, z))
    for i in range(n):
        for j in range(n): a = i * (n + 1) + j; f.append((a, a + n + 1, a + n + 2, a + 1))
    o = mesh('cloth', v, f, m); o.location = loc
    s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .018; return o


def bed(x, y, z, throw, frame, w=1.9, d=2.1, head=1):
    box('fr', (w + .16, d + .16, .22), (x, y, z + .14), frame, .02)
    ln = mat('linen', '#f3ede2', .95, sheen=.5, bump=.12, bscale=60)
    box('mt', (w, d, .32), (x, y, z + .41), ln, .07, seg=6)
    cloth(w + .5, d * .74, (x, y - head * d * .12, z + .59), ln, .016, 2, .3)
    cloth(w + .52, d * .34, (x, y - head * d * .27, z + .612), throw, .014, 5, .31)
    for sx in (-1, 1):
        cushion(.72, .46, .24, (x + sx * .44, y + head * (d / 2 - .3), z + .72), ln, (head * .5, 0, sx * .05), sx + 3)
        cushion(.5, .4, .2, (x + sx * .34, y + head * (d / 2 - .62), z + .77), throw, (head * .75, 0, sx * .12), sx + 7)


def orsi_room():
    reset(1800, 1200, 110, view='AgX'); bpy.context.scene.view_settings.look = 'AgX - Medium High Contrast'; bpy.context.scene.view_settings.exposure = 1.0
    pl = mat('gach', '#eee6d8', .85, bump=.12, bscale=14); wood = mat('wood', '#5a3620', .45, color2='#7d5030', nscale=4, coat=.25)
    fl = mat('fl', '#b98f68', .6, color2='#a87d58', nscale=3)
    X, Y, Z = 3.0, 6.2, 3.9
    box('floor', (2 * X, Y, .1), (0, Y / 2, -.05), fl); box('ceil', (2 * X, Y, .1), (0, Y / 2, Z + .1), pl)
    for i in range(9): box('beam', (2 * X, .13, .18), (0, .35 + i * .7, Z - .03), wood, .015)
    box('right', (.2, Y, Z), (X + .1, Y / 2, Z / 2), pl); box('front', (2 * X, .2, Z), (0, -.1, Z / 2), pl)
    # back wall with niches
    holes = [arch(-1.95, .86, 1.05, 1.95, .5), arch(1.95, .86, 1.05, 1.95, .5), arch(0, 2.3, .0, 2.2, 1.1)]
    plate2d('back', [(-X, 0), (X, 0), (X, Z), (-X, Z)], holes, .3, pl).location = (0, Y, 0); box('b2', (2 * X, .1, Z), (0, Y + .3, Z / 2), mat('blue', '#0f6f78', .8, bump=.1))
    for x in (-1.95, 1.95): plate2d('t', arch(x, 1.0, 1.0, 1.95, .58), [arch(x, .86, 1.05, 1.95, .5)], .04, wood).location = (0, Y - .16, 0)
    # window wall on the left with three arched sashes
    cols = [pane(c) for c in ('#d81e3e', '#1f5fd0', '#f5a81a', '#17a067', '#fff3dc', '#bfe6f2')]
    ctr, w = [1.15, 3.1, 5.05], 1.6; hs = [arch(c, w, .35, 2.35, .85) for c in ctr]
    o = plate2d('left', [(0, 0), (Y, 0), (Y, Z), (0, Z)], hs, .3, pl)
    LM = Matrix.Translation((-X, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'); o.matrix_world = LM @ Matrix.Rotation(math.pi / 2, 4, 'X')
    for c in ctr:
        A = arch(0, w, .35, 2.35, .85)
        def zm(x):
            b = 2.35
            for (x0, z0), (x1, z1) in zip(A, A[1:]):
                if x0 != x1 and min(x0, x1) <= x <= max(x0, x1): b = max(b, z0 + (z1 - z0) * (x - x0) / (x1 - x0))
            return b
        n = 8; s = w / n
        for i in range(n):
            for j in range(15):
                x0, z0 = -w / 2 + i * s, .35 + j * s
                if z0 > zm(x0 + s / 2): continue
                d = min(i, n - 1 - i); k = (d + j) % 4
                v = [(x0, 0, z0), (x0 + s, 0, z0), (x0 + s, 0, z0 + s), (x0, 0, z0 + s)]; v = [(a, b, min(q, zm(max(min(a, w / 2 - .001), -w / 2 + .001)))) for a, b, q in v]
                m = mesh('p', v, [(0, 1, 2, 3)], cols[4 if j < 3 and k % 2 else [0, 2, 1, 3][k] if (i + j) % 2 else 5 if k == 1 else 4]); m.matrix_world = LM @ Matrix.Translation((c, 0, 0))
        for i in range(n + 1):
            x = -w / 2 + i * s; h = zm(max(min(x, w / 2 - .01), -w / 2 + .01)) - .35; m = box('v', (.03 if i % 4 else .07, .06, h), (0, 0, 0), wood); m.matrix_world = LM @ Matrix.Translation((c + x, 0, .35 + h / 2))
        for j in range(15):
            z = .35 + j * s; xs = [-w / 2 + .001 + q * (w - .002) / 80 for q in range(81) if zm(-w / 2 + .001 + q * (w - .002) / 80) >= z]
            if len(xs) > 1: m = box('h', (xs[-1] - xs[0], .06, .03 if j % 5 else .07), (0, 0, 0), wood); m.matrix_world = LM @ Matrix.Translation((c, 0, z))
    bed(.75, 4.75, 0, mat('th', '#0f5f6c', .95, sheen=.6, bump=.25, bscale=40), wood)
    rug = C.imgmat('rug', C.carpet_img()); box('rug', (3.4, 2.5, .02), (-.3, 2.35, .012), rug)
    pot = mat('turq', '#0f8a8e', .15, coat=1); bl = mat('cob', '#173f96', .15, coat=1)
    for x, z, m, s in ((-2.1, 1.06, pot, .5), (-1.8, 1.06, bl, .32), (1.95, 1.06, bl, .5), (2.2, 1.06, pot, .3)):
        o = lathe('v', [(0, 0), (.16, 0), (.3, .25), (.27, .5), (.1, .72), (.09, .9), (.13, .98), (.1, .98), (.07, .9), (.07, .7)], m, 48); o.scale = (s,) * 3; o.location = (x, Y + .06, z)
    box('tb', (.5, .5, .42), (-.72, 5.4, .21), wood, .03); lathe('lamp', [(0, 0), (.1, 0), (.11, .02), (.02, .05), (.02, .3)], mat('br', '#b98a3a', .25, metal=1), 32).location = (-.72, 5.4, .42)
    lathe('shade', [(.17, 0), (.1, .22)], mat('sh', '#ffd9a0', .8, emit=2.2), 40).location = (-.72, 5.4, .68)
    lathe('tray', [(0, 0), (.26, 0), (.28, .03), (.25, .012), (0, .012)], mat('cu', '#b86b3a', .22, metal=1), 48).location = (-.75, 2.6, .025)
    for a in (0, 2.3, 4.1): lathe('c', [(0, 0), (.03, 0), (.036, .05), (.032, .09), (.038, .11)], mat('tea', '#b2410e', .05, trans=.8), 24).location = (-.75 + .12 * math.cos(a), 2.6 + .12 * math.sin(a), .04)
    cushion(.7, .7, .22, (-1.7, 1.9, .14), mat('c1', '#8a1230', .95, sheen=.6), (0, 0, .3)); cushion(.7, .7, .22, (-1.75, 3.1, .14), mat('c2', '#d99a1f', .95, sheen=.6), (0, 0, -.2))
    world('#a9cdf0', 1.5); sun(33, 196, 13, '#fff0d8', .35)
    area((1.5, .3, 3.2), (0, 4, .5), 2.6, 75, '#fff1e0'); camera((1.75, .15, 1.52), (-.45, 5.0, 1.3), 23); render('room-orsi')


def hozkhaneh():
    reset(1800, 1200, 110, view='AgX'); bpy.context.scene.view_settings.look = 'AgX - Medium High Contrast'; bpy.context.scene.view_settings.exposure = .8
    br = mat('brick', '#c6a07a', .85); nt = br.node_tree; tx = nt.nodes.new('ShaderNodeTexBrick'); tc = nt.nodes.new('ShaderNodeTexCoord')
    tx.inputs['Color1'].default_value = (*lin('#cda67e'), 1); tx.inputs['Color2'].default_value = (*lin('#b58a62'), 1); tx.inputs['Mortar'].default_value = (*lin('#e2cfb4'), 1); tx.inputs['Scale'].default_value = 1
    tx.inputs['Brick Width'].default_value = .24; tx.inputs['Row Height'].default_value = .07; tx.inputs['Mortar Size'].default_value = .006
    R8, H = 3.9, 3.1; uv = nt.nodes.new('ShaderNodeUVMap'); nt.links.new(uv.outputs[0], tx.inputs[0]); nt.links.new(tx.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.invert = True; bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = .01; nt.links.new(tx.outputs[1], bp.inputs['Height']); nt.links.new(bp.outputs[0], nt.nodes['Principled BSDF'].inputs['Normal'])
    pl = mat('gach', '#eadfce', .85, bump=.12, bscale=14); turq = C.tilemat('t', '#0f7f88', '#17a09e', 7); wood = mat('wood', '#4a2c18', .5, color2='#70452a', nscale=5, coat=.2)
    # octagonal walls with deep arched alcoves
    side = 2 * R8 * math.tan(math.pi / 8)
    for k in range(8):
        a = k * math.pi / 4 + math.pi / 2; M = Matrix.Rotation(a - math.pi / 2, 4, 'Z') @ Matrix.Translation((0, R8, 0))
        if k == 4: continue
        o = plate2d('w', [(-side / 2 - .1, 0), (side / 2 + .1, 0), (side / 2 + .1, H + .5), (-side / 2 - .1, H + .5)], [arch(0, side * .74, .0 if k % 2 else .35, 1.75, .95)], .34, pl); o.matrix_world = M @ Matrix.Rotation(math.pi / 2, 4, 'X')
        o = plate2d('t', arch(0, side * .74 + .22, .0 if k % 2 else .35, 1.75, 1.08), [arch(0, side * .74, -.01 if k % 2 else .34, 1.75, .95)], .05, turq); o.matrix_world = M @ Matrix.Translation((0, -.19, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
        for q in (box('a', (side, .1, H + 1), (0, 0, 0), pl),): q.matrix_world = M @ Matrix.Translation((0, 1.5, H / 2))
        for sx in (-1, 1): q = box('s', (.1, 1.5, H + 1), (0, 0, 0), pl); q.matrix_world = M @ Matrix.Translation((sx * side * .42, .8, H / 2))
        q = box('b', (side, 1.5, .35), (0, 0, 0), pl); q.matrix_world = M @ Matrix.Translation((0, .75, .17 if k % 2 == 0 else -.17))
        q = box('cap', (side + .6, 2.2, .2), (0, 0, 0), pl); q.matrix_world = M @ Matrix.Translation((0, 1.0, H + .45))
        if k in (1, 2, 6, 7, 0): p = M @ Vector((0, .7, 2.0)); point(tuple(p), 26, '#ff9d50', .1)
    # brick dome with ribs of rotated courses and an open oculus
    n, m, v, f, uvs = 128, 60, [], [], []
    for i in range(m + 1):
        t = i / m * .9; ang = t * math.pi / 2
        for j in range(n):
            a = TAU * j / n; r = (R8 + .22) * math.cos(ang); star = 1 - .035 * abs(math.sin(4 * a + (3 if i // 6 % 2 else 0))) * math.sin(ang * 2)
            v.append((r * star * math.cos(a), r * star * math.sin(a), H + .25 + 2.7 * math.sin(ang) ** 1.0))
    for i in range(m):
        for j in range(n): f.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)); uvs.append((i, j))
    d = mesh('dome', v, f, br, smooth=False); L = d.data.uv_layers.new(name='UVMap').data
    for q, (i, j) in enumerate(uvs):
        rr = max(.35, math.cos(i / m * .9 * math.pi / 2)); u = R8 * TAU / n
        for c, (di, dj) in enumerate(((0, 0), (0, 1), (1, 1), (1, 0))): L[q * 4 + c].uv = ((j + dj) * u * (1 if rr > .5 else .5), (i + di) * .085)
    fl = mat('stone', '#bfae95', .35, color2='#a8977f', nscale=3, coat=.2); po = 1.35
    ring = lambda r, z: [(r * math.cos(math.pi / 8 + k * math.pi / 4), r * math.sin(math.pi / 8 + k * math.pi / 4), z) for k in range(8)]
    A, B = ring(po, 0), ring(7, 0); mesh('fl', A + B, [(k, (k + 1) % 8, 8 + (k + 1) % 8, 8 + k) for k in range(8)], fl, False)
    P, Qq = ring(po, .16), ring(po + .3, .16); lo, L2 = ring(po, -.7), ring(po + .3, 0); st = mat('mar', '#dfe3dc', .25, coat=.4)
    mesh('rim', P + Qq + L2, [(k, (k + 1) % 8, 8 + (k + 1) % 8, 8 + k) for k in range(8)] + [(8 + k, 8 + (k + 1) % 8, 16 + (k + 1) % 8, 16 + k) for k in range(8)], st, False)
    mesh('in', P + lo, [(k, (k + 1) % 8, 8 + (k + 1) % 8, 8 + k) for k in range(8)] + [tuple(range(8, 16))], turq, False)
    mesh('wat', ring(po, .08), [tuple(range(8))], mat('water', '#d6fbf6', .01, trans=1, ior=1.33, bump=.16, bscale=2.2), False)
    lathe('jet', [(0, .3), (.03, .28), (.05, .1), (.16, .06), (.2, .0)], turq, 40).location = (0, 0, .05)
    # daybed in the far alcove, floor cushions round the pool
    bed(0, R8 + .55, .3, mat('th', '#8a1230', .95, sheen=.6, bump=.2, bscale=40), wood, 1.9, 1.5)
    for a, c in ((.35, '#0f5f6c'), (.05, '#d99a1f'), (2.8, '#8a1230'), (3.12, '#14307a')): cushion(.72, .72, .2, (2.65 * math.cos(a), 2.65 * math.sin(a), .1), mat('cc' + c, c, .95, sheen=.6), (0, 0, a))
    for a in (.7, 1.25, 1.9, 2.45): C.lantern((1.95 * math.cos(a), 1.95 * math.sin(a), .02), True, 7)
    for sz, lc in (((8, .2, 8), (0, -5.6, 3)), ((.2, 2.4, 8), (-1.75, -4.7, 3)), ((.2, 2.4, 8), (1.75, -4.7, 3)), ((4, 2.4, .2), (0, -4.7, 3.65))): box('close', sz, lc, pl)
    world('#bcd8ff', 2.6); area((0, -3.4, 3.0), (0, 1, .6), 1.6, 38, '#ffe2c0')
    s = sun(66, 250, 15, '#fff2dc', .5)
    # light shaft
    b = box('vol', (9, 9, 6.2), (0, 0, 3.1)); vm = bpy.data.materials.new('v'); vm.use_nodes = True; vn = vm.node_tree; vs = vn.nodes.new('ShaderNodeVolumeScatter'); vs.inputs['Density'].default_value = .018; vs.inputs['Anisotropy'].default_value = .35
    vn.nodes.remove(vn.nodes['Principled BSDF']); vn.links.new(vs.outputs[0], vn.nodes['Material Output'].inputs['Volume']); b.data.materials.append(vm)
    camera((0, -4.7, 1.8), (0, 3.6, 2.05), 21); render('room-pool')


def roof():
    reset(1800, 1200, 110, view='AgX'); bpy.context.scene.view_settings.look = 'AgX - Medium High Contrast'; bpy.context.scene.view_settings.exposure = .6
    pl = mat('kah', '#d6b189', .95, color2='#c1956a', nscale=1, bump=.4, bscale=14); wood = mat('wood', '#4a2c18', .5, color2='#70452a', nscale=5, coat=.2); dark = mat('d', '#20140d', 1)
    box('floor', (40, 40, .2), (0, 10, -.1), pl)
    box('par', (30, .35, .75), (0, 8.2, .37), pl, .05)
    for i in range(11): box('m', (.55, .37, .3), (-5.5 + i * 1.1, 8.2, .86), pl, .05)
    for sx in (-1, 1): box('ps', (.35, 14, .75), (sx * 5.2, 3, .37), pl, .05)
    def bad(x, y, z, w, h):
        box('b', (w, w, h), (x, y, z + h / 2), pl, .04); box('dk', (w * .96, w * .96, h * .5), (x, y, z + h * .7), dark)
        for s in range(4):
            c, q = math.cos(s * math.pi / 2), math.sin(s * math.pi / 2)
            for k in range(5): t = -w / 2 + w * .06 + k * w * .88 / 4; box('f', (w * .09, w * .1, h * .52), (x + t * c + w / 2 * q, y + t * q - w / 2 * c, z + h * .7), pl, .01, (0, 0, s * math.pi / 2))
        box('t', (w * 1.1, w * 1.1, h * .07), (x, y, z + h), pl, .03)
    def dome(x, y, z, r, m=None): lathe('dm', [(0, 1.42 * r), (.12 * r, 1.33 * r), (.42 * r, 1.12 * r), (.78 * r, .8 * r), (.97 * r, .42 * r), (r, 0), (r, -4)], m or pl, 72).location = (x, y, z)
    bad(-6.2, 15, -1, 2.6, 7.4); bad(8.6, 24, -2, 2.6, 7.2); bad(-14.5, 30, -2, 2.7, 6.4); bad(2.6, 38, -2, 2.4, 6.6); bad(20, 42, -2, 3, 7)
    dome(3.6, 17, .1, 2.2); dome(-1.6, 23, .1, 1.7); dome(12.8, 32, 1.6, 4.2, C.tilemat('dt', '#0f7f88', '#15a3a0', 3)); dome(-9.4, 26, .1, 2.0)
    for i in range(46):
        x, y = R.uniform(-32, 32), R.uniform(16, 58); box('h', (R.uniform(3, 6), R.uniform(3, 6), R.uniform(1, 3.4)), (x, y, -.6), pl, .05)
        if i % 2: b = box('wl', (.5, .04, .7), (x, y - 3.1, .1), mat('wl', '#ffb760', 1, emit=5))
    bed(0, 5.4, .0, mat('th', '#1d3a8a', .95, sheen=.6, bump=.2, bscale=40), wood, 2.1, 2.2)
    for x in (-1.3, 1.3):
        for y in (4.2, 6.6): box('post', (.07, .07, 2.5), (x, y, 1.25), wood, .01)
        box('t', (.06, 2.45, .06), (x, 5.4, 2.5), wood)
    for y in (4.2, 6.6): box('t', (2.66, .06, .06), (0, y, 2.5), wood)
    nt = mat('net', '#ffffff', .9); nt.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .13
    for sx in (-1, 1):
        v, f = [], []
        for i in range(61):
            for j in range(21): t, u = i / 60, j / 20; v.append((sx * (1.3 + .05 * math.sin(t * 60) * (.3 + u) - .0), 4.2 + 2.4 * t * (.42 + .58 * (1 - u) ** .6) + (1.4 * u ** .5 * 0), 2.5 - 2.4 * u))
        for i in range(60):
            for j in range(20): a = i * 21 + j; f.append((a, a + 21, a + 22, a + 1))
        mesh('net', v, f, nt)
    rug = C.imgmat('rug', C.carpet_img()); box('rug', (3.6, 2.3, .02), (0, 3.0, .012), rug)
    for x, y in ((-1.75, 3.9), (1.75, 3.9), (-2.4, 2.4), (2.4, 2.4), (-4.6, 7.7), (4.6, 7.7), (0, 7.75)): C.lantern((x, y, .02), True, 16)
    cushion(.75, .75, .22, (-1.1, 2.9, .14), mat('c1', '#8a1230', .95, sheen=.6), (0, 0, .3)); cushion(.75, .75, .22, (1.15, 2.95, .14), mat('c2', '#d99a1f', .95, sheen=.6), (0, 0, -.3))
    lathe('tray', [(0, 0), (.26, 0), (.28, .03), (.25, .012), (0, .012)], mat('cu', '#b86b3a', .22, metal=1), 48).location = (0, 2.85, .025)
    for a in (0, 2.3, 4.1): lathe('c', [(0, 0), (.03, 0), (.036, .05), (.032, .09), (.038, .11)], mat('tea', '#b2410e', .05, trans=.8), 24).location = (.12 * math.cos(a), 2.85 + .12 * math.sin(a), .04)
    w = bpy.context.scene.world.node_tree; bg = w.nodes['Background']; N = w.nodes.new
    tc, sp, sk, vo, rp, add, nz, mr = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeValToRGB'), N('ShaderNodeTexVoronoi'), N('ShaderNodeValToRGB'), N('ShaderNodeVectorMath'), N('ShaderNodeTexNoise'), N('ShaderNodeValToRGB')
    e = sk.color_ramp.elements; e[0].color = (*lin('#f08f7a'), 1); e[1].color = (*lin('#0a1245'), 1); e[1].position = .62
    for p_, c in ((.05, '#c96f9a'), (.15, '#6a57b0'), (.33, '#25348a')): q = e.new(p_); q.color = (*lin(c), 1)
    vo.inputs['Scale'].default_value = 130; r = rp.color_ramp.elements; r[0].position = .015; r[0].color = (8, 8.6, 11, 1); r[1].position = .06; r[1].color = (0, 0, 0, 1)
    w.links.new(tc.outputs['Generated'], sp.inputs[0]); w.links.new(sp.outputs[2], sk.inputs[0]); w.links.new(tc.outputs['Generated'], vo.inputs[0]); w.links.new(vo.outputs[0], rp.inputs[0]); w.links.new(sk.outputs[0], add.inputs[0]); w.links.new(rp.outputs[0], add.inputs[1]); w.links.new(add.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = .8; sun(35, 215, .4, '#a9bcff', 1)
    camera((0, -1.9, 1.75), (0, 9, 2.35), 25); render('room-roof')


for fn in (orsi_room, hozkhaneh, roof):
    if wanted(fn.__name__): fn()
