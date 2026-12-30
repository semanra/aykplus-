"""blender -b --factory-startup -P ciz.py -- din.npz durus.npz h.npy cikti.png aci:yuk:uzak:hedefz[:hedefy] W H ornek"""
import bpy,sys,os,numpy as np,math
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:]; D=np.load(a[0]); Q=D["Q"]; K=np.load(a[1]); h,to=np.load(a[2]); P=K["P"]+K["N"]*(h*.001)[:,None]
sc=bpy.context.scene; [bpy.data.objects.remove(o) for o in list(sc.objects)]
me=bpy.data.meshes.new("f"); me.vertices.add(len(P)); me.vertices.foreach_set("co",P.astype("f4").ravel()); me.loops.add(Q.size); me.loops.foreach_set("vertex_index",Q.ravel()); me.polygons.add(len(Q)); me.polygons.foreach_set("loop_start",np.arange(0,Q.size,4)); me.update(calc_edges=True); me.shade_smooth()
ka=me.attributes.new("kav","FLOAT","POINT"); ka.data.foreach_set("value",np.clip(.62+(.30 if os.environ.get("ISIK") in("6","7") else .24)*to+.03*np.minimum(h,3),0,1).astype("f4"))
o=bpy.data.objects.new("f",me); sc.collection.objects.link(o)
m=bpy.data.materials.new("m"); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n["Principled BSDF"]; b.inputs["Roughness"].default_value=.50; b.inputs["Specular IOR Level"].default_value=.35
at=n.new("ShaderNodeAttribute"); at.attribute_name="kav"; r=n.new("ShaderNodeValToRGB"); _k=float(os.environ.get('KOYU',.035)); r.color_ramp.elements[0].color=(_k,_k*1.03,_k*1.08,1); r.color_ramp.elements[1].color=(.335,.35,.34,1); r.color_ramp.elements[1].position=.80; l.new(at.outputs["Fac"],r.inputs[0]); l.new(r.outputs[0],b.inputs["Base Color"]); so=me.attributes.new("sol","FLOAT","POINT"); z0=D["P"][:,2]; ZA,ZU=float(a[8]) if len(a)>8 else .50,float(a[9]) if len(a)>9 else 1.30; sv=np.clip((z0-ZA+.05)/.07,0,1)*np.clip((ZU+.05-z0)/.07,0,1); so.data.foreach_set("value",(sv*sv*(3-2*sv)).astype("f4"))

if os.environ.get("DOKU"): # ince çizgi + lif katmanı (doku.py), kare konumuyla yapışır
    e_=lambda k,v:float(os.environ.get(k,v)); uv=np.load(os.environ["DOKU"]+"_uv.npy"); wd=np.load(os.environ["DOKU"]+"_wd.npy"); gl_=np.load(os.environ["DOKU"]+"_golge.npy"); ka.data.foreach_set("value",(np.clip(.62+.30*to+.03*np.minimum(h,3),0,1)*(1-.5*gl_)).astype("f4")); ka2=me.attributes.new("kuv","FLOAT2","POINT"); ka2.data.foreach_set("vector",uv.ravel()); ka3=me.attributes.new("kw","FLOAT","POINT"); ka3.data.foreach_set("value",np.clip((wd-.25)/.5,0,1))
    def M(op,p,q=None,s=None):
        x=n.new("ShaderNodeMath"); x.operation=op
        for i,v in enumerate((p,q,s)):
            if v is None: continue
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: l.new(v,x.inputs[i])
        return x.outputs[0]
    u_=n.new("ShaderNodeAttribute"); u_.attribute_name="kuv"; w_=n.new("ShaderNodeAttribute"); w_.attribute_name="kw"; ti=n.new("ShaderNodeTexImage"); ti.image=bpy.data.images.load(os.environ["DOKU_RESIM"]); ti.image.colorspace_settings.name="Non-Color"; ti.interpolation="Cubic"; l.new(u_.outputs["Vector"],ti.inputs["Vector"]); sp=n.new("ShaderNodeSeparateColor"); l.new(ti.outputs[0],sp.inputs[0]); cz,lf,tn=sp.outputs[0],sp.outputs[1],sp.outputs[2]
    lf=M("SUBTRACT",lf,.5); tn=M("SUBTRACT",tn,.5); ca=M("MULTIPLY",M("MULTIPLY_ADD",tn,e_("TON",.9),1.),M("MULTIPLY",M("MULTIPLY_ADD",lf,e_("LIF",1.1),1.),M("MULTIPLY_ADD",cz,-e_("CIZGI",.8),1.))); ca=M("MULTIPLY_ADD",M("SUBTRACT",ca,1.),w_.outputs["Fac"],1.)
    vm=n.new("ShaderNodeVectorMath"); vm.operation="SCALE"; ka4=me.attributes.new("kg","FLOAT","POINT"); ka4.data.foreach_set("value",(1-.93*np.clip(gl_,0,1)).astype("f4")); g_=n.new("ShaderNodeAttribute"); g_.attribute_name="kg"; l.new(M("MULTIPLY",g_.outputs["Fac"],.35),b.inputs["Specular IOR Level"]); l.new(r.outputs[0],vm.inputs[0]); l.new(M("MULTIPLY",ca,g_.outputs["Fac"]),vm.inputs["Scale"]); l.new(vm.outputs[0],b.inputs["Base Color"])
    bu=n.new("ShaderNodeBump"); bu.inputs["Strength"].default_value=1.; bu.inputs["Distance"].default_value=.001; l.new(M("MULTIPLY",M("ADD",M("MULTIPLY",lf,e_("LIFK",1.1)),M("MULTIPLY",cz,-e_("CIZK",.55))),w_.outputs["Fac"]),bu.inputs["Height"]); l.new(bu.outputs[0],b.inputs["Normal"])
s_=n.new("ShaderNodeAttribute"); s_.attribute_name="sol"; em=n.new("ShaderNodeBsdfTransparent"); mx=n.new("ShaderNodeMixShader"); ge=n.new("ShaderNodeNewGeometry"); mt=n.new("ShaderNodeMath"); mt.operation="SUBTRACT"; mt.use_clamp=True; l.new(s_.outputs["Fac"],mt.inputs[0]); l.new(ge.outputs["Backfacing"],mt.inputs[1]); l.new(mt.outputs[0],mx.inputs[0]); l.new(em.outputs[0],mx.inputs[1]); l.new(b.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],n["Material Output"].inputs[0]); me.materials.append(m)
import os
if os.environ.get("BAS"): # baş: konumu hazır ağ
    H=np.load(os.environ["BAS"]); hm=bpy.data.meshes.new("b"); hm.from_pydata(H["V"].tolist(),[],H["F"].tolist()); hm.shade_smooth(); ho=bpy.data.objects.new("b",hm); sc.collection.objects.link(ho); ss=ho.modifiers.new("s","SUBSURF"); ss.render_levels=1; bm=bpy.data.materials.new("b"); bm.use_nodes=True; bp=bm.node_tree.nodes["Principled BSDF"]; bp.inputs["Base Color"].default_value=(.27,.282,.274,1); bp.inputs["Roughness"].default_value=.5; bp.inputs["Specular IOR Level"].default_value=.35; hm.materials.append(bm)
c=bpy.data.cameras.new("c"); co=bpy.data.objects.new("c",c); sc.collection.objects.link(co); sc.camera=co; c.lens=85
q=[float(x) for x in (a[4] if a[4][0]!='k' else '0:5:3:.4').split(":")]; az,el,uz,hz=q[:4]; hy=q[4] if len(q)>4 else 0; T=Vector((0,hy,hz)); A,E=math.radians(az),math.radians(el); co.location=T+Vector((math.sin(A)*math.cos(E),-math.cos(A)*math.cos(E),math.sin(E)))*uz; co.rotation_euler=(T-co.location).to_track_quat("-Z","Y").to_euler()
if a[4].startswith("k"): # 6 numaranın kamerası: k6:f:yükselti(rad):uzaklık:hedefz
    f_,e_,d_,h_=[float(x) for x in a[4].split(":")[1:]]; T=Vector((0,0,h_)); A,E=0.,e_; co.location=T+Vector((0,-math.cos(E),math.sin(E)))*d_; co.rotation_euler=(T-co.location).to_track_quat("-Z","Y").to_euler(); c.sensor_fit="HORIZONTAL"; c.sensor_width=36; c.lens=36*f_/1280; T=Vector((0,-.1,.35))
def isik(yer,guc,boy):
    L=bpy.data.lights.new("l","AREA"); L.energy=guc; L.size=boy; lo=bpy.data.objects.new("l",L); sc.collection.objects.link(lo); R=Vector((math.cos(A),math.sin(A),0)); U=Vector((math.sin(A),-math.cos(A),0)); lo.location=T+R*yer[0]+U*yer[1]+Vector((0,0,yer[2])); lo.rotation_euler=(T-lo.location).to_track_quat("-Z","Y").to_euler()
if os.environ.get("ISIK")=="7": isik((-.45,2.1,2.1),float(os.environ.get("ANA",105)),1.5); isik((1.9,2.2,.7),float(os.environ.get("DOL",42)),2.2); isik((-1.9,2.2,.7),float(os.environ.get("DOL",42)),2.2); isik((0,2.6,-.1),float(os.environ.get("ALT",14)),1.6); isik((1.5,-1.9,1.6),16,.9); isik((-1.9,-1.6,1.0),10,.9)
elif os.environ.get("ISIK")=="6": isik((-.55,1.6,2.35),108,.8); isik((2.2,1.7,.5),13,1.4); isik((-2.0,1.5,.5),15,1.2); isik((1.5,-1.9,1.6),20,.9); isik((-1.9,-1.6,1.0),12,.9)
else: isik((-1.0,1.5,2.4),135,.9); isik((2.4,1.4,.5),20,2.2); isik((1.5,-1.9,1.6),75,.7); isik((-1.9,-1.6,1.0),45,.7)
if len(a)>11: # zemin + koyu fon
    zz=float(a[11]); f=bpy.data.meshes.new("z"); f.from_pydata([(-30,-30,zz),(30,-30,zz),(30,30,zz),(-30,30,zz)],[],[(0,1,2,3)]); fo=bpy.data.objects.new("z",f); sc.collection.objects.link(fo); fm=bpy.data.materials.new("z"); fm.use_nodes=True; q_=fm.node_tree.nodes["Principled BSDF"]; q_.inputs["Base Color"].default_value=(.016,.0172,.0165,1); q_.inputs["Roughness"].default_value=1; q_.inputs["Specular IOR Level"].default_value=0; q_.inputs["Emission Color"].default_value=(.85,1,.93,1); q_.inputs["Emission Strength"].default_value=float(os.environ.get("FON",.011)) if os.environ.get("ISIK") in("6","7") else 0; f.materials.append(fm)
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(lambda q:(q,q*1.05,q*1.12,1))(float(os.environ.get("DUNYA",.03)))
sc.render.engine="CYCLES"; sc.cycles.samples=int(a[7]); sc.cycles.use_denoising=True; sc.view_settings.view_transform="AgX"; sc.view_settings.look=os.environ.get("BAKIS","AgX - High Contrast"); sc.view_settings.exposure=float(a[10]) if len(a)>10 else .1; sc.render.film_transparent=True; sc.render.image_settings.color_mode='RGBA'
try:
    pr=bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type="CUDA"; pr.get_devices(); [setattr(d,"use",d.type=="CUDA") for d in pr.devices]; sc.cycles.device="GPU"
except Exception as e: print("gpu",e)
sc.render.resolution_x,sc.render.resolution_y=int(a[5]),int(a[6]); sc.render.filepath=a[3]; bpy.ops.render.render(write_still=True)
