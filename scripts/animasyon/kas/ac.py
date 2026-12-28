import bpy,sys
g=sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=g+"/human-muscle-rig.glb")
for o in bpy.data.objects: print("OBJ",o.type,o.name,(len(o.data.vertices),len(o.data.polygons),[m.name for m in o.data.materials],[a.name for a in o.data.uv_layers],[a.name for a in o.data.attributes][:12],len(o.vertex_groups)) if o.type=="MESH" else "")
for a in bpy.data.actions: print("ACT",a.name,a.frame_range[:])
print("FPS",bpy.context.scene.render.fps)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-2])
