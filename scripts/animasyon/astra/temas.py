"""Squat sırasında karın / uyluk ve diz arkasındaki teması yumuşat."""
import bpy,numpy as np
from silu_oturt import sm,al
def agirliklar(b,rig):
    # Taban ve topukta kaval katkısını ayıkla, bilekte kademeli karışım.
    for v in b.data.vertices:
        if v.co.z>.094:continue
        s='L' if v.co.x>0 else 'R'
        ayak=b.vertex_groups['foot.'+s]
        t=float(sm(.094,.048,v.co.z))
        w={g.group:g.weight for g in v.groups if b.vertex_groups[g.group].name in rig.data.bones}
        pay=0
        for i,k in w.items():
            if b.vertex_groups[i].name.startswith('lowerleg'):
                pay+=k*t
                b.vertex_groups[i].add([v.index],k*(1-t),'REPLACE')
        if pay:ayak.add([v.index],min(1,pay+w.get(ayak.index,0)),'REPLACE')
    # Pelvis ağırlık geçişinde yüksek frekanslı sıçramaları azalt.
    vs=b.data.vertices
    q=np.array([v.co[:] for v in vs])*1000
    a,c=np.array([e.vertices[:] for e in b.data.edges]).T
    a,c=np.r_[a,c],np.r_[c,a]
    x,y,z=q.T
    mask=sm(863,968,z)*sm(1180,1070,z)*sm(230,183,abs(x))
    for g in b.vertex_groups:
        if not g.name.startswith(('upperleg','pelvis','spine05','root','spine04')):continue
        w=np.array([sum(j.weight for j in v.groups if j.group==g.index) for v in vs],float)
        for _ in range(4):
            w+=.62*mask*(np.bincount(a,w[c])/np.bincount(a)-w)
        for i in np.where((mask>0)&(w>1.e-7))[0]:
            g.add([int(i)],w[i],'REPLACE')
    b.data.update()

def kur(b,rig):
    eski={p.name:p.matrix_basis.copy() for p in rig.pose.bones}
    aktiv=[m.show_viewport for m in b.modifiers]
    for m in b.modifiers:m.show_viewport=m.type=='ARMATURE'
    import squat
    squat.temel()
    squat.poz(0)
    q,e=al(b)
    x,y,z,w=q.T
    squat.poz(1)
    P=al(b)[0][:,:3]
    V=P.copy()
    X,Y,H=V.T
    # Teğet düzlemlerde birbirine yaklaşan yüzeyleri çok yumuşakça ayır.
    # Kesişim yakınında izdüşüm vücut boyunca monoton ilerlemeli.
    def temas(sinir,normal,agirlik,gen):
        n=np.asarray(normal)
        d=sinir-V@n
        gecis=sm(-gen,gen,d)
        ust=sm(-40,40,z-(990 if n[1]<0 else 550))
        delta=d*agirlik*(gecis*ust+(1-gecis)*(1-ust))
        V[:]+=delta[:,None]*n/(n@n)
    kalca=sm(650,800,z)*sm(1320,1180,z)*sm(60,-72,y)*(.5+.5*sm(0,56,abs(x)))*(1-w)
    diz=sm(300,430,z)*sm(820,670,z)*sm(-80,10,y)
    temas(600+.19*(z-990),[0,-.47,1],kalca,12)
    temas(403+.22*(z-550),[0,.53,1],diz,10)
    a,c=e.T
    a,c=np.r_[a,c],np.r_[c,a]
    agir=1/np.maximum(5,np.linalg.norm(q[a,:3]-q[c,:3],axis=1))
    agir/=np.bincount(a,agir)[a]
    pay=sm(680,844,z)*sm(1300,1180,z)*sm(115,-10,y)*(1-w)
    pay+=sm(315,462,z)*sm(801,656,z)*sm(-87,3,y)
    for it in range(35):
        komsu=np.stack([np.bincount(a,agir*t[c],minlength=len(z)) for t in V.T],1)
        etki=pay if it<19 else pay*(np.exp(-((z-550)/79)**2)+np.exp(-((z-990)/146)**2))
        V+=.71*etki[:,None]*(komsu-V)
    # Alt bölümlemeden sonra da kıvrımın iki tarafında mesafe bırak.
    for orta,r,ofset,yon in [(1000,140,16,-.47),(551,110,20,.53)]:
        uzak=z-orta
        itme=ofset*pay*np.tanh(uzak/30)*np.exp(-(uzak/r)**2)
        if orta>900:itme*=.2+.8*sm(0,55,abs(x))
        V+=itme[:,None]*np.array([0,yon,1])
    # Baldır ve uyluk sıkıştığında düzeltmenin yalnız dizdeki payını artır.
    kat=.136-.085*sm(140,175,abs(x))*sm(-26,12,y)*np.exp(-((z-584)/64)**2)
    V+=(V-P)*(kat*sm(295,442,z)*sm(805,665,z))[:,None]
    # Göbek çevresindeki ufak, yoğun halkalar öne eğilirken kendi içine kıvrılmasın.
    oran=sm(65,16,abs(x))*sm(-96,-142,y)*sm(1010,1105,z)*sm(1250,1175,z)
    V+=.93*oran[:,None]*(P-V)
    # Alt karın düzleminin merkezini pelvisle birlikte yukarı taşı.
    on=sm(104,6,abs(x))*sm(12,-91,y)*np.exp(-((z-971)/132)**2)*(1-w)
    V+=on[:,None]*np.array([0.,20.,22.])
    # Ön merkezde sıkışmış halkaları, komşu yüzeylerden ölçülen alt
    # zarfa doğru al. Yalnızca aşağı sarkan noktalar yükselir.
    orta=sm(94,49,abs(x))*sm(-42,-120,y)*sm(935,1020,z)*sm(1320,1240,z)
    esik=578+.243*(z-1033)+.0025*x*x
    d=esik-V[:,2]
    V[:,2]+=orta*.5*(d+np.sqrt(d*d+40))
    # Koltuk altındaki birbirine yaklaşan halkalar için teğetsel yayılma.
    etki=sm(96,151,abs(x))*sm(255,189,abs(x))*sm(1335,1410,z)*sm(1550,1470,z)*sm(47,-30,y)
    for it in range(13):
        ort=np.stack([np.bincount(a,agir*t[c],minlength=len(z)) for t in V.T],1)
        V+=.61*etki[:,None]*(ort-V)
    ad={g.index:g.name for g in b.vertex_groups if g.name in rig.data.bones and rig.data.bones[g.name].use_deform}
    mat={i:np.array((rig.pose.bones[n].matrix@rig.data.bones[n].matrix_local.inverted()).to_3x3()) for i,n in ad.items()}
    k=b.shape_key_add(name='Squat.Temas',from_mix=False)
    for j in np.where(np.linalg.norm(V-P,axis=1)>.0001)[0]:
        v=b.data.vertices[int(j)]
        wg=[(a.group,a.weight) for a in v.groups if a.group in ad]
        M=sum(mat[i]*t for i,t in wg)/sum(t for _,t in wg)
        k.data[int(j)].co=np.array(v.co)+np.linalg.solve(M,(V[j]-P[j])*.001)
    yan_diz(b)
    d=k.driver_add('value').driver
    d.type='SCRIPTED'
    for s in 'LR':
        v=d.variables.new()
        v.name='d'+s
        v.type='TRANSFORMS'
        t=v.targets[0];t.id=rig;t.bone_target='lowerleg01.'+s
        t.transform_space='LOCAL_SPACE';t.transform_type='ROT_X';t.rotation_mode='SWING_TWIST_X'
    q=rig.pose.bones['lowerleg01.L'].matrix_basis.to_quaternion()
    lim=abs(q.to_swing_twist('X')[1])
    print('Squat alt açı',lim)
    d.expression='min(1,max(0,(min(abs(dL),abs(dR))-.38)/%.7f))'%(lim-.38)
    for p in rig.pose.bones:p.matrix_basis=eski[p.name]
    for m,v in zip(b.modifiers,aktiv):m.show_viewport=v
    bpy.context.view_layer.update()

def yan_diz(b):
    # Dış kondilin arkasında, yarı bükülü dizde düzeltici üst üste binmesin.
    temel,key=[b.data.shape_keys.key_blocks[n] for n in ('Temel','Squat.Temas')]
    P=np.array([v.co[:] for v in temel.data])
    A=np.array([v.co[:] for v in key.data])
    x,y,z=P.T*1000
    f=sm(109,159,abs(x))*sm(-46,13,y)*np.exp(-((z-581)/58)**2)
    key.data.foreach_set('co',np.ascontiguousarray(A-(A-P)*(.16*f[:,None]),'f').ravel())
    b.data.update()
