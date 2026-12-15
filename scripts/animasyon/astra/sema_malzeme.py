"""AYK+ | Blender 5.3 | karakter.blend üzerine uygulanır. VURGU JSON, örn. {}."""
import bpy,os,sys,math,json
from pathlib import Path
import numpy as np
KL=Path(__file__).resolve().parent
sys.path.insert(0,str(KL))
import ortak,heykel
D=KL.parents[1]/'build/animasyon/sema'
OUT=KL.parents[1]/'sonuc'
OUT.mkdir(exist_ok=True)
sc=bpy.context.scene
b=bpy.data.objects['AYK_Govde']; rig=b.parent
import silu_oturt
silu_oturt.hazirla()
heykel.govde(b,rig)
import duzeltici
duzeltici.kur(b,rig)
import temas
temas.kur(b,rig)
ayar=json.loads(os.getenv('VURGU','{"Ön Bacak":1,"Arka Bacak & Kalça":0.65,"İç Bacak":0.36}'))
def resim(ad):
    im=bpy.data.images.load(str(D/ad),check_existing=True)
    im.colorspace_settings.name='Non-Color'
    return im
def kil(ad):
    m=bpy.data.materials.new(ad)
    if not m.use_nodes:m.use_nodes=True
    s=m.node_tree.nodes.get('Principled BSDF')
    s.inputs['Base Color'].default_value=(.56,.56,.56,1)
    s.inputs['Roughness'].default_value=.86
    s.inputs['Specular IOR Level'].default_value=.22
    s.inputs['Coat Weight'].default_value=0
    return m,s
heykel.bas(rig,kil('Porselen mat')[0])
m,s=kil('AYK_Sema')
b.data.materials.clear();b.data.materials.append(m)
nt=m.node_tree
def nd(t,x,y,**params):
    n=nt.nodes.new('ShaderNode'+t);n.location=x,y
    for k,v in params.items():setattr(n,k,v)
    return n
def bag(p,sok):
    if isinstance(p,bpy.types.NodeSocket):nt.links.new(p,sok)
    else:sok.default_value=p
def op(t,a,b,x,y,limit=False):
    n=nd('Math',x,y,operation=t,use_clamp=limit)
    bag(a,n.inputs[0]);bag(b,n.inputs[1]);return n.outputs[0]
def mix(t,a,b,k,x,y):
    n=nd('MixRGB',x,y,blend_type=t)
    for i,p in enumerate([k,a,b]):bag(p,n.inputs[i])
    return n.outputs[0]
def al(im,kanal,y):
    uv=nd('UVMap',-2060,y,uv_map=kanal)
    t=nd('TexImage',-1860,y,image=im)
    bag(uv.outputs[0],t.inputs[0])
    return t.outputs[0]
# Şemadaki indeksleri doğrusal uzayda çöz, vurgu kenarını UV üzerinde yumuşat.
def maske():
    im=resim('tx_kas.png')
    x,y=im.size
    data=np.empty(x*y*4,np.float32)
    im.pixels.foreach_get(data)
    ids=np.rint(data.reshape(y,x,4)[:,:,0]*15).astype('uint8')
    print('Gruplar',np.unique(ids))
    lut=np.zeros(16,'f')
    for ad,v in ayar.items():lut[ortak.MUSCLES.index(ad)+2]=v
    # Kaynak maskenin koltuk altında bıraktığı kopuk bacak pikselleri.
    ust=ids[int(.65*y):]
    ust[np.isin(ust,[5,6,13])]=1
    mask=lut[ids]
    for i in [1,2,4,8,12,16]:
        for k in [0,1]:
            mask=(np.roll(mask,-i,k)+2*mask+np.roll(mask,i,k))*.25
    # Gri tonlarda tek kanal. Hareketten bağımsız UV görüntüsü.
    from lif import png
    png(D/'tx_etkin.png',(np.clip(mask[:,:,None],0,1)*255).astype('uint8'))
    return resim('tx_etkin.png')
aktif=al(maske(),'UVMap',-560)
sep=nd('SeparateColor',-1500,300)
bag(al(resim('tx_lif.png'),'Lif',330),sep.inputs[0])
ton,kab,lif=sep.outputs[:3]
nab=nd('Value',-1410,-855,name='Nabiz',label='1,75 sn • 24 fps')
dr=nab.outputs[0].driver_add('default_value').driver
dr.type='SCRIPTED';dr.expression='0.81+0.19*cos(frame*6.28318530718/42)'
vur=op('MULTIPLY',aktif,nab.outputs[0],-1090,-660)
ciz=op('SUBTRACT',lif,.5,-1300,0)
katsayi=op('ADD',op('MULTIPLY',vur,.41,-1100,-270),.58,-900,-170)
doku=op('ADD',ton,op('MULTIPLY',ciz,katsayi,-680,0),-480,240)
doku=op('MAXIMUM',doku,.055,-280,240)
tq=ortak.hex_lin('#1FD1C1')
renk=mix('MIX',(.875,.875,.875,1),tq,op('POWER',vur,.68,-650,-440),-170,-165)
bag(mix('MULTIPLY',renk,doku,1,85,185),s.inputs['Base Color'])
bag(tq,s.inputs['Emission Color'])
par=op('MULTIPLY',vur,op('MULTIPLY',doku,float(os.getenv('EMIS','2.15')),-140,-460),100,-460)
bag(par,s.inputs['Emission Strength'])
bp=nd('Bump',80,545)
bp.inputs['Strength'].default_value=.62
bp.inputs['Distance'].default_value=.003
bag(op('ADD',kab,op('MULTIPLY',ciz,.17,-780,480),-390,540),bp.inputs['Height'])
bag(bp.outputs[0],s.inputs['Normal'])
s.location=(410,280);nt.nodes.get('Material Output').location=(760,280)
su=b.modifiers.new('Detay','SUBSURF');su.levels=1;su.render_levels=2
tx=bpy.data.textures.new('Anatomi','IMAGE');tx.image=resim('tx_form.png');tx.extension='EXTEND'
dp=b.modifiers.new('Kas kesiti','DISPLACE')
dp.texture=tx;dp.texture_coords='UV';dp.uv_layer='Lif'
dp.strength=float(os.getenv('KABAR','.005'));dp.mid_level=.49
b.modifiers.move(0,2)
print([m.name for m in b.modifiers])
sc.render.engine='BLENDER_EEVEE'
sc.eevee.taa_render_samples=int(os.getenv('ORNEK','36'))
sc.eevee.shadow_ray_count=3
sc.eevee.shadow_step_count=12
sc.render.fps=24
sc.render.resolution_percentage=100
sc.render.resolution_x=sc.render.resolution_y=720
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
sc.render.film_transparent=False
sc.render.dither_intensity=0
sc.view_settings.view_transform='Standard';sc.view_settings.look='None'
sc.view_settings.exposure=float(os.getenv('POZLAMA','-1.58'))
for ad,en,boy in [('Ana',435,1.85),('Dolgu',157,2.6),('KenarSag',268,1.7),('KenarSol',128,2.2)]:
    l=bpy.data.objects[ad].data;l.energy=en;l.color=(1,1,1);l.size=boy
if os.getenv("MOTOR")=="CYCLES":
    sc.render.engine='CYCLES';sc.cycles.samples=6;sc.cycles.max_bounces=1;sc.cycles.use_denoising=True
# Işımayı yalnız çalışan kasların emisyon geçişinden yay.
bpy.context.view_layer.use_pass_emit=True
ct=bpy.data.node_groups.new('Turkuaz hale','CompositorNodeTree')
sc.compositing_node_group=ct
ct.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor')
ri=ct.nodes.new('CompositorNodeRLayers');ri.location=(-510,110)
blur=ct.nodes.new('CompositorNodeBlur');blur.location=(-180,-150)
blur.inputs['Size'].default_value=(18,18)
add=ct.nodes.new('ShaderNodeMix');add.data_type='RGBA';add.blend_type='ADD';add.location=(90,120)
add.inputs[0].default_value=.23
out=ct.nodes.new('NodeGroupOutput');out.location=(400,120)
ct.links.new(ri.outputs['Emission'],blur.inputs[0])
ct.links.new(ri.outputs['Image'],add.inputs[6])
ct.links.new(blur.outputs[0],add.inputs[7])
ct.links.new(add.outputs[2],out.inputs[0])
sc.frame_set(1)
def kamera(ad):
    aci={'on':0,'capraz':35,'yan':90,'arka':180,'kafa_on':0,'kafa_yan':90,'omuz_yan':90,'omuz_capraz':35,'squat_alt':35}[ad]
    if ad.startswith('omuz'):
        from mathutils import Vector
        sc.camera.data.lens=78
        ortak.kamera(aci,1.11,1.51,1.451)
        sc.camera.location+=Vector((.166,-.012,0))
    elif ad=='squat_alt':
        sc.camera.data.lens=50
        ortak.kamera(aci,2.35,1.05,.625)
        from mathutils import Vector
        sc.camera.location+=Vector((-.213,-.149,0))
    elif ad.startswith('kafa'):
        sc.camera.data.lens=85
        ortak.kamera(aci,1.03,1.68,1.675)
    else:
        sc.camera.data.lens=50
        ortak.kamera(aci,3.01,1,.922)
kamera('on')
sc.render.filepath=str(OUT/'on.png')
sc.render.image_settings.color_depth='8'
sc.render.use_file_extension=True
sc.render.fps_base=1
sc['VURGU']=json.dumps(ayar,ensure_ascii=False)
if os.getenv('KAYDET','1')=='1':
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(D/'ayk.blend'))
acilar=os.getenv('ACILAR','on,capraz,yan,arka,kafa_on,kafa_yan,omuz_yan,omuz_capraz,squat_alt').split(',')
if os.getenv('ORTO','0' if os.getenv('ACILAR') else '1')=='1':
    # Sadece ortografik karşılaştırmada kas vurgusunu sıfırla
    n=vur.node.inputs[0]
    nt.links.remove(n.links[0])
    n.default_value=0
    sc.camera.data.type='ORTHO'
    sc.camera.data.ortho_scale=2
    sc.render.resolution_x,sc.render.resolution_y=800,2000
    for ad,aci in [('yan',90),('on',0),('arka',180)]:
        ortak.kamera(aci,3,.925,.925)
        sc.render.filepath=str(silu_oturt.T/('orto_'+ad+'.png'))
        bpy.ops.render.render(write_still=True)
    sc.camera.data.type='PERSP'
    sc.render.resolution_x=sc.render.resolution_y=720
    nt.links.new(aktif,n)
su.levels=2
P,E=silu_oturt.al(b)
np.save(silu_oturt.T/'son.npy',silu_oturt.sinir(P,E))
su.levels=1
for ad in sorted(acilar,key=lambda a:a=='squat_alt'):
    if ad=='squat_alt':
        import squat
        kare=max(range(squat.KARE),key=lambda f:squat.egri(f/squat.KARE))
        sc.frame_set(kare)
        print('Squat',kare,squat.poz(squat.egri(kare/squat.KARE)))
    if not ad:continue
    kamera(ad)
    sc.render.filepath=str(OUT/(ad+'.png'))
    bpy.ops.render.render(write_still=True)
print('Tamam')
