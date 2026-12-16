"""Beşinci tur için Blender kodlayıcı ve 84 karelik çözme sınaması."""
import sys,os,runpy,shutil
from pathlib import Path
D=Path.cwd()
K=D/'scripts/animasyon'
sys.path.insert(0,str(K))
from video import uret
os.environ['HAREKET']='bes'
if not os.getenv('KOD_HAZIR'):
    uret('bes')
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
runpy.run_path(str(K/'dogrula.py'),run_name='__main__')
for ad in ('yan','capraz'):
    shutil.copy2(D/f'build/animasyon/bes/squat_{ad}.mp4',D/'sonuc')
