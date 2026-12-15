"""Her iki gerçek kameradan tam zamanlı çekim."""
from pathlib import Path
from mathutils import Vector
import bpy,os,sys
KL=Path(__file__).resolve().parent
sys.path.insert(0,str(KL))
import ortak,squat
def uret():
    sc=bpy.context.scene
    b=squat.body
    kok=KL.parents[1]
    tur=os.environ.get('HAREKET','final')
    D=kok/'build/animasyon'/tur
    D.mkdir(exist_ok=True,parents=True)
    sc.render.resolution_x=sc.render.resolution_y=int(os.getenv('BOY','320'))
    sc.eevee.taa_render_samples=int(os.getenv('ORNEK','3'))
    sc.eevee.shadow_ray_count=3 if tur!='final' else 6
    sc.eevee.shadow_step_count=8
    sc.render.image_settings.compression=15
    bpy.data.objects['Temas zemini'].hide_render=False
    bpy.data.objects['Temas zemini'].location.z=.00025
    b.modifiers[0].render_levels=1
    b.modifiers[0].levels=b.modifiers[0].render_levels
    for node in sc.compositing_node_group.nodes:
        if node.type=='BLUR':node.inputs['Size'].default_value=(sc.render.resolution_x/54,)*2
    sc.frame_set(0)
    squat.animasyon()
    sc.frame_set(0)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.file.pack_all()
    sc.camera.data.lens=77
    sc.render.use_overwrite=True
    boy=sc.render.resolution_x
    ornek=sc.eevee.taa_render_samples
    isler=[(D,boy,ornek)]
    if tur=='final':
        isler.insert(0,(D.parent/'prova',384,10))
    for klasor,coz,say in isler:
        klasor.mkdir(exist_ok=True)
        sc.render.resolution_x=sc.render.resolution_y=coz
        sc.eevee.taa_render_samples=say
        sc.eevee.shadow_ray_count=6 if coz>=720 else 3
        for node in sc.compositing_node_group.nodes:
            if node.type=='BLUR':node.inputs['Size'].default_value=(coz/54,)*2
        for ad,aci in [('capraz',35),('yan',90)]:
            ortak.kamera(aci,4.95,1.12,.905)
            sc.camera.location+=Vector((0,-.135,0))
            sc.render.filepath=str(klasor/(ad+'_'))
            if ad=='capraz' and klasor==D:
                sc.frame_set(0)
                bpy.ops.wm.save_as_mainfile(filepath=str(D/'squat.blend'))
            bpy.ops.render.render(animation=True)
if __name__=='__main__':uret()