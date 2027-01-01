"""kareler.py KAFES CIKTI yer|bar çözüm1 çözüm2 ... : çözüm adımlarını (npz+pkl, uzantısız) tam ağa taşır, lif gerilmesini hesaplar. Çıktı CIKTI/<ad>.npz: P (kabartma dahil), N, s, bV (baş), bar"""
import sys,os,pickle,io,contextlib,numpy as np,time; import yogunla as Y,lif_poz
KF,cik,tip=sys.argv[1:4]; os.makedirs(cik,exist_ok=True)
for y in sys.argv[4:]:
    t=time.time(); ad=os.path.basename(y); c=f"{cik}/{ad}.npz"
    if os.path.exists(c): continue
    z=np.load(y+".npz"); d=pickle.load(open(y+".pkl","rb")); O,N,H=Y.yogun(KF,"A_ayakta.npz",z["Y"],d,1.,"BA_ayakta.npz",tip=="yer"); g=f"{cik}/_{ad}_g.npz"; np.savez(g,P=O.astype("f4"),N=N.astype("f4"))
    with contextlib.redirect_stdout(io.StringIO()): lif_poz.hesapla(g,g[:-4]+"s.npz")
    s=np.load(g[:-4]+"s.npz")["s"]; np.savez(c,P=O.astype("f4"),N=N.astype("f4"),s=s,bV=H["V"],bar=z["bar"] if "bar" in z.files else np.zeros(3)); os.remove(g); os.remove(g[:-4]+"s.npz"); print(ad,"en alçak",round(float(O[:,2].min()),4),round(time.time()-t),"sn",flush=True)
