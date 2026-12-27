import math as _m
_g=lambda x,m,s:_m.exp(-((x-m)/s)**2)
def sekil_(p,kv):
    x,y,z=p.x,p.y,p.z
    if kv: # kulak: biraz küçük, başa yakın, geriye yatık
        s=1 if x>0 else -1; p.x=s*(.064+(abs(x)-.064)*.72); p.y=-.040+(y+.040)*.97+(z-1.73)*.10+.004; p.z=1.733+(z-1.733)*.97
    else:
        on=sm_(-.02,-.13,-0+y) if False else sm_(.02,.13,-y); ar=sm_(-.03,.03,y); alt=1-sm_(1.655,1.735,z); ust=sm_(1.76,1.85,z)
        # yüz: alın geriye, burun-elmacık hattı hafif öne, çene geri ve dar
        p.y+=on*(.013*ust+.006*alt); p.y-=on*(.0050*_g(z,1.722,.034)*_g(x,0,.022)+.0015*_g(z,1.660,.02)*_g(x,0,.03))
        p.y+=on*.016*(min(1,abs(x)/.07)**2)*(1-ust*.5)          # yanaklar geriye dönsün (düz maske olmasın)
        p.x*=1-.06*alt*on-.02*alt; p.x*=1+.02*_g(z,1.80,.03)
        p.z+=.016*on*(1-sm_(1.640,1.715,z)); p.y+=.004*on*(1-sm_(1.64,1.70,z))
        # çene: öne ve geniş; alın ve tepe küçük
        ce=on*_g(z,1.664,.026); p.y-=.0085*ce*(1-.45*min(1,abs(x)/.05)); p.x*=1+.16*ce; p.x*=1+.05*_g(z,1.690,.03)*(1-on)
        p.z-=.006*sm_(1.78,1.85,z); p.y-=.006*ar*sm_(1.72,1.80,z); p.y-=on*.0060*_g(z,1.700,.026)*_g(x,0,.060); p.y+=on*.0045*_g(z,1.800,.030)*_g(x,0,.07)
        # ense: kafatası altı boyna yumuşak insin
        w=1-sm_(1.660,1.765,z); p.y-=.015*w*ar; p.x*=1-.05*w*ar; p.z-=.004*w*ar
    # bütün kafa biraz küçük
    p.x*=.955; p.y=-.045+(p.y+.045)*.945; p.z=1.690+(p.z-1.690)*.955
    OR_=(1.105,1.085,1.115); global SON_
    SON_=lambda p:(setattr(p,'x',p.x*OR_[0]),setattr(p,'y',-.030+(p.y+.030)*OR_[1]),setattr(p,'z',1.668+(p.z-1.668)*OR_[2]))
    if not kv:   # hafif yüz hatları: kaş, göz çukuru, burun, ağız altı, çene (son ölçüde)
        X,Z=p.x,p.z; f=sm_(.055,.100,-p.y)
        d=.0032*_g(Z,1.770,.011)*_g(X,0,.050)-.0032*_g(Z,1.750,.0105)*(_g(X,.030,.017)+_g(X,-.030,.017))-.0010*_g(Z,1.7515,.010)*_g(X,0,.014)
        d+=.0068*_g(Z,1.7225,.0135)*_g(X,0,.0125)+.0022*_g(Z,1.738,.012)*_g(X,0,.009)-.0016*_g(Z,1.700,.010)*_g(X,0,.032)
        d-=.0018*_g(Z,1.6815,.008)*_g(X,0,.032); d+=.0060*_g(Z,1.6665,.010)*_g(X,0,.024)+.0022*_g(Z,1.722,.016)*(_g(X,.048,.014)+_g(X,-.048,.014))
        p.y-=f*d*.72
    if not __import__('os').environ.get('ESKI_ORAN'): SON_(p)
