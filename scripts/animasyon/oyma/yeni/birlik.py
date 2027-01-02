"""birlik.py OUT NO.. : önizlemelerin özetini yan yana koyar (çizim + 3 poz x 3 görünüş)"""
import sys; from PIL import Image
I=[Image.open(f"g/on_{n}.png").convert("RGB") for n in sys.argv[2:]]; I=[i.resize((1000,round(i.height*1000/i.width)),3) for i in I]; S=Image.new("RGB",(1000*len(I)+10*(len(I)-1),max(i.height for i in I)),(0,0,0)); [S.paste(i,(k*1010,0)) for k,i in enumerate(I)]; S.save(sys.argv[1])
