"""blender ... -P hizli_b.py -- cikti_klasor is.json : Workbench ile hızlı gri önizleme. is: [{mesh:npz(P|Y), f4:npz?, bas:npz?, bar:[x,y,z]?, ad:.., kam:[..]}]"""
import bpy,sys,json,math,numpy as np; from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:]; L=json.load(open(a[1])); sc=bpy.context.scene; [bpy.data.objects.remove(o) for o in list(sc.objects)]; sc.render.engine="BLENDER_WORKBENCH"; s=sc.display.shading; s.light="STUDIO"; s.color_type="SINGLE"; s.single_color=(.80,.83,.80); s.show_cavity=True; s.cavity_type="BOTH"; s.show_shadows=True; sc.display.render_aa="8"; sc.render.film_transparent=False; sc.world=bpy.data.worlds.new("w"); s.background_type="VIEWPORT"; s.background_color=(.05,.055,.05); sc.view_settings.view_transform="Standard"
c=bpy.data.cameras.new("c"); co=bpy.data.objects.new("c",c); sc.collection.objects.link(co); sc.camera=co; c.sensor_width=36; c.lens=85; c.sensor_fit="AUTO"
fm=bpy.data.meshes.new("z"); fm.from_pydata([(-3,-3,0),(3,-3,0),(3,3,0),(-3,3,0)],[],[(0,1,2,3)]); fo=bpy.data.objects.new("z",fm); sc.collection.objects.link(fo)
for w in L:
    for o in list(sc.objects):
        if o.name[0]=="q": bpy.data.objects.remove(o)
    K=np.load(w["mesh"]); P=(K["P"]+(K["N"]*np.load("w5_s_h.npy")[0][:,None]*.001 if "N" in K else 0)) if "P" in K else K["Y"]; Q=(np.load(w["f4"])["f4"] if w.get("f4") else np.load("B_din.npz")["Q"]).astype("i4"); m=bpy.data.meshes.new("q"); m.vertices.add(len(P)); m.vertices.foreach_set("co",P.astype("f4").ravel()); m.loops.add(Q.size); m.loops.foreach_set("vertex_index",Q.ravel()); m.polygons.add(len(Q)); m.polygons.foreach_set("loop_start",np.arange(0,Q.size,4)); m.update(calc_edges=True); m.shade_smooth(); o=bpy.data.objects.new("qf",m); sc.collection.objects.link(o)
    if w.get("bas"): H=np.load(w["bas"]); h=bpy.data.meshes.new("qb"); h.from_pydata(H["V"].tolist(),[],H["F"].tolist()); h.shade_smooth(); sc.collection.objects.link(bpy.data.objects.new("qb",h))
    if w.get("bar"): 
        bpy.ops.mesh.primitive_cylinder_add(radius=.014,depth=2.2,location=w["bar"],rotation=(0,math.pi/2,0)); bpy.context.object.name="qbar"
        if w.get("plaka",1): 
            for k in(1,-1): bpy.ops.mesh.primitive_cylinder_add(radius=.19,depth=.05,location=(k*.68,w["bar"][1],w["bar"][2]),rotation=(0,math.pi/2,0)); bpy.context.object.name="qpl"
    for ad,q,bo in w["kam"]:
        A,e=math.radians(q[0]),math.radians(q[1]); T=Vector((q[5] if len(q)>5 else 0,q[4] if len(q)>4 else 0,q[3])); co.location=T+Vector((math.sin(A)*math.cos(e),-math.cos(A)*math.cos(e),math.sin(e)))*q[2]; co.rotation_euler=(T-co.location).to_track_quat("-Z","Y").to_euler(); sc.render.resolution_x,sc.render.resolution_y=bo; fo.hide_render=q[1]<0; sc.render.filepath=f"{a[0]}/{ad}.png"; bpy.ops.render.render(write_still=True)
