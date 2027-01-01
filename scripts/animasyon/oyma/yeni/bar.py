"""bar.py (Blender içinde) : sade gri halter. kur(sc, (y,z), malzeme) ; dönel profil: mil, bilezik, kol, iki disk. Ortam BAR="y,z" """
import bpy,math,os
def kur(sc,yz,mat_mil,mat_disk,PX=.60,PR=.185):
    def donel(ad,pr,mat,n=96):
        V=[];Fc=[]
        for i in range(n):
            a=2*math.pi*i/n; V+=[(x,yz[0]+r*math.cos(a),yz[1]+r*math.sin(a)) for x,r in pr]
        m=len(pr); Fc=[(i*m+j,i*m+j+1,((i+1)%n)*m+j+1,((i+1)%n)*m+j) for i in range(n) for j in range(m-1)]; me=bpy.data.meshes.new(ad); me.from_pydata(V,[],Fc); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(35)); me.materials.append(mat); o=bpy.data.objects.new(ad,me); sc.collection.objects.link(o); return o
    L=[donel("mil",[(-PX-.01,.0),(-PX-.01,.0135),(PX+.01,.0135),(PX+.01,.0)],mat_mil)]
    giz=int(os.environ.get('GIZLE','0'))   # GIZLE=1/-1: o yandaki disk çizilmez (yandan bakışta gövdeyi kapatmasın)
    for k in(1,-1):
        K=lambda P:[(k*(PX+x),r) for x,r in P]; L.append(donel("kol%d"%k,K([(-.030,.0),(-.030,.030),(-.026,.034),(-.004,.034),(0,.030),(0,.025),(.245,.025),(.25,.020),(.25,.0)]),mat_mil))
        b=PR
        if k==giz: continue
        L.append(donel("disk%d"%k,K([(.002,.026),(.002,.060),(.008,.066),(.012,.072),(.012,b*.80),(.006,b*.86),(.002,b*.90),(.002,b-.006),(.007,b),(.041,b),(.046,b-.006),(.046,b*.90),(.042,b*.86),(.036,b*.80),(.036,.072),(.040,.066),(.046,.060),(.046,.026)]),mat_disk)); L.append(donel("kelepce%d"%k,K([(.050,.026),(.050,.040),(.054,.043),(.072,.043),(.076,.040),(.076,.026)]),mat_mil))
    return L
