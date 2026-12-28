"""AYK+ • 100 BPM. python ses5.py sarki-100.wav ses5.wav"""
import argparse
import os
import re
import subprocess
import tempfile
import wave
from pathlib import Path

import imageio_ffmpeg
import numpy as np

FF = imageio_ffmpeg.get_ffmpeg_exe()
SR = 48000
BEAT = SR * 60 // 100
BAR = 4 * BEAT
N = 12 * BAR


# ses4'ün okuma, ölçüm ve PCM yazma yardımcıları.
def oku(f):
    cmd = [FF, "-loglevel", "error", "-i", str(f), "-ac", "2", "-ar", str(SR),
           "-f", "f32le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype="<f4").reshape(-1, 2).astype(float)


def yaz(f, v):
    with wave.open(str(f), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(np.rint(np.clip(v, -1, 1) * 32767).astype("<i2").tobytes())


def olc(f):
    cmd = [FF, "-hide_banner", "-nostats", "-i", str(f), "-af",
           "ebur128=peak=true", "-f", "null", "-"]
    log = subprocess.run(cmd, capture_output=True, check=True).stderr.decode("utf8", "replace")
    e = log[log.rindex("Summary"):]
    return tuple(float(re.search(k + r":\s+(-?[\d.]+)", e)[1]) for k in ("I", "Peak"))


def dususu(s):
    # İlk plaka, ardından ilk kuvvetli tam ölçü. Başta sessiz dolgu olabilir.
    m = np.max(np.abs(s[:SR]), axis=1)
    if m.max() < 1e-5:
        raise ValueError("İlk saniyede giriş bulunamadı")
    first = int(np.argmax(m > .135 * m.max()))
    if len(s) < first + 27 * BAR:
        raise ValueError("Kaynak son darbenin kuyruğuna kadar uzanmalı")

    def atak(center):
        # 10 ms Hann, 0,5 ms adım. Basın önceki vuruştan sarktığı
        # yerde de yeni atağı bulmak için pozitif spektral fark.
        a = center - 2400
        p = s[a:center + 2400].mean(axis=1)
        z = np.lib.stride_tricks.sliding_window_view(p, 480)[::24]
        mag = np.abs(np.fft.rfft(z * np.hanning(480))) ** .65
        flux = np.maximum(0, np.diff(mag, axis=0)).sum(axis=1)
        return a + 240 + 24 * (int(np.argmax(flux)) + 1)

    groove = atak(first + 2 * BAR)
    hit = atak(first + 26 * BAR)
    print("İlk darbe %.4f s | ana ritim %.4f s | son darbe %.4f s" %
          (first / SR, groove / SR, hit / SR))
    if max(abs(groove - first - 2 * BAR), abs(hit - first - 26 * BAR)) > .012 * SR:
        raise ValueError("Kaynak sarki-100.wav ile aynı 100 BPM düzeninde değil")
    return first


def kurgu(s):
    d = dususu(s)
    x = np.zeros((N, 2))
    # (hedef ölçü, kaynak ölçü, süre). Son yedi saniyelik tırmanış
    # ve logo darbesi aynı kesintisiz kayıttan. Geçişler ataktan ÖNCE.
    for dst, src, bars in [(0, 0, 7), (7, 17, 1), (8, 23, 4)]:
        a, b = dst * BAR, (dst + bars) * BAR
        n = round(.024 * SR) if a else 0
        i = d + src * BAR
        p = s[i - n:i + bars * BAR].copy()
        if n:
            w = np.sin(np.linspace(0, np.pi / 2, n))[:, None] ** 2
            p[:n] = x[a - n:a] * (1 - w) + p[:n] * w
        x[a - n:b] = p
    # Seyrek giriş ve ölçümdeki hafif perküsyonu telefonda duyulur tut.
    knots = [0, 4.25, 4.7, 16.78, 16.88, 19.08, 19.19, 28.8]
    db = np.interp(np.arange(N) / SR, knots, [6, 6, 0, 0, 5, 5, 0, 0])
    x *= (10 ** (db / 20))[:, None]
    x[:48] *= np.linspace(0, 1, 48)[:, None]
    n = round(.28 * SR)
    x[-n:] *= np.cos(np.linspace(0, np.pi / 2, n))[:, None] ** 2
    return x


def master(x, dest):
    # Gerçek çıkış WAV'ını ölç, hem seviye hem de örnekler arası tepeyi doğrula.
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        f = Path(tmp) / "mix.wav"
        gain = .85 / np.abs(x).max()
        ceiling = 10 ** (-1.8 / 20)
        for _ in range(10):
            v = x * gain
            knee = .84 * ceiling
            over = np.abs(v) > knee
            v[over] = np.sign(v[over]) * (knee + (ceiling - knee) *
                np.tanh((np.abs(v[over]) - knee) / (ceiling - knee)))
            yaz(f, v)
            loud, peak = olc(f)
            if abs(loud + 14) < .05 and peak <= -1.2:
                os.replace(f, dest)
                print(f"{dest} | {N} örnek/kanal | {loud:.1f} LUFS | {peak:.1f} dBTP")
                return
            gain *= 10 ** ((-14 - loud) / 20)
            if peak > -1.2:
                ceiling *= 10 ** ((-1.5 - peak) / 20)
        raise RuntimeError(f"Master hedefi tutmadı: {loud} LUFS / {peak} dBTP")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("song", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    if args.song.resolve() == args.out.resolve():
        parser.error("Kaynak ve çıktı ayrı dosyalar olmalı")
    master(kurgu(oku(args.song)), args.out)
