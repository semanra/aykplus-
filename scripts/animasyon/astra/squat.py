"""AYK+ • 84 kare. Ayak düzlemi sabit, diz yolu ayak yönünde."""
import bpy,os,sys,csv
from pathlib import Path
import numpy as np
from math import radians as rad,degrees as deg,sin,cos,sqrt,atan2
from mathutils import Matrix,Vector,Quaternion
KL=Path(__file__).resolve().parent
sys.path.insert(0,str(KL))
import ortak
from ortak import eklem
rig=bpy.data.objects['AYK_Iskelet']
body=bpy.data.objects['AYK_Govde']
sc=bpy.context.scene
KARE=84
def bas(ad):return rig.data.bones[ad].head_local.copy()
def fark(a,b,s='L'):return bas(a+'.'+s)-bas(b+'.'+s)
H=(bas('upperleg01.L')+bas('upperleg01.R'))*.5
A=fark('lowerleg01','upperleg01').length
B=fark('foot','lowerleg01').length
yan=bas('upperleg01.L').x
aci=rad(18)
def ease(t):
    t=min(1,max(0,t))
    return t*t*(3-2*t)
def faz(f,gec=0):
    return ease((f-4-gec)/38)-ease((f-48-gec)/29)
def egri(t):return faz(t*KARE)
def hedef(n,q):
    p=rig.pose.bones[n]
    rest=rig.data.bones[n].matrix_local.to_quaternion()
    par=p.parent
    if par:
        # Üst kemiğin dünya dönüşünü ayıkla, bükümde eksen sürüklenmesini önle.
        parent=par.matrix.to_quaternion() @ par.bone.matrix_local.to_quaternion().inverted()
        q=parent.inverted()@q
    p.rotation_mode='QUATERNION'
    p.rotation_quaternion=rest.inverted()@q@rest
def temel():
    for p in rig.pose.bones:p.matrix_basis=Matrix.Identity(4)
    bpy.context.view_layer.update()
def poz(p,f=None):
    d=faz(f,2) if f is not None else p
    t=faz(f,-1.5) if f is not None else p
    k=faz(f,3) if f is not None else p
    # Kaval ilk bölümde biraz daha erken diklikten ayrılır.
    shin=rad(1+30*(d+.34*d*(1-d)))
    femur=rad(2+83.5*p)
    ank=Vector((.205,-.012,bas('foot.L').z-.000738))
    knee=ank+Vector((sin(aci)*sin(shin),-cos(aci)*sin(shin),cos(shin)))*B
    r=sqrt(A*A-(knee.x-yan)**2)
    hip=Vector((0,knee.y+r*sin(femur),knee.z+r*cos(femur)))
    lean=rad(38*t+6*t*(1-t))
    M=Matrix.Translation(hip)@Matrix.Rotation(lean,4,'X')@Matrix.Translation(-H)
    root=rig.pose.bones['root']
    root.rotation_mode='QUATERNION'
    root.matrix=M@root.bone.matrix_local
    neck=rig.pose.bones['neck01']
    neck.rotation_mode='QUATERNION'
    rest=neck.bone.matrix_local.to_quaternion()
    neck.rotation_quaternion=rest.inverted()@Quaternion((1,0,0),rad(-8*t))@rest
    bpy.context.view_layer.update()
    for s,sg in [('L',1),('R',-1)]:
        v=knee-hip;v.x=sg*(knee.x-yan)
        # Femuru dışa çevir, patella ayakla aynı dikey düzleme baksın.
        rz=Quaternion((0,0,1),sg*aci)
        hedef('upperleg01.'+s,(rz@fark('lowerleg01','upperleg01',s)).rotation_difference(v)@rz)
        # Hafif açık humerus, eller göğüs önünde yakınlaşır.
        alpha=rad(4+72*k)
        arm=Vector((sg*(.21-.155*k),-sin(alpha),-cos(alpha)))
        # Omuz dönüşünü gövdenin yerel uzayında kur.
        q=Quaternion((1,0,0),lean)
        v=fark('lowerarm01','upperarm01',s)
        down=Vector((sg*.16,.04,-1))
        qa=down.rotation_difference(q.inverted()@arm)@v.rotation_difference(down)
        hedef('upperarm01.'+s,q@qa)
    bpy.context.view_layer.update()
    for s,sg in [('L',1),('R',-1)]:
        w=ank-knee;w.x*=sg
        rz=Quaternion((0,0,1),sg*aci)
        hedef('lowerleg01.'+s,(rz@fark('foot','lowerleg01',s)).rotation_difference(w)@rz)
        beta=rad(18+78*k)
        v=Vector((-sg*(.04+.31*k),-sin(beta),-cos(beta)))
        par=rig.pose.bones['upperarm02.'+s]
        q=par.matrix.to_quaternion()@par.bone.matrix_local.to_quaternion().inverted()
        hedef('lowerarm01.'+s,(q@fark('wrist','lowerarm01',s)).rotation_difference(v)@q)
    bpy.context.view_layer.update()
    ic={}
    for s,sg in [('L',1),('R',-1)]:
        axis=(fark('toe2-1','foot',s)+fark('toe3-1','foot',s))*.5
        hedef('foot.'+s,Quaternion((0,0,1),sg*aci-atan2(axis.x,-axis.y)))
        # Avuçlar öne uzanırken yere döner. Parmaklar orta parmağa yakın, uçlar gevşek.
        D=Vector((-sg*(.05+.24*k),-sin(beta),-cos(beta))).normalized()
        U=Vector((0,-cos(beta),sin(beta)))
        across=fark('finger2-1','finger5-1',s)
        hand=fark('finger3-1','wrist',s).normalized()
        q=hand.rotation_difference(D)
        a=q@across;a=(a-D*a.dot(D)).normalized()
        twist=atan2(D.dot(a.cross(U)),a.dot(U))
        qw=Quaternion(D,twist+sg*(-.16+1.29*k))@q
        hedef('wrist.'+s,qw)
        ic[s]=(Quaternion(D,twist-sg*.22)@q).inverted()@Vector((-sg,0,0))
    bpy.context.view_layer.update()
    for s,sg in [('L',1),('R',-1)]:
        par=rig.pose.bones['wrist.'+s]
        q=par.matrix.to_quaternion()@par.bone.matrix_local.to_quaternion().inverted()
        for i in range(2,6):
            n='finger%d-1'%i
            u=fark('finger%d-2'%i,n,s)
            v=fark('finger3-1','wrist',s).normalized()
            vec=v+ic[s]*(.14+.032*(i-2))+(u.normalized()-v)*.21
            hedef(n+'.'+s,q@u.rotation_difference(vec))
            for j in [2,3]:
                pb=rig.pose.bones['finger%d-%d.%s'%(i,j,s)]
                pb.rotation_mode='QUATERNION'
                pb.rotation_quaternion=Quaternion((1,0,0),rad((6+i*.6) if j==2 else 3))
        for j in [1,2,3]:
            pb=rig.pose.bones['finger1-%d.'%j+s]
            pb.rotation_mode='QUATERNION'
            pb.rotation_quaternion=Quaternion((1,0,0),rad(7 if j==1 else 5))
    bpy.context.view_layer.update()
    return hip,knee

def animasyon():
    sc.render.fps=24;sc.render.fps_base=1
    sc.frame_start=0;sc.frame_end=83
    for m in body.modifiers:m.show_viewport=False
    rig.animation_data_clear()
    temel()
    keys=[p for p in rig.pose.bones if p.name.startswith(('root','neck01','upperarm01','lowerarm01','wrist','finger','upperleg01','lowerleg01','foot'))]
    # Dinlenmede kalması gereken tüm diğer kanalları önce temizle.
    for f in range(KARE):
        poz(faz(f),f)
        for p in keys:
            p.keyframe_insert('rotation_quaternion',frame=f)
            if p.name=='root':p.keyframe_insert('location',frame=f)
    for m in body.modifiers:m.show_viewport=True
    bpy.context.view_layer.update()
    olc()
def olc():
    out=KL.parents[1]/'sonuc'/'hareket_olcum.csv'
    def points():
        me=body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        P=np.empty(3*len(me.vertices),'f')
        me.vertices.foreach_get('co',P)
        return P.reshape(-1,3)*1000
    with out.open('w',encoding='utf-8-sig',newline='') as fh:
        w=csv.writer(fh,delimiter=';')
        w.writerow('kare zaman_sn diz_arasi_mm sol_iz_sapma_mm sag_iz_sapma_mm sol_ayak_deg sag_ayak_deg sol_taban_kayma_mm sag_taban_kayma_mm topuk_kayma_mm min_z_mm govde_deg diz_buk_deg kalca_z_mm kemik_hata_mm'.split())
        for f in range(84):
            sc.frame_set(f)
            P=points()
            if not f:
                P0=P
                sole=[(P0[:,2]<18)&(P0[:,0]*sg>0) for sg in (1,-1)]
                heel=(P0[:,2]<18)&(P0[:,1]>-20)
            dist=np.linalg.norm(P-P0,axis=1)
            knees=[];err=[];angles=[];dev=[]
            for s,sg in [('L',1),('R',-1)]:
                h,k,a,toe,toe3,sh=[eklem(rig,n+'.'+s) for n in ('upperleg01','lowerleg01','foot','toe2-1','toe3-1','upperarm01')]
                D=(toe+toe3)*.5-a;D.z=0;D.normalize()
                knees.append(k)
                angles.append(deg(atan2(sg*D.x,-D.y)))
                err.append(1000*sg*(D.x*(k.y-a.y)-D.y*(k.x-a.x)))
                dev.extend([abs((k-h).length-A),abs((k-a).length-B)])
            vals=[f/24,1000*(knees[0]-knees[1]).length,*err,*angles,*[dist[m].max() for m in sole],dist[heel].max(),P[:,2].min(),deg(atan2(h.y-sh.y,sh.z-h.z)),180-deg((h-k).angle(a-k)),h.z*1000,max(dev)*1000]
            w.writerow([f]+['%.5f'%x for x in vals])
    sc.frame_set(0)
if __name__=='__main__':
    animasyon()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(KL.parents[1]/'build/animasyon/squat/squat.blend'))