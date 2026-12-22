# AYK+ kontrol aracı: son commit ile şimdiki hâli karşılaştırır.
#   npm run kontrol            → derle, 36 ekran × 2 tema ekran görüntüsü (önce/sonra), piksel farkı, okunurluk/dokunma/taşma ölçümü, hız ölçümü
#   npm run kontrol -- --hizli → hız ölçümü olmadan
# Çıktı: build/kontrol/RAPOR.md (+ fark görselleri build/kontrol/fark/). Sorun varsa çıkış kodu 1.
# Gereksinim: pip install playwright pillow && python -m playwright install chromium
import os, sys, json, shutil, subprocess, tarfile, io
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from ortak import TEST_INIT, SPLASH_ANIM, server, SEED, SCREENS, ONBOARD_SCREENS, FRESH_SCREENS, FIXED_NAMES, SCREEN_ROOT, AUDIT_JS, NO_ANIM, FIXED_TIME, EN_INIT, EN_SCREENS, EN_ROOT, EN_ONBOARD_SCREENS, TR_WORD_SCAN_JS, PF_VIEW_ONLY, GORSEL_BEKLE
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "build", "kontrol")
HIZLI = "--hizli" in sys.argv

def sh(cmd, **kw): return subprocess.run(cmd, cwd=REPO, check=True, capture_output=True, **kw)

def head_tree():
    """Son commit'in dosyalarını (derlenmiş index.html dahil) build/kontrol/onceki-kod altına çıkarır."""
    dst = os.path.join(OUT, "onceki-kod"); shutil.rmtree(dst, ignore_errors=True); os.makedirs(dst)
    data = sh(["git", "archive", "HEAD"]).stdout
    with tarfile.open(fileobj=io.BytesIO(data)) as t: t.extractall(dst, filter="data")
    rev = sh(["git", "log", "-1", "--format=%h %s"]).stdout.decode("utf-8").strip()
    return dst, rev

def shoot(root, out_dir, scheme):
    from playwright.sync_api import sync_playwright
    os.makedirs(out_dir, exist_ok=True); res = {}; errs = []
    with server(root) as url, sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=1, is_mobile=True, has_touch=True, color_scheme=scheme, locale="tr-TR")   # v52: Türkçe telefon
        ctx.add_init_script(NO_ANIM)
        pg = ctx.new_page(); pg.clock.set_fixed_time(FIXED_TIME)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(url); pg.wait_for_timeout(400); pg.evaluate("(localStorage.clear(), void indexedDB.deleteDatabase('aykplus'))"); pg.reload(); pg.wait_for_timeout(400)
        pg.evaluate(SEED); pg.wait_for_timeout(250)
        for name, js in SCREENS:
            try: pg.evaluate("() => { " + js + " }")
            except Exception as e: errs.append(f"{name}: {str(e)[:160]}")
            pg.wait_for_timeout(220); pg.evaluate("window.scrollTo(0,0)"); pg.evaluate(GORSEL_BEKLE)
            pg.screenshot(path=os.path.join(out_dir, name + ".png"), full_page=not name.startswith(PF_VIEW_ONLY))   # v59: sabit Profil katmanı
            res[name] = pg.evaluate(AUDIT_JS, SCREEN_ROOT.get(name))
        b.close()
    return res, errs

def shoot_fresh(root, out_dir, scheme):
    """v44: gerçek yeni kurulum yolu (TEST_INIT yok, temiz depo): kurulum 1–7 ve boş başlangıç ekranları."""
    from playwright.sync_api import sync_playwright
    os.makedirs(out_dir, exist_ok=True); res = {}; errs = []
    with server(root) as url, sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=1, is_mobile=True, has_touch=True, color_scheme=scheme, locale="tr-TR")   # v52: yeni kurulum dili telefondan; Türkçe kurulum ekranları
        ctx.add_init_script(SPLASH_ANIM)
        pg = ctx.new_page(); pg.clock.set_fixed_time(FIXED_TIME)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(url); pg.wait_for_timeout(400); pg.evaluate("(localStorage.clear(), void indexedDB.deleteDatabase('aykplus'))"); pg.reload(); pg.wait_for_timeout(700)
        for name, js in ONBOARD_SCREENS + FRESH_SCREENS:
            try:
                if js: pg.evaluate("() => { " + js + " }")
            except Exception as e: errs.append(f"{name}: {str(e)[:160]}")
            pg.wait_for_timeout(250); pg.evaluate("window.scrollTo(0,0)"); pg.evaluate(GORSEL_BEKLE)
            # v49 (b2): #onboard sabit konumlu tam ekran katman; tam sayfa çekimi arkadaki uygulamayı da (1480 px) gösteriyordu → kurulum ekranları yalnız görünür alan (390×844)
            pg.screenshot(path=os.path.join(out_dir, name + ".png"), full_page=not name.startswith("ob-"))
            res[name] = pg.evaluate(AUDIT_JS, "#onboard" if name.startswith("ob-") else None)
        b.close()
    return res, errs

def shoot_en(root, out_dir, scheme):
    """v47: İngilizce Beslenme + Profil ekranları (yalnız ölçüm; piksel karşılaştırması yok)."""
    from playwright.sync_api import sync_playwright
    os.makedirs(out_dir, exist_ok=True); res = {}; errs = []
    with server(root) as url, sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=1, is_mobile=True, has_touch=True, color_scheme=scheme, locale="en-GB")
        ctx.add_init_script(EN_INIT)
        pg = ctx.new_page(); pg.clock.set_fixed_time(FIXED_TIME)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(url); pg.wait_for_timeout(400); pg.evaluate("(localStorage.clear(), void indexedDB.deleteDatabase('aykplus'))"); pg.reload(); pg.wait_for_timeout(400)
        pg.evaluate(SEED); pg.wait_for_timeout(250)
        for name, js in EN_SCREENS:
            if name == "en-n-bugun": pg.evaluate("setLang('en')"); pg.evaluate("loadFoodsEn()"); pg.wait_for_function("typeof USDA_EN !== 'undefined'"); pg.wait_for_timeout(300)   # v51: besin adları yüklensin
            try: pg.evaluate("() => { " + js + " }")
            except Exception as e: errs.append(f"{name}: {str(e)[:160]}")
            pg.wait_for_timeout(220); pg.evaluate("window.scrollTo(0,0)"); pg.evaluate(GORSEL_BEKLE)
            pg.screenshot(path=os.path.join(out_dir, name + ".png"), full_page=not name.startswith(PF_VIEW_ONLY))
            res[name] = pg.evaluate(AUDIT_JS, EN_ROOT.get(name)); res[name]["trtext"] = pg.evaluate(TR_WORD_SCAN_JS, EN_ROOT.get(name))   # v52
        b.close()
    return res, errs

def shoot_en_fresh(root, out_dir, scheme):
    """v50: İngilizce kurulum 1–7 (tohumsuz, AYK_TEST_EN, dil kurulumdan seçilir; görünür alan çekimi)."""
    from playwright.sync_api import sync_playwright
    os.makedirs(out_dir, exist_ok=True); res = {}; errs = []
    with server(root) as url, sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=1, is_mobile=True, has_touch=True, color_scheme=scheme, locale="en-GB")
        ctx.add_init_script(SPLASH_ANIM)   # v52: bayraksız (İngilizce herkese açık)
        pg = ctx.new_page(); pg.clock.set_fixed_time(FIXED_TIME)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(url); pg.wait_for_timeout(400); pg.evaluate("(localStorage.clear(), void indexedDB.deleteDatabase('aykplus'))"); pg.reload(); pg.wait_for_timeout(700)
        for name, js in EN_ONBOARD_SCREENS:
            try:
                if js: pg.evaluate("() => { " + js + " }")
            except Exception as e: errs.append(f"{name}: {str(e)[:160]}")
            pg.wait_for_timeout(250); pg.evaluate("window.scrollTo(0,0)"); pg.evaluate(GORSEL_BEKLE)
            pg.screenshot(path=os.path.join(out_dir, name + ".png"), full_page=False)
            res[name] = pg.evaluate(AUDIT_JS, "#onboard"); res[name]["trtext"] = pg.evaluate(TR_WORD_SCAN_JS, "#onboard")   # v52
        b.close()
    return res, errs

def pixdiff(a_dir, b_dir, fark_dir):
    from PIL import Image, ImageChops
    rows = []
    for name in [n for n, _ in SCREENS] + FIXED_NAMES:
        a, b = os.path.join(a_dir, name + ".png"), os.path.join(b_dir, name + ".png")
        if not (os.path.exists(a) and os.path.exists(b)):
            rows.append((name, "yeni ekran", "karşılaştırma yok (önceki commit'te bu ekran yok)" if name in FIXED_NAMES else "eksik")); continue
        ia, ib = Image.open(a).convert("RGB"), Image.open(b).convert("RGB")
        if ia.size != ib.size:
            rows.append((name, "boyut", f"{ia.size[1]} → {ib.size[1]} px yükseklik")); continue
        d = ImageChops.difference(ia, ib); box = d.getbbox()
        if not box: continue
        px = sum(1 for v in d.convert("L").get_flattened_data() if v > 8) if hasattr(Image.Image, "get_flattened_data") else sum(1 for v in d.convert("L").getdata() if v > 8)
        if px == 0: continue   # gözle görülmeyen kenar yumuşatma farkı
        os.makedirs(fark_dir, exist_ok=True)
        x0, y0, x1, y1 = box; pad = 30
        c = (max(0, x0 - pad), max(0, y0 - pad), min(ia.width, x1 + pad), min(ia.height, y1 + pad, y0 + 900))
        w, h = c[2] - c[0], c[3] - c[1]
        im = Image.new("RGB", (w * 2 + 10, h), "red"); im.paste(ia.crop(c), (0, 0)); im.paste(ib.crop(c), (w + 10, 0))
        im.save(os.path.join(fark_dir, name + ".png"))
        rows.append((name, "fark", f"{px} piksel, alan {box}"))
    return rows

PERF_SEED = r"""() => {
  const D = 864e5, now = Date.now(), key = t => todayStr(new Date(t));
  const ex = ["Barbell Bench Press","Lat Pulldown","Romanian Deadlift","Back Squat","Cable Lateral Raise","Incline Dumbbell Press","Seated Row","Leg Press","Triceps Pushdown","Preacher Curl"];
  state.workoutLogs = []; state.exerciseHistory = {};
  for (let i = 0; i < 156; i++) { const ts = now - (365 - i * 2.34) * D, logId = "l" + i;
    ex.slice((i % 2) * 5, (i % 2) * 5 + 5).forEach((name, j) => { const kg = 40 + j * 10 + i * 0.3;
      (state.exerciseHistory[exKey(name)] = state.exerciseHistory[exKey(name)] || []).push({ ts, logId, kind: "weight", name, sets: [{ kg, reps: 8 }, { kg, reps: 8 }, { kg, reps: 7 }, { kg, reps: 6 }] }); });
    state.workoutLogs.push({ id: logId, ts, date: fmtDate(ts), dayName: "Gün", volume: 9000, sets: 20, cardioMin: 0, cardioKm: 0, prs: 0, durationMin: 60 }); }
  state.weightLogs = []; for (let i = 365; i >= 1; i -= 2) state.weightLogs.push({ date: fmtDate(now - i * D), weight: 100 - (365 - i) * 0.03, ts: now - i * D });
  state.measurements = []; for (let i = 52; i >= 1; i--) state.measurements.push({ ts: now - i * 7 * D, bel: 105 - i * 0.1, kol: 40 });
  state.dailyLogs = {}; for (let i = 1; i <= 365; i++) state.dailyLogs[key(now - i * D)] = { kcal: 2400, p: 190, eatenKcal: 2300, eatenP: 180, mealsDone: 4, mealsTotal: 4, water: 3, calTarget: 2400, proTarget: 190 };
  state.mobilityLog = {}; for (let i = 1; i <= 365; i += 2) state.mobilityLog[key(now - i * D)] = ["Couch Stretch"];
  renderAll();
}"""

def perf(root):
    from playwright.sync_api import sync_playwright
    out = {}
    with server(root) as url, sync_playwright() as p:
        b = p.chromium.launch()
        for rate in (1, 4):
            ctx = b.new_context(locale="tr-TR", viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, color_scheme="dark")
            ctx.add_init_script(TEST_INIT)
            pg = ctx.new_page(); cdp = ctx.new_cdp_session(pg)
            pg.goto(url); pg.wait_for_timeout(400); pg.evaluate(PERF_SEED); pg.wait_for_timeout(200)
            cdp.send("Emulation.setCPUThrottlingRate", {"rate": rate})
            loads = []
            for _ in range(3):
                pg.reload(); pg.wait_for_load_state("load")
                loads.append(pg.evaluate("Math.round(performance.getEntriesByType('navigation')[0].loadEventEnd)"))
            r = {"açılış": sorted(loads)[1]}
            for tab in ["nutrition", "gym", "mobility", "progress"]:
                pg.evaluate(f"switchTab('{tab}')"); pg.wait_for_timeout(80)
                r[tab] = pg.evaluate("(() => { const t = []; for (let i = 0; i < 12; i++) { const a = performance.now(); renderAll(); t.push(performance.now() - a); } t.sort((x, y) => x - y); return Math.round(t[6] * 10) / 10; })()")
            r["kayıt KB"] = pg.evaluate("Math.round(JSON.stringify(state).length / 1024)")
            out[f"{rate}x"] = r; ctx.close()
        b.close()
    return out

def main():
    shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
    print("• derleniyor…"); r = subprocess.run(["node", "scripts/build.mjs"], cwd=REPO, capture_output=True, text=True, encoding="utf-8")
    print("  " + (r.stdout.strip().splitlines() or ["?"])[-1])
    if r.returncode: print(r.stderr); sys.exit(1)
    old, rev = head_tree()
    lines = ["# AYK+ kontrol raporu", "", f"Karşılaştırma: son commit (`{rev}`) → çalışma kopyası.", ""]
    problem = False
    for scheme in ["dark", "light"]:
        tr = "koyu" if scheme == "dark" else "aydınlık"
        print(f"• {tr}: ekranlar (önce)…"); _, e0 = shoot(old, os.path.join(OUT, "onceki", scheme), scheme)
        shoot_fresh(old, os.path.join(OUT, "onceki", scheme), scheme)   # v54: kurulum ve boş başlangıç ekranlarının önceki hâli de çekilir
        print(f"• {tr}: ekranlar (şimdi)…"); audit, e1 = shoot(REPO, os.path.join(OUT, "simdi", scheme), scheme)
        fa, f1 = shoot_fresh(REPO, os.path.join(OUT, "simdi", scheme), scheme); audit.update(fa); e1 = e1 + f1
        print(f"• {tr}: İngilizce ekranlar…"); fe, f2 = shoot_en(REPO, os.path.join(OUT, "simdi", scheme), scheme); audit.update(fe); e1 = e1 + f2
        fo, f3 = shoot_en_fresh(REPO, os.path.join(OUT, "simdi", scheme), scheme); audit.update(fo); e1 = e1 + f3
        if scheme == "dark":   # inceleme için İngilizce ekran görüntüleri
            sd = os.path.join(REPO, "tests", "shots"); os.makedirs(sd, exist_ok=True)
            for n, _ in EN_SCREENS + EN_ONBOARD_SCREENS: shutil.copy(os.path.join(OUT, "simdi", scheme, n + ".png"), os.path.join(sd, ("v53_" if n.startswith("en-u-") else "v51_" if n.startswith("en-n-besin-") else "v50_" if n.startswith(("en-p-", "en-ob-")) else "v49_" if n.startswith("en-m-") else "v48_" if n.startswith("en-g-") else "v47_") + n.replace("en-", "en_", 1).replace("-", "_") + ".png"))
        rows = pixdiff(os.path.join(OUT, "onceki", scheme), os.path.join(OUT, "simdi", scheme), os.path.join(OUT, "fark", scheme))
        lines += [f"## Tema: {tr}", "", f"### Görsel farklar ({len(rows)} / {len(SCREENS) + len(FIXED_NAMES)} ekran)", ""]
        lines += [f"- `{n}`: {k} — {d}" for n, k, d in rows] or ["- Fark yok: bütün ekranlar birebir aynı."]
        lines += ["", "### Ölçüm (şimdiki hâl)", ""]
        bad = 0
        for name, a in audit.items():
            items = []
            if a["overflow"] > 0: items.append(f"yatay taşma {a['overflow']} px")
            items += [f"okunurluk {c['r']}/{c['need']} “{c['t']}” ({c['at']})" for c in {(c['t'], c['at']): c for c in a["contrast"]}.values()]
            items += [f"Türkçe metin “{h['t']}” ({h['m']}, {h['at']})" for h in a.get("trtext", [])[:3]]   # v52: yalnız İngilizce ekranlarda
            items += [f"küçük yazı {t['fs']} px “{t['t']}”" for t in a["tiny"][:3]]
            items += [f"dokunma alanı {s['w']}×{s['h']} “{s['t']}”" for s in a["small"] if not s["at"].endswith("polygon")][:4]
            if items: bad += 1; lines.append(f"- `{name}`: " + "; ".join(items[:6]))
        if not bad: lines.append("- Sorun yok (okunurluk, 44 px, 11 px altı yazı, yatay taşma; İngilizce ekranlarda Türkçe metin).")
        if e1: lines += ["", "### Sayfa hataları", ""] + [f"- {e}" for e in e1]; problem = True
        problem = problem or bad > 0
        lines.append("")
    if not HIZLI:
        print("• hız ölçümü…"); p0, p1 = perf(old), perf(REPO)
        lines += ["## Hız (1 yıllık veri, her dokunuştaki yeniden çizim, ms)", "", "| | önce 1× | şimdi 1× | önce 4× | şimdi 4× |", "|---|---|---|---|---|"]
        for k in ["açılış", "nutrition", "gym", "mobility", "progress", "kayıt KB"]:
            lines.append(f"| {k} | {p0['1x'][k]} | {p1['1x'][k]} | {p0['4x'][k]} | {p1['4x'][k]} |")
        lines += ["", "4× = işlemci 4 kat yavaşlatılmış (eski telefon). 100 ms üstü gecikme hissedilir.", ""]
    open(os.path.join(OUT, "RAPOR.md"), "w", encoding="utf-8").write("\n".join(lines))
    print("\n".join(lines))
    print(f"\nRapor: build/kontrol/RAPOR.md · fark görselleri: build/kontrol/fark/")
    sys.exit(1 if problem else 0)

if __name__ == "__main__":
    main()
