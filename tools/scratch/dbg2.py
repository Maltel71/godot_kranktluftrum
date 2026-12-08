import bpy,mathutils
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath="C:/Users/birka/Desktop/saker/Kränktluftrum/bomb.fbx")
for o in bpy.data.objects:
    if o.type=='MESH':
        w=[o.matrix_world@mathutils.Vector(c) for c in o.bound_box]
        print("DBG",o.name,[round(min(v[i] for v in w),2) for i in range(3)],[round(max(v[i] for v in w),2) for i in range(3)])
