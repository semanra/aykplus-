import time; T00=time.time()
"""blender ... -P film_b.py -- is.json : sahneyi bir kez kurar (cok.py), her karede gövdeyi, başı, barı, lif gerilmesini ve ışık maskesini günceller. is: {ilk,bas,kareler:[{npz,maske,ad}],kam,bo,cik,bar}"""
import sys,json,os; J=json.load(open(sys.argv[sys.argv.index("--")+1])); W=os.getcwd(); i0=sys.argv.index("--")
sys.argv=sys.argv[:i0+1]+["B_din.npz",J["ilk"],"w5_s_h.npy",J["cik"]]; os.environ["BAS"]=J["bas"]; exec(compile(open("cok.py",encoding="utf8").read(),"cok.py","exec"))
J["cik"]=os.path.abspath(J["cik"]); hh=h; c.sensor_fit="AUTO"; c.sensor_width=36; c.lens=85; LS=[]
def kamera(q):   # q: aci:yuk:uzak:z[:y[:x]] ; ışıklar kamerayla döner
    A,e_=math.radians(q[0]),math.radians(q[1]); T=Vector((q[5] if len(q)>5 else 0,q[4] if len(q)>4 else 0,q[3])); uz=q[2]; co.location=T+Vector((math.sin(A)*math.cos(e_),-math.cos(A)*math.cos(e_),math.sin(e_)))*uz; co.rotation_euler=(T-co.location).to_track_quat("-Z","Y").to_euler(); R=Vector((math.cos(A),math.sin(A),0)); U=Vector((math.sin(A),-math.cos(A),0))
    for n_i,(sx,uy,z,guc,boy) in enumerate(IS["arka7"]):
        if len(LS)<=n_i: l_=bpy.data.lights.new("l","AREA"); l_.energy=guc; l_.size=boy; lo=bpy.data.objects.new("l",l_); sc.collection.objects.link(lo); LS.append(lo)
        lo=LS[n_i]; lo.location=T+R*sx+U*uy+Vector((0,0,z)); lo.rotation_euler=(T-lo.location).to_track_quat("-Z","Y").to_euler()
KM=[("",J["kam"])]+([("b_",J["kam2"])] if J.get("kam2") else []); kamera(J["kam"]); _o={}
if os.environ.get('SEKIL'): import runpy; DUZ=runpy.run_path(os.path.join(W,'sekil_alt.py'))['duzelt']
def oku_(n):   # son iki kare bellekte
    if n not in _o:
        while len(_o)>1: _o.pop(next(iter(_o)))
        _o[n]=dict(np.load(n))
    return _o[n]
def kare_(k):   # iki adım arası gerçek 3B ara kare: b, t
    F=oku_(k["npz"]); M=np.load(k["maske"]).astype("f4")
    if k.get("t"): G=oku_(k["b"]); t=k["t"]; F={a:(1-t)*F[a]+t*G[a] for a in("P","N","s","bV","bar")}; M=(1-t)*M+t*np.load(k["maske2"])
    if os.environ.get("SEKIL"):   # squat altı şekil düzeltmesi (sekil_alt.py); u<=.45 aynı kalır
        F=dict(F); F["P"],F["N"],F["s"],so=DUZ(F["P"],F["N"],F["s"],k["u"]); me.attributes["lif_son"].data.foreach_set("value",so)
    return F,M
rx=me.attributes.new("renk","FLOAT_VECTOR","POINT"); mm=bpy.data.materials.new("mask"); mm.use_nodes=True; t=mm.node_tree; t.nodes.clear(); em=t.nodes.new("ShaderNodeEmission"); ou=t.nodes.new("ShaderNodeOutputMaterial"); at=t.nodes.new("ShaderNodeAttribute"); at.attribute_name="renk"; t.links.new(at.outputs["Vector"],em.inputs[0]); t.links.new(em.outputs[0],ou.inputs[0])
bars=[x for x in sc.objects if x.name.split(".")[0].rstrip("-1") in("mil","kol","disk","kelepce")]; b0=J.get("bar"); sc.render.resolution_x,sc.render.resolution_y=J["bo"]; vl=sc.view_layers[0]; gorunum=sc.view_settings.view_transform,sc.view_settings.look,sc.view_settings.exposure

import numpy as np
def sur(ad,f):
    t=time.time(); r=f(); print("SURE %-34s %6.1f"%(ad,time.time()-t),flush=True); return r
print("SURE %-34s %6.1f"%("sahne kurulumu (Python basindan)",time.time()-T00),flush=True)
K=J["kareler"]
def guncelle(k):
    t=time.time(); F,MA=kare_(k); a=time.time(); me.vertices.foreach_set("co",(F["P"]+F["N"]*(hh*.001)[:,None]).astype("f4").ravel()); me.attributes["lif_s"].data.foreach_set("value",F["s"].astype("f4")); me.attributes["renk"].data.foreach_set("vector",MA.astype("f4").ravel()); me.update(); hm.vertices.foreach_set("co",F["bV"].astype("f4").ravel()); hm.update(); [setattr(x,"location",(0,float(F["bar"][1])-b0[0],float(F["bar"][2])-b0[1])) for x in bars if b0]; b=time.time(); print("SURE   okuma+ara kare+duzeltme %.1f, sahneye yazma %.1f"%(a-t,b-a),flush=True)
def ciz(ad,orn=12,den=True,mask=False):
    sc.cycles.samples=orn; sc.cycles.use_denoising=den; sc.cycles.max_bounces=0 if mask else 12; vl.material_override=mm if mask else None
    sc.view_settings.view_transform,sc.view_settings.look,sc.view_settings.exposure=("Raw","None",0) if mask else gorunum
    sc.render.filepath=f"{J['cik']}/{ad}.png"; bpy.ops.render.render(write_still=True)
kamera(J["kam"])
D=os.environ.get("DENEY","1")
if D=="1":
    guncelle(K[1]); sur("ilk kare (12 ornek, temizleme)",lambda:ciz("t0"))
    sur("maske ilk (8 ornek)",lambda:ciz("m0",8,False,True))
    guncelle(K[0]); sur("KARE: yeni nokta, 12+temizleme",lambda:ciz("a12"))
    sur("  MASKE: 8 ornek",lambda:ciz("m8",8,False,True))
    sur("  maske: 1 ornek, sahne ayni",lambda:ciz("m1",1,False,True))
    sur("malzeme degisip 12+temizleme",lambda:ciz("b12"))
    sur("hic degismeden 12+temizleme",lambda:ciz("c12"))
    sur("degismeden 12, temizleme yok",lambda:ciz("n12",12,False))
    sur("degismeden 1, temizleme yok",lambda:ciz("n1",1,False))
    sur("degismeden 6+temizleme",lambda:ciz("a6",6))
    sur("degismeden 4+temizleme",lambda:ciz("a4",4))
    guncelle(K[1]); sur("yeni nokta, 1 ornek, temizleme yok",lambda:ciz("y1",1,False))
    guncelle(K[0]); sc.render.use_border=True; sc.render.use_crop_to_border=True; sc.render.border_min_x,sc.render.border_max_x,sc.render.border_min_y,sc.render.border_max_y=.14,.86,.14,.76
    sur("yeni nokta, dar kadraj, 12+tem",lambda:ciz("dar"))
    sc.render.use_border=False
    sc.render.image_settings.compression=15; sur("degismeden 12+tem, PNG 15",lambda:ciz("d12"))
if D=="2":   # aov maske: ayni cizimde bedava maske
    for m_ in {s_.material for s_ in ob.material_slots} if "ob" in globals() else []: pass
    a_=vl.aovs.add(); a_.name="renk"; a_.type="COLOR"; M0=me.materials[0]; nt=M0.node_tree; o_=nt.nodes.new("ShaderNodeOutputAOV"); o_.aov_name="renk"; q_=nt.nodes.new("ShaderNodeAttribute"); q_.attribute_name="renk"; nt.links.new(q_.outputs["Vector"],o_.inputs[0])
    guncelle(K[1]); sc.render.image_settings.media_type="MULTI_LAYER_IMAGE"; sc.render.image_settings.file_format="OPEN_EXR_MULTILAYER"
    sur("ilk, maske ayni cizimde",lambda:ciz("aov0")); guncelle(K[0]); sur("KARE+MASKE ayni cizimde, 12+tem",lambda:ciz("aov"))
if D=="3":
    pr.compute_device_type="OPTIX"; pr.get_devices(); [setattr(d,"use",d.type=="OPTIX") for d in pr.devices]
    guncelle(K[1]); sur("OPTIX ilk",lambda:ciz("o0")); guncelle(K[0]); sur("OPTIX kare 12+tem",lambda:ciz("o12"))
    try: sc.cycles.denoiser="OPTIX"; guncelle(K[1]); sur("OPTIX + OptiX temizleme",lambda:ciz("oo"))
    except Exception as x: print("SURE optix temizleme yok",str(x)[:100])
if D=="4":
    sc.render.engine="BLENDER_EEVEE"; sc.eevee.taa_render_samples=16
    guncelle(K[1]); sur("EEVEE ilk",lambda:ciz("e0")); guncelle(K[0]); sur("EEVEE kare",lambda:ciz("e1"))
if D=="5":
    print("SURE denoiser",sc.cycles.denoiser,"gpu",getattr(sc.cycles,"denoising_use_gpu",None),"prefilter",sc.cycles.denoising_prefilter,"kalite",getattr(sc.cycles,"denoising_quality",None),"zipla",sc.cycles.max_bounces,"adaptif",sc.cycles.use_adaptive_sampling,sc.cycles.adaptive_threshold)
    a_=vl.aovs.add(); a_.name="renk"; a_.type="COLOR"; M0=me.materials[0]; nt=M0.node_tree; o_=nt.nodes.new("ShaderNodeOutputAOV"); o_.aov_name="renk"; q_=nt.nodes.new("ShaderNodeAttribute"); q_.attribute_name="renk"; nt.links.new(q_.outputs["Vector"],o_.inputs[0])
    sc.render.image_settings.media_type="MULTI_LAYER_IMAGE"; sc.render.image_settings.file_format="OPEN_EXR_MULTILAYER"
    sc.render.use_border=True; sc.render.use_crop_to_border=True; sc.render.border_min_x,sc.render.border_max_x,sc.render.border_min_y,sc.render.border_max_y=.14,.86,.14,.76
    guncelle(K[1]); sur("ilk",lambda:ciz("h0",6)); guncelle(K[0]); sur("HIZLI: dar+6 ornek+maske ayni cizimde",lambda:ciz("h6",6))
    guncelle(K[1]); sur("HIZLI 8 ornek",lambda:ciz("h8",8))
    def sekme(n): sc.cycles.max_bounces=n
    for g in(False,True):
        try: sc.cycles.denoising_use_gpu=g; sur(f"temizleme gpu={g}, 6",lambda:ciz("hg%d"%g,6))
        except Exception as x: print("SURE gpu",x)
    for q in("BALANCED","FAST"):
        try: sc.cycles.denoising_quality=q; sur(f"temizleme {q}, 6",lambda:ciz("hq"+q,6))
        except Exception as x: print("SURE q",x)
if D=="6":   # pisir + EEVEE
    gv=[o for o in sc.objects if o.type=="MESH" and o.data==me][0]; guncelle(K[0])
    for o in sc.objects:
        if o.type=="MESH": print("SURE nesne",o.name,len(o.data.vertices),[ (m.name,len([n for n in m.node_tree.nodes if n.type=="ATTRIBUTE"]),len({n.attribute_name for n in m.node_tree.nodes if n.type=="ATTRIBUTE"})) for m in o.data.materials if m])
    M0=me.materials[0]; nt=M0.node_tree; ps=[n for n in nt.nodes if n.type=="BSDF_PRINCIPLED"][0]; ou=[n for n in nt.nodes if n.type=="OUTPUT_MATERIAL"][0]
    print("SURE girdiler",[(i.name) for i in ps.inputs if i.is_linked],"R",ps.inputs["Roughness"].default_value,"S",ps.inputs["Specular IOR Level"].default_value)
    bpy.ops.object.select_all(action="DESELECT"); gv.select_set(True); bpy.context.view_layer.objects.active=gv; sc.render.bake.target="VERTEX_COLORS"; sc.cycles.samples=1; sc.cycles.use_denoising=False; vt=sc.view_settings; vt.view_transform,vt.look,vt.exposure="Raw","None",0
    em2=nt.nodes.new("ShaderNodeEmission"); eski=ou.inputs[0].links[0].from_socket
    def pis(ad,tip,**k):
        ca=me.color_attributes.new(ad,"FLOAT_COLOR","POINT"); me.color_attributes.active_color=ca; bpy.ops.object.bake(type=tip,**k)
    b=ps.inputs["Base Color"]; nt.links.new(b.links[0].from_socket,em2.inputs[0]); nt.links.new(em2.outputs[0],ou.inputs[0]); sur("renk pisirme",lambda:pis("p_renk","EMIT")); nt.links.new(eski,ou.inputs[0])
    sur("normal pisirme",lambda:pis("p_nor","NORMAL",normal_space="OBJECT"))
    c_=np.empty(len(me.vertices)*4,"f4"); me.color_attributes["p_renk"].data.foreach_get("color",c_); print("SURE renk ort",c_.reshape(-1,4)[:,:3].mean(0),c_.max()); n_=np.empty(len(me.vertices)*4,"f4"); me.color_attributes["p_nor"].data.foreach_get("color",n_); print("SURE normal ort",n_.reshape(-1,4)[:,:3].mean(0))
    np.savez("y/plan/pisir.npz",c=c_.reshape(-1,4)[:,:3],n=n_.reshape(-1,4)[:,:3])
    Y=bpy.data.materials.new("hafif"); Y.use_nodes=True; yn=Y.node_tree; yp=yn.nodes["Principled BSDF"]; a1=yn.nodes.new("ShaderNodeAttribute"); a1.attribute_name="p_renk"; yn.links.new(a1.outputs["Color"],yp.inputs["Base Color"]); a2=yn.nodes.new("ShaderNodeAttribute"); a2.attribute_name="p_nor"; nm=yn.nodes.new("ShaderNodeNormalMap"); nm.space="OBJECT"; yn.links.new(a2.outputs["Color"],nm.inputs["Color"]); yn.links.new(nm.outputs[0],yp.inputs["Normal"])
    for g in("Roughness","Specular IOR Level"): yp.inputs[g].default_value=ps.inputs[g].default_value
    Z=me.copy(); [Z.attributes.remove(a) for a in list(Z.attributes) if a.name not in("p_renk","p_nor","renk","position",".edge_verts",".corner_vert",".corner_edge","material_index","sharp_face","custom_normal") and not a.is_required]; Z.materials.clear(); Z.materials.append(Y); gv.data=Z
    vt.view_transform,vt.look,vt.exposure=gorunum
    sc.render.engine="CYCLES"; sur("Cycles, pismis gövde 12+tem",lambda:ciz("p12"))
    sc.render.engine="BLENDER_EEVEE"; ee=sc.eevee
    for ad,s_,rt in(("ee16",16,False),("ee32i",32,True)):
        ee.taa_render_samples=s_; ee.use_raytracing=rt
        try: ee.use_shadows=True; ee.use_fast_gi=True; ee.fast_gi_method="GLOBAL_ILLUMINATION" if rt else "AMBIENT_OCCLUSION_ONLY"
        except Exception as x: print("SURE ee",str(x)[:120])
        sur("EEVEE "+ad,lambda:ciz(ad)); sur("EEVEE ikinci "+ad,lambda:ciz(ad))
    sc.eevee.taa_render_samples=1; sur("EEVEE maske",lambda:ciz("eem",1,False,True))
if D in("7","8"):   # EEVEE: nitelikleri 4'lu renk kanallarina paketle
    guncelle(K[0]); nt=me.materials[0].node_tree; ns=[n for n in nt.nodes if n.type=="ATTRIBUTE"]; tek=[];vek=[]
    for n in ns:
        a=me.attributes.get(n.attribute_name); u=[o.name for o in n.outputs if o.is_linked]; print("SURE nit",n.attribute_name,a and (a.data_type,a.domain),u)
        if a and u and a.domain=="POINT":
            if a.data_type in("FLOAT","INT","BOOLEAN") and a.name not in tek: tek.append(a.name)
            elif a.data_type in("FLOAT_VECTOR","FLOAT_COLOR","BYTE_COLOR") and a.name not in vek: vek.append(a.name)
    print("SURE tek",len(tek),"vektor",len(vek)); nv=len(me.vertices); dal=[]
    for a in tek: b=np.empty(nv,"f4"); me.attributes[a].data.foreach_get("value",b); dal.append((a,b))
    yer={}
    for i in range(0,len(dal),4):
        P=np.zeros((nv,4),"f4"); ad=f"pk{i//4}"
        for j,(a,b) in enumerate(dal[i:i+4]): P[:,j]=b; yer[a]=(ad,j)
        me.attributes.new(ad,"FLOAT_COLOR","POINT").data.foreach_set("color",P.ravel())
    dg={}
    for n in ns:
        if n.attribute_name not in yer: continue
        ad,j=yer[n.attribute_name]
        if ad not in dg:
            q=nt.nodes.new("ShaderNodeAttribute"); q.attribute_name=ad; s_=nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(q.outputs["Color"],s_.inputs[0]); dg[ad]=(q,s_)
        q,s_=dg[ad]; kay=q.outputs["Alpha"] if j==3 else s_.outputs[j]
        for o in n.outputs:
            for l in list(o.links): nt.links.new(kay,l.to_socket)
        nt.nodes.remove(n)
    print("SURE kalan nitelik",len({n.attribute_name for n in nt.nodes if n.type=="ATTRIBUTE"}))
    sc.render.engine="BLENDER_EEVEE"; ee=sc.eevee; ee.use_shadows=True; sc.render.use_border=False
if D=="8":   # butun film EEVEE ile
    ee.use_raytracing=True; ee.use_fast_gi=True; ee.fast_gi_method="GLOBAL_ILLUMINATION"; T=time.time()
    for k in K:
        guncelle(k); ee.taa_render_samples=64; ciz(k["ad"]); ee.taa_render_samples=8; ciz("m_"+k["ad"],1,False,True)
    print("SURE EEVEE film",len(K),"kare",round(time.time()-T),"sn",flush=True)
if D=="7":
    sur("Cycles paketli 6",lambda:ciz("pk6",6))
    sc.render.engine="BLENDER_EEVEE"; ee=sc.eevee; ee.use_shadows=True
    for ad,s_,rt in(("ep16",16,False),("ep64",64,True)):
        ee.taa_render_samples=s_; ee.use_raytracing=rt; ee.use_fast_gi=True; ee.fast_gi_method="GLOBAL_ILLUMINATION" if rt else "AMBIENT_OCCLUSION_ONLY"
        sur("EEVEE "+ad,lambda:ciz(ad))
        for i in(1,0): guncelle(K[i]); sur(f"EEVEE yeni poz {ad} {i}",lambda:ciz(ad+("" if i==0 else "b")))
