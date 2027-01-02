"""blender -b --factory-startup -P mp4_d.py -- KLASOR CIKTI_ONEK GEN1,GEN2.. KODEK:CRF,... FPS [kare_listesi]"""
import bpy,sys,os,glob,time
k,c,G,KL,fps,*kl=sys.argv[sys.argv.index("--")+1:]; L=sorted(glob.glob(k+"/f_*.png")); 
if kl: a,b=map(int,kl[0].split("-")); L=L[a:b+1]
sc=bpy.context.scene; im=bpy.data.images.load(L[0]); w,h=im.size; se=sc.sequence_editor_create(); st=(se.strips if hasattr(se,"strips") else se.sequences).new_image("k",L[0],1,1); [st.elements.append(os.path.basename(x)) for x in L[1:]]
sc.frame_start=1; sc.frame_end=len(L); st.frame_final_duration=len(L); sc.render.fps=int(fps); sc.view_settings.view_transform="Standard"; r=sc.render
try: r.image_settings.media_type="VIDEO"
except Exception as x: print(x)
r.image_settings.file_format="FFMPEG"; r.ffmpeg.format="MPEG4"; r.ffmpeg.gopsize=int(os.environ.get("GOP",48)); r.ffmpeg.ffmpeg_preset="BEST"; r.use_file_extension=False; r.resolution_x,r.resolution_y=w,h
for g in G.split(","):
    g=int(g); st.transform.scale_x=st.transform.scale_y=1; r.resolution_x=g; r.resolution_y=round(h*g/w/2)*2; st.transform.scale_x=st.transform.scale_y=g/w; st.transform.filter="BOX"
    for q in KL.split(","):
        kd,cr=q.split(":"); r.ffmpeg.codec=kd; r.ffmpeg.constant_rate_factor="CUSTOM"; r.ffmpeg.custom_constant_rate_factor=int(cr); p=f"{c}_{g}_{kd}_{cr}.mp4"; r.filepath=p; t=time.time(); bpy.ops.render.render(animation=True); print("BOY",g,kd,cr,len(L),"kare",round(os.path.getsize(p)/1e6,3),"MB",round(time.time()-t,1),"sn",flush=True)
