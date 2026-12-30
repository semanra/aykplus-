"""Astra — dinlenme ağında simetrik kas hacmi (mm) ve yerel oyma düzeltmesi.

python kutle_a.py [kontrol.npy]
Çizim için h_son = h * (1 - sil_a) + kutle_a. İkinci kanal korunur.
Bütün uzunluklar mm, açılar derece. +x yarısı tarif edilir, ön yön -y.
"""
import sys
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree

def gec(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)

def profil(t,noktalar):
    # Taşma yapmayan, teğeti sürekli kübik eğri.
    d=np.asarray(noktalar,float)
    return PchipInterpolator(d[:,0],d[:,1:],axis=0)(
        np.clip(t,d[0,0],d[-1,0])).astype('f4').T

def kubbe(d,p=2.0):
    return np.maximum(0,1-np.minimum(abs(d),1)**p)**1.45

def kas(t,u,eksen,acili=False,p=2.0):
    """Eksen kesitleri (boy, merkez, yarı genişlik, tepe).
    Gövdede yerel teğet düzlemi, uzuvlarda çevre boyunca açı kullanılır.
    """
    c,w,h=profil(t,eksen)
    q=u-c
    if acili:
        q=(q+180)%360-180
    return h*kubbe(q/w,p)

def birles(*a):
    # İki ayrı karnın kenarlarını üst üste yığmadan birleştir.
    return np.sqrt(sum(k*k for k in a))

def govde(x,y,z,nx,ny,nz):
    on=gec(-44,-96,y)*gec(.04,.46,-ny)
    # Pectoralis: sternumdan dışa doğru, alt kenar yukarı kıvrılır.
    alt,tepe,ust,h=profil(x,[
        (0,1417,1461,1535,0),(8,1410,1459,1547,1),
        (30,1399,1451,1554,5.5),(69,1390,1446,1554,8.5),
        (96,1390,1446,1540,9),(125,1401,1451,1511,7.6),
        (148,1422,1455,1491,3),(164,1446,1461,1480,0)])
    gogus=h*kubbe((z-tepe)/np.where(z<tepe,tepe-alt,ust-tepe),2.25)
    # Her sıra kendine özgü bir yay izler. Beyaz çizgi ve göbek boş kalır.
    # Tepeyi %35 indir. Geniş kubbeler enine vadide örtüşür.
    a1=kas(x,z,[(0,1382,30,0),(15,1381,34,4.1),(33,1378,35,5.65),
                (50,1374,35,4.8),(66,1371,32,2.4),(87,1368,25,0)],p=2.55)
    a2=kas(x,z,[(0,1328,31,0),(15,1328,36,4.5),(35,1326,37,6.56),
                (54,1322,37,6.0),(70,1317,34,3.25),(84,1313,25,0)],p=2.6)
    a3=kas(x,z,[(0,1267,35,0),(15,1267,41,4.8),(36,1266,42,7.47),
                (56,1264,41,6.6),(71,1261,37,3.6),(84,1258,28,0)],p=2.7)
    a4=kas(z,x,[(1044,14,14,0),(1090,22,24,4.3),(1140,30,33,8.3),
                (1191,36,38,10),(1209,37,38,8.3),(1236,39,33,0)],p=2.35)
    karin=birles(a1,a2,a3,a4)*gec(-6,11,x)
    # İlk sıranın dış ucunun altındaki kaburga çıkıntısı için geçiş payı.
    kaburga=2.6*kubbe((x-83)/40)*kubbe((z-1382)/25)
    kopru=2.4*kubbe((x-74)/33)*kubbe((z-1352)/26)
    # Dış oblik ve kaburga boyunca üç kısa, eğik serratus karnı.
    u=x+.56*(y+121)
    fl=gec(0,.43,nx-.55*ny)*gec(5,-40,y)*gec(183,149,x)
    oblik=kas(z,u,[(1099,115,26,0),(1148,126,48,4.4),(1196,137,55,6.2),
                   (1240,152,52,4.5),(1312,179,33,0)])
    dis=[]
    for k in range(3):
        dis.append(kas(u,z,[(76,1346-k*47,12,0),(101,1358-k*47,24,3.5),
                            (136,1374-k*46,28,5.4),(177,1392-k*42,25,3.2),
                            (212,1396-k*41,14,0)]))
    # Latissimus, omurgaya ve koltuk altına incelir.
    aci=np.degrees(np.arctan2(x,-y-15))
    kanat=kas(z,aci,[(1120,148,20,0),(1210,130,45,4.2),
                     (1300,117,57,8),(1368,116,55,8.5),(1420,124,47,4.7),
                     (1475,129,31,0)],True)
    kanat*=gec(0,.48,nx*.8+ny*.65)*gec(190,157,x)*gec(12,56,x)
    koltuk=gec(105,151,x)*gec(1265,1356,z)*gec(1475,1426,z)*gec(131,79,abs(y-22))
    return (birles(gogus*on,karin*on,birles(oblik,*dis)*fl,kanat)+(kopru-kaburga)*on)*(1-koltuk)

def kol(x,y,z,nx,ny,nz):
    # Eğik humerus doğrultusunda boy ve en. Kesit merkezi ön kol ile döner.
    v=.55*(x-160)+.835*(1550-z)
    r=.835*(x-160)-.55*(1550-z)+37
    c,yc=profil(v,[(90,0,20),(160,0,20),(200,-4,24),(270,-10,22),
                   (310,-11,22),(340,-14,16),(380,-18,4),(430,-21,-11),
                   (490,-24,-33),(550,-30,-54)])
    r-=c
    a=np.degrees(np.arctan2(r,yc-y))
    yon=((.835*nx+.55*nz)*r+ny*(y-yc))/np.maximum(1,np.hypot(r,y-yc))
    koru=gec(-.04,.45,yon)*gec(108,149,x)*gec(-84,-54,r)
    def bas(*k):
        return kas(v,a,k,True)
    # Ön, orta, arka deltoid tek bir yuvarlak başta kaynaşır.
    on=bas((-8,23,24,0),(26,35,40,5.8),(56,27,49,15),(88,24,53,15.8),
           (120,32,45,12),(148,47,30,5.5),(182,68,13,0))
    yan=bas((-26,79,31,0),(15,78,64,2),(62,78,72,3.1),(99,79,68,4.5),
            (127,81,61,7.6),(150,84,47,4.3),(180,86,19,0))
    arka=bas((-12,139,29,0),(42,139,54,6),(84,133,57,9),(121,122,51,8),
             (150,110,33,4.8),(175,98,21,0))
    # Eski haritanın köprücük altında bıraktığı yerel köşeyi al.
    kose=bas((-20,29,31,0),(10,23,43,5.3),(30,15,41,4.1),(68,10,30,0))
    gecis=bas((53,-5,15,0),(80,-1,24,3.1),(99,3,22,3.2),(128,8,14,0))
    pazi=bas((95,-12,24,0),(138,-14,48,5.4),(191,-12,62,11),
             (222,-12,59,10),(250,-12,51,6.8),(280,-19,22,0))
    triseps=bas((113,157,28,0),(160,152,54,6.6),(204,151,64,9),
                (247,157,58,6.3),(294,166,34,0))
    brak=bas((157,61,16,0),(200,59,35,3.9),(234,55,33,4.6),(282,52,18,0))
    dis=bas((241,50,20,0),(288,39,42,3.8),(343,32,55,8.7),
            (376,29,55,7.6),(437,22,42,3.3),(511,15,22,0))
    ic=bas((292,-52,24,0),(333,-47,47,5),(376,-43,58,7.7),
           (403,-39,53,6.6),(457,-26,37,2.8),(518,-19,21,0))
    ekst=bas((288,122,31,0),(345,116,58,5.1),(388,109,66,5.7),
             (442,95,54,3.5),(505,84,28,0))
    dirsek=1-.83*kubbe((v-289)/43)*kubbe((a+13)/53)
    koltuk=1-.95*gec(219,144,v)*gec(-26,-71,a)*gec(-158,-117,a)
    omuz=birles(on,yan,arka)-kose+gecis
    sinir=1-.73*kubbe((v-70)/68)*kubbe((a-91)/48)
    govde_payi=1-gec(187,158,x)*gec(85,122,v)
    # Oturuşta arka başın kol ile birleştiği dış hat.
    pay=1-.28*kubbe((v-174)/44)*kubbe((a-114)/42)
    hacim=birles(omuz.clip(0)*sinir,pazi,triseps,brak,dis,ic,ekst)
    return koru*koltuk*dirsek*govde_payi*pay*(hacim+omuz.clip(max=0))

def bacak(x,y,z,nx,ny,nz):
    cx,cy=profil(z,[(190,117,24),(400,113,21),(480,112,23),(545,111,11),
                    (590,108,-10),(660,101,-26),(720,101,-30),(840,99,-30),
                    (950,95,-35),(1100,89,-27)])
    a=np.degrees(np.arctan2(x-cx,cy-y))
    yon=((x-cx)*nx+(y-cy)*ny)/np.maximum(1,np.hypot(x-cx,y-cy))
    koru=gec(-.02,.47,yon)*gec(0,18,x)
    def bas(*k):
        return kas(z,a,k,True)
    # Dört başlı kasın yüzeyde kalan üç karnı, patellayı çevreler.
    rf=bas((660,11,13,0),(735,12,24,8),(825,10,29,15.2),
           (887,9,29,14),(967,10,23,7.3),(1053,16,12,0))
    vl=bas((661,48,15,0),(720,55,31,7.3),(814,59,39,11.8),
           (864,58,38,10.7),(950,53,31,4.3),(1030,47,20,0))
    vm=bas((638,-23,12,0),(662,-22,25,8.4),(699,-24,32,12.1),
           (753,-26,30,9.2),(825,-29,20,4.8),(905,-24,13,0))
    adduktor=bas((705,-72,17,0),(791,-68,34,7.1),(871,-61,38,10.5),
                 (928,-54,34,7.4),(986,-44,18,0))
    arka1=bas((622,118,14,0),(702,123,34,4.8),(815,132,49,9.2),
              (876,142,45,7.8),(966,154,28,0))
    arka2=bas((634,-124,14,0),(728,-130,34,5.3),(816,-137,45,8.7),
              (882,-144,44,6.1),(955,-155,30,0))
    kalca=bas((902,156,26,0),(954,164,55,6.4),(1012,169,66,9),
              (1067,165,66,6),(1146,148,32,0))*gec(-5,42,y)*gec(2,36,x)
    # Gastrocnemius: iç baş biraz daha aşağı iner. Aşil ince kalır.
    bi=bas((287,-148,18,0),(355,-149,41,5.2),(426,-142,51,11.5),
           (476,-135,46,9.1),(525,-138,35,4.1),(573,-157,22,0))
    bd=bas((318,146,16,0),(385,142,40,5.4),(451,131,48,10.8),
           (491,128,44,9.2),(541,130,33,3.1),(577,153,17,0))
    # Soleusun iç kenarı oturuşta öne döner. Baldırın iki başından
    # aşağıya, iç malleolün üstüne doğru incelerek devam eder.
    soleus=bas((247,-99,15,0),(322,-85,31,2.7),(392,-76,39,5.8),
               (448,-70,41,6.1),(502,-67,33,3.7),(552,-64,19,0))
    kaval=bas((179,17,16,0),(284,27,25,1.8),(397,35,33,5.2),
              (451,37,36,5.6),(513,45,30,2.4),(564,56,16,0))
    diz=gec(40,91,abs(z-601))
    kasik=(1-gec(911,1038,z)*gec(87,22,abs(a)))*(1-gec(870,956,z)*gec(46,8,x))
    hacim=birles(rf,vl,vm,adduktor,arka1,arka2,kalca,bi,bd,soleus,kaval)
    # Geniş, sığ geçişler. Ayrım, küçük ölçekli oyma kaybolunca da okunur.
    vadi=bas((691,28,7,0),(762,30,14,1.7),(846,31,15,2.4),
             (921,30,12,1.6),(993,26,7,0))
    vadi+=bas((667,-4,7,0),(754,-6,14,1.8),(831,-11,13,2.2),
              (911,-17,14,1.7),(980,-21,7,0))
    # Kasıkta oturuşla daralan kesit. Kıvrımda eski negatif oymanın
    # yüzleri ters çevirmemesi için önde ve arkada küçük geçiş payı bırak.
    kat=gec(74,45,x)*gec(870,921,z)*gec(1005,960,z)
    ic=.87*gec(45,20,x)*gec(910,939,z)*gec(984,959,z)*gec(12,-32,y)
    ic+=.28*kubbe((y+34)/19)*kubbe((z-948)/17)*gec(41,19,x)
    ic+=.26*kubbe((y-43)/22)*kubbe((z-944)/16)*gec(61,38,x)
    return (hacim-vadi)*koru*kasik*diz*(1-.45*kat)+ic

def temas(p,m):
    """uZ'de karşı karşıya gelen bölgeleri bul, payı dinlenme ağında yay.
    Sağ veya solda oluşan bir temas, aynı kesitte iki tarafa da uygulanır.
    """
    otur=np.load('uZ.npz')
    u=otur['P']*1000+otur['N']*np.load('uK_h.npy')[0,:,None]
    din=p.copy()
    din[:,0]=abs(din[:,0])
    x,y,z=din.T
    bacak=x<212
    koltuk=(z>1240)&(z<1378)&(x<260)
    bolgeler=[
        (bacak&(z>651)&(z<910),bacak&(z<553)&(z>310)),
        (koltuk&(x<164),koltuk&(x>165)),
        (bacak&(z>1025)&(z<1130),bacak&(z>785)&(z<975))]
    for sol,sag in bolgeler:
        i,j=np.flatnonzero(sol),np.flatnonzero(sag)
        d,k=cKDTree(u[j]).query(u[i],distance_upper_bound=8)
        sec=d<8
        if np.any(sec):
            yakin=din[np.r_[i[sec], j[k[sec]]]]
            # Kesitteki ağ sıklığına bağlı olmayan, mm cinsinden sönüm.
            t=np.flatnonzero((m>0)&(z>yakin[:,2].min()-41)&(z<yakin[:,2].max()+41))
            r=cKDTree(yakin).query(din[t],distance_upper_bound=40)[0]
            m[t]*=gec(4,40,r)

def silme(sx,y,z,nx,ny):
    # Ön uyluğun çakışan oyukları. İç ve dış sınırlar ayrı eğrilerdir.
    x=abs(sx)
    ic,dis=profil(z,[(632,73,115),(685,48,141),(766,39,157),
                     (862,38,161),(950,43,156),(1032,83,130)])
    on=gec(633,690,z)*gec(1032,947,z)*gec(ic-18,ic+14,x)*gec(dis+18,dis-12,x)
    on*=gec(-42,-99,y)*gec(.05,.5,-ny)
    # Yalnız sağ kalça önü (modelde -x). Oluğun kıvrımını y-z'de izle.
    c,w=profil(z,[(910,-77,20),(962,-99,31),(995,-110,34),
                   (1040,-103,30),(1090,-108,24),(1132,-108,22)])
    iz=gec(910,957,z)*gec(1134,1091,z)*gec(w+14,w*.43,abs(y-c))
    iz*=gec(96,122,-sx)*gec(.14,.49,-nx)
    return np.maximum(.92*on,iz)

def yuvarla(p,n,m,h,merkez,yon,yaricap,dolgu,karin=False):
    """İki yandan ortak bir ikinci derece yüzey uydur, normal boyunca düzelt.
    Eğriyi hesaplarken oymanın geniş ölçekli payını kullan. Karın bloğunun
    dış ucunda kalan kısa çentiği ayrıca yerel olarak telafi et.
    """
    r=yaricap
    x,y,z=merkez
    i=np.flatnonzero((abs(abs(p[:,0])-x)<r)&(abs(p[:,1]-y)<r)&(abs(p[:,2]-z)<r))
    q=p[i].copy()
    a=n[i].copy()
    a[:,0]*=np.sign(q[:,0])
    q[:,0]=abs(q[:,0])
    q-=merkez
    w=yon/np.linalg.norm(yon)
    u=np.cross(w,[0,0,1])
    u/=np.linalg.norm(u)
    b=np.stack([u,np.cross(w,u),w],axis=1)
    q,a=q@b,a@b
    d=np.linalg.norm(q,axis=1)/r
    sec=(d<1)&(a[:,2]>.25)
    i,q,a,d=i[sec],q[sec],a[sec],d[sec]
    # Teğet düzleminde 1 mm ızgara, ağ sıklığına göre normalize edilir.
    uv=q[:,:2].T+r
    def suz(deger):
        g=np.zeros((2*r+1,2*r+1))
        np.add.at(g,tuple(np.rint(uv).astype(int)),deger)
        return map_coordinates(gaussian_filter(g,7),uv)
    genis=suz(h[i])/suz(1.)
    taban=m[i]+genis
    X,Y,Z=(q+a*taban[:,None]).T
    A=np.column_stack([np.ones_like(X),X,Y,X*X,X*Y,Y*Y])
    agirlik=gec(.25,.65,a[:,2])*gec(1,.76,d)
    c=np.linalg.lstsq(A*agirlik[:,None],Z*agirlik,rcond=None)[0]
    # Normale göre bir Newton adımı. Dış çeperde teğet sürekliliği korunur.
    egim=a[:,2]-a[:,0]*(c[1]+2*c[3]*X+c[4]*Y)-a[:,1]*(c[2]+c[4]*X+2*c[5]*Y)
    pay=gec(1,.38,d)*gec(.25,.62,a[:,2])
    m[i]+=pay*(A@c+dolgu-Z)/np.maximum(.65,egim)
    if karin:
        # İki yanda farklı derinlikteki kısa oyuğu sadece uçta dengele.
        # Alt kenarda normaller birbirine yaklaşır, kabartmayı burada azalt.
        x=abs(p[i,0])
        z=p[i,2]
        m[i]+=pay*(genis-h[i])
        m[i]-=3.6*kubbe((x-76)/32)*kubbe((z-1358)/17)*gec(1,.65,d)

def uret():
    d=np.load('B_din.npz')
    p=d['P']*1000
    n=d['N']
    x,y,z=p.T
    m=np.zeros(len(p),'f4')
    s=np.zeros_like(m)
    for f,mask in [(govde,(abs(x)<196)&(z>1035)&(z<1570)),
                   (kol,(abs(x)>105)&(z>1010)&(z<1610)),
                   (bacak,(abs(x)<225)&(z>172)&(z<1155))]:
        i=np.flatnonzero(mask)
        xx=x[i]
        m[i]+=f(abs(xx),y[i],z[i],np.sign(xx)*n[i,0],n[i,1],n[i,2])
    i=np.flatnonzero((z>630)&(z<1140)&(abs(x)<208))
    s[i]=silme(x[i],y[i],z[i],n[i,0],n[i,1])
    h=np.load('uK_h.npy',mmap_mode='r')[0]
    yuvarla(p,n,m,h,(82,-132,1366),(.38,-.86,-.35),39,.1,karin=True)
    yuvarla(p,n,m,h,(173,-59,1531),(.34,-.8,.5),68,1.6)
    m[abs(m)<1e-6]=0
    s[s<1e-6]=0
    temas(p,m)
    return m,s

if __name__=='__main__':
    m,s=uret()
    for ad,v in [('kutle_a',m),('sil_a',s)]:
        assert v.dtype==np.float32 and np.isfinite(v).all()
        print(ad,v.shape,v.min(),v.max(),np.count_nonzero(v))
        np.save(ad+'.npy',v)
    if len(sys.argv)>1:
        H=np.load('uK_h.npy')
        H[0]=H[0]*(1-s)+m
        np.save(sys.argv[1],H)
