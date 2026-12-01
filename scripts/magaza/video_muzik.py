# Tanıtım videosuna müzik ekler (video.py'nin ürettiği kareler hazırsa yeniden kayıt yapmaz).
# Müzikler (1 Aralık 2026, Pixabay İçerik Lisansı: ücretsiz, ticari kullanım serbest, kaynak gösterme zorunlu değil):
#   1-uplifting-inspire-corporate.mp3  MagpieMusic  https://pixabay.com/music/corporate-uplifting-inspire-corporate-643084/
#   2-chill-instrumental.mp3           Sub_Clair    https://pixabay.com/music/beats-chill-instrumental-630596/
#   3-oldschool-instrumental.mp3       Sub_Clair    https://pixabay.com/music/old-school-hip-hop-oldschool-instrumental-632389/
# Başlangıç noktası = parçanın en enerjik 28 sn'sinin başı (ilk 60 sn içinde, ses zarfından hesaplandı).
# Kullanım: python scripts/magaza/video_muzik.py   → build/magaza/video/<dil>/AYK-tanitim-<dil>-muzik<N>.mp4
import os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
import imageio_ffmpeg
OUT = os.path.join(REPO, "build", "magaza", "video"); FPS = 30
TRACKS = [("1-uplifting-inspire-corporate.mp3", 31), ("2-chill-instrumental.mp3", 21), ("3-oldschool-instrumental.mp3", 0)]

def encode(fdir, out_mp4, music, start):
    ff = imageio_ffmpeg.get_ffmpeg_exe(); n = len([f for f in os.listdir(fdir) if f.endswith(".png")]); dur = n / FPS
    cmd = [ff, "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(fdir, "%05d.png"),
           "-ss", str(start), "-i", music,
           "-filter:a", f"loudnorm=I=-16:TP=-1.5:LRA=11,afade=t=in:d=0.3,afade=t=out:st={dur - 1.6:.2f}:d=1.6",
           "-t", f"{dur:.3f}", "-map", "0:v", "-map", "1:a",
           "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-profile:v", "high", "-level", "4.0", "-pix_fmt", "yuv420p", "-r", str(FPS),
           "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", out_mp4]
    subprocess.run(cmd, check=True)

if __name__ == "__main__":
    for lang in ("tr", "en"):
        fdir = os.path.join(OUT, "_kare", lang)
        for i, (name, start) in enumerate(TRACKS, 1):
            out = os.path.join(OUT, lang, f"AYK-tanitim-{lang}-muzik{i}.mp4")
            encode(fdir, out, os.path.join(OUT, "muzik", name), start)
            print("ok", out)
