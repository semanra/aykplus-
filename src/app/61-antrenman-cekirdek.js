// ---------------------------------------------------------------------------
// ANTRENMAN ÇEKİRDEĞİ (v99): set tamamlama, kilo taşıma, rekor ve bitirme kurallarının TEK yeri.
// Ekran, bildirim, soru ve sayaç yoktur; gün açık parametredir (activeDay() kullanılmaz). Ekrandaki ✓, kilit ekranı ve Apple Watch
// aynı işlevleri çağırır. Testi: tests/test_v99_cekirdek.py.
// ---------------------------------------------------------------------------

// Hareketin rekor işaretlerini yeniden hesaplar; işareti değişen setlerin sırasını döndürür. Kural: bkz. prRefresh (05)
function woPr(ex) {
  if (ex.kind !== "weight") return [];
  const hist = historyFor(ex).length > 0, changed = [];
  let best = bestHistE1RM(ex);
  ex.sets.forEach((s, i) => {
    const cur = s.done && !isWarmSet(s) ? e1rm(s.kg, s.reps) : 0, pr = hist && cur > best + 0.01;
    best = Math.max(best, cur);
    if (!!s.pr !== pr) { s.pr = pr; changed.push(i); }
  });
  return changed;
}

let lastAtPrev = null;   // v98: ✓ yanlışlıkla konup kaldırılırsa önceki son set saati geri gelir
// Seti "yapıldı" / "yapılmadı" hâline getirir. Rekoru çağıran hesaplatır (woPr / prRefresh). at = basıldığı an (yoksa şimdi).
function woSetDone(day, ex, i, done, at) {
  const s = ex.sets[i], fill = done ? setKgFill(ex, i) : 0, fillR = done ? setRepsFill(ex, i) : 0;
  if (!done) watchForget([s]);   // v99: kaldırılan işaret saatten geri gelmez
  if (fill > 0) s.kg = fill;   // v96: silik görünen geçen seferki kilo
  if (fillR > 0) s.reps = fillR;   // v103: ve tekrarı
  s.done = done; delete s.gk;   // gk: 70-salon
  s.at = Math.round(Math.min(num(at, 0) || Date.now(), Date.now()));   // işaretin değiştiği an
  s.pr = false;
  if (!done) delete s.e; else if (s.tp === "f") s.e = 4;   // v96: tükeniş seti
  // v98: günün son seti ne zaman yapıldı (workoutEndTs). Geciken istek saati geriye almaz.
  if (done) { lastAtPrev = { s, at: num(day.lastAt, 0) }; day.lastAt = Math.round(Math.min(Math.max(lastAtPrev.at, num(at, 0) || Date.now()), Date.now())); }
  else if (day.exercises.some(e => e.sets.some(x => x.done)) && day.exercises.every(e => e.sets.every(x => !x.done || num(x.at, 0) > 0)))   // kalan işaretlerin en sonuncusu (art arda iki yanlış ✓ de geri alınabilir)
    { day.lastAt = Math.max(...day.exercises.flatMap(e => e.sets.filter(x => x.done).map(x => num(x.at)))); lastAtPrev = null; }
  else if (lastAtPrev && lastAtPrev.s === s) { if (lastAtPrev.at) day.lastAt = lastAtPrev.at; else delete day.lastAt; lastAtPrev = null; }
}

// Yeni kiloyu aynı eski kilodaki, aynı türdeki, yapılmamış SONRAKİ setlere geçirir (skip dışında); değişen setlerin sırası döner.
function woCarry(ex, i, oldKg, skip) {
  const s = ex.sets[i], grp = x => (x.tp === "w" || x.tp === "d" ? x.tp : ""), changed = [];
  if (ex.kind !== "weight" || num(oldKg) === num(s.kg)) return changed;
  const fills = repsFillAll(ex);
  ex.sets.forEach((o, j) => {
    if (j <= i || o.done || skip.includes(o) || grp(o) !== grp(s) || num(o.kg) !== num(oldKg)) return;
    o.kg = s.kg;
    if (s.z) o.z = 1; else delete o.z;
    changed.push(j);
  });
  repsFillKeep(ex, fills);   // v103: kilosu dolan setin silik tekrar önerisi kayda geçer
  return changed;
}

// Yapılan setlerin toplamı; ısınma seti sayılmaz (v96)
function woTotals(day) {
  const r = { sets: 0, vol: 0, cMin: 0, cKm: 0, prs: 0 };
  day.exercises.forEach(ex => ex.sets.forEach(s => {
    if (!s.done || (ex.kind === "weight" && isWarmSet(s))) return;
    r.sets++;
    if (ex.kind === "weight") { r.vol += num(s.kg) * num(s.reps); if (s.pr) r.prs++; }
    if (ex.kind === "cardio") { r.cMin += num(s.min); r.cKm += num(s.km); }
  }));
  return r;
}

// Günün ✓'li setlerini geçmişe ve antrenman kaydına yazar, günü sıfırlar. Soru sormaz, ekran çizmez; sıradaki günü çağıran seçer.
// ts = kaydın anı (workoutEndTs), keep = programda da kalacak bugünlük değişiklikler, o = antrenmanın kimliği (62-saat.js),
// rec = programda yeri olmayan saat setleriyle birlikte kayda girecek hâl (yoksa günün kendisi). { li: kaydın sırası, prList: hareket başına en iyi rekor }
function woFinish(day, { ts, startedAt, keep, o, rec = day }) {
  const logId = "w" + (o ? o.sid : Date.now()), tot = woTotals(rec), st = num(startedAt, 0);
  rec.exercises.forEach(ex => {
    const done = workSets(ex).filter(s => s.done);
    if (!done.length) return;
    const key = exKey(ex.name);
    const arr = exHist(key, true);
    const sets = done.map(s => ex.kind === "cardio" ? { min: num(s.min), km: num(s.km), lvl: s.lvl || "" }
      : ex.kind === "time" ? { sec: num(s.sec) } : histSet(s));
    const sess = { ts, logId, kind: ex.kind, name: ex.name, sets };
    const warmDone = ex.kind === "weight" ? ex.sets.filter(s => s.done && isWarmSet(s)) : [];
    if (warmDone.length) sess.warm = warmDone.map(s => ({ kg: num(s.kg), reps: num(s.reps) }));   // v96
    const mg = muscleOf(ex), gk = gymKeyOf(ex);
    if (mg) sess.muscle = mg;
    if (gk) sess.g = gk;   // v104: öteki salonun makinesi
    pushByTs(arr, sess, "exerciseHistory");   // v36: hiç silinmez
  });
  const dur0 = st ? Math.round((ts - st) / 60000) : 0;
  const durMin = st && Date.now() - ts > LATE_FINISH_MS ? Math.max(dur0, Math.round(cardioMinOf(tot.cMin))) : dur0;   // v99: geç kaydedilen antrenman, içindeki kardiyodan kısa olamaz
  const li = pushByTs(state.workoutLogs, {
    id: logId, ts, date: fmtDateStore(ts, true), dayId: day.id, dayName: day.name, sets: tot.sets,
    ...(gymsOn() && state.gymId !== "main" ? { g: state.gymId } : {}),
    durationMin: durMin >= 1 && durMin <= MAX_WORKOUT_MIN ? durMin : 0,
    volume: isImperial() ? round2(tot.vol) : Math.round(tot.vol),   // lb'de kg'a yuvarlanınca 1.000 lb, 1.001 görünüyordu
    cardioMin: round1(tot.cMin), cardioKm: Math.round(tot.cKm * 100) / 100, prs: tot.prs,
    summary: `${day.exercises.length} Hareket`
  }, "workoutLogs");   // v36: hiç silinmez (Profil → Yedekleme'de kayıt alanı göstergesi)
  // v57: özet penceresi için rekor hareketleri (her hareketin en iyi rekor seti; kayda yazılmaz)
  const prList = [];
  rec.exercises.forEach(ex => {
    if (ex.kind !== "weight") return;
    const ps = ex.sets.filter(s => s.done && s.pr);
    if (!ps.length) return;
    const b = ps.reduce((a, s) => e1rm(s.kg, s.reps) > e1rm(a.kg, a.reps) ? s : a);
    prList.push({ name: ex.name, kg: num(b.kg), reps: num(b.reps) });
  });
  if (o) watchClose(o, logId, rec);
  swapSettle(day, keep);   // v96: işaretler silinmeden önce (yapılan set sayısına bakar)
  day.exercises.forEach(ex => ex.sets.forEach(s => { s.done = false; s.pr = false; ["e", "z", "at", "vt"].forEach(k => delete s[k]); }));
  delete day.lastAt;
  return { li, prList };
}
// "Saatten gelenler" kartından eklenen set / hareket yalnız o antrenman içindir (tmp): swapSettle çağırır, program eski hâline döner
function woTmpClean(day) {
  day.exercises = day.exercises.filter(ex => ex.tmp !== 1);
  day.exercises.forEach(ex => {
    const keep = ex.sets.filter(s => s.tmp !== 1);
    if (keep.length && keep.length < ex.sets.length) { ex.sets = keep; if (ex.kind !== "cardio") syncTargetCount(ex); }
    ex.sets.forEach(s => { delete s.tmp; });
  });
}
