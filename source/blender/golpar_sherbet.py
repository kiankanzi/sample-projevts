"""Golpar: five sherbets in low evening sun, throwing coloured shadows across the table."""
from kit import *

R = random.Random(4)


def clear(name, tint, dens, base=None):
    """Glass or liquid whose shadow is tinted light, so the colour lands on the table."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new
    out = nt.nodes['Material Output']; nt.nodes.remove(nt.nodes['Principled BSDF'])
    g, t, lp, mx = N('ShaderNodeBsdfGlass'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeLightPath'), N('ShaderNodeMixShader')
    g.inputs['Roughness'].default_value = 0; g.inputs['IOR'].default_value = 1.45 if not base else 1.34
    g.inputs['Color'].default_value = (*lin(base or '#ffffff'), 1); t.inputs[0].default_value = (*lin(tint), 1)
    nt.links.new(lp.outputs['Is Shadow Ray'], mx.inputs[0]); nt.links.new(g.outputs[0], mx.inputs[1]); nt.links.new(t.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
    if base:
        v = N('ShaderNodeVolumeAbsorption'); v.inputs[0].default_value = (*lin(base), 1); v.inputs[1].default_value = dens; nt.links.new(v.outputs[0], out.inputs['Volume'])
    return m


reset(2000, 1100, 130, exposure=.1)
s = bpy.context.scene; s.cycles.max_bounces = 20; s.cycles.transmission_bounces = 18; s.cycles.transparent_max_bounces = 20
table = mat('cloth', '#f3b4a6', .95, sheen=.2, bump=.12, bscale=120)
mesh('t', [(-20, -8, 0), (20, -8, 0), (20, 30, 0), (-20, 30, 0)], [(0, 1, 2, 3)], table)
gl = clear('glass', '#f4f4f4', 0)
shapes = {
    'tall': [(.30, .0), (.33, .5), (.36, 1.0), (.38, 1.5)],
    'cup': [(.24, .0), (.36, .3), (.40, .62), (.38, .95)],
    'waist': [(.30, 0), (.33, .22), (.25, .55), (.29, .85), (.36, 1.15)],
    'flute': [(.17, 0), (.24, .5), (.28, 1.1), (.3, 1.75)],
    'round': [(.22, .0), (.42, .28), (.46, .55), (.38, .85), (.36, 1.0)],
}


def smooth(p, n=10):
    out = []
    for i in range(len(p) - 1):
        p0, p1, p2, p3 = p[max(0, i - 1)], p[i], p[i + 1], p[min(len(p) - 1, i + 2)]
        for k in range(n):
            t = k / n; out.append(tuple(.5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    return out + [p[-1]]


def rad(p, z):
    for (r0, z0), (r1, z1) in zip(p, p[1:]):
        if z0 <= z <= z1: return r0 + (r1 - r0) * (z - z0) / (z1 - z0 + 1e-9)
    return p[-1][0]


def drink(x, y, kind, col, tint, dens, fill, extra):
    o = smooth(shapes[kind]); th = .028; top = o[-1][1]
    inner = [(max(r - th, .0), max(z, .09)) for r, z in o if z >= .06]
    prof = [(0, 0)] + o + [(o[-1][0] - th / 2, top + .012)] + inner[::-1] + [(0, .09)]
    lathe('g', prof, gl, 96).location = (x, y, .001)
    h = top * fill; liq = [(0, .094)] + [(rad(o, z) - th - .003, z) for z in [.094 + (h - .094) * i / 30 for i in range(31)]] + [(0, h)]
    lathe('l', liq, clear('l' + col, tint, dens, col), 96).location = (x, y, .001)
    extra(x, y, h, rad(o, h) - th)


def ice(n):
    def f(x, y, h, r):
        m = clear('ice', '#eeeeee', 0)
        for i in range(n):
            o = box('i', (.19, .19, .19), (x + R.uniform(-.4, .4) * r, y + R.uniform(-.4, .4) * r, h - .02 - .12 * (i % 3)), m, .025, (R.uniform(0, 3), R.uniform(0, 3), R.uniform(0, 3)))
    return f


def leafs(col, col2, n, l=.11, w=.5):
    def f(x, y, h, r):
        import golpar_plates as G
        G.R.seed(3); q = G.leaf(col, col2, l, w)
        for i in range(n): dup(q, (x + R.uniform(-.5, .5) * r, y + R.uniform(-.5, .5) * r, h + .05 + .03 * i), (R.uniform(-.7, .7), R.uniform(-.7, .7), R.uniform(0, 6.3)), R.uniform(.8, 1.2))
        hide(q)
    return f


def both(*fs):
    return lambda *a: [f(*a) for f in fs]


def threads(x, y, h, r):
    st = mat('saf', '#a11608', .5)
    for _ in range(16):
        a, q = R.uniform(0, 6.3), r * .8 * R.random() ** .5; px, py = x + q * math.cos(a), y + q * math.sin(a); b = R.uniform(0, 6.3)
        tube('s', [(px + .03 * i * math.cos(b + i * .3), py + .03 * i * math.sin(b + i * .3), h + .004) for i in range(4)], .005, st, res=2)


def cherries(x, y, h, r):
    c = ball('c', mat('ch', '#6d0316', .1, coat=1, sss=.2), .1, 4)
    for i in range(3): dup(c, (x + .16 * math.cos(i * 2.1), y + .16 * math.sin(i * 2.1), h + .03))
    hide(c)


drink(-3.05, .25, 'tall', '#f4a70c', '#ffb01a', .5, .82, both(ice(4), threads))
drink(-1.5, -.15, 'waist', '#b3061f', '#e0203a', 1.3, .8, both(ice(3), cherries))
drink(0.05, .3, 'round', '#8fbf3a', '#a9d63c', .38, .8, both(ice(4), leafs('#2f7a2a', '#5bab42', 6)))
drink(1.55, -.1, 'flute', '#f07aa0', '#ff8fb0', .4, .8, both(ice(3), leafs('#c4466c', '#eaa0b4', 6, .09, .85)))
drink(3.05, .3, 'cup', '#7a4ac0', '#9a6be0', .75, .8, both(ice(3), leafs('#4b63c4', '#8aa0ee', 5, .08, .5)))
world('#ffe6d8', .55)
sun(24, 118, 7.5, '#ffe2bd', .7)
area((-4, -5, 5), (0, 0, .5), 4, 90, '#ffffff')
camera((0, -9.2, 3.7), (0, -.55, .62), 45)
render('sherbet')
