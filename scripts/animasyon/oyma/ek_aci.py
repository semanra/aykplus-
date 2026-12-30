"""İkinci duruşun ilerideki sol dizi için uyluğun örtmediği iki yan açı."""
from sabit import *
from karsilastir import *
v=['solb=155:-13:1.66:.372:-.413:.199=arka7=600x480',
   'sold=147:-35:1.15:.550:-.374:.349=arka7=600x480',
   'solic=-56:19:1.18:.550:-.374:.349=arka7=600x480']
if '--pafta' not in sys.argv:
    blender('solb',str(out/'acilar.py'),[root/'B_din.npz',root/'ara2.npz',root/'v_t_h.npy',out,*v],BAS=str(root/'bas_ara2.npz'),ZEMIN='.0009')
sheet(1528,882)
for j,(p,n) in enumerate([('baldir','Baldır'),('diz','Diz arkası'),('kasik','Kasık')]):
    x=12+505*j
    label(x+247,31,n,21,True)
    for side in range(2):
        file=f'{p}2_{side}.png'
        if side==0 and j<2:file=['solb.png','solic.png'][j]
        put(d/file,(x,58+410*side),(494,395))
import karsilastir as page
page.im.save('son/ara2_detay.png')
