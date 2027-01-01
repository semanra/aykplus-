"""blender -b --factory-startup -P renkcek.py -- din.npz durus.npz h.npy renk.npy BAS.npz CIKTI ad=kamera=x=GxY ... : ışıksız düz renk geçişi (köşe rengi; RGBA, çizgisel değer = dosya değeri). Kamera tanımı cok.py ile aynı."""
import bpy,sys,os,math,numpy as np; from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:]; Q=np.load(a[0])["Q"]; K=np.load(a[1]); h=np.load(a[2])[0]; P=K["P"]+K["N"]*(h*.001)[:,None]; C=np.load(a[3]).astype("f4"); n_=len(P); sc=bpy.context.scene; [bpy.data.objects.remove(o) for o in list(sc.objects)]
me=bpy.data.meshes.new("f"); me.vertices.add(n_); me.vertices.foreach_set("co",P.astype("f4").ravel()); me.loops.add(Q.size); me.loops.foreach_set("vertex_index",Q.ravel()); me.polygons.add(len(Q)); me.polygons.foreach_set("loop_start",np.arange(0,Q.size,4)); me.update(calc_edges=True); me.shade_smooth(); o=bpy.data.objects.new("f",me); sc.collection.objects.link(o)
def mat(ozel):
    m=bpy.data.materials.new("m"); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=t.nodes.new("ShaderNodeEmission"); u=t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(e.outputs[0],u.inputs[0]); e.inputs[0].default_value=(0,0,0,1)
    if ozel: x=t.nodes.new("ShaderNodeAttribute"); x.attribute_name="renk"; t.links.new(x.outputs["Vector"],e.inputs[0])
    return m
x=me.attributes.new("renk","FLOAT_VECTOR","POINT"); x.data.foreach_set("vector",C.ravel()); me.materials.append(mat(1))
H=np.load(a[4]); hm=bpy.data.meshes.new("b"); hm.from_pydata(H["V"].tolist(),[],H["F"].tolist()); hm.shade_smooth(); ho=bpy.data.objects.new("b",hm); sc.collection.objects.link(ho); ss=ho.modifiers.new("s","SUBSURF"); ss.render_levels=1; hm.materials.append(mat(0))
if os.environ.get("BAR"): sys.path.insert(0,os.getcwd()); import bar; bar.kur(sc,[float(q) for q in os.environ["BAR"].split(",")],mat(0),mat(0))
if os.environ.get("ZEMIN"): z=float(os.environ["ZEMIN"]); f=bpy.data.meshes.new("z"); f.from_pydata([(-3,-3,z),(3,-3,z),(3,3,z),(-3,3,z)],[],[(0,1,2,3)]); fo=bpy.data.objects.new("z",f); sc.collection.objects.link(fo); fo.is_holdout=True
sc.render.engine="CYCLES"; sc.cycles.samples=int(os.environ.get("ORNEKR",12)); sc.cycles.use_denoising=False; sc.cycles.max_bounces=0; sc.view_settings.view_transform="Raw"; sc.view_settings.look="None"; sc.render.film_transparent=True; sc.render.image_settings.color_mode="RGBA"; sc.render.use_persistent_data=True
try: pr=bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type="CUDA"; pr.get_devices(); [setattr(d,"use",d.type=="CUDA") for d in pr.devices]; sc.cycles.device="GPU"
except Exception as e_: print("gpu",e_)
c=bpy.data.cameras.new("c"); co=bpy.data.objects.new("c",c); sc.collection.objects.link(co); sc.camera=co; c.sensor_fit="AUTO"; c.sensor_width=36; c.lens=85
for t in a[6:]:
    ad,kam,_,bo=t.split("="); W_,H_=map(int,bo.split("x")); q=[float(x) for x in kam.split(":")]; A,e_=math.radians(q[0]),math.radians(q[1]); T=Vector((q[5] if len(q)>5 else 0,q[4] if len(q)>4 else 0,q[3])); co.location=T+Vector((math.sin(A)*math.cos(e_),-math.cos(A)*math.cos(e_),math.sin(e_)))*q[2]; co.rotation_euler=(T-co.location).to_track_quat("-Z","Y").to_euler(); sc.render.resolution_x,sc.render.resolution_y=W_,H_; sc.render.filepath=os.path.join(a[5],ad+".png"); bpy.ops.render.render(write_still=True)
