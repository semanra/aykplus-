# film.py önek açı N çıktı.mp4 bekle_alt bekle_üst [aynı]  — ileri + geri döngü, 30 fps
import subprocess,sys,imageio_ffmpeg as f
o,a,N,c,b1,b2=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4],int(sys.argv[5]),int(sys.argv[6])
s=[0]*b2+list(range(N))+[N-1]*b1+list(range(N-1,-1,-1))
open("liste.txt","w").write("".join(f"file '{o}_{k:02d}_{a}.png'\nduration {1/30:.6f}\n" for k in s)+f"file '{o}_00_{a}.png'\n")
subprocess.run([f.get_ffmpeg_exe(),"-v","error","-y","-f","concat","-safe","0","-i","liste.txt","-vf","fps=30,format=yuv420p","-c:v","libx264","-crf","16","-preset","slow","-movflags","+faststart",c],check=True); print(c,len(s)/30,"sn")
