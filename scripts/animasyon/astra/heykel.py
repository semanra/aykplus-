"""Dinlenme ağında oranlar, boyun ve manken başı. Ölçüler verilen MPFB gövdesinde mm."""
import bpy, bmesh, math
import numpy as np
from math import sin,cos,pi,exp,sqrt
from mathutils import Vector, Matrix
import ortak

def gec(a,b,x):
    t=max(0,min(1,(x-a)/(b-a)))
    return t*t*(3-2*t)

def omuz_kusagi(b,rig):
    """Pozdaki silueti mm ile biçimlendir, ters ağırlıklı dönüşümle A pozuna taşı."""
    me=b.data
    bpy.context.view_layer.update()
    ev=b.evaluated_get(bpy.context.evaluated_depsgraph_get())
    poz=[v.co.copy() for v in ev.data.vertices]
    kemik={g.index:g.name for g in b.vertex_groups if g.name in rig.data.bones and rig.data.bones[g.name].use_deform}
    mat={i:rig.pose.bones[n].matrix @ rig.data.bones[n].matrix_local.inverted() for i,n in kemik.items()}
    for v,p in zip(me.vertices,poz):
        X,y,z=p*1000
        x=abs(X)
        if z<1130 or z>1660 or x>345:continue
        def g(c,r):return exp(-(c/r)**2)
        s=1 if X>0 else -1
        on=gec(-20,-72,y)
        ar=gec(4,61,y)
        # Üst trapezin boyundan akromiona eğimi ve dış ucun üzerindeki çentik.
        t=gec(1485,1580,z)*gec(1650,1590,z)
        dz=t*(6*g(x-66,30)-25*g(x-153,60)-11*g(x-206,62))
        # Dış konturda eklemden dirseğe kadar kademeli daralma.
        dis=gec(123,294,x)*gec(1185,1460,z)
        dx=-44*dis+4*gec(202,292,x)*g(z-1375,58)
        # Klaviküler, lateral ve spinal deltoid. Ön ve arka başlar kolun
        # iki yanına açılır, altta humerustaki ortak yapışmaya doğru iner.
        cap=gec(1320,1418,z)*gec(1590,1512,z)
        ant=g(x-224+.32*(z-1470),54)*g(z-1479,88)
        post=g(x-227+.26*(z-1470),58)*g(z-1467,84)
        lat=g(x-276,49)*g(z-1464,68)
        dy=cap*(-on*(34*ant+15*lat)+ar*(23*post+9*lat))
        dx+=cap*(6*lat-2*g(z-1410,30)*gec(220,289,x))
        dz+=6*g(x-232,56)*g(z-1540,40)
        # Pektoralin sternum çizgisi ve alt kenarı, koltuk altında incelen dış uç.
        alt=1344+42*(x/160)**4
        pc=on*gec(180,121,x)*gec(alt-12,alt+38,z)*gec(1556,1482,z)
        dy-=pc*(12+19*g(x-83,79))*g(z-1446,101)*(.56+.44*gec(0,32,x))
        dy+=on*4*g(x-169+.44*(z-1460),18)*g(z-1460,70)
        # Latissimusun alt ucu bele dokunmadan kaybolur.
        kanat=gec(1135,1300,z)*gec(1455,1340,z)*gec(76,154,x)*gec(191,163,x)
        dx+=kanat*(8+6*ar)*gec(-80,-15,y)
        dy+=ar*kanat*9
        if abs(dx)+abs(dy)+abs(dz)<.0001:continue
        w={a.group:a.weight for a in v.groups if a.group in mat}
        if not w:continue
        # MPFB'de kol sarkınca karşılıklı geçen iki koltuk altı yüzeyini
        # aynı konumdaki gövde ve kol ağırlıklarını ayırarak aç.
        pay=sum(a for i,a in w.items() if kemik[i].startswith('upperarm'))
        oyuk=gec(1270,1340,z)*gec(1460,1400,z)*gec(133,170,x)*gec(225,187,x)*gec(76,34,abs(y))
        dx+=oyuk*(23*gec(.21,.83,pay)-8)
        # Üst kapağı köprücük kemiğine bağla, göğüs dış ucunun kolla sürüklenmesini azalt.
        yan='L' if s>0 else 'R'
        sabit=b.vertex_groups['shoulder01.'+yan]
        k=gec(1315,1440,z)*gec(285,174,x)*(.56+.26*gec(1480,1560,z))
        for i in list(w):
            if not kemik[i].startswith('upperarm') or k==0:continue
            a=k*w[i]
            w[i]-=a
            w[sabit.index]=w.get(sabit.index,0)+a
            b.vertex_groups[i].add([v.index],w[i],'REPLACE')
            sabit.add([v.index],w[sabit.index],'REPLACE')
        M=Matrix(((0,)*4,)*4)
        for i,a in w.items():M+=mat[i]*(a/sum(w.values()))
        v.co=M.inverted() @ (p+Vector((s*dx,dy,dz))*.001)
    me.update()

def govde(b,rig,kalip=False):
    # Makroları ve yardımcı nokta maskesini pişir. UV, ağırlık ve kemikler korunur.
    for m in b.modifiers: m.show_viewport=(m.type=='MASK')
    ev=b.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get())
    b.data=me
    for m in list(b.modifiers):
        if m.type!='ARMATURE': b.modifiers.remove(m)
        else: m.show_viewport=True
    bm=bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>1.618],context='VERTS')
    # Boyun kesitinde birbirine bağlı olmayan ağız içi kalıntılarını çıkar.
    seen=set()
    stack=[min(bm.verts,key=lambda v:v.co.z)]
    while stack:
        v=stack.pop()
        if v in seen:continue
        seen.add(v)
        stack.extend(e.other_vert(v) for e in v.link_edges)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v not in seen],context='VERTS')
    d=bm.verts.layers.deform.active
    for v in bm.verts:
        X,Y,Z=v.co*1000
        x=abs(X)
        # Toraks, bel ve pelvisin kalınlığını azalt. Kolların kemik merkezini kaydırma.
        if Z<1010 and x<205:
            X+=(1 if X>0 else -1)*.083*(98-x)*gec(510,760,Z)*gec(1000,850,Z)*gec(0,22,x)
        core=gec(248,158,x)*gec(830,1010,Z)
        kalin=1-core*(.076+.035*gec(1200,1440,Z))*gec(1600,1510,Z)
        Y=(Y+18)*kalin-18
        X*=1-.046*core*gec(1600,1530,Z)
        # Deltoidin lateral başı ve humerusa doğru incelen omuz konturu
        if 180<x<350 and Z>1330:
            X+=(1 if X>0 else -1)*gec(217,282,x)*(5*exp(-((Z-1515)/49)**2)-4*exp(-((Z-1420)/51)**2))
        if x>190 and Z>910:
            a=gec(190,267,x)*gec(923,1100,Z)
            Y*=1-.055*a
        # Atlas hizasında ense dikleşir. Kesit çene altında doğal bir oval olur.
        if Z>1550:
            a=gec(1550,1615,Z)*gec(151,79,x)
            ang=math.atan2(X,-Y-27)
            X+=a*(61*sin(ang)-X)
            Y+=a*(-21-65*cos(ang)-Y)
        v.co=Vector((X,Y,Z))*.001
    boundary=[e for e in bm.edges if e.is_boundary and min(v.co.z for v in e.verts)>1.565]
    print('Boyun kesiti',len(boundary))
    for k,z in enumerate((1.641,1.672,1.704)):
        r=bmesh.ops.extrude_edge_only(bm,edges=boundary)
        new={v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)}
        boundary=[e for e in r['geom'] if isinstance(e,bmesh.types.BMEdge) and all(v in new for v in e.verts)]
        for v in new:
            ang=math.atan2(v.co.x,-v.co.y-.021)
            v.co=((.061+k*.001)*sin(ang),-.021-.006*k-.064*cos(ang),z)
            v[d].clear()
            v[d][b.vertex_groups['neck03'].index]=1-(k+1)/3
            v[d][b.vertex_groups['head'].index]=(k+1)/3
        for _ in range(3):
            pts={v:sum((e.other_vert(v).co for e in v.link_edges if e.other_vert(v) in new),Vector()) for v in new}
            for v in new:v.co=v.co*.6+pts[v]*.2
    boyun=[v for v in bm.verts if 1.549<v.co.z<1.679 and abs(v.co.x)<.122]
    for _ in range(6):
        bmesh.ops.smooth_vert(bm,verts=boyun,factor=.43,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    # Açık boyun kesiti yüzünden Blender ters yön seçebilir.
    if bm.calc_volume(signed=True)<0:
        bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    for f in bm.faces:f.smooth=True
    bm.to_mesh(me);bm.free()
    me.update()
    # Boyun için ayrı UV adası. Vurgu maskesinin UVMap kanalı aynen kalır.
    uv=me.uv_layers.new(name="Lif",do_init=True)
    for poly in me.polygons:
        if poly.center.z<1.557 or abs(poly.center.x)>.142:continue
        for j in poly.loop_indices:
            x,y,z=me.vertices[me.loops[j].vertex_index].co
            # simetrik yüzeyde sağ/sol aynı deseni kullanır
            u=math.atan2(abs(x),-y-.021)
            uv.data[j].uv=(.791+.055*u,.277+(z-1.54)*.7)
    me.uv_layers['UVMap'].active_render=True
    ortak.dinlenme_pozu(rig)
    for side,sgn in [('L',1),('R',-1)]:
        ortak.dondur(rig,'upperleg01.'+side,(0,1,0),4.2*sgn)
        ortak.dondur(rig,'foot.'+side,(0,1,0),-4.2*sgn)
        ortak.dondur(rig,'foot.'+side,(0,0,1),7*sgn)
    # Omuz gevşek, eller kalçadan hafif ayrık
    ortak.kollar_yanda(rig,.195,.04)
    for side in ("L","R"):
        for j,aci in enumerate([5.5,1,-1.5,-5],1):
            ortak.dondur(rig,"metacarpal%d.%s"%(j,side),(1,0,0),aci)
        for j,aci in enumerate([8,1,-3,-5],2):
            ortak.dondur(rig,"finger%d-1.%s"%(j,side),(1,0,0),aci)
    ortak.dondur(rig,"head",(1,0,0),2)
    if not kalip:
        omuz_kusagi(b,rig)
        import silu_oturt
        silu_oturt.uygula(b,rig)
        ense(b)
    return b

def ense(b):
    # Ense, başın altına girerken kafatası tabanının dışa doğru eğimini izler.
    for v in b.data.vertices:
        x,y,z=v.co*1000
        if z<1631 or abs(x)>77:continue
        agir=gec(1631,1721,z)*gec(-96,-29,y)
        v.co.y+=.020*agir*gec(-44,9,y)
        v.co.x+=.000113*x*agir
    b.data.update()

def egri(rows,t):
    i=int(t); f=t-i
    a,b,c,d=[np.array(rows[min(len(rows)-1,max(0,i+j))],float) for j in (-1,0,1,2)]
    return b+.5*f*(c-a+f*(2*a-5*b+4*c-d+f*(3*(b-c)+d-a)))

def bas(rig,mat):
    verts=[];faces=[]
    def ag(n,m,fn):
        start=len(verts)
        for j in range(m):
            for i in range(n):
                verts.append(tuple(.001*v for v in fn(2*pi*i/n,j/(m-1))))
                if j:
                    a=start+(j-1)*n+i
                    b=start+(j-1)*n+(i+1)%n
                    faces.append((a,b,b+n,a+n))
        faces.append(tuple(reversed(range(start,start+n))))
        faces.append(tuple(range(start+n*(m-1),start+n*m)))
    # z, genişlik yarısı, öndeki ve arkadaki y, çene altından kulağa yükselme, düzlem
    rows=[(1608,5,-116,-109,0,1),(1611,21,-131,-88,6,1),
          (1619,39,-141,-52,18,.94),(1632,55,-144,-17,25,.87),
          (1651,64,-144.8,18,21,.84),(1673,69,-145.4,40,12,.87),
          (1698,75,-145.7,52,7,.92),(1721,78,-145.8,61,5,.95),
          (1745,78,-145.6,64,0,.97),(1768,78,-144.6,62,0,.98),
          (1794,75,-141,54,0,1),(1816,67,-131,41,0,1),
          (1834,52,-112,21,0,1),(1847,31,-87,-6,0,1),(1853,11,-62,-32,0,1),(1854,1,-48,-46,0,1)]
    def yuz(a,t):
        z,w,on,arka,lift,p=egri(rows,t*(len(rows)-1))
        c=cos(a);s=sin(a)
        x=w*s
        z+=lift*(1-c)*.5
        y=(on+arka)/2-(arka-on)*.5*math.copysign(abs(c)**(p if c>0 else 1),c)
        if c>0:
            # Tek parça mat maske. Alın ve çene arasında kesintisiz ön düzlem.
            angle=abs(math.atan2(s,c))
            yan=gec(1650,1720,z)
            edge=.66+.58*yan-.19*gec(1740,1788,z)
            # Yüzü önde yassılaştır, şakaklarda yuvarlak kraniuma dön.
            t=gec(1607,1638,z)*gec(1826,1765,z)
            y-=t*(arka-on)*.5*(c**.45-c**p)*gec(1.56,1.28,angle)
            k=gec(1617,1647,z)*gec(1807,1765,z)
            r=k*gec(1.57,1.37,angle)*(3.0*exp(-((angle-edge)/.053)**2)+3.7*gec(edge-.04,edge+.15,angle))
            y+=r*c
            x-=r*s
            x-=math.copysign(4.8*exp(-((angle-1.30)/.22)**2-((z-1740)/32)**2)*gec(1.57,1.37,angle),s)
        # Kafatası tabanının ense halkasını örtmesi için oksipital yayı uzat.
        occ=gec(-.05,-.92,c)*exp(-((z-1685)/44)**2)
        y+=13*occ
        x*=1+.043*occ
        # Çizimdeki kısa çene, düz yüz ve öne taşınmış kranium
        return .939*x,.975*y-13,1854+(z-1854)*.885
    ag(128,106,yuz)
    for sg in (-1,1):
        def kulak(a,t):
            v=sin((t-.5)*pi); r=sqrt(max(.0001,1-v*v))
            u=sin(a)*r
            q=cos(a)*r
            # Yumuşak heliks kenarı ve sığ kulak çanağı
            h=exp(-((u*u+v*v-.63)/.22)**2)
            x=sg*(76+v*4+u*9+q*10+(3.3*h-4*exp(-5*(u*u+v*v)))*gec(0,.4,q))
            y=-32+u*(17+2*v)+6*v-3.5*q
            return x*.927,y-5,1726+26*v
        ag(48,42,kulak)
    me=bpy.data.meshes.new('Kranium')
    me.from_pydata(verts,[],faces)
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(me);bm.free()
    for f in me.polygons:f.use_smooth=True
    # Alt kraniumun gölgelendirme normallerini ense halkasına uydur.
    me.update()
    norm=[]
    for v in me.vertices:
        x,y,z=v.co*1000
        n=v.normal.copy()
        k=gec(-96,-43,y)*gec(1726,1695,z)*gec(1645,1670,z)
        if v.index<128*106 and k>0:
            rad=Vector((x,y+33,-5-.35*(z-1686))).normalized()
            n=n.lerp(rad,.96*k).normalized()
        norm.append(tuple(n))
    me.normals_split_custom_set_from_vertices(norm)
    ob=bpy.data.objects.new('AYK_Bas',me)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(mat)
    ob.vertex_groups.new(name='head').add(list(range(len(verts))),1,'REPLACE')
    sub=ob.modifiers.new('Yuz','SUBSURF');sub.levels=sub.render_levels=1;sub.use_custom_normals=True
    ob.modifiers.new('Armature','ARMATURE').object=rig
    return ob
