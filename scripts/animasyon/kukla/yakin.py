import importlib,sys; from kukla import *; from PIL import Image
m=importlib.import_module(sys.argv[1]); x0,x1,y0,y1=map(int,sys.argv[2:6]); ts=[float(x) for x in sys.argv[6].split(',')]
m.akis_hazirla((576*m.k,512*m.k)); Image.fromarray(np.hstack([m.zemin(m.kare(t,t))[y0:y1,x0:x1] for t in ts])).resize((int((x1-x0)*len(ts)*1.3),int((y1-y0)*1.3)),Image.LANCZOS).save('yakin.png')
