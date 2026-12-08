@job
def tank():
    fresh()
    hullm = camo("tankcamo", (0x2c3029, 0x4a5230, 0x666a66), scale=.4)
    dk = M("trk", 0x1c1e1d, .8); trl = M("trl", 0x4a4a46, .8)
    hull = [prism("deck", [(-2.8, -3.9), (2.8, -3.9), (2.8, 3.2), (1.6, 4.4), (-1.6, 4.4), (-2.8, 3.2)], -1.2, 1.2, hullm)]
    for sx in (-1, 1):
        hull.append(prism("trk", [(sx * 2.6 - .55, -4.3), (sx * 2.6 + .55, -4.3), (sx * 2.6 + .55, 4.3), (sx * 2.6 - .55, 4.3)], -1.4, 1.5, dk))
        for k in range(17):
            hull.append(box("tr", (sx * 2.6, -4.0 + k * .5, 1.55), (1.15, .2, .1), trl))
    hull.append(prism("vent", [(-1.2, -3.5), (1.2, -3.5), (1.2, -2.2), (-1.2, -2.2)], 1.2, 1.4, dk))
    render("tank", hull, nose=(0, 1), pins={"turret": (0, 0.4, 0)})
    fresh()
    hullm = camo("tankcamo", (0x2c3029, 0x4a5230, 0x666a66), scale=.4)
    dk = M("trk", 0x1c1e1d, .8); red = M("tred", RED, .5)
    t = [prism("tur", [(-1.7, -2.2), (1.7, -2.2), (2.0, -1), (2.0, 1.2), (1.2, 2.3), (-1.2, 2.3), (-2.0, 1.2), (-2.0, -1)], 1.2, 2.8, hullm),
         cyl("barrel", (0, 4.3, 2.1), .36, 4.8, dk, axis='Y'), cyl("brake", (0, 6.7, 2.1), .55, .9, dk, axis='Y'),
         cyl("band", (0, 5.2, 2.1), .4, .5, red, axis='Y'), cyl("hatch", (.8, -.6, 2.85), .5, .15, dk),
         prism("mantlet", [(-.9, 2.3), (.9, 2.3), (.7, 2.8), (-.7, 2.8)], 1.5, 2.6, dk)]
    render("tank_turret", t, nose=(0, 1), pivot=(0, 0))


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
def bomber_gun():
    fresh()
    dk = M("gdk", 0x2a2d2e, .45, .5); ol = M("gol", 0x4a5230, .6); red = M("gred", RED, .5)
    o = [cyl("ring", (0, 0, 0), 3.0, 1.2, ol), cyl("dome", (0, 0, 1.0), 2.0, 1.6, dk)]
    for x in (-.8, .8):
        o += [cyl("b", (x, 3.2, 1.2), .35, 5.0, dk, axis='Y'), cyl("bt", (x, 5.7, 1.2), .5, .5, red, axis='Y')]
    render("bomber_gun", o, nose=(0, 1), pivot=(0, 0))


@job
def boat():
    fresh()
    hl = M("hull", 0x2f5d8a, .5); deck = M("deck", 0xb99a66, .8); wh = M("wh", 0xe8e6dc, .6); rr = M("rr", 0xb03a2e, .6); dk = M("bdk", 0x3a3d3f, .6)
    o = [prism("hull", [(0, 16), (3, 12), (4.5, 2), (4.5, -12), (3, -14), (-3, -14), (-4.5, -12), (-4.5, 2), (-3, 12)], 0, 2, hl),
         prism("deck", [(0, 15), (2.4, 11.5), (3.7, 2), (3.7, -12), (2.4, -13.2), (-2.4, -13.2), (-3.7, -12), (-3.7, 2), (-2.4, 11.5)], 2, 2.2, deck),
         box("cab", (0, -4, 3.9), (5.4, 7, 3.4), wh), box("roof", (0, -4, 5.7), (6, 7.6, .4), rr),
         box("crate", (0, 6, 2.7), (2.2, 2.2, 1), M("cr", 0x8a6a3a, .8)), cyl("mast", (0, 4, 5), .25, 8, dk),
         box("boom", (0, 4, 8.5), (5, .2, .2), dk)]
    render("boat", o, nose=(0, 1))


def decor(name, fbx, roof, wall=None, tex=None, rot=0, thresh=.3, flat=True):
    def f():
        fresh()
        objs = import_fbx(fbx, flat)
        if tex: m = camo(name, (tex[1],) * 3, scale=.05, tex=SRC + tex[0], gain=2.2)
        else: m = zmat(name, roof, wall if wall is not None else roof, thresh)
        for o in objs: setmat(o, m)
        render(name, objs, nose=(-math.sin(math.radians(rot)), math.cos(math.radians(rot))))
    JOBS[name] = f


decor("house1", "models/House1.fbx", 0xa04a38, 0xd9ccb2)
decor("house2", "models/House2.fbx", 0x56626e, 0xe0d2a0)
decor("church", "models/Church.fbx", 0x4a4f58, 0xe6e0d0)
decor("silo", "models/Silo.fbx", 0x80888a, 0x6a7274, flat=False)
decor("barrel", "models/Barrel.fbx", 0x4a5230, 0x3c4328, flat=False)
decor("box", "models/Box.fbx", 0xb08a55, 0x8a6a3a)
decor("garage_tent", "models/GarageTent.fbx", 0x6b7550, 0x4f5738)
decor("phone_tower", "models/PhoneTower.fbx", 0xa9afb0, 0x8a9090)
decor("street_light", "models/StreetLight.fbx", 0x34383a, 0x34383a)
decor("tree", "models/Tree1.fbx", 0x4a8a3a, 0x2f6228, flat=False)
decor("tree2", "models/Tree1.fbx", 0x6a9a42, 0x3c6a2a, flat=False, rot=70)
decor("tree3", "models/Tree1.fbx", 0xc07a2c, 0x8a5420, flat=False, rot=140)
decor("taller_house", "Taller House.fbx", 0, tex=("Taller House_DefaultMaterial_BaseMap.png", 0x7c8794))
decor("hangar", "hangar.fbx", 0, tex=("hangar_standardSurface1_BaseMap.png", 0x68745f))
decor("berg_hangar", "Berg_hangar.fbx", 0, tex=("Berg_hangar_standardSurface1_BaseMap.png", 0x56604f))
decor("nuclear_building", "Kärnkraftverk_Byggnad.fbx", 0, tex=("Kärnkraftverk_Byggnad_standardSurface1_BaseMap.png", 0x9c9e99))
decor("nuclear_tower", "Kärnkraftverk_Tube.fbx", 0, tex=("Kärnkraftverk_Tube_standardSurface1_BaseMap.png", 0xb2b4b0))
