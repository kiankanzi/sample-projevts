"""Shared helpers for every scene. Run scenes with a Python that has `bpy` installed."""
import bpy, math, random, os, sys
from mathutils import Vector, Matrix, noise, Euler

OUT = os.environ.get('RENDER_OUT', os.path.join(os.path.dirname(__file__), '..', '..', '.renders'))
Q = float(os.environ.get('RENDER_Q', '1'))      # resolution multiplier for fast previews
S = int(os.environ.get('RENDER_SAMPLES', '0'))  # sample override


def reset(w, h, samples=128, transparent=False, view='Khronos PBR Neutral', exposure=0.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    s.cycles.samples = S or samples
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 10
    s.cycles.sample_clamp_indirect = 8
    s.render.resolution_x = int(w * Q)
    s.render.resolution_y = int(h * Q)
    s.render.film_transparent = transparent
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGBA' if transparent else 'RGB'
    s.view_settings.view_transform = view
    s.view_settings.exposure = exposure
    s.world = bpy.data.worlds.new('w')
    s.world.use_nodes = True
    return s


def world(color, strength=1.0):
    bg = bpy.context.scene.world.node_tree.nodes['Background']
    bg.inputs[0].default_value = (*lin(color), 1)
    bg.inputs[1].default_value = strength


def lin(c):
    if isinstance(c, str):
        c = c.lstrip('#')
        c = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)
    return tuple(c[:3])


def mat(name, color, rough=.5, metal=0, sss=0, sss_r=(1, .4, .2), sss_s=.05, coat=0, trans=0, ior=1.45,
        color2=None, nscale=6, bump=0, bscale=20, emit=0, sheen=0, detail=6, lo=.35, hi=.65, coords='Object'):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    i = b.inputs
    i['Base Color'].default_value = (*lin(color), 1)
    i['Roughness'].default_value = rough
    i['Metallic'].default_value = metal
    i['Subsurface Weight'].default_value = sss
    i['Subsurface Radius'].default_value = sss_r
    i['Subsurface Scale'].default_value = sss_s
    i['Coat Weight'].default_value = coat
    i['Coat Roughness'].default_value = .05
    i['Transmission Weight'].default_value = trans
    i['IOR'].default_value = ior
    i['Sheen Weight'].default_value = sheen
    if emit:
        i['Emission Color'].default_value = (*lin(color), 1)
        i['Emission Strength'].default_value = emit
    tc = nt.nodes.new('ShaderNodeTexCoord')
    if color2:
        n = nt.nodes.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = nscale
        n.inputs['Detail'].default_value = detail
        r = nt.nodes.new('ShaderNodeValToRGB')
        r.color_ramp.elements[0].position = lo
        r.color_ramp.elements[1].position = hi
        r.color_ramp.elements[0].color = (*lin(color), 1)
        r.color_ramp.elements[1].color = (*lin(color2), 1)
        nt.links.new(tc.outputs[coords], n.inputs['Vector'])
        nt.links.new(n.outputs[0], r.inputs[0])
        nt.links.new(r.outputs[0], i['Base Color'])
    if bump:
        n2 = nt.nodes.new('ShaderNodeTexNoise')
        n2.inputs['Scale'].default_value = bscale
        n2.inputs['Detail'].default_value = 8
        bp = nt.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = bump
        bp.inputs['Distance'].default_value = .05
        nt.links.new(tc.outputs[coords], n2.inputs['Vector'])
        nt.links.new(n2.outputs[0], bp.inputs['Height'])
        nt.links.new(bp.outputs[0], i['Normal'])
    return m


def link(o, m=None):
    bpy.context.scene.collection.objects.link(o)
    if m:
        o.data.materials.append(m)
    return o


def mesh(name, verts, faces, m=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    if smooth:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return link(bpy.data.objects.new(name, me), m)


def lathe(name, prof, m=None, seg=160, wobble=0, seed=0):
    """Revolve (r, z) points round Z."""
    v, f = [], []
    n = len(prof)
    for s in range(seg):
        a = 2 * math.pi * s / seg
        for r, z in prof:
            k = 1 + wobble * noise.noise(Vector((math.cos(a) * 1.3 + seed, math.sin(a) * 1.3, z * 2)))
            v.append((r * k * math.cos(a), r * k * math.sin(a), z))
    for s in range(seg):
        t = (s + 1) % seg
        for j in range(n - 1):
            f.append((s * n + j, t * n + j, t * n + j + 1, s * n + j + 1))
    return mesh(name, v, f, m)


def ball(name, m=None, r=1, sub=3, disp=0, dscale=1.5, scale=(1, 1, 1), seed=0, octs=3):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r)
    o = bpy.context.object
    o.name = name
    for v in o.data.vertices:
        p = v.co.copy()
        if disp:
            d = noise.fractal(p.normalized() * dscale + Vector((seed, seed * 2.1, 0)), 1, 2, octs)
            p += p.normalized() * d * disp
        v.co = Vector((p.x * scale[0], p.y * scale[1], p.z * scale[2]))
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    if m:
        o.data.materials.append(m)
    return o


def box(name, size, loc=(0, 0, 0), m=None, bevel=0, rot=(0, 0, 0), seg=3):
    x, y, z = [d / 2 for d in size]
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = mesh(name, v, f, m, smooth=False)
    o.location = loc
    o.rotation_euler = rot
    if bevel:
        b = o.modifiers.new('b', 'BEVEL')
        b.width = bevel
        b.segments = seg
        o.data.polygons.foreach_set('use_smooth', [True] * 6)
    return o


def dup(o, loc, rot=(0, 0, 0), sc=1):
    n = o.copy()
    n.location = loc
    n.rotation_euler = rot
    n.scale = (sc, sc, sc) if isinstance(sc, (int, float)) else sc
    bpy.context.scene.collection.objects.link(n)
    return n


def hide(o):
    o.hide_render = True
    o.location.z -= 500
    return o


def tube(name, pts, r, m=None, cyclic=False, res=4, taper=None):
    c = bpy.data.curves.new(name, 'CURVE')
    c.dimensions = '3D'
    c.bevel_depth = r
    c.bevel_resolution = res
    s = c.splines.new('NURBS')
    s.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        s.points[i].co = (*p, 1)
        if taper:
            s.points[i].radius = taper(i / (len(pts) - 1))
    s.use_endpoint_u = True
    s.order_u = 4
    s.use_cyclic_u = cyclic
    return link(bpy.data.objects.new(name, c), m)


def plate2d(name, outer, holes, depth, m=None, bevel=0):
    """Extruded flat shape with holes. Points are (x, z); the slab faces -Y. Returns the object."""
    c = bpy.data.curves.new(name, 'CURVE')
    c.dimensions = '2D'
    c.fill_mode = 'BOTH'
    c.extrude = depth / 2
    c.bevel_depth = bevel
    for ring in [outer] + holes:
        s = c.splines.new('POLY')
        s.points.add(len(ring) - 1)
        for i, (x, z) in enumerate(ring):
            s.points[i].co = (x, z, 0, 1)
        s.use_cyclic_u = True
    o = link(bpy.data.objects.new(name, c), m)
    o.rotation_euler = (math.pi / 2, 0, 0)
    return o


def arch(cx, w, base, spring, rise, n=22):
    """Persian keel arch as (x, z) points: a shoulder arc, then an almost straight run to the point."""
    h = w / 2
    r = .52 * h
    lo, hi = .05, math.pi / 2 - .01
    for _ in range(50):
        f = (lo + hi) / 2
        z = r * math.sin(f) + (h - r + r * math.cos(f)) / math.tan(f)
        lo, hi = (f, hi) if z > rise else (lo, f)
    pts = [(cx - h, base)]
    for i in range(n + 1):
        t = f * i / n
        pts.append((cx - h + r - r * math.cos(t), spring + r * math.sin(t)))
    x0, z0 = pts[-1]
    for i in range(1, 9):
        t = i / 8
        pts.append((x0 + (cx - x0) * t, z0 + (spring + rise - z0) * t + .035 * h * math.sin(math.pi * t)))
    return pts + [(2 * cx - x, z) for x, z in reversed(pts[:-1])]


def area(loc, target, size, power, color='#ffffff', sizey=None):
    l = bpy.data.lights.new('a', 'AREA')
    l.energy = power
    l.size = size
    if sizey:
        l.shape = 'RECTANGLE'
        l.size_y = sizey
    l.color = lin(color)
    o = bpy.data.objects.new('a', l)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.collection.objects.link(o)
    return o


def point(loc, power, color='#ffb866', r=.05):
    l = bpy.data.lights.new('p', 'POINT')
    l.energy = power
    l.color = lin(color)
    l.shadow_soft_size = r
    o = bpy.data.objects.new('p', l)
    o.location = loc
    bpy.context.scene.collection.objects.link(o)
    return o


def sun(elev, azim, power=4, color='#ffffff', angle=.6):
    l = bpy.data.lights.new('s', 'SUN')
    l.energy = power
    l.color = lin(color)
    l.angle = math.radians(angle)
    o = bpy.data.objects.new('s', l)
    e, a = math.radians(elev), math.radians(azim)
    d = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    bpy.context.scene.collection.objects.link(o)
    return o


def camera(loc, target, lens=50, ortho=None, fstop=None, focus=None, shift=(0, 0)):
    c = bpy.data.cameras.new('c')
    c.lens = lens
    c.shift_x, c.shift_y = shift
    if ortho:
        c.type = 'ORTHO'
        c.ortho_scale = ortho
    o = bpy.data.objects.new('c', c)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if fstop:
        c.dof.use_dof = True
        c.dof.aperture_fstop = fstop
        c.dof.focus_distance = (Vector(focus or target) - Vector(loc)).length
    bpy.context.scene.collection.objects.link(o)
    bpy.context.scene.camera = o
    return o


def render(name):
    os.makedirs(OUT, exist_ok=True)
    bpy.context.scene.render.filepath = os.path.abspath(os.path.join(OUT, name + '.png'))
    bpy.ops.render.render(write_still=True)
    print('DONE', name, flush=True)


def wanted(name):
    a = sys.argv[1:]
    return not a or name in a
