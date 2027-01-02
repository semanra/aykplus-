import time; T00=time.time()
"""film_k.py : film_e.py'nin kuklalı sürümü; gövde her karede hafif gövde + yerel et farkından kurulur (kukla.py), aletler alet.py'den gelir. is.json'u film_kur.py yazar. Aşağısı film_e ile aynı.
blender ... -P film_e.py -- is.json : EEVEE film hattı. Figür zeminsiz ve saydam çizilir (AD.png), kas maskesi (m_AD.png), zemin gölgesi için yükseklik katmanları (g_AD.npz); arka plan sonra zemin.py ile eklenir. is: film_b.py gibi + "kesit":[x0,y0,x1,y1,BX,BY] (BX x BY karedeki çerçeve; bakış değişmez), her kare kendi "kam" alanını verebilir. Ortam: ORNEK (64), YALNIZ=maske|resim"""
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
sys.path.insert(0,W); import kukla as KK,alet; from mathutils import Matrix; KU=KK.Kukla(); YARI=KK.sm(-.03,.03,KU.P[:,0]).astype('f4'); _e=np.load(J["el"]) if J.get("el") else None
if _e is not None: [KU.el_ver(_e["i"+a_],_e["X"+a_]) for a_ in "LR"]
VR=np.load(J["veri"]); DD=[np.load(p) for p in J["fark"]]; DD=[dict(D=z["D"],Nl=z["Nl"].astype("f4"),s=np.log(z["s"])) for z in DD]; MS=[np.load(p).astype("f4") for p in J["maskeler"]]
def kare_(k):
    i=k["i"]; v={a:VR[a][i] for a in VR.files}; w=[(j,x) for j,x in enumerate(k["w"]) if abs(x)>1e-6]; wr=[(j,x) for j,x in enumerate(k.get("wR",k["w"])) if abs(x)>1e-6]
    def mix(a):
        L=sum(x*DD[j][a] for j,x in w)
        if w==wr: return L
        R=sum(x*DD[j][a] for j,x in wr); y=YARI if L.ndim==1 else YARI[:,None]; return R+(L-R)*y
    O,Q=KU.bas(v); N=KK.qdon(Q,mix("Nl")); N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-6); M=sum(x*m for x,m in zip(k["mw"],MS)).copy(); M[:,1]=M[:,0]/max(k['mw']); M[:,2]=1
    return dict(P=O+KK.qdon(Q,mix("D")),N=N,s=np.exp(mix("s")),bV=v["bV"]),M
rx=me.attributes.new("renk","FLOAT_VECTOR","POINT"); mm=bpy.data.materials.new("mask"); mm.use_nodes=True; t=mm.node_tree; t.nodes.clear(); em=t.nodes.new("ShaderNodeEmission"); ou=t.nodes.new("ShaderNodeOutputMaterial"); at=t.nodes.new("ShaderNodeAttribute"); at.attribute_name="renk"; t.links.new(at.outputs["Vector"],em.inputs[0]); t.links.new(em.outputs[0],ou.inputs[0])

def gm(c,p): q=bpy.data.materials.new("bar"); q.use_nodes=True; t=q.node_tree.nodes["Principled BSDF"]; t.inputs["Base Color"].default_value=(c*.97,c*1.02,c*.98,1); t.inputs["Roughness"].default_value=p; t.inputs["Metallic"].default_value=0; t.inputs["Specular IOR Level"].default_value=.5; return q
_M=gm(float(os.environ.get("BARMIL",.17)),.38); _D=gm(float(os.environ.get("BARDISK",.055)),.5); AL={ad:alet.kur(sc,tip,p,_M,_D) for ad,tip,p in J["ALET"]}; bars=[o for L in AL.values() for o in L]; sc.render.resolution_x,sc.render.resolution_y=J["bo"]; vl=sc.view_layers[0]; gorunum=sc.view_settings.view_transform,sc.view_settings.look,sc.view_settings.exposure


import numpy as np,time
K=J["kareler"]; ORN=int(os.environ.get("ORNEK","64")); YAL=os.environ.get("YALNIZ","").split(",") if os.environ.get("YALNIZ") else ["resim","maske"]
def guncelle(k):
    F,MA=kare_(k); me.vertices.foreach_set("co",(F["P"]+F["N"]*(hh*.001)[:,None]).astype("f4").ravel()); me.attributes["lif_s"].data.foreach_set("value",F["s"].astype("f4")); me.attributes["renk"].data.foreach_set("vector",MA.astype("f4").ravel()); me.update(); hm.vertices.foreach_set("co",F["bV"].astype("f4").ravel()); hm.update()
    for a,M_ in k["alet"].items():
        for o in AL[a]: o.matrix_world=Matrix(M_)
    for a in ("lif_s","lif_son"):      # paketlenmiş kanallar da her karede yenilensin
        if a in yer: v_=np.empty(len(me.vertices),"f4"); me.attributes[a].data.foreach_get("value",v_); PK[yer[a][0]][:,yer[a][1]]=v_; me.attributes[yer[a][0]].data.foreach_set("color",PK[yer[a][0]].ravel())
    me.update(); return F
yer={}; PK={}
if 1:   # EEVEE: nitelikleri 4'lu renk kanallarina paketle
    guncelle(K[0]); nt=me.materials[0].node_tree; ns=[n for n in nt.nodes if n.type=="ATTRIBUTE"]; tek=[];vek=[]
    for n in ns:
        a=me.attributes.get(n.attribute_name); u=[o.name for o in n.outputs if o.is_linked]
        if a and u and a.domain=="POINT":
            if a.data_type in("FLOAT","INT","BOOLEAN") and a.name not in tek: tek.append(a.name)
            elif a.data_type in("FLOAT_VECTOR","FLOAT_COLOR","BYTE_COLOR") and a.name not in vek: vek.append(a.name)
    nv=len(me.vertices); dal=[]
    for a in tek: b=np.empty(nv,"f4"); me.attributes[a].data.foreach_get("value",b); dal.append((a,b))
    for i in range(0,len(dal),4):
        P=np.zeros((nv,4),"f4"); ad=f"pk{i//4}"
        for j,(a,b) in enumerate(dal[i:i+4]): P[:,j]=b; yer[a]=(ad,j)
        me.attributes.new(ad,"FLOAT_COLOR","POINT").data.foreach_set("color",P.ravel()); PK[ad]=P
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

ee=sc.eevee; sc.render.engine="BLENDER_EEVEE"; ee.use_shadows=True; ee.use_raytracing=True; ee.use_fast_gi=True; ee.fast_gi_method="GLOBAL_ILLUMINATION"; sc.render.film_transparent=True; sc.render.use_border=False
def ciz(ad,tip):
    m=tip=="maske"; vl.material_override=mm if m else None; ee.taa_render_samples=8 if m else ORN; vs=sc.view_settings; vs.view_transform,vs.look,vs.exposure=("Raw","None",0) if m else gorunum
    sc.render.filepath=f"{J['cik']}/{'m_' if m else ''}{ad}.png"; bpy.ops.render.render(write_still=True)
ZB=np.array([0,.012,.03,.06,.1,.16,.25,.4,.6,.85,1.2,2.2]); NG,GH=480,1.2      # zemin gölgesi: gövdenin yükseklik katmanları, üstten (5 mm)
def katman(ad,F):
    P=np.concatenate([np.asarray(F["P"]),np.asarray(F["bV"])]+[np.array([x.matrix_world@v.co for v in x.data.vertices]) for x in bars if not x.name.startswith('a_duvar')]).astype("f4"); q=((P[:,:2]+GH)/(2*GH)*NG).astype(int); i=(q>=0).all(1)&(q<NG).all(1); M=np.zeros((len(ZB)-1,NG,NG),bool); M[np.clip(np.searchsorted(ZB,P[i,2],"right")-1,0,len(ZB)-2),q[i,1],q[i,0]]=True
    bpy.context.view_layer.update(); k4=[[w*sc.render.resolution_x,(1-h)*sc.render.resolution_y] for w,h,_ in[wc(sc,co,Vector((x,y,0))) for x,y in((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))]]; np.savez_compressed(f"{J['cik']}/g_{ad}.npz",M=np.packbits(M),n=NG,h=GH,ZB=ZB,k4=k4)
RX,RY=J["bo"]; son_=None
def kesit(q):   # kamera yerinde kalır, yalnız çerçeve daralır: q = kaynak 1200x1360 karede x0,y0,x1,y1
    BX,BY=q[4:6]; w,h_=q[2]-q[0],q[3]-q[1]; c.lens=85*max(BX,BY)/max(w,h_); c.shift_x=((q[0]+q[2])/2-BX/2)/max(w,h_); c.shift_y=-((q[1]+q[3])/2-BY/2)/max(w,h_)
from bpy_extras.object_utils import world_to_camera_view as wc
T0=time.time()
for k in K:
    if k.get("kam") and k["kam"]!=son_: kamera(k["kam"]); son_=k["kam"]
    if J.get("kesit"): kesit(J["kesit"])
    t=time.time(); F=guncelle(k); katman(k["ad"],F)
    for tip in YAL: ciz(k["ad"],tip)
    print("KARE",k["ad"],round(time.time()-t,1),"sn",flush=True)
print("FILM",len(K),"kare",round(time.time()-T0),"sn",flush=True)
