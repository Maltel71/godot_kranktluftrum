import bpy,mathutils
bpy.ops.wm.open_mainfile(filepath="C:/Users/birka/Downloads/Kränkt.blend")
for o in bpy.data.objects:
    print("OBJ",o.name,o.type,[round(x,1) for x in o.dimensions],o.parent.name if o.parent else None,[m.name for m in getattr(o.data,'materials',[]) if m][:3] if o.type=='MESH' else '')
