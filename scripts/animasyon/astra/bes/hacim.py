"""Duruşta çift yönlü eşleme ve iskelet dönüşümünü ters çözerek tabana işleme."""
import bpy,sys,numpy as np
from mathutils.bvhtree import BVHTree
from pathlib import Path
D=Path.cwd()
T=D/'build/bes'
sys.path.insert(0,str(D/'scripts/animasyon'))
import silu_oturt as so
from silu_oturt import sm,ga,ip,Z,al,sinir
b=bpy.data.objects['AYK_Govde']
rig=b.parent
su,dp,arm=b.modifiers
dp.show_viewport=False
su.show_viewport=False
P,E=al(b)
ad={g.index:g.name for g in b.vertex_groups if g.name in rig.data.bones and rig.data.bones[g.name].use_deform}
mat={i:np.array((rig.pose.bones[n].matrix@rig.data.bones[n].matrix_local.inverted()).to_3x3()) for i,n in ad.items()}
def ters(v):
    wg=[(a.group,a.weight) for a in v.groups if a.group in ad]
    return np.linalg.inv(sum(mat[i]*t for i,t in wg)/sum(t for _,t in wg)) if wg else np.eye(3)
M=np.array([ters(v) for v in b.data.vertices])
a,c=E.T
a,c=np.r_[a,c],np.r_[c,a]
w=1/np.maximum(6,np.linalg.norm(P[a,:3]-P[c,:3],axis=1))
w/=np.bincount(a,w)[a]
def yum(v,n):
    for _ in range(n):
        v=.39*v+.61*np.stack([np.bincount(a,w*t[c],minlength=len(P)) for t in v.T],1)
    return v
v=np.load(T/'GLB.npz')
Q,F=v['Q'],v['F']
Q*=1858/np.ptp(Q[:,2])
Q[:,2]-=4+Q[:,2].min()
Q[:,0]-=(Q[:,0].max()+Q[:,0].min())/2
Q[:,1]-=61
np.save(T/'heykel.npy',Q)
# Üst kol ve önkol merkezlerini omuz, dirsek ve bileğe göre yeniden örnekle.
x,y,z=Q.T
X=abs(x)
kol=sm(157,197,X-.49*np.maximum(0,1350-z))*sm(735,845,z)
uz=ip(z,(810,822),(1040,1010),(1210,1250),(1360,1370),(1480,1483),(1560,1574))
xc=ip(z,(810,460),(1010,427),(1080,390),(1160,332),(1220,296),(1300,254),(1380,223),(1500,201))
dut=ip(uz,(820,288),(1010,295),(1120,275),(1200,255),(1250,248),(1320,227),(1390,213),(1500,202))
x+=np.sign(x)*kol*(dut-xc)*sm(1490,1340,z)
y+=kol*ip(z,(820,-25),(1010,4),(1150,-1),(1230,4),(1350,-6),(1500,-2))
z+=kol*(uz-z)+(1-kol)*sm(1410,1530,z)*16
# Duruşta bel kavisi ve tibia ekseni. Çizimin derinliğini sınır koşulu olarak tut.
y+=(1-kol)*ip(z,(100,-3),(380,-8),(590,-9),(810,-7),(1000,4),(1150,10),(1330,6),(1530,4))
# Sırt yarığını önceden kapat. Her iki tarafta sağlam dokudan kesit örnekle.
for i in np.where((abs(x)<60)&(y>-15)&(z>1050)&(z<1610))[0]:
    use=(abs(z-z[i])<28)&(abs(x)>44)&(abs(x)<82)&(y>0)
    if use.sum()>1:
        h=np.mean(y[use])
        y[i]+=(h+4-6*ga(x[i]/13)-y[i])*sm(60,26,abs(x[i]))*sm(1050,1120,z[i])
tree=BVHTree.FromPolygons(Q,F,all_triangles=True)
x,y,z,r=P.T
X=abs(x)
def proj(R):
    return np.array([tree.find_nearest(pt)[0][:] for pt in R])-R
s=np.array([-1.,1,1])
offset=.5*(proj(P[:,:3])+s*proj(P[:,:3]*s))
mask=sm(105,230,z)*sm(1615,1535,z)*(1-r*sm(1115,1010,z))
mask*=1-.90*sm(80,15,X)*sm(1060,950,z)*sm(830,915,z)
mask*=1-.87*sm(27,85,y)*sm(60,28,X)*sm(1060,1120,z)
mask*=1-.86*ga((z-1400)/52)*ga((X-163)/31)
mask*=1-sm(405,522,z)*sm(738,616,z)*sm(-80,-6,y)
delta=yum(np.clip(offset,-19,19),4)*[.55,.85,.43]
# Hacmi kolun ve gövdenin yan duvarlarına yay. Omuzun üç başı, göğüs, lat ve paraspinaller.
deltoid=ga((X-216)/46)*ga((z-1471)/80)
delta[:,1]+=deltoid*(14*sm(12,62,y)-17*sm(4,-51,y))
delta[:,0]+=np.sign(x)*deltoid*8
delta[:,1]-=11*ga((X-82)/64)*ga((z-1434)/72)*sm(-50,-135,y)
delta[:,1]+=sm(10,67,y)*sm(1075,1180,z)*sm(1590,1490,z)*(6*ga((X-37)/27)-3*ga(X/12)+7*ga((X-107)/51))
delta[:,0]+=np.sign(x)*6*ga((X-144)/38)*ga((z-1350)/105)*(1-r)
delta[:,1]+=sm(2,67,y)*ga((z-972)/90)*ga((X-95)/70)*11
delta[:,1]+=r*sm(1040,1150,z)*sm(1460,1380,z)*np.tanh((y-10)/36)*6
delta*=mask[:,None]
base=np.array([v.co[:] for v in b.data.vertices])
keys=[(k,np.array([v.co[:] for v in k.data])) for k in b.data.shape_keys.key_blocks]
def yaz():
    d=(M@delta[:,:,None])[:,:,0]*.001
    for k,B in keys:k.data.foreach_set('co',np.ascontiguousarray(B+d,'f').ravel())
    b.data.vertices.foreach_set('co',np.ascontiguousarray(base+d,'f').ravel())
    b.data.update()
    bpy.context.view_layer.update()
su.show_viewport=True
orig=sinir(*al(b))
np.save(T/'ilk.npy',orig)
# Eni ve derinliği korurken dairesel kesitlerin ara yönlerine hacim ver.
def oku(t):return np.interp(z,Z,t)
def uv(t,i,j):return np.clip((t-oku(orig[i]))/np.maximum(25,oku(orig[j]-orig[i])),0,1)
u=uv(X,2,1)
t=uv(y,4,5)
leg=sm(128,293,z)*sm(956,836,z)*(1-r)
delta[:,0]+=np.sign(x)*leg*(u-.5)*(10+8*ga((z-660)/100))
delta[:,1]+=leg*(t-.5)*12
for i in range(3):
    yaz()
    m=sinir(*al(b))
    def fix(k,lo,hi,boost=0):
        ok=(Z>=lo)&(Z<=hi)
        err=orig[k]-m[k]+boost
        return oku(so.yum(np.interp(Z,Z[ok],err[ok]),7))
    lower=sm(930,855,z)
    e=sm(945,780,Z)*sm(160,300,Z)
    uu=uv(X,3,0)
    dx=(1-r)*(u*fix(1,140,1390,2.1*e)+(1-u)*fix(2,155,882,-1.5*e)*lower)
    dx+=r*(uu*fix(0,1060,1527,2.6)+(1-uu)*fix(3,1060,1360,-1.7))
    dy=(1-r)*((1-t)*fix(4,135,1550,-1.2)+t*fix(5,135,1550,1.2))
    corr=np.stack((dx*np.sign(x)*sm(4,38,X),dy,np.zeros_like(z)),1)
    delta+=.78*yum(corr*mask[:,None],2)*sm(1560,1500,z)[:,None]
yaz()
print('Hacim mm',np.percentile(np.linalg.norm(delta[mask>.8],axis=1),[25,50,90,100]))
# Mevcut temas düzeltmesinde kıvrımın yanlarındaki hacmi geri getir.
# Kemik, ağırlık, düzeltmenin sürücüsü ve temas düzlemi korunur.
k=b.data.shape_keys.key_blocks['Squat.Temas']
d=np.zeros_like(delta)
g=sm(130,345,z)*sm(979,815,z)*(1-r)
d[:,0]=np.sign(x)*g*(u-.5)*(16+10*ga((z-579)/115))
d[:,1]=g*(t-.5)*(15+9*ga((z-705)/185))*(1-sm(-65,0,y)*ga((z-548)/164))
d[:,1]-=g*sm(-30,-90,y)*ga((z-570)/68)*8
d=yum(d,2)*(1-sm(405,522,z)*sm(738,616,z)*sm(-80,-6,y))[:,None]
k.data.foreach_set('co',np.ascontiguousarray(np.array([v.co[:] for v in k.data])+((M@d[:,:,None])[:,:,0])*.001,'f').ravel())
b.data.update()
P,E=al(b)
me=b.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
me.calc_loop_triangles()
n=np.array([v.normal[:] for v in me.vertices],np.float32)
tv=np.array([t.vertices[:] for t in me.loop_triangles],np.int32)
uv=np.array([l.uv[:] for l in me.uv_layers['Lif'].data],np.float32)
tuv=uv[np.array([t.loops[:] for t in me.loop_triangles])]
np.savez(T/'poz.npz',co=np.column_stack((P,n)).astype('f'),tv=tv,tuv=tuv)
np.save(T/'kesit.npy',sinir(P,E))
dp.show_viewport=True
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(T/'taban.blend'))
