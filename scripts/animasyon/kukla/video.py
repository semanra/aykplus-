import importlib,sys; from kukla import *; from PIL import Image
m=importlib.import_module(sys.argv[1]); ad=sys.argv[1]
if hasattr(m,'akis_hazirla'): m.akis_hazirla((576*m.k,512*m.k))
FPS=30; ease=lambda u:u*u*u*(u*(6*u-15)+10)
N=36; kar=[m.zemin(m.kare(ease(i/N),ease(i/N))) for i in range(N+1)]
sira=[0]*12+list(range(N+1))+[N]*10+list(range(N,-1,-1))
h,w=kar[0].shape[:2]
def yaz(cc,uz):
    v=cv2.VideoWriter(f'{ad}{uz}',cv2.VideoWriter_fourcc(*cc),FPS,(w,h)); ok=v.isOpened()
    if ok:
        for _ in range(3):
            for i in sira: v.write(kar[i][...,::-1])
    v.release(); return ok
for cc in ('avc1','mp4v'):
    if yaz(cc,'.mp4'): print('codec',cc); break
Image.fromarray(np.hstack([kar[i][:, 340:800] for i in (13,16,18,20,23)])).save(ad+'_orta.png')
# kare kare sıçrama ölçüsü
print('en büyük kareler arası fark',max(float(np.abs(kar[i+1].astype(int)-kar[i]).mean()) for i in range(N)))
