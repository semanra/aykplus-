# v98: kilit ekranı ve ada düğmeleri. Sahte AykLive, ios/App/App/AykLiveCore.swift ile AYNI kuralları uygular:
# istekleri sıra numarasıyla saklar (localStorage: "uygulama kapansa da durur"), işlenmemiş istek varken yeni planı kabul etmez.
import os, sys, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak_tohum import TEST_INIT
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PORT = 8898
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
from playwright.sync_api import sync_playwright
errs = []; fails = []
def check(cond, label):
    print(("ok   " if cond else "FAIL ") + label)
    if not cond: fails.append(label)
URL = f"http://localhost:{PORT}/index.html"
FAKE = """(() => {
  const K = 'sahte_canli', load = () => JSON.parse(localStorage.getItem(K) || '{"seq":0,"ev":[],"card":null,"prev":null}'), save = s => localStorage.setItem(K, JSON.stringify(s));
  const F = window.__f = { starts: 0, ends: 0, takes: 0, acks: [], pend: 0, sched: [], cancel: 0, cb: null, failAck: false, slowTake: 0, load, save };
  const say = () => { if (F.cb) F.cb(); };
  const push = (s, k, id, ends, lb) => { s.seq++; s.ev.push({ n: s.seq, k, id, at: Date.now(), ends, lb }); };
  // ---- telefon tarafı (Swift) ----
  F.done = (id, quiet) => { const s = load(), c = s.card, now = Date.now(); if (!c || !c.steps || !c.steps[0] || c.steps[0].id !== id || c.endsAt > now) return false;
    const st = c.steps.shift(); s.prev = st; c.endsAt = st.rest > 0 ? now + st.rest * 1000 : 0; c.lb = st.lb; push(s, 'done', id, c.endsAt, st.lb); save(s); if (!quiet) say(); return true; };
  F.undo = quiet => { const s = load(), c = s.card; if (!s.prev) return false; c.steps.unshift(s.prev); push(s, 'undo', s.prev.id, 0, ''); s.prev = null; c.endsAt = 0; save(s); if (!quiet) say(); return true; };
  F.plus = quiet => { const s = load(), c = s.card; c.endsAt += 15000; push(s, 'rest', '', c.endsAt, c.lb); save(s); if (!quiet) say(); };
  F.skip = quiet => { const s = load(), c = s.card; c.endsAt = 0; push(s, 'rest', '', 0, ''); save(s); if (!quiet) say(); };
  F.hide = v => { Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => v ? 'hidden' : 'visible' }); document.dispatchEvent(new Event('visibilitychange')); };
  window.Capacitor = { isNativePlatform: () => true, Plugins: {
    StatusBar: { setStyle: async () => {} },
    AykICloud: { status: async () => ({ available: false }), write: async () => { const e = new Error('u'); e.code = 'unavailable'; throw e; }, read: async () => { throw new Error('x'); } },
    LocalNotifications: { checkPermissions: async () => ({ display: 'granted' }), requestPermissions: async () => ({ display: 'granted' }),
      schedule: async o => { F.sched.push(...o.notifications.filter(n => n.id === 7001)); return {}; }, cancel: async o => { if (o.notifications.some(n => n.id === 7001)) F.cancel++; }, removeDeliveredNotifications: async () => {} },
    Haptics: { impact: async () => {}, notification: async () => {} },
    AykLive: {
      addListener: (n, cb) => { F.cb = cb; },
      start: async o => { const s = load(); if (s.ev.length) { F.pend++; return { pending: true }; } F.starts++; if (!s.prev || s.prev.id !== o.undo) s.prev = null; s.card = JSON.parse(JSON.stringify(o)); save(s); return { ok: true }; },
      end: async () => { const s = load(); if (s.ev.length) { F.pend++; return { pending: true }; } F.ends++; s.card = null; s.prev = null; save(s); return {}; },
      take: async () => { F.takes++; if (F.slowTake) await new Promise(r => setTimeout(r, F.slowTake)); return { events: load().ev }; },
      ack: async o => { if (F.failAck) throw new Error('ack'); const s = load(); F.acks.push(o.upTo); s.ev = s.ev.filter(e => e.n > o.upTo); save(s); return {}; }
    } } };
})();"""
W = "(kg, reps, x) => ({ kg, reps, target: '8–12', done: false, ...(x || {}) })"
# iki gün: düz + ısınma + drop set, süperset, süreli, kardiyo
DAYS = """() => { const w = """ + W + """;
  state.workoutDays = [
    { id: 'd1', name: 'Üst Vücut A', exercises: [
      { name: 'Bench Press', kind: 'weight', targetInfo: '3x 8–12', rest: 90, sets: [w(40, 10, { tp: 'w' }), w(80, 8), w(80, 8), w(60, 12, { tp: 'd' })] },
      { name: 'Lat Pulldown', kind: 'weight', targetInfo: '2x 8–12', rest: 60, ss: 's1', sets: [w(50, 10), w(50, 10)] },
      { name: 'Cable Row', kind: 'weight', targetInfo: '2x 8–12', rest: 75, ss: 's1', sets: [w(55, 10), w(55, 10)] },
      { name: 'Plank', kind: 'time', targetInfo: '2x 45 sn', rest: 30, sets: [{ sec: 45, target: '45 sn', done: false }, { sec: 45, target: '45 sn', done: false }] },
      { name: 'Koşu Bandı', kind: 'cardio', targetInfo: '', sets: [{ min: 10, km: 0, lvl: '', done: false }] } ] },
    { id: 'd2', name: 'Alt Vücut', exercises: [{ name: 'Squat', kind: 'weight', targetInfo: '2x 5', rest: 120, sets: [w(100, 5), w(100, 5)] }] } ];
  state.activeWorkoutDayIdx = 0; state.workoutLogs = []; state.workoutStartedAt = 0; state.gymActive = false; state = normalizeState(state); renderAll(); }"""
def boot(pg): pg.wait_for_function("window.aykBooted === true"); pg.wait_for_timeout(150)
def card(pg): return pg.evaluate("window.__f.load().card")
def flush(pg): pg.wait_for_timeout(520)
def dones(pg): return pg.evaluate("state.workoutDays.map(d => d.exercises.map(e => e.sets.map(s => s.done ? 1 : 0).join('')).join(' '))")
def disk(pg): return pg.evaluate("""() => new Promise(r => { const q = indexedDB.open('aykplus'); q.onsuccess = () => { const d = q.result, g = d.transaction('parts').objectStore('parts').get('workoutDays');
    g.onsuccess = () => { let v = g.result; if (v == null) { const c = d.transaction('parts').objectStore('parts').get('core'); c.onsuccess = () => { r(JSON.parse(c.result).workoutDays.map(x => x.exercises.map(e => e.sets.map(s => s.done ? 1 : 0).join('')).join(' '))); d.close(); }; return; }
      r(JSON.parse(v).map(x => x.exercises.map(e => e.sets.map(s => s.done ? 1 : 0).join('')).join(' '))); d.close(); }; }; })""")
eng = "webkit" if "--webkit" in sys.argv else "chromium"
try:
  with sync_playwright() as p:
    b = getattr(p, eng).launch()
    def page(lang="tr-TR"):
        c = b.new_context(color_scheme="dark", viewport={"width": 390, "height": 844}, locale=lang)
        c.add_init_script(FAKE); c.add_init_script(TEST_INIT)
        g = c.new_page(); g.on("pageerror", lambda e: errs.append(str(e))); g.goto(URL); boot(g); g.evaluate(DAYS); flush(g)
        return c, g

    # ===== 1) Kart antrenmanla açılır, kapanır =====
    c, pg = page()
    check(card(pg) is None, "antrenman yokken kart yok")
    pg.evaluate("switchTab('gym'); startWorkout()"); flush(pg)
    k = card(pg)
    check(k and k["endsAt"] == 0 and len(k["steps"]) == 11 and k["since"] == pg.evaluate("state.workoutStartedAt"), "antrenman başlayınca kart: 11 set, sayaç yok")
    s0 = k["steps"]
    check([s0[0]["ex"], s0[0]["set"], s0[0]["val"]] == ["Bench Press", "Isınma 1/1", "40 kg × 10"], "ilk adım ısınma: " + str(s0[0]))
    check([s0[1]["set"], s0[1]["n"], s0[1]["val"]] == ["Set 1/3", "1/3", "80 kg × 8"], "çalışma seti ayrı sayılır (Set 1/3)")
    check(s0[-1]["set"] == "Kardiyo" and s0[-1]["val"] == "10 dk" and s0[8]["val"] == "45 sn", "süreli ve kardiyo değerleri")
    check(k["labels"] == {"complete": "Seti tamamla", "plus": "+15 sn", "skip": "Atla", "skipLong": "Dinlenmeyi atla", "undo": "Geri al"} and k["doneLine"] == "10 set · Bitirmek için dokun" and k["doneTitle"] == "Üst Vücut A", "metinler")
    n0 = pg.evaluate("__f.starts"); pg.evaluate("renderAll(); renderAll()"); flush(pg)
    check(pg.evaluate("__f.starts") == n0, "değişmeyen kart yeniden gönderilmez")
    pg.evaluate("exitActiveWorkout()"); flush(pg)
    check(card(pg) is None, "set yapmadan çıkınca kart kapanır")
    c.close()

    # ===== 2) Plan = uygulamanın kendi davranışı (sıra ve dinlenme, süperset / ısınma / drop dahil) =====
    c, pg = page()
    r = pg.evaluate("""() => { startWorkout(); const bad = []; let n = 0;
      while (true) { const plan = livePlan(); if (!plan.steps.length) break; if (++n > 30) { bad.push('bitmiyor'); break; }
        const st = plan.steps[0], p = liveFind(st.id), nx = plan.steps[1]; stopTimer();
        toggleSetDone(p.e, p.s);
        const sec = timer.running ? Math.round((timer.endAt - Date.now()) / 1000) : 0;
        if (sec !== st.rest) bad.push(st.id + ' dinlenme ' + sec + ' ≠ ' + st.rest);
        if (timer.running && timer.label !== st.lb) bad.push('etiket ' + timer.label);
        if (timer.running && ntNextText() !== st.nb) bad.push('sıradaki ' + ntNextText() + ' ≠ ' + st.nb);
        const after = livePlan().steps[0]; if ((after && after.id) !== (nx && nx.id)) bad.push('sıra ' + (after && after.id) + ' ≠ ' + (nx && nx.id)); }
      stopTimer(); return { bad, n }; }""")
    check(r["n"] == 11 and not r["bad"], "kartın sırası, dinlenmesi ve bildirimi uygulamayla aynı " + str(r["bad"]))
    flush(pg); k = card(pg)
    check(k and k["steps"] == [] and k["doneHead"] == "Bütün setler tamam" and "GÜN" not in k["doneTitle"], "bütün setler bitince 'Bütün setler tamam'" + " · " + k["doneTitle"])
    c.close()

    # ===== 3) Telefon kilitliyken: tamamla → dinlenme → +15 → atla =====
    c, pg = page()
    pg.evaluate("switchTab('gym'); startWorkout()"); flush(pg)
    pg.evaluate("__f.hide(true)")
    id0 = card(pg)["steps"][0]["id"]
    pg.evaluate("id => __f.done(id)", id0); pg.wait_for_timeout(250)
    check(dones(pg)[0].startswith("1000"), "kilit ekranından set tamamlandı")
    check(disk(pg)[0].startswith("1000") and pg.evaluate("__f.load().ev.length") == 0, "diske yazıldıktan sonra istek silindi")
    e1 = card(pg)["endsAt"]
    check(pg.evaluate("timer.running && timer.endAt") == e1 and pg.evaluate("timer.label") == "Dinlenme • Bench Press", "uygulamadaki sayaç kilit ekranındakiyle aynı ana kuruldu (ısınma: 60 sn)")
    check(card(pg)["undo"] == id0 and pg.evaluate("__f.load().prev.id") == id0, "geri al oku duruyor")
    check(pg.evaluate("new Date(__f.sched.at(-1).schedule.at).getTime()") == e1, "bildirim aynı ana kurulu")
    pg.evaluate("__f.plus()"); pg.wait_for_timeout(200)
    check(pg.evaluate("timer.endAt") == e1 + 15000, "+15 sn uygulamaya geçti")
    pg.evaluate("__f.undo()"); pg.wait_for_timeout(200)
    check(dones(pg)[0].startswith("0000") and not pg.evaluate("timer.running") and pg.evaluate("state.workoutStartedAt") > 0, "geri al: set açıldı, dinlenme durdu, antrenman saati durdu değil")
    check(card(pg)["steps"][0]["id"] == id0 and card(pg)["undo"] == "", "kart aynı sete döndü, ikinci geri al yok")
    pg.evaluate("id => __f.done(id)", id0); pg.wait_for_timeout(200)
    pg.evaluate("__f.skip()"); pg.wait_for_timeout(200)
    check(not pg.evaluate("timer.running") and card(pg)["endsAt"] == 0 and card(pg)["steps"][0]["set"] == "Set 1/3", "atla: sıradaki set kartı")
    # uygulamada set işaretlenince geri al oku kalkar
    pg.evaluate("__f.hide(false)"); pg.wait_for_timeout(200)
    pg.evaluate("toggleSetDone(0, 1)"); flush(pg)
    check(card(pg)["undo"] == "" and pg.evaluate("__f.load().prev") is None, "uygulamada set yapınca kilit ekranının geri al oku kalkar")
    c.close()

    # ===== 4) Uygulama kapalıyken: 3 set + geri al; açılışta bir kez işlenir =====
    c, pg = page()
    pg.evaluate("state.workoutLogs = [{ id: 'w1', ts: Date.now() - 86400000, dayId: 'd1', dayName: 'Üst Vücut A', sets: 3, volume: 0, prs: 0, summary: '' }]; selectWorkoutDay(0); switchTab('gym'); startWorkout()"); flush(pg)
    pg.wait_for_timeout(300)
    pg.evaluate("""() => { const F = __f; F.cb = null; for (let i = 0; i < 2; i++) { F.done(F.load().card.steps[0].id, true); if (i < 1) { const s = F.load(); s.card.endsAt = 0; F.save(s); } } F.undo(true); F.done(F.load().card.steps[0].id, true); }""")
    ends = card(pg)["endsAt"]
    check(pg.evaluate("__f.load().ev.map(e => e.k).join()") == "done,done,undo,done", "kapalıyken 4 istek birikti")
    pg.reload(); boot(pg); pg.wait_for_timeout(250)
    check(pg.evaluate("activeDay().id") == "d1", "açılışta sıradaki gün (d2) değil, antrenmanı yapılan gün açık")
    check(dones(pg) == ["1100 00 00 00 0", "00"], "iki set işlendi: " + str(dones(pg)))
    check(pg.evaluate("timer.running && timer.endAt") == ends and pg.evaluate("timer.label") == "Dinlenme • Bench Press", "dinlenme kaldığı yerden sürüyor")
    check(pg.evaluate("state.gymActive && state.gymView") == "today" and pg.evaluate("__f.load().ev.length") == 0, "antrenman ekranı açık, istekler silindi")
    check(card(pg)["steps"][0]["set"] == "Set 2/3", "kart uygulamayla aynı yerde")
    # aynı istekler ikinci kez gelirse (kayıt yazıldı ama silme isteği ulaşmadı)
    pg.evaluate("""() => { const F = __f; F.failAck = true; const s = F.load(); s.card.endsAt = 0; F.save(s); F.cb = () => {}; F.done(s.card.steps[0].id, true); }"""); pg.evaluate("liveTake()"); pg.wait_for_timeout(200)
    d1 = dones(pg); st = pg.evaluate("state.workoutStartedAt")
    check(d1[0].startswith("1110") and pg.evaluate("__f.load().ev.length") == 1, "silinemeyen istek duruyor")
    t0 = pg.evaluate("__f.takes"); pg.wait_for_timeout(300)
    check(pg.evaluate("__f.takes") - t0 <= 2, "hata olunca durmadan yinelenmez")
    pg.reload(); boot(pg); pg.wait_for_timeout(250)
    check(dones(pg) == d1 and pg.evaluate("state.workoutStartedAt") == st and pg.evaluate("__f.load().ev.length") == 0, "aynı istek ikinci kez gelince hiçbir şey değişmez, sonra silinir")
    c.close()

    # silinemeyen istek, set elle geri alınınca veya antrenman bitince yeniden işlenmez
    c, pg = page()
    pg.evaluate("switchTab('gym'); startWorkout()"); flush(pg)
    pg.evaluate("() => { __f.failAck = true; __f.cb = null; __f.done(__f.load().card.steps[0].id, true); }"); pg.evaluate("liveTake()"); pg.wait_for_timeout(200)
    check(dones(pg)[0].startswith("1000") and pg.evaluate("__f.load().ev.length") == 1, "set işlendi, istek silinemedi")
    pg.evaluate("() => { toggleSetDone(0, 0); stopTimer(); startTimer(200, 'Dinlenme • Bench Press'); }"); e = pg.evaluate("timer.endAt"); pg.evaluate("liveTake()"); pg.wait_for_timeout(200)
    check(dones(pg)[0].startswith("0000") and pg.evaluate("timer.running && timer.endAt") == e, "elle geri alınan set yeniden işaretlenmedi, sayaç değişmedi")
    pg.evaluate("flushSave(true)"); pg.wait_for_timeout(200); pg.reload(); boot(pg); pg.wait_for_timeout(250)
    check(dones(pg)[0].startswith("0000") and pg.evaluate("__f.load().ev.length") == 0, "yeniden açılınca da işlenmedi, istek silindi")
    check(pg.evaluate("() => { const s = clone(state); s.liveSeen = 'x'; return normalizeState(s).liveSeen; }") == [], "bozuk liveSeen temizlenir")
    # kayıt yazılamıyorsa istek silinmez
    pg.evaluate("() => { switchTab('gym'); startWorkout(); }"); flush(pg)
    pg.evaluate("() => { __f.eski = saveSettled; window.saveSettled = async () => false; __f.cb = null; const s = __f.load(); s.card.endsAt = 0; __f.save(s); __f.done(s.card.steps[0].id, true); }"); pg.evaluate("liveTake()"); pg.wait_for_timeout(200)
    check(pg.evaluate("__f.load().ev.length") == 1, "kaydedilemeyen set isteği silinmedi")
    pg.evaluate("() => { window.saveSettled = __f.eski; }"); pg.evaluate("liveTake()"); pg.wait_for_timeout(200)
    check(pg.evaluate("__f.load().ev.length") == 0 and dones(pg)[0].startswith("1000"), "kayıt düzelince istek silindi, set bir kez işlendi")
    # antrenman sürerken başka güne bakınca kart ✓'li günde kalır
    pg.evaluate("() => { stopTimer(); selectWorkoutDay(1); }"); flush(pg); k = card(pg)
    check(pg.evaluate("activeDay().id") == "d2" and k["steps"][0]["ex"] == "Bench Press", "başka güne bakarken kart süren antrenmanda: " + k["steps"][0]["ex"])
    check(pg.evaluate("ntNextText()").find("Squat") < 0, "bildirimdeki sıradaki set de süren antrenmandan")
    pg.evaluate("() => { __f.done(__f.load().card.steps[0].id, true); }"); pg.evaluate("liveTake()"); pg.wait_for_timeout(200)
    check(dones(pg)[0].startswith("1100") and dones(pg)[1] == "00" and pg.evaluate("activeDay().id") == "d1", "kilit ekranından set doğru güne yazıldı")
    c.close()

    # ===== 4b) Karta dokununca sıradaki set; hepsi bitince kaydetme sorusu; kilosu girilmemiş set; set ekranında geri al =====
    c, pg = page()
    check(pg.evaluate("[setValL({ name: 'Bench Press', kind: 'weight', sets: [{ kg: 0, reps: 10 }] }, 0), setValL({ name: 'Push-Up', kind: 'weight', sets: [{ kg: 0, reps: 10 }] }, 0)]") == ["0 kg × 10", "10 tekrar"], "kilo girilmemişse '0 kg × 10', vücut ağırlığında '10 tekrar'")
    pg.evaluate("switchTab('gym'); startWorkout(); toggleSetDone(0, 0); toggleSetDone(0, 1); toggleSetDone(0, 2); toggleSetDone(0, 3); stopTimer(); toggleSetDone(1, 0); toggleSetDone(2, 0); stopTimer(); selectWorkoutDay(1); openProfile()"); pg.wait_for_timeout(200)
    pg.evaluate("quickRun('gym')"); pg.wait_for_timeout(1100)
    y = pg.evaluate("() => { const p = nextSetPtr(activeDay()), r = setRowEl(p.e, p.s).getBoundingClientRect(); return [activeDay().id, profileIsOpen(), p.e, Math.round((r.top + r.bottom) / 2)]; }")
    check(y[:3] == ["d1", False, 1] and 200 < y[3] < 640, "karta dokununca süren antrenmanın sıradaki seti ekranın ortasında: " + str(y))
    pg.evaluate("window.scrollTo(0, 0)"); pg.evaluate("quickRun('gym')"); pg.wait_for_timeout(1100)
    check(pg.evaluate("() => { const p = nextSetPtr(activeDay()), r = setRowEl(p.e, p.s).getBoundingClientRect(); return r.top > 100 && r.bottom < 760; }"), "Antrenman zaten açıkken de sete gider")
    pg.evaluate("quickRun('finish')"); pg.wait_for_timeout(200); check(not pg.evaluate("!!uiDlg"), "set kaldıysa kaydetme sorusu açılmaz")
    pg.evaluate("() => { activeDay().exercises.forEach(e => e.sets.forEach(s => { s.done = true; })); stopTimer(); renderAll(); }"); pg.evaluate("quickRun('gym')"); pg.wait_for_timeout(150); check(not pg.evaluate("!!uiDlg"), "widget dokunuşu kaydetme sorusu açmaz")
    pg.evaluate("void quickRun('finish')"); pg.wait_for_function("!!uiDlg", timeout=3000); check("Antrenman kaydedilsin mi?" in pg.inner_text("#uiDialog"), "'Bitirmek için dokun' → kaydetme sorusu"); n0 = pg.evaluate("state.workoutLogs.length")
    pg.evaluate("uiDialogDone(true)"); pg.wait_for_function("n => state.workoutLogs.length === n + 1", arg=n0, timeout=5000); check(True, "tek dokunuşla kaydedildi"); c.close()
    c, pg = page()
    pg.evaluate("switchTab('gym'); startWorkout()"); flush(pg); id0 = card(pg)["steps"][0]["id"]
    pg.evaluate("id => __f.done(id)", id0); pg.wait_for_timeout(200); pg.evaluate("__f.skip()"); pg.wait_for_timeout(200)
    check(card(pg)["undo"] == id0 and card(pg)["endsAt"] == 0, "dinlenme bitince de geri al duruyor (set ekranındaki ok)")
    pg.evaluate("__f.undo()"); pg.wait_for_timeout(200); check(dones(pg)[0].startswith("0000") and card(pg)["undo"] == "", "set ekranından geri alındı"); c.close()

    # ===== 5) Yanlış sete asla yazılmaz =====
    c, pg = page()
    pg.evaluate("switchTab('gym'); startWorkout()"); flush(pg)
    ids = card(pg)["steps"]
    pg.evaluate("""id => { __f.cb = null; __f.done(id, true); const d = activeDay(); d.exercises[0].sets.splice(0, 1); }""", ids[0]["id"])
    pg.evaluate("liveTake()"); pg.wait_for_timeout(200)
    check(dones(pg)[0].startswith("000 ") and "bulunamadı" in pg.inner_text(".toast-wrap"), "set artık yoksa hiçbir sete yazılmaz, kullanıcıya söylenir")
    for bad in ["", "x", "d1~0~0", "d9~0~0~4~bench press", "d1~99~0~4~bench press", "d1~0~0~4~squat", "__proto__~0~0~1~x"]:
        if pg.evaluate("id => liveFind(id)", bad) is not None: fails.append("kabul edilen bozuk kimlik " + bad)
    check(not any("bozuk kimlik" in f for f in fails), "bozuk / yabancı kimlikler reddedilir")
    # başka günde süren antrenman varken
    pg.evaluate("""() => { const F = __f, s = F.load(); s.ev = [{ n: 90, k: 'done', id: liveSetId(state.workoutDays[1], 0, 0), at: Date.now(), ends: 0, lb: '' }]; F.save(s); activeDay().exercises[0].sets[0].done = true; }""")
    pg.evaluate("liveTake()"); pg.wait_for_timeout(200)
    check(dones(pg)[1] == "00" and pg.evaluate("activeDay().id") == "d1", "başka günün antrenmanı sürerken o güne yazılmaz")
    c.close()

    # ===== 6) İşlenmemiş istek varken eski plan kabul edilmez; telefon kilitliyken sayaç yanlışlıkla bitmez =====
    c, pg = page()
    pg.evaluate("switchTab('gym'); startWorkout(); toggleSetDone(0, 0)"); flush(pg)
    pg.evaluate("__f.hide(true); timer.endAt = Date.now() + 300"); pg.wait_for_timeout(700)
    check(pg.evaluate("timer.running"), "kilitliyken süre dolunca sayaç dönüşü bekler")
    c0 = pg.evaluate("__f.cancel")
    pg.evaluate("""() => { const F = __f, s = F.load(); s.card.endsAt = 0; F.save(s); F.cb = null; F.done(s.card.steps[0].id, true); }""")
    e2 = card(pg)["endsAt"]
    pg.evaluate("__f.slowTake = 200; __f.hide(false)"); pg.wait_for_timeout(120)
    check(pg.evaluate("$('toastWrap').innerText").find("bitti") < 0, "dönüşte yanlış 'bitti' bildirimi yok")
    pg.wait_for_timeout(400)
    check(pg.evaluate("timer.running && timer.endAt") == e2 and dones(pg)[0].startswith("1100"), "dönüşte set işlendi, yeni dinlenme sürüyor")
    pg.evaluate("""() => { __f.slowTake = 0; const F = __f, s = F.load(); s.card.endsAt = 0; F.save(s); F.cb = null; F.done(s.card.steps[0].id, true); updateSetData(1, 0, 'kg', '52,5'); }"""); flush(pg); pg.wait_for_timeout(300)
    check(pg.evaluate("__f.pend") >= 1 and dones(pg)[0].startswith("1110") and card(pg)["steps"][1]["val"].startswith("52,5"), "bekleyen istek varken eski plan kabul edilmedi, sonra ikisi de geçti")
    c.close()

    # ===== 7) Kutuda yazılı kalan kilo, kilitlenince karta geçer =====
    c, pg = page()
    pg.evaluate("switchTab('gym'); startWorkout()"); flush(pg)
    pg.click('#gymRoot [data-fk="w-0-0-kg"]'); pg.keyboard.type("42,5")
    pg.evaluate("__f.hide(true)"); pg.wait_for_timeout(120)
    check(card(pg)["steps"][0]["val"] == "42,5 kg × 10", "yazılan kilo hemen kartta: " + card(pg)["steps"][0]["val"])
    pg.evaluate("id => __f.done(id)", card(pg)["steps"][0]["id"]); pg.wait_for_timeout(200)
    check(pg.evaluate("activeDay().exercises[0].sets[0].kg") == 42.5, "o kiloyla kaydedildi")
    c.close()

    # ===== 8) Bitirme sorusu açıkken kilit ekranından set =====
    c, pg = page()
    pg.evaluate("selectWorkoutDay(1); switchTab('gym'); startWorkout(); toggleSetDone(0, 0); void finishAndLogWorkout()"); flush(pg)
    pg.evaluate("""() => { const F = __f, s = F.load(); s.card.endsAt = 0; F.save(s); F.done(s.card.steps[0].id); }"""); pg.wait_for_timeout(250)
    pg.evaluate("uiDialogDone(true)"); pg.wait_for_timeout(250)
    check(pg.evaluate("state.workoutLogs.length") == 0 and "2 set" in pg.inner_text("body"), "sayılar yenilenip yeniden soruldu")
    pg.evaluate("uiDialogDone(true)"); pg.wait_for_timeout(300)
    check(pg.evaluate("state.workoutLogs.length === 1 && state.workoutLogs[0].sets") == 2 and pg.evaluate("historyFor('Squat')[0].sets.length") == 2, "kayıt: 2 set, geçmişle aynı")
    flush(pg); check(card(pg) is None, "antrenman bitince kart kapandı")
    c.close()

    # ===== 9) Unutulmuş antrenman, kapalı ayar, tek başına sayaç, İngilizce / lb =====
    c, pg = page("en-US")
    pg.evaluate("selectWorkoutDay(0); switchTab('gym'); state.settings.units = 'imperial'; state.settings.lang = 'en'; startWorkout()"); flush(pg)
    k = card(pg)
    check(k["labels"]["complete"] == "Complete set" and k["steps"][1]["set"] == "Set 1/3" and "lb × 8" in k["steps"][1]["val"] and k["doneLine"] == "10 sets · Tap to finish", "İngilizce ve lb: " + str([k["labels"], k["doneLine"], k["steps"][1]]))
    pg.evaluate("state.workoutStartedAt = Date.now() - 6 * 3600000; renderAll()"); flush(pg)
    check(card(pg) is None, "5 saatten eski antrenman kart açmaz")
    pg.evaluate("startWorkout()"); flush(pg)
    check(card(pg) is not None and pg.evaluate("Date.now() - state.workoutStartedAt < 60000"), "yeniden başlatınca saat sıfırdan başlar")
    pg.evaluate("state.settings.restNotify = false; renderAll()"); flush(pg)
    check(card(pg) is None, "ayar kapalıyken kart yok")
    pg.evaluate("state.settings.restNotify = true; exitActiveWorkout(); startTimer(60, 'Sayac')"); flush(pg)
    k = card(pg)
    check(k and "steps" not in k and k["head"] == "Timer" and k["endsAt"] > 0, "antrenmansız sayaç: yalnız süre " + str(k))
    pg.evaluate("__f.skip()"); pg.wait_for_timeout(200)
    check(not pg.evaluate("timer.running") and card(pg) is None, "kilit ekranından atlanınca sayaç da kart da kapandı")
    c.close()
    b.close()
finally:
    srv.terminate()
check(not errs, "sayfa hatası yok " + str(errs[:3]))
print(f"\n{'HEPSİ GEÇTİ' if not fails else str(len(fails)) + ' HATA'}")
sys.exit(1 if fails else 0)
