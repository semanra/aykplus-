---
paths:
  - "src/app/03-*.js"
  - "src/app/04-*.js"
  - "src/app/09-*.js"
  - "src/app/15-*.js"
  - "src/app/40-*.js"
  - "tests/test_v43*.py"
  - "tests/test_v82*.py"
  - "tests/test_v7_*.py"
---
# Hedef ve hesap (v43, v82)

(`CLAUDE.md`'den taşındı, 22 Aralık 2026; yukarıdaki dosyalarla çalışırken yüklenir.)

- **Hedef ve hesap (v43):** `settings.goal` = `lose | keep | gain` (varsayılan lose; `migrateState` adım 3: eski kayıtta açık `deficit` > 0 ise lose, 0 ise keep), `gainPace` = `slow | mid | fast` (`GAIN_PACE` = TDEE'nin oranı: fazla = TDEE × 0,10 / 0,15 / 0,20), `activity` = `low | mid | high` (`ACTIVITY_MULT` {low:[1.45,1.30], mid:[1.55,1.43], high:[1.70,1.58]}, antrenman/dinlenme günü çarpanı; Profil `#setActivity`), `proteinHigh` (Profil `#setProtein`, Standart/Yüksek). Tüm hedefler `getTargets()` → `{calTarget, proTarget, carbTarget, fatTarget, tdee, goal, goalDelta}`. Protein kuralı: referans = min(kilo, hedef kilo) (hedef ≥ 30 ise); ver: yağsız kütle × 2,5 (yağ oranı geçerliyse) yoksa ref × 2,2; koru ref × 1,6; al ref × 1,8; üst sınır kilo × 2,2; yüksek protein = en az kilo × 2,0. Yağ = kalorinin %25'i / 9 (eski "kilo × 0,72" kuralı kalktı); karbonhidrat kalan (en az 60 g; v82: 60 g'a sığmazsa yağ %20'ye iner, yine aşarsa `macroOver` notu). v82: alt sınır (kadın 1.400 / erkek 1.750) devreye girince `floored`, gerçek fark `effDelta` (Hedef kartı, hafta hesabı, koç bununla). Menülerim'de Hedef kartı (`#goalLose/#goalKeep/#goalGain`, `#loseBox` + `#deficitSlider`, `#gainBox` + `#paceSlow/#paceMid/#paceFast`, `setGoal`, `setGainPace`). Koç iki yönlü (`coachAnalysis`: `gainTooFast`, `notGaining`, `keepDrift`). Test: `tests/test_v43_hesap.py`. Al'da hedef kartındaki rakamlar (`goalDelta`, hedefe kalan hafta) ve koçun `expectedWeekly` değeri bugünün gün tipine (antrenman/dinlenme) göre hesaplanır; bu yüzden iki gün tipinde farklıdır.
