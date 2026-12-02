# Gizli anahtar taraması (2 Aralık 2026). Commit'ten önce yanlışlıkla eklenen anahtar / şifre / sertifika dosyasını yakalar.
# Kullanım:
#   python scripts/gizli_tara.py            → commit'e eklenecek (staged) dosyalar (pre-commit kancası bunu çağırır)
#   python scripts/gizli_tara.py --hepsi    → depodaki bütün dosyalar
#   python scripts/gizli_tara.py --gecmis   → bütün git geçmişi (eklenen satırlar)
# Kancayı kurmak (bir kez): python scripts/gizli_tara.py --kur
# Bir satır bilerek kalacaksa (örnek / sahte değer) satırın sonuna "gizli-tara: yok-say" yaz.
# Üçüncü parti araç (gitleaks) yerine bilerek basit tutuldu: indirme yok, yalnız Python standart kitaplığı.
import os, re, subprocess, sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PATTERNS = [
    ("AWS erişim anahtarı", r"AKIA[0-9A-Z]{16}"),
    ("Google / Gemini API anahtarı", r"AIza[0-9A-Za-z_\-]{35}"),
    ("OpenAI / Anthropic anahtarı", r"\bsk-(?:ant-)?[A-Za-z0-9_\-]{20,}"),
    ("GitHub belirteci", r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36}\b|github_pat_[A-Za-z0-9_]{22,}"),
    ("Slack belirteci", r"xox[baprs]-[A-Za-z0-9\-]{10,}"),
    ("Özel anahtar (PEM / Apple .p8)", r"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----"),
    ("Anahtar / şifre ataması", r"(?i)\b(?:api[_\-]?key|apikey|secret|client[_\-]?secret|password|passwd|auth[_\-]?token|access[_\-]?token)\b[\"']?\s*[:=]\s*[\"'][^\"'\s]{12,}[\"']"),
]
BAD_NAMES = re.compile(r"(?i)(^|/)(\.env(\..*)?|.*\.p8|.*\.p12|.*\.pfx|.*\.mobileprovision|.*\.pem|.*\.keystore|.*\.jks|credentials\.json|service-account.*\.json|GoogleService-Info\.plist)$")
SKIP = re.compile(r"(?i)\.(png|jpe?g|webp|gif|ico|mp4|mp3|wav|woff2?|ttf|otf|zip|pdf|glb|blend|pkl)$|(^|/)(foods\.js|foods-en\.js|vendor/|node_modules/)")
IGNORE = "gizli-tara: yok-say"
RX = [(n, re.compile(p)) for n, p in PATTERNS]

def git(*a):
    return subprocess.run(["git", *a], cwd=REPO, capture_output=True, text=True, encoding="utf8", errors="replace").stdout

def scan_text(name, text):
    out = []
    for i, line in enumerate(text.splitlines(), 1):
        if IGNORE in line or len(line) > 5000:
            continue
        for label, rx in RX:
            if rx.search(line):
                out.append(f"{name}:{i}: {label}")
    return out

def scan_files(files, staged):
    found = []
    for f in files:
        if BAD_NAMES.search(f):
            found.append(f"{f}: gizli dosya türü (anahtar / sertifika / .env) depoya girmemeli")
            continue
        if SKIP.search(f):
            continue
        text = git("show", ":" + f) if staged else (open(os.path.join(REPO, f), encoding="utf8", errors="replace").read() if os.path.isfile(os.path.join(REPO, f)) else "")
        found += scan_text(f, text)
    return found

def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    if arg == "--kur":
        hook = os.path.join(REPO, ".git", "hooks", "pre-commit")
        with open(hook, "w", encoding="utf8", newline="\n") as h:
            h.write("#!/bin/sh\n# AYK+: gizli anahtar taraması (scripts/gizli_tara.py)\n"
                    "PY=python3; command -v $PY >/dev/null 2>&1 || PY=python\n"
                    "exec $PY scripts/gizli_tara.py\n")
        os.chmod(hook, 0o755)
        print("✓ pre-commit kancası kuruldu:", hook)
        return 0
    if arg == "--gecmis":
        found, cur = [], "?"
        for line in git("log", "--all", "-p", "--no-color", "--format=commit %h").splitlines():
            if line.startswith("commit "): cur = line[7:]
            elif line.startswith("+++ b/"):
                fname = line[6:]
                if BAD_NAMES.search(fname): found.append(f"{cur} {fname}: gizli dosya türü")
            elif line.startswith("+") and not line.startswith("+++"):
                found += [f"{cur} " + x for x in scan_text("satır", line[1:])]
        files_n = "bütün geçmiş"
    else:
        staged = arg != "--hepsi"
        files = (git("diff", "--cached", "--name-only", "--diff-filter=ACMR") if staged else git("ls-files")).splitlines()
        found = scan_files([f for f in files if f], staged)
        files_n = f"{len(files)} dosya"
    if found:
        print("✗ Gizli anahtar / şifre olabilecek şey bulundu (" + files_n + "):")
        for x in found[:50]: print("   " + x)
        print("Commit durduruldu. Gerçekten gizli değilse satırın sonuna '" + IGNORE + "' yaz.")
        return 1
    print("✓ Gizli anahtar taraması temiz (" + files_n + ")")
    return 0

if __name__ == "__main__":
    sys.exit(main())
