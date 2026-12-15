"""Blender'ın yerleşik FFmpeg kodlayıcısı ile H.264 • sessiz MP4."""
import bpy,struct,os,shutil
from pathlib import Path
KOK=Path(__file__).resolve().parents[2]
def denetle(path,boy):
    buf=path.read_bytes()
    def u32(tag,n=0):
        return struct.unpack_from('>I',buf,buf.index(tag)+4+n)[0]
    n=u32(b'stsz',8)
    zaman=u32(b'mdhd',12)
    sure=u32(b'mdhd',16)
    i=buf.index(b'avcC')+4
    k=i+9
    # AVCDecoderConfigurationRecord ilk SPS (profil kısıtları sonrası Exp-Golomb)
    bits=''.join(format(v,'08b') for v in buf[k+3:k+12])
    def ue():
        nonlocal bits
        z=bits.index('1')
        val=int(bits[:2*z+1],2)-1
        bits=bits[2*z+1:]
        return val
    ue()
    chroma=ue() if buf[i+1]>=100 else 1
    w,h=struct.unpack_from('>HH',buf,buf.index(b'avc1',buf.index(b'stsd'))+28)
    print(path.name,w,h,'kare',n,'sure',sure/zaman,'fps',n*zaman/sure,'AVC',buf[i+1],'chroma_idc',chroma,flush=True)
    assert w==h==boy and n==84 and 24*sure==n*zaman and chroma==1
def dongu(path):
    # Bağımsız IDR karelerinin kalite katsayısı değişebilir. Son örneği de
    # ilk kodlanmış örnekle eşleştir. Ses ve diğer paketler bulunmamalı.
    b=bytearray(path.read_bytes())
    read=lambda k:struct.unpack_from('>I',b,k)[0]
    atom=0;boxes={}
    while atom<len(b):
        size=read(atom)
        assert size>=8
        boxes[bytes(b[atom+4:atom+8])]=atom
        atom+=size
    m=boxes[b'mdat'];h=boxes[b'moov']
    assert h==m+read(m) and b.count(b'trak',h)==1 and b'stss' not in b[h:]
    t=b.index(b'stsz',h)
    c=b.index(b'stco',h)
    assert read(c+8)==1 and read(c+12)==m+8 and read(t+8)==0 and read(t+12)==84
    sizes=struct.unpack_from('>84I',b,t+16)
    assert sum(sizes)==read(m)-8
    first=bytes(b[m+8:m+8+sizes[0]])
    assert (b[h-sizes[-1]+4]&31)==5
    struct.pack_into('>I',b,t+16+83*4,len(first))
    struct.pack_into('>I',b,m,read(m)+len(first)-sizes[-1])
    b[h-sizes[-1]:h]=first
    path.write_bytes(b)
def uret(tur='final'):
    D=KOK/'build/animasyon'/tur
    out=KOK/'sonuc' if tur=='final' else D
    for ad in ['capraz','yan']:
        files=[D/f'{ad}_{f:04d}.png' for f in range(84)]
        assert all(f.is_file() for f in files)
        boy=struct.unpack_from('>I',files[0].read_bytes(),16)[0]
        # İlk ve son poz ile nabız aynı. Örnekleme gürültüsü de birebir eşleşsin.
        if files[-1].read_bytes()!=files[0].read_bytes():shutil.copyfile(files[0],files[-1])
        sc=bpy.context.scene
        sc.sequence_editor_clear()
        seq=sc.sequence_editor_create()
        strip=seq.strips.new_image('Squat '+ad,str(files[0]),1,1)
        for f in files[1:]:strip.elements.append(f.name)
        strip.frame_final_duration=len(files)
        sc.frame_start=1;sc.frame_end=84;sc.frame_set(1)
        r=sc.render
        r.fps=24;r.fps_base=1
        r.resolution_x=r.resolution_y=boy;r.resolution_percentage=100
        r.dither_intensity=0
        sc.view_settings.view_transform='Standard'
        sc.view_settings.look='None';sc.view_settings.exposure=0
        r.use_sequencer=True;r.use_compositing=False
        r.image_settings.media_type='VIDEO'
        r.image_settings.file_format='FFMPEG'
        r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264'
        r.ffmpeg.constant_rate_factor='PERC_LOSSLESS'
        r.ffmpeg.ffmpeg_preset='GOOD'
        r.ffmpeg.gopsize=1
        r.ffmpeg.use_max_b_frames=False
        r.ffmpeg.audio_codec='NONE'
        r.image_settings.color_mode='RGB'
        r.image_settings.color_depth='8'
        r.use_file_extension=True
        r.filepath=str(D/f'kod_{ad}_')
        bpy.ops.render.render(animation=True)
        path=max(D.glob(f'kod_{ad}_*.mp4'),key=lambda x:x.stat().st_mtime)
        dongu(path)
        denetle(path,boy)
        path.replace(out/f'squat_{ad}.mp4')
if __name__=='__main__':uret(os.environ.get('HAREKET','final'))