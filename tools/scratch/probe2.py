import bpy,math,mathutils,os
OUT="C:/Users/birka/AppData/Local/Temp/claude/s/225899385453/scratchpad/probe2/"
os.makedirs(OUT,exist_ok=True)
groups={"mig":["Cube","Plane.004","Plane.005"],"heli":["Cube.001","chopper-blades-spinning-400x400","chopper-blades-spinning-400x400.001"],"heli_nobl":["Cube.001"],"truck":["Turret_Disk","Missile_Turret"],"truck_only":["Turret_Disk"],"turret":["Missile_Turret"],"saab":["SAAB_21","SAAB_21.001"]}
for g,names in groups.items():
    bpy.ops.wm.open_mainfile(filepath="C:/Users/birka/Downloads/Kränkt.blend")
    sc=bpy.context.scene
    for o in list(bpy.data.objects):
        if o.type in('LIGHT','CAMERA') : bpy.data.objects.remove(o)
    for o in bpy.data.objects:
        if o.type=='MESH': o.hide_render = o.name not in names
    for o in bpy.data.objects:
        if o.type=='ARMATURE': o.hide_render=True
    try: sc.render.engine='BLENDER_EEVEE'
    except: pass
    sc.render.film_transparent=True; sc.render.resolution_x=sc.render.resolution_y=500
    w=bpy.data.worlds.new("w"); w.use_nodes=True; sc.world=w
    ld=bpy.data.lights.new("s","SUN"); ld.energy=3
    lo=bpy.data.objects.new("s",ld); sc.collection.objects.link(lo); lo.rotation_euler=(math.radians(40),0,math.radians(-35))
    mn=mathutils.Vector((1e9,)*3);mx=mathutils.Vector((-1e9,)*3)
    for o in bpy.data.objects:
        if o.name in names:
            for c in o.bound_box:
                v=o.matrix_world@mathutils.Vector(c); mn=mathutils.Vector(map(min,mn,v));mx=mathutils.Vector(map(max,mx,v))
    print("BB",g,tuple(round(x,1) for x in mn),tuple(round(x,1) for x in mx))
    ctr=(mn+mx)/2
    cd=bpy.data.cameras.new("c"); cd.type='ORTHO'; cd.ortho_scale=max(mx.x-mn.x,mx.y-mn.y)*1.1
    co=bpy.data.objects.new("c",cd); sc.collection.objects.link(co); sc.camera=co; co.location=(ctr.x,ctr.y,mx.z+100)
    sc.render.filepath=OUT+g+".png"; bpy.ops.render.render(write_still=True)
    for o in bpy.data.objects:
        if o.type=='MESH' and o.name in names: print("MAT",g,o.name,[(m.name,[n.image.filepath for n in m.node_tree.nodes if n.type=='TEX_IMAGE']) for m in o.data.materials if m and m.node_tree], o.rotation_euler[:], o.parent.name if o.parent else '')
