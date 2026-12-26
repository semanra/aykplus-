# kafa biçimi: bas, bas0 hazır olmalı.  X sağ-sol, Y ön(-) arka(+), Z yukarı (dünya)
import bmesh
bm=bmesh.new(); bm.from_mesh(bas.data); bm.verts.ensure_lookup_table(); ters=bas0.inverted()
sm_=lambda a_,c_,x_:(lambda t:t*t*(3-2*t))(min(1,max(0,(x_-a_)/(c_-a_))))
gor=set(); kulak=set()
for v in bm.verts:
    if v.index in gor: continue
    st=[v]; ad_=[v]; gor.add(v.index)
    while st:
        q=st.pop()
        for e_ in q.link_edges:
            r_=e_.other_vert(q)
            if r_.index not in gor: gor.add(r_.index); st.append(r_); ad_.append(r_)
    if len(ad_)<5000: kulak.update(x.index for x in ad_)
if __import__('os').environ.get('BILGI'):
    P_=[bas0@v.co for v in bm.verts if v.index not in kulak]; print("KAFA",[(round(min(p[i] for p in P_),3),round(max(p[i] for p in P_),3)) for i in range(3)],len(P_),"kulak",len(kulak))
for v in bm.verts:
    p_=bas0@v.co; kv=v.index in kulak
    if not globals().get('ESKI_BAS'): sekil_(p_,kv)
    v.co=ters@p_
bm.to_mesh(bas.data); bm.free()
