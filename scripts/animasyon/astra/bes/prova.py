"""Duruş ve hareket kontrolleri. Aynı Blender örneğinde devam et."""
from pathlib import Path
import sys,os,bpy,runpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
os.environ['TUR']='sabit'
from sabit import sabit,T
sabit()
bpy.ops.wm.open_mainfile(filepath=str(T/'taban.blend'))
for n in ('sahne','squat','kontrol','sabit','olcum'):sys.modules.pop(n,None)
os.environ['TUR']='deneme'
os.environ['TAM']='1'
runpy.run_path(str(Path(__file__).with_name('sahne.py')),run_name='__main__')
