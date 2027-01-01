"""blender -b --factory-startup -P mp4_b.py -- KLASOR(f_0001.png...) CIKTI.mp4 FPS : H.264 (telefonda ve Windows'ta açılır)"""
import bpy,sys,os,glob
k,c,f=sys.argv[sys.argv.index("--")+1:]; L=sorted(glob.glob(k+"/f_*.png")); sc=bpy.context.scene; im=bpy.data.images.load(L[0]); w,h=im.size; se=sc.sequence_editor_create(); st=(se.strips if hasattr(se,"strips") else se.sequences).new_image("k",L[0],1,1); [st.elements.append(os.path.basename(x)) for x in L[1:]]
sc.frame_start=1; sc.frame_end=len(L); st.frame_final_duration=len(L); sc.render.resolution_x,sc.render.resolution_y=w,h; sc.render.fps=int(f); sc.view_settings.view_transform="Standard"; r=sc.render
try: r.image_settings.media_type="VIDEO"
except Exception as x: print(x)
r.image_settings.file_format="FFMPEG"; r.ffmpeg.format="MPEG4"; r.ffmpeg.codec="H264"; r.ffmpeg.constant_rate_factor="HIGH"; r.ffmpeg.gopsize=12; r.filepath=c; r.use_file_extension=False; bpy.ops.render.render(animation=True); print("MP4",os.path.getsize(c))
