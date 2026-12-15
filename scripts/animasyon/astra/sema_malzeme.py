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
import temas
temas.agirliklar(b,rig)
import duzeltici
duzeltici.kur(b,rig)
import temas
temas.kur(b,rig)
ayar=json.loads(os.getenv('VURGU','{"Ön Bacak":1,"Arka Bacak & Kalça":0.34,"İç Bacak":0.16}'))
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
nab=nd('Value',-1410,-855,name='Nabiz',label='İki nabız / döngü')
dr=nab.outputs[0].driver_add('default_value').driver
dr.type='SCRIPTED';dr.expression='0.78+0.22*cos(frame*12.56637061436/83)'
vur=op('MULTIPLY',aktif,nab.outputs[0],-1090,-660)
tq=ortak.hex_lin('#1FD1C1')
renk=mix('MIX',(.56,.56,.56,1),tq,op('MULTIPLY',vur,.68,-650,-440),-170,-165)
bag(renk,s.inputs['Base Color'])
# Geometrinin kapattığı ışık payı yalnız yansıyan BSDF'yi etkiler.
# Albedo sabittir. Turkuaz ışımayı bundan sonra bağımsız ekle.
acik=al(resim('tx_ufuk.png'),'Lif',-120)
kav=nd('MixShader',705,190)
bag(op('POWER',acik,4.6,175,680),kav.inputs[0])
siyah=nd('BsdfDiffuse',370,520)
siyah.inputs[0].default_value=(0,0,0,1)
bag(siyah.outputs[0],kav.inputs[1]);bag(s.outputs[0],kav.inputs[2])
em=nd('Emission',685,-90)
bag(tq,em.inputs[0]);bag(op('MULTIPLY',vur,.34,90,-460),em.inputs[1])
bir=nd('AddShader',945,220)
bag(kav.outputs[0],bir.inputs[0]);bag(em.outputs[0],bir.inputs[1])
bag(bir.outputs[0],nt.nodes.get('Material Output').inputs[0])
bp=nd('NormalMap',80,545,space='TANGENT',uv_map='Lif')
bp.inputs['Strength'].default_value=float(os.getenv('NORMAL','1.65'))
bag(al(resim('tx_normal.png'),'Lif',330),bp.inputs['Color'])
bag(bp.outputs[0],s.inputs['Normal'])
s.location=(410,280);nt.nodes.get('Material Output').location=(1180,280)
su=b.modifiers.new('Detay','SUBSURF');su.levels=1;su.render_levels=2
tx=bpy.data.textures.new('Anatomi','IMAGE');tx.image=resim('tx_form.png');tx.extension='EXTEND'
dp=b.modifiers.new('Kas kesiti','DISPLACE')
dp.texture=tx;dp.texture_coords='UV';dp.uv_layer='Lif'
dp.strength=float(os.getenv('KABAR','.0062'));dp.mid_level=.51
b.modifiers.move(0,2)
# İnce topolojide ve katlanan bölgelerde orta ölçekli ofsetin yarıçapını sınırla.
kabartma=b.vertex_groups.new(name='Kabartma')
sm=silu_oturt.sm
for v in b.data.vertices:
    x,y,z=v.co*1000
    w=b.data.attributes['KolPayi'].data[v.index].value
    guc=sm(65,140,z)*(1-w*sm(1190,1080,z))
    guc*=1-sm(40,8,abs(x))*sm(-92,-138,y)*sm(1030,1115,z)*sm(1230,1160,z)
    guc*=1-sm(-80,-23,y)*sm(395,507,z)*sm(705,606,z)
    guc*=1-.29*sm(1050,1200,z)*sm(1400,1330,z)*sm(-65,-142,y)*(1-w)
    guc*=.21+.79*sm(202,303,z)
    guc*=1-w*.68*sm(1390,1200,z)
    guc*=1-.63*sm(1450,1360,z)*sm(840,995,z)*sm(65,128,abs(x))
    if guc>0:kabartma.add([v.index],float(guc),'REPLACE')
dp.vertex_group=kabartma.name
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
sc.render.filter_size=.88
sc.view_settings.view_transform='Standard';sc.view_settings.look='None'
sc.view_settings.exposure=float(os.getenv('POZLAMA','-1.73'))
for ad,en,boy in [('Ana',413,1.85),('Dolgu',93,2.6),('KenarSag',250,1.6),('KenarSol',283,1.45)]:
    l=bpy.data.objects[ad].data;l.energy=en;l.color=(1,1,1);l.size=boy
    if ad=='Ana':
        from mathutils import Vector
        la=bpy.data.objects[ad]
        la.location=(1.22,-2.05,3.6)
        la.rotation_euler=(Vector((0,0,1))-la.location).to_track_quat('-Z','Y').to_euler()
    if ad in ('KenarSol','Dolgu'):l.use_shadow=False
# Zeminden gelen geniş, gölgesiz yansıma ellerin altında ve bacaklarda
# ışık bırakır. Gölgeler üst ana ışık ile arka kenar ışığından gelir.
yansima=ortak._isik('Alt dolgu','AREA',96,(1.,.989,.976),(.55,-2.3,-.45),hedef=(0,0,.88),boy=2.85)
yansima.data.use_shadow=False
if os.getenv("MOTOR")=="CYCLES":
    sc.render.engine='CYCLES';sc.cycles.samples=6;sc.cycles.max_bounces=1;sc.cycles.use_denoising=True
# Işımayı yalnız çalışan kasların emisyon geçişinden yay.
bpy.context.view_layer.use_pass_emit=True
ct=bpy.data.node_groups.new('Turkuaz hale','CompositorNodeTree')
sc.compositing_node_group=ct
ct.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor')
ri=ct.nodes.new('CompositorNodeRLayers');ri.location=(-510,110)
blur=ct.nodes.new('CompositorNodeBlur');blur.location=(-180,-150)
blur.inputs['Size'].default_value=(12,12)
add=ct.nodes.new('ShaderNodeMix');add.data_type='RGBA';add.blend_type='ADD';add.location=(90,120)
add.inputs[0].default_value=.095
out=ct.nodes.new('NodeGroupOutput');out.location=(400,120)
ct.links.new(ri.outputs['Emission'],blur.inputs[0])
ct.links.new(ri.outputs['Image'],add.inputs[6])
ct.links.new(blur.outputs[0],add.inputs[7])
ct.links.new(add.outputs[2],out.inputs[0])
# Siyah fon üzerinde zemine doğru sönen mat ışık havuzu
bpy.ops.mesh.primitive_plane_add(size=3,location=(0,-.08,-.004))
yer=bpy.context.object;yer.name='Temas zemini'
zem,zs=kil('Zemin')
yer.data.materials.append(zem)
zs.inputs['Specular IOR Level'].default_value=0
zn=zem.node_tree.nodes;zl=zem.node_tree.links
rad=zn.new('ShaderNodeVectorMath');rad.operation='LENGTH'
zl.new(zn.new('ShaderNodeTexCoord').outputs['Object'],rad.inputs[0])
ramp=zn.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color=(.008,.009,.010,1)
ramp.color_ramp.elements[1].color=(0,0,0,1)
ramp.color_ramp.elements[1].position=.94
ramp.color_ramp.interpolation='EASE'
zl.new(rad.outputs['Value'],ramp.inputs[0]);zl.new(ramp.outputs[0],zs.inputs['Base Color'])
yer.hide_render=True
sc.frame_set(0)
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
sabit=os.getenv('HAREKET') in (None,'','final')
if sabit and os.getenv('KAYDET','1')=='1':
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(D/'ayk.blend'))
if sabit:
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
            squat.temel()
            kare=max(range(squat.KARE),key=lambda f:squat.egri(f/squat.KARE))
            sc.frame_set(46)
            print('Squat',kare,squat.poz(squat.egri(kare/squat.KARE)))
        yer.hide_render=ad.startswith(('kafa','omuz'))
        if ad=='squat_alt':
            su.render_levels=1
            yer.location.z=.00025
        if not ad:continue
        kamera(ad)
        sc.render.filepath=str(OUT/(ad+'.png'))
        bpy.ops.render.render(write_still=True)
    print('Sabitler tamam',flush=True)
if os.getenv('HAREKET'):
    import oynat
    oynat.uret()
