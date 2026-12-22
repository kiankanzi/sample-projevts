"""Sepidar: a molar cut open at five stages of decay, and the things on the dentist's tray.
Names: cut-0 ... cut-4, molar, implant, brush, mirror"""
from kit import *
import numpy as np, bmesh
from mathutils import Quaternion
from PIL import Image, ImageDraw, ImageFilter
from sepidar_mouth import tooth, enamel

ROOTS = [[(-.24, -.1), (-.36, -.7), (-.4, -1.2), (-.3, -1.72)], [(.24, -.1), (.36, -.7), (.42, -1.2), (.36, -1.62)]]
CAV = [None, None, ((.36, .74), .1), ((.33, .7), .24), ((.36, .6), .46)]


def molar(stage=0, detail=.022):
    parts = []
    def sup(cx, cy, cz, a, b, c, n=3.2):
        o = ball('p', None, 1, 5)
        for v in o.data.vertices:
            p = v.co.normalized(); k = (abs(p.x) ** n + abs(p.y) ** n + abs(p.z) ** n) ** (-1 / n); v.co = Vector((cx + p.x * k * a, cy + p.y * k * b, cz + p.z * k * c))
        parts.append(o)
    sup(0, 0, .36, .68, .62, .46); sup(0, 0, -.02, .53, .46, .32, 2.6)
    for x in (-.32, .33):
        for y in (-.28, .28): sup(x, y, .66, .29, .28, .27, 2.1)
    for R in ROOTS:
        for i in range(26):
            t = i / 25; q = np.array(R); s = 1 - t
            p = s ** 3 * q[0] + 3 * s * s * t * q[1] + 3 * s * t * t * q[2] + t ** 3 * q[3]; w = .27 * (1 - t) ** .75 + .065
            sup(p[0], 0, p[1], w * .95, w * 1.18, .12, 2)
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in parts: o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); o = parts[0]
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = detail
    m = o.modifiers.new('s', 'SMOOTH'); m.iterations = 22; m.factor = .5
    if CAV[stage]:
        (cx, cz), r = CAV[stage]; b = ball('cav', None, r, 5, .3 * r, 2.2, seed=stage); b.location = (cx, 0, cz + r * .25); bpy.context.view_layer.update()
        m = o.modifiers.new('b', 'BOOLEAN'); m.object = b; m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; b.hide_render = True; b.hide_viewport = False
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return o


def slicer(o, at, size=6):
    b = box('slice', (size, size, size), at, None); bpy.context.view_layer.update(); m = o.modifiers.new('b', 'BOOLEAN'); m.object = b; m.operation = 'DIFFERENCE'; m.solver = 'EXACT'
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me; bpy.data.objects.remove(b)


def sdf(poly_segs, X, Z):
    D = np.full(X.shape, 9.0)
    for (x0, z0), (x1, z1) in poly_segs:
        vx, vz = x1 - x0, z1 - z0; L = vx * vx + vz * vz + 1e-12; t = np.clip(((X - x0) * vx + (Z - z0) * vz) / L, 0, 1); D = np.minimum(D, np.hypot(X - x0 - t * vx, Z - z0 - t * vz))
    return D


def mix(a, b, t): return a + (b - a) * np.clip(t, 0, 1)[..., None]
def col(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


X0, X1, Z0, Z1 = -1.5, 1.5, -2.3, 1.1


def grid(w=900):
    h = int(w * (Z1 - Z0) / (X1 - X0)); return np.meshgrid(np.linspace(X0, X1, w), np.linspace(Z1, Z0, h))


def curve(R, n=40):
    q = np.array(R); return [tuple((1 - t) ** 3 * q[0] + 3 * (1 - t) ** 2 * t * q[1] + 3 * (1 - t) * t * t * q[2] + t ** 3 * q[3]) for t in np.linspace(0, 1, n)]


def section(segs, stage, path):
    X, Z = grid(); D = sdf(segs, X, Z); rng = np.random.default_rng(4)
    n = lambda f, s=0: np.sin(X * f + s) * np.sin(Z * f * 1.1 + 2 * s) * .5 + np.sin(X * f * 2.3 + 1 + s) * np.sin(Z * f * 2.1 + s) * .25
    # pulp: a chamber with two horns and a canal down each root
    P = np.hypot(X / .27, (Z - .12) / .13) - 1; P = P * .13
    for a, b in (((-.17, .15), (-.24, .36)), ((.17, .15), (.23, .37))):
        vx, vz = b[0] - a[0], b[1] - a[1]; t = np.clip(((X - a[0]) * vx + (Z - a[1]) * vz) / (vx * vx + vz * vz), 0, 1); P = np.minimum(P, np.hypot(X - a[0] - t * vx, Z - a[1] - t * vz) - (.075 - .05 * t))
    canals = np.full(X.shape, 9.0)
    for R in ROOTS:
        c = [(R[0][0] * .7, .08)] + curve(R)[4:-1]
        for i in range(len(c) - 1):
            w = .055 * (1 - i / len(c)) + .014; canals = np.minimum(canals, sdf([(c[i], c[i + 1])], X, Z) - w)
    P = np.minimum(P, canals)
    img = np.tile(col('#f2d49b'), X.shape + (1,)); ang = np.arctan2(Z - .1, X)
    img = mix(img, col('#e6bd78'), .35 * (.5 + .5 * np.sin(ang * 150 + n(3) * 2)) * sm(.0, .3, P)); img = mix(img, col('#fbe6bd'), sm(.28, .05, D) * .6)
    th = .17 * sm(-.12, .28, Z) + .05 * sm(.4, .8, Z); en = sm(.012, -.004, D - th) * (Z > -.12)
    img = mix(img, col('#ffffff') - np.abs(np.sin(ang * 90))[..., None] * 9, en); img = mix(img, col('#e8b46a'), sm(.012, 0, abs(D - th)) * (Z > -.1) * .6)
    sore = (0, 0, .25, .85, 1)[stage]
    img = mix(img, col('#c65a5c'), sm(.03, 0, abs(P)) * .55); img = mix(img, mix(np.tile(col('#f08d90'), X.shape + (1,)), col('#d51f35'), np.full(X.shape, sore)), sm(.006, -.006, P))
    for k, (c0, off) in enumerate((('#c3203a', -.018), ('#3b55c4', .018), ('#f6d35b', 0))):
        for R in ROOTS:
            c = [(R[0][0] * .3, .2), (R[0][0] * .7, .06)] + curve(R)[4:-3]; d = sdf([((c[i][0] + off, c[i][1]), (c[i + 1][0] + off, c[i + 1][1])) for i in range(len(c) - 1)], X, Z); img = mix(img, col(c0), sm(.009, .003, d) * (P < 0))
    if stage:
        (cx, cz), r = CAV[stage] or ((.36, .8), .1); q = np.hypot(X - cx, Z - cz - r * .25) + .03 * n(17) + .018 * n(41, 1); reach = (0, .16, .1, .2, .17)[stage]
        deep = q - r if CAV[stage] else q - .02
        img = mix(img, col('#b98142'), sm(reach + .16, .02, deep) * .8); img = mix(img, col('#5a3118'), sm(reach, .0, deep)); img = mix(img, col('#25120b'), sm(reach * .45, 0, deep))
    if stage == 4:
        for R in ROOTS[1:]: img = mix(img, col('#5e1a22'), sm(.01, -.01, P) * .7)
    Image.fromarray(np.clip(img, 0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(.6)).save(path)


def bone(stage, path):
    X, Z = grid(); rng = np.random.default_rng(8); img = np.tile(col('#f4e3c8'), X.shape + (1,))
    f = np.zeros(X.shape)
    for _ in range(620):
        cx, cz, r = rng.uniform(X0, X1), rng.uniform(Z0, -.55), rng.uniform(.012, .05); f = np.maximum(f, sm(r, r * .5, np.hypot((X - cx), (Z - cz) * 1.2)))
    img = mix(img, col('#dcae86'), f * .8 * sm(-.5, -.7, Z)); img = mix(img, col('#ef8f93'), sm(-.47, -.44, Z)); img = mix(img, col('#d9797f'), sm(.03, 0, abs(Z + .455)) * .8)
    # the membrane that holds each root
    for R in ROOTS:
        c = curve(R)
        for i in range(len(c) - 1):
            w = .27 * (1 - i / 40) ** .75 + .1; img = mix(img, col('#e58a7d'), sm(.01, -.01, sdf([(c[i], c[i + 1])], X, Z) - w))
    if stage >= 3:
        (cx, cz), r = ((.38, -1.68), .1) if stage == 3 else ((.38, -1.72), .3); q = np.hypot(X - cx, (Z - cz) * 1.15); img = mix(img, col('#d8303f'), sm(r + .14, r, q)); img = mix(img, col('#f5dc7a'), sm(r, r * .55, q) if stage == 4 else np.zeros(X.shape))
    Image.fromarray(np.clip(img, 0, 255).astype('uint8')).save(path)


def picmat(name, path, rough=.3, coat=.4):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); im = N.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(path); im.extension = 'EXTEND'
    mp.inputs['Rotation'].default_value = (math.radians(-90), 0, 0)
    sx = N.new('ShaderNodeSeparateXYZ'); cb = N.new('ShaderNodeCombineXYZ'); L.new(tc.outputs['Object'], sx.inputs[0])
    for i, (o, lo, hi) in enumerate(((0, X0, X1), (2, Z0, Z1))):
        r = N.new('ShaderNodeMapRange'); r.inputs[1].default_value = lo; r.inputs[2].default_value = hi; L.new(sx.outputs[o], r.inputs[0]); L.new(r.outputs[0], cb.inputs[i])
    L.new(cb.outputs[0], im.inputs[0]); b = N['Principled BSDF']; L.new(im.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat
    return m


def studio(w, h, samples=64, ground=True, power=1.0):
    reset(w, h, samples, transparent=True, exposure=.05); world('#fff3f0', .7)
    area((-4.5, -5, 6), (0, 0, 0), 4.5, 520 * power, '#fffaf2'); area((5, -3, 3), (0, 0, 0), 4, 190 * power, '#ffdfe2'); area((0, 5, 4), (0, 0, 0), 3, 190 * power, '#e6fff4')


def cut(stage):
    studio(1300, 1400)
    o = molar(stage); slicer(o, (0, -3, 0)); me = o.data; idx = [int(abs(p.center.y) < 2e-3 and p.normal.y < -.98) for p in me.polygons]; own = [0] * len(me.edges); cnt = {}
    for p, k in zip(me.polygons, idx):
        p.use_smooth = not k
        for e in p.edge_keys: cnt.setdefault(e, []).append(k)
    segs = [tuple((me.vertices[v].co.x, me.vertices[v].co.z) for v in e) for e, k in cnt.items() if sorted(k) == [0, 1]]
    tmp = os.path.join(OUT, 'tex-%d.png' % stage); section(segs, stage, tmp); o.data.materials.clear(); en = enamel()
    r = [n for n in en.node_tree.nodes if n.type == 'VALTORGB'][0]; r.color_ramp.elements[0].position = .0; r.color_ramp.elements[1].position = .3
    if stage > 1:            # the hole itself is brown inside
        (cx, cz), rr = CAV[stage]; nt = en.node_tree; N, L = nt.nodes, nt.links; tc = N.new('ShaderNodeTexCoord'); v = N.new('ShaderNodeVectorMath'); v.operation = 'DISTANCE'; v.inputs[1].default_value = (cx, 0, cz + rr * .25)
        q = N.new('ShaderNodeValToRGB'); q.color_ramp.elements[0].position = rr * 1.12; q.color_ramp.elements[0].color = (*lin('#3a1d10'), 1); q.color_ramp.elements[1].position = rr * 1.5; q.color_ramp.elements[1].color = (1, 1, 1, 1)
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; L.new(tc.outputs['Object'], v.inputs[0]); L.new(v.outputs['Value'], q.inputs[0]); L.new(r.outputs[0], mx.inputs[6]); L.new(q.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], N['Principled BSDF'].inputs['Base Color'])
    o.data.materials.append(en); o.data.materials.append(picmat('sec', tmp)); o.data.polygons.foreach_set('material_index', idx); o.data.update()
    t2 = os.path.join(OUT, 'bone-%d.png' % stage); bone(stage, t2)
    b = box('bone', (2.7, 1.1, 1.75), (0, .556, -1.33), None, .1, seg=8); b.data.materials.append(picmat('bn', t2, .5, .1))
    for a in b.material_slots[0].material.node_tree.nodes:
        if a.type == 'TEX_COORD':
            nt = b.material_slots[0].material.node_tree; geo = nt.nodes.new('ShaderNodeNewGeometry'); sx = [n for n in nt.nodes if n.type == 'SEPXYZ'][0]; nt.links.new(geo.outputs['Position'], sx.inputs[0])
    gm = mat('gum', '#ee8c92', .24, sss=.35, sss_r=(1, .35, .3), sss_s=.15, coat=.6, bump=.1, bscale=5)
    box('gum', (2.76, 1.16, .5), (0, .592, -.29), gm, .2, seg=10)
    c = box('sc', (30, 30, .1), (0, 0, -2.27), mat('c', '#ffffff', 1)); c.is_shadow_catcher = True
    camera((1.15, -7.4, 1.35), (.03, .2, -.62), 62); render('cut-%d' % stage)


def whole():
    studio(1000, 1300); o = molar(0); o.data.materials.append(enamel()); r = [n for n in o.data.materials[0].node_tree.nodes if n.type == 'VALTORGB'][0]; r.color_ramp.elements[0].position = 0; r.color_ramp.elements[1].position = .35
    o.rotation_euler = (math.radians(12), math.radians(-14), math.radians(24)); camera((0, -7, .7), (0, 0, -.42), 66); render('molar')


def implant():
    studio(900, 1500, power=1.15); ti = mat('ti', '#c9ced6', .24, metal=1, bump=.03, bscale=60); V, F = [], []; n, k = 110, 420
    for j in range(k + 1):
        z = -2.0 * j / k; r0 = .3 * (1 - .42 * (j / k) ** 1.7) * (1 if j < k * .96 else math.sqrt(max(0, 1 - ((j / k - .96) / .04) ** 2)) * .6 + .4)
        for i in range(n):
            a = 2 * math.pi * i / n; ph = (-z / .17 + i / n) % 1; th = max(0, 1 - abs(ph - .5) / .34) ** .8 * .085 * min(1, j / 40, (k - j) / 25); V.append(((r0 + th) * math.cos(a), (r0 + th) * math.sin(a), z))
    for j in range(k):
        for i in range(n): e = (i + 1) % n; F.append((j * n + i, (j + 1) * n + i, (j + 1) * n + e, j * n + e))
    F.append(tuple(range(n))); sc = mesh('screw', V, F, ti); sc.location.z = -.15
    lathe('col', [(0, 0), (.34, 0), (.36, .05), (.34, .12), (0, .12)], ti, 90).location.z = -.16
    ab = lathe('ab', [(0, 0), (.1, 0), (.13, .28), (.31, .42), (.33, .52), (.24, .62), (.19, 1.05), (.16, 1.1), (0, 1.1)], mat('gold', '#e6bb6a', .22, metal=1), 90); ab.location.z = .22
    c = molar(0); slicer(c, (0, 0, -3.12)); c.data.materials.append(enamel()); c.location.z = 1.72; c.scale = (1.05, 1.05, 1.1)
    for q in c.data.polygons: q.use_smooth = abs(q.normal.z + 1) > .01
    e = bpy.data.objects.new('e', None); link(e)
    for o in bpy.data.objects:
        if o.type == 'MESH': o.parent = e
    e.rotation_euler = (math.radians(14), math.radians(13), 0); camera((0, -10.6, 1.2), (.05, 0, .32), 66)
    parts = dict(a=[sc, bpy.data.objects['col']], b=[ab], c=[c])
    for k in parts:
        for j, os_ in parts.items():
            for q in os_: q.visible_camera = j == k
        render('implant-' + k)


def brush():
    studio(1500, 900); body = mat('bd', '#f0644f', .2, coat=.8, sss=.1); wh = mat('wh', '#fffdf8', .3, coat=.4); mint = mat('mn', '#8fdcb9', .35, sss=.2)
    pts = [(-3.6, 0, -.1), (-2.6, 0, .03), (-1.4, 0, .1), (-.3, 0, -.02), (.6, 0, .02), (1.2, 0, .05)]
    h = tube('hd', pts, .17, body, res=12, taper=lambda t: (1.15 + .35 * math.sin(t * 5)) * (1 - .5 * t)); h.scale = (1, 1.5, 1)
    box('head', (1.45, .56, .16), (1.72, 0, .06), body, .08, seg=8)
    b = lathe('br', [(0, 0), (.05, 0), (.052, .5), (.03, .53), (0, .53)], wh, 14); b2 = lathe('br2', [(0, 0), (.05, 0), (.052, .46), (.03, .49), (0, .49)], mint, 14)
    for i in range(11):
        for j in range(5): dup(b if j in (0, 4) or i in (0, 10) else b2, (1.12 + i * .12, -.2 + j * .1, .13), (random.uniform(-.03, .03), random.uniform(-.03, .03), 0))
    hide(b); hide(b2)
    for k, m in enumerate((mat('p1', '#fffdf8', .2, sss=.4, coat=.8), mat('p2', '#f6b8b4', .2, sss=.4, coat=.8), mat('p3', '#8fdcb9', .2, sss=.4, coat=.8))):
        pp = [(1.1 + 1.12 * t + .0, .11 * math.cos(t * 13 + k * 2.09) * (1 - .3 * t), .78 + .11 * math.sin(t * 13 + k * 2.09) + .1 * math.sin(t * 3.1) + (.34 * max(0, t - .86) / .14)) for t in np.linspace(0, 1, 46)]
        tube('ps', pp, .115, m, res=10, taper=lambda t: min(1, .45 + t * 6) * (1 if t < .86 else max(.08, 1 - (t - .86) / .15)))
    c = box('sc', (30, 30, .1), (0, 0, -.35), mat('c', '#ffffff', 1)); c.is_shadow_catcher = True
    camera((1.4, -8.6, 3.6), (-.55, 0, .1), 48); render('brush')


def mirror():
    studio(1000, 1000); ti = mat('ti', '#d3d8de', .16, metal=1); gl = mat('mir', '#ffffff', .02, metal=1); co = mat('co', '#bfe8d2', .3, coat=.6, sss=.1)
    d = lathe('rim', [(.0, -.05), (.95, -.05), (1.02, 0), (1.0, .07), (.94, .08), (.93, .05), (0, .05)], mat('rim', '#e9eef2', .5, metal=.3, coat=.3), 140); g = lathe('gl', [(0, .056), (.93, .056)], gl, 120)
    n = tube('neck', [(0, -.98, 0), (0, -1.35, -.06), (0, -1.75, -.22), (0, -2.3, -.32)], .055, ti, res=10); a = tube('grip', [(0, -2.25, -.31), (0, -3.2, -.46), (0, -4.6, -.7)], .15, co, res=14)
    e = bpy.data.objects.new('e', None); link(e)
    for o in (d, g, n, a): o.parent = e
    e.rotation_euler = (math.radians(56), math.radians(6), math.radians(-20)); e.location = (-.2, .3, -.55); bpy.context.view_layer.update()
    for l in bpy.data.objects:
        if l.type == 'LIGHT': l.visible_glossy = False
    cam = Vector((0, -9, 1.0)); c = e.matrix_world @ Vector((0, 0, .06)); nrm = (e.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized(); v = (c - cam).normalized(); out = v - 2 * v.dot(nrm) * nrm
    t = molar(0); t.data.materials.append(enamel()); r = [n for n in t.data.materials[0].node_tree.nodes if n.type == 'VALTORGB'][0]; r.color_ramp.elements[0].position = 0; r.color_ramp.elements[1].position = .35
    t.location = c + out * 2.0; t.rotation_mode = 'QUATERNION'; t.rotation_quaternion = (-out).to_track_quat('Z', 'Y') @ Quaternion((0, 0, 1), 1.55)
    camera(cam, (.05, 0, .1), 50); render('mirror')


if __name__ == '__main__':
    for i in range(5):
        if wanted('cut-%d' % i): cut(i)
    for n, f in (('molar', whole), ('implant-a', implant), ('brush', brush), ('mirror', mirror)):
        if wanted(n): f()
