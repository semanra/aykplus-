"""ayk.blend üzerinde iki omzun deformasyon ve kesişme testi, sahneyi kaydetmez."""
import bpy,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ortak
b=bpy.data.objects['AYK_Govde']
r=b.parent
bpy.data.objects['AYK_Bas'].hide_viewport=True
assert [m.type for m in b.modifiers]==['SUBSURF','DISPLACE','ARMATURE']
assert len(b.data.shape_keys.key_blocks)==8
assert 'Squat.Temas' in b.data.shape_keys.key_blocks
assert all(im.packed_file for im in bpy.data.images if im.name.startswith('tx_'))
def oku():
    dg=bpy.context.evaluated_depsgraph_get()
    me=b.evaluated_get(dg).data
    co=np.empty(3*len(me.vertices),np.float32)
    me.vertices.foreach_get('co',co)
    return me,co.reshape(-1,3)
def bolge():
    me,P=oku()
    me.calc_loop_triangles()
    f=np.empty(3*len(me.loop_triangles),np.int32)
    me.loop_triangles.foreach_get('vertices',f)
    F=f.reshape(-1,3)
    # Render ayrıntısında karın, kalça ve diz temaslarını da tara.
    if detay:return F
    merkez=P[F].mean(1)
    return F[(abs(merkez[:,0])>.06)&(merkez[:,2]>1.1)]
def kontrol(f,T):
    _,Q=oku()
    assert np.isfinite(Q).all()
    bv=BVHTree.FromPolygons(Q,T,all_triangles=True)
    i,j=np.asarray(bv.overlap(bv),dtype=np.int32).reshape(-1,2).T
    k=i<j
    a,c=T[i[k]],T[j[k]]
    adet=np.count_nonzero(~(a[:,:,None]==c[:,None,:]).any(axis=(1,2)))
    if adet:print('Kesisim',f,adet,flush=True)
    return adet

import squat
def poz_hazirla(f):
    # Ara kemik dönüşleri sırasında pahalı yüzey hesabını beklet.
    for m in b.modifiers:m.show_viewport=False
    if f=='ileri':
        ortak.dinlenme_pozu(r)
        for s in 'LR':
            ortak.nisan(r,'upperarm01.'+s,ortak.eklem(r,'upperarm01.'+s),ortak.eklem(r,'lowerarm01.'+s),(0,-1,0))
    else:squat.poz(squat.egri(f/squat.KARE))
    for m in b.modifiers:m.show_viewport=detay or m.type=='ARMATURE'

for detay in [False,True]:
    for m in b.modifiers:
        if m.type!='ARMATURE':m.show_viewport=detay
        if m.type=='SUBSURF':m.levels=m.render_levels
    poz_hazirla(0)
    T=bolge()
    kareler=[0,18,24,30,34,37,42] if detay else range(squat.KARE)
    toplam=0
    for f in kareler:
        poz_hazirla(f)
        toplam+=kontrol(f,T)
        if f==42:
            assert b.data.shape_keys.key_blocks['Squat.Temas'].value>.99
            assert all(b.data.shape_keys.key_blocks['Omuz.'+s+'.3'].value>.99 for s in 'LR')
    poz_hazirla('ileri')
    toplam+=kontrol('ileri',T)
    print('Detay',detay,'ucgen',len(T),'poz',len(kareler)+1,'kesisim',toplam,flush=True)
    if toplam:raise RuntimeError('Ağda kesişim var')
