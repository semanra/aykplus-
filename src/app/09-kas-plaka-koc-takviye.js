// ============================================================================
// v7 — KAS GRUBU, PROGRESİF YÜKLENME, PLAKA/ISINMA, KALORİ KOÇU
// ============================================================================

const MUSCLES = ["Göğüs", "Sırt", "Omuz", "Ön Bacak", "Arka Bacak & Kalça", "Kalf", "Biceps", "Triceps", "Karın", "Ön Kol", "Boyun", "İç Bacak", "Kaval"];
// v68: küçük kaslar (3D haritada ayrı bölge). Listelerde yalnız set > 0 ise görünür, 10–20 set yorumu yapılmaz.
const MINOR_MUSCLES = ["Ön Kol", "Boyun", "İç Bacak", "Kaval"];
// v48: kayıtlı kas adının (MUSCLES, ex.muscle, state.libMuscle) görünen adı; kayıt hep Türkçe kalır
function muscleL(m) { return MUSCLES.includes(m) ? t(m) : m; }
// v48: EXERCISE_LIBRARY kategori başlığının görünen adı (anahtar ve sıra değişmez)
function libCatL(cat) { return t(cat); }
// v48: kayıtlı targetInfo / set.target metnindeki " sn" / " dk" birimleri İngilizcede " sec" / " min" gösterilir (kayıt Türkçe)
function targetL(s) {
  s = String(s == null ? "" : s);
  return curLang() === "en" ? s.replace(/(\d+),(\d+)(?= (?:sn|dk|km)(?![\wÀ-ɏ]))/g, "$1.$2").replace(/(\d) sn(?![\wÀ-ɏ])/g, "$1 sec").replace(/(\d) dk(?![\wÀ-ɏ])/g, "$1 min") : s;
}
const LIB_CAT_MUSCLE = [0, 1, 1, 2, 3, 4, 5, 6, 7, 8, null]; // EXERCISE_LIBRARY kategori sırası → kas grubu

// Kütüphanedeki isimlerin kas grubu haritası (tam eşleşme)
const LIB_MUSCLE_MAP = (() => {
  const m = {};
  Object.keys(EXERCISE_LIBRARY).forEach((cat, ci) => {
    const g = LIB_CAT_MUSCLE[ci];
    EXERCISE_LIBRARY[cat].forEach(n => { m[exKey(n)] = g == null ? null : MUSCLES[g]; });
  });
  return m;
})();
// v68: kategorisinden farklı kasa sayılan kütüphane hareketleri (yeni küçük kas grupları)
const LIB_MUSCLE_OVERRIDE = {
  "Wrist Curl (Bilek)": "Ön Kol", "Reverse Wrist Curl (Bilek)": "Ön Kol", "Reverse Barbell / Cable Curl (Ön Kol)": "Ön Kol",
  "Hip Adduction Machine (İç Bacak)": "İç Bacak", "Tibialis Raise": "Kaval",
  // v70: yeni küçük kas hareketleri (boyun hareketleri Omuz & Trapez kategorisinde durur)
  "Plate Neck Flexion (Boyun Öne)": "Boyun", "Plate Neck Extension (Boyun Arkaya)": "Boyun", "Lateral Neck Flexion (Boyun Yana)": "Boyun",
  "Wrist Roller (Bilek Sarma)": "Ön Kol", "Plate Pinch Hold (Plaka Sıkıştırma)": "Ön Kol", "Dead Hang (Kavrama / Asılma)": "Ön Kol",
  "Copenhagen Plank (İç Bacak)": "İç Bacak", "Cable Hip Adduction (İç Bacak)": "İç Bacak", "Banded Dorsiflexion (Kaval)": "Kaval",
  // v70: Farmer's Walk kardiyodan ağırlık bölümüne (Kol – Biceps & Ön Kol) taşındı; kavrama → Ön Kol (geçmiş setler de sayılır)
  "Farmer's Walk (Çiftçi Yürüyüşü)": "Ön Kol",
  // v79: küçük kas gruplarına 18 hareket daha (boyun Omuz kategorisinde, iç bacak Arka Bacak, kaval Kalf, ön kol Kol kategorisinde durur)
  "Neck Harness Extension (Boyun Kemeri)": "Boyun",
  "4-Way Neck Machine (Boyun Makinesi)": "Boyun",
  "Banded Neck Isometric (Bantla Boyun Sabit Tutuş)": "Boyun",
  "Banded Neck Rotation (Bantla Boyun Döndürme)": "Boyun",
  "Chin Tuck (Çene İçeri Çekme)": "Boyun",
  "Behind-the-Back Barbell Wrist Curl (Arkadan Bilek Bükme)": "Ön Kol",
  "Dumbbell Pronation / Supination (Bilek Çevirme)": "Ön Kol",
  "Dumbbell Radial Deviation (Bileği Yukarı Kaldırma)": "Ön Kol",
  "Hand Gripper (El Yayı)": "Ön Kol",
  "Towel Hang (Havluyla Asılma)": "Ön Kol",
  "Kettlebell Bottoms-Up Hold (Ters Kettlebell Tutuşu)": "Ön Kol",
  "Sumo Goblet Squat (İç Bacak)": "İç Bacak",
  "Side-Lying Hip Adduction (Yan Yatarak İç Bacak)": "İç Bacak",
  "Adductor Ball Squeeze (Top Sıkıştırma)": "İç Bacak",
  "Lateral Lunge (Yan Lunge)": "İç Bacak",
  "Weighted Cossack Squat (Ağırlıklı Kazak Squat)": "İç Bacak",
  "Heel Walk (Topuk Yürüyüşü)": "Kaval",
  "Seated Dumbbell Tibialis Raise (Oturarak Ayak Ucu Kaldırma)": "Kaval"
};
Object.keys(LIB_MUSCLE_OVERRIDE).forEach(n => { LIB_MUSCLE_MAP[exKey(n)] = LIB_MUSCLE_OVERRIDE[n]; });

// Sıralama önemli: önce özel durumlar (leg curl → arka bacak, reverse pec → omuz gibi)
const MUSCLE_RULES = [
  ["Kaval", /tibialis|kaval/],
  ["İç Bacak", /adduct|iç bacak|copenhagen/],
  ["Ön Kol", /wrist|bilek|forearm|farmer|ön kol|reverse (barbell |cable |ez-bar )?curl/],
  ["Boyun", /neck|boyun/],
  ["Karın", /crunch|leg raise|knee raise|plank|ab wheel|rollout|sit-?up|russian twist|pallof|woodchop|deadbug|dead bug|bird-?dog|vacuum|kar[ıi]n|mekik/],
  ["Kalf", /calf|kalf|bald[ıi]r/],
  ["Arka Bacak & Kalça", /leg curl|hamstring|nordic|\brdl\b|romanian|stiff|hip thrust|glute|abduct|pull-?through|kalça|good morning/],
  ["Ön Bacak", /squat|leg press|lunge|leg extension|step-?up|hack|sissy|ön bacak/],
  ["Omuz", /shoulder|military|overhead press|arnold|lateral raise|front raise|rear delt|reverse pec|reverse fly|face pull|upright row|shrug|landmine (shoulder )?press|omuz/],
  ["Triceps", /tricep|overhead.*extension|pushdown|skull|jm press|close-?grip (barbell )?bench|bench dips|dip machine|kickback|diamond|arka kol/],
  ["Biceps", /curl|bicep/],
  ["Sırt", /pull-?up|chin-?up|pulldown|row|deadlift|rack pull|pullover|hyperextension|back extension|\blat\b|barfiks|s[ıi]rt/],
  ["Göğüs", /bench|chest|pec|fly|crossover|push-?up|dip|svend|ş[ıi]nav|göğüs|\bpress\b/]
];

function autoMuscle(name) {
  const k = exKey(name);
  if (Object.prototype.hasOwnProperty.call(LIB_MUSCLE_MAP, k)) return LIB_MUSCLE_MAP[k];
  for (const [g, re] of MUSCLE_RULES) if (re.test(k)) return g;
  return null;
}
function muscleOf(ex) {
  if (ex.kind === "cardio") return null;
  return ex.muscle && MUSCLES.includes(ex.muscle) ? ex.muscle : autoMuscle(ex.name);
}

// Varsayılan kilo artış adımı
function autoInc(name) {
  const k = exKey(name);
  if (/dumbbell|damb[ıi]l|\bdb\b/.test(k)) return 2;
  if (/squat|deadlift|leg press|hip thrust|hack|rack pull|calf|glute drive|pendulum|belt squat/.test(k)) return 5;
  return 2.5;
}
function incOf(ex) { const v = num(ex.inc, 0); return v > 0 ? v : autoInc(ex.name); }
function roundTo(x, step) { return step > 0 ? Math.round(x / step) * step : x; }

function parseRepRange(ex) {
  const src = String(((workSets(ex)[0] || ex.sets[0] || {}).target) || ex.targetInfo || "").replace(/^\d+\s*x\s*/i, "");
  const m = src.match(/(\d+)\s*[–\-]\s*(\d+)/);
  if (m) { const lo = parseInt(m[1], 10), hi = parseInt(m[2], 10); return lo <= hi ? { lo, hi } : { lo: hi, hi: lo }; }
  const one = src.match(/(\d+)/);
  if (one) { const v = parseInt(one[1], 10); return { lo: v, hi: v }; }
  return null;
}

// ---------------------------------------------------------------------------
// PROGRESİF YÜKLENME ASİSTANI
// Son kaydedilen antrenmana bakar: tüm setlerde hedef aralığın üstüne çıktıysan
// kilo artırmayı, setlerin yarısında alt sınırın altında kaldıysan azaltmayı önerir.
// ---------------------------------------------------------------------------
function overloadSuggestion(ex) {
  if (ex.kind !== "weight") return null;
  if (ex.sets.some(s => s.done)) return null;
  const range = parseRepRange(ex);
  if (!range) return null;
  const hist = historyFor(ex).filter(h => h.kind === "weight");
  const last = hist[hist.length - 1];
  if (!last || !last.sets || !last.sets.length) return null;
  if (ex.sugDismiss === last.ts) return null;

  const sets = last.sets.filter(s => s.tp !== "d");   // v96: drop set (bilerek düşürülen kilo) öneriyi etkilemez
  const plan = workSets(ex).filter(s => s.tp !== "d");
  if (!sets.length || !plan.length) return null;
  const maxKg = Math.max(...sets.map(s => num(s.kg)));
  const curMax = Math.max(...plan.map(s => num(s.kg)));
  const inc = incOf(ex);
  const allHit = sets.length >= plan.length && sets.every(s => num(s.reps) >= range.hi);
  const misses = sets.filter(s => num(s.reps) < range.lo).length;

  // v23: set zorluğu. Tüm setler hedefe ulaştı ama son set "Tükeniş" (ya da puanlananların çoğu Zor/Tükeniş) → artırma, aynı kiloda kal.
  const rated = sets.filter(s => EFFORT_LABELS[s.e]);
  const lastE = num(sets[sets.length - 1].e, 0);
  const hardShare = rated.length ? rated.filter(s => s.e >= 3).length / rated.length : 0;
  const tooHard = lastE === 4 || (rated.length >= 2 && hardShare > 0.5);
  const allEasy = rated.length === sets.length && sets.length >= 2 && sets.every(s => s.e === 1) && misses === 0;
  if (allHit && tooHard && maxKg > 0) {
    if (curMax !== maxKg) return null;
    return {
      type: "hold", ts: last.ts, kg: maxKg, reps: range.hi,
      text: lastE === 4
        ? wTxt(t("Geçen sefer tüm setlerde {hi}+ tekrar yaptın ama setler çok zor geçti (son sette tükeniş). {kg} kg'da bir seans daha kal; rahatlayınca artır.", { hi: String(range.hi), kg: fmtWNum(maxKg) }))
        : wTxt(t("Geçen sefer tüm setlerde {hi}+ tekrar yaptın ama setler çok zor geçti. {kg} kg'da bir seans daha kal; rahatlayınca artır.", { hi: String(range.hi), kg: fmtWNum(maxKg) }))
    };
  }
  if (!allHit && allEasy && maxKg > 0 && curMax <= maxKg) {
    const next = nextLevel(ex, maxKg);
    return {
      type: "up", ts: last.ts, kg: next, reps: range.lo,
      text: wTxt(t("Geçen sefer tüm setleri \"Kolay\" işaretledin. Kiloyu {from} → {to} kg'a çıkarmayı dene, {lo} tekrardan başla.", { from: fmtWNum(maxKg), to: fmtWNum(next), lo: String(range.lo) }))
    };
  }
  if (allHit) {
    if (curMax > maxKg || levelAtEnd(ex, maxKg, true)) return null; // zaten artırılmış ya da makinenin son kademesi
    const next = nextLevel(ex, maxKg);
    return {
      type: "up", ts: last.ts, kg: next, reps: range.lo,
      text: maxKg > 0
        ? wTxt(t("Geçen sefer tüm setlerde {hi}+ tekrar yaptın. Kiloyu {from} → {to} kg'a çıkar, {lo} tekrardan başla.", { hi: String(range.hi), from: fmtWNum(maxKg), to: fmtWNum(next), lo: String(range.lo) }))
        : wTxt(t("Geçen sefer tüm setlerde {hi}+ tekrar yaptın. {to} kg ek ağırlık dene veya daha zor bir varyasyona geç.", { hi: String(range.hi), to: fmtWNum(next) }))
    };
  }
  if (maxKg > 0 && misses * 2 >= sets.length) {
    if (curMax < maxKg || levelAtEnd(ex, maxKg, false)) return null; // zaten düşürülmüş ya da en düşük kademe
    const next = prevLevel(ex, maxKg);
    return {
      type: "down", ts: last.ts, kg: next, reps: range.lo,
      text: wTxt(t("Geçen sefer setlerin çoğunda {lo} tekrarın altında kaldın. Aynı kiloyla devam edebilir ya da {to} kg'a düşüp formu sağlamlaştırabilirsin.", { lo: String(range.lo), to: fmtWNum(next) }))
    };
  }
  return null;
}

// v23: Dinlenme haftası (deload) notu. Son 21 günde en az 3 seans var, bu seansların en iyi tahmini 1RM'i öncekilerin en iyisini
// geçmedi ve puanlanan setlerin çoğu (en az %70, en az 3 set) Zor/Tükeniş → yalnızca not; programı değiştirmez.
const DELOAD_WINDOW_MS = 21 * 24 * 3600000;
function deloadInfo(ex) {
  if (ex.kind !== "weight") return null;
  const hist = historyFor(ex).filter(h => h.kind === "weight" && h.sets && h.sets.length);
  if (!hist.length) return null;
  const now = Date.now(), from = now - DELOAD_WINDOW_MS;
  const win = hist.filter(h => h.ts >= from), before = hist.filter(h => h.ts < from);
  if (win.length < 3 || !before.length) return null;
  const best = hs => Math.max(...hs.map(h => Math.max(...h.sets.map(s => e1rm(s.kg, s.reps)))));
  const bWin = best(win), bBefore = best(before);
  if (!(bBefore > 0) || bWin > bBefore + 0.01) return null;
  const rated = [].concat(...win.map(h => h.sets.filter(s => EFFORT_LABELS[s.e])));
  if (rated.length < 3 || rated.filter(s => s.e >= 3).length / rated.length < 0.7) return null;
  const lastTs = win[win.length - 1].ts;
  if (ex.deloadDismiss === lastTs) return null;
  return { ts: lastTs, best: Math.round(bBefore), bestRaw: bBefore, sessions: win.length };
}
function deloadHtml(ex, exIdx) {
  if (ex.sets.some(s => s.done)) return "";
  const d = deloadInfo(ex);
  if (!d) return "";
  return `<div class="bg-[var(--t-warn-bg)] border border-[var(--t-warn-line)] rounded-2xl pl-3 pr-2 py-2 space-y-1.5" data-deload="${exIdx}">
      <div class="flex items-start gap-2.5"><span style="color:var(--t-warn-icon)" class="pt-0.5">${svgI("down", 20, 2.2)}</span>
        <span class="text-[13px] leading-snug text-[var(--t-warn-hi)]">${esc(wTxt(t("Son 3 haftada {sessions} seansta tahmini 1RM'in ~{best} kg'ı geçmedi ve setler çoğunlukla zor geçti. Bu hareket için bir hafta kiloyu ~%10 hafifletmeyi (dinlenme haftası) düşünebilirsin.", { sessions: String(d.sessions), best: String(isImperial() ? Math.round(wRaw(d.bestRaw)) : d.best) })))}</span></div>
      <div class="flex justify-end"><button onclick="dismissDeload(${exIdx})" class="text-[12px] t-muted h-11 px-3">${t("Anladım")}</button></div>
    </div>`;
}
function dismissDeload(exIdx) {
  const ex = activeDay().exercises[exIdx];
  const d = ex && deloadInfo(ex);
  if (!d) return;
  ex.deloadDismiss = d.ts;
  renderAll();
}
function suggestionHtml(ex, exIdx) {
  const sg = overloadSuggestion(ex);
  if (!sg) return deloadHtml(ex, exIdx);
  if (sg.type === "hold") return `${deloadHtml(ex, exIdx)}
    <div class="t-panel rounded-2xl pl-3 pr-2 py-2 space-y-1.5" data-hold="${exIdx}">
      <div class="flex items-start gap-2.5"><span style="color:#1FD1C1" class="pt-0.5">${svgI("check", 20, 2.2)}</span><span class="text-[13px] leading-snug text-[var(--t-panel-text)]">${esc(sg.text)}</span></div>
      <div class="flex justify-end"><button onclick="dismissSuggestion(${exIdx})" class="text-[12px] t-muted h-11 px-3">${t("Anladım")}</button></div>
    </div>`;
  const up = sg.type === "up";
  const noLv = usesLevels(ex) && !ex.levels && !inferLevels(ex);
  return `
    <div class="${up ? "t-panel" : "bg-[var(--t-warn-bg)] border border-[var(--t-warn-line)]"} rounded-2xl pl-3 pr-2 py-2 space-y-2" data-sugg="${exIdx}">
      <div class="flex items-center justify-between gap-2.5">
        <span class="flex items-center gap-2.5 min-w-0">
          <span style="color:${up ? "var(--t-acc-text)" : "var(--t-warn-icon)"}">${svgI(up ? "up" : "down", 20, 2.2)}</span>
          <span class="text-[13px] leading-snug ${up ? "text-[var(--t-panel-text)]" : "text-[var(--t-warn-hi)]"}">${esc(sg.text)}</span>
        </span>
        <span class="flex flex-col gap-1.5 shrink-0">
          <button onclick="applySuggestion(${exIdx})" class="${up ? "t-btn" : "bg-amber-500 text-black font-extrabold"} h-11 px-3.5 rounded-xl text-[13px]">${fmtW(sg.kg)}</button>
        </span>
      </div>
      <div class="flex items-center justify-between gap-2">
        ${noLv ? `<button onclick="openEditExercise(${exIdx})" class="text-[12px] text-[var(--t-warn-hi)] underline text-left">${t("Makine kademelerini tanımla, doğru kiloyu önereyim")}</button>` : "<span></span>"}
        <button onclick="dismissSuggestion(${exIdx})" class="text-[12px] t-muted min-h-[44px] px-2">${t("Şimdi değil")}</button>
      </div>
    </div>`;
}

function applySuggestion(exIdx) {
  const ex = activeDay().exercises[exIdx];
  const s = overloadSuggestion(ex);
  if (!s) return;
  ex.sets.forEach(x => { if (x.tp === "w" || x.tp === "d") return; x.kg = s.kg; x.reps = s.reps; x.pr = false; x.vt = Date.now(); });   // v96: ısınma ve drop setlerine dokunmaz
  ex.sugDismiss = s.ts;
  toast(`${exNameL(ex.name)}: ${fmtW(s.kg)} × ${s.reps}`);
  renderAll();
}
function dismissSuggestion(exIdx) {
  const ex = activeDay().exercises[exIdx];
  const s = overloadSuggestion(ex);
  if (s) ex.sugDismiss = s.ts;
  renderAll();
}

// ---------------------------------------------------------------------------
// HAFTALIK KAS GRUBU SET SAYISI
// ---------------------------------------------------------------------------
// v72: yardımcı (dolaylı) kaslar. Her set hareketin ana kasına 1, yardımcı kaslarına 0,5 sayılır (kullanıcı kararı,
// 25 Kasım 2026: "yarım set sayılabilir"; haftalık 10–20 set yorumuna da dahil). Kayıt değişmez; adla türetilir.
// İlk eşleşen kural kazanır (boş liste = yardımcı kas yok, sonraki kurallara bakılmaz). Ana kas listeden çıkarılır.
const MUSCLE_SECONDARY = [
  [/copenhagen/, ["Karın"]],
  [/sumo goblet|lateral lunge|cossack/, ["Ön Bacak", "Arka Bacak & Kalça"]],   // v79: iç bacak ağırlıklı squat / lunge
  [/face pull|rear delt|reverse pec|reverse fly/, ["Sırt"]],
  [/neck|boyun|leg curl|hamstring curl|nordic|glute-ham|wrist|bilek|sissy|leg extension|hip thrust|glute|bridge|abduct|adduct|calf|kalf|crunch|plank|pullover|straight-?arm|farmer|chin tuck|gripper|towel hang|bottoms-up|radial|pronation|heel walk|tibialis|ball squeeze/, []],
  [/pec deck|fly|crossover|svend/, ["Omuz"]],
  [/\bdip/, ["Triceps", "Göğüs", "Omuz"]],
  [/close-?grip (barbell )?bench|jm press/, ["Göğüs", "Omuz"]],
  [/bench|chest press|push-?up|şinav|floor press|incline.*press|decline.*press|dumbbell press/, ["Triceps", "Omuz"]],
  [/overhead press|military|shoulder press|arnold|landmine (shoulder )?press|push press/, ["Triceps"]],
  [/upright row/, ["Biceps"]],
  [/deadlift|rack pull|\brdl\b|romanian|stiff/, ["Sırt", "Arka Bacak & Kalça", "Ön Kol"]],
  [/good morning|hyperextension|back extension/, ["Arka Bacak & Kalça", "Sırt"]],
  [/pull-?up|chin-?up|pulldown|\brow\b|barfiks/, ["Biceps", "Ön Kol"]],
  [/hammer|reverse [^()]*curl|zottman/, ["Ön Kol", "Biceps"]],
  [/curl/, ["Ön Kol"]],
  [/squat|leg press|lunge|step-?up|hack/, ["Arka Bacak & Kalça"]],
  [/kettlebell swing/, ["Ön Kol"]]
];
const _secCache = {};
function secondaryMuscles(name, primary) {
  const k = exKey(name);
  if (!_secCache[k]) { const r = MUSCLE_SECONDARY.find(([re]) => re.test(k)); _secCache[k] = r ? r[1] : []; }
  return _secCache[k].filter(m => m !== primary);
}
// counts'a bir hareketin n setini ekler: ana kas n, yardımcı kaslar n × 0,5
function addMuscleSets(counts, primary, name, n) {
  if (!primary || !(n > 0)) return;
  counts[primary] = (counts[primary] || 0) + n;
  secondaryMuscles(name, primary).forEach(m => { counts[m] = (counts[m] || 0) + n * 0.5; });
}
function weeklyMuscleSets(fromTs) {
  const counts = {};
  MUSCLES.forEach(m => { counts[m] = 0; });
  Object.keys(state.exerciseHistory).forEach(k => {
    state.exerciseHistory[k].forEach(sess => {
      if (sess.ts < fromTs || sess.kind === "cardio") return;
      const g = sess.muscle && MUSCLES.includes(sess.muscle) ? sess.muscle : autoMuscle(sess.name || k);
      addMuscleSets(counts, g, sess.name || k, (sess.sets || []).length);
    });
  });
  return counts;
}


// ---------------------------------------------------------------------------
// PLAKA & ISINMA HESAPLAYICI
// ---------------------------------------------------------------------------
const PLATES = [25, 20, 15, 10, 5, 2.5, 1.25];
const PLATE_CLS = { 25: "bg-rose-600 text-white", 20: "bg-sky-600 text-white", 15: "bg-amber-500 text-slate-950", 10: "bg-emerald-600 text-white", 5: "bg-slate-100 text-slate-900", 2.5: "bg-slate-600 text-white", 1.25: "bg-slate-500 text-white" };
// v53: lb plakaları (45 / 35 / 25 / 10 / 5 / 2,5) aynı renk sırasıyla
const PLATE_CLS_LB = { 45: "bg-rose-600 text-white", 35: "bg-sky-600 text-white", 25: "bg-amber-500 text-slate-950", 10: "bg-emerald-600 text-white", 5: "bg-slate-100 text-slate-900", 2.5: "bg-slate-600 text-white" };
let plateCtx = { name: "" };

// v53: plaka aracı GÖSTERİM biriminde çalışır (imperial'de lb). Bar: settings.barKg (kg) → seçenek; imperial'de
// her iki yönde en yakın seçenek gösterilir (20 kg → 45 lb, 35 lb → 15 kg); ayar yazılmaz.
function barDisp() {
  const kg = num(state.settings.barKg, 20);
  if (!(kg > 0)) return 0;
  const d = isImperial() ? kg / LB_KG : kg;   // kayıtlı kg → gösterim birimi
  return barOptions().filter(o => o > 0).reduce((x, o) => Math.abs(o - d) < Math.abs(x - d) ? o : x);   // en yakın seçenek, ayar yazılmaz
}
function setPlateBar(v) {
  state.settings.barKg = isImperial() ? dispToKg(num(v, 45)) : num(v, 20);
  saveState(); renderPlateTool();
}

const PLATE_MAX = { kg: 1000, lb: 2200 };   // v82: üstünde plaka hesabı yapılmaz (çok büyük sayı yazılınca donma)
function platesFor(total, bar) {
  const perSide = (total - bar) / 2;
  if (perSide < -1e-9) return { ok: false, reason: "light" };
  if (!(total <= (isImperial() ? PLATE_MAX.lb : PLATE_MAX.kg))) return { ok: false, reason: "heavy", list: [], rem: perSide, perSide, achieved: bar };
  let rem = Math.round(perSide * 100) / 100;
  const list = [];
  plateSet().forEach(p => { while (rem + 1e-9 >= p) { list.push(p); rem = Math.round((rem - p) * 100) / 100; } });
  return { ok: rem < 0.01, list, rem, perSide, achieved: bar + 2 * list.reduce((a, b) => a + b, 0) };
}

function plateChips(list) {
  if (!list.length) return `<span class="text-[var(--w-dim)]">${t("Plaka yok (sadece bar)")}</span>`;
  return list.map(p => `<span class="inline-flex items-center justify-center min-w-[2.25rem] px-1.5 py-1 rounded-md text-[12px] font-bold ${(isImperial() ? PLATE_CLS_LB : PLATE_CLS)[p]}">${fmtKg(p)}</span>`).join("");
}

function warmupSets(W, bar) {
  if (!(W > 0)) return [];
  const imp = isImperial();   // v53: W ve bar gösterim biriminde (imperial'de lb: 5 lb adım, bar + 45, 225 lb üstü %90)
  const step = bar > 0 ? (imp ? 5 : 2.5) : (imp ? 2.5 : 1);
  const out = [];
  if (bar > 0 && W >= bar + (imp ? 45 : 20)) out.push({ kg: bar, reps: 10, label: t("Boş bar") });
  const steps = [[0.4, 8], [0.6, 5], [0.8, 3]];
  if (W >= (imp ? 225 : 100)) steps.push([0.9, 1]);
  steps.forEach(([pct, reps]) => {
    const kg = roundTo(W * pct, step);
    const prev = out.length ? out[out.length - 1].kg : 0;
    if (kg > prev && kg < W && (bar === 0 || kg >= bar)) out.push({ kg, reps, label: t("%{p}", { p: String(Math.round(pct * 100)) }) });
  });
  return out;
}

function openPlateTool(exIdx) {
  const ex = activeDay().exercises[exIdx];
  const wk = workSets(ex), next = wk.find(s => !s.done) || wk[0] || ex.sets[0];   // v96: çalışma kilosu (ısınma seti değil)
  // v60: setlerde kilo yoksa geçmişteki son çalışma kilosu (eskiden 0 → "bardan hafif")
  const W = num(next && next.kg) || Math.max(...ex.sets.map(s => num(s.kg)), 0) || lastWorkKg(ex);
  const lv = usesLevels(ex);
  plateCtx = { name: ex.name, exIdx, levels: lv ? levelListOf(ex) : null, lv };
  $("chartTitle").textContent = exNameL(ex.name);
  const bar = barDisp();
  if (lv && !plateCtx.levels) {
    $("chartBody").innerHTML = `<div class="text-sm text-[var(--w-muted)] space-y-3">
      <p>${equipOf(ex) === "dumbbell" ? t("Bu hareket için dambıl kademeleri tanımlı değil. Kademeleri girersen ısınma setlerini ve kilo artırma önerilerini makinede gerçekten seçebileceğin kilolara göre hesaplarım.") : t("Bu hareket için makine kademeleri tanımlı değil. Kademeleri girersen ısınma setlerini ve kilo artırma önerilerini makinede gerçekten seçebileceğin kilolara göre hesaplarım.")}</p>
      <button onclick="closeModal('chartModal'); openEditExercise(${exIdx})" class="w-full w-btn text-sm font-semibold py-2.5 rounded-lg">${t("Kademeleri tanımla")}</button></div>`;
    openModal("chartModal");
    return;
  }
  $("chartBody").innerHTML = `
    <div class="grid ${lv ? "grid-cols-1" : "grid-cols-2"} gap-2 text-xs">
      <div><label for="ptKg" class="block text-[var(--w-muted)] mb-1">${wTxt(t("Çalışma kilosu (kg)"))}</label>
        <input id="ptKg" data-ghost type="text" inputmode="decimal" value="${esc(fmtWNum(W))}" oninput="renderPlateTool()" class="w-full p-2 rounded-lg text-base text-center font-bold" /></div>
      ${lv ? "" : `<div><label for="ptBar" class="block text-[var(--w-muted)] mb-1">${t("Bar ağırlığı")}</label>
        <select id="ptBar" onchange="setPlateBar(this.value)" class="w-full p-2 rounded-lg text-sm">
          ${(isImperial() ? [[45, t("45 lb Olimpik bar")], [35, t("35 lb Bar")], [15, t("15 lb EZ / kısa bar")], [0, t("Bar yok / plakalı makine")]] : [[20, t("20 kg Olimpik bar")], [15, t("15 kg Bar")], [10, t("10 kg EZ / kısa bar")], [0, t("Bar yok / plakalı makine")]]).map(([v, l]) => `<option value="${v}" ${v === bar ? "selected" : ""}>${l}</option>`).join("")}
        </select></div>`}
    </div>
    <div id="ptOut" class="mt-3 space-y-3"></div>`;
  renderPlateTool();
  openModal("chartModal");
}

function warmupLevels(list, W) {   // makine / dambıl: var olan kademelerden ısınma setleri (gösterim biriminde)
  const wu = [];
  [[0.5, 10], [0.7, 6], [0.85, 3]].forEach(([p, r]) => {
    const kg = nearestLevelBelow(list, W * p);
    if (kg < W - 0.01 && (!wu.length || kg > wu[wu.length - 1].kg)) wu.push({ kg, reps: r, label: t("%{p}", { p: String(Math.round(p * 100)) }) });
  });
  return wu;
}
function renderLevelTool() {
  const out = $("ptOut");
  const list = plateCtx.levels.map(v => num(kgToDisp(v)));   // v53: kademeler kg saklı, araç gösterim biriminde
  const W = Math.max(0, num($("ptKg").value, 0));
  if (W <= 0) {
    out.innerHTML = `<div class="bg-[var(--w-elev0)] border border-[var(--w-line)] rounded-xl p-3">
      <div class="text-[12px] text-[var(--w-muted)] mb-1.5">${t("Bu makinenin kademeleri:")}</div>
      <div class="flex flex-wrap gap-1.5">${list.slice(0, 12).map(v => `<span class="inline-flex items-center justify-center min-w-[3rem] px-2 py-1.5 rounded-lg text-[12px] font-bold bg-[var(--w-elev)] text-[var(--t-text2)]">${fmtKg(v)}</span>`).join("")}${list.length > 12 ? '<span class="text-[var(--w-dim)] text-xs self-center">…</span>' : ""}</div>
      <div class="text-[12px] text-[var(--w-dim)] mt-2">${t("Isınma setlerini görmek için çalışma kilonu yaz.")}</div></div>`;
    return;
  }
  const near = nearestLevelBelow(list, W);
  const idx = list.indexOf(near);
  const around = list.slice(Math.max(0, idx - 3), idx + 4);
  const chips = around.map(v => `<span class="inline-flex items-center justify-center min-w-[3rem] px-2 py-1.5 rounded-lg text-[12px] font-bold ${Math.abs(v - W) < 0.01 ? "w-btn" : "bg-[var(--w-elev)] text-[var(--w-text2)]"}">${fmtKg(v)}</span>`).join("");
  const exact = list.some(v => Math.abs(v - W) < 0.01);
  const wu = warmupLevels(list, W);
  out.innerHTML = `
    <div class="bg-[var(--w-elev0)] border border-[var(--w-line)] rounded-xl p-3">
      <div class="text-[12px] text-[var(--w-muted)] mb-1.5">${t("Bu kiloya yakın kademeler:")}</div>
      <div class="flex flex-wrap gap-1.5">${chips}</div>
      ${exact ? "" : `<div class="text-[12px] text-[var(--w-warn-text)] mt-2">${wTxt(t(W < near ? "{kg} kg bu makinede yok; en düşük kademe <b>{near} kg</b>." : "{kg} kg bu makinede yok; en yakın alt kademe <b>{near} kg</b>.", { kg: fmtKg(W), near: fmtKg(near) }))}</div>`}
    </div>
    <div>
      <div class="text-[12px] font-bold text-[var(--w-dim)] tracking-wide mb-1.5">${t("ISINMA SETLERİ")}</div>
      ${wu.length ? `<div class="space-y-1">${wu.map(w => `<div class="flex items-center justify-between gap-2 text-xs bg-[var(--w-elev0)] border border-[var(--w-line)] rounded-lg px-2.5 py-1.5"><span class="text-[var(--w-muted)] w-14">${w.label}</span><span class="font-bold text-[var(--w-text1)]">${fmtKg(w.kg)} ${wUnit()} × ${w.reps}</span><span></span></div>`).join("")}
        <div class="flex items-center justify-between gap-2 text-xs bg-[var(--w-panel)] border border-[var(--w-panel-line)] rounded-lg px-2.5 py-1.5"><span class="text-[var(--w-acc)] w-14">${t("Çalışma")}</span><span class="font-bold text-[var(--w-acc)]">${fmtKg(W)} ${wUnit()}</span><span></span></div></div>
        <p class="text-[12px] text-[var(--w-dim)] mt-1.5">${t("Isınma kiloları makinede var olan kademelere yuvarlandı. Tonaja ve set sayısına dahil edilmez.")}</p>${warmAddBtnHtml(wu)}`
      : `<div class="text-xs text-[var(--w-dim)]">${t("Bu kiloda ayrı ısınma setine gerek yok.")}</div>`}
    </div>`;
}

function renderPlateTool() {
  const out = $("ptOut");
  if (!out) return;
  if (plateCtx.lv && plateCtx.levels) { renderLevelTool(); return; }
  const W = Math.max(0, num($("ptKg").value, 0));
  const bar = num($("ptBar").value, 20);
  let html = "";
  if (bar > 0) {
    const r = platesFor(W, bar);
    if (!r.ok && r.reason === "heavy") {
      html += `<div class="text-xs text-[var(--w-warn-text)] bg-[var(--w-warn-bg)] border border-[var(--w-warn-line)] rounded-lg px-3 py-2">${wTxt(t("Plaka hesabı en fazla {n} kg için yapılır.", { n: fmtKg(isImperial() ? PLATE_MAX.lb : PLATE_MAX.kg) }))}</div>`;
    } else if (!r.ok && r.reason === "light") {
      html += `<div class="text-xs text-[var(--w-warn-text)] bg-[var(--w-warn-bg)] border border-[var(--w-warn-line)] rounded-lg px-3 py-2">${wTxt(t("Bu kilo {bar} kg'lık bardan hafif.", { bar: fmtKg(bar) }))}</div>`;
    } else {
      html += `<div class="bg-[var(--w-elev0)] border border-[var(--w-line)] rounded-xl p-3">
        <div class="text-[12px] text-[var(--w-muted)] mb-1.5">${wTxt(t("Barın HER İKİ tarafına takılacak plakalar ({n} kg / taraf):", { n: fmtKg(r.perSide) }))}</div>
        <div class="flex flex-wrap gap-1.5">${plateChips(r.list)}</div>
        ${r.ok ? "" : `<div class="text-[12px] text-[var(--w-warn-text)] mt-2">${wTxt(t("Elindeki plakalarla tam {kg} kg yapılamıyor; altındaki en yakın: <b>{n} kg</b>", { kg: fmtKg(W), n: fmtKg(r.achieved) }))}</div>`}
      </div>`;
    }
  }
  const wu = warmupSets(W, bar);
  html += `<div>
    <div class="text-[12px] font-bold text-[var(--w-dim)] tracking-wide mb-1.5">${t("ISINMA SETLERİ")}</div>
    ${wu.length ? `<div class="space-y-1">${wu.map(w => {
      const pr = bar > 0 ? platesFor(w.kg, bar) : null;
      return `<div style="grid-template-columns:52px 92px minmax(0,1fr)" class="grid items-center gap-2 text-xs bg-[var(--w-elev0)] border border-[var(--w-line)] rounded-lg px-2.5 py-1.5">
        <span class="text-[var(--w-muted)]">${w.label}</span>
        <span class="whitespace-nowrap font-bold text-[var(--w-text1)]">${fmtKg(w.kg)} ${wUnit()} × ${w.reps}</span>
        <span class="text-[11px] text-[var(--w-dim)] text-right [overflow-wrap:anywhere]">${pr && pr.ok && pr.list.length ? t("taraf: {list}", { list: pr.list.map(fmtKg).join("+") }) : ""}</span>
      </div>`;
    }).join("")}
    <div style="grid-template-columns:52px 92px minmax(0,1fr)" class="grid items-center gap-2 text-xs bg-[var(--w-panel)] border border-[var(--w-panel-line)] rounded-lg px-2.5 py-1.5">
      <span class="text-[var(--w-acc)]">${t("Çalışma")}</span><span class="whitespace-nowrap font-bold text-[var(--w-acc)]">${fmtKg(W)} ${wUnit()}</span><span></span>
    </div></div>
    <p class="text-[12px] text-[var(--w-dim)] mt-1.5">${t("Isınma setleri yorulmadan yapılır, aralarında 1–2 dk dinlen. Tonaja ve set sayısına dahil edilmez.")}</p>${warmAddBtnHtml(wu)}`
    : `<div class="text-xs text-[var(--w-dim)]">${t("Isınma önerisi için çalışma kilosu gir (hafif kilolarda ayrı ısınma gerekmez).")}</div>`}
  </div>`;
  out.innerHTML = html;
}

// ---------------------------------------------------------------------------
// PLANLANAN / YENEN
// ---------------------------------------------------------------------------
function eatenTotals() {
  let p = 0, c = 0, f = 0, cal = 0;
  dayMeals().forEach(m => { if (!m.done) return; m.items.forEach(i => { const x = calcItemMacros(i); p += x.p; c += x.c; f += x.f; cal += x.cal; }); });
  return { p, c, f, cal };
}
function setMacroView(v) { state.settings.macroView = v === "plan" ? "plan" : "eaten"; renderAll(); }

// ---------------------------------------------------------------------------
// AKILLI KALORİ KOÇU
// Tartı trendi (doğrusal regresyon) + günlük alınan kalori ortalamasından gerçek
// enerji harcamanı (TDEE) tahmin eder ve hedef kalorine düzeltme önerir.
// ---------------------------------------------------------------------------
const COACH_WINDOW_DAYS = 28;
const COACH_MAX_STEP = 250; // tek seferde en fazla ±250 kcal (kademeli düzeltme)

function coachAnalysis() {
  const now = Date.now();
  const from = now - COACH_WINDOW_DAYS * DAY_MS;
  // v60: zamana göre sıralı, her günden yalnız son tartı (eski yedeklerden gelen aynı gün çift kayıt regresyonu ağırlaştırmasın)
  const byDay = {};
  state.weightLogs.filter(l => num(l.ts) > 0 && l.ts >= from && num(l.weight) > 0).sort((a, b) => a.ts - b.ts)
    .forEach(l => { byDay[todayStr(new Date(l.ts))] = { t: l.ts, w: num(l.weight) }; });
  const pts = Object.values(byDay).sort((a, b) => a.t - b.t);
  const res = { ready: false, n: pts.length, spanDays: 0 };
  if (pts.length >= 2) res.spanDays = (pts[pts.length - 1].t - pts[0].t) / DAY_MS;
  if (pts.length < 4 || res.spanDays < 10) return res;

  // Doğrusal regresyon: kg/gün
  const t0 = pts[0].t;
  const xs = pts.map(p => (p.t - t0) / DAY_MS), ys = pts.map(p => p.w);
  const mx = xs.reduce((a, b) => a + b, 0) / xs.length, my = ys.reduce((a, b) => a + b, 0) / ys.length;
  let sxy = 0, sxx = 0;
  xs.forEach((x, i) => { sxy += (x - mx) * (ys[i] - my); sxx += (x - mx) * (x - mx); });
  if (sxx <= 0) return res;
  const slope = sxy / sxx;
  const weekly = slope * 7;

  // Bu aralıktaki günlük kalori ortalaması (öğün tiki varsa yenen, yoksa plan)
  // v82: yalnız ilk tartıdan son tartıya kadar olan günler (son tartıdan sonra yenenler kilo değişimine yansımadı)
  const fromKey = todayStr(new Date(pts[0].t)), toKey = todayStr(new Date(pts[pts.length - 1].t));
  const intakes = Object.keys(state.dailyLogs).filter(k => k >= fromKey && k < toKey).map(k => {
    const d = state.dailyLogs[k];
    return dayEaten(d) ? num(d.eatenKcal) : num(d.kcal);
  }).filter(v => v > 0);
  const targets = getTargets();
  const intakeAssumed = intakes.length < 5;
  const avgIntake = intakeAssumed ? targets.calTarget : intakes.reduce((a, b) => a + b, 0) / intakes.length;

  const tdeeEst = Math.round(avgIntake - (weekly * 7700) / 7);
  const female = state.settings.sex === "female";
  const floor = female ? 1400 : 1750;
  const goal = targets.goal;
  const gainAdd = goal === "gain" ? Math.round(tdeeEst * (GAIN_PACE[state.settings.gainPace] || GAIN_PACE.mid)) : 0;
  const desired = Math.max(floor, goal === "lose" ? tdeeEst - state.deficit : goal === "gain" ? tdeeEst + gainAdd : tdeeEst);
  let fullDelta = Math.round((desired - targets.calTarget) / 50) * 50;
  // v50: hedefin tersine öneri yok — kilo alamayana "azalt", kilo veremeyene "artır" denmez
  // (az yiyen kişinin ölçülen harcaması düşük çıkar; çözüm hedefi tutturmak, uyarı ayrıca gösterilir)
  if (goal === "gain" && weekly < 0.05 && fullDelta < 0) fullDelta = 0;
  if (goal === "lose" && weekly >= 0 && fullDelta > 0) fullDelta = 0;
  if (targets.manual) fullDelta = 0;   // v85: kendi hedefin varken koç hedefi değiştirmez (yalnız gözlem)
  let delta = Math.max(-COACH_MAX_STEP, Math.min(COACH_MAX_STEP, fullDelta));
  const adj = targets.calTarget - (targets.tdee + targets.goalDelta);   // v82: alt sınırda birikmiş düzeltme değil, uygulanan fark
  if (adj + delta > 1000) delta = 1000 - adj;
  if (adj + delta < -1000) delta = -1000 - adj;

  const expectedWeekly = targets.effDelta === 0 ? 0 : (targets.effDelta * 7) / 7700;   // v82: alt sınırdaki gerçek fark
  const pctPerWeek = (weekly / state.weight) * 100;
  return {
    ready: true, goal, n: pts.length, spanDays: res.spanDays, weekly, expectedWeekly, pctPerWeek,
    avgIntake: Math.round(avgIntake), intakeDays: intakes.length, intakeAssumed,
    tdeeEst, tdeeFormula: targets.tdee, desired, delta, fullDelta, newTarget: targets.calTarget + delta, calTarget: targets.calTarget,
    manual: !!targets.manual,
    tooFast: goal === "lose" && pctPerWeek < -1.0, gaining: goal === "lose" && weekly > 0.1 && state.deficit > 0,
    gainTooFast: goal === "gain" && pctPerWeek > 0.5, notGaining: goal === "gain" && weekly < 0.05,
    keepDrift: goal === "keep" && Math.abs(pctPerWeek) > 0.25
  };
}


function applyCoach() {
  const a = coachAnalysis();
  if (!a.ready || a.delta === 0 || a.manual) return;
  // v82: düzeltme doğrudan yeni hedefe göre yazılır (alt sınırdayken birikmiş düzeltme yüzünden hedef değişmeyebiliyordu)
  const tg = getTargets();
  state.settings.calAdjust = Math.max(-1000, Math.min(1000, Math.round(a.newTarget - (tg.tdee + tg.goalDelta))));
  state.settings.coachAppliedAt = Date.now();
  const d = getTargets().calTarget - tg.calTarget;
  toast(t("Hedef kalori {v} kcal ayarlandı", { v: (d > 0 ? "+" : "") + d }));
  renderAll();
}
async function resetCoachAdjust() {
  if (!(await askConfirm(t("Koç düzeltmesi sıfırlansın mı?"), t("Hedef kalorin formülün hesapladığı değere döner."), t("Sıfırla")))) return;
  state.settings.calAdjust = 0;
  state.settings.coachAppliedAt = 0;
  renderAll();
}
function coachHintText() {
  const a = coachAnalysis();
  if (!a.ready || Math.abs(a.delta) < 100) return "";
  const applied = num(state.settings.coachAppliedAt, 0);
  if (applied && Date.now() - applied < 7 * DAY_MS) return "";
  return a.delta > 0 ? t("Koç önerisi: hedefini {n} kcal artır", { n: String(Math.abs(a.delta)) }) : t("Koç önerisi: hedefini {n} kcal azalt", { n: String(Math.abs(a.delta)) });
}

// ============================================================================
// v8 — GERİ AL, SIRADAKİ GÜN, AKTİF ANTRENMAN, ÖĞÜN PLANLARI, TAKVİYELER,
//       VÜCUT ÖLÇÜLERİ, ANTRENMAN SÜRESİ, PAYLAŞILABİLİR ÖZET KARTI
// ============================================================================

// ---------------------------------------------------------------------------
// GERİ AL
// ---------------------------------------------------------------------------
let undoSnap = null;
function snapshot() { if (watchOn) woIds(); undoSnap = JSON.stringify(state); }   // v99: geri gelen setin kimliği saattekiyle aynı kalsın
// v96: ekranda yalnız SON işlemin "Geri al"ı durur (eskisi yanlış işlemi geri alıyordu). fn verilirse bütün kayıt değil
// yalnız o iş geri alınır (set silme): arada yazılan kilo ve ✓ kaybolmaz.
// Bütün kaydı geri alan düğme, araya başka bir değişiklik girince kalkar (yoksa o değişikliği de silerdi); ekran / sekme
// değiştirmek değişiklik sayılmaz. saveState her kayıtta undoStale() çağırır.
const UNDO_VIEW_KEYS = ["activeTab", "gymView", "gymActive", "nutriView", "progressView", "libRange", "nutriHistRange", "activeWorkoutDayIdx", "foodSnap"];
let undoBase = "";
function undoSig() { return JSON.stringify(state, (k, v) => (UNDO_VIEW_KEYS.includes(k) ? undefined : v)); }
function undoArm() {
  const my = undoSnap;
  undoBase = "";
  setTimeout(() => { if (my && undoSnap === my && document.querySelector('#toastWrap [data-undo="state"]')) undoBase = undoSig(); }, 0);
}
function undoStale() {
  if (!undoBase) return;
  if (!document.querySelector('#toastWrap [data-undo="state"]')) { undoBase = ""; return; }
  if (undoSig() !== undoBase) { undoBase = ""; dropUndo("state"); }
}
// v99: kullanıcının görmediği düzenleme (setlere kimlik verme) bekleyen "Geri al"ı düşürmez
function undoKeep(fn) { const same = !!undoBase && undoSig() === undoBase; fn(); if (same) undoBase = undoSig(); }
// v99: saatten / kilit ekranından set geldi: daha eski kopyaya dönmek o seti silerdi. Kopya bırakılır, düğme kalkar.
function undoForget() { undoSnap = null; dropUndo("state"); }
function offerUndo(msg, fn, note) { tapGuardArm(); dropUndo(); if (!fn && !undoSnap) { toast(msg); return; } if (!fn) undoArm(); toast(msg, "ok", { undo: fn ? "own" : "state", note, label: t("Geri al"), fn: fn || doUndo }); }
function dropUndo(kind) { document.querySelectorAll("#toastWrap [data-undo]").forEach(x => { if (!kind || x.dataset.undo === kind) x.remove(); }); }
function doUndo() {
  if (!undoSnap) return;
  const snapUsed = undoSnap, w = state.watch;
  state = normalizeState(JSON.parse(undoSnap));
  watchUndo(w);   // v99
  undoSnap = null;
  renderAll();
  if (typeof animUndoReturn === "function") animUndoReturn(snapUsed);   // v57 ANİM: silme ve geri al
  if (profileIsOpen()) fillProfileFields();   // v42: Profil otomatik kaydında Geri al kutuları da geri getirir
  if (!$("flexModal").classList.contains("hidden")) flexDraw();   // v104
  toast(t("Geri alındı"));
}

// ---------------------------------------------------------------------------
// SIRADAKİ ANTRENMAN GÜNÜ
// ---------------------------------------------------------------------------
function nextDayIdx() {
  const logs = state.workoutLogs;
  if (!logs.length || !state.workoutDays.length) return null;
  const last = logs[logs.length - 1];
  let i = last.dayId ? state.workoutDays.findIndex(d => d.id === last.dayId) : -1;
  if (i < 0) i = state.workoutDays.findIndex(d => d.name === last.dayName);
  if (i < 0) return null;
  return (i + 1) % state.workoutDays.length;
}
function workoutInProgress() {
  return state.workoutDays.some(d => d.exercises.some(e => e.sets.some(s => s.done)));
}
function autoSelectNextDay() {
  if (workoutInProgress()) return;
  const n = nextDayIdx();
  if (n != null) setDayIdx(n);
}

// Aktif antrenman: sıradaki yapılmamış set
function nextSetPtr(day) {
  for (let e = 0; e < day.exercises.length; e++) {
    const s = day.exercises[e].sets.findIndex(x => !x.done);
    if (s >= 0 && day.exercises[e].ss) { const k = ssPick(day, e); if (k) return k; }   // v75: süperset sırası A1 B1 A2 B2
    if (s >= 0) return { e, s };
  }
  return null;
}
function scrollToExercise(idx) {
  requestAnimationFrame(() => {
    const el = $("exCard_" + idx);
    if (el) el.scrollIntoView({ behavior: animOK() ? "smooth" : "auto", block: "start" });
  });
}

// ---------------------------------------------------------------------------
// ANTRENMAN SÜRESİ
// ---------------------------------------------------------------------------
const MAX_WORKOUT_MIN = 300; // 5 saati aşan süre "unutulmuş" sayılır, kaydedilmez
function fmtDuration(ms) {
  const totalSec = Math.max(0, Math.floor(ms / 1000));
  const h = Math.floor(totalSec / 3600), m = Math.floor((totalSec % 3600) / 60), s = totalSec % 60;
  return h > 0 ? `${h}:${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}` : `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
}
function fmtMinutes(min) {
  min = Math.round(min);
  if (min >= 60 && min % 60 === 0) return t("{h} sa", { h: min / 60 });
  return min >= 60 ? t("{h} sa {m} dk", { h: Math.floor(min / 60), m: min % 60 }) : t("{m} dk", { m: min });
}

// ---------------------------------------------------------------------------
// ÖĞÜN PLANLARI (Antrenman / Dinlenme günü ayrı menü)
// ---------------------------------------------------------------------------
function curMeals() {
  return state.settings.separatePlans && state.dayType === "rest" ? state.restMeals : state.meals;
}
function otherMeals() {
  return curMeals() === state.meals ? state.restMeals : state.meals;
}
function deleteMeal(mIdx) {
  const meals = curMeals();
  snapshot();
  const ttl = meals[mIdx].title;
  meals.splice(mIdx, 1);
  if (meals === state.restMeals && !meals.length) state.restMealsEmptyOk = true;   // v82: boş dinlenme menüsü bilinçli
  renderAll();
  offerUndo(t("\"{ad}\" silindi", { ad: ttl }));
}
function copyMeal(mIdx) {
  const src = curMeals()[mIdx];
  const copy = { ...clone(src), id: "meal_" + Date.now(), done: false };
  if (state.settings.separatePlans) {
    otherMeals().push(copy);
    toast(curMeals() === state.meals ? t("⧉ \"{ad}\" dinlenme günü menüsüne kopyalandı", { ad: src.title }) : t("⧉ \"{ad}\" antrenman günü menüsüne kopyalandı", { ad: src.title }));
  } else {
    copy.title = src.title + t(" (kopya)");   // v47: kayıtlı varsayılan, yeni kayıt için o anki dilde
    curMeals().splice(mIdx + 1, 0, copy);
    toast(t("⧉ Öğün kopyalandı"));
  }
  renderAll();
}

// ---------------------------------------------------------------------------
// TAKVİYELER (düzenlenebilir liste)
// ---------------------------------------------------------------------------
let suppEdit = false;
// v17: takviye zamanlama etiketleri
const SUPP_TIMES = [["morning", "Sabah tok"], ["pre", "Antrenman öncesi"], ["post", "Antrenman sonrası"], ["bed", "Yatmadan önce"], ["custom", "Özel"]];
// v24: Bugün'de 3 ana grup (zaman → grup); özel etiketler kendi başlığıyla, zamansızlar "Diğer"
const SUPP_GROUPS = [["İlk öğünle", "sun", ["morning"]], ["Antrenman / Gün içi", "zap", ["pre", "post"]], ["Akşam / Uyku öncesi", "moon", ["bed"]]];
function normalizeSuppDose(x) {
  if (x.note !== undefined) { x.note = String(x.note || "").slice(0, 40); if (!x.note) delete x.note; }
  if (x.preset !== undefined && !SUPP_PRESETS.some(p => p.key === x.preset)) delete x.preset;
  const d = num(x.dose, 0);
  if (!(d > 0)) { SUPP_DOSE_KEYS.forEach(k => delete x[k]); return; }
  x.dose = r2(d);
  x.unit = String(x.unit || "").slice(0, 16);
  x.step = num(x.step, 0) > 0 ? r2(num(x.step)) : 1;
  x.min = num(x.min, 0) > 0 ? Math.min(r2(num(x.min)), x.dose) : Math.min(x.step, x.dose);
  x.max = num(x.max, 0) >= x.dose ? r2(num(x.max)) : Math.max(x.dose, x.step * 10);
}
// Elle yazılan doz için mantıklı adım ve sınırlar
function suppDoseDefaults(dose, unit) {
  const u = normSearch(unit);
  let step = /olcek|scoop/.test(u) ? 0.5 : /^(mcg|µg|ug|iu)$/.test(u) ? (dose >= 1000 ? 500 : dose >= 100 ? 50 : 5)
    : u === "mg" ? (dose >= 100 ? 50 : 5) : dose >= 100 ? 50 : dose >= 20 ? 5 : dose % 1 ? 0.5 : 1;
  step = Math.min(step, dose);
  return { step, min: step, max: r2(Math.max(dose * 4, step * 10)) };
}
function suppTimeLabel(s) {
  if (s.time === "custom") return s.timeLabel || t("Özel");
  const slot = SUPP_TIMES.find(x => x[0] === s.time);
  return slot ? t(slot[1]) : "";
}
function suppDoseText(s) { return s.dose ? `${fmtDose(s.dose)} ${s.unit || ""}`.trim() : ""; }
function suppPillHtml(s) {
  const on = !!state.supplements[s.id], sid = esc(JSON.stringify(s.id));
  const sub = [s.dose ? `<b>${esc(suppDoseText(s))}</b>` : "", esc(s.note || (s.time === "pre" || s.time === "post" ? suppTimeLabel(s) : ""))].filter(Boolean).join(" · ");
  const stepper = s.dose ? `<div class="n-step">
      <button onclick="changeSuppDose(${sid}, -1)" ${s.dose - s.step < s.min - 1e-9 ? "disabled" : ""} aria-label="${esc(t("{ad} dozunu azalt", { ad: s.name }))}">${svgI("minus", 18, 2.5)}</button>
      <button onclick="changeSuppDose(${sid}, 1)" ${s.dose + s.step > s.max + 1e-9 ? "disabled" : ""} aria-label="${esc(t("{ad} dozunu artır", { ad: s.name }))}">${svgI("plus", 18, 2.5)}</button>
    </div>` : "";
  return `<div class="n-pill ${on ? "taken" : ""}" data-supp-pill="${esc(s.id)}">
    <button onclick="toggleSupp(${sid})" class="n-pill-main" aria-pressed="${on ? "true" : "false"}">
      <span class="n-pill-check">${svgI("check", 14, 3)}</span>
      <span class="min-w-0"><span class="n-pill-name">${esc(s.name)}</span>${sub ? `<span class="n-pill-dose">${sub}</span>` : ""}</span>
    </button>${stepper}
  </div>`;
}
function renderSupps() {
  const list = state.supplementList;
  const done = list.filter(s => state.supplements[s.id]).length;
  $("suppCounter").textContent = t("{done} / {n} tamamlandı", { done, n: list.length });
  $("suppCounter").classList.toggle("hidden", !list.length);
  $("suppBarWrap").classList.toggle("hidden", !list.length);
  $("suppBar").style.width = (list.length ? Math.round(done / list.length * 100) : 0) + "%";
  $("suppCard").classList.toggle("all-done", list.length > 0 && done === list.length);
  const edit = $("suppEditBtn");
  edit.setAttribute("aria-label", suppEdit ? t("Bitti") : t("Takviyeleri düzenle"));
  edit.innerHTML = suppEdit ? svgI("check", 16) + t("Bitti") : svgI("edit", 16) + t("Düzenle");
  let html;
  if (suppEdit) {
    html = `<div class="w-full space-y-2" id="suppEditList">${list.map((s, i) => `<div class="n-pill-edit space-y-1.5" data-supp-row="${i}">
        <div class="flex items-center gap-2 min-h-[44px]">
          <span class="flex-1 min-w-0 text-[14px] font-semibold pl-1 n-text" style="overflow-wrap:anywhere">${esc(s.name)}</span>
          <button onclick="removeSupp(${i})" class="w-11 h-11 shrink-0 rounded-full flex items-center justify-center n-over" aria-label="${esc(t("{ad} sil", { ad: s.name }))}">${svgI("trash", 18)}</button>
        </div>
        <div class="flex items-center gap-2">
          <select onchange="setSuppTime(${i}, this.value)" class="n-in h-11 flex-1 min-w-0" aria-label="${esc(t("{ad} ne zaman alınır?", { ad: s.name }))}">
            <option value="" ${!s.time ? "selected" : ""}>${t("Zaman seç")}</option>
            ${SUPP_TIMES.map(([k, l]) => `<option value="${k}" ${s.time === k ? "selected" : ""}>${k === "custom" && s.time === "custom" ? esc(suppTimeLabel(s)) : esc(t(l))}</option>`).join("")}
          </select>
          <button onclick="editSuppDose(${i})" class="n-chip shrink-0" data-supp-dose="${i}" aria-label="${esc(t("{ad} dozu", { ad: s.name }))}">${s.dose ? esc(t("Doz: {d}", { d: suppDoseText(s) })) : t("+ Doz")}</button>
        </div>
      </div>`).join("")}</div>`;
    const presets = SUPP_PRESETS.filter(p => !list.some(s => s.preset === p.key || p.m.test(normSearch(s.name))));
    if (presets.length) html += `<div class="n-sgroup">${t("Hazır takviyeler")}</div><div class="flex flex-wrap gap-2" id="suppPresets">${presets.map(p =>
      `<button onclick="addPresetSupp('${p.key}')" class="n-chip add">+ ${esc(t(p.name))}</button>`).join("")}</div>`;
    html += `<div class="flex flex-wrap gap-2 pt-1"><button onclick="addSupp()" class="n-chip add">${t("+ Ekle")}</button></div>`;
  } else {
    const groups = SUPP_GROUPS.map(([l, ic, times]) => [t(l), ic, times.flatMap(tm => list.filter(s => s.time === tm))]);
    [...new Set(list.filter(s => s.time === "custom").map(suppTimeLabel))]
      .forEach(l => groups.push([l, "clock", list.filter(s => s.time === "custom" && suppTimeLabel(s) === l)]));
    const untimed = list.filter(s => !suppTimeLabel(s));
    const anyTimed = groups.some(g => g[2].length);
    if (untimed.length) groups.push([anyTimed ? t("Diğer") : "", "", untimed]);
    html = groups.filter(g => g[2].length).map(([l, ic, ss]) =>
      (l ? `<div class="n-sgroup" data-supp-group="${esc(l)}">${ic ? svgI(ic, 15) : ""}${esc(l)}</div>` : "")
      + `<div class="n-pills">${ss.map(suppPillHtml).join("")}</div>`).join("");
    if (!list.length) html = `<p class="text-[13px] n-dim">${t("Takviye listen boş. Düzenle'den ekleyebilirsin.")}</p>`;
  }
  $("suppList").innerHTML = html;
}
function changeSuppDose(id, dir) {
  const s = state.supplementList.find(x => x.id === id);
  if (!s || !s.dose) return;
  const nd = r2(s.dose + dir * s.step);
  if (nd < s.min - 1e-9 || nd > s.max + 1e-9) return;
  s.dose = nd;
  renderAll();
}
async function editSuppDose(i) {
  const s = state.supplementList[i];
  if (!s) return;
  const v = await askText(t("Doz ve birim"), suppDoseText(s), t("örn: 5 g · 2 softjel · 1 ölçek"), t("Boş bırakırsan doz gösterilmez."), t("Kaydet"));
  if (v === null) return;
  const txt = String(v).trim();
  if (!txt) {   // v26: doz silme Geri al'lı
    if (!SUPP_DOSE_KEYS.some(k => s[k] != null)) return;
    snapshot(); SUPP_DOSE_KEYS.forEach(k => delete s[k]); renderAll(); offerUndo(t("{ad}: doz kaldırıldı", { ad: s.name })); return;
  }
  const m = txt.match(/^(\d+(?:[.,]\d+)?)\s*(.*)$/);
  const d = m ? r2(num(m[1], 0)) : 0;
  if (!(d > 0) || d > 100000) { sayAlert(t("Doz anlaşılamadı"), t("Önce sayı, sonra birim yaz (örn: 5 g veya 2 softjel).")); return; }
  const unit = m[2].trim().slice(0, 16);
  if (s.dose && d >= s.min && d <= s.max && normSearch(unit) === normSearch(s.unit)) s.dose = d;   // aynı birim: adım/sınır korunur
  else Object.assign(s, { dose: d, unit }, suppDoseDefaults(d, unit));
  renderAll();
}
function addPresetSupp(key) {
  const p = SUPP_PRESETS.find(x => x.key === key);
  if (!p) return;
  const { m, key: k, ...rest } = p;
  // v47: eklenen takviye kullanıcı verisi olur; o anki dilin adı/birimi/notu yazılır (docs/i18n-kayitli-metinler.md)
  const own = clone(rest);
  own.name = t(own.name); own.unit = tn(own.dose || 1, own.unit); if (own.note) own.note = t(own.note);
  state.supplementList.push({ id: "sup_" + k + "_" + Date.now(), preset: k, ...own });
  renderAll();
}
async function setSuppTime(i, v) {
  const s = state.supplementList[i];
  if (!s) return;
  if (v === "custom") {
    const l = await askText(t("Özel zaman etiketi"), s.time === "custom" ? s.timeLabel || "" : "", t("örn: Öğle yemeğiyle"));
    if (l === null) { renderAll(); return; }
    remSuppRetime(s, () => { s.time = "custom"; s.timeLabel = l.trim().slice(0, 24) || t("Özel"); });   // v97: hatırlatması da yeni vaktine geçer
  } else if (SUPP_TIMES.some(x => x[0] === v)) remSuppRetime(s, () => { s.time = v; delete s.timeLabel; });
  else remSuppRetime(s, () => { delete s.time; delete s.timeLabel; });
  renderAll();
}
async function addSupp() {
  const n = await askText(t("Takviye adı"), "", t("örn: D3 Vitamini"), "", t("Ekle"));
  if (!n || !n.trim()) return;
  state.supplementList.push({ id: "sup_" + Date.now(), name: n.trim().slice(0, 40) });
  renderAll();
}
function removeSupp(i) {
  snapshot();
  const s = state.supplementList.splice(i, 1)[0];
  if (s) delete state.supplements[s.id];
  renderAll();
  offerUndo(t("{ad} kaldırıldı", { ad: s ? s.name : t("Takviye") }));
}

// ---------------------------------------------------------------------------
// VÜCUT ÖLÇÜLERİ
// ---------------------------------------------------------------------------
// [anahtar, ad, azalması mı iyi]
const MEASURES = [["bel", "Bel", true], ["kalca", "Kalça", true], ["gogus", "Göğüs", false], ["kol", "Kol (pazı)", false], ["bacak", "Bacak (üst)", false], ["boyun", "Boyun", true]];
let measureSel = "bel";

function openMeasureModal(restore) {
  const last = state.measurements[state.measurements.length - 1] || {};
  const draft = restore ? measureDraft : null;   // v64: rehberden "Ölçülere dön" → yazılanlar korunur
  measureDraft = null;
  $("chartTitle").textContent = lenTxt(t("Ölçü ekle (cm)"));   // v53: imperial'de in
  $("chartBody").innerHTML = `
    <div class="measure-fields grid grid-cols-2 gap-2 text-xs">
      ${MEASURES.map(([k, n]) => `<div><label class="block text-[var(--w-muted)] mb-1">${t(n)}</label>
        <input id="ms_${k}" type="text" inputmode="decimal" placeholder="—" value="${draft ? esc(draft[k] || "") : last[k] ? esc(fmtLen(last[k])) : ""}" class="w-full p-2 rounded-lg text-base text-center" /></div>`).join("")}
    </div>
    <button type="button" data-measure-guide onclick="openMeasureGuide(true)" class="mt-2 min-h-[44px] w-full flex items-center justify-center gap-2 rounded-lg bg-[var(--w-elev)] text-[var(--w-acc)] text-[13px] font-semibold">${t("Nasıl ölçerim?")}</button>
    <p class="text-[12px] text-[var(--w-dim)] mt-2">${t("İpucu: Haftada veya iki haftada bir, sabah aç karnına ve mezurayı sıkmadan ölç. Bel: göbek deliği hizası. Kol ve bacak: hep aynı tarafı, en kalın yerinden. Ölçmediğin alanı boş bırakabilirsin.")}</p>
    <div class="measure-actions flex justify-end gap-2 mt-3">
      <button onclick="closeModal('chartModal')" class="bg-[var(--w-elev)] text-[var(--w-muted)] text-xs px-3 min-h-[44px] rounded-lg font-semibold">${t("Vazgeç")}</button>
      <button onclick="saveMeasurement()" class="w-btn text-xs px-4 min-h-[44px] rounded-lg font-semibold">${t("Kaydet")}</button>
    </div>`;
  openModal("chartModal");
}
// v64: ÖLÇÜ REHBERİ. Genel kurallar + her ölçü için görsel (img/olcu/<anahtar>.webp), 3 adım ve sık hata.
// Ölçü penceresinden açılınca (fromModal) yazılan değerler measureDraft'ta tutulur, "Ölçülere dön" geri getirir.
// Kararlar: Kol GEVŞEK ölçülür (kasılı değil); Bel GÖBEK DELİĞİ hizasında (sahibin eski kayıtlarıyla tutarlı).
let measureDraft = null;
const MEASURE_GUIDE = {
  bel: { steps: ["Dik dur, ayakların kalça genişliğinde açık olsun.", "Mezurayı göbek deliği hizasından, yere paralel sar.", "Normal nefes ver; nefesi verdikten sonra oku."], mistake: "Karnını içine çekmek ya da mezurayı kalça kemiklerine kaydırmak." },
  kalca: { steps: ["Ayaklarını birleştir, dik dur.", "Mezurayı kalçanın en çıkık yerinden sar; aynada yandan bakarak bul.", "Mezura önde ve arkada aynı yükseklikte, yere paralel kalsın."], mistake: "Mezuranın arkada aşağı kayması." },
  gogus: { steps: ["Kollarını yanlara sal, omuzlarını gevşet.", "Mezurayı koltuk altlarından ve kürek kemiklerinin üstünden geçir.", "Önde meme uçları hizasında, normal nefes verdikten sonra oku."], mistake: "Göğsü şişirerek ya da nefesi tutarak ölçmek." },
  kol: { steps: ["Kolunu yana sal, tamamen gevşek bırak.", "Omuz ile dirsek arasının ortasında, en kalın yerinden sar.", "Hep aynı kolu ölç."], mistake: "Kolu bükerek ya da pazıyı kasarak ölçmek." },
  bacak: { steps: ["Dik dur, ağırlığını iki bacağına eşit ver.", "Mezurayı kasık kıvrımının birkaç parmak altından, uyluğun en kalın yerinden sar.", "Hep aynı bacağı ölç."], mistake: "Bacağı kasmak ya da mezurayı eğik tutmak." },
  boyun: { steps: ["Başını dik tut, karşıya bak; omuzlarını indir.", "Mezurayı âdemelmasının hemen altından sar.", "Önde çok hafif aşağı eğimli olabilir; boynu sıkma."], mistake: "Çeneyi kaldırmak ya da mezurayı boyna bastırmak." },
};
const MEASURE_RULES = [
  "Sabah, tuvaletten sonra, bir şey yiyip içmeden ve antrenmandan önce ölç.",
  "Mezura tenine değsin ama sıkmasın; deriyi içeri bastırmasın.",
  "Mezura yere paralel dursun; aynada yandan kontrol et.",
  "Rahat dur, normal nefes ver; karnını içine çekme, kaslarını sıkma.",
  "Kol ve bacakta hep aynı tarafı ölç.",
  "Her ölçüyü iki kez al; fark varsa ortalamasını yaz.",
  "Haftada ya da iki haftada bir, aynı gün ve saatte ölç. Tek ölçüme değil, haftalar içindeki gidişe bak.",
];
function openMeasureGuide(fromModal) {
  if (fromModal) { measureDraft = {}; MEASURES.forEach(([k]) => { const el = $("ms_" + k); if (el) measureDraft[k] = el.value; }); }
  $("chartTitle").textContent = t("Nasıl ölçerim?");
  const chips = MEASURES.map(([k, n]) => `<button type="button" data-mg-chip="${k}" onclick="document.getElementById('mg_${k}').scrollIntoView({behavior: 'smooth', block: 'start'})" class="min-h-[44px] px-3.5 rounded-full bg-[var(--w-elev)] text-[var(--w-text)] text-[13px] font-semibold">${t(n)}</button>`).join("");
  const cards = MEASURES.map(([k, n]) => {
    const g = MEASURE_GUIDE[k];
    return `<section id="mg_${k}" data-mg="${k}" class="scroll-mt-2 rounded-2xl bg-[var(--w-elev)] p-3.5 space-y-2.5">
      <h4 class="font-bold text-[15px] text-[var(--w-text)]">${t(n)}</h4>
      <div data-olcu-img class="h-[230px] flex items-center justify-center"><img src="img/olcu/${k}.webp" alt="${esc(t("{ad}: mezuranın yeri", { ad: t(n) }))}" width="720" height="720" loading="lazy" decoding="async" draggable="false" class="h-full w-auto max-w-full object-contain" onerror="this.closest('[data-olcu-img]').remove()"></div>
      <ol class="list-decimal pl-5 space-y-1 text-[13px] text-[var(--w-text1)]">${g.steps.map(x => `<li>${t(x)}</li>`).join("")}</ol>
      <p class="text-[13px] text-[var(--w-muted)]"><span class="font-semibold text-[var(--w-warn-text)]">${t("Sık hata:")}</span> ${t(g.mistake)}</p>
    </section>`;
  }).join("");
  $("chartBody").innerHTML = `
    <div data-measure-guide-body class="space-y-3">
      <div class="rounded-2xl bg-[var(--w-elev)] p-3.5">
        <h4 class="font-bold text-[15px] text-[var(--w-text)] mb-1.5">${t("Genel kurallar")}</h4>
        <ul class="list-disc pl-5 space-y-1 text-[13px] text-[var(--w-text1)]">${MEASURE_RULES.map(x => `<li>${t(x)}</li>`).join("")}</ul>
      </div>
      <div class="flex flex-wrap gap-2">${chips}</div>
      ${cards}
      <div class="flex justify-end gap-2 pt-1">
        ${fromModal
          ? `<button data-mg-back onclick="openMeasureModal(true)" class="w-btn text-[13px] px-4 min-h-[44px] rounded-lg font-semibold">${t("Ölçülere dön")}</button>`
          : `<button data-mg-close onclick="closeModal('chartModal')" class="w-btn text-[13px] px-4 min-h-[44px] rounded-lg font-semibold">${t("Kapat")}</button>`}
      </div>
    </div>`;
  openModal("chartModal");
  const box = $("chartBody").parentElement; if (box) box.scrollTop = 0;
}
function saveMeasurement() {
  const now = Date.now();
  const entry = { ts: now };
  const prevM = state.measurements[state.measurements.length - 1] || {};
  let any = false;
  MEASURES.forEach(([k]) => {
    const raw = $("ms_" + k).value.trim();
    if (!raw) return;
    if (isImperial()) {   // v53: in girilir, kayıt cm (önceki ölçü aynen yeniden yazılırsa cm aynen)
      const cm = num(keepCm(raw, prevM[k]), 0);
      if (cm >= 10 && cm <= 250) { entry[k] = cm; any = true; }
      return;
    }
    const v = num(raw, 0);
    if (v >= 10 && v <= 250) { entry[k] = round1(v); any = true; }
  });
  if (!any) { sayAlert(t("Ölçü girilmedi"), isImperial() ? t("En az bir ölçüyü {a}–{b} arasında gir.", { a: fmtLen(10), b: fmtLen(250) + " " + lenUnit() }) : t("En az bir ölçüyü 10–250 cm arasında gir.")); return; }
  const last = state.measurements[state.measurements.length - 1];
  if (last && todayStr(new Date(last.ts)) === todayStr()) state.measurements[state.measurements.length - 1] = entry;
  else state.measurements.push(entry);
  closeModal("chartModal");
  toast(t("Ölçüler kaydedildi"));
  renderAll();
}
function deleteMeasurement(i) {
  snapshot();
  state.measurements.splice(i, 1);
  renderAll();
  offerUndo(t("Ölçü kaydı silindi"));
}


// ============================================================================
// v9 — SU & BESLENME GEÇMİŞİ GRAFİKLERİ
// ============================================================================
let histRange = 14;

// O günün yeneni biliniyor mu: öğün tiki var ya da gün yalnız sonradan eklenenlerden oluşuyor (v98: uygulamanın açılmadığı gün; planı yok)
function dayEaten(d) { return num(d.eatenKcal) > 0 && (num(d.mealsDone) > 0 || (d.mealsTotal == null && num(d.kcal) === num(d.eatenKcal))); }
// Arşivlenmiş bir günün alınan kalori/proteini: öğün tiki varsa "yenen", yoksa "plan"
function dayIntake(d) {
  if (dayEaten(d)) return { kcal: num(d.eatenKcal), p: num(d.eatenP), eaten: true };
  return { kcal: num(d.kcal), p: num(d.p), eaten: false };
}

// v98: Siri / Denetim Merkezi'nden su eklenen ama uygulamanın açılmadığı günün kaydında yalnız su vardır
function dayHasFood(d) { return d.kcal != null || d.eatenKcal != null; }

function historySeries(n) {
  const out = [];
  const today = logicalNow();
  const tKey = todayStr(today);
  const tg = getTargets();
  for (let i = n - 1; i >= 0; i--) {
    const dt = new Date(today.getFullYear(), today.getMonth(), today.getDate() - i, 12);
    const key = todayStr(dt);
    const label = fmtDay(dt, { day: "numeric", month: "short" });
    if (key === tKey) {
      const e = eatenTotals();
      out.push({ key, label, live: true, water: state.waterLiters || 0, kcal: Math.round(e.cal), p: Math.round(e.p), eaten: true, calT: tg.calTarget, proT: tg.proTarget });
      continue;
    }
    const d = state.dailyLogs[key];
    if (!d) { out.push({ key, label, empty: true }); continue; }
    const it = dayIntake(d);
    out.push({ key, label, water: num(d.water), kcal: it.kcal, p: it.p, eaten: it.eaten, calT: num(d.calTarget) || tg.calTarget, proT: num(d.proTarget) || tg.proTarget, raw: d, noFood: !dayHasFood(d) });
  }
  return out;
}


function setHistRange(n) { histRange = n; renderProgress(); }


