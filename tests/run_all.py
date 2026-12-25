# Bütün test paketlerini çalıştırır. Her paket gerçek bir tarayıcıda (iPhone boyutu) uygulamayı açar.
#   python tests/run_all.py                 Chromium, sırayla
#   python tests/run_all.py --webkit        iPhone'daki Safari motoru (WebKit)
#   python tests/run_all.py --hepsi         iki motor, aynı anda 5 paket (v95; `--is 3` ile azalt)
#   python tests/run_all.py v41_ v13_       yalnız adı eşleşenler (diğer seçeneklerle birlikte olur)
# Gereksinim: pip install playwright && python3 -m playwright install chromium webkit
import glob, os, re, subprocess, sys, tempfile, time
here = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
HEPSI = "--hepsi" in args
IS = 5 if HEPSI else 1
if "--is" in args: i = args.index("--is"); IS = max(1, int(args[i + 1])); del args[i:i + 2]
only = [a for a in args if not a.startswith("--")]
tests = sorted(glob.glob(os.path.join(here, "test_*.py")))
if only: tests = [t for t in tests if any(o in os.path.basename(t) for o in only)]
motorlar = ["chromium", "webkit"] if HEPSI else ["webkit" if "--webkit" in args else "chromium"]
WK = dict(os.environ, PYTHONPATH=os.path.join(here, "webkit") + os.pathsep + os.environ.get("PYTHONPATH", ""))
SINIR = 600   # sn, paket başına

def portlar(t):
    """Paketin kullandığı sunucu portları: aynı portu kullananlar asla aynı anda koşmaz."""
    s = open(t, encoding="utf-8").read()
    return set(re.findall(r"(?:PORT *= *|http\.server['\"], *['\"]|localhost:)(\d{4})", s)) or {t}

def baslat(is_):
    motor, t, _ = is_
    out, err = tempfile.TemporaryFile(), tempfile.TemporaryFile()
    return is_, subprocess.Popen([sys.executable, t], stdout=out, stderr=err, env=WK if motor == "webkit" else None), out, err, time.time()

def bitir(r):
    (motor, t, _), p, out, err, t0 = r
    oku = lambda f: (f.seek(0), f.read().decode("utf-8", "replace"))[1]
    o, e = oku(out), oku(err); out.close(); err.close()
    return p.returncode == 0 and "Traceback" not in e, o[-2000:] + "\n" + e[-2000:]

def kos(isler, n):
    """n paketi aynı anda çalıştırır; [(iş, geçti mi, çıktı)] döndürür."""
    kuyruk, acik, sonuc = list(isler), [], []
    while kuyruk or acik:
        for r in acik[:]:
            if r[1].poll() is None and time.time() - r[4] > SINIR: r[1].kill(); r[1].wait()
            if r[1].poll() is not None:
                acik.remove(r); ok, cikti = bitir(r); sonuc.append((r[0], ok, cikti))
                print(("✓ " if ok else "✗ ") + ad(r[0]), flush=True)
                if not ok:   # yükte düşüp tek başına geçen paketin nedeni kaybolmasın
                    for x in [x for x in cikti.splitlines() if re.match(r"FAIL|✗|HATA|\S*Error", x)][-3:]: print("    " + x[:200], flush=True)
        dolu = set().union(*[r[0][2] for r in acik]) if acik else set()
        while len(acik) < n:
            s = next((x for x in kuyruk if not (x[2] & dolu)), None)
            if s is None: break
            kuyruk.remove(s); acik.append(baslat(s)); dolu |= s[2]
        time.sleep(0.1)
    return sonuc

def ad(is_): return os.path.basename(is_[1]) + (f" [{is_[0]}]" if len(motorlar) > 1 else "")

if motorlar == ["webkit"]: print("WebKit modu")
isler = [(m, t, portlar(t)) for t in tests for m in motorlar]
say = {}
for x in isler:
    for q in x[2]: say[q] = say.get(q, 0) + 1
if IS > 1: isler.sort(key=lambda x: -max(say[q] for q in x[2]))   # aynı portu paylaşan kalabalık grup önce başlasın
sonuc = kos(isler, IS)
dusen = [x for x in sonuc if not x[1]]
if dusen and IS > 1:   # yük altında zamanlama yüzünden düşmüş olabilir: tek başına yeniden
    print(f"\n{len(dusen)} paket düştü, tek başına yeniden deneniyor…")
    dusen = [x for x in kos([x[0] for x in dusen], 1) if not x[1]]
for is_, _, cikti in dusen: print("\n===== " + ad(is_)); print(cikti)
print(f"\n{len(isler) - len(dusen)}/{len(isler)} paket geçti")
sys.exit(1 if dusen else 0)
