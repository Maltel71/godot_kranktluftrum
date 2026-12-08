import sys
sys.argv=["x","--"]
exec(open("render_sprites.py",encoding="utf-8").read().replace('if __name__ == "__main__":','if False:'))
fresh(); objs=import_fbx("models/Box.fbx",True)
for o in bpy.data.objects: print("DBG",o.name,o.type,o.data.name if o.data else None, [m.name if m else None for m in getattr(o.data,'materials',[])], o.display_type, o.hide_render)
print("DBG", [ (p.index, tuple(round(x,2) for x in p.normal)) for p in objs[0].data.polygons][:12])
for variant in ("plain","zmat"):
    fresh(); objs=import_fbx("models/Box.fbx",True)
    for o in objs: setmat(o, M("p",0xb08a55) if variant=="plain" else zmat("z",0xb08a55,0x8a6a3a))
    render("dbg_"+variant,objs)
