p="render_sprites.py"; s=open(p,encoding="utf-8").read()
s=s.replace("sun_energy=4.0","sun_energy=2.4").replace("bg.inputs[1].default_value = 0.75","bg.inputs[1].default_value = 0.6")
# redzones in camo (Generated coords)
s=s.replace("seed=0, redkeep=False):","seed=0, redkeep=False, redzones=()):")
s=s.replace("    l.new(out, b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough\n    return m\n\n\ndef texmat",
"""    for ax, lo, hi in redzones:  # red accent where Generated[ax] in lo..hi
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


def texmat""",1)
open(p,"w",encoding="utf-8").write(s)

p="jobs_defs.py"; s=open(p,encoding="utf-8").read()
# fighter: no redkeep, red zones
s=s.replace("tex=MIG_TEX, gain=2.2, redkeep=True)","tex=MIG_TEX, gain=2.2, redzones=((1, 0.0, 0.06), (1, 0.9, 1.0), (0, 0.0, 0.07), (0, 0.93, 1.0)))")
s=s.replace('camo("helicamo", cols, scale=.3)','camo("helicamo", cols, scale=.08)')
# nuke: ring hazard
s=s.replace('m = bands("nukeband", 0xe8c020, 0x1c1c1c, axis=0, lo=0.33, hi=0.62, period=0.07, base=0x4d5535)','m = M("nukebody", 0x4d5535, .5)')
s=s.replace("""    for o in b: setmat(o, m if 'Fin' not in o.name else M('fin', 0x2c3029))
    root = bpy.data.objects.new("broot", None); link(root); root.scale = (17,) * 3""","""    for o in b: setmat(o, m if 'Fin' not in o.name else M('fin', 0x2c3029))
    root = bpy.data.objects.new("broot", None); link(root); root.scale = (17,) * 3
    b += hazard(root)""")
s=s.replace("""    for o in b: setmat(o, m if 'Fin' not in o.name else M('fin', 0x2c3029)); o.parent = root
""","""    for o in b: setmat(o, m if 'Fin' not in o.name else M('fin', 0x2c3029)); o.parent = root
    hazard(root)
""")
s=s.replace("@job\ndef player","""def hazard(root, x0=-0.55, x1=0.35, n=8):
    ys, bk = M("hy", 0xe8c020, .5), M("hb", 0x1c1c1c, .5); w = (x1 - x0) / n; out = []
    for i in range(n):
        o = cyl("hz", (x0 + w * (i + .5), 0, 0), .47, w, ys if i % 2 == 0 else bk, axis='X'); o.parent = root; out.append(o)
    return out


@job
def player""",1)
open(p,"w",encoding="utf-8").write(s)

p="jobs2.py"; s=open(p,encoding="utf-8").read()
s=s.replace("""        if tex: m = texmat(name, SRC + tex, gain=2.0, sat=.8)""","""        if tex: m = camo(name, (tex[1],) * 3, scale=.05, tex=SRC + tex[0], gain=2.2)""")
for n,c in (("Taller House_DefaultMaterial_BaseMap.png",0x8a8277),("hangar_standardSurface1_BaseMap.png",0x68745f),("Berg_hangar_standardSurface1_BaseMap.png",0x56604f),("Kärnkraftverk_Byggnad_standardSurface1_BaseMap.png",0x9c9e99),("Kärnkraftverk_Tube_standardSurface1_BaseMap.png",0xb2b4b0)):
    s=s.replace('tex="%s"'%n,'tex=("%s", 0x%x)'%(n,c))
for t in ("tree","tree2","tree3"):
    s=s.replace('decor("%s", "models/Tree1.fbx"'%t,'decor("%s", "models/Tree1.fbx"'%t)
s=s.replace("flat=False)\ndecor(\"tree2\"","flat=False, thresh=-.2)\ndecor(\"tree2\"")
s=s.replace("flat=False, rot=70)","flat=False, rot=70, thresh=-.2)").replace("flat=False, rot=140)","flat=False, rot=140, thresh=-.2)")
open(p,"w",encoding="utf-8").write(s)
