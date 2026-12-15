"""Çıktıdaki iki MP4'ü yeniden açıp kareleri ve döngüyü ölç."""
import bpy,numpy as np,csv,os
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from video import denetle
KOK=Path(__file__).resolve().parents[2]
tur=os.getenv('HAREKET','final')
T=KOK/'build/animasyon'/tur
out=KOK/'sonuc' if tur=='final' else T
sc=bpy.context.scene
r=sc.render
r.fps=24;r.fps_base=1
r.resolution_percentage=100
sc.view_settings.view_transform='Standard'
r.image_settings.file_format='PNG';r.image_settings.compression=5
r.image_settings.color_mode='RGB';r.dither_intensity=0
def oku(path):
    im=bpy.data.images.load(str(path),check_existing=False)
    im.colorspace_settings.name='Non-Color'
    x,y=im.size
    q=np.empty(x*y*4,'f')
    im.pixels.foreach_get(q)
    bpy.data.images.remove(im)
    return q.reshape(y,x,4)[::-1,:,:3].copy()*255
for ad in ['capraz','yan']:
    path=out/f'squat_{ad}.mp4'
    sc.sequence_editor_clear()
    seq=sc.sequence_editor_create()
    strip=seq.strips.new_movie('video',str(path),1,1)
    w=strip.elements[0].orig_width
    assert strip.frame_duration==84 and strip.fps==24
    denetle(path,w)
    r.resolution_x=r.resolution_y=w
    sc.frame_start=1;sc.frame_end=84
    fark=[];mesafe=[];yuk=[];adim=[]
    for f in range(84):
        sc.frame_set(f+1)
        png=T/f'kontrol_{ad}_{f if f in (0,25,46,63,83) else "ara"}.png'
        r.filepath=str(png)
        bpy.ops.render.render(write_still=True)
        a=oku(png);b=oku(T/f'{ad}_{f:04d}.png')
        if f==0:ilk=a
        else:adim.append(abs(a-once).mean())
        once=a
        y,x=np.where(a.max(2)>60)
        yuk.append((max(y)-min(y)+1)/w)
        mesafe.append(min(x.min(),y.min(),w-1-x.max(),w-1-y.max()))
        fark.append(abs(a-b).mean())
    print(ad,'ortalama mutlak fark',np.mean(fark),'en buyuk kare MAE',max(fark),
        'dongu MAE',abs(a-ilk).mean(),'dongu max',abs(a-ilk).max(),
        'ayakta boy',yuk[0],'min kenar px',min(mesafe),'en buyuk hareket',max(adim),flush=True)
    assert max(fark)<3 and min(mesafe)>6 and max(adim)>1 and np.array_equal(a,ilk)
row=np.loadtxt(KOK/'sonuc/hareket_olcum.csv',skiprows=1,delimiter=';')
print('Kareler',row.shape,'min',row.min(0),'max',row.max(0))
assert len(row)==84 and np.allclose(row[0,2:],row[-1,2:],atol=.001)
assert row[:,2].min()>410 and abs(row[:,3:5]).max()<.1 and row[:,7:10].max()<.1
assert np.diff(row[:46,2]).min()>-.02 and np.diff(row[46:,2]).max()<.02