import bpy,mathutils,sys
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath="C:/Users/birka/Desktop/saker/Kränktluftrum/KV_2.fbx")
for o in bpy.context.scene.objects:
    if o.type=='MESH':
        ws=[o.matrix_world@mathutils.Vector(c) for c in o.bound_box]
        print("OBJ",o.name,[tuple(round(min(w[i] for w in ws),1) for i in range(3)),tuple(round(max(w[i] for w in ws),1) for i in range(3))],[m.name for m in o.data.materials])
