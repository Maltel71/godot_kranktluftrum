# job definitions, exec'd by render_sprites.py (shares its namespace)
SAAB_TEX = SRC + "textures/Saab_21_standardSurface1_BaseMap.png"
MIG_TEX = SRC + "textures/Mig_01_DefaultMaterial_BaseMap.png"
BOMB_TEX = SRC + "textures/bomb_standardSurface2_BaseMap.png"
DECAL = SRC + "TreKronor_Decal.png"
OLIVE, DGREY, RED = 0x4a5230, 0x3a3d3f, 0xc0281f
SAAB_NOSE = (-1, 0)


def saab_objs():
    fresh()
    objs = import_fbx("main_model/Saab_21.fbx")
    m = camo("saabcamo", (0x2e3b26, 0x56653b, 0x8a918a), scale=.08, tex=SAAB_TEX, gain=1.0)
    for o in objs: setmat(o, m)
    return objs


def saab_decals(objs):
    fr = frame_of(objs, SAAB_NOSE)
    for u in (-29, 30): decal(DECAL, u, 3.2, 13, fr)
    return fr


def hazard(root, x0=-0.55, x1=0.35, n=8):
    ys, bk = M("hy", 0xe8c020, .5), M("hb", 0x1c1c1c, .5); w = (x1 - x0) / n; out = []
    for i in range(n):
        o = cyl("hz", (x0 + w * (i + .5), 0, 0), .47, w, ys if i % 2 == 0 else bk, axis='X'); o.parent = root; out.append(o)
    return out


@job
def player():
    objs = saab_objs(); fr = saab_decals(objs)
    render("player", objs, nose=SAAB_NOSE, pins={"axis": (0, 0, 0)})


@job
def nuke_plane():
    objs = saab_objs(); fr = saab_decals(objs)
    b = import_fbx("bomb.fbx")
    m = M("nukebody", 0x4d5535, .5)
    for o in b: setmat(o, m if 'Fin' not in o.name else M('fin', 0x2c3029))
    root = bpy.data.objects.new("broot", None); link(root); root.scale = (17,) * 3
    b += hazard(root)
    root.location = (-12, 0, -7.7 + 3)
    for o in b: o.parent = root
    bpy.context.view_layer.update()
    render("nuke_plane", objs + b, nose=SAAB_NOSE, pins={"axis": (0, 0, 0)})


@job
def bomb():
    fresh(); b = import_fbx("bomb.fbx")
    for o in b: setmat(o, camo("bomb", (0x3c4336,) * 3, tex=BOMB_TEX, gain=1.6))
    render("bomb", b, nose=(-1, 0))


@job
def nuke():
    fresh(); b = import_fbx("bomb.fbx")
    m = M("nukebody", 0x4d5535, .5)
    root = bpy.data.objects.new("broot", None); link(root); root.scale = (1, 1.5, 1.5)
    for o in b: setmat(o, m if 'Fin' not in o.name else M('fin', 0x2c3029)); o.parent = root
    b += hazard(root)
    bpy.context.view_layer.update()
    render("nuke", b, nose=(-1, 0))


@job
def missile():
    fresh()
    body = M("mbody", 0xc9cdc8, .4, .3); red = M("mred", RED, .4); dk = M("mdk", 0x3a3d3f, .5, .4)
    o = [cyl("body", (0, 0, 0), 3.2, 50, body, axis='Y'),
         cyl("nose", (0, 31, 0), 3.2, 12, red, axis='Y', r2=.4),
         cyl("band", (0, 12, 0), 3.3, 3, red, axis='Y'),
         cyl("noz", (0, -26, 0), 2.6, 4, dk, axis='Y')]
    for sx in (1, -1):
        o.append(prism("fin", [(sx * 3, -14), (sx * 9, -26), (sx * 9, -29), (sx * 3, -26)], -.5, .5, dk))
        o.append(prism("fin2", [(sx * 3, 12), (sx * 6.5, 6), (sx * 6.5, 4), (sx * 3, 4)], -.4, .4, dk))
    render("missile", o)


ENEMY_CAMO = (0x2c3029, 0x4a5230, 0x666a66)
HELI_NOSE = (1, 0)


def tint(o, m): setmat(o, m)


@job
def enemy_fighter():
    fresh(True)
    o = bpy.data.objects["Cube"]
    setmat(o, camo("migm", (0x2a2d2e, 0x474d33, 0x6a6e6b), scale=.07, tex=MIG_TEX, gain=2.2, redzones=((1, 0.0, 0.06), (1, 0.9, 1.0), (0, 0.0, 0.07), (0, 0.93, 1.0))))
    render("enemy_fighter", [o], nose=(0, -1))


def heli_body(boss=False):
    fresh(True)
    b = bpy.data.objects["Cube.001"]
    cols = (0x1f2321, 0x30352a, 0x474b48) if boss else ENEMY_CAMO
    setmat(b, camo("helicamo", cols, scale=.08))
    dk = M("pod", 0x2a2d2e, .5, .3); red = M("podred", RED, .5)
    objs = [b]
    wing = prism("stubw", [(16, -18), (26, -18), (26, 18), (16, 18)], 3, 4.2, M("stubwm", cols[0]))
    objs.append(wing)
    ys = (-21, -15, 15, 21) if boss else (-17, 17)
    for y in ys:
        objs.append(cyl("pod", (21, y, 3.6), 2.3 if boss else 1.8, 13, dk, axis='X'))
        objs.append(cyl("podn", (28.5, y, 3.6), 2.3 if boss else 1.8, 3, red, axis='X', r2=.3))
    objs.append(prism("tailstripe", [(-46, -1.6), (-38, -1.6), (-38, 1.6), (-46, 1.6)], 5.2, 5.6, red))
    return objs


@job
def enemy_heli():
    objs = heli_body()
    render("enemy_heli", objs, nose=HELI_NOSE, pins={"rotor": (24, 0, 0)})


@job
def boss_heli():
    objs = heli_body(True)
    render("boss_heli", objs, nose=HELI_NOSE, pins={"rotor": (24, 0, 0)})


def rotor_objs(boss=False):
    fresh()
    m = M("blade", 0x1d1f20 if boss else 0x2a2d2e, .5); red = M("tip", RED)
    o = [cyl("hub", (0, 0, 0), 4.5, 3, m, verts=20)]
    R = 64
    for k in range(4):
        a = k * math.pi / 2
        c, s_ = math.cos(a), math.sin(a)
        pts = [(5, -2.2), (R, -2.6), (R, 2.6), (5, 2.2)]
        pr = [(x * c - y * s_, x * s_ + y * c) for x, y in pts]
        o.append(prism("bl", pr, 0, .8, m))
        tp = [(R - 9, -2.6), (R, -2.6), (R, 2.6), (R - 9, 2.6)]
        o.append(prism("tip", [(x * c - y * s_, x * s_ + y * c) for x, y in tp], .85, 1.0, red))
    return o


@job
def heli_rotor():
    render("heli_rotor", rotor_objs(), pivot=(0, 0))


@job
def boss_heli_rotor():
    render("boss_heli_rotor", rotor_objs(True), pivot=(0, 0))


@job
def missile_truck():
    fresh()
    ol = M("tol", 0x4a5230, .7); dk = M("tdk", 0x2c3029, .7); tire = M("tire", 0x151515, .9); glass = M("gl", 0x2a3b4a, .2, .2); red = M("tr", RED, .5)
    o = [prism("chassis", [(-8, -52), (8, -52), (8, 56), (-8, 56)], 2, 7, dk),
         prism("cab", [(-9, 30), (9, 30), (9, 54), (-9, 54)], 6, 17, ol),
         prism("hood", [(-8, 54), (8, 54), (7, 58), (-7, 58)], 4, 10, ol),
         prism("glass", [(-7.5, 45), (7.5, 45), (7.5, 49), (-7.5, 49)], 17, 17.4, glass),
         prism("bed", [(-9, -50), (9, -50), (9, 26), (-9, 26)], 6, 9, ol),
         prism("rail", [(-3, -44), (3, -44), (3, 8), (-3, 8)], 9, 11, dk),
         prism("stripe", [(-9, 24), (9, 24), (9, 27), (-9, 27)], 9.05, 9.2, red)]
    for y in (-38, -18, 38):
        for x in (-12, 12): o.append(cyl("w", (x, y, 6), 6, 6, tire, axis='X', verts=16))
    render("missile_truck", o, nose=(0, 1), pins={"launcher": (0, -18, 12)})
    fresh()
    ol = M("tol", 0x4a5230, .7); dk = M("tdk", 0x2c3029, .7); mb = M("tmb", 0xc9cdc8, .4, .3); red = M("tr", RED, .5)
    o = [prism("cradle", [(-9, -22), (9, -22), (9, 20), (-9, 20)], 0, 3, dk)]
    for x in (-4.5, 4.5):
        o += [cyl("m", (x, 0, 5), 2.8, 56, mb, axis='Y'), cyl("mn", (x, 33, 5), 2.8, 10, red, axis='Y', r2=.4),
              prism("f", [(x - 6, -24), (x + 6, -24), (x + 6, -28), (x - 6, -28)], 4.5, 5.5, dk)]
    render("missile_truck_launcher", o, nose=(0, 1), pivot=(0, 0))


def tex_import(path, tex, gain=2.0, sat=0.7, flat=False):
    objs = import_fbx(path, flat)
    for o in objs: setmat(o, texmat("t", SRC + tex, gain=gain, sat=sat))
    return objs


@job
def blimp():
    fresh(); o = import_fbx("blimp.fbx")
    for x in o: setmat(x, camo("blimpm", (0x565d52, 0x6c7466, 0x80867a), scale=.03, tex=SRC + "blimp_DefaultMaterial_BaseMap.png", gain=1.9))
    b = bbox(o); print("BLIMPBB", b)
    render("blimp", o, nose=(1, 0), pins={"gun_a": (55, 0, 0), "gun_b": (-45, 0, 0)})


@job
def blimp_turret():
    fresh(); o = import_fbx("blimp_gun.fbx")
    for x in o: setmat(x, camo("mblimp_gun", (0x2c3029, 0x3d433a, 0x555a55), scale=.2, tex=SRC + "blimp_gun_DefaultMaterial_BaseMap.png", gain=1.8))
    mn, mx = bbox(o); print("GUNBB", mn, mx)
    render("blimp_turret", o, nose=(1, 0), pivot=(mn.x + (mx.x - mn.x) * .14, 0, 0))


@job
def blimp_propeller():
    fresh(); o = import_fbx("blimp_propeller.fbx")
    for x in o: setmat(x, camo("mblimp_propeller", (0x2c3029, 0x3d433a, 0x555a55), scale=.2, tex=SRC + "blimp_propeller_DefaultMaterial_BaseMap.png", gain=1.8))
    for x in o: x.rotation_euler = (0, math.pi / 2, 0)
    bpy.context.view_layer.update()
    render("blimp_propeller", o, nose=(0, 1))
