"""All-quad head with inset ear bowls. Design coordinates are image pixels."""
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
P=Path(__file__).parent
S=1490/1.86
# row, half breadth (without pinna), anterior and posterior profile,
# position of widest point, outer cheek break x and depth behind face.
keys=np.array([
 [64.2,5,597,609,603,3,2],
 [65,11,590,616,603,6,4],
 [67,19,580,627,603,11,6],
 [72,31.5,566,639,602,19,9],
 [82,44.5,550,653,601,27,12],
 [92,50.7,541,659,600,33,13],
 [100,54.5,536,664,598,37,15],
 [110,58,529,670,596,41,16],
 [124,59.5,525,675,594,44,16],
 [135,60,522,677,594,46,16],
 [148,59,519.5,676,594,45,21],
 [159,58,517.5,674,594,46,25],
 [166,57,516.5,672,594,45,28],
 [176,55.8,515,667,594,40,32],
 [183,55,515,663,594,37,33],
 [190,54,516,657,594,34.5,33],
 [200,52.5,519,643,593,32,29],
 [209,50,521,611,591,29,24],
 [215,46,522.5,594,582,27,21],
 [222,39,524.5,586,573,25,17],
 [231,30,526.5,576,563,22,13],
 [237,25,528,569,556,19,10],
 [242,21,529.5,564,550,16,8],
 [245,16,532,561,547,12,6],
 [247,10,536,557,546,7,4],
 [247.7,5,541,552,546,3,2]])
def ramp(t):return (s:=np.clip(t,0,1))*s*(3-2*s)
def bell(x,c,w):return np.exp(-((x-c)/w)**2)
def skull():
 rows=np.r_[64.2,65,66,68,70,73,76,79,82,85,88,91,94,97,100,103,106,109,112,115,118,121,124,127,130,133,136,139,142,145,148,151,154,157,160,163,166,169,172,175,178,181,184,187,190,193,196,199,202,205,208,211,214,217,220,223,226,229,232,235,238,240,242,244,245.5,247,247.7]
 shape=PchipInterpolator(keys[:,0],keys[:,1:])(rows)
 rings=[]
 for row,(w,f,b,c,ch,d) in zip(rows,shape):
  # A continuous transition from the round neurocranium to three cheek
  # and mandibular planes. Keep a shallow nasal ridge on the centreline.
  a=np.linspace(0,np.pi/2,21)
  X=w*np.sin(a);Y=c-(c-f)*np.cos(a)
  plane=ramp((row-112)/48)*ramp((248-row)/10)
  nose=5.4*bell(row,167,21)
  ctrl=np.array([[0,0],[.075*ch,nose*.22],[.23*ch,nose+.08*d],[.68*ch,nose*.89+.49*d],[.95*ch,.91*d],[ch,d],[ch+.15*(w-ch),d+.19*(c-f-d)],[w-.16*(w-ch),d+.74*(c-f-d)],[w,c-f]])
  u=[0,1,3,9,12,13,14,18,20]
  X=X*(1-plane)+plane*np.interp(np.arange(21),u,ctrl[:,0])
  Y=Y*(1-plane)+plane*(f+np.interp(np.arange(21),u,ctrl[:,1]))
  Y-=4.2*bell(row,207,32)*bell(np.arange(21),12,2.8)
  X-=4.8*bell(row,125,25)*bell(np.arange(21),15.5,2.1)
  # Occipital curve carries into the underside just behind the jaw.
  a=a[1:]
  X=np.r_[X,w*np.cos(a)]
  Y=np.r_[Y,c+(b-c)*np.sin(a)]
  X[-1]=0
  rings.append(np.c_[np.r_[X,-X[-2:0:-1]],np.r_[Y,Y[-2:0:-1]],np.full(80,row)])
 rings=np.array(rings)
 for axis,sigma,mode in [(0,1.03,'nearest'),(1,.82,'wrap')]:
  rings=gaussian_filter1d(rings,sigma,axis=axis,mode=mode)
 return rings,rows
def build():
 rings,rows=skull()
 V=list(rings.reshape(-1,3))
 grid=np.arange(len(V)).reshape(-1,80)
 F=[]
 def point(v):
  V.append(v);return len(V)-1
 def quad(ids,rev=False):F.append(ids[::-1] if rev else ids)
 def loop(ids):
  return np.r_[ids[0,:-1],ids[:-1,-1],ids[-1,:0:-1],ids[:0:-1,0]]
 def fill(ids,rev=False):
  for u,t in zip(ids[:-1],ids[1:]):
   for a,b,c,d in zip(u,u[1:],t[1:],t):quad([a,b,c,d],rev)
 def patch(bound,n,m,rev=False):
  ids=np.zeros((n+1,m+1),int)
  ids[0,:-1],ids[:-1,-1],ids[-1,:0:-1],ids[:0:-1,0]=np.split(bound,[m,m+n,2*m+n])
  # Harmonic fill with the surrounding loop as Dirichlet boundary.
  vals=np.array(V)[ids]
  for _ in range(450):
   vals[1:-1,1:-1]=(vals[:-2,1:-1]+vals[2:,1:-1]+vals[1:-1,:-2]+vals[1:-1,2:])*.25
  for i in range(1,n):
   for j in range(1,m):ids[i,j]=point(vals[i,j])
  fill(ids,rev)
 # Keep a regular grid everywhere except the two small ear patches.
 r0,r1=rows.tolist().index(139),rows.tolist().index(193)
 j0,j1=17,27
 for i in range(len(rows)-1):
  for j in range(80):
   if r0<=i<r1 and (j0<=j<j1 or 80-j1<=j<80-j0):continue
   a,b=grid[i:i+2,j];d,c=grid[i:i+2,(j+1)%80]
   quad([a,b,c,d])
 patch(grid[0],20,20)
 patch(grid[-1],20,20,True)
 for sign in [1,-1]:
  sub=grid[r0:r1+1,sign*np.arange(j0,j1+1)]
  old=loop(sub)
  edge=np.array(V)[old]
  # Rounded helix, recessed concha and raised inner fold.
  n,m=r1-r0,j1-j0
  angle=np.r_[np.linspace(-2.15,-.99,m,endpoint=False),np.linspace(-.99,.99,n,endpoint=False),np.linspace(.99,2.15,m,endpoint=False),np.linspace(2.15,2*np.pi-2.15,n,endpoint=False)]
  u,v=np.cos(angle),np.sin(angle)
  for rad,depth,blend in [(1.09,55,.42),(1,58,1),(.966,63,1),(.89,66,1),(.80,67.3,1),(.72,66,1),(.66,61,1),(.57,60,1),(.48,64,1),(.39,64,1),(.32,60,1),(.215,58,1)]:
   Y=604+rad*(13.5*u*(1-.17*v)-4.5*v)
   Z=165+23*rad*v
   X=sign*(depth-3.6*v+4*u-2.8*v*v+2*bell(u,-.85,.31)*bell(v,.32,.28))
   ring=np.c_[X,Y,Z]*blend+edge*(1-blend)
   # Drape the root on the actual cranial surface. Only the outer
   # helix and the bowl are independent of the local skull curvature.
   if rad>=.966:
    for k,(_,py,pz) in enumerate(ring):
     section=[np.interp(py,h[:41,1],h[:41,0]) for h in rings]
     base=np.interp(pz,rings[:,0,2],section)
     if rad>1:ring[k,0]=sign*base
     elif rad==1:ring[k,0]=sign*(base+.55)
     else:ring[k,0]=sign*(.55*(base+.8)+.45*abs(X[k]))
   new=np.array([point(q) for q in ring])
   for a,b,c,d in zip(old,np.roll(old,-1),np.roll(new,-1),new):quad([a,b,c,d],sign==1)
   old=new
  patch(old,n,m,sign==1)
 inds,F=np.unique(np.array(F),return_inverse=True)
 F=F.reshape(-1,4)
 V=(np.array(V)[inds]-[0,624.8,1554])*[1,1,-1]/S
 return V,F
if __name__=='__main__':
 V,F=build()
 e=np.c_[F.ravel(),np.roll(F,-1,1).ravel()]
 assert len(np.unique(e,axis=0))==len(e)
 assert np.all(np.unique(np.sort(e,axis=1),axis=0,return_counts=True)[1]==2)
 assert len(V)-len(F)==2
 q=V[F]; n=np.cross(q[:,2]-q[:,0],q[:,3]-q[:,1])
 print('quads',len(F),'volume',np.sum(n*q.mean(1))/6)
 corner=np.cross(np.roll(q,-1,1)-q,np.roll(q,1,1)-q)
 print('concave',np.sum((corner*n[:,None]).sum(2)<=0))
 np.savez(P/'bas.npz',V=V,F=F)
