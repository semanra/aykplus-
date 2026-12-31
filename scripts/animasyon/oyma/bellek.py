# python bellek.py -> boş bellek GB ; python bellek.py izle DURDOSYASI -> en düşük boş bellek
import ctypes as C,sys,time,os
class M(C.Structure): _fields_=[("n",C.c_ulong),("yuk",C.c_ulong)]+[(k,C.c_ulonglong) for k in("top","bos","st","sb","vt","vb","x")]
def b(): m=M(); m.n=C.sizeof(M); C.windll.kernel32.GlobalMemoryStatusEx(C.byref(m)); return m.bos/2**30,m.sb/2**30
if len(sys.argv)<2: print("%.1f"%b()[0])
else:
    lo=(99,99); t=time.time()
    while not os.path.exists(sys.argv[2]) and time.time()-t<550: x=b(); lo=(min(lo[0],x[0]),min(lo[1],x[1])); time.sleep(.5)
    print("en az boş bellek %.1f GB, ayrılabilir %.1f GB"%lo)
