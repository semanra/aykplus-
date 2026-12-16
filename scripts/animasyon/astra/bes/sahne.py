import sys,os,bpy,numpy as np
from pathlib import Path
from mathutils import Vector
D=Path.cwd()
T=D/'build/bes'
OUT=D/'sonuc'
sys.path.insert(0,str(D/'scripts/animasyon'))
import ortak,squat,kontrol,silu_oturt as so
b=squat.body
su,dp,arm=b.modifiers
sc=bpy.context.scene
r=sc.render
yer=bpy.data.objects['Temas zemini']
nt=b.data.materials[0].node_tree
bpy.context.preferences.filepaths.save_version=0
def render(path):
    r.filepath=str(path)
    bpy.ops.render.render(write_still=True)
def ayar(boy,say):
    r.resolution_x=r.resolution_y=boy
    sc.eevee.taa_render_samples=say
    for node in sc.compositing_node_group.nodes:
        if node.type=='BLUR':node.inputs['Size'].default_value=(boy/54,)*2
def materyal():
    for n in nt.nodes:
        if n.type=='TEX_IMAGE' and n.image.name.startswith(('tx_normal','tx_ufuk')):
            n.image=bpy.data.images.load(str(T/n.image.name))
            n.image.colorspace_settings.name='Non-Color'
        if n.type=='NORMAL_MAP':n.inputs[0].default_value=1.45
        if n.type=='MATH' and n.operation=='POWER':n.inputs[1].default_value=3.95
    dp.texture.image=bpy.data.images.load(str(T/'tx_form.png'))
    dp.texture.image.colorspace_settings.name='Non-Color'
    dp.strength=.008
    dp.mid_level=.502
    # Dış kondilin arkasında içe katlanan topolojide geometrik ofseti söndür.
    g=b.vertex_groups[dp.vertex_group]
    for v in b.data.vertices:
        x,y,z=v.co*1000
        if 350<z<800 and y>-90:
            w=sum(a.weight for a in v.groups if a.group==g.index)
            g.add([v.index],w*(1-so.sm(-90,-38,y)*so.sm(365,485,z)*so.sm(783,645,z)),'REPLACE')
def diz(kat):
    key=b.data.shape_keys.key_blocks['Squat.Temas']
    p=np.array([v.co[:] for v in b.data.vertices])
    q=np.array([v.co[:] for v in key.data])
    x,y,z=p.T*1000
    f=so.sm(109,159,abs(x))*so.sm(-46,13,y)*np.exp(-((z-581)/58)**2)
    key.data.foreach_set('co',np.ascontiguousarray(q-(q-p)*(kat*f[:,None]),'f').ravel())
    b.data.update()
def parmak():
    # Dipteki yerel yüzey düzeltmesini mevcut sürücünün koordinatlarına taşı.
    # Anahtar kareler ve dinlenme elinin geometrisi değişmez.
    from mathutils import Quaternion
    rig=b.parent
    eski=[p.matrix_basis.copy() for p in rig.pose.bones]
    su.show_viewport=dp.show_viewport=False
    squat.temel()
    squat.poz(1)
    P=so.al(b)[0][:,:3]
    names={g.index:g.name for g in b.vertex_groups if g.name in rig.data.bones and rig.data.bones[g.name].use_deform}
    mat={i:np.array((rig.pose.bones[n].matrix@rig.data.bones[n].matrix_local.inverted()).to_3x3()) for i,n in names.items()}
    for s,sg in [('L',1),('R',-1)]:
        for i in range(1,6):
            for j in (1,2,3):
                pb=rig.pose.bones[f'finger{i}-{j}.{s}']
                pb.rotation_quaternion=pb.rotation_quaternion@Quaternion((1,0,0),np.deg2rad((-3 if i==1 else [-4,-3.5,-1][j-1])))
    Q=so.al(b)[0][:,:3]
    key=b.data.shape_keys.key_blocks['Squat.Temas']
    for j in np.where(np.linalg.norm(Q-P,axis=1)>.0001)[0]:
        wg=[(g.group,g.weight) for g in b.data.vertices[int(j)].groups if g.group in names]
        A=sum(mat[i]*w for i,w in wg)/sum(w for _,w in wg)
        key.data[int(j)].co+=Vector(np.linalg.solve(A,(Q[j]-P[j])*.001))
    for p,orig in zip(rig.pose.bones,eski):p.matrix_basis=orig
    b.data.update()
    su.show_viewport=dp.show_viewport=True
    bpy.context.view_layer.update()
def hareket(tur):
    yer.hide_render=False
    yer.location.z=.00025
    su.levels=su.render_levels=1
    sc.frame_set(0)
    if 'HAZIR' in os.environ:
        squat.temel()
        squat.poz(0,0)
        with bpy.data.libraries.load(str(D/'build/animasyon/final/squat.blend')) as (src,dst):
            dst.actions=[a for a in src.actions if 'Iskelet' in a] or src.actions[:1]
        anim=b.parent.animation_data_create()
        anim.action=dst.actions[0]
        anim.action_slot=anim.action.slots[0]
        sc.frame_start=0
        sc.frame_end=83
        sc.frame_set(0)
        print('Kayıt',anim.action.name,anim.action_slot.name_display,'temas',b.data.shape_keys.key_blocks['Squat.Temas'].value)
        if tur!='tara':squat.olc()
    else:squat.animasyon()
    sc.frame_set(0)
    sc.camera.data.lens=77
    sc.eevee.shadow_step_count=8
    r.image_settings.compression=15
    klasor=D/'build/animasyon'/tur
    klasor.mkdir(exist_ok=True)
    final=tur=='bes'
    if tur=='deneme':
        kontrol.tara(1,[0,18,24,29,33,37,39,46,54,60,66,72,83])
    if tur=='tara':
        for k in [0,.05,.06,.08]:
            diz(k)
            print('Ek',k,flush=True)
            kontrol.tara(1,[26,27,28,29,30,31,32,46,58,59,60,61,62,63])
        return
    ayar(720 if final else 424,40 if final else 6)
    sc.eevee.shadow_ray_count=6 if final else 3
    for ad,aci in [('capraz',35),('yan',90)]:
        ortak.kamera(aci,4.95,1.12,.905)
        sc.camera.location+=Vector((0,-.135,0))
        r.filepath=str(klasor/(ad+'_'))
        if ad=='capraz':
            bpy.ops.file.pack_all()
            bpy.ops.wm.save_as_mainfile(filepath=str(klasor/'squat.blend'))
        if final or 'TAM' in os.environ:
            bpy.ops.render.render(animation=True)
        else:
            for f in [0,11,18,25,32,39,46,54,60,66,72,83]:
                sc.frame_set(f)
                render(klasor/f'{ad}_{f:04}.png')
    if not final:
        sc.frame_set(46)
        sc.camera.data.lens=50
        ortak.kamera(35,2.35,1.05,.625)
        sc.camera.location+=Vector((-.213,-.149,0))
        ayar(960,16)
        render(T/'dip.png')
        kontrol.tara(1,[0,11,18,25,30,32,35,39,46,54,60,66,72,83])
tur=os.getenv('TUR','ilk')
if tur!='ilk':
    materyal()
    parmak()
    diz(.228)
if tur in ('ilk','deneme','bes','tara'):hareket(tur)
