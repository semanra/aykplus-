# Kas modeli, uygulama resimleri tarzında: gri kas + mürekkep dış çizgi + parlayan kaslar için ayrı maske.
# blender -b rig.blend -P gor.py -- ÇIKTI kare:açı:yükseklik:uzaklık:kamera_yük ... [EN BOY ÖRNEK]
import bpy,sys,math,mathutils,os
A=sys.argv[sys.argv.index("--")+1:]; out=A[0]; isler=[([float(x) for x in a.split(":")]+[0.])[:6] for a in A[1:]]
EN,BOY,ORN=int(os.environ.get("EN","900")),int(os.environ.get("BOY","1080")),int(os.environ.get("ORN","64"))
KLIP=os.environ.get("KLIP","squat")
sc=bpy.context.scene
bpy.data.objects["Icosphere"].hide_render=True; OLC,KAY=.90,mathutils.Vector((0,-.026,-.188))
arm=bpy.data.objects["Armature"]; me=bpy.data.objects["human-muscle-rig"]
arm.animation_data_create()
for tr in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(tr)
act=bpy.data.actions[KLIP]; arm.animation_data.action=act
if act.slots: arm.animation_data.action_slot=act.slots[0]
def C(*b): return [x for c in b for x in (c,c+1)]
ANA=C(240,348,350,258,340,260,342,262,344,264); YAR=C(242,346,266,352,268,270)
KEMIK_KOYU=.16
def kur(m):
    ad=m.name.split(".")[0]; m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new
    o=N("ShaderNodeOutputMaterial"); b=N("ShaderNodeBsdfPrincipled"); b.name="B"; e=N("ShaderNodeEmission"); e.name="E"
    mx=N("ShaderNodeMixShader"); mx.name="KIP"; mx.inputs[0].default_value=0; L(b.outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0])
    b.inputs["Roughness"].default_value=.50; b.inputs["Specular IOR Level"].default_value=.42
    # oyuklar koyu (mürekkep hissi): çevre kapanması + dokunun kendi gölgesi (uv.y)
    ao=N("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value=.022; ao.samples=8
    r=N("ShaderNodeMapRange"); r.inputs[1].default_value=.30; r.inputs[2].default_value=.92; r.inputs[3].default_value=.10; r.inputs[4].default_value=1; L(ao.outputs["AO"],r.inputs[0])
    uv=N("ShaderNodeUVMap"); sp=N("ShaderNodeSeparateXYZ"); L(uv.outputs[0],sp.inputs[0])
    taban={"muscles":.36,"bones":.42,"connective":.52,"shell":.42,"deri":.45,"bas":.34}[ad]
    mu=N("ShaderNodeMath"); mu.operation="MULTIPLY"; mu.inputs[1].default_value=taban; L(r.outputs[0],mu.inputs[0])
    # lif çizgileri: kasın kendi yönü bilinmediğinden çok hafif, uzuv boyunca (dinlenme konumunda gerilmiş gürültü)
    co=N("ShaderNodeAttribute"); co.attribute_name="ref"; mp=N("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(210,210,7); L(co.outputs["Vector"],mp.inputs[0]); no=N("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=1; no.inputs["Detail"].default_value=2; L(mp.outputs[0],no.inputs[0])
    nr=N("ShaderNodeMapRange"); nr.inputs[1].default_value=.34; nr.inputs[2].default_value=.60; nr.inputs[3].default_value=.62 if ad=="muscles" else .9; nr.inputs[4].default_value=1; L(no.outputs[0],nr.inputs[0])
    m2=N("ShaderNodeMath"); m2.operation="MULTIPLY"; L(mu.outputs[0],m2.inputs[0]); L(nr.outputs[0],m2.inputs[1])
    cb=N("ShaderNodeCombineColor"); L(m2.outputs[0],cb.inputs[0]); L(m2.outputs[0],cb.inputs[1]); mm=N("ShaderNodeMath"); mm.operation="MULTIPLY"; mm.inputs[1].default_value=1.05; L(m2.outputs[0],mm.inputs[0]); L(mm.outputs[0],cb.inputs[2]); L(cb.outputs[0],b.inputs["Base Color"])
    if ad=="muscles":
        bu=N("ShaderNodeBump"); bu.inputs["Strength"].default_value=.22; bu.inputs["Distance"].default_value=.002; L(no.outputs[0],bu.inputs["Height"]); L(bu.outputs[0],b.inputs["Normal"])
        mul=N("ShaderNodeMath"); mul.operation="MULTIPLY"; mul.inputs[1].default_value=512; L(sp.outputs[0],mul.inputs[0])
        def sel(l):
            last=None
            for c in l:
                n=N("ShaderNodeMath"); n.operation="COMPARE"; n.inputs[1].default_value=c+.5; n.inputs[2].default_value=.45; L(mul.outputs[0],n.inputs[0])
                if last is None: last=n.outputs[0]
                else: a=N("ShaderNodeMath"); a.operation="MAXIMUM"; L(last,a.inputs[0]); L(n.outputs[0],a.inputs[1]); last=a.outputs[0]
            return last
        c2=N("ShaderNodeCombineColor"); L(sel(ANA),c2.inputs[0]); L(sel(YAR),c2.inputs[1])
        lw=N("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.35; iv=N("ShaderNodeMath"); iv.operation="SUBTRACT"; iv.inputs[0].default_value=1; L(lw.outputs["Facing"],iv.inputs[1]); L(iv.outputs[0],c2.inputs[2]); L(c2.outputs[0],e.inputs[0])
    elif ad=="connective":   # kalçadan dize inen kuşak dış uyluğu örter: yardımcı renkle yanar
        x=N("ShaderNodeMath"); x.operation="MULTIPLY"; x.inputs[1].default_value=512; L(sp.outputs[0],x.inputs[0]); n=N("ShaderNodeMath"); n.operation="COMPARE"; n.inputs[1].default_value=388; n.inputs[2].default_value=.95; L(x.outputs[0],n.inputs[0]); c2=N("ShaderNodeCombineColor"); L(n.outputs[0],c2.inputs[1]); L(c2.outputs[0],e.inputs[0])
    else: e.inputs[0].default_value=(0,0,0,1)
import numpy as np
BAS=bpy.data.objects.get('AYK_Bas'); PARCA=[me]+[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith(('el_','ayak_','AYK_Bas'))]
MATS=[m for o in PARCA for m in o.data.materials]
for m in MATS: kur(m)
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.06,.06,.065,1)
def isik(loc,e,s):
    d=bpy.data.lights.new("l","AREA"); d.energy=e; d.size=s; ob=bpy.data.objects.new("l",d); sc.collection.objects.link(ob); ob.location=loc; ob.rotation_euler=(mathutils.Vector((0,0,.85))-ob.location).to_track_quat("-Z","Y").to_euler(); return ob
cam=bpy.data.cameras.new("c"); cam.lens=85; co=bpy.data.objects.new("c",cam); sc.collection.objects.link(co); sc.camera=co
# ışıklar kameraya bağlı: ana üst-sol, dolgu sağ, iki kenar ışığı arkadan
LS=[(isik((0,0,0),e,s),p) for e,s,p in ((200,1.4,(-1.9,3.0,1.9)),(40,2.2,(2.4,2.6,.3)),(95,.9,(1.9,-2.3,1.6)),(70,.9,(-2.2,-2.0,1.0)))]
sc.render.engine="CYCLES"; sc.cycles.device="GPU"
P=bpy.context.preferences.addons["cycles"].preferences
for t in ("OPTIX","CUDA"):
    try: P.compute_device_type=t; P.get_devices(); [setattr(d,"use",d.type==t) for d in P.devices]; break
    except Exception as x: print(x)
sc.render.resolution_x=EN; sc.render.resolution_y=BOY; sc.view_settings.view_transform="Standard"; sc.render.film_transparent=True
IS=sc.render.image_settings; IS.color_mode="RGBA"; sc.render.use_persistent_data=True
for fr,ac,h,d,ky,yan in isler:
    sc.frame_set(int(fr),subframe=fr-int(fr)); a=math.radians(ac); f=mathutils.Vector((math.sin(a),-math.cos(a),0)); sag=mathutils.Vector((math.cos(a),math.sin(a),0))
    if BAS: pb=arm.pose.bones["head"]; bpy.context.view_layer.update(); mer=mathutils.Vector((0,-.05,1.74)); BAS.matrix_world=arm.matrix_world@pb.matrix@pb.bone.matrix_local.inverted()@mathutils.Matrix.Translation(KAY+mer)@mathutils.Matrix.Scale(OLC,4)@mathutils.Matrix.Translation(-mer)
    HD=sag*yan+mathutils.Vector((0,0,h)); co.location=HD+f*d+mathutils.Vector((0,0,ky)); co.rotation_euler=(HD-co.location).to_track_quat("-Z","Y").to_euler()
    for ob,(x,y,z) in LS: ob.location=sag*x+f*y+mathutils.Vector((0,0,h+z)); ob.rotation_euler=(mathutils.Vector((0,0,h))-ob.location).to_track_quat("-Z","Y").to_euler()
    for kip,ek,orn in ((0,"",ORN),(1,"_a",12)):
        for m in MATS: m.node_tree.nodes["KIP"].inputs[0].default_value=kip
        sc.cycles.samples=orn; sc.cycles.use_denoising=kip==0; sc.view_settings.view_transform="Raw" if kip else "Standard"
        sc.render.filepath=f"{out}_{int(round(fr*10)):04d}_{int(ac)}{ek}.png"; bpy.ops.render.render(write_still=True)
