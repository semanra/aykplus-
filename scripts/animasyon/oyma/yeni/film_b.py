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
SAY=0
for k in J["kareler"]:
    if os.path.exists(f"{J['cik']}/m_{KM[-1][0]}{k['ad']}.png"): continue
    if SAY>=int(E('ENCOK',9999)): break      # parça parça çizim: ekran kartı arada başkasına kalsın
    SAY+=1
    F,MA=kare_(k); me.vertices.foreach_set("co",(F["P"]+F["N"]*(hh*.001)[:,None]).astype("f4").ravel()); me.attributes["lif_s"].data.foreach_set("value",F["s"].astype("f4")); rx=me.attributes["renk"]; rx.data.foreach_set("vector",MA.astype("f4").ravel()); me.update(); hm.vertices.foreach_set("co",F["bV"].astype("f4").ravel()); hm.update()
    if b0:
        for x in bars: x.location=(0,float(F["bar"][1])-b0[0],float(F["bar"][2])-b0[1])
    for on_,q_ in KM:
        kamera(q_)
        if os.environ.get('YALNIZ')!='maske':
            vl.material_override=None; sc.cycles.samples=int(E("ORNEK",12)); sc.cycles.use_denoising=True; sc.view_settings.view_transform,sc.view_settings.look,sc.view_settings.exposure=gorunum; sc.cycles.max_bounces=12; sc.render.filepath=f"{J['cik']}/{on_}{k['ad']}.png"; bpy.ops.render.render(write_still=True)
        vl.material_override=mm; sc.cycles.samples=8; sc.cycles.use_denoising=False; sc.cycles.max_bounces=0; sc.view_settings.view_transform="Raw"; sc.view_settings.look="None"; sc.view_settings.exposure=0; sc.render.filepath=f"{J['cik']}/m_{on_}{k['ad']}.png"; bpy.ops.render.render(write_still=True)
