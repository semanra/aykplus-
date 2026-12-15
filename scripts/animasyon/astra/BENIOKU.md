# Astra (GPT-6.3) figür sürümü — 14 Aralık 2026

Gemini Veo videoları tarzında açık gri, lifli anatomik figür. GPT-6.3 Astra (Codex CLI, `codex exec`) kendi çalışma alanında üretti.
- Görev metni: `GOREV.txt`; Astra'nın raporu: `RAPOR.md`.
- Çalışma alanının tam kopyası (dokular, `ayk.blend`, render'lar): `build/animasyon/astra_is/ (1. tur) ve build/animasyon/astra_is2/ (2. tur: omuz, şablon ana kaynak; GOREV2.txt, RAPOR2.md)` (git'e girmez).
- Betikler kökü iki üst klasör sayar; bu klasörden değil, `build/animasyon/astra_is/ (1. tur) ve build/animasyon/astra_is2/ (2. tur: omuz, şablon ana kaynak; GOREV2.txt, RAPOR2.md)scripts/animasyon/` konumundan çalıştırılır (`uret.ps1`).
- Squat: `ANIM_CIKTI=... blender --background build/animasyon/sema/ayk.blend --python scripts/animasyon/squat.py` (çalışma alanı kökünden).
