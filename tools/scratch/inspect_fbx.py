import bpy,sys,glob,os
S="C:/Users/birka/Desktop/saker/Kränktluftrum/"
files=sorted(glob.glob(S+"*.fbx")+glob.glob(S+"*/*.fbx"))
for f in files:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try: bpy.ops.import_scene.fbx(filepath=f)
    except Exception as e: print("ERR",f,e); continue
    ms=[o for o in bpy.context.scene.objects if o.type=='MESH']
    import mathutils
    mn=[1e9]*3;mx=[-1e9]*3;nv=0
    for o in ms:
        nv+=len(o.data.vertices)
        for c in o.bound_box:
            w=o.matrix_world@mathutils.Vector(c)
            for i in range(3): mn[i]=min(mn[i],w[i]);mx[i]=max(mx[i],w[i])
    mats=set(m.name for o in ms for m in o.data.materials if m)
    print("FBX",os.path.basename(f),"meshes",[o.name for o in ms][:6],"verts",nv,"size",[round(mx[i]-mn[i],2) for i in range(3)],"mats",list(mats)[:4])
