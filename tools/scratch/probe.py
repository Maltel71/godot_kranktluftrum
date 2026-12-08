import bpy,sys,glob,os,math,mathutils
S="C:/Users/birka/Desktop/saker/Kränktluftrum/"
OUT="C:/Users/birka/AppData/Local/Temp/claude/s/225899385453/scratchpad/probe/"
os.makedirs(OUT,exist_ok=True)
files=sorted(glob.glob(S+"*.fbx")+glob.glob(S+"*/*.fbx"))
def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    try: sc.render.engine='BLENDER_EEVEE'
    except: sc.render.engine='BLENDER_EEVEE_NEXT'
    sc.render.film_transparent=True
    sc.render.resolution_x=sc.render.resolution_y=400
    w=bpy.data.worlds.new("w"); w.use_nodes=True; sc.world=w
    w.node_tree.nodes['Background'].inputs[1].default_value=1.0
    return sc
for f in files:
    sc=setup()
    try: bpy.ops.import_scene.fbx(filepath=f)
    except Exception as e: print("ERR",f); continue
    ms=[o for o in sc.objects if o.type=='MESH']
    mn=mathutils.Vector((1e9,)*3);mx=mathutils.Vector((-1e9,)*3)
    for o in ms:
        for c in o.bound_box:
            w=o.matrix_world@mathutils.Vector(c)
            mn=mathutils.Vector(map(min,mn,w));mx=mathutils.Vector(map(max,mx,w))
    ctr=(mn+mx)/2; span=max(mx.x-mn.x,mx.y-mn.y,1e-3)
    ld=bpy.data.lights.new("s","SUN"); ld.energy=3
    lo=bpy.data.objects.new("s",ld); sc.collection.objects.link(lo); lo.rotation_euler=(math.radians(40),0,math.radians(-35)) ; 
    cd=bpy.data.cameras.new("c"); cd.type='ORTHO'; cd.ortho_scale=span*1.1
    co=bpy.data.objects.new("c",cd); sc.collection.objects.link(co); sc.camera=co
    co.location=(ctr.x,ctr.y,mx.z+50)
    n=os.path.basename(f)[:20].replace(" ","_")
    sc.render.filepath=OUT+n+".png"; bpy.ops.render.render(write_still=True)
    print("DONE",n)
