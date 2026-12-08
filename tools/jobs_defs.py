# job definitions, exec'd by render_sprites.py (shares its namespace).
# Own models + Substance BaseMaps are used wherever they exist; only missile, boat, nacelles/pods are built from primitives.
import numpy as np
TX = SRC + "textures/"
SAAB_TEX = TX + "Saab_21_standardSurface1_BaseMap.png"
MIG_TEX = TX + "Mig_01_DefaultMaterial_BaseMap.png"
BOMB_TEX = TX + "bomb_standardSurface2_BaseMap.png"
KV_TEX = SRC + "KV_2_DefaultMaterial_BaseMap.png"
DECAL = SRC + "TreKronor_Decal.png"
RED = 0xc0281f
SAAB_NOSE = (-1, 0)
ENEMY_CAMO = (0x2c3029, 0x4a5230, 0x666a66)


# ---------------------------------------------------------------- player / nuke plane
def saab_objs():
    fresh()
    objs = import_fbx("main_model/Saab_21.fbx")
    m = texmat("saab", SAAB_TEX, gain=2.0, sat=1.1)
    for o in objs: setmat(o, m)
    fr = frame_of(objs, SAAB_NOSE)
    for u in (-29, 30): decal(DECAL, u, 3.2, 13, fr)
    return objs


def hazard(root, x0=-0.55, x1=0.35, n=8):
    ys, bk = M("hy", 0xe8c020, .5), M("hb", 0x1c1c1c, .5); w = (x1 - x0) / n; out = []
    for i in range(n):
        o = cyl("hz", (x0 + w * (i + .5), 0, 0), .47, w, ys if i % 2 == 0 else bk, axis='X'); o.parent = root; out.append(o)
    return out


def bomb_objs():
    b = import_fbx("bomb.fbx"); m = texmat("bombtex", BOMB_TEX, gain=2.2, sat=1.1)
    for o in b: setmat(o, m)
    return b


@job
def player():
    objs = saab_objs(); render("player", objs, nose=SAAB_NOSE, pins={"axis": (0, 0, 0)})


@job
def nuke_plane():
    objs = saab_objs(); b = bomb_objs()
    root = bpy.data.objects.new("broot", None); link(root); root.scale = (17,) * 3; root.location = (-12, 0, -4.7)
    for o in b: o.parent = root
    b += hazard(root); bpy.context.view_layer.update()
    render("nuke_plane", objs + b, nose=SAAB_NOSE, pins={"axis": (0, 0, 0)})


@job
def bomb():
    fresh(); b = bomb_objs(); render("bomb", b, nose=(-1, 0))


@job
def nuke():
    fresh(); b = bomb_objs()
    root = bpy.data.objects.new("broot", None); link(root); root.scale = (1, 1.5, 1.5)
    for o in b: o.parent = root
    b += hazard(root); bpy.context.view_layer.update()
    render("nuke", b, nose=(-1, 0))


@job
def missile():  # built from primitives (no model exists)
    fresh()
    body = M("mbody", 0xc9cdc8, .4, .3); red = M("mred", RED, .4); dk = M("mdk", 0x3a3d3f, .5, .4)
    o = [cyl("body", (0, 0, 0), 3.2, 50, body, axis='Y'), cyl("nose", (0, 31, 0), 3.2, 12, red, axis='Y', r2=.4),
         cyl("band", (0, 12, 0), 3.3, 3, red, axis='Y'), cyl("noz", (0, -26, 0), 2.6, 4, dk, axis='Y')]
    for sx in (1, -1):
        o.append(prism("fin", [(sx * 3, -14), (sx * 9, -26), (sx * 9, -29), (sx * 3, -26)], -.5, .5, dk))
        o.append(prism("fin2", [(sx * 3, 12), (sx * 6.5, 6), (sx * 6.5, 4), (sx * 3, 4)], -.4, .4, dk))
    render("missile", o)


# ---------------------------------------------------------------- blend-file models
@job
def enemy_fighter():
    fresh(True)
    o = bpy.data.objects["Cube"]; setmat(o, texmat("mig", MIG_TEX, gain=2.4, sat=1.2))
    render("enemy_fighter", [o], nose=(0, -1))


def heli_body(boss=False):
    fresh(True)
    b = bpy.data.objects["Cube.001"]  # textures for this model are not on disk -> flat enemy camo
    cols = (0x1f2321, 0x30352a, 0x474b48) if boss else ENEMY_CAMO
    setmat(b, camo("helicamo", cols, scale=.08))
    dk = M("pod", 0x2a2d2e, .5, .3); red = M("podred", RED, .5)
    objs = [b, prism("stubw", [(16, -18), (26, -18), (26, 18), (16, 18)], 3, 4.2, M("stubwm", cols[0]))]
    for y in ((-21, -15, 15, 21) if boss else (-17, 17)):
        objs.append(cyl("pod", (21, y, 3.6), 2.3 if boss else 1.8, 13, dk, axis='X'))
        objs.append(cyl("podn", (28.5, y, 3.6), 2.3 if boss else 1.8, 3, red, axis='X', r2=.3))
    objs.append(prism("tailstripe", [(-46, -1.6), (-38, -1.6), (-38, 1.6), (-46, 1.6)], 5.2, 5.6, M("red", RED)))
    return objs


@job
def enemy_heli():
    render("enemy_heli", heli_body(), nose=(1, 0), pins={"rotor": (24, 0, 0)})


@job
def boss_heli():
    render("boss_heli", heli_body(True), nose=(1, 0), pins={"rotor": (24, 0, 0)})


@job
def missile_truck():
    fresh(True)
    tr, tu = bpy.data.objects["Turret_Disk"], bpy.data.objects["Missile_Turret"]
    mat = camo("truckcamo", (0x3a4228, 0x4a5230, 0x5a6140), scale=.08)  # blend textures missing on disk
    setmat(tr, mat); setmat(tu, mat)
    piv = tu.matrix_world.translation.copy()
    render("missile_truck", [tr], nose=(0, 1), pins={"launcher": tuple(piv)}, hide_others=True)
    render("missile_truck_launcher", [tu], nose=(0, 1), pivot=piv)


# ---------------------------------------------------------------- tank (real KV_2.fbx + BaseMap)
def clean_kv_tex():
    """paint over the red star decal (bottom-left of the BaseMap): no real insignia on enemy units."""
    img = bpy.data.images.load(KV_TEX); w, h = img.size
    px = np.array(img.pixels[:]).reshape(h, w, 4)
    px[0:int(h * .16), 0:int(w * .22), :3] = 0.02
    img.pixels.foreach_set(px.astype(np.float32).ravel()); img.update(); return img


@job
def tank():
    fresh(); objs = import_fbx("KV_2.fbx")
    m = texmat("kv", KV_TEX, gain=8.0, sat=1.3, img=clean_kv_tex())
    for o in objs: setmat(o, m)
    tur = [o for o in objs if o.name == "Cylinder"]; hull = [o for o in objs if o.name != "Cylinder"]
    render("tank", hull, nose=(0, 1), pins={"turret": (0, 1.0, 0)})
    render("tank_turret", tur, nose=(0, 1), pivot=(0, 1.0, 0))


# ---------------------------------------------------------------- blimp
def fbx_tex(path, tex, gain=2.0, sat=1.0):
    objs = import_fbx(path); m = texmat(path, SRC + tex, gain=gain, sat=sat)
    for o in objs: setmat(o, m)
    return objs


@job
def blimp():
    fresh(); o = fbx_tex("blimp.fbx", "blimp_DefaultMaterial_BaseMap.png")
    render("blimp", o, nose=(1, 0), pins={"gun_a": (55, 0, 0), "gun_b": (-45, 0, 0)})


@job
def blimp_turret():
    fresh(); o = fbx_tex("blimp_gun.fbx", "blimp_gun_DefaultMaterial_BaseMap.png")
    mn, mx = bbox(o); render("blimp_turret", o, nose=(1, 0), pivot=(mn.x + (mx.x - mn.x) * .14, 0, 0))


@job
def blimp_propeller():
    fresh(); o = fbx_tex("blimp_propeller.fbx", "blimp_propeller_DefaultMaterial_BaseMap.png")
    for x in o: x.rotation_euler = (0, math.pi / 2, 0)
    bpy.context.view_layer.update(); render("blimp_propeller", o, nose=(0, 1))


# ---------------------------------------------------------------- boss bomber: Mig fuselage + Wings_Both + blimp props
def strip(src, axis, lim, mat, rot=0.0, scale=1.0):
    """copy of src keeping only faces within |coord[axis]|<lim (world coords), rotated about Z and scaled, centred on y."""
    bm = bmesh.new(); bm.from_mesh(src.data)
    mt = mathutils.Matrix.Scale(scale, 4) @ mathutils.Matrix.Rotation(rot, 4, 'Z') @ src.matrix_world
    bmesh.ops.transform(bm, matrix=mt, verts=bm.verts)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(abs(v.co[axis]) > lim * scale for v in f.verts)], context='FACES')
    ys = [v.co.y for v in bm.verts]; bmesh.ops.translate(bm, vec=(0, -(min(ys) + max(ys)) / 2, 0), verts=bm.verts)
    me = bpy.data.meshes.new("strip"); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    return link(bpy.data.objects.new("strip", me))


# Bomber v3 (2026-12-08, from Loke's description): dark green, four engines hanging under the wing, rounded glass nose.
def loft(name, prof, m, n=32, x=0.0, z=0.0, flat=1.0):
    """Smooth body of revolution along +y. prof = [(y, r), ...] from tail to nose; flat squashes z."""
    bm = bmesh.new(); rings = []
    for y, r in prof:
        rings.append([bm.verts.new((x + r * math.cos(2 * math.pi * k / n), y, z + flat * r * math.sin(2 * math.pi * k / n))) for k in range(n)])
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    for ring in (rings[0], rings[-1]):
        c = bm.verts.new((x, ring[0].co.y, z))
        for k in range(n):
            bm.faces.new((ring[k], ring[(k + 1) % n], c))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = link(bpy.data.objects.new(name, me)); smooth(o); return o


def bevel(o, w=.25):
    md = o.modifiers.new("bv", 'BEVEL'); md.width = w; md.segments = 3; smooth(o); return o


@job
def boss_bomber():
    """v5: Tu-95M style. Swept wing, four engines with contra-rotating props, glazed nose (windows, no domes), dark green."""
    fresh()
    green = camo("bomgreen", (0x141c0d, 0x1f2a14, 0x2b3a1e), scale=.035, rough=.55)
    flap = camo("bomflap", (0x10170a, 0x19220f, 0x222e17), scale=.035, rough=.6)
    dk = M("bdk", 0x1b1d1f, .4, .6); line = M("bline", 0x0c1008, .7)
    win = M("bwin", 0x2d4554, .1, .3); frame = M("bframe", 0x0e120a, .5)
    prop = M("bprop", 0x16181a, .45, .4); red = M("bred", RED, .5)
    o = []
    R = 3.3
    # fuselage: slim, short nose, rounded glazed nose, tail gun position
    o.append(loft("fus", [(-46, 1.6), (-43, 2.3), (-34, 3.0), (-20, R), (21, R)], green))
    o.append(loft("nose", [(21, R), (24, 3.05), (26.5, 2.55), (28.3, 1.85), (29.4, 1.0), (29.9, .01)], green))
    o.append(loft("noseglass", [(26, 2.68), (26.5, 2.58), (28.3, 1.88), (29.4, 1.03), (29.95, .01)], win))
    for y, r in ((27.4, 2.3), (28.7, 1.6)):
        o.append(cyl("rib", (0, y, 0), r + .05, .18, frame, axis='Y', verts=40))
    o.append(box("noseframe", (0, 28, 2.0), (.18, 3.8, .25), frame))
    # cockpit windows: flat panels flush with the skin
    o.append(prism("windshield", [(-1.5, 20.2), (1.5, 20.2), (1.1, 22.4), (-1.1, 22.4)], 2.6, 3.22, win))
    for sx in (-1, 1):
        o.append(prism("sidewin", [(sx * 1.6, 17.6), (sx * 2.2, 17.6), (sx * 2.0, 20), (sx * 1.6, 20)], 2.2, 2.75, win))
    o.append(box("wsframe", (0, 21.3, 3.24), (.15, 2.2, .06), frame))
    for y in (-30, -14, 4, 14):
        o.append(cyl("pl", (0, y, 0), (R if y > -20 else 3.0 + (y + 34) / 14 * .3) + .04, .16, line, axis='Y', verts=40))
    o.append(cyl("tailring", (0, -46.2, 0), 1.7, .6, dk, axis='Y', verts=32))
    o.append(prism("tailwin", [(-.8, -44.6), (.8, -44.6), (.6, -43.4), (-.6, -43.4)], 1.6, 2.1, win))
    for dx in (-.4, .4):
        o.append(cyl("tailgun", (dx, -48.6, 0), .2, 4.5, dk, axis='Y', verts=12))
    # swept wing (~35 deg), panel lines, flaps
    LE = lambda x: 10 - 32 * (abs(x) - 3) / 47
    TE = lambda x: -8 - 19 * (abs(x) - 3) / 47
    half = [(3, LE(3)), (50, LE(50)), (50.6, LE(50.6) - 1.2), (50.6, TE(50.6) + .8), (50, TE(50)), (3, TE(3))]
    o.append(bevel(prism("wing", half + [(-x, y) for x, y in reversed(half)], -.4, .8, green), .25))
    for sx in (-1, 1):
        fl = [(sx * 5, TE(5) + 2.8), (sx * 46, TE(46) + 1.4), (sx * 46, TE(46) + .2), (sx * 5, TE(5) + .2)]
        o.append(prism("flap", fl, .8, .86, flap))
        for x in (9, 21, 37, 45):
            o.append(box("wl", (sx * x, (LE(x) + TE(x)) / 2, .84), (.16, LE(x) - TE(x) - 1.0, .06), line, rot=(0, 0, sx * math.radians(-12))))
        cx, cy = sx * 44, (LE(44) + TE(44)) / 2 - .3
        star = [(cx + (2.3 if k % 2 == 0 else .95) * math.sin(k * math.pi / 5), cy + (2.3 if k % 2 == 0 else .95) * math.cos(k * math.pi / 5)) for k in range(10)]
        o.append(prism("star", star, .8, .9, red))
    # four engines hanging under the wing, long nacelles, contra-rotating props
    for sx in (-1, 1):
        for x, back in ((14, -8.0), (29, 1.0)):
            X = sx * x; le = LE(x); te = TE(x); Z = -2.3; front = le + 8.5
            o.append(loft("nac", [(te + back, .3), (te + back + 2.5, 1.5), (le - 2, 1.9), (front - 2, 1.95), (front, 1.6)], green, x=X, z=Z))
            o.append(loft("spin", [(front, 1.2), (front + 1.5, 1.0), (front + 3.0, .6), (front + 4.0, .01)], dk, x=X, z=Z))
            o.append(cyl("exh", (X + sx * 1.4, le - 1.5, Z + .9), .4, 2.0, line, axis='Y', verts=12))
            for py, off in ((front + .9, 0), (front + 2.2, 45)):
                for k in range(4):
                    a = math.radians(off + 20 + k * 90); c = Vector((X, py, Z)); d = Vector((math.cos(a), 0, math.sin(a)))
                    o.append(box("blade", c + d * 3.2, (5.4, .75, .2), prop, rot=(math.radians(60), -a, 0)))
    # gunners on the wings: metal turret ring, twin guns, no glass
    for sx in (-1, 1):
        X = sx * 39; Y = (LE(39) + TE(39)) / 2 + .5
        o += [cyl("gbase", (X, Y, .9), 1.5, .5, dk, verts=32), cyl("gcap", (X, Y, 1.3), 1.0, .5, green, verts=32)]
        for dx in (-.35, .35):
            o.append(cyl("gbar", (X + dx, Y - 2.4, 1.4), .16, 3.2, dk, axis='Y', verts=12))
    # swept tail: one fin (thin from above), swept stabiliser
    st = [(1.5, -33.5), (15, -41.5), (15.4, -43.0), (15, -44.6), (1.5, -42.5)]
    o.append(bevel(prism("stab", st + [(-x, y) for x, y in reversed(st)], 0, .7, green), .2))
    o.append(bevel(prism("fin", [(-.5, -28), (.5, -28), (.5, -46), (-.5, -46)], 0, 9, green), .2))
    o.append(box("fintop", (0, -40.5, 9.0), (1.1, 4.5, .1), red))
    render("boss_bomber", o, nose=(0, 1), pins={"gun_top": (0, 12, 4), "gun_tail": (0, -46, 2)})


@job
def bomber_gun():  # small primitive turret (no model)
    fresh()
    dk = M("gdk", 0x2a2d2e, .45, .5); ol = M("gol", 0x4a5230, .6); red = M("gred", RED, .5)
    o = [cyl("ring", (0, 0, 0), 3.0, 1.2, ol), cyl("dome", (0, 0, 1.0), 2.0, 1.6, dk)]
    for x in (-.8, .8):
        o += [cyl("b", (x, 3.2, 1.2), .35, 5.0, dk, axis='Y'), cyl("bt", (x, 5.7, 1.2), .5, .5, red, axis='Y')]
    render("bomber_gun", o, nose=(0, 1), pivot=(0, 0))


@job
def boat():  # built from primitives (no model)
    fresh()
    hl = M("hull", 0x2f5d8a, .5); deck = M("deck", 0xb99a66, .8); wh = M("wh", 0xe8e6dc, .6); rr = M("rr", 0xb03a2e, .6); dk = M("bdk", 0x3a3d3f, .6)
    o = [prism("hull", [(0, 16), (3, 12), (4.5, 2), (4.5, -12), (3, -14), (-3, -14), (-4.5, -12), (-4.5, 2), (-3, 12)], 0, 2, hl),
         prism("deck", [(0, 15), (2.4, 11.5), (3.7, 2), (3.7, -12), (2.4, -13.2), (-2.4, -13.2), (-3.7, -12), (-3.7, 2), (-2.4, 11.5)], 2, 2.2, deck),
         box("cab", (0, -4, 3.9), (5.4, 7, 3.4), wh), box("roof", (0, -4, 5.7), (6, 7.6, .4), rr),
         box("crate", (0, 6, 2.7), (2.2, 2.2, 1), M("cr", 0x8a6a3a, .8)), cyl("mast", (0, 4, 5), .25, 8, dk), box("boom", (0, 4, 8.5), (5, .2, .2), dk)]
    render("boat", o, nose=(0, 1))


# ---------------------------------------------------------------- decor (his FBX)
def decor(name, fbx, roof=0, wall=None, tex=None, rot=0, flat=True, leaf=None):
    def f():
        fresh(); objs = import_fbx(fbx, flat)
        if tex: m = texmat(name, SRC + tex, gain=2.0, sat=1.0)
        elif leaf: m = camo(name, leaf, scale=.15, rough=.8, seed=rot, thr=(.46, .54))
        else: m = zmat(name, roof, wall if wall is not None else roof)
        for o in objs: setmat(o, m)
        render(name, objs, nose=(-math.sin(math.radians(rot)), math.cos(math.radians(rot))))
    JOBS[name] = f


decor("house1", "models/House1.fbx", 0x9a4634, 0xd9ccb2)
decor("house2", "models/House2.fbx", 0x4d5a68, 0xe0d2a0)
decor("church", "models/Church.fbx", 0x454b55, 0xe6e0d0)
decor("silo", "models/Silo.fbx", 0x80888a, 0x6a7274, flat=False)
decor("barrel", "models/Barrel.fbx", 0x4a5230, 0x3c4328, flat=False)
decor("box", "models/Box.fbx", 0xb08a55, 0x8a6a3a)
decor("garage_tent", "models/GarageTent.fbx", 0x6b7550, 0x4f5738)
decor("phone_tower", "models/PhoneTower.fbx", 0xa9afb0, 0x8a9090)
decor("street_light", "models/StreetLight.fbx", 0x34383a, 0x34383a)
decor("tree", "models/Tree1.fbx", flat=False, leaf=(0x2b5e2a, 0x45853a, 0x68a54c))
decor("tree2", "models/Tree1.fbx", flat=False, rot=70, leaf=(0x3a6a2c, 0x5f9a3c, 0x8cbf55))
decor("tree3", "models/Tree1.fbx", flat=False, rot=140, leaf=(0x8a4a1c, 0xc07a2c, 0xdca94a))
decor("taller_house", "Taller House.fbx", tex="Taller House_DefaultMaterial_BaseMap.png")
decor("hangar", "hangar.fbx", tex="hangar_standardSurface1_BaseMap.png")
decor("berg_hangar", "Berg_hangar.fbx", tex="Berg_hangar_standardSurface1_BaseMap.png")
decor("nuclear_building", "Kärnkraftverk_Byggnad.fbx", tex="Kärnkraftverk_Byggnad_standardSurface1_BaseMap.png")
decor("nuclear_tower", "Kärnkraftverk_Tube.fbx", tex="Kärnkraftverk_Tube_standardSurface1_BaseMap.png")
