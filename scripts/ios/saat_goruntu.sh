#!/bin/bash
# Apple Watch ekranlarının benzetici görüntüleri (yalnız macOS: Codemagic "ios-derleme-kontrol"). Çıktı: /tmp/saat/saat-ekranlari.zip
# En küçük (40 mm) ve en büyük (49 mm) saat aynı anda; Türkçe bütün ekranlar, İngilizce de. Ekran adları: ios/App/AykSaat/SaatOrnek.swift
set -uo pipefail
CIKTI=/tmp/saat; KIMLIK=com.aykplus.app.watchkitapp
mkdir -p "$CIKTI"
EKRANLAR="plansiz ana ana-bekliyor ana-telefonda gunler ilk uzun-ilk set asim uzun vucut isinma superset drop sureli hazirlik sayac kardiyo dinlenme dinlenme-uzun zorluk kilo duzelt liste setler bitir ozet ozet-bitti ozet-uzun kisik-set kisik-dinlenme"

# En yeni watchOS'un desteklediği saatlerden seçilir (adları Xcode sürümüyle değişir)
sec() { xcrun simctl list runtimes -j | python3 -c '
import json, sys
r = [x for x in json.load(sys.stdin)["runtimes"] if x.get("isAvailable") and "watchOS" in x["name"]]
if not r: sys.exit("HATA: watchOS benzeticisi kurulu değil")
r.sort(key=lambda x: [int(p) for p in x["version"].split(".")])
d = [t for t in r[-1]["supportedDeviceTypes"] if sys.argv[1] in t["name"]]
if not d: sys.exit("HATA: " + sys.argv[1] + " saat yok: " + ", ".join(t["name"] for t in r[-1]["supportedDeviceTypes"]))
print(d[-1]["identifier"], r[-1]["identifier"], d[-1]["name"].replace(" ", "_"))' "$1"; }

ac() { # boy → açılmış benzeticinin kimliği
  read -r TUR SURUM AD <<< "$(sec "$1")"
  [ -n "${SURUM:-}" ] || return 1
  echo "$1: $AD, $SURUM" >&2
  local U; U=$(xcrun simctl create "saat-$1" "$TUR" "$SURUM") || return 1
  xcrun simctl boot "$U" >&2
  echo "$U"
}
K=$(ac 40mm) || exit 1
B=$(ac 49mm) || exit 1

xcodebuild -project ios/App/App.xcodeproj -scheme AykSaat -configuration Debug -destination "id=$K" -derivedDataPath /tmp/saatdd \
  CODE_SIGNING_ALLOWED=NO build > "$CIKTI/derle-saat.log" 2>&1
if ! grep -q "BUILD SUCCEEDED" "$CIKTI/derle-saat.log"; then grep -E "error:" "$CIKTI/derle-saat.log" | sort -u | head -40; tail -5 "$CIKTI/derle-saat.log"; exit 1; fi
APP=$(find /tmp/saatdd/Build/Products -name AykSaat.app -type d | head -1)

cek() { # kimlik boy
  local U=$1 BOY=$2 KACAN=0 D E
  xcrun simctl bootstatus "$U" -b > /dev/null
  xcrun simctl install "$U" "$APP" || { echo "HATA: $BOY kurulamadı"; return 1; }
  for D in tr en; do for E in $EKRANLAR; do
    if xcrun simctl launch --terminate-running-process "$U" $KIMLIK -ekran "$E" -dil $D > /dev/null 2>>"$CIKTI/hata-$BOY.log"; then
      sleep 2.2
      xcrun simctl io "$U" screenshot "$CIKTI/$BOY-$D-$E.png" > /dev/null 2>&1 || KACAN=$((KACAN+1))
    else KACAN=$((KACAN+1)); fi
  done; done
  echo "$BOY: $(ls "$CIKTI"/"$BOY"-*.png 2>/dev/null | wc -l | tr -d ' ') görüntü, $KACAN eksik"
  [ "$KACAN" -eq 0 ]
}
cek "$K" 40mm & P1=$!
cek "$B" 49mm & P2=$!
SONUC=0; wait $P1 || SONUC=1; wait $P2 || SONUC=1
ls ~/Library/Logs/DiagnosticReports/AykSaat* 2>/dev/null && { echo "HATA: saat uygulaması çöktü"; cp ~/Library/Logs/DiagnosticReports/AykSaat* "$CIKTI/"; SONUC=1; }
(cd "$CIKTI" && zip -q saat-ekranlari.zip ./*.png)
exit $SONUC
