KLS=__import__('os').path.dirname(a[0]) or '.'
TB=np.load(KLS+'/tb2.npy'); T_=TB.shape[0]; q_=np.ones((T_,T_,4),'f'); q_[...]=TB; IM=bpy.data.images.new('tb',T_,T_,float_buffer=True,alpha=True); IM.alpha_mode='CHANNEL_PACKED'; IM.colorspace_settings.name='Non-Color'; IM.pixels.foreach_set(q_.ravel()); IM.update()
MOR=__import__('os').environ.get('MOR'); KM=[m for m in o.modifiers if m.type=='DISPLACE']; [o.modifiers.remove(m) for m in KM]
sc.render.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type=__import__('os').environ.get('CIH','CUDA'); pr.get_devices()
for dv in pr.devices: dv.use=(dv.type=='CUDA')
sc.cycles.device=__import__('os').environ.get('AYGIT','GPU'); sc.render.threads_mode='FIXED' if sc.cycles.device=='CPU' else 'AUTO'; sc.render.threads=9; sc.cycles.samples=orn; sc.cycles.use_denoising=True; sc.cycles.denoiser='OPENIMAGEDENOISE'; sc.cycles.denoising_use_gpu=False; sc.cycles.max_bounces=2; sc.cycles.diffuse_bounces=0; sc.render.use_persistent_data=True
sc.render.resolution_x=sc.render.resolution_y=boy; sc.render.resolution_percentage=100; sc.render.image_settings.file_format='PNG'
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=0
for l in [x for x in bpy.data.objects if x.type=='LIGHT']: bpy.data.objects.remove(l)
def isik(ad,konum,hedef,en,boyut,renk=(1,1,1)):
    L=bpy.data.lights.new(ad,'AREA'); L.energy=en; L.size=boyut; L.color=renk; ob=bpy.data.objects.new(ad,L); sc.collection.objects.link(ob); ob.location=konum; ob.rotation_euler=(Vector(hedef)-Vector(konum)).to_track_quat('-Z','Y').to_euler(); return ob
def renk(h): return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/3294.6 for i in(0,2,4))+(1,)
def rampa(nt,giris,dur):
    r=nt.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position,e[0].color=dur[0][0],dur[0][1]; e[1].position,e[1].color=dur[-1][0],dur[-1][1]
    for p_,c_ in dur[1:-1]: x_=e.new(p_); x_.color=c_
    nt.links.new(giris,r.inputs[0]); return r.outputs[0]
def malzeme(m,ana):
    nt=m.node_tree; s=nt.nodes.get('Principled BSDF'); s.inputs['Roughness'].default_value=.5; s.inputs['Specular IOR Level'].default_value=.32
    if not ana: s.inputs['Base Color'].default_value=renk('8b8e92'); return
    for sk in ('Base Color','Normal'):
        for l in list(s.inputs[sk].links): nt.links.remove(l)
    nt.links.new(s.outputs[0],nt.nodes['Material Output'].inputs[0])
    uvn=nt.nodes.new('ShaderNodeUVMap'); uvn.uv_map='Lif'; tx=nt.nodes.new('ShaderNodeTexImage'); tx.image=IM; tx.interpolation='Cubic'; nt.links.new(uvn.outputs[0],tx.inputs[0])
    sp=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(tx.outputs[0],sp.inputs[0]); L,An,Bo=sp.outputs
    gri=rampa(nt,L,[(.22,renk('0c0d0f')),(.42,renk('34373a')),(.60,renk('63666a')),(.78,renk('a6a9ac')),(.95,renk('e4e6e7'))])
    P=(['0e0320','340c74','6420c4','8a45f2','cba8ff'] if MOR else ['010f0e','035048','05978a','0cc2b1','6cebdd']); P2=(['14062a','452080','7440bd','b08be0','e6d9fa'] if MOR else ['031716','095a53','128d82','3cc0b3','b4efe7'])
    kon=(.22,.42,.60,.78,.95); par=rampa(nt,L,list(zip(kon,map(renk,P)))); yar=rampa(nt,L,list(zip(kon,map(renk,P2))))
    def kar(f,a_,b_):
        x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; nt.links.new(f,x.inputs[0]); nt.links.new(a_,x.inputs[6]); nt.links.new(b_,x.inputs[7]); return x.outputs[2]
    son=kar(An,kar(Bo,gri,yar),par); nt.links.new(son,s.inputs['Base Color'])
    # içten ışıma: ana kas
    ca=nt.nodes.new('ShaderNodeMath'); ca.operation='MULTIPLY'; nt.links.new(An,ca.inputs[0]); ca.inputs[1].default_value=float(__import__('os').environ.get('ISI','.32')); s.inputs['Emission Color'].default_value=renk('7a2cff' if MOR else '00c9b4'); nt.links.new(ca.outputs[0],s.inputs['Emission Strength'])
    bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.55; bu.inputs['Distance'].default_value=.004; nt.links.new(L,bu.inputs['Height']); b2=nt.nodes.new('ShaderNodeBump'); b2.inputs['Strength'].default_value=.6; b2.inputs['Distance'].default_value=.010; nt.links.new(tx.outputs[1],b2.inputs['Height']); nt.links.new(b2.outputs[0],bu.inputs['Normal']); nt.links.new(bu.outputs[0],s.inputs['Normal'])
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
    r=math.radians(ac); p=Vector((math.sin(r)*uzak,-math.cos(r)*uzak,yuk)); p0=p; cam.location=p+Vector((0,-.07,0)); cam.rotation_euler=(Vector((0,-.05,hz))-p0).to_track_quat('-Z','Y').to_euler()
    for l in [x for x in bpy.data.objects if x.type=='LIGHT']: bpy.data.objects.remove(l)
    R=Matrix.Rotation(r,4,'Z'); f=lambda *v:tuple(R@Vector(v))
    isik('Ana',f(-1.7,-2.3,3.0),(0,0,.95),230,1.0); isik('Kenar1',f(2.2,1.6,2.2),(0,0,1.0),100,.7); isik('Kenar2',f(-2.3,1.5,1.7),(0,0,1.0),110,.7); isik('Dolgu',f(1.9,-2.4,1.1),(0,0,.8),16,2.2)
