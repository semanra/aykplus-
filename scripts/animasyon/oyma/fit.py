"""Run fit.py to fit gv4 and draw sonuc.png. Add --render for Blender validation.
Geometry calculations use mm. Archive coordinates use metres.
"""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.interpolate import CubicSpline
from pathlib import Path
P=Path(__file__).resolve().parent
D=np.load(P/'gv4.npz')
A=D['co'].astype(float)*1000
F=D['faces']
W=D['W']
E=np.unique(np.sort(np.stack([F,F[:,[1,2,3,0]]],-1).reshape(-1,2),1),axis=0)
body=W[:,48:100].sum(1)<.5
BE=E[body[E].all(1)]
S=1490/1860
views=['on','yan','arka']
masks=[np.asarray(Image.open(P/('mas-'+v+'.png')))>0 for v in views]
centers=[]
for i,m in enumerate(masks):
    xs=np.where(m[int(1554-1100*S)])[0]
    if i!=1: xs=xs[abs(xs-600)<130]
    c=(xs[0]+xs[-1])/2
    if i==1: c-=A[(abs(A[:,2]-1100)<10)&(abs(A[:,0])<200),1].mean()*S
    centers.append(c)
def section(V,z,edges=BE,axis=2):
    a,b=V[edges].transpose(1,0,2)
    k=(a[:,axis]>z)!=(b[:,axis]>z)
    a,b=a[k],b[k]
    return a+(b-a)*((z-a[:,axis])/(b[:,axis]-a[:,axis]))[:,None]

def ramp(x,a,b):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def bell(x,c,w):
    return np.exp(-((x-c)/w)**2)

# Sample the boundaries of the body component only. Pixel centres are integers.
def target(rows):
    result=[]
    for i,(m,c) in enumerate(zip(masks,centers)):
        bounds=[]
        for r in rows:
            x=np.flatnonzero(m[r])-c
            if i==1:
                # Separated digits do not belong to the body component.
                gaps=np.flatnonzero(np.diff(x)>1)
                if len(gaps): x=x[gaps[-1]+1:]
                bounds.append([x.min()-.5,x.max()+.5])
            else:
                x=x[np.abs(x)<220*S]
                a,b=x[x<=0],x[x>=0]
                bounds.append([-a.min()+.5,b.max()+.5,max(0,-a.max()-.5),max(0,b.min()-.5)])
        result.append(np.array(bounds)/S)
    return result

# Subpixel intersections with the actual cage, including the medial contours.
def profiles(V,h,edges=BE):
    a,b=V[edges].transpose(1,0,2)
    lo,hi=np.minimum(a[:,2],b[:,2]),np.maximum(a[:,2],b[:,2])
    out=[]
    for z in h:
        k=(lo<=z)&(hi>z)
        l,r=a[k],b[k]
        xy=l[:,:2]+(r[:,:2]-l[:,:2])*((z-l[:,2])/(r[:,2]-l[:,2]))[:,None]
        x,y=xy.T
        out.append([-x.min(),x.max(),max(0,-x[x<=0].max()),max(0,x[x>=0].min()),y.min(),y.max()])
    return np.array(out)

# Calibrated on the two unobstructed ends of the thigh and the pelvic contour.
# The fingertip separates from the anterior edge at row 842. The posterior edge stays visible.
def desired(rows):
    front,side,back=target(rows)
    widths=(front+back)/2
    h=(1554-rows)/S
    # The two short visible intervals near the thumb constrain the interpolant.
    covered=(rows>=719)&(rows<=841)
    side[covered,0]=CubicSpline([850,878,910,950,975,1010,1045,1070,1110],
        [-127,-129,-130,-130,-131,-131,-134,-140,-148])(h[covered])
    # Blend in the variation in thigh width from the paired frontal views.
    width=widths[:,:2].mean(1)-widths[:,2:].mean(1)
    t=ramp(h,950,910)*ramp(h,880,910)
    side[:,0]-=.28*t*(width-175)
    return np.column_stack((widths[:,:2].mean(1), widths[:,2:].mean(1),side))

def base_warp(X):
    x,y,z=X.T
    a=abs(x)
    dz=CubicSpline([130,260,430,580,740,850,923,990,1090,1160,1225,1250],
                  [0,14,33,45,47,46,41,34,21,12,2,0],bc_type='clamped')(np.clip(z,130,1250))
    # Lift the two posterior lobes independently of the perineum.
    seat=ramp(a,3,72)*ramp(y,-24,53)*ramp(z,765,871)*ramp(z,1115,975)
    dz+=(15-4.7*bell(z,881,41))*seat
    # Keep the navel higher without compressing the fixed upper abdomen abruptly.
    dz+=18*ramp(y,-50,-154)*ramp(z,980,1125)*ramp(z,1250,1135)
    # Round the lower medial quadrants, tuck the transition into the hamstrings.
    crease=878+25*ramp(a,80,32)
    tuck=bell(z,crease,15)*(10*bell(a,54,32)+5*bell(a,99,32)+10*bell(a,133,21))
    fullness=16*bell(a,39,32)*bell(z,931,52)+9*bell(a,125,28)*bell(z,984,60)
    dy=(fullness-tuck)*ramp(y,0,40)
    # Convexity around the outer quadrant, fading toward both silhouettes.
    arc=bell(a,134,32)*ramp(y,-8,65)
    dy+=arc*(9*bell(z,972,56)-5*bell(z,884,35)-4*bell(z,1040,46))
    dz-=4.5*bell(z,900,15)*ramp(y,25,78)*bell(a,92,60)
    dx=arc*(5*bell(z,965,65)-4*bell(z,881,36))*np.sign(x)
    # Carry the stance change down to the ankles, with rigid feet.
    low=ramp(z,510,160)
    dx-=54*low*np.sign(x)
    dy+=17*low
    return X+np.column_stack((dx,dy,dz))

def fit():
    # Construct a small set of smooth, slice-dependent displacement fields.
    # Each field is evaluated identically on the cage and on every joint endpoint.
    rows=np.arange(1310,559,-1)
    h=(1554-rows)/S
    goal=desired(rows)
    X=np.vstack((A,D['head'].astype(float)*1000,D['tail'].astype(float)*1000))
    active=(abs(X[:,0])<290)&(X[:,2]<1250)
    active[:len(A)] &= body
    src=X[active]
    B=base_warp(src)
    X[active]=B
    for step,sigma in enumerate([15,10,8]):
        pr=profiles(X[:len(A)],h)
        current=np.column_stack((pr[:,:2].mean(1),pr[:,2:4].mean(1),pr[:,4:]))
        error=goal-current
        # Stop the inner-leg translation smoothly at the crotch.
        for k in [0,1,2,3]:
            stop=930 if k==1 else 1202
            error[:,k]=np.interp(h,h[h<=stop],error[h<=stop,k])
        err=nd.gaussian_filter1d(error,sigma*S,axis=0)
        cur=nd.gaussian_filter1d(current,12*S,axis=0)
        x,y,z=B.T
        outer,inner,ant,post=[np.interp(z,h,t) for t in cur.T]
        do,di,df,db=[np.interp(z,h,t) for t in err.T]
        weight=ramp(z,235,485)*ramp(src[:,2],1250,1190)
        # Blend leg-local scaling and symmetric pelvic scaling at the hip.
        u=(abs(x)-inner)/(outer-inner)
        v=(y-ant)/(post-ant)
        leg=ramp(z,987,927)
        dx=leg*(di+(do-di)*u)*np.tanh(x/19)+(1-leg)*do*x/outer
        dy=df+(db-df)*v
        B=B+np.column_stack((dx,dy,np.zeros_like(dx)))*weight[:,None]*(1 if step==0 else .8)
        X[active]=B
    return np.split(X,[len(A),len(A)+len(D['head'])])

def fold(h,p):
    # Height of strongest concave turn between the hamstrings and the seat.
    smooth=nd.gaussian_filter1d(p,6*S)
    curv=np.gradient(np.arctan(np.gradient(smooth,h)),h)
    band=np.flatnonzero((h>900)&(h<972))
    return h[band[curv[band].argmax()]]

def normals(V):
    a,b,c,d=V[F].transpose(1,0,2)
    return np.cross(c-a,d-b)
def lengths(V):
    return np.linalg.norm(V[E[:,1]]-V[E[:,0]],axis=1)

def contours(V,edges,verbose=False):
    rows=np.arange(int(1554-550*S),int(1554-1200*S),-1)
    h=(1554-rows)/S
    pr=profiles(V,h,edges)
    masks_ref=target(rows)
    for i,(name,ref) in enumerate(zip(views,masks_ref)):
        if i==1:
            diff=pr[:,4:]-ref
            diff[((rows>=719)&(rows<=755))|((rows>=784)&(rows<=841)),0]=np.nan
        else:
            diff=pr[:,[0,1,2,3] if not i else [1,0,3,2]]-ref
            diff[(ref[:,2:]==0).all(1),2:]=np.nan
        e=np.abs(diff)
        print('%s mean %.3f p95 %.3f max %.3f mm'%(name,np.nanmean(e),np.nanpercentile(e,95),np.nanmax(e)))
        if verbose:
            print('by contour',np.nanmean(e,0),np.nanpercentile(e,95,axis=0))
    crotch=section(V,0,edges,axis=0)[:,2].min()
    gaprow=np.flatnonzero(~masks[0][750:,603])[0]+750
    refc=(1554-gaprow+.5)/S
    reff=fold(h,masks_ref[1][:,1])
    fl=fold(h,pr[:,5])
    print('crotch %.2f / %.2f, fold %.2f / %.2f mm (mesh / reference)'%(crotch,refc,fl,reff))
    return h,pr

def check(V,verbose=False):
    contours(V,BE,verbose)
    ratio=lengths(V)/lengths(A)
    flip=np.einsum('ij,ij->i',normals(V),normals(A))<=0
    print('edge ratio %.5f .. %.5f, outside limits %d, inverted quads %d'%(ratio.min(),ratio.max(),np.sum((ratio<.6)|(ratio>1.6)),flip.sum()))
    below=(A[:,2]<920)&(A[:,2]>500)
    print('minimum signed medial distance below crotch %.3f mm'%np.min(np.sign(A[below,0])*V[below,0]))
    # Both triangulations should preserve the original winding, including
    # the short edges around the midline and the inner thighs.
    def corners(X):
        q=X[F]
        return np.cross(np.roll(q,-1,axis=1)-q,np.roll(q,1,axis=1)-q)
    print('reversed corner normals',np.sum((corners(V)*corners(A)).sum(2)<=0))
    protected=(~body)|(A[:,2]>=1250)
    print('max arm/upper-body displacement %.6f mm'%np.linalg.norm((V-A)[protected],axis=1).max())

def overlay(V):
    panels=[]
    for i,v in enumerate(views):
        r=3
        x=centers[i]+S*V[:,int(i==1)]*(-1 if i==2 else 1)
        y=1554-S*V[:,2]
        im=Image.open(P/f'figur-{v}.jpg').convert('RGB')
        mask=Image.new('L',(im.width*r,im.height*r))
        draw=ImageDraw.Draw(mask)
        uv=np.column_stack([x,y])*r
        for q in F[body[F].all(1)]:
            draw.polygon([tuple(p) for p in uv[q]],fill=255)
        box=(365,524,841,1164)
        m=np.asarray(mask.crop(tuple(t*r for t in box)))>0
        edge=nd.binary_dilation(m,iterations=2)^nd.binary_erosion(m,iterations=2,border_value=1)
        panel=im.crop(box).resize((476*r,640*r),Image.Resampling.BICUBIC)
        panel.paste((255,43,33),(0,0,panel.width,panel.height),Image.fromarray(edge))
        panels.append(panel.resize((476,640),Image.Resampling.LANCZOS))
    result=Image.new('RGB',(1428,640))
    for i,im in enumerate(panels): result.paste(im,(476*i,0))
    result.save(P/'sonuc.png')

def render():
    import subprocess, tempfile
    blender='C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
    with tempfile.TemporaryDirectory(dir=P) as tmp:
        subprocess.run([blender,'-b','--factory-startup','--python-exit-code','1','-P',
                        str(P/'render.py'),'--',tmp],check=True)
        with np.load(Path(tmp)/'smooth.npz') as d:
            print('Subdivision 2, mm:')
            contours(d['V'].astype(float)*1000,d['edges'])
        result=Image.new('RGB',(1560,800))
        for i in range(3):
            with Image.open(Path(tmp)/('view%d.png'%i)) as panel:
                result.paste(panel,(520*i,0))
        result.save(P/'govde.png')

if __name__=='__main__':
    import sys
    V,head,tail=fit()
    np.savez(P/'fit.npz',V=V/1000,head=head/1000,tail=tail/1000)
    check(V,'-v' in sys.argv)
    overlay(V)
    if '--render' in sys.argv:
        render()

