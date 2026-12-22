import os as _o, sys as _s; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); from ortak_tohum import TEST_INIT, with_defaults
import os, sys
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SHOTS = os.path.join(os.path.dirname(__file__), "shots")
os.makedirs(SHOTS, exist_ok=True)
import subprocess, time, json, datetime
srv=subprocess.Popen([sys.executable, '-m','http.server','8765'],cwd=REPO,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
DAY=86400000; now=int(time.time()*1000)
errs=[]; prompts=[]
def st(pg): return pg.evaluate("aykStoredState()")
def ov(pg,tag):
    w=pg.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]"); print(tag,"overflow" if w[0]>w[1] else "ok",w)
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(locale="tr-TR", color_scheme="dark", viewport={"width":375,"height":812},device_scale_factor=2,is_mobile=True,has_touch=True); ctx.add_init_script(TEST_INIT)
    pg=ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
    def on_dialog(d):
        if d.type=="prompt" and prompts: d.accept(prompts.pop(0))
        else: d.accept()
    pg.on("dialog", on_dialog)
    pg.goto("http://localhost:8765/index.html"); pg.wait_for_timeout(300)
    # ---------- 1) sıradaki gün (dayId ile ve eski isimle)
    pg.evaluate("s=>localStorage.setItem('ayk_plus_v5_state', s)", json.dumps(with_defaults({"activeTab":"gym","workoutLogs":[{"id":"w1","ts":now-2*DAY,"dayId":"upperA","dayName":"1. GÜN: Üst Vücut A","sets":10,"volume":1000}]})))
    pg.reload(); pg.wait_for_timeout(300)
    print("next by id -> active:", pg.evaluate("state.activeWorkoutDayIdx"), "badge:", pg.evaluate("state.workoutDays[nextDayIdx()].name"))
    pg.evaluate("s=>localStorage.setItem('ayk_plus_v5_state', s)", json.dumps(with_defaults({"activeTab":"gym","workoutLogs":[{"ts":now-2*DAY,"dayName":"4. GÜN: Alt Vücut B","sets":10,"volume":1000}]})))
    pg.reload(); pg.wait_for_timeout(300)
    print("next by legacy name (day4 -> wraps to day1):", pg.evaluate("state.activeWorkoutDayIdx"))
    # ---------- 2) aktif set halkası + otomatik kaydırma + süre
    pg.evaluate("(localStorage.clear(), void indexedDB.deleteDatabase('aykplus'))"); pg.reload(); pg.click("#navBtnGym"); pg.wait_for_timeout(200); pg.evaluate("startWorkout()"); pg.wait_for_timeout(150)
    print("ring on first set:", pg.locator("#exCard_0 .ring-inset").count(), "elapsed:", pg.inner_text("#gymElapsed"))  # v33: gizli eski özet kutusu kaldırıldı
    for i in range(3): pg.locator(f'[onclick="toggleSetDone(0, {i})"]').tap(); pg.wait_for_timeout(80)
    pg.wait_for_timeout(700)
    top=pg.evaluate("$('exCard_1').getBoundingClientRect().top")
    print("after finishing ex0 -> ex1 card top:", round(top), "(~150 = scrolled into view)", "ring now in ex1:", pg.locator("#exCard_1 .ring-inset").count())
    print("started:", bool(st(pg)["workoutStartedAt"]), "elapsed text:", pg.inner_text("#gymElapsed"))
    pg.evaluate("()=>{state.workoutStartedAt = Date.now()-45*60000; saveState();}")
    pg.locator("button", has_text="Antrenmanı Bitir ve Kaydet").first.click(); pg.click("#uiDlgOk"); pg.wait_for_timeout(300); pg.evaluate("closeModal('finishModal')")   # v57: bitişte özet penceresi açılır; sonraki dokunuşlar için kapatılır
    s=st(pg); print("log duration:", s["workoutLogs"][-1]["durationMin"], "dayId:", s["workoutLogs"][-1]["dayId"], "startedAt cleared:", s["workoutStartedAt"])
    print("toast has share:", pg.locator("#toastWrap button", has_text="Paylaş").count())
    pg.evaluate("setGymView('history')"); pg.wait_for_timeout(100); print("history:", pg.inner_text("#workoutHistoryList").replace("\n"," | ")[:160])
    # ---------- 3) paylaşım kartı
    pg.locator('[onclick="openShareCard(0)"]').tap(); pg.wait_for_selector("#shareTrack img[src]", timeout=8000)   # v67: yeni paylaşım penceresi
    src=pg.get_attribute("#shareTrack img[src]","src"); print("share img:", bool(src))
    data=pg.evaluate("""async()=>{const r=await fetch(document.querySelector('#shareTrack img[src]').src); const b=await r.blob(); const fr=new FileReader(); return await new Promise(res=>{fr.onload=()=>res(fr.result); fr.readAsDataURL(b);});}""")
    import base64; open(SHOTS+'/v8_share.png','wb').write(base64.b64decode(data.split(',')[1]))
    pg.click("#shareClose")
    # ---------- 4) geri al: hareket sil
    n0=len(st(pg)["workoutDays"][st(pg)["activeWorkoutDayIdx"]]["exercises"])
    pg.evaluate("removeExercise(0)"); pg.wait_for_timeout(150)
    n1=len(st(pg)["workoutDays"][st(pg)["activeWorkoutDayIdx"]]["exercises"])
    pg.locator("#toastWrap button", has_text="Geri al").first.click(); pg.wait_for_timeout(150)
    n2=len(st(pg)["workoutDays"][st(pg)["activeWorkoutDayIdx"]]["exercises"])
    print("undo exercise:", n0, "->", n1, "->", n2)
    # log sil + geri al
    h0=len(st(pg)["exerciseHistory"]); pg.locator('[onclick="deleteWorkoutLog(0)"]').tap(); pg.wait_for_timeout(150)
    print("log deleted:", len(st(pg)["workoutLogs"]), "hist keys:", len(st(pg)["exerciseHistory"]))
    pg.locator("#toastWrap button", has_text="Geri al").first.click(); pg.wait_for_timeout(150)
    print("log restored:", len(st(pg)["workoutLogs"]), "hist keys:", len(st(pg)["exerciseHistory"]), "(was", h0, ")")
    # ---------- 5) öğün planları
    pg.click("#navBtnNutrition"); pg.wait_for_timeout(200)
    pg.wait_for_timeout(50)
    s=st(pg); print("sep on:", s["settings"]["separatePlans"], "restMeals:", len(s["restMeals"]), "label:", pg.inner_text("#planSub"))
    pg.click("#btnRest"); pg.wait_for_timeout(200)
    print("rest label:", pg.inner_text("#planSub"))
    pg.evaluate("quickAdd(0, 'yulaf', 50)"); pg.wait_for_timeout(200)   # v33: eski besin seçici kaldırıldı (arayüzde yolu yoktu)
    s=st(pg); print("rest meal0:", [i["foodId"] for i in s["restMeals"][0]["items"]], "| train meal0:", [i["foodId"] for i in s["meals"][0]["items"]])
    pg.evaluate("openMealModal()"); pg.fill("#mmName","5. Öğün: Gece"); pg.fill("#mmNote","Kazein"); pg.click("#mealModal >> text=Kaydet"); pg.wait_for_timeout(200)
    s=st(pg); print("added meal:", s["restMeals"][-1]["title"], len(s["restMeals"]), "train still:", len(s["meals"]))
    pg.evaluate("setNutriView('menus'); toggleMenuMeal(0)"); pg.wait_for_timeout(100)
    pg.locator('[onclick="copyMeal(0)"]').first.tap(); pg.wait_for_timeout(150)
    s=st(pg); print("copied to train:", len(s["meals"]), s["meals"][-1]["title"])
    pg.locator('[onclick="deleteMeal(0)"]').tap(); pg.wait_for_timeout(150)
    print("deleted rest meal:", len(st(pg)["restMeals"]))
    pg.locator("#toastWrap button", has_text="Geri al").first.click(); pg.wait_for_timeout(150)
    print("undo meal:", len(st(pg)["restMeals"]), st(pg)["restMeals"][0]["title"][:20])
    pg.screenshot(path=""+SHOTS+"/v8_nut.png", full_page=False)
    # ---------- 6) takviyeler
    pg.evaluate("setNutriView('today')"); pg.wait_for_timeout(100)
    pg.locator('#suppList button', has_text="Düzenle").click(); pg.wait_for_timeout(100)
    pg.locator('#suppList button', has_text="+ Ekle").click(); pg.wait_for_timeout(100)
    pg.fill("#uiDlgInput", "💊 D3 Vitamini"); pg.click("#uiDlgOk"); pg.wait_for_timeout(100)   # v21: temalı metin penceresi
    pg.locator('#suppList button[aria-label*="Greens sil"]').click(); pg.wait_for_timeout(100)
    pg.locator('#suppList button', has_text="Bitti").click(); pg.wait_for_timeout(100)
    pg.locator('#suppList button', has_text="D3").click(); pg.wait_for_timeout(100)
    s=st(pg); print("supps:", [x["name"] for x in s["supplementList"]], s["supplements"])
    print("supp buttons:", pg.inner_text("#suppList").replace("\n"," | "))
    ov(pg,"nutrition")
    # ---------- 7) ölçüler
    pg.click("#navBtnProgress"); pg.wait_for_timeout(200); pg.evaluate("setProgressView('kilo')"); pg.wait_for_timeout(150)  # v29: ölçüler Kilo alt sekmesinde
    pg.locator("#pMeasure >> text=Ölçü ekle").first.click(); pg.fill("#ms_bel","95,5"); pg.fill("#ms_kol","38"); pg.click("#chartModal >> text=Kaydet"); pg.wait_for_timeout(200)
    pg.evaluate("()=>{state.measurements.unshift({ts:Date.now()-14*86400000, bel:98, kol:37.5, gogus:110}); renderAll();}")
    pg.wait_for_timeout(200)
    txt=pg.locator("#pMeasure").inner_text().replace("\n"," | ")
    print("measure card:", txt[:260])
    pg.locator("#pMeasure").screenshot(path=""+SHOTS+"/v8_measure.png")
    ov(pg,"progress")
    # rollover resets supps
    pg.evaluate("()=>{const s=aykStoredState(); s.today='2026-10-01'; localStorage.setItem('ayk_plus_v5_state', JSON.stringify(s));}")
    pg.reload(); pg.wait_for_timeout(300)
    s=st(pg); print("rollover supps:", s["supplements"], "restMeals done:", [m["done"] for m in s["restMeals"]][:2], "dailyLog supps:", s["dailyLogs"]["2026-10-01"]["supps"])
    b.close()
srv.terminate(); print("ERRORS:", errs or "none")
sys.exit(1 if errs else 0)
