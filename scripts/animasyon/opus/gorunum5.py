KLS=__import__('os').path.dirname(a[0]) or '.'
TB=np.load(KLS+'/'+__import__('os').environ.get('TDD','td.npy')); T_=TB.shape[0]; q_=np.ones((T_,T_,4),'f'); q_[...]=TB; IM=bpy.data.images.new('tb',T_,T_,float_buffer=True,alpha=True); IM.alpha_mode='CHANNEL_PACKED'; IM.colorspace_settings.name='Non-Color'; IM.pixels.foreach_set(q_.ravel()); IM.update()
KB_=np.load(KLS+'/kabar.npy'); q2_=np.ones(KB_.shape+(4,),'f'); q2_[...,:3]=KB_[...,None]; IK=bpy.data.images.new('kb',KB_.shape[1],KB_.shape[0],float_buffer=True); IK.colorspace_settings.name='Non-Color'; IK.pixels.foreach_set(q2_.ravel()); IK.update()
exec(open(KLS+'/boyun_uv.py',encoding='utf-8').read()); boyun_uv(o.data,np.load(KLS+'/kanon.npz')['V'])
MOR=__import__('os').environ.get('MOR'); KM=[m for m in o.modifiers if m.type=='DISPLACE']; [o.modifiers.remove(m) for m in KM]
sc.render.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type=__import__('os').environ.get('CIH','CUDA'); pr.get_devices()
for dv in pr.devices: dv.use=(dv.type=='CUDA')
sc.cycles.device=__import__('os').environ.get('AYGIT','GPU'); sc.render.threads_mode='FIXED' if sc.cycles.device=='CPU' else 'AUTO'; sc.render.threads=9; sc.cycles.samples=orn; sc.cycles.use_denoising=True; sc.cycles.denoiser='OPENIMAGEDENOISE'; sc.cycles.denoising_use_gpu=False; sc.cycles.max_bounces=2; sc.cycles.diffuse_bounces=0; sc.render.use_persistent_data=True
sc.render.resolution_x=sc.render.resolution_y=boy; sc.render.resolution_percentage=100; sc.render.image_settings.file_format='PNG'
sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; sc.view_settings.exposure=0
for l in [x for x in bpy.data.objects if x.type=='LIGHT']: bpy.data.objects.remove(l)
def isik(ad,konum,hedef,en,boyut,renk=(1,1,1)):
    L=bpy.data.lights.new(ad,'AREA'); L.energy=en; L.size=boyut; L.color=renk; ob=bpy.data.objects.new(ad,L); sc.collection.objects.link(ob); ob.location=konum; ob.rotation_euler=(Vector(hedef)-Vector(konum)).to_track_quat('-Z','Y').to_euler(); return ob
def renk(h): return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/3294.6 for i in(0,2,4))+(1,)
def rampa(nt,giris,dur):
    r=nt.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position,e[0].color=dur[0][0],dur[0][1]; e[1].position,e[1].color=dur[-1][0],dur[-1][1]
    for p_,c_ in dur[1:-1]: x_=e.new(p_); x_.color=c_
    nt.links.new(giris,r.inputs[0]); return r.outputs[0]
def malzeme(m,ana):
    nt=m.node_tree; s=nt.nodes.get('Principled BSDF'); s.inputs['Roughness'].default_value=float(__import__('os').environ.get('PURUZ','.50')); s.inputs['Specular IOR Level'].default_value=float(__import__('os').environ.get('PARLAK','.13'))
    if not ana: s.inputs['Base Color'].default_value=renk('b6b6b3'); return
    for sk in ('Base Color','Normal'):
        for l in list(s.inputs[sk].links): nt.links.remove(l)
    nt.links.new(s.outputs[0],nt.nodes['Material Output'].inputs[0])
    uvn=nt.nodes.new('ShaderNodeUVMap'); uvn.uv_map='Lif'; tx=nt.nodes.new('ShaderNodeTexImage'); tx.image=IM; tx.interpolation='Cubic'; nt.links.new(uvn.outputs[0],tx.inputs[0])
    sp=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(tx.outputs[0],sp.inputs[0]); L,An,Bo=sp.outputs
    ga=nt.nodes.new('ShaderNodeGamma'); ga.inputs[1].default_value=2.2; nt.links.new(L,ga.inputs[0]); nt.links.new(ga.outputs[0],s.inputs['Base Color'])
    bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.12; bu.inputs['Distance'].default_value=.002; nt.links.new(L,bu.inputs['Height']); b2=nt.nodes.new('ShaderNodeBump'); b2.inputs['Strength'].default_value=1.; b2.inputs['Distance'].default_value=float(__import__('os').environ.get('KABAR','.0031')); tk=nt.nodes.new('ShaderNodeTexImage'); tk.image=IK; tk.interpolation='Cubic'; nt.links.new(uvn.outputs[0],tk.inputs[0]); nt.links.new(tk.outputs[0],b2.inputs['Height']); nt.links.new(b2.outputs[0],bu.inputs['Normal']); nt.links.new(bu.outputs[0],s.inputs['Normal'])
malzeme(bpy.data.materials['AYK_Sema'],True); malzeme(bpy.data.materials['Porselen mat'],False)
MODLAR=[]
for ad_ in ('AYK_Sema','Porselen mat'):   # ikinci çizim: kas maskesi (R ana, G yardımcı, B çekirdek)
    nt=bpy.data.materials[ad_].node_tree; pr_=nt.nodes['Principled BSDF']; cik=nt.nodes['Material Output']; em=nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=(0,0,0,1); mx=nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=0
    if ad_=='AYK_Sema':
        tx=[n for n in nt.nodes if n.type=='TEX_IMAGE' and n.image==IM][0]; se=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(tx.outputs[0],se.inputs[0]); co=nt.nodes.new('ShaderNodeCombineColor'); nt.links.new(se.outputs[1],co.inputs[0]); nt.links.new(se.outputs[2],co.inputs[1]); nt.links.new(tx.outputs[1],co.inputs[2]); nt.links.new(co.outputs[0],em.inputs[0])
    nt.links.new(pr_.outputs[0],mx.inputs[1]); nt.links.new(em.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],cik.inputs[0]); MODLAR.append(mx)

W_=sc.world or bpy.data.worlds.new('W'); sc.world=W_; W_.use_nodes=True; W_.node_tree.nodes['Background'].inputs[0].default_value=(.0,.0,.0,1); W_.node_tree.nodes['Background'].inputs[1].default_value=.6
bpy.data.objects.remove(bpy.data.objects['Temas zemini'])
bpy.ops.mesh.primitive_plane_add(size=14,location=(0,0,0)); ze=bpy.context.object; zm=bpy.data.materials.new('Z'); zm.use_nodes=True; zs=zm.node_tree.nodes['Principled BSDF']; zs.inputs['Base Color'].default_value=(.034,.036,.039,1); zs.inputs['Roughness'].default_value=.55; ze.data.materials.append(zm)
zt=zm.node_tree; ko=zt.nodes.new('ShaderNodeTexCoord'); uz=zt.nodes.new('ShaderNodeVectorMath'); uz.operation='LENGTH'; zt.links.new(ko.outputs['Object'],uz.inputs[0])
rr=zt.nodes.new('ShaderNodeValToRGB'); rr.color_ramp.interpolation='EASE'; rr.color_ramp.elements[0].position=.0; rr.color_ramp.elements[0].color=(.040,.0415,.044,1); rr.color_ramp.elements[1].position=1; rr.color_ramp.elements[1].color=(0,0,0,1)
bo=zt.nodes.new('ShaderNodeMath'); bo.operation='DIVIDE'; bo.inputs[1].default_value=1.05; zt.links.new(uz.outputs['Value'],bo.inputs[0]); zt.links.new(bo.outputs[0],rr.inputs[0]); ao=zt.nodes.new('ShaderNodeAmbientOcclusion'); ao.samples=12; ao.inputs['Distance'].default_value=.16; zt.links.new(rr.outputs[0],ao.inputs['Color'])   # temas gölgesi: beden yere değdiği yerde zemin koyulaşır
us=zt.nodes.new('ShaderNodeMath'); us.operation='POWER'; us.inputs[1].default_value=1.7; zt.links.new(ao.outputs['AO'],us.inputs[0]); cz=zt.nodes.new('ShaderNodeVectorMath'); cz.operation='SCALE'; zt.links.new(rr.outputs[0],cz.inputs[0]); zt.links.new(us.outputs[0],cz.inputs['Scale']); zt.links.new(cz.outputs[0],zs.inputs['Base Color'])
zs.inputs['Specular IOR Level'].default_value=.0
cam=bpy.data.objects['Kamera']; sc.camera=cam; cam.data.lens=float(__import__('os').environ.get('LENS','82'))
KOL=lambda *a,**k:None
def kamera(ac,yuk=.95,uzak=4.6,hz=.88):
    r=math.radians(ac); p=Vector((math.sin(r)*uzak,-math.cos(r)*uzak,yuk)); p0=p; cam.location=p+Vector((0,-.07,0)); cam.rotation_euler=(Vector((0,-.05,hz))-p0).to_track_quat('-Z','Y').to_euler()
    for l in [x for x in bpy.data.objects if x.type=='LIGHT']: bpy.data.objects.remove(l)
    R=Matrix.Rotation(r,4,'Z'); f=lambda *v:tuple(R@Vector(v))
    isik('Ana',f(-1.6,-3.0,2.25),(0,0,.80),134,2.0); isik('Kenar1',f(2.2,1.6,2.2),(0,0,1.0),45,.9); isik('Kenar2',f(-2.3,1.5,1.7),(0,0,1.0),45,.9); isik('Dolgu',f(1.9,-2.5,.75),(0,0,.62),80,2.6)
