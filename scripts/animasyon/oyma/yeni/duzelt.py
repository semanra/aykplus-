"""duzelt.py IS.json CIKTI çapa=önce_ham.npz:sonra_yakınsak.npz:geri_kare ... : uzun çözülen (çapa) karenin farkını önceki karelere yumuşak yayar; is.json'u yeni dosyalara çevirir. çapa = kare sırası"""
import sys,json,os,numpy as np,yogunla as Y; js,cik=sys.argv[1:3]; os.makedirs(cik,exist_ok=True); J=json.load(open(js)); K=J["kareler"]; sg=None; C=[]
for a in sys.argv[3:]:
    i,r=a.split("="); h,y,g=r.rsplit(":",2); h,y=np.load(h),np.load(y); C.append((int(i),y["P"]-h["P"],np.log(y["s"]/h["s"]),y["bV"]-h["bV"],int(g)))
for i,q in enumerate(K):
    w=[(c,(lambda t:t*t*(3-2*t))(1-abs(c[0]-i)/c[4])) for c in C if c[0]!=i and (0<(c[0]-i)*np.sign(c[4])<abs(c[4])) for c in [(c[0],c[1],c[2],c[3],abs(c[4]))]]
    if not w: continue
    f=dict(np.load(q["npz"])); sg=sg or np.sign((Y.nor(f["P"].astype(float))[::7]*f["N"][::7]).sum())
    for c,t in w: f["P"]=f["P"]+(t*c[1]).astype("f4"); f["s"]=f["s"]*np.exp(t*c[2]).astype("f4"); f["bV"]=f["bV"]+(t*c[3]).astype("f4")
    f["N"]=Y.nor(f["P"].astype(float),sg).astype("f4"); q["npz"]=f"{cik}/"+os.path.basename(q["npz"]); np.savez(q["npz"],**f); print(i,[round(float(t),2) for _,t in w],flush=True)
json.dump(J,open(js,"w"))
