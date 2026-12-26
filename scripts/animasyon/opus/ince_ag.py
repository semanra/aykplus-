import bpy,numpy as np,sys
K=sys.argv[sys.argv.index("--")+1]; o=bpy.data.objects["AYK_Govde"]; o.shape_key_clear(); print("MOD",[(m.name,m.type,getattr(m,'levels','')) for m in o.modifiers]); print("UV",[u.name for u in o.data.uv_layers])
for m in list(o.modifiers):
    if m.name!="Detay": o.modifiers.remove(m)
PZ=__import__("os").environ.get("POZ"); d=np.load(K+"/kanon.npz"); me=o.data; me.vertices.foreach_set("co",(np.load(K+"/"+PZ)["V"][-1] if PZ else d["V"]).astype("f").ravel()); o.modifiers["Detay"].levels=2; print("UVS",o.modifiers["Detay"].uv_smooth)
for ad in("kol","bac"): at=me.attributes.new("w_"+ad,'FLOAT','POINT'); at.data.foreach_set("value",d[ad].astype("f"))
me.update(); exec(open(K+"/boyun_uv.py",encoding="utf-8").read()); boyun_uv(me,d["V"]); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); n=len(e.vertices); V=np.zeros(n*3,'f'); e.vertices.foreach_get("co",V); L=len(e.loops); li=np.zeros(L,'i'); e.loops.foreach_get("vertex_index",li); uv=np.zeros(L*2,'f'); e.uv_layers["Lif"].data.foreach_get("uv",uv); r={}
for ad in("kol","bac"): x=np.zeros(n,'f'); e.attributes["w_"+ad].data.foreach_get("value",x); r[ad]=x
print("AG",n,L//4,len(e.polygons)); np.savez(K+("/ince_p.npz" if PZ else "/ince.npz"),V=V.reshape(-1,3),q=li.reshape(-1,4),uv=uv.reshape(-1,4,2),**r)
