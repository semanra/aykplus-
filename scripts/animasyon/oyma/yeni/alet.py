"""alet.py (Blender içinde) : sade gri aletler. kur(sc, tip, p, mat) -> nesne listesi (yerel eksende, başlangıç noktasında; her karede 4x4 matris verilir).
bar (x boyunca; pr plaka yarıçapı, 0: plakasız) · dambil (x boyunca tutamak) · sehpa (üstü z=0, uzunluk y; acik: sırt açısı) · barfiks · duvar · kutu · ped"""
import bpy,math
from mathutils import Matrix,Vector
def _ag(ad,V,F,mat,sc,keskin=35):
    me=bpy.data.meshes.new(ad); me.from_pydata(V,[],F); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(keskin)); me.materials.append(mat); o=bpy.data.objects.new(ad,me); sc.collection.objects.link(o); return o
def donel(ad,pr,mat,sc,n=96):      # x ekseni çevresinde dönel; pr: (x, r)
    V=[(x,r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n)) for i in range(n) for x,r in pr]; m=len(pr); return _ag(ad,V,[(i*m+j,i*m+j+1,((i+1)%n)*m+j+1,((i+1)%n)*m+j) for i in range(n) for j in range(m-1)],mat,sc)
def kutu(ad,a,b,mat,sc,r=.012):      # yuvarlatılmış kutu a..b
    o=_ag(ad,[(x,y,z) for x in(a[0],b[0]) for y in(a[1],b[1]) for z in(a[2],b[2])],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],mat,sc)
    if r: m=o.modifiers.new("b","BEVEL"); m.width=r; m.segments=5
    return o
def boru(ad,a,b,r,mat,sc):
    a,b=Vector(a),Vector(b); L=(b-a).length; o=donel(ad,[(0,0),(0,r),(L,r),(L,0)],mat,sc,32); R=(b-a).to_track_quat("X","Z").to_matrix().to_4x4(); o.data.transform(Matrix.Translation(a)@R); return o
def kur(sc,tip,p,mm,md,mk=None):
    mk=mk or md
    if tip=="bar":
        PX,PR=p.get("px",.60),p.get("pr",.185); L=[donel("a_mil",[(-PX-.01,0),(-PX-.01,.0135),(PX+.01,.0135),(PX+.01,0)],mm,sc)]
        for k in(1,-1):
            K=lambda P:[(k*(PX+x),r) for x,r in P]; L.append(donel("a_kol%d"%k,K([(-.030,0),(-.030,.030),(-.026,.034),(-.004,.034),(0,.030),(0,.025),(.245,.025),(.25,.020),(.25,0)]),mm,sc))
            if PR: b=PR; L.append(donel("a_disk%d"%k,K([(.002,.026),(.002,.060),(.008,.066),(.012,.072),(.012,b*.80),(.006,b*.86),(.002,b*.90),(.002,b-.006),(.007,b),(.041,b),(.046,b-.006),(.046,b*.90),(.042,b*.86),(.036,b*.80),(.036,.072),(.040,.066),(.046,.060),(.046,.026)]),md,sc)); L.append(donel("a_kel%d"%k,K([(.050,.026),(.050,.040),(.054,.043),(.072,.043),(.076,.040),(.076,.026)]),mm,sc))
        return L
    if tip=="dambil":
        g,b,u=p.get("tut",.066),p.get("r",.052),p.get("boy",.062); L=[donel("a_tut",[(-g,0),(-g,.0140),(0,.0150),(g,.0140),(g,0)],mm,sc,48)]
        for k in(1,-1): L.append(donel("a_bas%d"%k,[(k*(g+x),r) for x,r in((0,.0),(0,b*.62),(.006,b*.90),(.014,b),(u-.012,b),(u-.004,b*.93),(u,b*.72),(u,0))],md,sc))
        return L
    if tip=="sehpa":      # üst yüz z=0; oturma bölümü y<0 (ayak yanı), sırt y>0; acik derece
        g,s,o,k,h=p.get("en",.145),p.get("sirt",.80),p.get("otur",.38),.065,p.get("yuk",.43); a=math.radians(p.get("acik",0)); L=[kutu("a_otur",(-g,-o,-k),(g,-.004,0),md,sc,.018)]; q=kutu("a_sirt",(-g,.004,-k),(g,s,0),md,sc,.018); q.data.transform(Matrix.Rotation(a,4,"X")); L.append(q)
        L.append(kutu("a_kiris",(-.03,-o+.04,-k-.055),(.03,s*math.cos(a)-.06 if a<.1 else .10,-k-.002),mm,sc,.006))
        for y in((-o+.07),(s-.12 if a<.1 else .26)): L+=[boru("a_ayk",(0,y,-k-.03),(0,y,-h+.03),.025,mm,sc),kutu("a_taban",(-.24,y-.03,-h),(.24,y+.03,-h+.045),mm,sc,.008)]
        if a>=.1: L+=[boru("a_des",(0,.26,-k-.05),(0,s*.62*math.cos(a),s*.62*math.sin(a)-k-.01),.018,mm,sc),kutu("a_alt",(-.03,-o+.04,-h+.005),(.03,.26,-h+.045),mm,sc,.006)]
        return L
    if tip=="barfiks": w,h=p.get("en",.75),p["h"]; return [donel("a_mil",[(-w,0),(-w,.0145),(w,.0145),(w,0)],mm,sc)]+[boru("a_dir",(k*w,0,.03),(k*w,0,-h),.028,mm,sc) for k in(1,-1)]+[kutu("a_taban",(k*w-.035,-.42,-h),(k*w+.035,.42,-h+.05),mm,sc,.008) for k in(1,-1)]
    if tip=="duvar": return [kutu("a_duvar",(-p.get("en",.7),0,0),(p.get("en",.7),.05,p.get("yuk",2.0)),md,sc,.004)]
    if tip=="kutu": return [kutu("a_kutu",p["a"],p["b"],md,sc)]
    if tip=="ped": return [donel("a_ped",[(-p["en"],.0136),(-p["en"],p["r"]-.006),(-p["en"]+.006,p["r"]),(p["en"]-.006,p["r"]),(p["en"],p["r"]-.006),(p["en"],.0136)],md,sc)]
    raise ValueError(tip)
