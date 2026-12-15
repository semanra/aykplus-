"""Siluetler kaydedilen ortografik EEVEE görüntülerinden, bölge ölçüleri
son modifier sonrası kesitlerden elde edilir. Bir piksel bir milimetredir."""
from pathlib import Path
import sys,bpy,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from silu_oturt import D,T,Z,F,S,ref
from lif import png
def goruntu(ad):
    im=bpy.data.images.load(str(T/('orto_'+ad+'.png')))
    im.colorspace_settings.name='Non-Color'
    assert tuple(im.size)==(800,2000)
    a=np.empty(800*2000*4,'f')
    im.pixels.foreach_get(a)
    # Fon sıfırdır. Siyah çizgiler ve koyu gölgeler gövdenin parçasıdır.
    return a.reshape(2000,800,4)[::-1,:,0]>(8/255)
def aralik(m):
    return m.shape[1]-m.argmax(1)-m[:,::-1].argmax(1)
tablo=[]
pan=[]
render=[]
for ad,etiket,c,olcek,ust in [('on','ÖN',590,F,54),('arka','ARKA',573,F,54),('yan','YAN',940,S,49)]:
    m=goruntu(ad)
    a=np.load(T/('silu_'+ad+'.npy'))
    j=np.floor(ust+(np.arange(2000)-71+.5)*olcek).astype(int)
    i=np.floor(c+(np.arange(800)-400+.5)*olcek).astype(int)
    h=a[j.clip(0,len(a)-1)[:,None],i.clip(0,a.shape[1]-1)]>.5
    h[:,(i<0)|(i>=a.shape[1])]=False
    h[(j<0)|(j>=a.shape[0])]=False
    iou=(m&h).sum()/(m|h).sum()
    tablo.append(f'{etiket}    IoU   %{iou*100:.2f}'.replace('.',','))
    renk=np.array([[8,12,18],[255,128,86],[35,235,218],[150,164,181]],'uint8')
    fark=renk[h.astype(int)+2*m]
    pan.append(fark[:,82:622] if ad=='yan' else fark[:,20:780])
    render.append((aralik(m)[1925-Z],aralik(h)[1925-Z]))
png(T/'fark.png',np.hstack(pan)[::-1])
(T/'iou.txt').write_text('\n'.join(tablo),encoding='utf8')
print(tablo)
o,a,yan=ref()
m=np.load(T/'son.npy')
bands=[('Baş',1650,1830,'tam'),('Boyun / trapez',1550,1620,'tam'),
       ('Deltoid',1430,1520,'omuz'),('Üst kol',1290,1390,'kol'),
       ('Dirsek',1220,1288,'kol'),('Ön kol',1060,1218,'kol'),
       ('El bileği',1020,1058,'kol'),('Göğüs',1320,1390,'govde'),
       ('Bel',1150,1290,'govde'),('Kalça',950,1110,'govde'),
       ('Uyluk',650,890,'bacak'),('Diz',515,648,'bacak'),
       ('Baldır',270,510,'bacak'),('Ayak bileği',105,215,'bacak'),
       ('Ayak',12,90,'bacak')]
lines=['Bölge;Z_min;Z_max;Görünüm;Referans_mm;Model_mm;Bant_hatası_yüzde;Satır_mutlak_hata_yüzde']
for ad,lo,hi,t in bands:
    w=(Z>=lo)&(Z<=hi)
    sat=[]
    for idx,label in enumerate(('Ön','Arka','Yan')):
        if t=='tam':mod,hedef=render[idx]
        elif idx==2:
            k=2 if t in ('omuz','kol') else 0
            mod=m[k+5]-m[k+4]
            hedef=yan[k+1]-yan[k]
        else:
            hesap={'omuz':lambda v:v[0]*2,'kol':lambda v:v[0]-v[3],
                   'govde':lambda v:v[1]*2,'bacak':lambda v:v[1]-v[2]}[t]
            mod=hesap(m)
            hedef=hesap([o,a][idx])
        r=hedef[w].mean()
        p=mod[w].mean()
        err=100*abs(p-r)/r
        mae=100*abs(mod[w]-hedef[w]).mean()/r
        lines.append(f'{ad};{lo};{hi};{label};{r:.2f};{p:.2f};{err:.2f};{mae:.2f}'.replace('.',','))
        sat.append(f'{err:.2f} ({mae:.2f})')
    print(ad,*sat)
(D/'sonuc/olcum.csv').write_text('\n'.join(lines)+'\n',encoding='utf-8-sig')
