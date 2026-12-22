"""Sayesar: one courtyard in Yazd, the same camera, six hours of the day."""
from kit import *
import numpy as np

R = random.Random(3)
W, D, H = 6.6, 21, 5.6      # half width, depth, wall height


def brick_floor():
    m = mat('floor', '#c9a883', .75)
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc, mp, br = nt.nodes.new('ShaderNodeTexCoord'), nt.nodes.new('ShaderNodeMapping'), nt.nodes.new('ShaderNodeTexBrick')
    mp.inputs['Scale'].default_value = (1.6, 1.6, 1.6); mp.inputs['Rotation'].default_value = (0, 0, math.pi / 4)
    br.inputs['Color1'].default_value = (*lin('#cfae89'), 1); br.inputs['Color2'].default_value = (*lin('#b8936c'), 1)
    br.inputs['Mortar'].default_value = (*lin('#8d7356'), 1); br.inputs['Mortar Size'].default_value = .012
    br.inputs['Brick Width'].default_value = .5; br.inputs['Row Height'].default_value = .5; br.offset = 0
    nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], br.inputs[0]); nt.links.new(br.outputs[0], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = .02; bp.invert = True
    nt.links.new(br.outputs[1], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    return m


def tilemat(name, a, b, s=5):
    m = mat(name, a, .18, coat=.6)
    nt = m.node_tree; p = nt.nodes['Principled BSDF']
    tc, br = nt.nodes.new('ShaderNodeTexCoord'), nt.nodes.new('ShaderNodeTexBrick')
    br.offset = 0; br.inputs['Scale'].default_value = s; br.inputs['Brick Width'].default_value = 1; br.inputs['Row Height'].default_value = 1
    br.inputs['Color1'].default_value = (*lin(a), 1); br.inputs['Color2'].default_value = (*lin(b), 1)
    br.inputs['Mortar'].default_value = (*lin('#d8e6e2'), 1); br.inputs['Mortar Size'].default_value = .02
    nt.links.new(tc.outputs['Object'], br.inputs[0]); nt.links.new(br.outputs[0], p.inputs['Base Color'])
    return m


def glass(c, lit):
    return mat('gl' + c, c, .15, trans=.0 if lit else .3, coat=.8, emit=lit)


def orsi(cx, y, w, base, spring, rise, wood, lit, rot=None):
    """Sash window filled with coloured panes, clipped to the arch."""
    cols = ['#c81e3a', '#1550b8', '#f2a516', '#128a5a', '#f6ead0', '#e0f0f4']
    gm = [glass(c, lit) for c in cols]
    A = arch(cx, w, base, spring, rise)
    top = {}
    nx, s = max(4, round(w / .23)), None
    s = w / nx
    P = [bpy.data.objects.new('win', None)]; link(P[0])

    def zmax(x):
        best = spring
        for (x0, z0), (x1, z1) in zip(A, A[1:]):
            if min(x0, x1) <= x <= max(x0, x1) and x0 != x1: best = max(best, z0 + (z1 - z0) * (x - x0) / (x1 - x0))
        return best
    nz = int((spring + rise - base) / s) + 1
    for i in range(nx):
        x0 = cx - w / 2 + i * s
        for j in range(nz):
            z0 = base + j * s
            if z0 + s * .5 > zmax(x0 + s / 2): continue
            c = (i + j) % 2 * 2 + (min(i, nx - 1 - i) + j) % 2 + (0 if j % 4 else 2)
            h = .5
            v = [(x0 + .012, y, z0 + .012), (x0 + s - .012, y, z0 + .012), (x0 + s - .012, y, z0 + s - .012), (x0 + .012, y, z0 + s - .012)]
            v = [(a, b, min(cc, zmax(a))) for a, b, cc in v]
            o = mesh('pane', v, [(0, 1, 2, 3)], gm[c % 6]); o.parent = P[0]
    for i in range(nx + 1):
        x = cx - w / 2 + i * s; h = zmax(min(max(x, cx - w / 2 + .01), cx + w / 2 - .01)) - base
        o = box('mv', (.045 if i % 4 else .09, .06, h), (x, y - .03, base + h / 2), wood); o.parent = P[0]
    for j in range(nz + 1):
        z = base + j * s
        xs = [cx - w / 2 + k * w / 60 for k in range(61) if zmax(cx - w / 2 + k * w / 60 + (.001 if k == 0 else -.001 if k == 60 else 0)) >= z]
        if len(xs) > 1:
            o = box('mh', (xs[-1] - xs[0], .06, .045 if j % 4 else .09), ((xs[0] + xs[-1]) / 2, y - .03, z), wood); o.parent = P[0]
    if rot: P[0].matrix_world = rot
    return P[0]


def tree(h=3.6, r=1.35, n=5200, fruit='#f08a12'):
    bark = mat('bark', '#5b4632', .9, bump=.6, color2='#86705a', nscale=12)
    tubes = [tube('tr', [(0, 0, 0), (.05, .02, h * .22), (-.04, .03, h * .42), (.02, 0, h * .62)], .085, bark, taper=lambda t: 1.2 - .5 * t)]
    for i in range(9):
        a = i * .7; tubes.append(tube('br', [(0, 0, h * .4), (.4 * math.cos(a), .4 * math.sin(a), h * .56), (r * .7 * math.cos(a), r * .7 * math.sin(a), h * (.62 + .05 * (i % 4)))], .03, bark))
    rng = np.random.default_rng(5); V, F = [], []
    centers = [(r * .62 * math.cos(i * 2.4) * (.4 + .6 * (i % 3) / 2), r * .62 * math.sin(i * 2.4) * (.4 + .6 * (i % 3) / 2), h * (.62 + .3 * (i / 15))) for i in range(16)]
    for k in range(n):
        c = centers[k % 16]; d = rng.normal(size=3); d /= np.linalg.norm(d); q = r * .5 * rng.uniform(.55, 1.05)
        p = np.array(c) + d * q * np.array([1, 1, .82]); u = rng.normal(size=3); u /= np.linalg.norm(u); w = np.cross(u, d + rng.normal(size=3) * .5); w /= np.linalg.norm(w) + 1e-6
        L, B = .095 * rng.uniform(.7, 1.2), .036; i0 = len(V)
        V += [tuple(p - u * L), tuple(p + w * B), tuple(p + u * L), tuple(p - w * B)]; F.append((i0, i0 + 1, i0 + 2, i0 + 3))
    lf = mesh('leaves', V, F, mat('lf', '#2c5a1e', .38, sss=.0, color2='#5f8c32', nscale=1.6, coat=.3), smooth=False)
    parts = tubes + [lf]
    fr = ball('orange', mat('or', fruit, .4, sss=.2, bump=.15, bscale=60), .068, 3)
    for i in range(46):
        c = centers[i % 16]; d = rng.normal(size=3); d /= np.linalg.norm(d); parts.append(dup(fr, tuple(np.array(c) + d * r * .5)))
    hide(fr)
    return parts


def place(parts, loc, rz, s):
    M = Matrix.Translation(loc) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Scale(s, 4)
    for o in parts:
        n = o.copy(); bpy.context.scene.collection.objects.link(n); n.matrix_world = M @ o.matrix_world


def carpet_img():
    from PIL import Image, ImageDraw
    p = '/tmp/claude-0/s/550891839476/scratchpad/gelim.png' if os.path.isdir('/tmp/claude-0/s/550891839476/scratchpad') else os.path.join(OUT, 'gelim.png')
    im = Image.new('RGB', (600, 900), '#8a1230'); d = ImageDraw.Draw(im)
    pal = ['#14307a', '#e9dcc0', '#c4342f', '#e2a02a', '#15645e', '#2b0f22']
    for r in range(15):
        y = r * 60; d.rectangle([0, y, 600, y + 60], fill=pal[(r * 2) % 6])
        for c in range(-1, 11):
            x = c * 60; k = pal[(r * 2 + 3) % 6]
            d.polygon([(x + 30, y + 6), (x + 54, y + 30), (x + 30, y + 54), (x + 6, y + 30)], fill=k)
            d.polygon([(x + 30, y + 18), (x + 42, y + 30), (x + 30, y + 42), (x + 18, y + 30)], fill=pal[(r + c) % 6])
        d.rectangle([0, y, 600, y + 4], fill='#e9dcc0')
    d.rectangle([0, 0, 599, 899], outline='#2b0f22', width=22); im.save(p); return p


def imgmat(name, path, rough=.9, sheen=.4):
    m = mat(name, '#ffffff', rough, sheen=sheen); nt = m.node_tree
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path); tc = nt.nodes.new('ShaderNodeTexCoord')
    nt.links.new(tc.outputs['Generated'], t.inputs[0]); nt.links.new(t.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color']); return m


def lantern(loc, on, power=26):
    br = mat('brass', '#7a5a2a', .35, metal=1)
    g = mat('lg', '#ffb45a', .3, emit=14 if on else .0)
    lathe('l', [(0, .34), (.02, .33), (.03, .28), (.12, .22), (.125, .2)], br, 24).location = loc
    lathe('l2', [(.0, -.02), (.12, -.02), (.125, .01), (.1, .02)], br, 24).location = loc
    for i in range(6):
        a = i * math.pi / 3; box('lb', (.012, .012, .2), (loc[0] + .11 * math.cos(a), loc[1] + .11 * math.sin(a), loc[2] + .11), br)
    c = lathe('gl', [(0, .02), (.05, .03), (.06, .1), (.04, .17), (0, .18)], g, 24); c.location = loc; c.visible_shadow = False
    if on: point((loc[0], loc[1], loc[2] + .1), power, '#ff9c45', .06)


def build(hour):
    lit = hour in ('dusk', 'night')
    reset(2000, 1250, 90, view='AgX')
    bpy.context.scene.view_settings.look = 'AgX - Medium High Contrast'
    pl = mat('plaster', '#dcb990', .92, color2='#c99f72', nscale=1.1, bump=.35, bscale=16, coords='Object')
    pl2 = mat('gach', '#efe0c8', .9, bump=.2, bscale=12)
    wood = mat('wood', '#4a2c18', .5, color2='#70452a', nscale=5, coat=.2)
    turq, cob = tilemat('turq', '#11888c', '#1fa5a2', 6), tilemat('cob', '#17439a', '#1f58b8', 8)
    fl = brick_floor()
    g = mesh('ground', [(-40, -12, 0), (40, -12, 0), (40, 60, 0), (-40, 60, 0)], [(0, 1, 2, 3)], fl)
    # cut the pool: build the floor from four slabs instead of one
    bpy.data.objects.remove(g)
    px, y0, y1 = 1.75, 1.6, 15.4
    for a, b, c, d in ((-40, -12, 40, y0), (-40, y1, 40, 60), (-40, y0, -px, y1), (px, y0, 40, y1)):
        mesh('fl', [(a, b, 0), (c, b, 0), (c, d, 0), (a, d, 0)], [(0, 1, 2, 3)], fl)
    st = mat('stone', '#cfd3cc', .35, bump=.1, color2='#b9beb6', nscale=3)
    for sx in (-1, 1): box('e', (.34, y1 - y0 + .68, .2), (sx * (px + .17), (y0 + y1) / 2, .07), st, .02)
    for yy in (y0 - .17, y1 + .17): box('e', (2 * px, .34, .2), (0, yy, .07), st, .02)
    pool = tilemat('pool', '#0e7f8c', '#14a0a4', 5)
    mesh('pf', [(-px, y0, -.9), (px, y0, -.9), (px, y1, -.9), (-px, y1, -.9)], [(0, 1, 2, 3)], pool)
    for sx in (-1, 1): mesh('ps', [(sx * px, y0, -.9), (sx * px, y1, -.9), (sx * px, y1, .1), (sx * px, y0, .1)], [(0, 1, 2, 3)], pool)
    mesh('pe', [(-px, y1, -.9), (px, y1, -.9), (px, y1, .1), (-px, y1, .1)], [(0, 1, 2, 3)], pool)
    wm = mat('water', '#d6fbf6', .015, trans=1, ior=1.33, bump=.1, bscale=1.6)
    mesh('water', [(-px, y0, .05), (px, y0, .05), (px, y1, .05), (-px, y1, .05)], [(0, 1, 2, 3)], wm)

    # ---- back facade: central iwan, two-storey side bays, badgir above
    Y = D
    A0 = arch(0, 4.3, .5, 4.2, 2.1)
    plate2d('pishtaq', [(-3.1, 0), (3.1, 0), (3.1, 7.5), (-3.1, 7.5)], [A0], .5, pl).location = (0, Y - .1, 0)
    plate2d('band', arch(0, 4.75, .5, 4.2, 2.35), [arch(0, 4.3, .49, 4.2, 2.1)], .08, turq).location = (0, Y - .38, 0)
    plate2d('band2', [(-2.95, .5), (2.95, .5), (2.95, 7.3), (-2.95, 7.3)], [[(-2.78, .49), (2.78, .49), (2.78, 7.12), (-2.78, 7.12)]], .07, cob).location = (0, Y - .37, 0)
    # iwan interior
    for sx in (-1, 1): box('iw', (.2, 3, 7), (sx * 2.25, Y + 1.5, 3.5), pl2)
    box('ic', (4.6, 3, .2), (0, Y + 1.5, 6.5), pl2)
    plate2d('ib', [(-2.3, 0), (2.3, 0), (2.3, 6.5), (-2.3, 6.5)], [arch(0, 2.3, .9, 3.2, 1.15), arch(-1.72, .74, .9, 2.4, .4), arch(1.72, .74, .9, 2.4, .4)], .2, pl2).location = (0, Y + 2.7, 0)
    plate2d('ibt', arch(0, 2.6, .9, 3.2, 1.3), [arch(0, 2.3, .89, 3.2, 1.15)], .06, turq).location = (0, Y + 2.57, 0)
    gl = 3.2 if hour == 'night' else 1.7 if hour == 'dusk' else .0
    orsi(0, Y + 2.7, 2.3, .9, 3.2, 1.15, wood, gl)
    for sx in (-1, 1): orsi(sx * 1.72, Y + 2.7, .74, .9, 2.4, .4, wood, gl)
    box('iwf', (4.3, 3.2, .5), (0, Y + 1.3, .25), st, .02)
    for k in range(3): box('step', (3.0 + k * .5, .35, .5 - .16 * (k)), (0, Y - .55 - .33 * k, (.5 - .16 * k) / 2), st, .015)
    for sx in (-1, 1):
        cx = sx * 4.95; holes = [arch(cx, 2.3, .5, 1.9, .85), arch(cx, 2.3, 3.5, 4.45, .75)]
        plate2d('side', [(cx - 1.85, 0), (cx + 1.85, 0), (cx + 1.85, 6.1), (cx - 1.85, 6.1)], holes, .4, pl).location = (0, Y, 0)
        for h in ((2.5, .5, 1.9, .95), (2.5, 3.5, 4.45, .85)):
            plate2d('sb', arch(cx, *h), [arch(cx, 2.3, h[1] - .01, h[2], h[3] - .1)], .06, turq).location = (0, Y - .22, 0)
        box('bk', (3.7, .2, 6.1), (cx, Y + 1.7, 3.05), pl2); box('fl2', (3.7, 1.8, .3), (cx, Y + .9, 3.2), pl2)
        orsi(cx, Y + 1.55, 1.5, .5, 1.9, .7, wood, gl); orsi(cx, Y + 1.55, 1.5, 3.5, 4.4, .6, wood, gl)
        for k in range(12): box('rail', (.03, .03, .7), (cx - 1.1 + k * .2, Y - .05, 3.8), wood)
        box('rt', (2.3, .06, .06), (cx, Y - .05, 4.15), wood)
    for x, w, z in ((0, 6.5, 7.6), (-4.98, 3.8, 6.2), (4.98, 3.8, 6.2)): box('cop', (w, .8, .2), (x, Y, z), pl, .03)
    # badgir (windcatcher)
    bz, bh, bw = 7.4, 6.6, 2.9
    box('bg0', (bw, bw, 2.3), (0, Y + 2.6, bz + 1.15), pl, .03)
    dark = mat('dark', '#2b1c12', 1)
    box('bgd', (bw - .7, bw - .7, bh - 2.6), (0, Y + 2.6, bz + 2.3 + (bh - 2.6) / 2), dark)
    for side in range(4):
        for k in range(6):
            t = -bw / 2 + .12 + k * (bw - .24) / 5; c, s = math.cos(side * math.pi / 2), math.sin(side * math.pi / 2)
            x, y = t, -bw / 2 + .16
            box('fin', (.17, .34, bh - 2.7), (x * c - y * s, Y + 2.6 + x * s + y * c, bz + 2.3 + (bh - 2.7) / 2), pl, .02, (0, 0, side * math.pi / 2))
    box('bg1', (bw + .16, bw + .16, .2), (0, Y + 2.6, bz + 2.3), pl, .03); box('bg2', (bw + .22, bw + .22, .55), (0, Y + 2.6, bz + bh - .15), pl, .04)
    box('bg3', (bw + .4, bw + .4, .14), (0, Y + 2.6, bz + bh + .16), pl, .03)
    for a in (-.9, 0, .9): tube('pole', [(a, Y - .1, bz + 3.6), (a, Y + .5, bz + 3.6)], .035, wood)
    # skyline: a dome and a distant tower
    dome = lathe('dome', [(0, 3.05), (.25, 2.85), (.9, 2.45), (1.7, 1.75), (2.15, .9), (2.2, 0), (2.2, -4)], pl, 64); dome.location = (-8.2, Y + 9, 7.6)
    box('far', (1.9, 1.9, 8), (9.3, Y + 12, 7), pl, .03); box('far2', (2.15, 2.15, .3), (9.3, Y + 12, 11), pl, .03)
    for k in range(4): box('ff', (.24, .1, 2.6), (8.62 + k * .45, Y + 11.02, 9.4), dark)

    # ---- side arcades
    n = 5; bay = (D - 1.5) / n
    for sx in (-1, 1):
        holes = [arch(1.5 + bay * (i + .5), bay * .7, .45, 2.5, 1.25) for i in range(-1, n)]
        o = plate2d('arc', [(-9, 0), (D + .2, 0), (D + .2, H), (-9, H)], holes, .5, pl)
        o.matrix_world = Matrix.Translation((sx * W, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
        for i in range(-1, n):
            c = 1.5 + bay * (i + .5); b = plate2d('ab', arch(c, bay * .7 + .24, .45, 2.5, 1.37), [arch(c, bay * .7, .44, 2.5, 1.25)], .06, turq)
            b.matrix_world = Matrix.Translation((sx * (W - .27), 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
            if i % 2 == 0 or lit: lantern((sx * (W - .05), c, 3.1 if i % 2 else 3.1), lit, 34 if hour == 'night' else 24)
        box('back', (.2, 32, H), (sx * (W + 2.2), D / 2 - 4, H / 2), pl2); box('roof', (2.6, 32, .3), (sx * (W + 1), D / 2 - 4, H - .15), pl)
        box('cop', (.8, 32, .2), (sx * W, D / 2 - 5.6, H + .08), pl, .03); box('plinth', (2.4, 32, .45), (sx * (W + 1.1), D / 2 - 4, .22), st)
    # planting beds and trees
    soil = mat('soil', '#3d2a1c', 1, bump=1, bscale=9)
    T = tree()
    low = [o for o in T if o.name.startswith('leaves')]
    for sx in (-1, 1):
        box('bed', (1.5, 10.4, .22), (sx * 3.75, 8.7, .04), soil); 
        for yy in (3.45, 13.95): box('be', (1.8, .16, .26), (sx * 3.75, yy, .1), st, .02)
        for xx in (2.93, 4.57): box('be', (.16, 10.6, .26), (sx * xx, 8.7, .1), st, .02)
        for i, y in enumerate((4.9, 8.6, 12.4)): place(T, (sx * 3.75, y, .1), i * 1.7 + sx, .84 + .08 * (i % 2))
        for i in range(9): place(low, (sx * (3.75 + R.uniform(-.4, .4)), 4 + i * 1.15, -1.02 + R.uniform(-.1, .1)), i * 2.1, .42)
    for o in T: hide(o)
    # takht with rug and bolsters
    rug = imgmat('rug', carpet_img())
    box('takht', (2.0, 2.7, .1), (4.6, .3, .48), wood, .02)
    for x, y in ((3.7, -.95), (5.5, -.95), (3.7, 1.55), (5.5, 1.55)): box('leg', (.12, .12, .45), (x, y, .22), wood, .02)
    for k in range(9): box('sp', (.04, .04, .32), (5.52, -.95 + k * .31, .69), wood)
    box('sr', (.06, 2.7, .06), (5.52, .3, .86), wood)
    box('rug', (1.9, 2.55, .025), (4.6, .3, .545), rug)
    for y, c in ((-.45, '#14307a'), (.35, '#8a1230'), (1.1, '#15645e')):
        o = ball('bol', mat('b' + c, c, .9, sheen=.6), 1, 4, .03, 3, (.16, .36, .2)); o.location = (5.3, y, .74)
    # tea tray
    lathe('tray', [(0, 0), (.24, 0), (.26, .025), (.25, .03), (.235, .01), (0, .01)], mat('cu', '#b86b3a', .25, metal=1), 48).location = (4.45, .1, .565)
    for a in (0, 2.1, 4.2):
        lathe('cup', [(0, 0), (.028, 0), (.034, .05), (.03, .085), (.036, .1)], mat('tea', '#b2410e', .05, trans=.8), 24).location = (4.45 + .1 * math.cos(a), .1 + .1 * math.sin(a), .58)
    if lit: lantern((4.2, 1.0, .565), True, 14)
    for sx in (-1, 1):
        for i in range(4): lantern((sx * 1.93, 3.0 + i * 3.6, .17), lit, 9) if lit else None
        pot = lathe('pot', [(0, 0), (.24, 0), (.36, .3), (.38, .5), (.33, .56), (.36, .62), (.3, .62), (.28, .5), (0, .5)], turq, 40); pot.location = (sx * 2.75, Y - 1.2, 0)
        place(low, (sx * 2.75, Y - 1.2, -.75), 1, .5)
    if lit:
        for x, y, z, p in ((0, Y + 1.4, 4.4, 160), (-4.95, Y + .9, 2.5, 40), (4.95, Y + .9, 2.5, 40), (-4.95, Y + .9, 5.4, 40), (4.95, Y + .9, 5.4, 40)): point((x, y, z), p, '#ff9a48', .15)

    # ---- light
    w = bpy.context.scene.world.node_tree; bg = w.nodes['Background']; vs = bpy.context.scene.view_settings
    if hour in ('dawn', 'noon', 'late', 'dusk'):
        sk = w.nodes.new('ShaderNodeTexSky'); sk.sky_type = 'MULTIPLE_SCATTERING'
        e, a, i, ex = {'dawn': (5.5, 58, .55, .7), 'noon': (63, 118, .1, -.15), 'late': (24, -64, .17, .15), 'dusk': (-2.2, -30, 1, 3.3)}[hour]
        sk.sun_elevation = math.radians(e); sk.sun_rotation = math.radians(a); sk.sun_disc = e > 0; sk.sun_size = math.radians(1.1)
        sk.air_density, sk.aerosol_density = (1.1, 1.6) if hour != 'dawn' else (1.3, 2.4)
        w.links.new(sk.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = i; vs.exposure = ex
        if hour == 'dusk':
            tc, sp, rp = w.nodes.new('ShaderNodeTexCoord'), w.nodes.new('ShaderNodeSeparateXYZ'), w.nodes.new('ShaderNodeValToRGB')
            for pos, col in ((.0, '#ffb38a'), (.14, '#f09aa0'), (.34, '#a67fc0'), (.62, '#4a55a8')):
                el = rp.color_ramp.elements.new(pos); el.color = (*lin(col), 1)
            rp.color_ramp.elements.remove(rp.color_ramp.elements[0]); rp.color_ramp.elements[-1].color = (*lin('#232a68'), 1)
            w.links.new(tc.outputs['Generated'], sp.inputs[0]); w.links.new(sp.outputs[2], rp.inputs[0]); w.links.new(rp.outputs[0], bg.inputs[0])
            bg.inputs[1].default_value = 1.25; vs.exposure = .45
    else:
        tc, vo, rp, mx = w.nodes.new('ShaderNodeTexCoord'), w.nodes.new('ShaderNodeTexVoronoi'), w.nodes.new('ShaderNodeValToRGB'), w.nodes.new('ShaderNodeMix')
        vo.inputs['Scale'].default_value = 150; w.links.new(tc.outputs['Generated'], vo.inputs[0])
        rp.color_ramp.elements[0].position = .02; rp.color_ramp.elements[0].color = (9, 9.6, 12, 1); rp.color_ramp.elements[1].position = .06; rp.color_ramp.elements[1].color = (0, 0, 0, 1)
        w.links.new(vo.outputs[0], rp.inputs[0])
        sp, sky = w.nodes.new('ShaderNodeSeparateXYZ'), w.nodes.new('ShaderNodeValToRGB')
        sky.color_ramp.elements[0].color = (*lin('#2f3f8f'), 1); sky.color_ramp.elements[1].color = (*lin('#0b1140'), 1); sky.color_ramp.elements[1].position = .7
        w.links.new(tc.outputs['Generated'], sp.inputs[0]); w.links.new(sp.outputs[2], sky.inputs[0])
        add = w.nodes.new('ShaderNodeVectorMath'); add.operation = 'ADD'
        w.links.new(sky.outputs[0], add.inputs[0]); w.links.new(rp.outputs[0], add.inputs[1]); w.links.new(add.outputs[0], bg.inputs[0])
        bg.inputs[1].default_value = .6; sun(48, 232, .5, '#9db4ff', 1); vs.exposure = .7
    camera((0, -7.2, 2.35), (0, 14, 4.15), 26, shift=(0, .075))


for h in ("dawn", "noon", "late", "dusk", "night") if __name__ == "__main__" else ():
    if wanted(h):
        R.seed(3); build(h); render('court-' + h)

if __name__ == "__main__" and wanted("mask"):
    # alpha of everything that is not sky, so the hotel's name can stand behind the windcatcher
    R.seed(3); build("noon"); sc = bpy.context.scene
    sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"; sc.cycles.samples = 24; render("court-mask")
