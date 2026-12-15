"""AYK • Ortografik tarama. Tüm kesitler dünya uzayında, mm.
Zemin -4, tepe 1854. Çizimin iki yarısı yalnız merkezlenir, en boy korunur.
"""
import numpy as np
from pathlib import Path
D=Path(__file__).resolve().parents[2]
T=D/'build/tmp'
Z=np.arange(-4,1855,2)
F=2949/1858
S=2260/1858
def sm(a,b,t):
    u=np.clip((t-a)/(b-a),0,1)
    return u*u*(3-2*u)
def ga(t):return np.exp(-t*t)
def ip(t,*p):
    return np.interp(t,*np.array(p).T)
def yum(a,r=8):
    k=int(3*r)
    w=ga(np.arange(-k,k+1)/r)
    return np.convolve(np.pad(a,k,mode='edge'),w/w.sum(),'valid')
def oku(ad):
    import bpy
    im=bpy.data.images.load(str(D/'referans'/('anatomy_'+ad+'.png')))
    im.colorspace_settings.name='Non-Color'
    w,h=im.size
    a=np.empty(w*h*4,'f')
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h,w,4)[::-1,:,0].copy()
def hazirla():
    for k in ('3x','yan','silu_yan','silu_on','silu_arka'):
        np.save(T/(k+'.npy'),oku(k))
def ref():
    # sol ve sağ yarıda gövdeyle kol arasındaki gölgeler için ayırıcı hat
    row=np.clip(np.rint(54+(1854-Z)*F).astype(int),54,3002)
    ayir=ip(row,(640,269),(730,259),(800,258),(900,262),(1010,278),
             (1180,291),(1340,345),(1480,340),(1640,348))
    def yarim(a):
        v=a[row,:545]>.5
        t=np.arange(545)
        gov=v&(t<ayir[:,None])
        kol=v&~gov
        dis=lambda m:np.where(m,t,-1).max(1)+1.
        ic=lambda m:np.where(m,t,545).min(1)*1.
        # Orta çizgide çizilmiş yarık veya gölge, kasın dış hattı değildir.
        g=dis(gov)
        g=np.where((row<735)|(row>1653),dis(v),g)
        i=ic(kol)
        # Görünmeyen koltuk altı için anatomy_3x üzerindeki elle okunan kontur.
        ust=ip(row,(500,153),(570,197),(640,247),(690,266),(745,269),
               (805,268),(850,277),(890,287),(930,296),(960,309),(1000,316))
        i=ust+sm(854,980,row)*(np.where(row>1000,i-ust,np.clip(i-ust,-8,9)))
        return np.array([dis(v),g,ic(v),i])/F
    data=[]
    for k,c in [('silu_on',590),('silu_arka',573)]:
        a=np.load(T/(k+'.npy'))
        data.append((yarim(a[:,c:])+yarim(a[:,c-1::-1]))*.5)
    a=np.load(T/'silu_yan.npy')[np.rint(49+(1854-Z)*S).astype(int)]>.5
    y0=(a.argmax(1)-940)/S
    y1=(a.shape[1]-a[:,::-1].argmax(1)-940)/S
    # Profilde kolun gövde üzerinde kalan sınırı, piksel olarak işaretlenen yaylar
    j=49+(1854-Z)*S
    ant=ip(j,(405,932),(430,877),(460,861),(500,854),(535,860),(568,880),
        (640,881),(702,885),(750,895),(792,911),(824,898),(879,882),
        (945,875),(1000,866),(1075,845),(1105,836),(1170,790),(1240,778),(1310,798))
    post=ip(j,(405,942),(430,1001),(460,1031),(495,1042),(535,1036),
        (558,1026),(620,1037),(664,1037),(730,1025),(795,1018),(826,1022),
        (858,1010),(930,991),(1000,967),(1100,921),(1130,913),(1170,917),(1250,905),(1310,847))
    return (*data,np.array([y0,y1,(ant-940)/S,(post-940)/S]))

def sinir(P,E):
    # Her yatay düzlemle kenarların tüm kesişimleri. Düğüm yoğunluğundan bağımsız.
    a,c=E.T
    z=P[:,2]
    h=np.searchsorted(Z,z)
    i=np.minimum(h[a],h[c])
    n=abs(h[a]-h[c])
    k=np.repeat(np.arange(len(a)),n)
    l=np.arange(len(k))+np.repeat(i-n.cumsum()+n,n)
    A=P[a[k]]
    B=P[c[k]]
    R=A+(B-A)*((Z[l]-A[:,2])/(B[:,2]-A[:,2]))[:,None]
    x,y,t,r=R.T
    x=abs(x)
    def ken(v,which,low=False):
        m=np.full(len(Z),-np.inf)
        np.maximum.at(m,l[which],(-v if low else v)[which])
        ok=np.isfinite(m)
        return np.interp(Z,Z[ok],m[ok])*(-1 if low else 1)
    kol=r>.5
    return np.array([ken(x,x>=0),ken(x,~kol),ken(x,~kol,True),ken(x,kol,True),
                    ken(y,~kol,True),ken(y,~kol),ken(y,kol,True),ken(y,kol)])
def al(b):
    import bpy
    bpy.context.view_layer.update()
    ev=b.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    co=np.empty(len(ev.vertices)*3,'f')
    ev.vertices.foreach_get('co',co)
    E=np.empty(len(ev.edges)*2,'i')
    ev.edges.foreach_get('vertices',E)
    a=ev.attributes['KolPayi'].data
    w=np.empty(len(a),'f')
    a.foreach_get('value',w)
    return np.column_stack((co.reshape(-1,3)*1000,w)).astype(float),E.reshape(-1,2)
def eklemler(b,rig):
    # Bilek ve parmakların dönme merkezlerini yeni uzunluğa taşı.
    # İsimler, hiyerarşi, eksenler ve kemik sayısı sabit.
    import bpy
    bpy.context.view_layer.objects.active=rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bones=rig.data.edit_bones
    for s in ('L','R'):
        for kok,mm in [('upperarm',32),('lowerarm',63)]:
            p,q=[bones[kok+'0'+i+'.'+s] for i in '12']
            ilk=p.head.copy()
            son=q.tail.copy()
            u=-mm*.001*(son-ilk).normalized()
            k=p.length/(p.length+q.length)
            eski=[(a,a.head.copy(),a.tail.copy()) for a in q.children_recursive]
            p.tail=p.tail+u*k
            q.head=p.tail
            q.tail=son+u
            for a,h,t in eski:
                a.head=h+u
                a.tail=t+u
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.context.view_layer.objects.active=b
    bpy.context.view_layer.update()

def uygula(b,rig):
    import bpy
    me=b.data
    bpy.context.view_layer.update()
    orig=np.array([v.co[:] for v in b.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices])*1000
    eklemler(b,rig)
    names={g.index:g.name for g in b.vertex_groups if g.name in rig.data.bones and rig.data.bones[g.name].use_deform}
    # Kaldırılan kolda omuz eklemi çevresindeki ağırlık geçişini yumuşat.
    a,c=np.array([e.vertices[:] for e in me.edges]).T
    a,c=np.r_[a,c],np.r_[c,a]
    x,y,z=orig.T
    region=sm(118,180,abs(x))*sm(1360,1460,z)*sm(1600,1545,z)
    region+=sm(163,193,abs(x))*sm(1080,1155,z)*sm(1320,1260,z)
    den=np.bincount(a,minlength=len(z))
    for i,n in names.items():
        if not n.startswith(('upperarm','lowerarm','shoulder','clavicle','spine0','breast','neck')):continue
        w=np.array([sum(g.weight for g in v.groups if g.group==i) for v in me.vertices])
        for _ in range(4):
            w+=.62*region*(np.bincount(a,w[c],minlength=len(z))/np.maximum(den,1)-w)
        for j in np.where((w>1e-6)&(region>0))[0]:
            b.vertex_groups[i].add([int(j)],w[j],'REPLACE')
    mat={i:np.array(rig.pose.bones[n].matrix @ rig.data.bones[n].matrix_local.inverted()) for i,n in names.items()}
    M=[];pay=[]
    for v in me.vertices:
        w=[(a.group,a.weight) for a in v.groups if a.group in names]
        tot=sum(t for i,t in w)
        M.append(sum((mat[i]*t for i,t in w),np.zeros((4,4)))/tot if tot else np.eye(4))
        pay.append(sum(t for i,t in w if names[i].startswith(('upperarm','lowerarm','wrist','metacarpal','finger'))))
    inv=np.linalg.inv(M)
    at=me.attributes.new('KolPayi','FLOAT','POINT')
    at.data.foreach_set('value',np.asarray(pay,'f'))
    P,E=al(b)
    P[:,:3]=orig
    x,y,z,r=P.T
    p=sm(.23,.61,r)
    at.data.foreach_set('value',p.astype('f'))
    sig=np.sign(x)
    X=abs(x)
    # Uzunluk, dirsek ve el bileği. Omuz kuşağını önce düşey yönde kur.
    z+=p*ip(z,(750,97),(935,96),(1060,72),(1217,35),(1360,14),(1450,0))
    # Ense ucunu kafatasının içine al, çenenin altını açık bırak.
    y-=sm(1620,1700,z)*17
    x*=1-.115*sm(1640,1700,z)
    z+=sm(1460,1535,z)*sm(1640,1560,z)*ip(X,(0,0),(57,3),(90,14),(131,32),(168,24),(204,14),(233,7),(258,0))
    # Pektoralin alt kıvrımı ve sternum, iki kas başı arasındaki girinti.
    y+=sm(-55,-125,y)*(1-p)*(10*ga((z-1356-27*(X/162)**4)/14)
                 +8*ga(X/12)*ga((z-1445)/87))
    # Dirsek etrafında humerus ve radius arasında geçiş
    y+=p*(17*ga((z-1305)/138)-22*sm(1130,970,z))
    # Parmak uçlarını bilekle birlikte taşı. Elin açısını koru.
    x+=sig*p*(15*sm(1120,1020,z)-6*sm(990,860,z))
    def yaz():
        Q=np.column_stack((P[:,:3]*.001,np.ones(len(P))))
        A=(inv@Q[:,:,None])[:,:3,0]
        me.vertices.foreach_set('co',A.astype('f').ravel())
        me.update()
    yaz()
    m=b.modifiers.new('Ölçüm','SUBSURF');m.levels=1
    b.modifiers.move(1,0)
    o,a,yan=ref()
    d,g,i,k=(o+a)*.5
    # İşaretli koltuk altı gölgelerinde gövdeyi ayrı ölç.
    g=np.where(Z>1400,ip(Z,(1400,151),(1440,162),(1480,167)),g)
    i=np.where(Z>892,ip(Z,(892,10),(921,7),(935,0)),i)
    hedef=np.array([d,g,i,k,*yan])
    iz=[]
    for it in range(5):
        Q,B=al(b)
        mevcut=sinir(Q,B)
        iz.append(mevcut)
        X=abs(x)
        dis,gov,ic,kol,fr,bk,af,ab=mevcut
        def oku1(a):return np.interp(z,Z,a)
        def fark(j,lo,hi,rad=9,lim=40):
            l=(Z>=lo)&(Z<=hi)
            delta=(hedef-mevcut)[j,l]
            return oku1(yum(np.clip(np.interp(Z,Z[l],delta),-lim,lim),rad))
        def oran(v,alt,ust):
            return np.clip((v-oku1(alt))/np.maximum(12,oku1(ust-alt)),0,1)
        ux=oran(X,kol,dis)
        disx=fark(0,1000,1540,7)
        icx=fark(3,1010,1380,9)
        arm=ux*disx+(1-ux)*icx
        arm=arm*sm(975,1045,z)+disx*.40*sm(1045,975,z)*sm(862,955,z)
        # Bacak iç kenarını perinede gövde orta hattına sürekli bağla.
        u=oran(X,ic,gov)
        leg=u*fark(1,50,1410,8)+(1-u)*fark(2,60,898,9)*sm(963,894,z)*sm(0,14,X)
        leg*=sm(5,73,z)
        # Omuz tepesi dik olmayan bir kontur. Yatay adımları sınırla.
        dx=leg*(1-p)+arm*p
        dx=dx*sm(1480,1380,z)+disx*sm(1380,1480,z)*sm(138,242,X)*sm(1560,1518,z)
        dx+=fark(0,1560,1630,6,12)*sm(1538,1572,z)*sm(1644,1614,z)*sm(24,93,X)
        t=oran(y,fr,bk)
        prof=(1-t)*fark(4,44,1619,8)+t*fark(5,44,1660,10)
        prof*=sm(2,64,z)*sm(1665,1615,z)
        v=oran(y,af,ab)
        cap=(1-v)*fark(6,997,1524,8)+v*fark(7,997,1524,8)
        cap*=sm(1557,1512,z)*sm(867,994,z)
        # Kolun dış yüzü ve omuzun gövdeye bağlandığı geçiş bölgesi.
        w=sm(.08,.80,p+sm(1390,1460,z)*sm(156,206,X)*.41)
        dy=prof*(1-w)+cap*w
        # Omuz/toraks kesişiminde iki alanın çatışmasını sönümle.
        q=.78 if it<2 else .50
        x+=sig*dx*q
        y+=dy*q
        yaz()
    np.save(T/'adimlar.npy',np.stack(iz))
    # Başparmak çizimde avuca daha yakın ve aşağıya yönelmiş.
    el=p*sm(1020,956,z)
    bas=el*sm(282,255,abs(x))*sm(890,934,z)*sm(-67,-95,y)
    x+=sig*(el*ip(z,(850,-2),(900,7),(948,8),(1000,0))+bas*5)
    z-=bas*16
    y-=el*(7+sm(965,900,z)*9)
    # Topuk içi / ayak dışı iki görünüm arasındaki ortalamaya yaklaşsın.
    x+=sig*sm(80,34,z)*(2.5*sm(150,197,abs(x))-4.8*sm(129,95,abs(x)))
    yaz()
    b.modifiers.remove(m)
    bpy.context.view_layer.update()
