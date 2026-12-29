"""Upper body fit. Coordinates are in millimetres internally."""
from fit_alt import P, A, E, W, F, S, masks, body, lengths, normals, ramp, bell, np, nd
from scipy.spatial import cKDTree
from scipy import sparse as sp
from scipy.sparse.linalg import spsolve
from scipy.spatial.transform import Rotation as Rot
import json

rest=np.load(P/'fit.npz')
B=rest['V']*1000
mirror=np.array([-1,1,1])
mi=cKDTree(B).query(B*mirror)[1]
assert np.all(mi[mi]==np.arange(len(B)))
V0=(B+B[mi]*mirror)*.5
idx=np.where((V0[:,0]>=0)&(V0[:,2]>1060))[0]
N=len(idx)
J=np.full(len(B),-1)
J[idx]=np.arange(N)
a,b=J[E[(J[E]>=0).all(1)]].T
p=V0[idx]
x,y,z=p.T
free=(~body[idx])|(np.minimum(B[idx,2],B[mi[idx],2])>1120)
wgt=W[idx].astype(float)
wgt/=wgt.sum(1)[:,None]
# Landmark centres of the actual mesh. The joint locations in the file
# have small offsets from the centre lines, particularly at the fingers.
from scipy.spatial.transform import Rotation as Rot
def unit(x): return x/np.linalg.norm(x)
def frame(z,x):
 z=unit(z); y=unit(np.cross(z,x));return np.array([np.cross(y,z),y,z]).T
def align(a,b):
 n=np.cross(unit(a),unit(b));return Rot.from_rotvec(unit(n)*np.arcsin(np.linalg.norm(n))).as_matrix()
s=np.array([202,4,1483]);e=np.array([374,10,1291]);w=np.array([492,-178,1200])
S1=np.array([172,10,1480]);E1=np.array([280,17,1281]);W1=np.array([403,-69,1062])
U=align(e-s,E1-S1);L=align(U@(w-e),W1-E1)@U
H=frame([37,-65,-181],[66,-36,-9])@frame([44,-155,-87],[-35,-65,49]).T

def matblend(R,T,t):
 return Rot.from_rotvec(t[:,None]*Rot.from_matrix(T@R.T).as_rotvec()).as_matrix()@R
def rotate(M,X): return np.einsum('nij,nj->ni',M,X)
def mix(A,B,t): return A+(B-A)*t[:,None]
def along(X,o,u,r,k):
 n=unit(u)
 return ((X-o)+(X-o)@n[:,None]*n*(k-1))@r.T
def torso(X):
 x,y,z=X.T
 dy=np.interp(z,[1120,1200,1250,1370,1450,1530,1580,1630,1670,1705],[0,7,10,14,13,13,21,24,18,12])
 dy+=(10*bell(z,1340,120)+6*bell(z,1420,50))*ramp(y,5,-145)
 dy-=7*bell(z,1240,100)*ramp(y,-20,65)
 dx=-4*bell(z,1240,80)*x/150
 # Sink the open neck edge inside the occiput.
 top=ramp(z,1640,1710)
 dx-=x*.14*top
 dy-=top*(y+40)*.18
 dz=top*(5+20*ramp(y,-55,25))
 return X+np.array([dx,dy,dz]).T*ramp(z,1120,1160)[:,None]
def skin():
 # The shoulder girdle shares the humeral rotation. Blend the twist
 # continuously through both forearm segments before extending the palm.
 su=wgt[:,50:74].sum(1)+.43*wgt[:,49]
 su=.57*su+.43*ramp(x,155,275)
 sl=wgt[:,52:74].sum(1)
 sh=wgt[:,54:74].sum(1)
 alongU=(p-e)@unit(e-s)
 alongL=(p-e)@unit(w-e)
 bend=.45*sl+.55*ramp(alongU+alongL,-130,140)
 t=.16*sh+.84*ramp(alongL,15,248)
 R=matblend(np.eye(3),U,su)
 R=matblend(U,L,bend)@U.T@R
 R=matblend(L,H,t)@L.T@R
 Q=torso(p)
 arm=S1+along(p,s,e-s,U,np.linalg.norm(E1-S1)/np.linalg.norm(e-s))
 fore=E1+along(p,e,w-e,L,np.linalg.norm(W1-E1)/np.linalg.norm(w-e))
 palm=(p-w)@H.T+W1
 # Slightly open the thumb web.
 thumb=wgt[:,55:58].sum(1)*ramp(-y,210,290)
 palm+=thumb[:,None]*[8,-18,16]
 # Relax the finger curl and lengthen the index and little finger.
 for k,offset in zip([59,63,67,71],[[1,6,-23],[7,9,-10],[9,14,-6],[7,20,-12]]):
  w_finger=wgt[:,k:k+3].sum(1)
  u=ramp(-palm[:,2],-981,-890 if k!=59 else -914)
  palm+=(w_finger*u)[:,None]*offset
 fore=mix(fore,palm,t)
 Q=mix(Q,mix(arm,fore,bend),su)
 return R,Q
R,Q=skin()
def pairs(i,j,f,g):
 return sp.coo_matrix((np.r_[f,g],(np.tile(np.arange(len(i)),2),np.r_[i,j])),shape=(len(i),N)).tocsr()
one=np.ones(len(a))
G=pairs(a,b,-one,one)
le=np.linalg.norm(G@p,axis=1)
D=sp.diags(12/np.clip(le,3,24))
K=G.T@D@G
lap=sp.diags(1/K.diagonal())@K
edge=rotate((R[a]+R[b])*.5,G@p)
baseLap=sp.diags(1/K.diagonal())@G.T@D@edge
# Differential regularisation plus a weak point anchor. Raising the
# relative Laplacian weight spreads contour adjustments across the surface.
stiff=.12+.15*ramp(-y,190,240)
stiff+=.04*ramp(x,185,270)
stiff[~free]=1e4
reg=G.T@D@D@G+18*lap.T@lap+sp.diags(stiff**2)
rhs=G.T@D@D@edge+18*lap.T@baseLap+stiff[:,None]**2*Q
mid=(x==0)
regX=reg+sp.diags(mid.astype(float)*1e8)
def solve(extra):
 Y=[]
 for k,sys in enumerate([regX,reg,reg]):
  mat=sys; vec=rhs[:,k]
  if len(extra[k]):
   i,j,t,f,weight=np.array(extra[k]).T
   C=pairs(i.astype(int),j.astype(int),(1-t)*weight,t*weight)
   mat=mat+C.T@C
   vec=vec+C.T@(f*weight)
  Y.append(spsolve(mat.tocsc(),vec))
 Y=np.array(Y).T
 Y[mid,0]=0
 Y[~free]=p[~free]
 return Y
def target(r):
 vals=[]
 for m in [masks[0],masks[2]]:
  for v in [m[r,603:],m[r,603::-1]]:
   ids=np.flatnonzero(v)
   gap=np.where(np.diff(ids)>1)[0]
   vals.append([ids[-1]+.5,*([ids[gap[0]]+.5,ids[gap[0]+1]-.5] if len(gap) else [np.nan,np.nan])])
 q=np.flatnonzero(masks[1][r])
 return np.r_[np.nanmedian(np.array(vals)[:,0]),np.median(np.array(vals)[:,1:],axis=0),q[0]-625.3,q[-1]-624.3]/S
rows=np.arange(194,699,2)
targ=np.array([target(r) for r in rows])
def cuts(Y,k):
 lo=np.minimum(Y[a,k],Y[b,k]);hi=np.maximum(Y[a,k],Y[b,k])
 def sample(h):
  ok=(lo<=h)&(hi>h)
  i,j=a[ok],b[ok]
  t=(h-Y[i,k])/(Y[j,k]-Y[i,k])
  return i,j,t,mix(Y[i],Y[j],t)
 return sample
# Cross-section estimates of the arm depth from the profile drawing.
armz=[1060,1100,1150,1200,1250,1280,1330,1380,1430,1480,1530]
armfront=[-103,-88,-68,-53,-36,-25,-39,-44,-49,-65,-60]
armback=[-35,-14,17,42,65,68,74,82,93,102,92]
def constraints(Y,step):
 out=[[],[],[]]
 def pin(n,k,val,wt):
  out[k].append([i[n],j[n],t[n],val,wt])
 Z=cuts(Y,2)
 for r,(outer,inner,armin,front,back) in zip(rows,targ):
  h=(1554-r)/S
  i,j,t,pts=Z(h)
  if not len(i):continue
  xx,yy,_=pts.T
  srcx=x[i]+(x[j]-x[i])*t
  # Split along the original axillary fold instead of the posed x axis.
  arm=srcx>np.interp(h,[1050,1250,1310,1350,1372,1395,1450],[320,260,222,196,181,179,170])
  if h<1515 or h>1628:
   pin(xx.argmax(),0,outer,1.3 if h<1515 else .9)
  if np.isfinite(inner) and arm.any() and not arm.all():
   pin(np.where(arm,-1,xx).argmax(),0,inner,1.35)
   pin(np.where(arm,xx,1000).argmin(),0,armin,1.35)
  if h>=1120:
   vis=~arm if h<1400 else xx<154
   if vis.any():
    if h<1624:pin(np.where(vis,yy,1000).argmin(),1,front,1.25)
    if h<1696:pin(np.where(vis,yy,-1000).argmax(),1,back,1.25)
  if arm.any() and h<1510:
   for sign,arr in [(1,armfront),(-1,armback)]:
    pin(np.where(arm,sign*yy,1000).argmin(),1,np.interp(h,armz,arr),.61)
 X=cuts(Y,0)
 for k,tx,tz in [(5013,168,1366),(4977,169,1376),(4978,164,1348),(5009,169,1379),(4987,178,1379),(4996,180,1363),(4781,164,1377),(4998,172,1383)]:
  out[0].append([J[k],J[k],0,tx,1.3])
  out[2].append([J[k],J[k],0,tz,1.5])
 for u in range(61,248,2):
  i,j,t,pts=X(u)
  if not len(i):continue
  dx=round(S*u)
  height=(1554.5-np.mean([np.flatnonzero(m[:,603+sg*dx])[0] for m in [masks[0],masks[2]] for sg in [1,-1]]))/S
  if height<1635: pin(pts[:,2].argmax(),2,height,1.65)
 return out
def full(Y):
 V=B.copy()
 V[idx[free]]=Y[free]
 V[mi[idx[free]]]=Y[free]*mirror
 return V
def stats(Y,verbose=False):
 V=full(Y)
 ratio=lengths(V)/lengths(A)
 n=normals(V)
 def corners(v):
  q=v[F];return np.cross(np.roll(q,-1,1)-q,np.roll(q,1,1)-q)
 q=corners(V)
 flip=np.sum(q*n[:,None],2)<=0
 # A global normal test is invalid when a limb rotates. Transport
 # the original corner normals with the local skin rotation first.
 rotations=np.tile(np.eye(3),(len(B),1,1))
 rotations[idx]=R
 rotations[mi[idx]]=R*mirror[:,None]*mirror[None,:]
 rotated=np.einsum('ijkl,ijl->ijk',rotations[F],corners(A))
 reversed_corners=np.sum((rotated*q).sum(2)<=0)
 print('ratio',ratio.min(),ratio.max(),sum((ratio<.5)|(ratio>1.6)),'concave',flip.sum(),'reversed corners',reversed_corners)
 if verbose:
  for k in np.where((ratio<.5)|(ratio>1.6))[0][:20]:print('edge',E[k],round(ratio[k],2),B[E[k]].mean(0).round(),V[E[k]].mean(0).round(), lengths(A)[k].round(2))
  for k in np.where(flip.any(1))[0][:10]:print('face',k,B[F[k]].mean(0).round(),V[F[k]].mean(0).round())
  for h in range(1060,1705,15):
   i,j,t,pts=cuts(Y,2)(h)
   xx,yy,_=pts.T
   m=xx[xx.argsort()]; gaps=np.where(np.diff(m)>23)[0]
   print(h,np.round([xx.max(),yy.min(),yy.max()]),np.round(target(round(1554-S*h))),np.round(m[gaps]),np.round(m[gaps+1]))
def fit():
 Y=solve([[],[],[]])
 stats(Y)
 for step in range(10):
  Y=mix(Y,solve(constraints(Y,step)),np.full(N,.6))
 # Preserve the shallow posterior axillary crease in this cage.
 Y[J[7127],0]+=4.7
 # The last neck ring continues under the skull, with a higher nape.
 inset=ramp(z,1664,1705)
 Y[:,0]*=1-.106*inset
 Y[:,1]-=inset*(Y[:,1]+27)*.105
 Y[:,2]+=inset*(3+8*ramp(y,-60,15))
 # Preserve the thenar pad and round out the flattened thumb cross-section.
 centre=np.array([458,-163,992])
 axis=unit(np.array([.62,-.06,.78]))
 thumb=wgt[:,55:58].sum(1)*ramp(-Y[:,1],105,147)
 Y+=thumb[:,None]*(.47*((Y-centre)@axis)[:,None]*axis+[0,0,3])
 # Broad pectoral and clavicular relief, tapering off at the side profile.
 u,v,h=Y.T
 front=ramp(-v,35,102)
 Y[:,1]-=front*(4.6*bell(u,108,43)*bell(h,1409,50)
                 +4.0*bell(u,90,78)*bell(h,1543+.115*u,16)
                 -2.4*bell(u,82,55)*bell(h,1364,16))
 # Project the few compressed axillary edges into the allowed interval
 # with a margin for the small differences between left and right.
 for _ in range(24):
  vec=Y[b]-Y[a]
  ratio=np.linalg.norm(vec,axis=1)/le
  bad=ratio<.535
  shift=vec[bad]*(.46*(.535/ratio[bad]-1))[:,None]
  np.add.at(Y,a[bad],-shift)
  np.add.at(Y,b[bad],shift)
 stats(Y)
 return Y
def joints(Y):
 # Advect joints with the same segment transforms, then transfer the
 # residual surface displacement using a local Gaussian kernel.
 names=np.load(P/'gv4.npz')['bones'].tolist()
 parents=json.loads((P/'ebe.json').read_text())
 endpoints=np.stack([rest['head'],rest['tail']],1)*1000
 out=endpoints.copy()
 def mapped(X,k):
  if k==49:
   return np.array([torso(X)[0],mapped(X[1:],50)[0]])
  if k in (50,51):
   def fn(Pt):return S1+along(Pt,s,e-s,U,np.linalg.norm(E1-S1)/np.linalg.norm(e-s))
   mask=(x>155)&(z>1240);radius=74
  elif k in (52,53):
   def fn(Pt):return E1+along(Pt,e,w-e,L,np.linalg.norm(W1-E1)/np.linalg.norm(w-e))
   mask=(x>325)&(y>-205);radius=52
  elif 54<=k<74:
   def fn(Pt):return (Pt-w)@H.T+W1
   mask=(x>420)&(y<-150);radius=27
  else:
   fn=torso;mask=(x<165)&(z>1100);radius=65
  pos=fn(X)
  delta=Y[mask]-fn(p[mask])
  for j,q in enumerate(X):
   weights=np.exp(-np.sum((p[mask]-q)**2,1)/radius**2)
   pos[j]+=np.average(delta,axis=0,weights=weights)
  return pos
 for i,name in enumerate(names):
  if i<41 or name.endswith('.R'):continue
  if i<=102:
   out[i]=mapped(endpoints[i],i)
   if i<48:
    out[i]=mix(endpoints[i],out[i],ramp(endpoints[i,:,2],1120,1160))
  else:
   out[i,:,1]+=12
  if not name.endswith('.L'):out[i,:,0]=0
  if name.endswith('.L'):out[names.index(name[:-1]+'R')]=out[i]*mirror
 # In the source, several finger tails lie outside the corresponding
 # digit. Locate joints from the two adjacent skin-weight distributions.
 for k in [55,59,63,67,71]:
  ctr=np.array([np.average(Y,axis=0,weights=ww**3) for ww in wgt[:,k:k+3].T])
  direction=unit(ctr[2]-ctr[1])
  tip=Y[wgt[:,k+2]>.6]
  tip=ctr[2]+direction*(np.max((tip-ctr[2])@direction)-3)
  mcp=ctr[0]-.48*(ctr[1]-ctr[0])
  if k>55:out[k-1,1]=mcp
  q=np.vstack([mcp,(ctr[1:]+ctr[:-1])*.5,tip])
  out[k:k+3,0]=q[:-1];out[k:k+3,1]=q[1:]
 out[80:100]=out[54:74]*mirror
 for i,name in enumerate(names):
  if i<41:continue
  j=names.index(parents[name])
  if np.linalg.norm(endpoints[j,1]-endpoints[i,0])<.01:out[i,0]=out[j,1]
 return out[:,0]/1000,out[:,1]/1000
if __name__=='__main__':
 Y=fit()
 V=full(Y)/1000
 locked=body&(B[:,2]<=1120)
 V[locked]=rest['V'][locked]
 head,tail=joints(Y)
 np.savez(P/'fit2.npz',V=V,head=head,tail=tail)
