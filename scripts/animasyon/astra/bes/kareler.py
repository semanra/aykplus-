"""Yalnızca kayıtlı 5. tur hareketini tek tek PNG dosyalarına yaz."""
import bpy,os,sys,ctypes,struct,gc
from pathlib import Path
from mathutils import Vector
D=Path.cwd()
sys.path.insert(0,str(D/'scripts/animasyon'))
import ortak
s=bpy.context.scene
r=s.render
out=D/'build/animasyon/bes'
out.mkdir(exist_ok=True)
assert s.frame_start==0 and s.frame_end==83 and r.fps==24
assert bpy.data.objects['AYK_Govde'].modifiers[0].render_levels==1
r.resolution_percentage=100
r.resolution_x=r.resolution_y=720
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGB'
r.image_settings.color_depth='8'
r.image_settings.compression=15
r.use_persistent_data=False
r.use_overwrite=True
s.eevee.taa_render_samples=40
s.eevee.shadow_ray_count=6
s.eevee.shadow_step_count=8
s.camera.data.lens=77
for node in s.compositing_node_group.nodes:
    if node.type=='BLUR':node.inputs['Size'].default_value=(720/54,)*2
def bellek():
    a=(ctypes.c_ulonglong*8)()
    a[0]=64
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(a))
    return min(a[2],a[4])//1048576
def tam(path):
    if not path.is_file():return False
    with path.open('rb') as f:
        head=f.read(24)
        if len(head)<24 or struct.unpack('>II',head[16:])!=(720,720):return False
        f.seek(-8,2)
        return f.read()==b'IEND\xaeB\x60\x82'
def yazildi(scene,*args):
    free=bellek()
    if scene.frame_current%7==0:print('Disk',scene.frame_current,'Bos MiB',free,flush=True)
    if free<1450:
        print('Düşük bellek, diske yazılan kareler saklandı.',flush=True)
        os._exit(12)
bpy.app.handlers.render_write.append(yazildi)
bpy.context.preferences.filepaths.save_version=0
for ad,aci in [('capraz',35),('yan',90)]:
    ortak.kamera(aci,4.95,1.12,.905)
    s.camera.location+=Vector((0,-.135,0))
    r.filepath=str(out/(ad+'_'))
    if ad=='capraz':
        s.frame_set(0)
        bpy.ops.wm.save_as_mainfile(filepath=str(out/'squat.blend'),copy=True)
    def path(i):return out/f'{ad}_{i:04d}.png'
    f=0
    while f<84:
        if tam(path(f)):
            f+=1
            continue
        e=f
        while e<83 and e-f+1<42 and not tam(path(e+1)):e+=1
        s.frame_start=f
        s.frame_end=e
        print(ad,f,e,'Bos MiB',bellek(),flush=True)
        if bellek()<2100:raise MemoryError('Yetersiz boş bellek')
        # Blender PNG kipinde her kareyi bitirdiğinde diske yazar.
        bpy.ops.render.render(animation=True)
        assert all(tam(path(i)) for i in range(f,e+1))
        gc.collect()
        f=e+1
print('168 PNG tamam',flush=True)
