"""AYK+ anatomik yüzey. NumPy ile pozdaki mm koordinatlarını UV'ye işler.
RGB: tendon/oluk tonu, rölyef, lif. Blender'ın python.exe'si yeterli."""
from pathlib import Path
import numpy as np, struct, zlib, sys
D=Path(__file__).resolve().parents[2]/'build/animasyon/sema'
T=int(sys.argv[1]) if __name__=="__main__" and len(sys.argv)>1 else 4096
def png(path,a):
    def chunk(k,d):
        return struct.pack('>I',len(d))+k+d+struct.pack('>I',zlib.crc32(k+d))
    h,w,c=a.shape
    data=b''.join(b'\x00'+row.tobytes() for row in a[::-1])
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',w,h,8,2 if c==3 else 0,0,0,0))+chunk(b'IDAT',zlib.compress(data,4))+chunk(b'IEND',b''))
def tara():
    v=np.load(D/'yuzey.npz')
    pos=np.zeros((T,T,3),np.float32)
    for pts,uv in zip(v['co'][v['tv']]*1000,v['tuv']*T-.5):
        (ax,ay),(bx,by),(cx,cy)=uv
        den=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
        if abs(den)<1e-6:continue
        x,y=uv.min(0).astype(int)
        r,s=uv.max(0).astype(int)+1
        yy,xx=np.ogrid[y:s,x:r]
        a=((by-cy)*(xx-cx)+(cx-bx)*(yy-cy))/den
        b=((cy-ay)*(xx-cx)+(ax-cx)*(yy-cy))/den
        i,j=np.where((a>=-1e-6)&(b>=-1e-6)&(a+b<=1.000001))
        pos[y+i,x+j]=pts[2]+a[i,j,None]*(pts[0]-pts[2])+b[i,j,None]*(pts[1]-pts[2])
    return pos
def sat(t):return np.clip(t,0,1)
def sm(a,b,t):
    f=sat((t-a)/(b-a))
    return f*f*(3-2*f)
def ga(t):return np.exp(-t*t)
def interp(x,ts,vs):return np.interp(x,ts,vs).astype('f')
def profil(t,values):
    if np.isscalar(values):return values
    u=sat(t)*(len(values)-1)
    i=u.astype(int)
    f=u-i
    v=np.array([values[0],*values,values[-1],values[-1]],'f')
    a,b,c,d=v[i],v[i+1],v[i+2],v[i+3]
    return b+.5*f*(c-a+f*(2*a-5*b+4*c-d+f*(3*(b-c)+d-a)))
def lif(s,t):
    # Çeşitli genişlikte fasiküller ve aralarındaki daha ince lifler
    a=s+.55*np.sin(.083*s+.036*t)+.32*np.sin(.32*s-.024*t)
    f=np.sin(1.04*a+.5*np.sin(.56*a))+.57*np.sin(1.73*a+.013*t)+.53*np.cos(.605*a-.015*t)+.46*np.cos(2.46*a)
    # Lif kalınlığında bağımsız değişim, düzenli tarak etkisini kırar
    f+=.55*np.sin(.41*a+.61*np.cos(.38*a)-.02*t)+.37*np.sin(3.21*a+.014*t)
    return f*(.76+.23*np.cos(.243*s+.052*t)+.16*np.sin(.71*s-.017*t))*.48
def boya(p):
    x,y,z=p.T;x=abs(x)
    a=np.zeros_like(x);h=a.copy();f=a.copy();w=a.copy()
    def isaret(d,k,gen=1.7):
        # Dar gölge ile geniş, yumuşak kesit birbirinden bağımsızdır.
        a[:]-=k*(.31*ga(d/gen)+.17*ga(d/5.8))
        h[:]-=k*(.19*ga(d/3.8)+.18*ga(d/10))
    def serit(u,v,ilk,son,sol,sag,etki=1,kuv=.7,yon=.55,don=0):
        if not np.any((u>=min(ilk,son))&(u<=max(ilk,son))&(etki>0)):return
        t=(u-ilk)/(son-ilk)
        # Bir kasın iki kenarı ve lif demetinin bu kenarlar arasındaki akışı
        lo=profil(t,sol);hi=profil(t,sag)
        d=np.minimum(v-lo,hi-v)
        boy=abs(son-ilk)
        bit=sm(0,min(.28,19/boy),np.minimum(t,1-t))*etki
        isaret(d,kuv*bit)
        ic=sm(-1,5,d)*bit
        e=ic>w
        if not e.any():return
        ar=hi-lo+1e-3
        faz=(v-(lo+hi)*.5)*((1-yon)+yon*55/np.maximum(28,ar))+don*np.sin(np.pi*t)
        f[e]=lif(faz[e],u[e])*ic[e]
        w[e]=ic[e]
        h[:]+=kuv*ic*(.06+.19*sm(0,24,d))
        a[:]+=kuv*ic*(.11*sm(0,24,d)-.06)
    kol=sm(184,210,x)*sm(890,960,z)
    on=sm(8,-52,y); ar=sm(-27,27,y)
    bel=(1-kol)*on
    # Göğüs lifleri humerusa yaklaşırken yelpaze biçiminde toplanır
    pu=(x-4)/183
    alt=profil(pu,[1370,1353,1348,1352,1364,1403,1424])
    ust=profil(pu,[1511,1521,1530,1536,1516,1472,1426])
    d=np.minimum(np.minimum(z-alt,ust-z),x-7-11*ga((z-1518)/34)-5*ga((z-1357)/18))
    pc=on*sm(193,166,x)
    isaret(d,.84*pc,2.1)
    ic=pc*sm(-2,8,d)
    faz=(z-1434+11*sat(pu)**2+5*np.sin(sat(pu)*3.14))/(1-.79*sat(pu)**1.34)
    f+=1.14*ic*lif(faz,x);w+=ic
    h+=ic*(.07+.27*sm(0,40,d));a+=ic*(.14*sm(0,38,d)-.05)
    a+=bel*(.22*ga(x/11)*sm(1315,1390,z)*sm(1555,1500,z)+.21*ga((z-ust-6)/6)*sm(5,29,x)*sm(162,135,x))
    # Rectus abdominis: çizgilerin aralarında açık tendinöz şeritler
    az=z+12*(x/80)**1.65*sm(1050,1310,z)
    c=interp(z,[930,1025,1140,1240,1355],[19,53,76,83,76])
    for bot,top in [(946,1135),(1140,1207),(1212,1281),(1287,1353)]:
        r=19
        dx=np.maximum(5-x,x-c)+r
        dz=np.maximum(bot-az,az-top)+r
        dist=np.sqrt(np.maximum(0,dx)**2+np.maximum(0,dz)**2)+np.minimum(np.maximum(dx,dz),0)-r
        mask=bel*sm(-48,-85,y)
        isaret(dist,.47*mask)
        ic=sm(1,-6,dist)*mask
        h+=ic*(.11+.17*sm(0,-25,dist))
        a+=ic*(.12*sm(0,-28,dist)-.1)
        f+=ic*lif(x-3*np.sin(z*.016)-.39*(c-68),z)*1.02
        w+=ic
    a+=bel*sm(928,975,z)*sm(1364,1332,z)*sm(c+20,c,x)*.17*(1-sat(w))
    nav=np.sqrt(x*x+((z-1137)*1.18)**2)
    a-=.49*ga(nav/7)*bel;h-=.38*ga(nav/6)*bel
    # Dış oblik ve serratus, kaburgaları takip eden dişler
    fl=sm(62,90,x)*sm(182,150,x)*sm(30,-18,y)
    for i in range(4):
        b=1335-36*i
        serit(x,z,79+4*i,176-i*5,[b-12,b-22,b-6,b+25],[b-10,b+10,b+25,b+29],fl*sm(1353,1331,z),.88,.25)
    ob=sm(966,1020,z)*sm(1290,1190,z)*sm(c+2,c+18,x)*sm(10,-26,y)*(1-kol)
    f+=ob*lif(.71*x-.68*z+7*np.sin(z/56),z)*.79
    a+=.13*ga((x-c-6)/9)*bel*sm(920,1020,z)*sm(1340,1290,z)
    tendon=abs(x-(z-907)*.77-12)
    isaret(tendon,.67*bel*sm(930,990,z)*sm(1120,1080,z))
    a+=.21*ga((tendon-6)/5)*bel*sm(925,984,z)*sm(1120,1080,z)
    # Boyun: sternokleidomastoid, ön şeritler, trapez ve klavikula
    nk=sm(7,-32,y)*sm(103,72,x)
    serit(z,x,1507,1689,[6,14,32,49,61],[17,40,55,62,64],nk,.92,.22)
    serit(z,x,1519,1648,[3,6,10],[9,18,28],nk,.55,.23)
    serit(z,x,1525,1640,[41,53,56],[92,69,59],nk,.63,.27)
    a+=.2*nk*ga((x-.29*(z-1510)-9)/6)*sm(1520,1550,z)
    a-=nk*ga(x/8)*sm(1520,1540,z)*sm(1620,1610,z)*(.16+.14*np.cos(z*.39))
    clav=1524+.15*x+7*np.sin(x*.036)
    isaret(z-clav+4,sm(14,40,x)*sm(189,140,x)*on*.58)
    a+=sm(14,40,x)*sm(189,140,x)*on*.31*ga((z-clav)/5)
    # Trapez, infraspinatus, teres, latissimus, bel fasyası ve gluteus
    back=ar*sm(218,177,x)
    serit(z,x,1240,1688,[3,5,6,9,13],[6,50,97,165,55,27],back*sm(1652,1584,z),.81,.4)
    serit(x,z,60,213,[1442,1408,1382,1431],[1447,1491,1522,1470],ar*sm(62,99,x),.72,.4,6)
    serit(x,z,57,198,[1393,1351,1355,1408],[1404,1393,1380,1422],ar*sm(57,96,x),.62,.32)
    serit(z,x,1044,1392,[7,24,42,59,80,128],[14,99,137,151,179,176],back*sm(1070,1140,z),.81,.55,9)
    serit(z,x,1025,1340,[4,4,7,6],[11,46,53,25],back*sm(1060,1130,z),.6,.27)
    serit(x,z,3,175,[974,936,915,920,986],[1084,1108,1113,1084,1004],ar,.83,.25,5)
    gm=ar*sm(0,35,x)*sm(185,130,x)*sm(917,958,z)*sm(1114,1073,z)
    f=f*(1-gm)+gm*lif(z+x*.72-9*np.sin(x/40),x)
    isaret(x,.77*ar*sm(885,970,z)*sm(1630,1580,z))
    # Bacaklarda hareketle beraber dönen silindirik koordinat. Açı radyan.
    cx=interp(z,[100,300,430,540,680,810,925,1010],[171,154,148,131,108,100,98,95])
    cy=interp(z,[120,400,530,700,820,955],[-3,10,-15,-34,-39,-23])
    th=np.arctan2(x-cx,cy-y)
    q=th*66
    qb=((th+2*np.pi)%(2*np.pi)-np.pi)*64
    leg=sm(221,186,x)*sm(4,26,x)*sm(1110,1015,z)*(1-ar*sm(891,942,z))
    # Kuadriseps başları, sartorius, adduktor, iliotibial bant
    serit(z,q,596,1017,[-13,-27,-23,-8,19,45],[-8,22,37,37,42,48],leg,.81,.52,3)
    serit(z,q,566,893,[-49,-72,-58,-38,-14],[-42,-19,-24,-24,-12],leg,.85,.37,6)
    serit(z,q,580,1040,[43,18,27,36,46,78],[46,74,91,95,88,80],leg,.87,.41,-6)
    serit(z,q,579,1022,[-94,-93,-74,-38,0,38],[-91,-79,-59,-23,17,42],leg,.81,.12)
    serit(z,q,680,996,[-103,-118,-121,-96,-53],[-101,-69,-39,-9,25],leg,.65,.4,7)
    serit(z,q,607,989,[88,91,94,88],[98,112,120,91],leg,.56,.19)
    # Biceps femoris ve medial hamstringler
    serit(z,qb,531,974,[-85,-98,-93,-81,-55],[-82,-38,-12,1,-24],leg,.78,.38)
    serit(z,qb,552,937,[65,-17,-11,-22],[72,44,58,3],leg,.83,.33)
    serit(z,qb,563,953,[74,51,54,27],[78,107,94,31],leg,.6,.48)
    # Diz tendonu ve tibialis
    a+=.17*leg*ga(q/27)*ga((z-556)/67)
    serit(z,q,112,510,[9,11,20,20,34],[14,37,58,65,44],leg,.69,.28)
    serit(z,q,122,499,[46,44,61,66],[53,83,107,71],leg,.62,.38)
    a+=.18*leg*ga((q-6)/12)*sm(99,230,z)*sm(528,470,z)
    serit(z,qb,292,523,[-60,-101,-83,-43],[-55,1,4,1],leg,.88,.45)
    serit(z,qb,279,519,[16,1,5,5],[23,100,88,32],leg,.9,.45)
    serit(z,qb,73,419,[-18,-29,-96,-107],[-16,-7,-30,-102],leg,.51,.4)
    serit(z,qb,81,407,[18,12,30,96],[21,38,98,103],leg,.51,.4)
    a+=.2*leg*ga(qb/18)*ga((z-182)/112)
    # Soleus üzerinde yandan görülen kas ve iki uzun tendon.
    serit(z,q,139,457,[89,105,109,110],[96,139,136,113],leg,.57,.2)
    serit(z,q,143,451,[-119,-137,-153,-141],[-115,-94,-77,-127],leg,.46,.19)
    # Omuzdan bileğe deltoid üç başı, pazu, triceps ve ön kol
    cx=interp(z,[907,1060,1170,1240,1380,1480,1565],[286,273,263,254,233,220,193])
    cy=interp(z,[913,1140,1240,1400,1550],[-39,-17,-14,-17,-16])
    ang=np.arctan2(x-cx,cy-y)
    q=ang*52
    qb=((ang+2*np.pi)%(2*np.pi)-np.pi)*52
    delto=sm(121,188,x)
    serit(z,q,1359,1550,[68,11,-16,-39,-75],[69,65,56,38,-57],delto,.91,.27,-8)
    serit(z,q,1359,1558,[73,63,55,42,18],[78,112,123,131,26],delto,.83,.31,8)
    serit(z,qb,1365,1541,[-94,-59,-41,-46],[-89,-5,22,-30],delto,.71,.34,-3)
    serit(z,q,1201,1444,[-22,-64,-77,-55,-30],[-13,16,24,18,-21],kol,.88,.35,8)
    serit(z,q,1201,1402,[14,10,25,20],[22,67,63,40],kol,.66,.32)
    serit(z,qb,1210,1450,[-41,-95,-92,-52],[-35,-34,2,3],kol,.85,.28)
    serit(z,qb,1240,1448,[-24,-36,-9,10],[-18,59,73,31],kol,.73,.4)
    serit(z,q,933,1263,[0,-23,-29,0,45],[12,19,59,64,50],kol,.79,.35,11)
    serit(z,q,914,1221,[-33,-59,-88,-75],[-23,-12,-20,-67],kol,.66,.31,-8)
    serit(z,q,930,1233,[31,29,49,77],[36,84,111,83],kol,.72,.28,-6)
    serit(z,qb,928,1220,[-83,-86,-71,-37],[-77,-20,-5,-28],kol,.63,.33,9)
    serit(z,qb,929,1220,[-23,-29,1,58],[-16,41,74,65],kol,.68,.27,-8)
    # Merkez ayrımları ile tendonlarda doğal, alçak kontrastlı bağ dokusu
    f+=.33*(1-sat(w))*lif(x+.38*y+.1*z,z)*sm(85,175,z)*sm(1700,1530,z)*sm(292,235,x)
    # Boynun yan yüzünde düz izdüşüm kulağın altında katlanır. Bu bölgeyi
    # enseden çene altına dek kesintisiz yay uzunluğuyla tekrar parametrikle.
    if z.max()>1540:
        u=62*np.arctan2(x,-y-21)
        mix=sm(1540,1589,z)*sm(139,78,x)*sm(32,54,u)
        a*=1-mix;h*=1-mix;f*=1-mix;w*=1-mix
        serit(z,u,1510,1694,[7,15,35,56,79],[23,47,66,79,89],mix,.76,.22,2)
        serit(z,u,1533,1682,[48,69,82,89],[106,100,99,95],mix,.44,.2,2)
        serit(z,u,1550,1702,[103,112,123,138],[164,157,149,141],mix,.49,.28,-2)
        serit(z,u,1556,1700,[165,158,153,159],[192,188,184,181],mix,.42,.31)
        # Ense tabanında ve kulağın altında lifler mat baş tonuna karışır.
        yum=sm(1601,1667,z+11*np.cos(u/62))*sm(95,63,x)
        a*=1-yum
        h*=1-yum
        f*=1-yum
    return (np.clip(np.stack([.64+a*.77,.49+h*.86,.5+f*.53],-1),0,1)*255+.5).astype('uint8')

if __name__=='__main__':
    pos=tara()
    dolu=pos[:,:,2]!=0
    print('UV',dolu.sum(),flush=True)
    tex=np.zeros((T,T,3),'uint8')
    # Z dilimleri, sadece ilgili kasların hesaplanmasını sağlar.
    iy,ix=np.where(dolu)
    zz=pos[iy,ix,2]
    for z0 in range(-50,1750,100):
        k=(zz>=z0)&(zz<z0+100)
        if not k.any():continue
        print('mm',z0,flush=True)
        for ids in np.array_split(np.where(k)[0],1+k.sum()//130000):
            i,j=iy[ids],ix[ids]
            tex[i,j]=boya(pos[i,j])
    for _ in range(10):
        for axis,off in [(0,1),(1,-1),(0,-1),(1,1)]:
            i,j=np.where(~dolu & np.roll(dolu,off,axis))
            tex[i,j]=tex[i-off*(axis==0),j-off*(axis==1)]
            dolu[i,j]=True
    tex[~dolu]=(163,125,128)
    png(D/'tx_lif.png',tex)
    png(D/'tx_form.png',tex[:,:,1:2])
