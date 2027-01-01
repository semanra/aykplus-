"""isotur.py : 90/90 videosunun eşit adımlı iş dosyası (y/v7/is.json); -16..16. Yakınsak kareler: uçlar, yarımlar ve orta"""
import json
def o(i): f=i/16; t={-16:"-1.00",-8:"-0.50",0:"0.00",8:"0.50",16:"1.00"}.get(i,f"{f:.3f}"); return dict(npz=f"y/f7{'n' if i<=0 else 'p'}/o_{t}.npz",maske=f"m/o_{f:.3f}.npy",ad=f"{i+16:02d}")
json.dump(dict(ilk="y/f7n/o_-1.00.npz",bas="y/f7n/o_-1.00_bas.npz",kam=[0,15,4.1,.37],bo=[600,520],cik="y/v7",bar=None,kareler=[o(i) for i in range(-16,17)]),open("y/v7/is.json","w"))
