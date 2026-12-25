import bpy,sys,types,numpy as np
from pathlib import Path
A=str(Path(__file__).resolve().parents[1]/"astra")
sys.path.insert(0,A); src=open(A+"/squat.py",encoding="utf-8").read()
src=src.replace("rad(-8*t)","rad(-24*t)")
g={"__file__":A+"/squat.py","__name__":"sq"}; exec(compile(src,"squat","exec"),g)
rig=g["rig"]; g["temel"]()
P=np.linspace(0,1,17); out=[]; bones=[b.name for b in rig.data.bones]
R0=[b.matrix_local.inverted() for b in rig.data.bones]
for p in P:
    g["poz"](float(p)); bpy.context.view_layer.update()
    out.append([np.array(rig.pose.bones[n].matrix@R0[i]) for i,n in enumerate(bones)])
np.savez(sys.argv[-1],P=P,M=np.array(out)); print("X> tamam",np.array(out).shape)
