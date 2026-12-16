"""Teslimdeki alt bölümleme düzeyi, anahtarlar ve geometri."""
from pathlib import Path
import sys,numpy as np,bpy
sys.path.insert(0,str(Path.cwd()/'scripts/animasyon'))
import kontrol
b=kontrol.b
assert b.modifiers[0].render_levels==1
assert [m.type for m in b.modifiers]==['SUBSURF','DISPLACE','ARMATURE']
for m in b.modifiers:m.show_viewport=True
kontrol.tara(1,range(84))
A=np.loadtxt('sonuc/hareket_olcum.csv',delimiter=';',skiprows=1)
B=np.loadtxt('onceki_sonuc/hareket_olcum.csv',delimiter=';',skiprows=1)
print('Ölçüm farkları',np.max(abs(A-B),axis=0))
print('Min',A.min(0),'Maks',A.max(0))
assert A.shape==(84,15) and np.max(abs(A-B))<.01
