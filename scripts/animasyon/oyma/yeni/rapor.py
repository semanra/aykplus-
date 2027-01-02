"""rapor.py : rapor_not.json (elle yazılan durum/kusur) + olcum.json -> "30 HAREKET RAPOR.txt" """
import json,os,glob,sys,importlib,datetime; sys.path[:0]=["h"]; T="../../AYK+ Hareket videoları (deneme)/30 hareket/"; G=json.load(open("rapor_not.json",encoding="utf8")); L=[23,6,120,69,95,54,30,142,106,109,47,50,94,112,32,42,90,41,104,83,1,2,43,12,26,56,129,217,241,192]; o=[]; top=[]; say={}
for n in L:
    H=importlib.import_module(f"h{n}"); g=G.get(str(n)); p=[f"{T}{k}/{H.AD}.mp4" for k in("koyu","acik")]
    if not g: o.append(f"{H.AD} (çizim {n})\n  Durum: sırada\n"); say["sırada"]=say.get("sırada",0)+1; continue
    say[g["durum"]]=say.get(g["durum"],0)+1; s=[f"{H.AD} (çizim {n})",f"  Durum: {g['durum']}"]; f=f"y/h/{n}/olcum.json"
    if all(map(os.path.exists,p)): b=[os.path.getsize(q)/1e6 for q in p]; top+=b; s.append(f"  Dosya: koyu {b[0]:.2f} MB, açık {b[1]:.2f} MB".replace(".",","))
    if os.path.exists(f):
        r=json.load(open(f)); x=[]
        for a,b in(("L","sol"),("R","sağ")):
            q=r[a]; t=[]
            if not g.get("ayak_yok"):
                for k,ad in(("topuk","topuk"),("bas","başparmak kökü"),("serce","serçe kökü")):
                    if k+"_kayma_mm" in q and q[k+"_z_mm"][1]<4: t.append(f"{ad} yerden {q[k+'_z_mm'][1]:.1f} mm, kayma {q[k+'_kayma_mm']:.1f} mm")
            d=q.get("diz_ayakucu_farki_en_cok"); x.append(f"  {b} ayak: "+("; ".join(t) if t else "hareket ediyor ya da yalnız parmak kökü basıyor")+(f"; diz ile ayak ucu yönü farkı en çok {d:.0f} derece" if d is not None and t else "")) if not g.get("ayak_yok") else None
        s+=x; s.append(f"  Zemine giren en çok: {max(0,-r['zemine_giren_en_cok_mm']):.1f} mm · kareler arası en büyük sıçrama {r['en_buyuk_sicrama_mm']:.1f} mm")
        for k,v in r.items():
            if k.endswith("_govde_en_yakin_mm") and v>-90: s.append(f"  Alet ({ {'bar':'bar','dL':'sol dambıl','dR':'sağ dambıl','d':'dambıl'}.get(k.split('_')[0],k.split('_')[0]) }) gövdeye en yakın: {v:.0f} mm")
    for k,ad in(("sure","Süre"),("denetim","Denetim"),("fark","Çizim/metin farkı"),("kusur","Bilinen kusur")):
        if g.get(k): s.append(f"  {ad}: {g[k]}")
    o.append("\n".join(s)+"\n")
B=["30 HAREKET RAPORU",f"Son yazım: {datetime.datetime.now():%d.%m.%Y %H:%M}","Durum: "+", ".join(f"{b} {a}" for a,b in say.items())]
if top: B.append(f"Bitenlerin ortalama boyutu: {sum(top)/len(top):.2f} MB (1080 genişlik, HEVC, {len(top)} dosya). Kareler saklanıyor, sıkıştırma sonradan değişebilir.".replace(".",",",1))
B.append("Ölçümler filmin her karesinden, et farkı dahil 2,4 milyon köşeli gövdeden alınır. Ortak: kemik boyları ve iki yan simetrisi hesapla sabit.\n"); import re; o=[re.sub(r"(?<=\d)\.(?=\d)",",",x) for x in o]  # VIRGUL
open(T+"30 HAREKET RAPOR.txt","w",encoding="utf8").write("\n".join(B)+"\n"+"\n".join(o)); print("\n".join(B)); print("\n".join(o[:5]))
