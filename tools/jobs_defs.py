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


# First bomber design (camo, red wingtips, four engines); Loke picked it over the MiG kitbash 2026-12-08.
@job
def boss_bomber():
    fresh()
    ol = camo("bomcamo", (0x2c3029, 0x4a5230, 0x5d615d), scale=.05)
    dk = M("bdk", 0x2a2d2e, .45, .5); red = M("bred", RED, .5); glass = M("bgl", 0x23333f, .2, .3)
    o = [ell("fus", (0, 0, 0), (4.8, 43, 4.8), ol)]
    LE = lambda x: 10 - 12 * (abs(x) - 4) / 46
    TE = lambda x: -6 - 2 * (abs(x) - 4) / 46
    o.append(prism("wing", [(-50, LE(50)), (-4, 10), (4, 10), (50, LE(50)), (50, TE(50)), (4, -6), (-4, -6), (-50, TE(50))], -.4, 1.2, ol))
    for sx in (-1, 1):
        o.append(prism("tipred", [(sx * 43, LE(43)), (sx * 50, LE(50)), (sx * 50, TE(50)), (sx * 43, TE(43))], 1.2, 1.3, red))
        for x in (14, 32):
            y = LE(x) + 3
            o += [cyl("nac", (sx * x, y, 0.2), 3.3, 15, dk, axis='Y'), cyl("int", (sx * x, y + 8.2, .2), 3.4, 1.8, red, axis='Y'),
                  cyl("exh", (sx * x, y - 8, .2), 2.6, 1.0, M("ex", 0x111111, .9), axis='Y')]
        o.append(box("fin", (sx * 12, -39.5, 8), (1.2, 9, 8), ol))
        o.append(box("fintip", (sx * 12, -39.5, 12.3), (1.3, 9, .8), red))
    o.append(prism("stab", [(-18, -38), (-4, -33), (4, -33), (18, -38), (18, -42), (4, -40), (-4, -40), (-18, -42)], 0, 1.0, ol))
    o.append(ell("canopy", (0, 31, 3.2), (2.7, 5.5, 2.2), glass))
    o.append(prism("fusband", [(-4.2, 14), (4.2, 14), (4.2, 17), (-4.2, 17)], 4.0, 4.1, red))
    render("boss_bomber", o, nose=(0, 1), pins={"gun_top": (0, 12, 5), "gun_tail": (0, -44, 2)})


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
