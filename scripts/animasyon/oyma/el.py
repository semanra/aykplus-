"""Fit the two supporting hands. Internal coordinates in mm, output in metres."""
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator as Curve
from scipy import sparse
from scipy.optimize import minimize
from scipy.spatial.transform import Rotation
from tendon import digits, axes, smooth, unit, frame, gauss

base=Path(__file__).resolve().parent
G=np.load(base/'govde3.npz',allow_pickle=True)
G2=np.load(base/'govde2.npz',allow_pickle=True)
P=np.load(base/'p12.npz')
V0=np.load(base/'y12.npz')['V'][-1]
M=P['M'][-1].copy()
W=G['W'].astype(float)
F=G['faces'].astype(int)
B=list(G['bones'])
H=G['head']*1000
T=G['tail']*1000
X=G['co'].astype(float)*1000
X2=G2['co'].astype(float)*1000
wh=W[:,[j for j,b in enumerate(B) if b.endswith('.L') and b.startswith(('finger','wrist','metac'))]].sum(1)
mirror=cKDTree(X2).query(X2*[-1,1,1])[1]
R=axes()
L=(X-H[54])@R
n=len(X)
def put(a,b,t):
    return a+(b-a)*t[...,None]
def apply(j,x):
    return M[j,:3,:3]@x+M[j,:3,3]*1000
def turn(deg):
    return Rotation.from_euler('z',deg,degrees=True).as_matrix()

# Local graph includes one fixed boundary loop for the wrist blend
active=wh>.5
FF=F[active[F].any(1)]
K=np.unique(FF)
ix=np.full(n,-1); ix[K]=np.arange(len(K))
Q=ix[FF]
edges=np.unique(np.sort(np.stack([Q.ravel(),np.roll(Q,1,axis=1).ravel()],1),1),axis=0)
a,b=edges.T
D=sparse.csr_matrix((np.tile([-1.,1.],len(a)),(np.repeat(np.arange(len(a)),2),edges.ravel())),shape=(len(a),len(K)))
lap=D.T@D
lap=sparse.diags(1/lap.diagonal())@lap
def fair(Y,strength):
    # Nonuniform membrane + bending fairing, pin the rest of the arm
    pin=1/np.maximum(strength[K],.000001)
    mat=sparse.diags(pin)+lap.T@lap*6+D.T@D*.24
    return sparse.linalg.spsolve(mat.tocsc(),pin[:,None]*Y[K])

def quality(y):
    f=y[Q]; e=np.roll(f,-1,axis=1)-f
    N=unit(np.cross(np.roll(e,1,axis=1),e))
    return np.sum(N*unit(N.mean(1))[:,None],2).min(1)

def repair(y):
    # Correct folded/skewed quads using a barrier on the signed corner areas.
    # A neighbourhood normal supplies a reference even for a bow-tie.
    initial=y.copy()
    for _ in range(6):
        f=y[Q]; e=np.roll(f,-1,axis=1)-f
        N=np.cross(np.roll(e,1,axis=1),e)
        face=unit(N.sum(1))
        avg=np.zeros_like(y)
        np.add.at(avg,Q,face[:,None])
        near=unit(unit(avg)[Q].sum(1))
        normal=unit(face*.42+near*.58)
        bad=quality(y)<.65
        normal[bad]=near[bad]
        size=np.linalg.norm(e,axis=-1)
        scale=np.maximum(size*np.roll(size,1,axis=1),1)
        target=.33*scale
        if not bad.any() and np.all((N*normal[:,None]).sum(2)>.17*scale): break
        def cost(x):
            z=x.reshape(y.shape)
            f=z[Q]; e=np.roll(f,-1,axis=1)-f; r=np.roll(e,1,axis=1)
            deficit=np.minimum(0,(np.cross(r,e)*normal[:,None]).sum(2)-target)
            t=55*deficit/scale
            dz=z-initial
            grad=dz+D.T@(D@dz)*.5
            E=(dz*grad).sum()+(t*deficit).sum()
            de=np.cross(normal[:,None],r)*t[:,:,None]+np.roll(np.cross(e,normal[:,None])*t[:,:,None],-1,axis=1)
            np.add.at(grad,Q,np.roll(de,1,axis=1)-de)
            return .5*E,grad.ravel()
        y=minimize(cost,y.ravel(),jac=True,method='L-BFGS-B',options={'maxiter':100,'maxcor':6}).x.reshape(y.shape)
    return y

def finger_profile(k,s,u,v):
    # Remove the flexion of each standing digit before shaping the pads.
    # The source has real loops for the joint folds and nail beds.
    t=np.clip(s/digits[k][1],0,1)
    q=[0,.15,.32,.48,.65,.8,.9,1]
    def line(values):return Curve(q,values)(t)
    cy=line([[2,1,-2.8,-3.4,-2.4,-1,.1,1.2],[1,-.4,-2.5,-3,-2.9,-1.5,-.7,1],
        [1,0,-1.7,-1.9,-2,-1.4,-.8,.5],[-1,-1.8,-1.9,-1.6,-1.5,-1.3,-.8,.4],
        [4,3,2,1,0,0,.1,-.2]][k])
    cz=line([[-2,0,2.7,1.3,1.2,-1.7,-2.7,-1.2],[-1,1,4.7,2.5,1.4,-1,-2.9,-.4],
        [-2,1.3,4.5,3.1,1.3,-.8,-2.4,-1],[-1,1.2,3.2,1.7,.6,-.6,-1.8,0],
        [0,-1,-.2,-.3,-1.9,-2.2,.1,1.4]][k])
    width=line([11,9.7,10.05,8.82,9.1,8.6,8,7.6])*[.99,1,.96,.89,1.17][k]
    depth=line([12,10.3,9.23,8.99,9.4,9.8,10.1,9.1])*[.99,1,.98,.944,1.13][k]
    # Round distal cap, preserve the slightly flattened dorsal nail plate.
    U=u-cy; Z=v-cz
    r=np.sqrt((U/width)**2+(Z/depth)**2)
    cap=np.sqrt(np.maximum(.03,1-np.maximum(0,(s-digits[k][1]+8)/8)**2))
    factor=1+smooth(t,.06,.27)*(.85-.04*smooth(t,.7,.95))*(np.clip(cap/np.maximum(.15,r),.58,1.93)-1)
    if k==4:
        factor*=1+.222*gauss(t-.38,.121)
    return cy,cz,U*factor,Z*factor

def palm(x,side):
    s,u,d=x.T
    end=119-.008*(u-3)**2-.12*u
    t=np.clip(s/np.maximum(30,end),-.4,1.45)
    z0=origin[2]
    # Inclined palm, a slight arch across the metacarpals
    z=z0-(z0-27)*t + .62*d - .0038*u*u*smooth(t,0,.8)
    along=76*t-(0 if side else 10)*gauss(s-64,33)*smooth(s,1,22)+.74*d- .007*(u+4)**2*t
    across=u*1.055-5*t
    z-=smooth(t,.38,.87)*smooth(-d,3,17)*17
    z-=gauss(s-75,30)*smooth(s,7,42)*4
    # muscle between thumb and index, domed MCPs
    bulge=gauss(s-78,22)*gauss(u+20,12)*4.2
    for j in [59,63,67,71]:
        sx,ux,dx=(H[j]-H[54])@R
        bulge+=gauss(s-sx+7,7)*gauss(u-ux,6)*5.1
    bulge*=smooth(d,-2,12)
    return np.stack([along+bulge*.72,across,z+bulge*.7],1)

def center(k,t,side):
    # centre-line points at MCP, PIP, DIP, pad and tip
    keys=[0,.32,.64,.86,1.]
    if k==4:
        pts=[[13,-41,61],[21,-54,38],[32,-69,14],[37,-83,7.65],[41,-93,7.45]]
        if side: pts=[[-2,-41,65],[-7,-55,40],[-19,-67,16],[-34,-73,8.3],[-45,-74,8.0]]
    else:
        x=[74,77,72,63][k];y=[-27,-5,16,36][k]
        z=[28,28,25,19][k]
        dx=[82,95,85,62][k]+(-6 if side else [9,3,1,0][k])
        dy=[-10,-7,-4,-1][k]
        pts=[[x+dx*f,y+dy*f,h] for f,h in zip(keys,[z,17.6-k*1.45,9.25,8.58-.2*k,9.25-.21*k])]
    path=Curve(keys,pts)
    t=np.clip(t,-.2,1.1)
    return path(t),frame(path(t,1),np.broadcast_to([1.,0,0] if k==4 else [0.,1,0],t.shape+(3,)))

def pose(side):
    global origin
    sign=np.array([1-2*side,1,1])
    J=mirror if side else np.arange(n)
    start=54+26*side
    origin=apply(start,H[start])*sign
    rot=turn(54 if side else -25)
    old=V0[J].astype(float)*1000*sign
    oldlocal=(old-origin*[1,1,0])@rot
    posed=palm(L,side)
    rest=X2.copy()
    strength=np.full(n,.82)
    # Pose the digits independently, blending before their web margins.
    for k,(j,length,Qf) in enumerate(digits):
        s,u,v=((X-H[j])@Qf).T
        cy,cz,U,Z=finger_profile(k,s,u,v)
        weight=W[:,j:j+(2 if k==4 else 3)].sum(1)
        t=s/length
        blend=smooth(weight,.06,.88)*smooth(s,-16,22)
        if k==4:
            blend=np.maximum(smooth(weight,.01,.85)*smooth(s,-32,15),smooth(-L[:,1],30,48)*smooth(-L[:,2],10,26)*smooth(L[:,0],144,98))
        cen,fr=center(k,t,side)
        dst=cen+fr[:,:,1]*U[:,None]+fr[:,:,2]*Z[:,None]
        posed=put(posed,dst,blend)
        strength*=1-blend*.966
        delta=(U-u+cy)[:,None]*Qf[:,1]+(Z-v+cz)[:,None]*Qf[:,2]
        rest+=delta*blend[:,None]
    # Retain the exact wrist and let rotation build across the proximal palm
    t=smooth(L[:,0]-.28*L[:,1],6,59)
    t=np.maximum(t,smooth(-L[:,1],33,52)*smooth(-L[:,2],13,28))
    posed=put(oldlocal,posed,t)
    if not side:
        # Set the thenar mass behind the knee, slim the upper outline.
        fall=gauss(posed[:,2]-84,22)*smooth(L[:,0],0,29)
        posed[:,:2]-=fall[:,None]*rot[0,:2]*13.5
    # Ease the fleshy outer palm onto the supporting surface.
    s,u,d=L.T
    support=smooth(u,7,35)*smooth(-d,1,12)*gauss(s-96,14)*smooth(s,122,105)
    posed[:,2]-=support*13
    posed[:,2]+=smooth(-u,1,23)*gauss(s-116,17)*smooth(-d,2,13)*6*smooth(u,-44,-33)
    strength+=gauss(s-121,11)*smooth(u,4,-12)*smooth(u,-37,-28)*3.2
    # Round off the knuckle transition across the radial side.
    bulge=gauss(s-127,9)*gauss(u+21,11)*smooth(d,-5,5)
    posed[:,2]+=bulge*2
    posed[:,0]+=bulge*1.6
    strength*=t
    posed[~active]=oldlocal[~active]
    rest+=R[:,2]*((gauss(L[:,0]-76,22)*gauss(L[:,1]+20,12)*smooth(L[:,2],2,16))*2.8)[:,None]
    # Shorten the standing hand along its long axis only.
    rest-=np.maximum(0,(rest-G2['head'][54]*1000)@R[:,0]-25)[:,None]*.064*R[:,0]
    rest[~active]=X2[~active]
    y=fair(posed,strength)
    print('before',quality(y).min(),sum(quality(y)<0),y.min(0))
    # compliant pad compression with positive clearance
    y[:,2]=.12+np.logaddexp(0,y[:,2]*1.65)/1.65
    y=repair(y)
    y[:,2]=np.maximum(.08,y[:,2])
    print('after',quality(y).min(),sum(quality(y)<0),y.min(0))
    rs=repair(fair(rest,.15*strength))
    print('rest',quality(rs).min())
    out=active[K]
    ind=J[K[out]]
    V[ind]=(y[out]@rot.T+origin*[1,1,0])*sign/1000
    newrest[ind]=rs[out]*sign/1000
    update_matrices(side,sign,rot)

def update_matrices(side,sign,rot):
    # Rigid transforms, keep parent attachment points exact.
    import json
    parents=json.loads((base/'ebe.json').read_text())
    for j in range(54,74):
        b=j+26*side
        parent=B.index(parents[B[b]])
        anchor=apply(parent,H[b])*sign
        if j==54 or B[j].startswith('metac') or j==55:
            target=palm(np.atleast_2d((T[j]-H[54])@R),side)[0]
            target=rot@target+origin*[1,1,0]
            up=rot[:,1]
            src=R[:,1]
            if j==55:
                target=rot@center(4,np.array(0.),side)[0]+origin*[1,1,0]
                src=R[:,2];up=rot[:,0]
        else:
            k=4 if j<58 else (j-59)//4
            root,l,q=digits[k]
            dst,fr=center(k,np.array(((T[j]-H[root])@q)[0]/l),side)
            target=rot@dst+origin*[1,1,0]
            up=rot@fr[:,1];src=q[:,1]
        m=frame(target-anchor,up)@frame(T[j]-H[j],src).T
        M[b,:3,:3]=m*sign[:,None]*sign[None,:]
        M[b,:3,3]=(anchor*sign-M[b,:3,:3]@H[b])/1000

if __name__=='__main__':
    V=V0.copy()
    newrest=G2['co'].copy()
    for side in (0,1):pose(side)
    np.savez(base/'el.npz',V=V,rest=newrest,M=M)

