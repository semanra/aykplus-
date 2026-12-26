# kafa boyası: yandan boyanmış resim iki yandan simetrik yansıtılır (bas, bas0 hazır, bas_sekil uygulanmış olmalı)
import os as _o
_m2=bas.data; _uv=_m2.uv_layers.new(name='Yan'); _P=np.array([(bas0@v.co)[:] for v in _m2.vertices]); _li=np.empty(len(_m2.loops),int); _m2.loops.foreach_get('vertex_index',_li)
_q=_P[_li]; _u=np.stack([.5+(_q[:,1]+.02)/.52*1.5,.5+(_q[:,2]-1.66)/.52],-1); _uv.data.foreach_set('uv',_u.astype('f').ravel()); _m2.update()
if _o.environ.get('BASKAYIT'): _m2.calc_loop_triangles(); np.savez(_o.environ['BASKAYIT'],P=_P,T=np.array([t.vertices[:] for t in _m2.loop_triangles]))
if _o.path.exists(KLS+'/bas_yan.png'):
    _im=bpy.data.images.load(KLS+'/bas_yan.png'); _im.colorspace_settings.name='Non-Color'
    for _s in bas.material_slots:
        _n=_s.material.node_tree; _uvn=_n.nodes.new('ShaderNodeUVMap'); _uvn.uv_map='Yan'; _t=_n.nodes.new('ShaderNodeTexImage'); _t.image=_im; _t.interpolation='Cubic'; _n.links.new(_uvn.outputs[0],_t.inputs[0]); _g2=_n.nodes.new('ShaderNodeGamma'); _g2.inputs[1].default_value=2.2; _n.links.new(_t.outputs[0],_g2.inputs[0]); _n.links.new(_g2.outputs[0],_n.nodes['Principled BSDF'].inputs['Base Color'])
