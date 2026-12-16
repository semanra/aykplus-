from pathlib import Path
import sys,bpy,numpy as np
D=Path.cwd()
T=D/'build/bes'
sys.path.insert(0,str(D/'scripts/animasyon'))
import silu_oturt as so
b=bpy.data.objects["AYK_Govde"]
print(b.matrix_world,[(m.name,m.type,m.show_viewport) for m in b.modifiers])
print([(k.name,k.value) for k in b.data.shape_keys.key_blocks])
print([(i.name,i.size[:]) for i in bpy.data.images])
for m in b.modifiers: m.show_viewport=m.type=='ARMATURE'
P,E=so.al(b)
print(P.min(0),P.max(0),len(P),b.modifiers[-1].use_deform_preserve_volume)
np.save(T/'P.npy',P)
for ad in ['on','yan','arka']:
    im=bpy.data.images.load(str(D/f'referans/heykel/apose_{ad}.jpg'))
    im.colorspace_settings.name='Non-Color'
    w,h=im.size
    a=np.empty(w*h*4,'f'); im.pixels.foreach_get(a)
    np.save(T/(ad+'.npy'),a.reshape(h,w,4)[::-1,:,0])
    bpy.data.images.remove(im)
bpy.ops.import_scene.gltf(filepath=str(D/'referans/heykel/heykel_v2.glb'))
for obj in bpy.context.selected_objects:
    if obj.type=='MESH':
        Q=np.array([(obj.matrix_world@v.co)[:] for v in obj.data.vertices])
        F=np.array([f.vertices[:] for f in obj.data.polygons])
        print(obj.name,len(Q),len(F),Q.min(0),Q.max(0))
        print('low',Q[Q[:,2]<Q[:,2].min()+.04].mean(0),'high',Q[Q[:,2]>Q[:,2].max()-.045].mean(0))
        np.savez(T/'GLB.npz',Q=Q,F=F)