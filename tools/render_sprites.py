"""KränktLuftRum sprite renderer (Blender 5.x, headless, Eevee).

Run (all sprites, then post-process with PIL):
  "C:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe" -b --factory-startup -P render_sprites.py -- [job names ...]
  python post_sprites.py

Writes raw 1024px renders to tools/raw/<name>.png and tools/raw/<name>.json (camera meta); post_sprites.py trims/scales
them into art/sprites. Nose/front always points to the top of the image (camera is rolled, not the model).
"""
import bpy, bmesh, sys, os, math, json, mathutils
from mathutils import Vector

SRC = "C:/Users/birka/Desktop/saker/Kränktluftrum/"
BLEND = "C:/Users/birka/Downloads/Kränkt.blend"
RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw") + "/"
os.makedirs(RAW, exist_ok=True)
RES = 1024
JOBS = {}


def job(f):
    JOBS[f.__name__] = f
    return f


# ---------------------------------------------------------------- scene / material helpers
def lin(h):
    f = lambda x: x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4
    return (f((h >> 16 & 255) / 255), f((h >> 8 & 255) / 255), f((h & 255) / 255), 1.0)


def fresh(blend=False):
    if blend:
        bpy.ops.wm.open_mainfile(filepath=BLEND)
        for o in list(bpy.data.objects):
            if o.type in ('LIGHT', 'CAMERA'):
                bpy.data.objects.remove(o)
        for c in bpy.data.collections:
            c.hide_render = False; c.hide_viewport = False
        def _vis(lc):
            lc.hide_viewport = False; lc.exclude = False
            for ch in lc.children: _vis(ch)
        _vis(bpy.context.view_layer.layer_collection)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    try:
        sc.render.engine = 'BLENDER_EEVEE'
    except TypeError:
        sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = RES
    sc.render.image_settings.color_mode = 'RGBA'
    sc.view_settings.view_transform = 'Standard'
    sc.eevee.taa_render_samples = 48
    w = bpy.data.worlds.new("w"); w.use_nodes = True; sc.world = w
    bg = w.node_tree.nodes['Background']
    bg.inputs[0].default_value = (0.8, 0.85, 0.95, 1); bg.inputs[1].default_value = 0.6
    return sc


def M(name, col, rough=.55, metal=0.0, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin(col) if isinstance(col, int) else col
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit is not None:
        b.inputs['Emission Color'].default_value = lin(emit); b.inputs['Emission Strength'].default_value = 3.0
    return m


def _nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes['Principled BSDF']


def camo(name, cols, scale=.06, tex=None, gain=1.0, rough=.6, seed=0, redkeep=False, redzones=(), thr=(0.45, 0.62)):
    """3-tone blotch camo on object coords, optionally multiplied by the luminance of a BaseMap (panel lines, glass)."""
    m, n, l, b = _nodes(name)
    tc = n.new('ShaderNodeTexCoord'); nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = scale * 10 if scale < 1 else scale
    nz.inputs['Detail'].default_value = 2.0
    mp = n.new('ShaderNodeMapping'); mp.inputs['Location'].default_value = (seed * 7.3, seed * 3.1, 0)
    l.new(tc.outputs['Object'], mp.inputs['Vector']); l.new(mp.outputs['Vector'], nz.inputs['Vector'])
    cr = n.new('ShaderNodeValToRGB'); cr.color_ramp.interpolation = 'CONSTANT'
    cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[0].color = lin(cols[0])
    e = cr.color_ramp.elements.new(thr[0]); e.color = lin(cols[1])
    e = cr.color_ramp.elements.new(thr[1]); e.color = lin(cols[2])
    l.new(nz.outputs['Fac'], cr.inputs['Fac'])
    out = cr.outputs['Color']
    if tex:
        it = n.new('ShaderNodeTexImage'); it.image = bpy.data.images.load(tex)
        bw = n.new('ShaderNodeRGBToBW'); l.new(it.outputs['Color'], bw.inputs['Color'])
        mr = n.new('ShaderNodeMapRange'); mr.clamp = True
        mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.5
        mr.inputs['To Min'].default_value = 0.35; mr.inputs['To Max'].default_value = 1.15 * gain
        l.new(bw.outputs['Val'], mr.inputs['Value'])
        mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
        mx.inputs['Factor'].default_value = 1.0
        l.new(out, mx.inputs['A']); l.new(mr.outputs['Result'], mx.inputs['B']); out = mx.outputs['Result']
        if redkeep:  # keep strongly red texels of the BaseMap as red accent
            sp = n.new('ShaderNodeSeparateColor'); l.new(it.outputs['Color'], sp.inputs['Color'])
            sb = n.new('ShaderNodeMath'); sb.operation = 'MULTIPLY_ADD'; l.new(sp.outputs['Green'], sb.inputs[0]); sb.inputs[1].default_value = -2.5
            ad = n.new('ShaderNodeMath'); ad.operation = 'ADD'; l.new(sp.outputs['Red'], ad.inputs[0]); l.new(sb.outputs[0], ad.inputs[1])
            mk = n.new('ShaderNodeMapRange'); mk.inputs['From Min'].default_value = 0.12; mk.inputs['From Max'].default_value = 0.2
            l.new(ad.outputs[0], mk.inputs['Value'])
            m2 = n.new('ShaderNodeMix'); m2.data_type = 'RGBA'; m2.inputs['B'].default_value = lin(0xc0281f)
            l.new(mk.outputs['Result'], m2.inputs['Factor']); l.new(out, m2.inputs['A']); out = m2.outputs['Result']
    for ax, lo, hi in redzones:  # red accent where Generated[ax] in lo..hi
        g = n.new('ShaderNodeTexCoord'); sp2 = n.new('ShaderNodeSeparateXYZ'); l.new(g.outputs['Generated'], sp2.inputs['Vector'])
        mk = n.new('ShaderNodeValToRGB'); mk.color_ramp.interpolation = 'CONSTANT'
        mk.color_ramp.elements[0].color = (0, 0, 0, 1)
        e = mk.color_ramp.elements.new(lo); e.color = (1, 1, 1, 1)
        e = mk.color_ramp.elements.new(hi); e.color = (0, 0, 0, 1)
        l.new(sp2.outputs[['X', 'Y', 'Z'][ax]], mk.inputs['Fac'])
        m2 = n.new('ShaderNodeMix'); m2.data_type = 'RGBA'; m2.inputs['B'].default_value = lin(0xc0281f)
        l.new(mk.outputs['Color'], m2.inputs['Factor']); l.new(out, m2.inputs['A']); out = m2.outputs['Result']
    l.new(out, b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    return m


def texmat(name, path, gain=1.0, sat=1.0, rough=.6, img=None):
    m, n, l, b = _nodes(name)
    it = n.new('ShaderNodeTexImage'); it.image = img or bpy.data.images.load(path)
    hs = n.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = sat; hs.inputs['Value'].default_value = gain
    l.new(it.outputs['Color'], hs.inputs['Color']); l.new(hs.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    return m


def zmat(name, roof, wall, thresh=0.3, rough=.7):
    """roof colour on upward-facing faces, wall colour elsewhere (world normal z)."""
    m, n, l, b = _nodes(name)
    g = n.new('ShaderNodeNewGeometry'); sp = n.new('ShaderNodeSeparateXYZ')
    l.new(g.outputs['Normal'], sp.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'
    ramp.color_ramp.elements[0].color = lin(wall)
    e = ramp.color_ramp.elements[1]; e.position = thresh; e.color = lin(roof)
    l.new(sp.outputs['Z'], ramp.inputs['Fac'])
    # roof-tile lines + mottling so surfaces do not read as flat colour
    tc = n.new('ShaderNodeTexCoord'); wv = n.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Y'
    wv.inputs['Scale'].default_value = 2.2; wv.inputs['Distortion'].default_value = 0.4
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.4; nz.inputs['Detail'].default_value = 4
    for t in (wv, nz): l.new(tc.outputs['Object'], t.inputs['Vector'])
    mr = n.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.8; mr.inputs['To Max'].default_value = 1.1
    l.new(nz.outputs['Fac'], mr.inputs['Value'])
    mr2 = n.new('ShaderNodeMapRange'); mr2.inputs['To Min'].default_value = 0.86; mr2.inputs['To Max'].default_value = 1.06
    l.new(wv.outputs['Fac'], mr2.inputs['Value'])
    m1 = n.new('ShaderNodeMix'); m1.data_type = 'RGBA'; m1.blend_type = 'MULTIPLY'; m1.inputs['Factor'].default_value = 1
    l.new(ramp.outputs['Color'], m1.inputs['A']); l.new(mr.outputs['Result'], m1.inputs['B'])
    m2 = n.new('ShaderNodeMix'); m2.data_type = 'RGBA'; m2.blend_type = 'MULTIPLY'; m2.inputs['Factor'].default_value = 1
    l.new(m1.outputs['Result'], m2.inputs['A']); l.new(mr2.outputs['Result'], m2.inputs['B'])
    l.new(m2.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    return m


def bands(name, c1, c2, axis=0, lo=0.0, hi=1.0, period=2.0, base=0x3a3d3f):
    """hazard band: c1/c2 diagonal stripes where object coord `axis` is within lo..hi, else base."""
    m, n, l, b = _nodes(name)
    tc = n.new('ShaderNodeTexCoord'); sp = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Generated'], sp.inputs['Vector'])
    wv = n.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'DIAGONAL'
    wv.inputs['Scale'].default_value = 1.0 / period; wv.inputs['Distortion'].default_value = 0
    l.new(tc.outputs['Generated'], wv.inputs['Vector'])
    st = n.new('ShaderNodeValToRGB'); st.color_ramp.interpolation = 'CONSTANT'
    st.color_ramp.elements[0].color = lin(c1); e = st.color_ramp.elements.new(0.5); e.color = lin(c2)
    l.new(wv.outputs['Fac'], st.inputs['Fac'])
    ax = sp.outputs[['X', 'Y', 'Z'][axis]]
    mk = n.new('ShaderNodeValToRGB'); mk.color_ramp.interpolation = 'CONSTANT'
    mk.color_ramp.elements[0].color = (0, 0, 0, 1)
    e = mk.color_ramp.elements.new(lo); e.color = (1, 1, 1, 1)
    e = mk.color_ramp.elements.new(hi); e.color = (0, 0, 0, 1)
    l.new(ax, mk.inputs['Fac'])
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    mx.inputs['A'].default_value = lin(base)
    l.new(mk.outputs['Color'], mx.inputs['Factor']); l.new(st.outputs['Color'], mx.inputs['B'])
    l.new(mx.outputs['Result'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .5
    return m


def setmat(o, m):
    o.data.materials.clear(); o.data.materials.append(m)


def smooth(o, on=True):
    for p in o.data.polygons:
        p.use_smooth = on


def link(o):
    bpy.context.scene.collection.objects.link(o); return o


def prism(name, pts, z0, z1, m):
    """extruded polygon (pts in xy, any winding)."""
    area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    if area < 0: pts = pts[::-1]
    n = len(pts)
    verts = [(x, y, z0) for x, y in pts] + [(x, y, z1) for x, y in pts]
    faces = [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); link(o); me.materials.append(m); return o


def box(name, loc, size, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.scale = (size[0] / 2, size[1] / 2, size[2] / 2); setmat(o, m); return o


def cyl(name, loc, r, depth, m, axis='Z', verts=28, r2=None):
    rot = {'Z': (0, 0, 0), 'Y': (math.pi / 2, 0, 0), 'X': (0, math.pi / 2, 0)}[axis]
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; setmat(o, m); smooth(o); return o


def ell(name, loc, rad, m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, location=loc)
    o = bpy.context.active_object; o.name = name; o.scale = rad; setmat(o, m); smooth(o); return o


def import_fbx(path, shade_flat=False):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=SRC + path)
    for o in [o for o in bpy.data.objects if o not in before and o.type in ('LIGHT', 'CAMERA')]:
        bpy.data.objects.remove(o)
    new = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
    if shade_flat:
        for o in new: smooth(o, False)
    return new


def bbox(objs):
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    return mn, mx


def decal(path, u, v, size, frame, z_probe=200, rot_deg=0):
    """TreKronor-style decal: plane laid on the model at image-frame (u right, v up) offset from frame['ctr'] (a Vector)."""
    sc = bpy.context.scene
    up = Vector(frame['nose']).to_3d(); right = Vector((up.y, -up.x, 0))
    p = frame['ctr'] + right * u + up * v
    dg = bpy.context.evaluated_depsgraph_get()
    hit, loc, *_ = sc.ray_cast(dg, Vector((p.x, p.y, z_probe)), Vector((0, 0, -1)))
    z = loc.z + 0.15 if hit else 0
    bpy.ops.mesh.primitive_plane_add(size=size, location=(p.x, p.y, z), rotation=(0, 0, math.atan2(-up.x, up.y) + math.radians(rot_deg)))
    o = bpy.context.active_object
    m, n, l, b = _nodes("decal"); it = n.new('ShaderNodeTexImage'); it.image = bpy.data.images.load(path)
    tr = n.new('ShaderNodeBsdfTransparent'); mix = n.new('ShaderNodeMixShader'); out = n.get('Material Output')
    l.new(it.outputs['Color'], b.inputs['Base Color']); l.new(it.outputs['Alpha'], mix.inputs['Fac'])
    l.new(tr.outputs[0], mix.inputs[1]); l.new(b.outputs[0], mix.inputs[2]); l.new(mix.outputs[0], out.inputs['Surface'])
    b.inputs['Roughness'].default_value = .6
    setmat(o, m); return o


# ---------------------------------------------------------------- render
def render(name, objs, nose=(0, 1), pivot=None, pins=None, margin=1.06, sun=(0.55, -0.45, -1.0), sun_energy=2.4, hide_others=True):
    """Ortho camera straight down, rolled so `nose` (world xy) points to image top; sun from image top-left."""
    sc = bpy.context.scene
    nose = Vector((nose[0], nose[1], 0)).normalized(); right = Vector((nose.y, -nose.x, 0))
    for o in objs: o.hide_render = False; o.hide_viewport = False
    if hide_others:
        for o in bpy.data.objects:
            if o.type == 'MESH' and o not in objs:
                o.hide_render = True
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for o in objs:
        for c in o.bound_box:
            pts.append(o.matrix_world @ Vector(c))
    mn, mx = bbox(objs)
    if pivot is None:
        us = [p.dot(right) for p in pts]; vs = [p.dot(nose) for p in pts]
        cu, cv = (min(us) + max(us)) / 2, (min(vs) + max(vs)) / 2
        span = max(max(us) - min(us), max(vs) - min(vs))
        ctr = right * cu + nose * cv
    else:
        pv = Vector(pivot).to_3d(); ctr = pv
        span = 2 * max(max(abs((p - pv).dot(right)), abs((p - pv).dot(nose))) for p in pts)
    span *= margin
    cd = bpy.data.cameras.new("cam"); cd.type = 'ORTHO'; cd.ortho_scale = span; cd.clip_end = 5000
    co = bpy.data.objects.new("cam", cd); link(co); sc.camera = co
    co.location = (ctr.x, ctr.y, mx.z + 500); co.rotation_euler = (0, 0, math.atan2(-nose.x, nose.y))
    # sun: image-frame direction (x right, y up) -> world
    ld = bpy.data.lights.new("sun", 'SUN'); ld.energy = sun_energy; ld.angle = math.radians(18)
    lo = link(bpy.data.objects.new("sun", ld))
    d = right * sun[0] + nose * sun[1] + Vector((0, 0, sun[2]))
    lo.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = RAW + name + ".png"
    bpy.ops.render.render(write_still=True)
    meta = {"units_per_px": span / RES, "span": span, "pins": {}, "center": pivot is not None}
    for k, p in (pins or {}).items():
        d = Vector(p).to_3d() - ctr
        meta["pins"][k] = [d.dot(right), d.dot(nose)]
    json.dump(meta, open(RAW + name + ".json", "w"))
    print("RENDERED", name, round(span, 1))
    return {'ctr': ctr, 'nose': tuple(nose)}


def frame_of(objs, nose):
    nose = Vector((nose[0], nose[1], 0)).normalized(); right = Vector((nose.y, -nose.x, 0))
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    us = [p.dot(right) for p in pts]; vs = [p.dot(nose) for p in pts]
    return {'ctr': right * (min(us) + max(us)) / 2 + nose * (min(vs) + max(vs)) / 2, 'nose': tuple(nose)}


for _f in ("jobs_defs.py",):
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), _f), encoding="utf-8").read())

if __name__ == "__main__":
    want = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for k, f in JOBS.items():
        if not want or k in want:
            f()
