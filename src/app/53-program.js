// ============================================================================
// v97 — PROGRAMI ARKADAŞINA GÖNDERME (Antrenman → Programım → Tüm program)
// Dosya (.aykprogram, JSON): yalnız gün adları, hareketler, set / tekrar, süperset, dinlenme, kas ve ekipman.
// GİTMEYENLER: kilolar, notlar, geçmiş (son yapılan süre / km / seviye de), kademeler, profil. Beyaz liste ile kurulur (progPack), kayıt kopyalanıp temizlenmez.
// Gelen dosya güvenilmez veridir: progRead her alanı tanıdığı türe ve sınıra indirir, tanımadığını atar; ekranda esc().
// ============================================================================
const PROG_EXT = "aykprogram", PROG_VER = 1, PROG_MAX_CHARS = 400000, PROG_MAX_DAYS = 31, PROG_MAX_EX = 40, PROG_MAX_SETS = 20;

// Hedef tekrar, giderken de gelirken de aynı süzgeçten geçer: "8–12", "5", "10+", "12/10/8" (her sayı 1–100) veya sayısız
// metin ("AMRAP"). Elle yazılmış kilo ("60-80 kg") ve saçma sayı boş döner; alıcıda 8–12 olur.
function progTarget(v) {
  const s = progText(v, 60).replace(/\([^)]*\)?/g, "").replace(/\s*(?:tekrar|reps?)\.?$/i, "").replace(/-/g, "–").trim();
  if (!/\d/.test(s)) return s.slice(0, 20);
  return s.length <= 20 && /^\d{1,3}(?:\s*[–/,]\s*\d{1,3})*\+?$/.test(s) && s.match(/\d+/g).every(n => +n >= 1 && +n <= 100) ? s : "";
}
function progPack(days) {
  return {
    app: "AYK+", type: "program", v: PROG_VER,
    days: days.slice(0, PROG_MAX_DAYS).map(d => {
      const cp = clone({ exercises: d.exercises, swaps: d.swaps || [] });
      swapSettle(cp, []);   // bugünlük değiştirilen hareket asıl hâliyle gider
      const groups = [];
      return {
        name: String(d.name || "").slice(0, 60),
        ex: cp.exercises.map(ex => {
          const o = { n: String(ex.name).trim().slice(0, 100), k: ex.kind };
          if (ex.kind === "cardio") {
            // satırdaki değerler son antrenmanda yapılandır; programın hedefi targetInfo'da ("22,5 dk • 3,5 km")
            const g = String(ex.targetInfo || ""), dk = /([\d.,]+)\s*dk/.exec(g), km = /([\d.,]+)\s*km/.exec(g);
            o.min = dk ? num(dk[1], 30) : 30;
            if (km && num(km[1], 0) > 0) o.km = num(km[1]);
            return o;
          }
          const w = workSets(ex);
          o.s = Math.max(1, w.length);
          if (ex.kind === "time") {   // s.sec son yapılan süredir; hedef s.target'ta ("45 sn")
            const sn = /(\d+)\s*sn/.exec(String((w[0] || {}).target || "")) || /(\d+)\s*sn/.exec(String(ex.targetInfo || ""));
            o.sec = sn ? num(sn[1], 45) : 45;
          }
          else {
            o.t = progTarget((w[0] || {}).target);
            if (w.some(s => s.tp)) o.tp = w.map(s => s.tp || "n").join("");
            const eq = isEquip(ex.equip) ? ex.equip : "";
            if (eq) o.eq = eq;
          }
          if (ex.rest != null) o.rest = num(ex.rest, 0);
          const m = MUSCLES.indexOf(ex.muscle);
          if (m >= 0) o.m = ex.muscle;
          if (ex.ss) { if (!groups.includes(ex.ss)) groups.push(ex.ss); o.g = groups.indexOf(ex.ss) + 1; }
          return o;
        })
      };
    })
  };
}

function progText(v, max) { return typeof v === "string" || typeof v === "number" ? String(v).replace(/[\u0000-\u001f\u007f-\u009f\u200b-\u200f\u2028-\u202e\u2066-\u2069\ufeff]+/g, " ").replace(/\s+/g, " ").trim().slice(0, max) : ""; }
function progInt(v, min, max, def) { const n = typeof v === "number" ? Math.round(v) : NaN; return isFinite(n) ? Math.max(min, Math.min(max, n)) : def; }
function progReadEx(o, groups) {
  if (!isObj(o)) return null;
  const name = progText(o.n, 100);
  if (!name) return null;
  const kind = o.k === "cardio" || o.k === "time" ? o.k : "weight";
  const ex = { name, kind, targetInfo: "", note: "", sets: [] };
  if (kind === "cardio") {
    const km = typeof o.km === "number" && isFinite(o.km) && o.km > 0 ? Math.min(1000, Math.round(o.km * 100) / 100) : "";
    const v = { min: typeof o.min === "number" && isFinite(o.min) ? Math.max(0, Math.min(1440, round1(o.min))) : 30, km, lvl: "" };
    ex.sets = buildSets(kind, v);
    ex.targetInfo = targetInfoFor(kind, v, null);
    return ex;
  }
  const count = progInt(o.s, 1, PROG_MAX_SETS, 3);
  if (kind === "time") ex.sets = makeTimeSets(count, progInt(o.sec, 5, 3600, 45));
  else {
    const target = progTarget(o.t) || "8–12";
    ex.sets = buildSets(kind, { count, target, kg: lastWorkKg(name) });   // kilo alıcının kendi geçmişinden (yoksa boş)
    if (typeof o.tp === "string") ex.sets.forEach((s, i) => { const c = o.tp[i]; if (c === "f" || c === "d") s.tp = c; });
    if (isEquip(o.eq)) ex.equip = o.eq;
  }
  if (typeof o.rest === "number" && isFinite(o.rest)) ex.rest = progInt(o.rest, 0, 900, 90);
  if (MUSCLES.includes(o.m)) ex.muscle = o.m;
  if (Number.isInteger(o.g) && o.g > 0 && o.g <= PROG_MAX_EX) ex.ss = groups[o.g] || (groups[o.g] = ssNewId());
  ex.targetInfo = targetInfoFor(kind, { target: ex.sets[0].target, sec: ex.sets[0].sec }, ex);
  return ex;
}
// Metin → { days: [{ name, exercises }] } | { err: "size" | "bad" | "newer" }
function progRead(text) {
  if (typeof text !== "string" || !text) return { err: "bad" };
  if (text.length > PROG_MAX_CHARS) return { err: "size" };
  let j = null;
  try { j = JSON.parse(text.replace(/^\ufeff/, "")); } catch (e) { return { err: "bad" }; }
  if (!isObj(j) || j.app !== "AYK+" || j.type !== "program" || !Array.isArray(j.days)) return { err: "bad" };
  if (typeof j.v === "number" && j.v > PROG_VER) return { err: "newer" };
  const days = j.days.slice(0, PROG_MAX_DAYS).filter(isObj).map((d, i) => {
    const groups = [];
    const day = { name: progText(d.name, 60) || t("{n}. gün", { n: String(i + 1) }), exercises: (Array.isArray(d.ex) ? d.ex : []).slice(0, PROG_MAX_EX).map(o => progReadEx(o, groups)).filter(Boolean) };
    ssCleanDay(day);
    return day;
  }).filter(d => d.exercises.length);
  return days.length ? { days } : { err: "bad" };
}
// Günleri programın SONUNA ekler; kendi günlere dokunmaz. Aynı adlı gün "(2)" alır. Süren antrenmanda açık gün değişmez.
function progAdd(days) {
  if (!days.length) return 0;
  snapshot();
  const names = new Set(state.workoutDays.map(d => lowerL(d.name).trim())), first = state.workoutDays.length, tag = Date.now().toString(36);
  days.forEach((d, i) => {
    let name = d.name;
    for (let k = 2; names.has(lowerL(name).trim()); k++) name = d.name.slice(0, 54) + " (" + k + ")";
    names.add(lowerL(name).trim());
    state.workoutDays.push({ id: "day_p" + tag + "_" + i, name, exercises: clone(d.exercises) });
  });
  const cur = activeDay();
  if (!workoutInProgress() && !state.gymActive && !(cur && cur.exercises.length)) state.activeWorkoutDayIdx = first;   // kendi günün seçili kalır; yalnız programın boşsa gelen gün seçilir
  return days.length;
}
