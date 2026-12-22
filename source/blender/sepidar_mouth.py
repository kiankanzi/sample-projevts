"""Sepidar, a mouth you can point at: 32 teeth on two gums, seen from above.
Names: wide, tall (each writes a gum layer, 32 tooth cut-outs and a json with their places)"""
from kit import *
import numpy as np, json

#            half width, half depth, height, lean towards the middle (deg), kind
UP = [(.44, .27, 1.05, 40, 'i'), (.36, .25, .95, 38, 'i'), (.40, .36, 1.05, 27, 'c'), (.37, .45, .8, 13, 'p'), (.36, .44, .78, 9, 'p'), (.54, .55, .72, 5, 'm'), (.51, .53, .7, 4, 'm'), (.45, .47, .62, 3, 'm')]
LO = [(.30, .26, .9, 36, 'i'), (.33, .27, .92, 34, 'i'), (.37, .35, 1.0, 25, 'c'), (.37, .40, .8, 12, 'p'), (.38, .42, .76, 8, 'p'), (.57, .51, .72, 5, 'm'), (.54, .50, .68, 4, 'm'), (.49, .46, .6, 3, 'm')]


def sq(t, n):                       # superellipse direction
    c, s = math.cos(t), math.sin(t)
    r = (abs(c) ** n + abs(s) ** n) ** (-1 / n)
    return c * r, s * r


def tooth(kind, a, b, h, m, seed):
    """x along the jaw, y outwards (cheek side), z up"""
    N, V, F = 72, [], []
    rng = random.Random(seed)
    def ring(pts): V.extend(pts)
    rows = 0
    if kind in 'ic':
        Z = [-.35, -.1, .1, .3, .5, .65, .78, .87, .93, .97, .99, 1.0]
        for q in Z:
            u = max(0, q)
            if kind == 'i':
                w = .82 + .18 * math.sin(min(1, u * 1.25) * math.pi / 2); t = 1 - .74 * u ** 1.15; n = 2.4 + 1.6 * u
                k = 1 if q <= .9 else math.sqrt(max(0, 1 - ((q - .9) / .1) ** 2)) * .16 + .84
                k2 = 1 if q <= .9 else max(.02, math.sqrt(max(0, 1 - ((q - .9) / .1) ** 2)))
            else:
                w = (.84 + .16 * math.sin(min(1, u * 1.7) * math.pi / 2)) * (1 if u < .5 else 1 - .82 * ((u - .5) / .5) ** 1.7); t = 1 - .78 * u ** 1.5; n = 2.2
                k = k2 = 1 if q < .97 else .55 if q < .995 else .05
            for i in range(N):
                x, y = sq(2 * math.pi * i / N, n)
                yy = y * b * t * k2
                if kind == 'i' and y > 0: yy -= .02 * b * math.cos(x * 9) * u          # faint lobes on the front
                V.append((x * a * w * k, yy + .05 * b * math.sin(u * math.pi), q * h))
            rows += 1
    else:
        nq = 3.1 if kind == 'm' else 2.5
        for q, w in ((-.4, .8), (-.1, .86), (.15, .94), (.4, .995), (.58, 1.0), (.7, .985)):
            for i in range(N):
                x, y = sq(2 * math.pi * i / N, nq); V.append((x * a * w, y * b * w, q * h))
            rows += 1
        cus = [(-.42, .44), (.42, .44), (-.42, -.44), (.42, -.44)] if kind == 'm' else [(0, .46), (0, -.44)]
        for r in np.linspace(.965, 0, 17):
            for i in range(N):
                x, y = sq(2 * math.pi * i / N, nq + (2.2 - nq) * (1 - r)); X, Y = x * r, y * r
                z = .7 * h + .3 * h * (math.sqrt(max(0, 1 - ((r - .5) / .5) ** 2)) if r > .5 else 1)
                for (cx, cy) in cus: z += (.17 if kind == 'm' else .2) * h * math.exp(-((X - cx) ** 2 + (Y - cy) ** 2) / .085) * (1 if cy > 0 else .8)
                if kind == 'm': z -= .16 * h * math.exp(-(X / .085) ** 2) * (abs(Y) < .8) * (1 - r * .5) + .16 * h * math.exp(-((Y - .05 * math.sin(X * 6)) / .085) ** 2) * (1 - r * .5) + .1 * h * math.exp(-(X * X + Y * Y) / .03)
                else: z -= .24 * h * math.exp(-((Y - .03) / .1) ** 2) * (1 - .6 * r)
                V.append((X * a, Y * b, z))
            rows += 1
    for j in range(rows - 1):
        for i in range(N):
            k = (i + 1) % N; F.append((j * N + i, j * N + k, (j + 1) * N + k, (j + 1) * N + i))
    F.append(tuple(range((rows - 1) * N, rows * N)))
    o = mesh('tooth', V, F, m)
    s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = 1
    return o


def enamel():
    m = mat('enamel', '#fbf7ee', .22, sss=.35, sss_r=(1, .72, .5), sss_s=.12, coat=.7, bump=.05, bscale=7)
    nt = m.node_tree; N, L = nt.nodes, nt.links          # warmer near the gum
    tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); r = N.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].color = (*lin('#f0dcb8'), 1); r.color_ramp.elements[1].color = (*lin('#fdfaf3'), 1); r.color_ramp.elements[1].position = .42
    L.new(tc.outputs['Object'], sx.inputs[0]); L.new(sx.outputs[2], r.inputs[0]); L.new(r.outputs[0], N['Principled BSDF'].inputs['Base Color'])
    return m


def arch_points(A, B, n=4000):
    t = np.linspace(math.pi, 0, n); x = A * np.sign(np.cos(t)) * abs(np.cos(t)) ** .92; y = B * np.sin(t) ** .92
    s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))]); return x, y, s


def build(A, B, gap):
    gum = mat('gum', '#ec8f94', .26, sss=.45, sss_r=(1, .35, .3), sss_s=.25, coat=.55, bump=.12, bscale=5, color2='#f4a9a8', nscale=1.4)
    en = enamel(); teeth = []
    px, py, ps = arch_points(A, B)
    for up, T in ((1, UP), (0, LO)):
        W = [2 * t[0] for t in T[::-1]] + [2 * t[0] for t in T]; k = (ps[-1] * .985) / sum(W); kb = .5 * (k + .92)
        s = ps[-1] * .0075; mids = []
        for i in range(16):
            j = 7 - i if i < 8 else i - 8; a, b, h, ln, kind = T[j]; w = W[i] * k; mid = s + w / 2; s += w; mids.append((mid, w))
            x, y = np.interp(mid, ps, px), np.interp(mid, ps, py); e = .02
            tx, ty = np.interp(mid + e, ps, px) - np.interp(mid - e, ps, px), np.interp(mid + e, ps, py) - np.interp(mid - e, ps, py)
            an = math.atan2(ty, tx)
            o = tooth(kind, a * k * .985, b * kb, h * kb, en, i + 20 * up)
            # local x along the arch, local y outwards; lean the crown towards the middle, then mirror for the lower jaw
            R = Matrix.Rotation(an, 4, 'Z') @ Matrix.Rotation(math.radians(ln), 4, 'X')
            M = Matrix.Translation((x, y + gap, .34)) @ R
            if not up: M = Matrix.Scale(-1, 4, (0, 1, 0)) @ M
            o.matrix_world = M
            side = ('right' if i < 8 else 'left'); teeth.append(dict(o=o, jaw='up' if up else 'lo', side=side, n=j + 1))
        # gum: a soft ridge that swells round every tooth
        V, F = [], []; n, c = 520, 40
        L = ps[-1]; ext = .5
        for q in range(n + 1):
            s = -ext + (L + 2 * ext) * q / n; ss = min(max(s, 0), L)
            x, y = np.interp(ss, ps, px), np.interp(ss, ps, py); e = .05
            g0, g1 = max(0, ss - e), min(L, ss + e); tx, ty = np.interp(g1, ps, px) - np.interp(g0, ps, px), np.interp(g1, ps, py) - np.interp(g0, ps, py); l = math.hypot(tx, ty); tx, ty = tx / l, ty / l
            over = s - ss; x += tx * over; y += ty * over; cap = math.sqrt(max(0, 1 - (abs(over) / ext) ** 2)) if over else 1
            i = min(range(16), key=lambda i: abs(mids[i][0] - ss)); u = (ss - mids[i][0]) / (mids[i][1] / 2)
            sc = .5 + .5 * math.cos(math.pi * min(1, abs(u))); b = float(np.interp(ss, [m[0] for m in mids], [T[7 - v if v < 8 else v - 8][1] * kb for v in range(16)]))
            w = (b + .27 + .07 * sc) * max(.02, cap); hh = (.47 - .1 * sc) * max(.05, cap)
            for d in range(c):
                a = 2 * math.pi * d / c; ca, sa = math.cos(a), math.sin(a)
                r = (abs(ca) ** 2.5 + abs(sa) ** 2.5) ** (-1 / 2.5); lat, z = ca * r * w, sa * r * hh
                X, Y = x - ty * lat, y + tx * lat + gap; V.append((X, Y if up else -Y, z))
        for q in range(n):
            for d in range(c):
                e = (d + 1) % c; F.append((q * c + d, q * c + e, (q + 1) * c + e, (q + 1) * c + d))
        F += [tuple(range(c)), tuple(range(n * c, n * c + c))]
        mesh('gum', V, F, gum)
    return teeth


def run(name, A, B, gap, W, H, scale):
    sc = reset(W, H, 72, transparent=True, exposure=.05)
    world('#fff1ee', .75)
    T = build(A, B, gap)
    area((-6, 7, 9), (0, 0, 0), 7, 1150, '#fffaf2'); area((8, -5, 7), (0, 0, 0), 6, 330, '#ffe3e4'); area((0, 0, 12), (0, 0, 0), 3, 120, '#ffffff')
    camera((0, 0, 20), (0, 0, 0), ortho=scale); bpy.context.scene.camera.rotation_euler = (0, 0, 0)
    pw, ph = sc.render.resolution_x, sc.render.resolution_y; upx = max(pw, ph) / scale
    gums = [o for o in bpy.data.objects if o.name.startswith('gum')]
    for t in T: t['o'].visible_camera = False
    render('mouth-%s-gum' % name)
    for g in gums: g.is_holdout = True
    # neighbours never touch inside one pass, so two passes give every tooth its own clean outline
    out = []; bpy.context.view_layer.update(); from PIL import Image, ImageDraw, ImageFilter
    for odd in (0, 1):
        for i, t in enumerate(T): t['o'].visible_camera = i % 2 == odd
        nm = 'mouth-%s-pass%d' % (name, odd); render(nm); im = Image.open(os.path.join(OUT, nm + '.png')).convert('RGBA')
        for i, t in enumerate(T):
            if i % 2 != odd: continue
            o = t['o']; P = np.array([(o.matrix_world @ v.co)[:2] for v in o.data.vertices]) * upx * (1, -1) + (pw / 2, ph / 2)
            hull = []                                    # monotone chain
            pts = sorted(map(tuple, P))
            for seq in (pts, pts[::-1]):
                h = []
                for q in seq:
                    while len(h) > 1 and (h[-1][0] - h[-2][0]) * (q[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0]) <= 0: h.pop()
                    h.append(q)
                hull += h[:-1]
            m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon(hull, fill=255); m = m.filter(ImageFilter.MaxFilter(9))
            X0, Y0 = np.floor(P.min(0)).astype(int) - 6; X1, Y1 = np.ceil(P.max(0)).astype(int) + 6
            c = im.copy(); al = Image.composite(im.getchannel('A'), Image.new('L', im.size, 0), m); c.putalpha(al); c = c.crop((X0, Y0, X1, Y1))
            k = '%s-%s-%d' % (t['jaw'], t['side'], t['n']); c.save(os.path.join(OUT, 'mouth-%s-%s.png' % (name, k)))
            out.append(dict(k=k, x=round(X0 / pw * 100, 3), y=round(Y0 / ph * 100, 3), w=round((X1 - X0) / pw * 100, 3), h=round((Y1 - Y0) / ph * 100, 3)))
    json.dump(out, open(os.path.join(OUT, 'mouth-%s.json' % name), 'w'))


if __name__ == '__main__' and wanted('wide'): run('wide', 5.0, 2.7, .62, 2200, 1430, 12.1)
if __name__ == '__main__' and wanted('tall'): run('tall', 2.95, 3.95, .5, 1230, 1780, 10.95)
