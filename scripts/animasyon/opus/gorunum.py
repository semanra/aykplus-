KLS=__import__('os').path.dirname(a[0]) or '.'
for im_ in bpy.data.images:
    for ad_ in('form','normal','ufuk'):
        if 'tx_'+ad_ in im_.name:
            z_=np.load(KLS+f'/tz_{ad_}.npy'); q_=np.ones(z_.shape[:2]+(4,),'f'); q_[...,:3]=z_; im_.pixels.foreach_set(q_.ravel()); im_.update()
# kas vurgusu: köşe verisi, yüzey boyunca yumuşatılmış
MOR=__import__('os').environ.get('MOR'); VURGU={5:1.,12:.75} if MOR else {4:1.,5:.72,12:.30}; vk=np.empty(len(o.data.vertices)); o.data.attributes['kas_no'].data.foreach_get('value',vk)
vv=np.zeros(len(vk)); [vv.__setitem__(vk==k_,g_) for k_,g_ in VURGU.items()]
zz=np.empty(len(vk)*3,'f'); o.data.vertices.foreach_get('co',zz) if 'V0' not in d else None; zz=(d['V0'] if 'V0' in d else zz.reshape(-1,3))[:,2]; vv=vv*np.clip((zz-.595)/.03,0,1)
kn=np.empty(len(o.data.edges)*2,'i'); o.data.edges.foreach_get('vertices',kn); kn=kn.reshape(-1,2); de=np.bincount(kn.ravel(),minlength=len(vv))
for _ in range(5): t_=np.bincount(kn[:,0],vv[kn[:,1]],len(vv))+np.bincount(kn[:,1],vv[kn[:,0]],len(vv)); vv=.4*vv+.6*t_/np.maximum(de,1)
at=o.data.attributes.new('ayk_vurgu','FLOAT','POINT'); at.data.foreach_set('value',vv.astype('f'))
sc.render.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type=__import__('os').environ.get('CIH','CUDA'); pr.get_devices()
for dv in pr.devices: dv.use=(dv.type=='CUDA')
sc.cycles.device=__import__('os').environ.get('AYGIT','GPU'); sc.render.threads_mode='FIXED' if sc.cycles.device=='CPU' else 'AUTO'; sc.render.threads=9; sc.cycles.samples=orn; sc.cycles.use_denoising=True; sc.cycles.denoiser='OPENIMAGEDENOISE'; sc.cycles.denoising_use_gpu=False; sc.cycles.max_bounces=4; sc.render.use_persistent_data=True
sc.render.resolution_x=sc.render.resolution_y=boy; sc.render.resolution_percentage=100; sc.render.image_settings.file_format='PNG'
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=0
for l in [x for x in bpy.data.objects if x.type=='LIGHT']: bpy.data.objects.remove(l)
def isik(ad,konum,hedef,en,boyut,renk=(1,1,1)):
    L=bpy.data.lights.new(ad,'AREA'); L.energy=en; L.size=boyut; L.color=renk; ob=bpy.data.objects.new(ad,L); sc.collection.objects.link(ob); ob.location=konum; ob.rotation_euler=(Vector(hedef)-Vector(konum)).to_track_quat('-Z','Y').to_euler(); return ob
def malzeme(m,ana):
    nt=m.node_tree; s=nt.nodes.get('Principled BSDF'); s.inputs['Roughness'].default_value=.48; s.inputs['Specular IOR Level'].default_value=.38
    if ana:
        nt.links.new(s.outputs[0],nt.nodes['Material Output'].inputs[0])
        ku=[n for n in nt.nodes if n.type=='TEX_IMAGE' and 'ufuk' in n.image.name][0]
        r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.45; r.color_ramp.elements[0].color=(.012,.0125,.013,1); r.color_ramp.elements[1].position=1.; r.color_ramp.elements[1].color=(.17,.173,.178,1)
        nt.links.new(ku.outputs[0],r.inputs[0])
        et=[n for n in nt.nodes if n.type=='TEX_IMAGE' and 'etkin' in n.image.name][0]
        for l in list(s.inputs['Base Color'].links): nt.links.remove(l)
        mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MIX'
        carp=nt.nodes.new('ShaderNodeMix'); carp.data_type='RGBA'; carp.blend_type='MULTIPLY'; carp.inputs[0].default_value=1
        nt.links.new(r.outputs[0],mx.inputs[6]); gm=nt.nodes.new('ShaderNodeMapRange'); gm.interpolation_type='SMOOTHSTEP'; gm.inputs[1].default_value=.05; gm.inputs[2].default_value=.85; an=nt.nodes.new('ShaderNodeAttribute'); an.attribute_name='ayk_vurgu'; nt.links.new(an.outputs['Fac'],gm.inputs[0]); nt.links.new(gm.outputs[0],mx.inputs[0])
        r2=nt.nodes.new('ShaderNodeValToRGB'); r2.color_ramp.elements[0].position=.45; r2.color_ramp.elements[0].color=(.03,.004,.10,1) if MOR else (.0,.05,.045,1); r2.color_ramp.elements[1].color=(.31,.055,.68,1) if MOR else (.006,.36,.31,1); nt.links.new(ku.outputs[0],r2.inputs[0]); nt.links.new(r2.outputs[0],mx.inputs[7])
        nt.links.new(mx.outputs[2],s.inputs['Base Color'])
        nt.nodes['Normal Map'].inputs['Strength'].default_value=1.9
    else: s.inputs['Base Color'].default_value=(.17,.173,.178,1)
malzeme(bpy.data.materials['AYK_Sema'],True); malzeme(bpy.data.materials['Porselen mat'],False)
W_=sc.world or bpy.data.worlds.new('W'); sc.world=W_; W_.use_nodes=True; W_.node_tree.nodes['Background'].inputs[0].default_value=(.0,.0,.0,1); W_.node_tree.nodes['Background'].inputs[1].default_value=.6
bpy.data.objects.remove(bpy.data.objects['Temas zemini'])
bpy.ops.mesh.primitive_plane_add(size=14,location=(0,0,0)); ze=bpy.context.object; zm=bpy.data.materials.new('Z'); zm.use_nodes=True; zs=zm.node_tree.nodes['Principled BSDF']; zs.inputs['Base Color'].default_value=(.012,.013,.015,1); zs.inputs['Roughness'].default_value=.55; ze.data.materials.append(zm)
zt=zm.node_tree; ko=zt.nodes.new('ShaderNodeTexCoord'); uz=zt.nodes.new('ShaderNodeVectorMath'); uz.operation='LENGTH'; zt.links.new(ko.outputs['Object'],uz.inputs[0])
rr=zt.nodes.new('ShaderNodeValToRGB'); rr.color_ramp.interpolation='EASE'; rr.color_ramp.elements[0].position=.0; rr.color_ramp.elements[0].color=(.03,.031,.034,1); rr.color_ramp.elements[1].position=1; rr.color_ramp.elements[1].color=(0,0,0,1)
bo=zt.nodes.new('ShaderNodeMath'); bo.operation='DIVIDE'; bo.inputs[1].default_value=1.7; zt.links.new(uz.outputs['Value'],bo.inputs[0]); zt.links.new(bo.outputs[0],rr.inputs[0]); zt.links.new(rr.outputs[0],zs.inputs['Base Color'])
zs.inputs['Specular IOR Level'].default_value=.0
cam=bpy.data.objects['Kamera']; sc.camera=cam; cam.data.lens=82
KOL=lambda *a,**k:None
def kamera(ac,yuk=.95,uzak=4.6,hz=.88):
    r=math.radians(ac); p=Vector((math.sin(r)*uzak,-math.cos(r)*uzak,yuk)); cam.location=p; cam.rotation_euler=(Vector((0,-.05,hz))-p).to_track_quat('-Z','Y').to_euler()
    for l in [x for x in bpy.data.objects if x.type=='LIGHT']: bpy.data.objects.remove(l)
    R=Matrix.Rotation(r,4,'Z'); f=lambda *v:tuple(R@Vector(v))
    isik('Ana',f(-1.7,-2.3,3.0),(0,0,.95),230,1.0); isik('Kenar1',f(2.2,1.6,2.2),(0,0,1.0),150,.7); isik('Kenar2',f(-2.3,1.5,1.7),(0,0,1.0),110,.7); isik('Dolgu',f(1.9,-2.4,1.1),(0,0,.8),16,2.2)
