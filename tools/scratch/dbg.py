import bpy
bpy.ops.wm.open_mainfile(filepath="C:/Users/birka/Downloads/Kränkt.blend")
vl=bpy.context.view_layer
for o in bpy.data.objects:
    if o.type=='MESH':
        print("DBG",o.name,"hr",o.hide_render,"hv",o.hide_viewport,"vis",o.visible_get(),[c.name for c in o.users_collection],[m.type+':'+m.name for m in o.modifiers],o.display_type, [round(x,3) for x in o.scale], [round(x,1) for x in o.location])
def walk(lc,d=0):
    print("DBG LC",lc.name,"excl",lc.exclude,"hide",lc.hide_viewport, lc.collection.hide_render)
    for c in lc.children: walk(c)
walk(vl.layer_collection)
print("DBG scenes",[s.name for s in bpy.data.scenes])
