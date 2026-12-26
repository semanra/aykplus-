import bpy,sys,os,numpy as np
A="C:/Users/aykaraali/Desktop/Project AYK+/AYK-Plus-v12-yedek/scripts/animasyon/astra"
a=sys.argv[sys.argv.index("--")+1:]; G_=np.load(a[0],allow_pickle=True); gb=[str(x) for x in G_['bones']]; gh=G_['head']; NP=int(a[1]); EG=float(a[2]); UY=float(a[3]); KV=float(a[4]); BEL=float(a[5]); cik=a[6]
rig=bpy.data.objects['AYK_Iskelet']; bpy.context.view_layer.objects.active=rig; rig.hide_set(False); rig.hide_viewport=False
bpy.ops.object.mode_set(mode='EDIT')
for s,sg in(("L",1),("R",-1)):
    for k_,t_ in(("upperleg01.",None),("lowerleg01.","upperleg02.")):
        e=rig.data.edit_bones[k_+s]; e.use_connect=False; e.head=gh[gb.index(k_+s)].tolist()
        if t_: rig.data.edit_bones[t_+s].tail=gh[gb.index(k_+s)].tolist()
bpy.ops.object.mode_set(mode='OBJECT')
sys.path.insert(0,A); src=open(A+"/squat.py",encoding="utf-8").read()
for x,y in(("rad(-8*t)","rad(-24*t)"),("lean=rad(38*t",f"lean=rad({EG}*t"),("rad(2+83.5*p)",f"femur0+rad({UY}*p)"),("rad(1+30*(",f"rad(1+{KV}*(")): assert x in src,x; src=src.replace(x,y)
src=src.replace("    root=rig.pose.bones['root']\n","    BEL_=rad(BEL)*sin(3.14159*min(1,p*.62+.0)) ; M=Matrix.Translation(hip)@Matrix.Rotation(lean-BEL_,4,'X')@Matrix.Translation(-H)\n    for n_ in ('spine05','spine04','spine03'):\n        b_=rig.pose.bones[n_]; b_.rotation_mode='QUATERNION'; r_=b_.bone.matrix_local.to_quaternion(); b_.rotation_quaternion=r_.inverted()@Quaternion((1,0,0),BEL_/3)@r_\n    root=rig.pose.bones['root']\n",1); assert 'BEL_' in src
src=src.replace("beta=rad(18+78*k)","beta=rad(10+76*k)").replace("-sg*(.04+.31*k)","-sg*(-.06+.09*k)").replace("alpha=rad(4+72*k)","alpha=rad(2+76*k)"); g_extra=1
assert "(.21-.155*k)" in src; src=src.replace("(.21-.155*k)","(.21-.115*k)")
for x_,y_ in (("(.14+.032*(i-2))","(.07+.030*(i-2)+(.05 if i==4 else .17 if i==5 else 0)*k)"),("rad((6+i*.6) if j==2 else 3)","rad((4+i*.8) if j==2 else 2)")): assert x_ in src; src=src.replace(x_,y_)
src=src.replace("aci=rad(18)","aci=rad(15); femur0=rad(2)")
for x_,y_ in (("Vector((.205,-.012","Vector((.228,-.012"),("knee=ank+Vector((sin(aci)*sin(shin),-cos(aci)*sin(shin),cos(shin)))*B","knee=ank+Vector((sin(aci)*sin(shin)-.150*(1-ease(p/.75)),-cos(aci)*sin(shin),cos(shin))).normalized()*B"),("D=Vector((-sg*(.05+.24*k),-sin(beta),-cos(beta))).normalized()","D=Vector((-sg*(-.06+.07*k),-sin(beta+.14*k),-cos(beta+.14*k))).normalized()"),("U=Vector((0,-cos(beta),sin(beta)))","U=Vector((0,-cos(beta+.14*k),sin(beta+.14*k)))")): assert x_ in src,x_; src=src.replace(x_,y_)
x_="        for j in [1,2,3]:\n            pb=rig.pose.bones['finger1-%d.'%j+s]\n"; assert x_ in src
src=src.replace(x_,"""        u1=fark('finger1-2','finger1-1',s).normalized(); v1=fark('finger3-1','wrist',s).normalized()
        hedef('finger1-1.'+s,q@u1.rotation_difference(u1*(1-(.40+.15*k))+v1*(.40+.15*k)))
        bpy.context.view_layer.update(); u2=fark('finger1-3','finger1-2',s).normalized(); hedef('finger1-2.'+s,q@u2.rotation_difference(u2*(1-(.30+.15*k))+v1*(.30+.15*k)))
        for j in [3]:
            pb=rig.pose.bones['finger1-%d.'%j+s]
""")
x_="                pb=rig.pose.bones['finger%d-%d.%s'%(i,j,s)]\n                pb.rotation_mode='QUATERNION'\n                pb.rotation_quaternion=Quaternion((1,0,0),rad((4+i*.8) if j==2 else 2))\n"; assert x_ in src
src=src.replace(x_,"""                pb=rig.pose.bones['finger%d-%d.%s'%(i,j,s)]
                pb.rotation_mode='QUATERNION'
                pb.rotation_quaternion=Quaternion((1,0,0),rad((4+i*.8-(AC+i*1.2)*k) if j==2 else 2-AC*.6*k))
""")
g={"BEL":BEL,"AC":float(os.environ.get("AC","10")),"__file__":A+"/squat.py","__name__":"sq"}; exec(compile(src,"squat","exec"),g)
g["temel"](); P=np.linspace(0,1,NP); out=[]; bones=[b.name for b in rig.data.bones]; R0=[b.matrix_local.inverted() for b in rig.data.bones]
for p in P:
    h,k=g["poz"](float(p)); bpy.context.view_layer.update(); out.append([np.array(rig.pose.bones[n].matrix@R0[i]) for i,n in enumerate(bones)])
print("X> dip kalça",[round(c,3) for c in h],"diz",[round(c,3) for c in k]); np.savez(cik,P=P,M=np.array(out))
