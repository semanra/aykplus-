# elin yere yetişmesi: her anda omuz-bilek uzaklığı / kol boyu ve el altı yüksekliği
import sys,numpy as np; sys.argv=["x","gv4.npz","-"]
exec(open("poz_d2.py",encoding="utf-8").read().split('if __name__=="__main__":\n    ON=9')[0].replace('__name__=="__main__"','False'))
for t in(0,.5,1):
    k=yol(t); M=dict(zip(B,poz(1.,**k))); o=[]
    for sd in "LR":
        s=uy(M["shoulder01."+sd],hd[ix["upperarm01."+sd]]); w=uy(M["wrist."+sd],hd[ix["wrist."+sd]]); e=uy(M["lowerarm01."+sd],hd[ix["lowerarm01."+sd]])
        o.append(f"{sd} omuz {s.round(3)} bilek {w.round(3)} dirsek {180-np.degrees(np.arccos(n1(s-e)@n1(w-e))):.0f}° bilek kırık {np.degrees(np.arccos(np.clip(n1(w-e)@n1(uy(M['finger3-1.'+sd],hd[ix['finger3-1.'+sd]])-w),-1,1))):.0f}° el altı {altmin(M,('wrist','meta'),sd)*1000:.0f} parmak {altmin(M,('finger2','finger3','finger4'),sd)*1000:.0f} mm")
    print(t,*o,sep="\n   ")
