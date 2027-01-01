from tur_olc import *
for i in(0,27,54):
    im,ma=[np.array(Image.open(f"y/film_s/{p}{i:03d}.png").convert("RGBA")) for p in("","m_")]; m=ma[...,0]/255*(ma[...,3]/255.); hi=np.percentile(m[m>.1],75); an=m>=hi*.95; yr=(m>hi*.35)&(m<hi*.7); bos=isik(im,np.zeros_like(ma),"turkuaz",kad=0).astype(float); gm=im[...,:3].mean(2)/255; gov=(m<.02)&(gm>.25)
    for k in(0,3,4):
        o=isik(im,ma,"turkuaz",kad=k); f=o.astype(float); g=f[...,1]; h=(f-bos); d=m<.02; c=o[an]; c=c[np.argsort(c.sum(1))[-len(c)//4:]].mean(0).round().astype(int)
        print(i,k,"ana/yardımcı",round(np.median(g[an])/np.median(g[yr]),2),"hale",round(h.mean(2)[d].clip(0).sum()/1000),"renk #%02x%02x%02x"%tuple(c),"çizgi",round(float((cv2.GaussianBlur(g,(0,0),3)-g)[an].std()),1),"gövdeye bulaşma (yeşil-kırmızı) %99:",round(float(np.percentile((h[...,1]-h[...,0])[gov],99)),1),"beyaza yakın %",round(float((o[an].min(1)>170).mean()*100),1))
