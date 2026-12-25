import bpy,sys,numpy as np
S=sys.argv[-1]
for i in bpy.data.images:
    for a in("form","normal","ufuk"):
        if a in i.name:
            w,h=i.size; p=np.empty(w*h*4,'f'); i.pixels.foreach_get(p); np.save(f"{S}/tx_{a}.npy",p.reshape(h,w,4)[...,:3].astype('f'))
o=bpy.data.objects["AYK_Govde"]; me=o.data; L=me.uv_layers["Lif"].uv; uv=np.empty(len(me.loops)*2,'f'); L.foreach_get("vector",uv)
k=np.empty(len(me.vertices)); me.attributes["kas_no"].data.foreach_get("value",k)
np.savez(S+"/uv.npz",uv=uv.reshape(-1,2),kas=k,loopv=np.array([l.vertex_index for l in me.loops]))
print("X> ok")
