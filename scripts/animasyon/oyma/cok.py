"""blender -b --factory-startup -P cok.py -- din.npz durus.npz h.npy CIKTI_KLASORU ad=kamera=isik[=GxY] ...   (tek açılışta çok görüntü)
kamera: 'k6:...' (6 numaranın kamerası) ya da aci:yuk:uzak:hedefz[:hedefy[:hedefx]].  isik: ust | yan | on | arka7 (son çizim ışığı)
Ortam: DUZ=1 düz gri, çizgi/lif/boya yok. KUTLE=1 oyma da yok, yalnız kütle (h yumuşatılır). DOKU=onek DOKU_RESIM=png ayrıntı katmanı. KATMAN=katman.npz (bir.py) çok görünüşlü ayrıntı. BAS=baş ağı. ORNEK, POZ, BAKIS, DUNYA, KOYU, TON, LIF, LIFK, CIZGI, CIZK, FON, ANA, DOL, ALT, ZEMIN (z, yoksa zemin yok)"""
import bpy,sys,os,math,numpy as np
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:]; E=lambda k,v:float(os.environ.get(k,v)); duz=bool(os.environ.get("DUZ")); kut=bool(os.environ.get("KUTLE"))
D=np.load(a[0]); Q=D["Q"]; K=np.load(a[1]); h,to=np.load(a[2]).astype("f4"); N,P0=K["N"],K["P"]; n_=len(P0)
if kut: # oymayı at, kütleyi bırak: komşu ortalaması
    e=np.concatenate([Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,3]],Q[:,[3,0]]]); i=np.r_[e[:,0],e[:,1]]; j=np.r_[e[:,1],e[:,0]]; say=np.maximum(np.bincount(i,minlength=n_),1)
    for _ in range(90): h=.4*h+.6*np.bincount(i,h[j],n_)/say
P=P0+N*(h*.001)[:,None]
sc=bpy.context.scene; [bpy.data.objects.remove(o) for o in list(sc.objects)]
me=bpy.data.meshes.new("f"); me.vertices.add(n_); me.vertices.foreach_set("co",P.astype("f4").ravel()); me.loops.add(Q.size); me.loops.foreach_set("vertex_index",Q.ravel()); me.polygons.add(len(Q)); me.polygons.foreach_set("loop_start",np.arange(0,Q.size,4)); me.update(calc_edges=True); me.shade_smooth()
o=bpy.data.objects.new("f",me); sc.collection.objects.link(o)
def ozn(ad,v,t="FLOAT"): x=me.attributes.new(ad,t,"POINT"); x.data.foreach_set("vector" if t=="FLOAT2" else "value",np.asarray(v,"f4").ravel())
m=bpy.data.materials.new("m"); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n["Principled BSDF"]; b.inputs["Roughness"].default_value=.5; b.inputs["Specular IOR Level"].default_value=.35; me.materials.append(m)
gr=E("BASGRI",.262); GRI=(gr*.965,gr*1.03,gr*.975,1)
def oku(ad): x=n.new("ShaderNodeAttribute"); x.attribute_name=ad; return x
def M(op,*p):
    x=n.new("ShaderNodeMath"); x.operation=op
    for i,v in enumerate(p):
        if isinstance(v,(int,float)): x.inputs[i].default_value=v
        else: l.new(v,x.inputs[i])
    return x.outputs[0]
if duz or kut: b.inputs["Base Color"].default_value=GRI
else:
    dk=os.environ.get("DOKU"); gl=np.clip(np.load(dk+"_golge.npy"),0,1) if dk and os.path.exists(dk+"_golge.npy") else np.zeros(n_,"f4")
    ozn("kav",np.clip(.62+.30*to+.03*np.minimum(h,3),0,1)*(1-.5*gl)); r=n.new("ShaderNodeValToRGB"); k_=E("KOYU",.07); r.color_ramp.elements[0].color=(k_,k_*1.03,k_*1.08,1); ak=E('ACIK',.335); r.color_ramp.elements[1].color=(ak*.98,ak*1.045,ak*.99,1); r.color_ramp.elements[1].position=.80; l.new(oku("kav").outputs["Fac"],r.inputs[0]); l.new(r.outputs[0],b.inputs["Base Color"])
    if os.environ.get("KATMAN"): # her görünüşün kendi yeri ve ağırlığı; toplamı 1'i geçmez
        KT=np.load(os.environ["KATMAN"]); top=[None]*3; b.inputs["Specular IOR Level"].default_value=E("PARLAK",.45); b.inputs["Roughness"].default_value=E("MAT",.42)
        for i,ad in enumerate(KT["ad"]):
            ozn(f"u{i}",KT[f"uv{i}"],"FLOAT2"); ozn(f"w{i}",KT[f"w{i}"]); ti=n.new("ShaderNodeTexImage"); ti.image=bpy.data.images.load(os.path.join(os.path.dirname(os.environ["KATMAN"]),str(ad)),check_existing=True); ti.image.colorspace_settings.name="Non-Color"; ti.interpolation="Cubic"; l.new(oku(f"u{i}").outputs["Vector"],ti.inputs["Vector"]); s=n.new("ShaderNodeSeparateColor"); l.new(ti.outputs[0],s.inputs[0]); w=oku(f"w{i}").outputs["Fac"]
            for j,v in enumerate((s.outputs[0],M("SUBTRACT",s.outputs[1],.5),M("SUBTRACT",s.outputs[2],.5))): q=M("MULTIPLY",v,w); top[j]=q if top[j] is None else M("ADD",top[j],q)
        cz,lf,tn=top
        if "YS" in KT:   # yuzey.py: yüzeye işlenmiş ana sınırlar (işaretli mesafe, mm); o bölgede resmin çizgisi silinir
            [ozn(k,KT[k]) for k in KT.files if k[0]=="Y"]; ys=oku("YS").outputs["Fac"]; k_=lambda g:M("MULTIPLY_ADD",ys,-g,1.); yc=None
            for i in range(sum(k[:2]=="YD" for k in KT.files)): x=M("DIVIDE",oku(f"YD{i}").outputs["Fac"],E("KALIN",1.)); q=M("MULTIPLY",oku(f"YG{i}").outputs["Fac"],M("EXPONENT",M("MULTIPLY",M("MULTIPLY",x,x),-1.))); yc=q if yc is None else M("MAXIMUM",yc,q)
            cz=M("ADD",M("MULTIPLY",cz,k_(E("SILC",1.))),M("MULTIPLY",yc,E("YCIZ",.95))); lf=M("MULTIPLY",lf,k_(E("SILL",.05))); tn=M("ADD",M("MULTIPLY",tn,k_(E("SILT",.85))),oku("YT").outputs["Fac"])
        ca=M("MULTIPLY",M("MULTIPLY_ADD",tn,E("TON",1.),1.),M("MULTIPLY",M("MULTIPLY_ADD",lf,E("LIF",.5),1.),M("MULTIPLY_ADD",cz,-E("CIZGI",.8),1.)))
        v=n.new("ShaderNodeVectorMath"); v.operation="SCALE"; l.new(r.outputs[0],v.inputs[0]); l.new(ca,v.inputs["Scale"]); l.new(v.outputs[0],b.inputs["Base Color"])
        bu=n.new("ShaderNodeBump"); bu.inputs["Strength"].default_value=1.; bu.inputs["Distance"].default_value=.001; l.new(M("ADD",M("MULTIPLY",lf,E("LIFK",.6)),M("MULTIPLY",cz,-E("CIZK",.5))),bu.inputs["Height"]); l.new(bu.outputs[0],b.inputs["Normal"])
    elif dk:
        ozn("kuv",np.load(dk+"_uv.npy"),"FLOAT2"); ozn("kw",np.clip((np.load(dk+"_wd.npy")-.25)/.5,0,1)); ozn("kg",1-.93*gl); w=oku("kw").outputs["Fac"]; g=oku("kg").outputs["Fac"]
        ti=n.new("ShaderNodeTexImage"); ti.image=bpy.data.images.load(os.environ["DOKU_RESIM"]); ti.image.colorspace_settings.name="Non-Color"; ti.interpolation="Cubic"; l.new(oku("kuv").outputs["Vector"],ti.inputs["Vector"]); s=n.new("ShaderNodeSeparateColor"); l.new(ti.outputs[0],s.inputs[0]); cz=s.outputs[0]; lf=M("SUBTRACT",s.outputs[1],.5); tn=M("SUBTRACT",s.outputs[2],.5)
        ca=M("MULTIPLY",M("MULTIPLY_ADD",tn,E("TON",1.),1.),M("MULTIPLY",M("MULTIPLY_ADD",lf,E("LIF",.85),1.),M("MULTIPLY_ADD",cz,-E("CIZGI",.8),1.))); ca=M("MULTIPLY",M("MULTIPLY_ADD",M("SUBTRACT",ca,1.),w,1.),g)
        v=n.new("ShaderNodeVectorMath"); v.operation="SCALE"; l.new(r.outputs[0],v.inputs[0]); l.new(ca,v.inputs["Scale"]); l.new(v.outputs[0],b.inputs["Base Color"]); l.new(M("MULTIPLY",g,.35),b.inputs["Specular IOR Level"])
        bu=n.new("ShaderNodeBump"); bu.inputs["Strength"].default_value=1.; bu.inputs["Distance"].default_value=.001; l.new(M("MULTIPLY",M("ADD",M("MULTIPLY",lf,E("LIFK",.9)),M("MULTIPLY",cz,-E("CIZK",.55))),w),bu.inputs["Height"]); l.new(bu.outputs[0],b.inputs["Normal"])
b.inputs["Emission Color"].default_value=(.95,1,.96,1); b.inputs["Emission Strength"].default_value=E("OZ",0) # gölge tabanı: yalnız figürde
if os.environ.get("BAS"):
    H=np.load(os.environ["BAS"]); hm=bpy.data.meshes.new("b"); hm.from_pydata(H["V"].tolist(),[],H["F"].tolist()); hm.shade_smooth(); ho=bpy.data.objects.new("b",hm); sc.collection.objects.link(ho); ss=ho.modifiers.new("s","SUBSURF"); ss.render_levels=1; bm=bpy.data.materials.new("b"); bm.use_nodes=True; q=bm.node_tree.nodes["Principled BSDF"]; q.inputs["Base Color"].default_value=GRI; q.inputs["Roughness"].default_value=.5; q.inputs["Specular IOR Level"].default_value=.35; hm.materials.append(bm)
    if "MAL" in H:
        panel=bm.copy()
        panel.name="Yan panel"
        pq=panel.node_tree.nodes["Principled BSDF"]
        pq.inputs["Base Color"].default_value=tuple(c*.54 for c in GRI[:3])+(1,)
        pq.inputs["Roughness"].default_value=.56
        hm.materials.append(panel)
        hm.polygons.foreach_set("material_index",np.ascontiguousarray(H["MAL"],dtype=np.int32))
        hm.update()
    def yerel_ton(mat,key,ratio):
        hm.attributes.new(key,"FLOAT","POINT").data.foreach_set("value",H[key])
        t=mat.node_tree
        ton=t.nodes.new("ShaderNodeAttribute")
        ton.attribute_name=key
        mul=t.nodes.new("ShaderNodeVectorMath")
        mul.operation="SCALE"
        mul.inputs[0].default_value=tuple(ratio*c for c in GRI[:3])
        t.links.new(ton.outputs["Fac"],mul.inputs["Scale"])
        t.links.new(mul.outputs[0],t.nodes["Principled BSDF"].inputs["Base Color"])
    if "TON" in H: yerel_ton(bm,"TON",1)
    if "MAL" in H and "PANEL" in H: yerel_ton(panel,"PANEL",.54)
if os.environ.get("ZEMIN"):
    z=E("ZEMIN",0); f=bpy.data.meshes.new("z"); f.from_pydata([(-30,-30,z),(30,-30,z),(30,30,z),(-30,30,z)],[],[(0,1,2,3)]); fo=bpy.data.objects.new("z",f); sc.collection.objects.link(fo); fm=bpy.data.materials.new("z"); fm.use_nodes=True; q=fm.node_tree.nodes["Principled BSDF"]; q.inputs["Base Color"].default_value=(.016,.0172,.0165,1); q.inputs["Roughness"].default_value=1; q.inputs["Specular IOR Level"].default_value=0; q.inputs["Emission Color"].default_value=(.85,1,.93,1); q.inputs["Emission Strength"].default_value=E("FON",.018); f.materials.append(fm)
w_=bpy.data.worlds.new("w"); sc.world=w_; w_.use_nodes=True; d_=E("DUNYA",.17); w_.node_tree.nodes["Background"].inputs[0].default_value=(d_,d_*1.045,d_*1.01,1)
sc.render.engine="CYCLES"; sc.cycles.samples=int(E("ORNEK",24)); sc.cycles.use_denoising=True; sc.render.use_persistent_data=True; sc.view_settings.view_transform="AgX"; sc.view_settings.look=os.environ.get("BAKIS","AgX - High Contrast"); sc.view_settings.exposure=E("POZ",-.56); sc.render.film_transparent=True; sc.render.image_settings.color_mode="RGBA"
try: pr=bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type="CUDA"; pr.get_devices(); [setattr(d,"use",d.type=="CUDA") for d in pr.devices]; sc.cycles.device="GPU"
except Exception as x: print("gpu",x)
c=bpy.data.cameras.new("c"); co=bpy.data.objects.new("c",c); sc.collection.objects.link(co); sc.camera=co; LL=[]
# ışıklar kameraya göredir: (sağ, kameraya doğru, yukarı, güç, boy)
IS={"arka7":[(-.45,E("ANAY",2.1),E("ANAZ",2.1),E("ANA",92),1.5),(1.9,2.2,E("DOLZ",.7),E("DOL",29),2.2),(-1.9,2.2,E("DOLZ",.7),E("DOL",29),2.2),(0,2.6,-.1,E("ALT",8),1.6),(1.5,-1.9,1.6,E("KENAR",9),.9),(-1.9,-1.6,1.,E("KENAR",9)*.7,.9)],"ust":[(0,1.0,2.9,150,1.),(0,2.6,.3,12,2.)],"yan":[(-2.6,.7,.9,130,.8),(2.,2.,.4,9,2.)],"on":[(0,3.0,1.0,130,2.6)]}
for t in a[4:]:
    ad,kam,isik,*bo=t.split("="); W_,H_=map(int,(bo[0] if bo else "900x900").split("x"))
    for x in LL: bpy.data.objects.remove(x)
    LL=[]
    if kam[0]=="k": f_,e_,uz,hz=[float(x) for x in kam.split(":")[1:]]; A=0.; T=Vector((0,0,hz)); LT=Vector((0,-.1,.35)); c.sensor_fit="HORIZONTAL"; c.sensor_width=36; c.lens=36*f_/1280
    else: q=[float(x) for x in kam.split(":")]; A,e_=math.radians(q[0]),math.radians(q[1]); uz=q[2]; T=Vector((q[5] if len(q)>5 else 0,q[4] if len(q)>4 else 0,q[3])); LT=T; c.sensor_fit="AUTO"; c.sensor_width=36; c.lens=85
    co.location=T+Vector((math.sin(A)*math.cos(e_),-math.cos(A)*math.cos(e_),math.sin(e_)))*uz; co.rotation_euler=(T-co.location).to_track_quat("-Z","Y").to_euler()
    R=Vector((math.cos(A),math.sin(A),0)); U=Vector((math.sin(A),-math.cos(A),0))
    for sx,uy,z,guc,boy in IS[isik]: L=bpy.data.lights.new("l","AREA"); L.energy=guc; L.size=boy; lo=bpy.data.objects.new("l",L); sc.collection.objects.link(lo); lo.location=LT+R*sx+U*uy+Vector((0,0,z)); lo.rotation_euler=(LT-lo.location).to_track_quat("-Z","Y").to_euler(); LL.append(lo)
    sc.render.resolution_x,sc.render.resolution_y=W_,H_; sc.render.filepath=os.path.join(a[3],ad+".png"); bpy.ops.render.render(write_still=True)
