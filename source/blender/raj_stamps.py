"""Six stamped bricks, one per person at Raj. Old brickmakers pressed a mark into the wet clay.
Names: stamp-1 ... stamp-6"""
from kit import *
import numpy as np

W, D, H = 2.2, 1.05, .55


def clay(a, b, glaze=0):
    return mat('clay', a, .16 if glaze else .9, color2=b, nscale=2.6, bump=.12 if glaze else .55, bscale=16 if glaze else 34, coat=1 if glaze else 0, detail=9)


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def groove(d, w, soft=.022): return 1 - ss(w - soft, w + soft, d)          # 1 inside a line of half-width w


def seg(X, Y, x0, y0, x1, y1):
    vx, vy = x1 - x0, y1 - y0; t = np.clip(((X - x0) * vx + (Y - y0) * vy) / (vx * vx + vy * vy), 0, 1)
    return np.hypot(X - x0 - t * vx, Y - y0 - t * vy)


def fingers(X, Y):          # four fingers dragged across the wet face
    h = 0
    for i in range(4):
        c = -.52 + i * .3; u = X - c - .34 * Y - .09 * np.sin(Y * 3 + i)
        e = ss(-.44, -.3, Y + .05 * i) * (1 - ss(.24, .4, Y - .03 * i)); h = np.maximum(h, np.sqrt(np.clip(1 - (u / .115) ** 2, 0, 1)) * e)
    return h * .8


def star(X, Y):             # eight-pointed star: two squares
    q = .29; a = np.maximum(abs(X), abs(Y)); b = (abs(X) + abs(Y)) / math.sqrt(2); d = np.minimum(a, b)
    return np.maximum(groove(abs(d - q), .032), groove(np.hypot(X, Y), .1))


def bird(X, Y):             # a sparrow that crossed the drying yard
    h = 0
    for x, y, r in ((-.62, -.18, .3), (-.2, .12, .15), (.26, -.12, .35), (.68, .16, .2)):
        for a in (-.55, 0, .55, math.pi):
            L = .2 if a != math.pi else .11
            h = np.maximum(h, groove(seg(X, Y, x, y, x + L * math.cos(r + a), y + L * math.sin(r + a)), .021, .016))
    return h * .8


def kufic(X, Y):            # the studio's own name in square kufic
    P = ["11111000", "01000001", "01010001", "01000001", "01111011"]
    c = .135; h = np.zeros_like(X); w, k = len(P[0]), len(P)
    for j, row in enumerate(P):
        for i, v in enumerate(row):
            if v == '1':
                h = np.maximum(h, groove(np.maximum(abs(X - (i - w / 2 + .5) * c), abs(Y - (k / 2 - .5 - j) * c)), c / 2 + .002, .008))
    return h


def waves(X, Y):
    u = Y - .1 * np.sin(X * 4.2); return groove(abs((u + 10) % .19 - .095), .032) * (abs(X) < .92) * (abs(Y) < .4)


def ring(X, Y):
    r = np.hypot(X, Y); t = np.arctan2(Y, X)
    return np.maximum.reduce([groove(abs(r - .36), .026), groove(abs(r - .13), .022), groove(abs((t * 6 / math.pi) % 1 - .5) * r * .52, .018) * (r > .17) * (r < .32)])


def brick(fn, m, seed, chip=1):
    nx, ny = 460, 220
    x = np.linspace(-W / 2, W / 2, nx); y = np.linspace(-D / 2, D / 2, ny); X, Y = np.meshgrid(x, y, indexing='ij')
    e = np.minimum(np.minimum(X + W / 2, W / 2 - X), np.minimum(Y + D / 2, D / 2 - Y))
    n = np.array([[noise.fractal(Vector((a * 2.2 + seed, b * 2.2, seed)), 1, 2, 6) for b in y] for a in x])
    ed = np.clip(e / (.05 + .05 * chip * np.clip(n + .2, 0, 1)), 0, 1)
    Z = H - .075 * fn(X, Y) + .012 * n - .07 * (1 - np.sqrt(1 - (1 - ed) ** 2))
    V = np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(); F = [(i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1) for i in range(nx - 1) for j in range(ny - 1)]
    rim = [i * ny for i in range(nx)] + [(nx - 1) * ny + j for j in range(1, ny)] + [i * ny + ny - 1 for i in range(nx - 2, -1, -1)] + [j for j in range(ny - 2, 0, -1)]
    k = len(V); m0 = len(rim)
    for q in range(1, 9):
        for r in rim:
            a, b, c = V[r]; t = q / 8; g = .012 * noise.noise(Vector((a * 6, b * 6, t * 4 + seed)))
            V.append((a * (1 + g), b * (1 + g * 2), c * (1 - t) + .02 * t))
    for q in range(8):
        for i in range(m0):
            j = (i + 1) % m0; p0 = rim if q == 0 else [k + (q - 1) * m0 + u for u in range(m0)]
            F.append((p0[i], k + q * m0 + i, k + q * m0 + j, p0[j]))
    return mesh('b', V, F, m)


SET = [(kufic, ('#cbb08a', '#b8966c', 0)), (star, ('#1f48e0', '#1a37b4', 1)), (fingers, ('#a9694a', '#8a4f38', 0)), (bird, ('#d8c6a6', '#c2a982', 0)), (waves, ('#4a3a36', '#6b4c40', 0)), (ring, ('#b98a62', '#a3714c', 0))]
for i, (fn, (a, b, g)) in enumerate(SET, 1):
    if not wanted('stamp-%d' % i): continue
    reset(900, 620, 110, transparent=True, exposure=.1)
    world('#dfe6ea', .55)
    o = brick(fn, clay(a, b, g), i * 3.7); o.rotation_euler = (0, 0, math.radians((-14, 9, -7, 12, -10, 7)[i - 1]))
    c = box('c', (20, 20, .1), (0, 0, -.05), mat('c', '#e6e9e8', 1)); c.is_shadow_catcher = True
    sun(38, 152, 4.2, '#fff1dc', 1.2); area((3, -3, 3), (0, 0, 0), 3, 50, '#e4ecff')
    camera((0, -3.7, 3.8), (0, -.09, .16), 59)
    render('stamp-%d' % i)
