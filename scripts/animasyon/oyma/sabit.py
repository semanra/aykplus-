"""Tek Blender, her çağrı yalnız belirtilen sabit açılar için."""
import numpy as np, subprocess,os,sys,time,shlex
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
out=root/'kontrol'
out.mkdir(exist_ok=True)
env=dict(os.environ,ORNEK='20',KATMAN=str(root/'v_t_katman.npz'))
env.update(dict(i.split('=',1) for i in shlex.split(Path('son_ayar.sh').read_text())[1:]))
def blender(label,script,args,**kw):
    while 'blender.exe' in subprocess.check_output(['tasklist','/FI','IMAGENAME eq blender.exe','/FO','CSV','/NH']).decode(errors='ignore').lower():
        print('Blender bekleniyor',flush=True)
        time.sleep(8)
    print(label,flush=True)
    with open(out/(label+'.log'),'w') as log:
        subprocess.run([r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe','-b','--factory-startup','--python-exit-code','1','-P',script,'--',*args],stdout=log,stderr=subprocess.STDOUT,check=True,env={**env,**kw})
def gor(body,head,views,h='v_t_h.npy',floor=None):
    for v in views:
        w,y=map(int,v.split('=')[-1].split('x'))
        assert w<=1600 and y<=900
    opt={'BAS':str(root/head)}
    if floor is not None:opt['ZEMIN']=str(floor)
    blender(views[0].split('=')[0],'cok.py',[root/'B_din.npz',root/body,root/h,out,*views],**opt)
if __name__=='__main__':
    for k in sys.argv[1:]:
        if k in ('3','4'):
            kam='k6:%.2f:%.5f:%.4f:%.4f'%tuple(np.load('p12.npz')['kam'])
            gor('v_otur.npz','bas_poz'+k+'.npz',[f'on{k}={kam}=arka7=1280x720',f'cap{k}=40:6:.94:.895:-.074=arka7=640x640',f'yan{k}=90:4:.94:.895:-.074=arka7=640x640'],floor=.017)
        if k in ('b','c'):
            gor('D_0.npz','bas_ayak4.npz',[f'arka{k}=180:3:1.22:.101:.035=arka7=960x500',f'dis{k}=138:4:1.32:.108:.005=arka7=960x500'],'v_t_h.npy' if k=='b' else 'kontrol/ayak_h.npy')
