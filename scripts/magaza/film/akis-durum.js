// Filmin uygulama içi durumları (bant ekranı örterken hazırlanır). J(kod) = uygulamanın kendi kapsamında çalıştırır.
const J = k => A().eval(k), SG = a => a.document.querySelector("#restAsk");
Object.assign(S, {
  sekme: (a, ad) => a.document.getElementById({ nutrition: 'navBtnNutrition', gym: 'navBtnGym', mobility: 'navBtnMobility', progress: 'navBtnProgress' }[ad]),
  isit() {   // kas haritaları önbelleğe girsin (film sırasında bekleme olmasın)
    J(`(() => { __don(); setDayIdx(0); renderAll(); })()`); S.gun(); J(`trimApply(activeDay(), 30)`); S.setler(); return S.bitir().then(() => J(`openFinishSummary(__bit[0], __bit[1])`));
  },
  basla() {   // 1. sahne: bugünün antrenmanı sürüyor, ikinci hareketin ilk seti
    J(`(() => { closeModal('finishModal'); __don(); setDayIdx(0); switchTab('gym'); setGymView('today'); startWorkout(); state.workoutStartedAt = Date.now() - 9e5; [0, 1, 2, 3].forEach(i => toggleSetDone(0, i)); stopTimer(); renderAll(); })()`); S.setKaydir("1-0", 142); S.duaKalk();
  },
  hazir() { J(`effAsk = null; stopTimer(); effAskPaint(); renderAll()`); S.setKaydir('1-0', 142); S.duaKalk(); },
  duaKalk: () => J(`document.getElementById('toastWrap').innerHTML = ''; document.activeElement && document.activeElement.blur()`),
  setKaydir(k = '0-0', ust = 176) { const r = q(`[data-set-row="${k}"]`).getBoundingClientRect(); A().scrollTo(0, A().scrollY + r.top - ust); },   // "Geçen sefer (tarih)" satırı görünmesin
  kes(a, s) { const e = a.document.querySelector(s); if (e) { e.getBoundingClientRect(); e.getAnimations({ subtree: true }).forEach(x => { try { x.finish(); } catch (_) { /* sonsuz canlandırma */ } }); } },   // geçişi atla: düz kesme
  dinlenmeKalk(a) { q('#restPill').style.visibility = 'hidden'; S.duaKalk(); },
  async esnedi() { J(`(() => { const d = mobSuggestData(), g = todayStr(); if (d) state.mobilityLog[g] = [...new Set([...(state.mobilityLog[g] || []), ...d.libs.map(x => x.m.name)])]; mobTimerClose(); renderAll(); })()`); q('#mobTimer').style.visibility = 'hidden'; },   // önerinin tamamı yapıldı
  gun() {   // 2. sahne: bugünün antrenmanı, başlamamış
    J(`(() => { closeModal('exSheet'); if (mobT) mobTimerClose(); stopTimer(); __don(); setDayIdx(0); state.gymActive = false; state.workoutStartedAt = 0; switchTab('gym'); setGymView('today'); const d = activeDay(); d.exercises.forEach(x => x.sets.forEach(s => { s.done = false; delete s.pr; })); renderAll(); })()`);
    A().scrollTo(0, 0); const b = q("[data-trim-open]"); if (b) A().scrollTo(0, Math.max(0, b.getBoundingClientRect().top - 190)); S.duaKalk();
  },
  antrenmanda(a) { S.setKaydir(); },
  zor: a => a.document.querySelectorAll("#restAsk button")[[...a.document.querySelectorAll("#restAsk button")].findIndex(b => b.textContent.trim() === tt("Zor", "Hard"))],
  setler: () => J(`(() => { const d = activeDay(); state.gymActive = true; state.workoutStartedAt = Date.now() - 30 * 6e4; d.exercises.forEach((x, e) => x.sets.forEach((s, i) => { if (!s.done) toggleSetDone(e, i); })); stopTimer(); })()`),
  async bitir() {
    S.setler();
    J(`window.__bit = null; window.__ofs = window.__ofs || openFinishSummary; window.openFinishSummary = (a, b) => { window.__bit = [a, b]; }; void finishAndLogWorkout();`);
    for (let i = 0; i < 40 && !J("window.__bit"); i++) { await Promise.resolve(); J("confirmOk()"); await new Promise(r => { const c = new MessageChannel(); c.port1.onmessage = r; c.port2.postMessage(0); }); }
    J(`window.openFinishSummary = window.__ofs`); S.duaKalk(); if (!J("window.__bit")) throw new Error("antrenman bitmedi");
  },
  kasOynat: () => J(`openFinishSummary(__bit[0], __bit[1])`),
  finKay: (a, y) => y + a.document.querySelector("#finStretch").getBoundingClientRect().bottom - 740 + 34,
  hazirKisa(a) { J(`mobT.endAt = Date.now() + 20; setTimeout(mobTimerTick, 40)`); S.kes(a, '#mobTimer'); },
  esnekKay: a => { a.document.body.style.paddingBottom = (parseFloat(a.getComputedStyle(a.document.body).paddingBottom) + 72) + 'px'; const h = [...a.document.querySelectorAll('#viewMobility *, #mobRoot *, main *')].find(e => !e.children.length && /^(Bölgeler|Last worked)/.test(e.textContent.trim())); return Math.min(a.document.documentElement.scrollHeight - 740, a.scrollY + (h ? h.getBoundingClientRect().top - 84 : 400)); },
  neYedin: a => a.document.querySelector("#nyBox"),
  onceki: () => J(`Element.prototype.scrollIntoView = () => {}; window.__once = JSON.stringify(state.dayPlan)`),
  yaz: n => { const i = q("#nyInp"); i.value = S.cumle.slice(0, n); J("nyType()"); },
  eklendi() { J(`window.__son = JSON.stringify(state.dayPlan); state.dayPlan = JSON.parse(__once); renderAll()`); },
  halkaOynat() { J(`state.dayPlan = JSON.parse(__son); renderAll()`); },
  hafta: a => { const h = [...a.document.querySelectorAll('*')].find(e => !e.children.length && /^(Bu hafta, gün gün|This week, day by day)$/.test(e.textContent.trim())); return a.scrollY + h.getBoundingClientRect().top - 335; },
});
