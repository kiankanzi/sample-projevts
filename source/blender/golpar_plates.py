"""Golpar: eight regional dishes, seen from above, on transparent backgrounds."""
from kit import *

R = random.Random(7)
Z = .16  # food surface height


def start(glaze, rim=None, rough=.18, deep=False, inner=None):
    reset(1100, 1100, 100, transparent=True, exposure=.1)
    world('#ffffff', .45)
    area((-3.2, 3.4, 4.2), (0, 0, 0), 2.2, 330, '#fff3df')
    area((4, -2.5, 3.5), (0, 0, 0), 3, 60, '#dfe9ff')
    area((-1, -4, 2), (0, 0, 0), .8, 45, '#ffffff')
    camera((0, 0, 10), (0, 0, 0), ortho=3.12)
    g = mat('glaze', glaze, rough, coat=.6, color2=rim, nscale=2.4, bump=.12, bscale=5, lo=.3, hi=.75)
    if deep:
        p = [(0, 0), (.7, 0), (.95, .06), (1.05, .22), (1.1, .34), (1.42, .40), (1.5, .43), (1.52, .40), (1.45, .35),
             (1.15, .28), (1.0, .02), (.8, -.06), (0, -.06)]
    else:
        p = [(0, .0), (.9, .0), (1.03, .05), (1.12, .15), (1.2, .19), (1.46, .235), (1.52, .25), (1.53, .22),
             (1.45, .18), (1.2, .11), (1.05, -.02), (.8, -.06), (0, -.06)]
    lathe('plate', p, g, wobble=.012)
    if inner:
        # hand-painted ring just inside the rim
        lathe('ring', [(1.355, .222), (1.36, .2235 + .006), (1.385, .228 + .006), (1.39, .224)],
              mat('ring', inner, .25, coat=.5), wobble=.012)


def liquid(m, r=1.02, z=Z, wave=.012, sc=3.2, seed=0):
    v, f, n, k = [(0, 0, z)], [], 120, 46
    for i in range(1, k + 1):
        for j in range(n):
            a = 2 * math.pi * j / n
            q = r * i / k
            x, y = q * math.cos(a), q * math.sin(a)
            v.append((x, y, z + wave * noise.fractal(Vector((x * sc + seed, y * sc, 0)), 1, 2, 4)))
    for j in range(n):
        f.append((0, 1 + j, 1 + (j + 1) % n))
    for i in range(k - 1):
        for j in range(n):
            a, b = 1 + i * n + j, 1 + i * n + (j + 1) % n
            f.append((a, a + n, b + n, b))
    return mesh('liquid', v, f, m)


def inring(r0, r1):
    a = R.uniform(0, 2 * math.pi)
    q = math.sqrt(R.uniform(r0 * r0, r1 * r1))
    return q * math.cos(a), q * math.sin(a)


def rr():
    return (R.uniform(0, 6.3), R.uniform(0, 6.3), R.uniform(0, 6.3))


def aril():
    return ball('aril', mat('aril', '#a30a24', .12, sss=.5, sss_r=(1, .12, .1), sss_s=.05, coat=1, color2='#d8203a',
                            nscale=9), .052, 3, .012, 1.3, (1, .82, .8))


def barberry():
    return ball('zereshk', mat('zer', '#8f0a1c', .16, sss=.3, sss_r=(1, .1, .05), sss_s=.03, coat=1), .034, 3, .008, 2,
                (1.25, .9, .8))


def sliver(col='#6f8f22', col2='#a3b845', l=.085):
    return ball('sliver', mat('pist', col, .5, sss=.15, color2=col2, nscale=30), l, 3, .006, 2, (1, .2, .17))


def leaf(col='#1f5a22', col2='#3f8a34', l=.16, w=.5, curl=.25):
    v, f, n, k = [], [], 14, 7
    for i in range(n + 1):
        t = i / n
        ww = l * w * math.sin(math.pi * t ** .8) * (1 + .1 * math.sin(t * 26))
        for j in range(k):
            s = j / (k - 1) * 2 - 1
            v.append((l * 2 * (t - .5), ww * s, l * curl * (abs(s) * .55 - (2 * t - 1) ** 2 * .5) + .01 * math.sin(t * 20)))
    for i in range(n):
        for j in range(k - 1):
            a = i * k + j
            f.append((a, a + 1, a + k + 1, a + k))
    return mesh('leaf', v, f, mat('leaf', col, .42, sss=.12, sss_r=(.3, 1, .1), color2=col2, nscale=12, bump=.4, bscale=24))


def crumbs(m, n, r0, r1, z, s=.02, sub=2):
    c = ball('crumb', m, 1, sub, .35, 1.4)
    for _ in range(n):
        x, y = inring(r0, r1)
        dup(c, (x, y, z + R.uniform(0, s)), rr(), s * R.uniform(.45, 1.3))
    hide(c)


def heap(protos, n, rad, h, size, z=Z):
    """Pile of objects: relaxed so pieces do not cut through each other much."""
    P = []
    for _ in range(n):
        for _t in range(60):
            x, y = inring(0, rad)
            zz = z + h * max(0, 1 - (math.hypot(x, y) / rad) ** 2) * R.random() ** .4
            if all((x - a) ** 2 + (y - b) ** 2 + (zz - c) ** 2 > (size * .84) ** 2 for a, b, c in P):
                break
        P.append((x, y, zz))
        dup(R.choice(protos), (x, y, zz), rr(), R.uniform(.9, 1.1))
    return P


def olives():
    start('#e8e2d2', '#cfd8cc', inner='#1d4d7a')
    liquid(mat('paste', '#4b2a14', .4, coat=.4, color2='#7a4c25', nscale=14, bump=.9, bscale=16), .84, .12, .05, 6)
    crumbs(mat('walnut', '#7b4c26', .55, color2='#b8864f', nscale=20), 420, 0, .92, .14, .036)
    o = [ball('ol%d' % i, mat('ol%d' % i, a, .2, sss=.35, sss_r=(.6, 1, .15), sss_s=.1, coat=.8, color2=b, nscale=5), .155,
              4, .012, 1.2, (1.22, 1, 1), i) for i, (a, b) in
         enumerate([('#6f7d1c', '#98a332'), ('#5d6c18', '#838f2a'), ('#7f8a24', '#aab043')])]
    P = heap(o, 34, .74, .3, .29)
    for x in o: hide(x)
    a = aril()
    for x, y, z in P:
        if R.random() < .8: dup(a, (x + R.uniform(-.13, .13), y + R.uniform(-.13, .13), z + .15), rr(), R.uniform(.85, 1.1))
    for _ in range(34):
        x, y = inring(.6, .98); dup(a, (x, y, .2), rr(), R.uniform(.85, 1.1))
    hide(a)
    l = leaf(l=.13, w=.42)
    for _ in range(16):
        x, y = inring(0, .7); dup(l, (x, y, .56 - .35 * (x * x + y * y)), (R.uniform(-.5, .5), R.uniform(-.5, .5), R.uniform(0, 6.3)), R.uniform(.6, 1))
    hide(l)
    crumbs(mat('walnut2', '#a87542', .5, color2='#d0a673', nscale=20), 60, 0, .7, .47, .03)
    render('dish-1')


def yoghurt():
    start('#1c5b57', '#2f8078', deep=True, inner='#f0c65a')
    liquid(mat('yog', '#fbf6e6', .3, sss=.4, sss_r=(1, .9, .7), coat=.35), 1.06, .24, .03, 3)
    oil = mat('mint oil', '#2f6b1e', .08, trans=.35, coat=1)
    for k in range(5):
        a0 = k * 1.26 + .3
        pts = [((.18 + .13 * i) * math.cos(a0 + i * .42), (.18 + .13 * i) * math.sin(a0 + i * .42), .252) for i in range(6)]
        t = tube('oil', pts, .045, oil, taper=lambda t: .35 + 1.1 * math.sin(math.pi * t)); t.scale.z = .22; t.location.z = .2
    d = ball('drop', oil, .05, 3, 0, 1, (1, 1, .35))
    for _ in range(46):
        x, y = inring(.15, .98); dup(d, (x, y, .255), (0, 0, 0), R.uniform(.25, 1))
    hide(d)
    c = ball('nokhod', mat('nokhod', '#d9a85a', .4, sss=.3, color2='#e9c27d', nscale=8), .078, 3, .012, 1.4)
    for _ in range(15):
        x, y = inring(.1, .78); dup(c, (x, y, .272), rr(), R.uniform(.85, 1.1))
    hide(c)
    l = leaf('#2a6b26', '#4f9a3a', .15, .5)
    for _ in range(17):
        x, y = inring(0, .66); dup(l, (x, y, .32), (R.uniform(-.4, .4), R.uniform(-.4, .4), R.uniform(0, 6.3)), R.uniform(.55, 1.05))
    hide(l)
    p = leaf('#c4466c', '#e58aa4', .11, .85, .5)
    for _ in range(12):
        x, y = inring(0, .72); dup(p, (x, y, .33), (R.uniform(-.5, .5), R.uniform(-.5, .5), R.uniform(0, 6.3)), R.uniform(.6, 1))
    hide(p)
    crumbs(mat('mint', '#38421a', .8), 260, 0, .95, .262, .011)
    render('dish-2')


def kufteh():
    start('#f3eee2', '#e4dccb', deep=True, inner='#8a1f1a')
    liquid(mat('broth', '#a8290a', .1, coat=1, sss=.25, sss_r=(1, .3, .1), color2='#d9580f', nscale=5), 1.06, .25, .014, 4)
    d = ball('oil', mat('oil', '#f08a12', .05, trans=.4, coat=1), .05, 3, 0, 1, (1, 1, .25))
    for _ in range(90):
        x, y = inring(.58, 1.03); dup(d, (x, y, .258), (0, 0, 0), R.uniform(.2, .95))
    hide(d)
    k = ball('kufteh', mat('kuf', '#7b3f1c', .42, coat=.45, color2='#b5702f', nscale=9, bump=.9, bscale=13), .56, 6, .06, 4.5, (1, 1, .8), 3, 6)
    k.location.z = .42
    crumbs(mat('rice', '#e8d2a0', .45, sss=.2), 60, .1, .5, .78, .025)
    on = mat('onion', '#8a4512', .3, coat=.6, color2='#c67a26', nscale=9)
    for _ in range(46):
        x, y = inring(0, .3); a, r = R.uniform(0, 6.3), R.uniform(.06, .13)
        pts = [(x + r * math.cos(a + i * .75), y + r * math.sin(a + i * .75), .9 + .025 * i * R.random()) for i in range(6)]
        tube('on', pts, .013, on, res=2)
    b = barberry()
    for _ in range(46):
        x, y = inring(0, .36); dup(b, (x, y, .93), rr(), R.uniform(.8, 1.2))
    hide(b)
    l = leaf(l=.12)
    for _ in range(9):
        a = R.uniform(0, 6.3); dup(l, (.8 * math.cos(a), .8 * math.sin(a), .28), (0, 0, R.uniform(0, 6.3)), R.uniform(.6, 1))
    for _ in range(5):
        x, y = inring(0, .22); dup(l, (x, y, .98), (.2, .3, R.uniform(0, 6.3)), .8)
    hide(l)
    render('dish-3')


def tahchin():
    start('#17355f', '#2b5796', inner='#e9b949')
    crust = mat('tah', '#e79a10', .34, coat=.35, sss=.25, sss_r=(1, .5, .1), color2='#b4570c', nscale=3.6, bump=1, bscale=26, lo=.46, hi=.74)
    n, k, v, f = 160, 40, [], []
    prof = [(i / k * .76, .52) for i in range(k)] + [(.79, .50), (.81, .46), (.83, .3), (.84, .02)]
    for j in range(n):
        a = 2 * math.pi * j / n
        for r, z in prof:
            x, y = r * math.cos(a), r * math.sin(a)
            h = noise.fractal(Vector((x * 9, y * 9, z * 9)), 1, 2, 4)
            v.append((x * (1 + .02 * h), y * (1 + .02 * h), z + .022 * h))
    m = len(prof)
    for j in range(n):
        for i in range(m - 1): f.append((j * m + i, (j + 1) % n * m + i, (j + 1) % n * m + i + 1, j * m + i + 1))
    mesh('cake', v, f, crust)
    g = ball('grain', mat('grain', '#f6b62a', .35, sss=.35, sss_r=(1, .6, .1), coat=.3, color2='#fff0c0', nscale=2, coords='Generated'), .042, 2, 0, 1, (1, .34, .34))
    for _ in range(650):
        x, y = inring(0, .8); dup(g, (x, y, .535), (R.uniform(-.25, .25), R.uniform(-.25, .25), R.uniform(0, 6.3)), R.uniform(.8, 1.15))
    for _ in range(210):
        x, y = inring(.82, 1.06); dup(g, (x, y, .06 + R.uniform(0, .07)), rr(), R.uniform(.8, 1.15))
    hide(g)
    b, s = barberry(), sliver()
    for _ in range(190):
        a = R.uniform(-.5, 2.5); q = R.gauss(.5, .1); dup(b, (q * math.cos(a), q * math.sin(a), .575 + R.uniform(0, .05)), rr(), R.uniform(.8, 1.3))
    for _ in range(80):
        a = R.uniform(-.55, 2.5); q = R.gauss(.5, .12); dup(s, (q * math.cos(a), q * math.sin(a), .62), (R.uniform(-.4, .4), R.uniform(-.4, .4), R.uniform(0, 6.3)), R.uniform(.7, 1.1))
    for _ in range(30):
        x, y = inring(.86, 1.05); dup(b, (x, y, .15), rr(), 1)
    hide(b); hide(s)
    st = mat('saffron', '#8d1206', .5)
    for _ in range(26):
        x, y = inring(0, .7); a = R.uniform(0, 6.3); c = R.uniform(-.8, .8)
        tube('st', [(x + .035 * i * math.cos(a + c * i / 3), y + .035 * i * math.sin(a + c * i / 3), .585) for i in range(4)], .006, st, res=2)
    render('dish-4')


def khoreshmast():
    start('#dfe8ea', '#b9d2d8', inner='#1a6f7c')
    liquid(mat('kh', '#f4b51a', .2, sss=.4, sss_r=(1, .7, .15), coat=.6, color2='#f9c94a', nscale=3), 1.02, .15, .05, 2.2)
    b, s = barberry(), sliver('#6f9022', '#a9c04c', .07)
    # eight-pointed star garnish, the way the dish is dressed in Isfahan
    pts = []
    for sq in (0, math.pi / 4):
        c = [(.62 * math.cos(sq + math.pi / 4 + i * math.pi / 2), .62 * math.sin(sq + math.pi / 4 + i * math.pi / 2)) for i in range(4)]
        for i in range(4):
            p, q = c[i], c[(i + 1) % 4]
            for t in range(21): pts.append((p[0] + (q[0] - p[0]) * t / 21, p[1] + (q[1] - p[1]) * t / 21))
    for x, y in pts: dup(b, (x + R.gauss(0, .008), y + R.gauss(0, .008), .195), rr(), R.uniform(.95, 1.25))
    for i in range(8):
        for r in (.17, .25):
            a = i * math.pi / 4 + (math.pi / 8 if r > .2 else 0); dup(s, (r * math.cos(a), r * math.sin(a), .2), (0, 0, a), 1)
    for i in range(48):
        a = i * 2 * math.pi / 48; dup(s, (.83 * math.cos(a), .83 * math.sin(a), .19), (0, 0, a + .55), .85)
    dup(aril(), (0, 0, .22), (0, 0, 0), 1.5)
    hide(b); hide(s)
    st = mat('saffron', '#a11608', .5)
    for _ in range(34):
        x, y = inring(.3, .76); a = R.uniform(0, 6.3)
        tube('st', [(x + .03 * i * math.cos(a + i * .2), y + .03 * i * math.sin(a + i * .2), .19) for i in range(4)], .005, st, res=2)
    render('dish-5')


def faloodeh():
    start('#a7195a', '#c93f78', deep=True, inner='#ffd9c9')
    liquid(mat('syr', '#fbe9e6', .08, trans=.6, coat=1), 1.02, .18, .01, 3)
    nd = mat('noodle', '#ffffff', .2, sss=.7, sss_r=(1, .95, .95), sss_s=.08, coat=.6)
    nd.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (1, .97, .95, 1)
    nd.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .16
    for _ in range(330):
        a, r = R.uniform(0, 6.3), abs(R.gauss(0, .42)) + .05
        r = min(r, .86); L, c = R.uniform(.5, 1.3), R.choice((-1, 1)) * R.uniform(1.2, 2.6)
        h = .22 + .3 * max(0, 1 - (r / .86) ** 2) * R.random()
        pts, x, y, th = [], r * math.cos(a), r * math.sin(a), a + math.pi / 2 * R.choice((-1, 1))
        for i in range(9):
            q = min(1, .9 / max(.01, math.hypot(x, y)))
            pts.append((x * q, y * q, h + .025 * math.sin(i * 1.7 + a)))
            x += L / 8 * math.cos(th); y += L / 8 * math.sin(th); th += c / 8 + (.55 if math.hypot(x, y) > .8 else 0)
        tube('n', pts, .0145, nd, res=2)
    cr = ball('ice', mat('ice', '#ffffff', .1, trans=.7, ior=1.31, coat=.5), 1, 1, .3, 1)
    for _ in range(240):
        x, y = inring(0, .9); dup(cr, (x, y, .3 + .25 * max(0, 1 - (x * x + y * y) / .7)), rr(), R.uniform(.012, .034))
    hide(cr)
    ch = ball('albaloo', mat('alb', '#7a0418', .08, sss=.35, sss_r=(1, .1, .1), coat=1), .1, 4, .008, 1.2)
    for i in range(7):
        x, y = inring(.05, .5); dup(ch, (x, y, .56), rr(), R.uniform(.85, 1.1))
    hide(ch)
    sy = mat('sharbat', '#b3061f', .05, trans=.4, coat=1)
    for k in range(4):
        a0 = k * 1.6
        tube('sy', [((.1 + .12 * i) * math.cos(a0 + i * .5), (.1 + .12 * i) * math.sin(a0 + i * .5), .52 - .045 * i) for i in range(6)], .026, sy, taper=lambda t: 1.2 - t)
    # lime wheels
    rind, pulp, pith = mat('rind', '#5d8f16', .35, coat=.4), mat('pulp', '#c6d94e', .12, sss=.4, trans=.3, coat=.8, color2='#e6ef9a', nscale=14), mat('pith', '#f4f6d8', .5)
    for (x, y, rz, tilt) in ((.62, .46, .4, .35), (-.66, .4, 1.1, -.3), (.1, -.78, 2.2, .35)):
        parent = bpy.data.objects.new('e', None); link(parent)
        w = [lathe('r', [(0, -.02), (.2, -.02), (.215, 0), (.2, .02), (0, .02)], rind, 60), lathe('p', [(.0, .0212), (.192, .0212), (.192, .0)], pith, 60)]
        for i in range(8):
            a = i * math.pi / 4; pts = [(.018, 0)] + [(.172 * math.cos(q), .172 * math.sin(q)) for q in [(-.34 + .68 * j / 8) for j in range(9)]]
            v = [(px * math.cos(a) - py * math.sin(a), px * math.sin(a) + py * math.cos(a), .027) for px, py in pts]
            w.append(mesh('s', v, [tuple(range(len(v)))], pulp))
        for o in w: o.parent = parent
        parent.location = (x, y, .43); parent.rotation_euler = (tilt, tilt * .6, rz)
    l = leaf('#2f7a2a', '#5bab42', .14, .55)
    for i in range(7):
        x, y = inring(0, .3); dup(l, (x, y, .62), (R.uniform(-.4, .4), R.uniform(-.4, .4), R.uniform(0, 6.3)), R.uniform(.7, 1.1))
    hide(l)
    render('dish-6')


def ghalieh():
    start('#d9b98a', '#c39a63', rough=.4, deep=True, inner='#17452f')
    liquid(mat('gh', '#26310c', .22, coat=.8, color2='#4b5a16', nscale=16, bump=1, bscale=22), 1.06, .26, .05, 6)
    hb = leaf('#233d0f', '#48691c', .07, .6, .6)
    for _ in range(420):
        x, y = inring(0, 1.02); dup(hb, (x, y, .285), (R.uniform(-.6, .6), R.uniform(-.6, .6), R.uniform(0, 6.3)), R.uniform(.5, 1.1))
    hide(hb)
    d = ball('oil', mat('oil', '#7a5a08', .04, trans=.5, coat=1), .05, 3, 0, 1, (1, 1, .25))
    for _ in range(60):
        x, y = inring(.4, 1.02); dup(d, (x, y, .3), (0, 0, 0), R.uniform(.3, 1))
    hide(d)
    fish, sear = mat('fish', '#f3e4cc', .35, sss=.4, sss_r=(1, .8, .6), coat=.4, color2='#c98a3e', nscale=4.5, bump=.8, bscale=9, lo=.5, hi=.78), None
    for i, (x, y, a, w, h) in enumerate(((-.3, .24, .5, .52, .3), (.33, .2, -.65, .5, .28), (0, -.36, .1, .56, .3))):
        o = ball('f', fish, 1, 5, .16, 2.2, (w * .62, h * .72, .15), i * 3 + 1, 4)
        for v in o.data.vertices:  # flake ridges
            v.co.z += .012 * math.sin(v.co.x * 46 + 2 * math.sin(v.co.y * 9)) * (1 if v.co.z > 0 else 0)
        o.location = (x, y, .37); o.rotation_euler = (0, 0, a)
    red = mat('chili', '#c5140d', .1, coat=1, sss=.2)
    for i in range(9):
        x, y = inring(.0, .62); t = lathe('c', [(.055, -.012), (.075, -.01), (.078, 0), (.075, .012), (.055, .012), (.05, 0), (.055, -.012)], red, 32)
        t.location = (x, y, .53); t.rotation_euler = (R.uniform(-.5, .5), R.uniform(-.5, .5), 0)
    l = leaf('#357a25', '#63ad3f', .12, .6)
    for _ in range(12):
        x, y = inring(0, .55); dup(l, (x, y, .55), (R.uniform(-.5, .5), R.uniform(-.5, .5), R.uniform(0, 6.3)), R.uniform(.7, 1.1))
    hide(l)
    crumbs(mat('sir', '#e9d9a8', .4, sss=.3), 40, 0, .6, .51, .022)
    render('dish-7')


def ranginak():
    start('#2a1022', '#4d2340', inner='#f2ae1c')
    liquid(mat('ard', '#c08a4c', .55, color2='#a86f33', nscale=5, bump=.6, bscale=18), .9, .1, .05, 3)
    dt = [ball('kh%d' % i, mat('kh%d' % i, '#2e0f05', .22, sss=.2, sss_r=(1, .3, .1), coat=.7, color2='#6b2a0c', nscale=5, bump=.8, bscale=9), .15, 4, .035, 2.6, (1.35, .82, .75), i * 5) for i in range(3)]
    for ring, n in ((.2, 5), (.49, 12), (.78, 19)):
        for i in range(n):
            a = i * 2 * math.pi / n + ring; dup(R.choice(dt), (ring * math.cos(a), ring * math.sin(a), .2), (R.uniform(0, .6), 0, a), R.uniform(.93, 1.03))
    for o in dt: hide(o)
    sc = mat('roux', '#cf9b5b', .34, coat=.5, sss=.2, color2='#b67b3a', nscale=6)
    for k in range(9):
        a = k * math.pi / 9 + .1; pts = [((-.86 + 1.72 * t / 10) * math.cos(a) + .03 * math.sin(t * 2 + k), (-.86 + 1.72 * t / 10) * math.sin(a) + .03 * math.cos(t * 2 + k), .33 - .05 * abs(t - 5) / 5) for t in range(11)]
        tube('r', pts, .02, sc)
    s = sliver('#5f8a1c', '#a7c24a', .06)
    for i in range(10):
        for r in (.34, .64, .92):
            a = i * math.pi / 5 + r * 3; dup(s, (r * math.cos(a), r * math.sin(a), .33), (0, 0, a), 1)
    hide(s)
    crumbs(mat('pd', '#7d9a2a', .8, color2='#a9bf55', nscale=3), 700, 0, .88, .345, .013, 1)
    crumbs(mat('cin', '#6b2f10', .9), 420, 0, 1.0, .33, .008, 1)
    p = leaf('#c4466c', '#eaa0b4', .09, .85, .5)
    for _ in range(9):
        x, y = inring(0, .8); dup(p, (x, y, .38), (R.uniform(-.5, .5), R.uniform(-.5, .5), R.uniform(0, 6.3)), R.uniform(.7, 1))
    hide(p)
    render('dish-8')


for fn in () if __name__ != "__main__" else (olives, yoghurt, kufteh, tahchin, khoreshmast, faloodeh, ghalieh, ranginak):
    R.seed(7)
    if wanted(fn.__name__): fn()
