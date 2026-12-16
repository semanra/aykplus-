"""Sabit poz, karşılaştırma ve ölçüm kameraları."""
import sys,os,bpy,shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sahne import *
from mathutils import Vector
def seri(dizi,hedef,onek=''):
    # Tüm bakışlarda aynı sahne ve ışık, tek EEVEE önbelleği.
    ilk=sc.camera
    kopya=[]
    for i,(ad,aci,*params) in enumerate(dizi):
        ca=ilk.copy()
        kopya.append(ca)
        ca.data=ilk.data.copy()
        sc.collection.objects.link(ca)
        sc.camera=ca
        if params:
            lens,d,h,z,of=params
            ca.data.lens=lens
            ortak.kamera(aci,d,h,z)
            ca.location+=Vector(of)
        else:
            ca.data.type='ORTHO'
            ca.data.ortho_scale=2
            ortak.kamera(aci,3,.925,.925)
        mark=sc.timeline_markers.new(ad,frame=i)
        mark.camera=ca
    sc.frame_start=0
    sc.frame_end=len(dizi)-1
    sc.frame_set(0)
    r.filepath=str(T/'seri_')
    bpy.ops.render.render(animation=True)
    for i,(ad,*_) in enumerate(dizi):
        (T/f'seri_{i:04}.png').replace(hedef/(onek+ad+'.png'))
    sc.timeline_markers.clear()
    sc.camera=ilk
    sc.frame_set(0)
    for kamera in kopya:bpy.data.objects.remove(kamera,do_unlink=True)
def sabit():
    yer.hide_render=False
    su.levels=su.render_levels=2
    np.save(so.T/'son.npy',so.sinir(*so.al(b)))
    ayar(1080,32)
    sc.camera.data.lens=50
    ortak.kamera(35,3.01,1,.922)
    r.filepath=str(OUT/'capraz.png')
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(T/'ayk.blend'))
    for driver in nt.animation_data.drivers:driver.mute=True
    nt.nodes['Nabiz'].outputs[0].default_value=1
    ana=[(ad,aci,50,3.01,1,.922,(0,0,0)) for ad,aci in [('on',0),('capraz',35),('yan',90),('arka',180)]]
    yakin=[(ad,aci,78,1.11,1.51,1.451,(.166,-.012,0)) for ad,aci in [('omuz_capraz',35),('omuz_yan',90)]]
    yakin+=[('sirt_yakin',180,73,1.52,1.34,1.29,(0,0,0))]
    seri(ana+yakin,OUT)
    yer.hide_render=True
    link=next(iter(nt.nodes['Nabiz'].outputs[0].links))
    n=link.to_node.inputs[0]
    etkin=n.links[0].from_socket
    nt.links.remove(n.links[0]);n.default_value=0
    r.resolution_x,r.resolution_y=800,2000
    sc.eevee.taa_render_samples=16
    orto=[('on',0),('yan',90),('arka',180)]
    seri(orto,so.T,'orto_')
    import olcum
    b.hide_render=True
    bpy.data.objects['AYK_Bas'].hide_render=True
    gizli=[ob for ob in bpy.data.objects if ob.type=='MESH' and not ob.hide_render]
    for ob in gizli:ob.hide_render=True
    # Karşılaştırmada özgün TRELLIS ağı. Yalnız boy, taban ve orta eksen hizalı.
    me=bpy.data.meshes.new('TRELLIS')
    # UV adalarının aynı konumdaki kopyaları normali bölmesin.
    pts,rev=np.unique(np.load(T/'heykel.npy'),axis=0,return_inverse=True)
    me.from_pydata((pts*.001).tolist(),[],rev.ravel()[np.load(T/'GLB.npz')['F']].tolist())
    ob=bpy.data.objects.new('heykel_v2',me)
    sc.collection.objects.link(ob)
    me.materials.append(bpy.data.materials['Porselen mat'])
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    r.resolution_x=1200
    seri(orto,T,'glb_')
    bpy.data.objects.remove(ob,do_unlink=True)
    for ob in gizli:ob.hide_render=False
    b.hide_render=bpy.data.objects['AYK_Bas'].hide_render=False
    nt.links.new(etkin,n)
    for driver in nt.animation_data.drivers:driver.mute=False
    sc.frame_set(0)
if __name__=='__main__':sabit()
