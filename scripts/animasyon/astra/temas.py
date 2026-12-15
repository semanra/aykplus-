"""Squat sırasında karın / uyluk ve diz arkasındaki teması yumuşat."""
import bpy,numpy as np
from silu_oturt import sm,al
def kur(b,rig):
    eski={p.name:p.matrix_basis.copy() for p in rig.pose.bones}
    aktiv=[m.show_viewport for m in b.modifiers]
    for m in b.modifiers:m.show_viewport=m.type=='ARMATURE'
    import squat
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
    kalca=sm(650,800,z)*sm(1380,1230,z)*sm(40,-100,y)*(1-w)
    diz=sm(300,430,z)*sm(820,670,z)*sm(-80,10,y)
    temas(614+.14*(z-990),[0,-.47,1],kalca,12)
    temas(406+.21*(z-550),[0,.53,1],diz,10)
    a,c=e.T
    a,c=np.r_[a,c],np.r_[c,a]
    agir=1/np.maximum(5,np.linalg.norm(q[a,:3]-q[c,:3],axis=1))
    agir/=np.bincount(a,agir)[a]
    pay=sm(680,844,z)*sm(1370,1180,z)*sm(71,-40,y)*(1-w)
    pay+=sm(315,462,z)*sm(801,656,z)*sm(-87,3,y)
    for it in range(29):
        komsu=np.stack([np.bincount(a,agir*t[c],minlength=len(z)) for t in V.T],1)
        etki=pay if it<16 else pay*(np.exp(-((z-550)/79)**2)+np.exp(-((z-990)/146)**2))
        V+=.71*etki[:,None]*(komsu-V)
    # Alt bölümlemeden sonra da kıvrımın iki tarafında mesafe bırak.
    for orta,r,ofset,yon in [(1000,123,17,-.47),(551,100,19,.53)]:
        uzak=z-orta
        itme=ofset*pay*np.tanh(uzak/30)*np.exp(-(uzak/r)**2)
        if orta>900:itme*=.45+.55*sm(0,50,abs(x))
        V+=itme[:,None]*np.array([0,yon,1])
    ad={g.index:g.name for g in b.vertex_groups if g.name in rig.data.bones and rig.data.bones[g.name].use_deform}
    mat={i:np.array((rig.pose.bones[n].matrix@rig.data.bones[n].matrix_local.inverted()).to_3x3()) for i,n in ad.items()}
    k=b.shape_key_add(name='Squat.Temas',from_mix=False)
    for j in np.where(np.linalg.norm(V-P,axis=1)>.0001)[0]:
        v=b.data.vertices[int(j)]
        wg=[(a.group,a.weight) for a in v.groups if a.group in ad]
        M=sum(mat[i]*t for i,t in wg)/sum(t for _,t in wg)
        k.data[int(j)].co=np.array(v.co)+np.linalg.solve(M,(V[j]-P[j])*.001)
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
    d.expression='min(1,max(0,(min(abs(dL),abs(dR))-.65)/%.7f))'%(lim-.65)
    for p in rig.pose.bones:p.matrix_basis=eski[p.name]
    for m,v in zip(b.modifiers,aktiv):m.show_viewport=v
    bpy.context.view_layer.update()
