// ============================================================================
// v101 — YAPAY ZEKÂNA SOR (dört sekmede). Sunucu, hesap ve ağ isteği YOK: soru ve kullanıcının açık bıraktığı veriler düz metin
// olarak kopyalanır ya da paylaş menüsüyle kullanıcının kendi yapay zekâ uygulamasına gider. Gidenin kopyası tutulmaz.
// Cevap yapıştırılır, okunur, önizlenir ve onayla eklenir: 65-yz-cevap.js. Pencere #yzModal: src/markup.html.
// Yeni soru = yzQuestions() satırı; yeni veri = yzData() satırı. out: cevap uygulamaya nasıl döner (prog | meal | rut | yok).
// ============================================================================
Object.assign(ICON, { camera: "M4 8h3l1.6-2.5h6.8L17 8h3v11H4zM12 16.3a3.2 3.2 0 1 0 0-6.4 3.2 3.2 0 0 0 0 6.4z", clip: "M8 5H5.5v15.5h13V5H16M9 3.5h6v3.5H9z", frame: "M4 8V4h4M16 4h4v4M20 16v4h-4M8 20H4v-4M12 9.2a1.7 1.7 0 1 0 0-3.4 1.7 1.7 0 0 0 0 3.4zM12 10v4M8.8 11.2h6.4M12 14l-2.2 4M12 14l2.2 4", warn: "M12 4L2.8 19.5h18.4zM12 10v4.5M12 17h.01" });
const YZ_DAY = 86400000;
let yz = null;   // { tab, q, on: Set, see, prev }; pencere kapanınca eskisi kalır ama kullanılmaz
// Son sorulan soru: gelen programın "yeni program" mı "düzeltme" mi olduğunu ayırır. Kullanıcı sohbetteyken iPhone uygulamayı kapatabilir: kayıtta durur, 1 gün geçerlidir.
function yzLast() { const q = state.settings.yzQ; return q && Math.abs(Date.now() - q.ts) < 864e5 ? q.id : ""; }

function yzRowHtml(tab, sub) {
  return `<button type="button" data-yz-open="${tab}" onclick="yzOpen('${tab}')" class="yz-ask"><span class="yz-ic">${svgI("talk", 21)}</span><span class="flex-1 min-w-0"><strong>${t("Yapay zekâna sor")}</strong><small>${sub}</small></span>${svgI("chevR", 20)}</button>`;
}
function yzQuestions(tab) {
  const q = (id, i, ad, alt, on, off, ask, out) => ({ id, i, ad, alt, on, off, ask, out });
  if (tab === "gym") return [
    q("eval", "list", t("Programımı değerlendir"), t("Dengeli mi, neyi değiştirmeli?"), ["prog"], ["logs", "nut", "weight"], t("Antrenman programımı değerlendir. Dengeli mi, hangi kaslar az ya da fazla çalışıyor, neyi değiştirmeliyim?"), "prog"),
    q("week", "chart", t("Bu haftamı yorumla"), t("Ne iyi gitti, neye dikkat etmeli?"), ["logs"], ["prog", "nut", "weight"], t("Son antrenmanlarıma bak ve bu haftamı yorumla. Ne iyi gitti, neye dikkat etmeliyim?")),
    q("new", "dumbbell", t("Yeni program hazırla"), t("Hedefine ve gün sayına göre."), ["goal", "prog"], ["logs", "weight"], t("Bana yeni bir antrenman programı hazırla. Haftada kaç gün çalışacağımı, süremi ve elimdeki ekipmanı bilmiyorsan önce sor."), "prog"),
    q("photo", "camera", t("Fotoğraftaki programı aktar"), t("Fotoğrafı sohbete sen eklersin."), [], ["prog"], t("Eklediğim fotoğraftaki antrenman programını oku ve olduğu gibi yaz. Okuyamadığın yeri uydurma, bana sor."), "prog"),
    q("form", "frame", t("Hareket tekniğime bak"), t("Fotoğrafını çek, neyi düzelteceğini sor."), [], [], t("{ad} hareketindeki tekniğime bakar mısın? Eklediğim fotoğraflar hareketin başlangıcı ve bitişi. Neyi doğru yapıyorum, neyi düzeltmeliyim? Fotoğraf hareketin tamamını göstermez; emin olmadığın yeri açıkça söyle. Teşhis koyma; ağrım veya sakatlığım varsa doktora gitmemi söyle.", { ad: yz && yz.ex ? exNameL(yz.ex) : "" })),
    q("pain", "user", t("Bugün bir yerim ağrıyor"), t("Antrenmanı hafifletir, teşhis koymaz."), ["today"], ["prog", "logs"], t("Bugün bir yerim ağrıyor. Önce neresi olduğunu ve nasıl bir ağrı olduğunu sor. Teşhis koyma; ağrı şiddetliyse, yeni bir sakatlıksa ya da geçmiyorsa doktora gitmemi söyle. Uygunsa bugünkü antrenmanımı o bölgeyi yormayacak şekilde hafiflet ve günün adının sonuna (hafif) ekle."), "prog")
  ];
  if (tab === "nutrition") return [
    q("day", "list", t("Bugünkü öğünlerimi değerlendir"), t("Dengeli mi, ne eksik?"), ["meals", "goal"], ["left", "menus", "weight"], t("Bugünkü öğünlerimi değerlendir. Dengeli mi, ne eksik, yarın neyi değiştirmeliyim?")),
    q("left", "chart", t("Kalan hedefime göre öner"), t("Kalan kalori ve proteine uygun öğün."), ["left"], ["meals", "menus", "weight"], t("Bugün kalan kalori ve makro hedefime uygun, evde yapması kolay tek bir öğün öner."), "meal"),
    q("fridge", "pot", t("Elimdeki malzemelerle öğün"), t("Malzemeleri sohbete sen yazarsın."), ["left"], ["menus"], t("Elimdeki malzemelerle tek bir öğün hazırla. Malzemeleri önce bana sor, listede olmayanı kullanma."), "meal"),
    q("menu", "cal", t("Menü hazırla"), t("Bütün günün öğünleri, hedefine göre."), ["goal"], ["menus", "weight"], t("Bana hedefime uygun, evde yapması kolay bir günlük menü hazırla: 3–5 öğün. Sevmediğim ya da yiyemediğim besinleri ve antrenman günü mü dinlenme günü mü olduğunu bilmiyorsan önce sor. Günün toplamı kalori hedefime yakın olsun, protein hedefimi tutturmaya çalış."), "menu"),
    q("plate", "camera", t("Tabağımın fotoğrafından"), t("Fotoğrafı sohbete sen eklersin."), [], ["left"], t("Eklediğim fotoğraftaki tabakta neler olduğunu ve yaklaşık gramlarını yaz. Emin olmadığın besini bana sor."), "meal")
  ];
  if (tab === "mobility") return [
    q("desk", "clock", t("Masa başı için rutin"), t("Boyun, sırt ve kalça için kısa mola."), [], ["routines", "mob", "prog"], t("Masa başında çalışan biri için 5–8 dakikalık kısa bir esneme molası hazırla: boyun, sırt, göğüs ve kalça."), "rut"),
    q("hip", "user", t("Sıkı kalçam için rutin"), t("Kalça ve ön bacak odaklı."), [], ["routines", "mob", "prog"], t("Kalçam sıkı. Kalça ve ön bacak odaklı, yaklaşık 10 dakikalık bir esneme rutini hazırla."), "rut"),
    q("warm", "dumbbell", t("Antrenman öncesi ısınma"), t("Bugünkü antrenmanına göre."), ["today"], ["routines"], t("Bugünkü antrenmanımdan önce yapacağım, 5–8 dakikalık hareketli bir ısınma rutini hazırla."), "rut"),
    q("reval", "list", t("Rutinimi değerlendir"), t("Eksik bölge var mı?"), ["routines", "mob"], ["prog"], t("Esneme rutinlerimi değerlendir. Eksik kalan bölge var mı, neyi eklemeliyim?"), "rut")
  ];
  return [
    q("q3", "chart", t("Son 3 ayımı yorumla"), t("Ne ilerledi, ne durdu?"), ["sum", "best", "weight"], ["nut", "goal", "mob"], t("Son 3 ayımı yorumla. Ne ilerledi, ne durdu, önümüzdeki ay neye odaklanmalıyım?")),
    q("stuck", "dumbbell", t("Takıldığım hareket"), t("Kilosu veya tekrarı artmayan hareket."), ["ex"], ["prog", "nut", "weight"], t("{ad} hareketinde takıldım, kilo ya da tekrar artmıyor. Kayıtlarıma bak; olası nedenleri ve önümüzdeki 3–4 haftada ne denemem gerektiğini söyle.", { ad: yz && yz.ex ? exNameL(yz.ex) : "" })),
    q("wt", "scale", t("Kilo gidişim"), t("Hedefine uygun ilerliyor mu?"), ["weight", "goal"], ["nut", "sum"], t("Kilo gidişimi yorumla. Hedefime uygun ilerliyor muyum? Tek güne değil haftalık ortalamaya bak.")),
    q("cmp", "cal", t("Bu ayı geçen ayla karşılaştır"), t("Antrenman, beslenme, mobilite."), ["months"], ["weight", "goal"], t("Bu ayımı geçen ayla karşılaştır. Bu ay henüz bitmemiş olabilir, bunu hesaba kat. Ne iyileşti, ne geriledi?"))
  ];
}

// ---- Gidecek veri. Her satır: { ad, alt (pencerede görünen kısa özet), text } ; text boşsa kayıt yok demektir ve satır kapalı durur.
function yzExLine(ex) {
  const o = progPack([{ name: "x", exercises: [ex], swaps: [] }]).days[0].ex[0];
  return exNameL(o.n) + " | " + (o.k === "cardio" ? t("{n} dk|yz", { n: fmtNum(o.min) }) + (o.km ? " | " + fmtKg(o.km) + " km" : "") : tn(o.s, "{n} set") + (o.k === "time" ? " | " + t("{n} sn", { n: String(o.sec) }) : o.t ? " | " + t("{n} tekrar|yz", { n: o.t }) : ""));
}
function yzDayText(d) {
  const cp = clone({ exercises: d.exercises, swaps: d.swaps || [] }); swapSettle(cp, []);
  return "# " + d.name + "\n" + cp.exercises.map(yzExLine).join("\n");
}
function yzItemsText(m) {
  const db = getFoodDB();
  return "# " + m.title + "\n" + m.items.map(i => i.est ? i.est.name + " | " + t("tahmini {n} kcal", { n: fmtInt(i.est.cal) }) : db[i.foodId] ? foodNameL(db[i.foodId]) + " | " + fmtNum(effAmount(i)) + " " + unitL(effAmount(i), db[i.foodId].unit) : "").filter(Boolean).join("\n");
}
function yzMac(x) { return t("{k} kcal, {p} g protein, {c} g karbonhidrat, {f} g yağ", { k: fmtInt(x.cal), p: fmtInt(x.p), c: fmtInt(x.c), f: fmtInt(x.f) }); }
function yzSetText(ex) {
  if (ex.kind === "cardio") return (ex.sets || []).map(s => t("{n} dk|yz", { n: fmtNum(num(s.min)) }) + (num(s.km) > 0 ? " " + fmtKg(num(s.km)) + " km" : "")).join(", ");
  if (ex.kind === "time") return (ex.sets || []).map(s => t("{n} sn", { n: String(num(s.sec)) })).join(", ");
  return (ex.sets || []).map(s => (num(s.kg) > 0 ? fmtW(num(s.kg)) + " × " : "× ") + num(s.reps)).join(", ");
}
function yzSessions(from) {   // logId → antrenmanın hareketleri (yeniden eskiye)
  const by = new Map();
  Object.values(state.exerciseHistory || {}).forEach(h => (Array.isArray(h) ? h : []).forEach(x => {
    if (!isObj(x) || !(num(x.ts) >= from)) return;
    const k = x.logId || todayStr(new Date(num(x.ts)));
    if (!by.has(k)) by.set(k, { ts: num(x.ts), ex: [] });
    by.get(k).ex.push(x);
  }));
  return [...by.values()].sort((a, b) => b.ts - a.ts);
}
function yzMonthText(p) {
  const r = recapData(p);
  return r.label + ": " + [tn(r.n, "{n} antrenman|yz"), tn(r.sets, "{n} set"), t("tonaj {w}", { w: fmtW(Math.round(r.vol)) }), t("esneme {n} gün", { n: r.mob }), r.nut ? t("ortalama {k} kcal, {p} g protein ({n} gün kayıt)", { k: fmtInt(r.nut.kcal), p: r.nut.p, n: r.nut.days }) : "", r.w && yz.on.has("weight") ? t("kilo {a} → {b}", { a: fmtW(r.w.from, { body: true }), b: fmtW(r.w.to, { body: true }) }) : ""].filter(Boolean).join(", ");
}
const YZ_DATA = {
  ex() { const h = historyFor(yz.ex || "").filter(x => isObj(x) && Array.isArray(x.sets) && x.sets.length).slice(-12);
    return { i: "dumbbell", ad: yz.ex ? esc(exNameL(yz.ex)) : "", alt: tn(h.length, "Son {n} antrenman: kilo, set ve tekrar"), text: h.map(x => fmtDate(x.ts) + ": " + yzSetText(x)).join("\n") }; },
  prog() { const d = state.workoutDays.filter(x => x.exercises.length), n = d.reduce((a, x) => a + x.exercises.length, 0);
    return { i: "dumbbell", ad: t("Programım"), alt: tn(d.length, "{n} gün") + ", " + tn(n, "{n} hareket"), text: d.map(yzDayText).join("\n\n") }; },
  today() { const d = activeDay(), ok = d && d.exercises.length; return { i: "dumbbell", ad: t("Sıradaki antrenmanım"), alt: ok ? esc(d.name) : "", text: ok ? yzDayText(d) : "" }; },
  logs() { const s = yzSessions(Date.now() - 28 * YZ_DAY).slice(0, 24);
    return { i: "cal", ad: t("Son 4 haftanın antrenmanları"), alt: t("Hareket, set, kilo ve tekrar"), text: s.map(x => "# " + fmtDate(x.ts) + "\n" + x.ex.map(e => exNameL(e.name) + ": " + yzSetText(e)).join("\n")).join("\n") }; },
  nut() { const l = []; for (let i = 28; i >= 1; i--) { const d = state.dailyLogs[dateKeyOffset(-i)]; if (isObj(d) && num(d.eatenKcal) > 0) l.push(d); }
    const a = k => l.reduce((s, d) => s + num(d[k]), 0) / l.length;
    return { i: "pot", ad: t("Beslenme ortalaması"), alt: t("Günlük kalori ve protein"), text: l.length ? t("Son 4 hafta, {n} gün kayıt. Günlük ortalama {k} kcal, {p} g protein. Hedef {h} kcal, {hp} g protein.", { n: l.length, k: fmtInt(a("eatenKcal")), p: fmtInt(a("eatenP")), h: fmtInt(getTargets().calTarget), hp: fmtInt(getTargets().proTarget) }) : "" }; },
  weight() { const l = state.weightLogs.filter(x => num(x.ts) > Date.now() - 92 * YZ_DAY && num(x.weight) > 0).sort((a, b) => a.ts - b.ts);
    return { i: "scale", ad: t("Kilo geçmişi"), alt: t("Son 3 aydaki tartılar"), text: l.map(x => fmtDate(x.ts) + ": " + fmtW(num(x.weight), { body: true })).join("\n") }; },
  goal() { const T = getTargets(), g = { lose: t("Kilo vermek"), keep: t("Kiloyu korumak"), gain: t("Kilo almak") }[T.goal], tw = num(state.settings.targetWeight, 0);
    return { i: "flame", ad: t("Hedefim"), alt: t("Güncel ve hedef kilon, günlük kalori"), text: [g, t("güncel kilo {w}", { w: fmtW(state.weight, { body: true }) }), tw >= 30 ? t("hedef kilo {w}", { w: fmtW(tw, { body: true }) }) : "", ...(a => a[0] === a[1] ? [t("günlük hedef {m}", { m: a[0] })] : [t("antrenman günü hedefi {m}", { m: a[0] }), t("dinlenme günü hedefi {m}", { m: a[1] })])(["train", "rest"].map(k => { const x = yzTargets(k); return yzMac({ cal: x.calTarget, p: x.proTarget, c: x.carbTarget, f: x.fatTarget }); }))].filter(Boolean).join(", ") }; },
  left() { const T = getTargets(), e = nutritionTotals(dayMeals().filter(m => m.done)), k = (a, b) => Math.max(0, Math.round(a - b)), x = { cal: k(T.calTarget, e.cal), p: k(T.proTarget, e.p), c: k(T.carbTarget, e.c), f: k(T.fatTarget, e.f) };
    return { i: "chart", ad: t("Bugün kalan hedefim"), alt: t("{k} kcal, {p} g protein", { k: fmtInt(x.cal), p: fmtInt(x.p) }), text: yzMac(x) }; },
  meals() { const m = dayMeals().filter(x => x.items.length);
    return { i: "list", ad: t("Bugünkü öğünlerim"), alt: t("Besin adları ve gramlar"), text: m.map(x => yzItemsText(x) + (x.done ? "\n(" + t("yendi") + ")" : "")).join("\n") }; },
  menus() { const f = (l, ad) => l.some(x => x.items.length) ? ad + "\n" + l.filter(x => x.items.length).map(yzItemsText).join("\n") : "";
    return { i: "cal", ad: t("Menülerim"), alt: t("Antrenman ve dinlenme günü"), text: [f(state.meals, t("Antrenman günü").toLocaleUpperCase(locale())), f(state.restMeals, t("Dinlenme günü").toLocaleUpperCase(locale()))].filter(Boolean).join("\n\n") }; },
  sum() { const w = [], at = i => { const d = new Date(weekStart()); d.setDate(d.getDate() - 7 * i); return d.getTime(); }; for (let i = 12; i >= 0; i--) { const a = at(i), b = at(i - 1), l = state.workoutLogs.filter(x => num(x.ts) >= a && num(x.ts) < b); if (l.length || w.length) w.push(fmtDate(a) + ": " + tn(l.length, "{n} antrenman|yz") + ", " + tn(l.reduce((s, x) => s + num(x.sets), 0), "{n} set") + ", " + fmtW(Math.round(l.reduce((s, x) => s + num(x.volume), 0)))); }
    return { i: "dumbbell", ad: t("Antrenman özeti"), alt: t("Haftalık sayı ve tonaj"), text: w.length ? t("Hafta başı: antrenman, set, tonaj") + "\n" + w.join("\n") : "" }; },
  best() { const from = Date.now() - 92 * YZ_DAY, r = Object.values(state.exerciseHistory || {}).map(h => (Array.isArray(h) ? h : []).filter(x => isObj(x) && x.kind === "weight" && num(x.ts) >= from && Array.isArray(x.sets) && x.sets.length)).filter(h => h.length > 1).sort((a, b) => b.length - a.length).slice(0, 12);
    const top = x => x.sets.reduce((m, s) => e1rm(num(s.kg), num(s.reps)) > e1rm(num(m.kg), num(m.reps)) ? s : m, x.sets[0]), f = s => yzSetText({ kind: "weight", sets: [s] });
    return { i: "chart", ad: t("Güç gidişim"), alt: t("En çok yaptığın hareketlerin ilk ve son seti"), text: r.map(h => exNameL(h[0].name) + ": " + f(top(h[0])) + " → " + f(top(h[h.length - 1])) + " (" + tn(h.length, "{n} antrenman|yz") + ")").join("\n") }; },
  months() { const has = p => { const r = recapData(p); return r.n || r.mob || r.nut; };
    return { i: "cal", ad: t("Bu ay ve geçen ay"), alt: t("Antrenman, beslenme, mobilite."), text: has("month") || has("lastMonth") ? yzMonthText("month") + "\n" + yzMonthText("lastMonth") : "" }; },
  routines() { const r = mobRoutines().filter(x => x.items.length);
    return { i: "list", ad: t("Rutinlerim"), alt: tn(r.length, "{n} rutin|yz") + ", " + tn(r.reduce((a, x) => a + x.items.length, 0), "{n} hareket"), text: r.map(x => "# " + x.name + "\n" + x.items.map(i => mobNameL(i.name) + " | " + tn(i.sets, "{n} set") + " | " + (i.mode === "time" ? t("{n} sn", { n: String(i.sec) }) : tn(i.reps, "{n} tekrar")) + (i.sides === 2 ? " | " + t("iki taraf") : "")).join("\n")).join("\n\n") }; },
  mob() { const l = mobRegionLast(), a = MOB_REGIONS.filter(([k]) => l[k] != null).map(([k]) => mobRegionL(k) + ": " + mobAgoText(l[k]));
    return { i: "cal", ad: t("Son çalışmalarım"), alt: t("Bölgeler ve günler"), text: a.join("\n") }; }
};

// ---- Gidecek metin
// Örnek satırlardaki "|" ayraçtır; t() onu çeviri bağlamı sayıp keserdi
function yzRaw(k) { const e = enEntry(k); return typeof e === "string" ? e : k; }
const YZ_FMT = {
  prog: () => t("Programda değişiklik öneriyorsan cevabının sonuna, tek dokunuşla kopyalayabileceğim ayrı bir kod kutusu ekle. İçinde yalnız şu biçim olsun:") + "\nAYK+ PROGRAM\n# " + t("1. Gün: Üst Vücut") + "\nBarbell Bench Press | " + yzRaw("3 set | 6–10 tekrar") + "\nPlank | " + yzRaw("3 set | 45 sn") + "\nTreadmill | " + t("20 dk") + "\n" + t("Kurallar: Var olan programı düzeltiyorsan yalnız değişen günleri yaz, ama o günün bütün hareketlerini sırayla yaz ve günün adını değiştirme. Verdiğim hareket adlarını aynen kullan; yeni hareketlerin yaygın İngilizce adını yaz. Kilo yazma."),
  meal: () => t("Öğünü önerirken cevabının sonuna, tek dokunuşla kopyalayabileceğim ayrı bir kod kutusu ekle. İçinde yalnız şu biçim olsun:") + "\n" + t("AYK+ ÖĞÜN: Akşam yemeği") + "\n" + yzRaw("Tavuk göğsü | 200 g") + "\n" + yzRaw("Pirinç | 80 g") + "\n" + t("Kurallar: Her satıra tek ve sade bir besin yaz (tarif adı yazma). Miktar gram olsun; et, pirinç, makarna ve bakliyatta çiğ gramı yaz. Kalori yazma, uygulama kendisi hesaplar."),
  menu: () => t("Menünün sonuna, tek dokunuşla kopyalayabileceğim ayrı bir kod kutusu ekle. İçinde yalnız şu biçim olsun:") + "\n" + t("AYK+ MENÜ") + "\n# " + t("Kahvaltı|yz") + "\n" + yzRaw("Yulaf ezmesi | 80 g") + "\n" + yzRaw("Muz | 120 g") + "\n# " + t("Öğle|yz") + "\n" + yzRaw("Tavuk göğsü | 200 g") + "\n" + yzRaw("Pirinç | 80 g") + "\n" + t("Kurallar: Her satıra tek ve sade bir besin yaz (tarif adı yazma). Miktar gram olsun; et, pirinç, makarna ve bakliyatta çiğ gramı yaz. Kalori yazma, uygulama kendisi hesaplar."),
  rut: () => t("Rutin öneriyorsan cevabının sonuna, tek dokunuşla kopyalayabileceğim ayrı bir kod kutusu ekle. İçinde yalnız şu biçim olsun:") + "\n" + t("AYK+ RUTİN: Masa başı molası") + "\nCat-Cow | " + yzRaw("1 set | 10 tekrar") + "\nDoorway Pec Stretch | " + yzRaw("2 set | 30 sn | iki taraf") + "\n" + t("Kurallar: Hareketleri yalnız şu listeden seç ve adlarını aynen yaz:") + " " + mobLibAll().map(x => mobNameL(x.m.name)).join("; ")
};
function yzPlain(s) { const d = document.createElement("div"); d.innerHTML = s; return d.textContent; }   // başlıktaki ad esc()'lidir; giden metin düz yazı
function yzKeys(q) { return [...q.on, ...q.off]; }
function yzQ() { return yzQuestions(yz.tab).find(x => x.id === yz.q); }
function yzText() {
  const q = yzQ(), parts = yzKeys(q).filter(k => yz.on.has(k)).map(k => YZ_DATA[k]()).filter(x => x.text);
  return [q.ask, t("Kısa ve sade bir dille, Türkçe cevap ver. Verdiğim bilgide olmayan bir şeyi uydurma."),
    ...parts.map(x => yzPlain(x.ad).toLocaleUpperCase(locale()) + "\n" + x.text), q.out ? YZ_FMT[q.out]() : ""].filter(Boolean).join("\n\n");
}

// ---- Pencere
function yzHead(ad, alt, back) {
  return `<div class="pb-3 flex items-start gap-1 ${back ? "" : "px-1"}">${back ? `<button type="button" onclick="${back}" aria-label="${t("Geri")}" class="w-11 h-11 -ml-2 -mt-1 shrink-0 grid place-items-center t-muted">${svgI("chevL", 22)}</button>` : ""}<div class="min-w-0 flex-1"><h3 id="yzTitle" class="text-xl font-bold">${ad}</h3><div class="text-[13px] t-muted">${alt}</div></div><button type="button" onclick="closeModal('yzModal')" aria-label="${t("Kapat")}" class="w-11 h-11 -mt-1 ml-auto shrink-0 rounded-full bg-[var(--t-elev)] grid place-items-center t-muted">${svgI("x", 20, 2.2)}</button></div>`;
}
function yzNote(s) { return `<p class="text-[13px] t-muted px-1 pb-3 leading-snug">${s}</p>`; }
function yzBtns(l, lf, r, rf, ri) {
  return `<div class="grid ${l ? "grid-cols-[1fr_1.6fr]" : ""} gap-2">${l ? `<button type="button" onclick="${lf}" class="t-btn-ghost min-h-[52px] rounded-2xl text-[15px] px-2">${l}</button>` : ""}<button type="button" id="yzGo" onclick="${rf}" class="pg-btn min-h-[52px] rounded-2xl text-[15px] flex items-center justify-center gap-2 px-2">${ri ? svgI(ri, 18, 2.4) : ""}<span>${r}</span></button></div>`;
}
let yzTop0 = 0;
function yzSheet(body, foot, keep) {
  const b = $("yzBody"), y = b.scrollTop, m = $("yzModal"), a = m.contains(document.activeElement) ? document.activeElement : null, q = a && ["data-yz-o", "data-yz-mode", "data-yz-dest", "id"].map(k => a.getAttribute(k) && `[${k}="${CSS.escape(a.getAttribute(k))}"]`).find(Boolean);
  yzTop0 = m.classList.contains("hidden") ? 0 : $("yzCard").getBoundingClientRect().top;
  b.innerHTML = body; $("yzFoot").innerHTML = foot; b.scrollTop = keep ? y : 0;
  $("yzCard").classList.toggle("yz-tall", !!$("yzFind"));   // arama süzülürken pencere boyu değişmesin
  if (m.classList.contains("hidden")) { openModal("yzModal"); return; }
  if (!a) return;   // VoiceOver yerini kaybetmesin: aynı seçenek, yeni ekranda başlık
  const e = keep && q && m.querySelector(q) || $("yzTitle"); if (e) { if (e.id === "yzTitle") e.tabIndex = -1; e.focus({ preventScroll: true }); }
}
function yzOpen(tab) {
  const back = !$("yzModal").classList.contains("hidden");
  yz = { tab, q: "", on: new Set(), see: false, prev: null };
  const qs = yzQuestions(tab), can = qs.some(q => q.out);
  yzSheet(yzHead(t("Yapay zekâna sor"), t("Telefonundaki yapay zekâ uygulaması cevaplar.")) + `<div class="space-y-2">${qs.map(q => `<button type="button" data-yz-q="${q.id}" onclick="yzAsk('${q.id}')" class="pg-row yz-row"><span class="yz-ic">${svgI(q.i, 20)}</span><span class="flex-1 min-w-0"><b>${q.ad}</b><small>${q.alt}</small></span><span class="t-dim shrink-0">${svgI("chevR", 20)}</span></button>`).join("")}</div>`,
    can ? `<button type="button" id="yzPasteOpen" onclick="yzPasteSheet()" class="t-btn-ghost w-full min-h-[52px] rounded-2xl text-[15px] flex items-center justify-center gap-2">${svgI("clip", 18)}${t("Cevabı yapıştır")}</button>` : `<p class="text-[13px] t-muted px-1 pb-1 leading-snug">${t("Cevap sohbette kalır, AYK+'ta bir şey değişmez.")}</p>`);
  yzIn(back ? -1 : 0);
}
function yzAsk(id) {
  if (!yz) return;
  yz.q = id; yz.see = false; yz.ex = "";
  if (id === "stuck" || id === "form") { yz.find = ""; yzExSheet(); yzIn(1); return; }
  const q = yzQ(); yz.on = new Set(q.on.filter(k => YZ_DATA[k]().text));
  yzDataSheet();
  yzIn(1);
}
// ---- "Hangi hareket?" (Takıldığım hareket · Hareket tekniğime bak)
// Takılmış olabilir: en iyi seti (tahmini tek tekrar; kilosuzsa tekrar) son 4 kayıtta hiç artmamış ve son 45 günde yapılmış hareket
function yzStuck(h) {
  const l = h.filter(x => isObj(x) && x.kind === "weight" && Array.isArray(x.sets) && x.sets.length); if (l.length < 4 || num(l[l.length - 1].ts) < Date.now() - 45 * YZ_DAY) return null;
  const f = s => num(s.kg) > 0 ? 1000 + e1rm(s.kg, s.reps) : num(s.reps), top = l.map(x => x.sets.reduce((m, s) => f(s) > f(m) ? s : m, x.sets[0])), v = top.map(f), best = Math.max(...v), i = v.findIndex(x => x >= best - 0.01);
  return best > 0 && v.length - i >= 4 ? { k: v.length - i, s: yzTop(top[i]) } : null;
}
function yzTop(s) { return num(s.kg) > 0 ? fmtW(num(s.kg)) + " × " + num(s.reps) : tn(num(s.reps), "{n} tekrar"); }
function yzExRow(n, alt, warn) { return `<button type="button" data-yz-ex onclick="yzExGo(${esc(JSON.stringify(n))})" class="pg-row yz-row yz-ex">${exThumbHtml(n) || `<span class="yz-ic">${svgI("dumbbell", 20)}</span>`}<span class="flex-1 min-w-0"><b>${esc(exNameL(n))}</b><small class="${warn ? "yz-warn-t font-semibold" : ""}">${alt}</small></span><span class="t-dim shrink-0">${svgI("chevR", 20)}</span></button>`; }
function yzExList2() {
  const k = normSearch(yz.find), hit = n => k.split(" ").every(w => normSearch(n + " " + exNameL(n)).includes(w)), lab = s => `<div class="yz-lab">${s}</div>`, none = `<p class="text-[14px] t-muted px-1 py-4">${t("Sonuç yok.|yz")}</p>`;
  if (yz.q === "form") {
    const row = n => yzExRow(n, esc(libSectionL(libSectionOf(n, libMuscleHint(n)))));
    if (k) return libAllNames().filter(n => libSectionOf(n) !== "cardio" && hit(n)).slice(0, 40).map(row).join("") || none;
    const d = activeDay(), l = d ? d.exercises.filter(e => e.kind !== "cardio") : [];
    return l.length ? lab(esc(d.name)) + l.map(e => row(e.name)).join("") : `<p class="text-[14px] t-muted px-1 py-4">${t("Hareketin adını yukarıya yaz.")}</p>`;
  }
  const all = Object.values(state.exerciseHistory || {}).filter(yzHasSets).map(h => ({ h, l: h[h.length - 1], st: yzStuck(h) })).sort((a, b) => num(b.l.ts) - num(a.l.ts)).filter(x => !k || hit(x.l.name));
  const st = all.filter(x => x.st).sort((a, b) => b.st.k - a.st.k).slice(0, 5), rest = all.filter(x => !st.includes(x));
  const last = x => x.l.kind === "time" ? yzSetText({ kind: "time", sets: x.l.sets.slice(0, 1) }) : yzTop(x.l.sets.reduce((m, s) => num(s.kg) > num(m.kg) ? s : m, x.l.sets[0]));
  if (!all.length) return none;
  return (st.length ? lab(t("Takılmış olabilir")) + st.map(x => yzExRow(x.l.name, tn(x.st.k, "{n} antrenmandır {s}").replace("{s}", x.st.s), true)).join("") + (rest.length ? lab(t("Diğer hareketlerin")) : "")
    : k ? "" : `<div class="flex items-center gap-3 px-1 pb-1"><span class="yz-mk yz-add">${svgI("check", 16, 3)}</span><span class="text-[14px] leading-snug">${t("Takılmış görünen hareketin yok. Merak ettiğini yine de seçebilirsin.")}</span></div>`) + rest.slice(0, 60).map(x => yzExRow(x.l.name, t("Son: {s}|yz", { s: last(x) }) + " · " + fmtDate(x.l.ts))).join("");
}
function yzHasSets(h) { const l = Array.isArray(h) && h[h.length - 1]; return isObj(l) && l.kind !== "cardio" && (l.sets || []).length > 0; }
function yzExSheet() {
  const form = yz.q === "form", n = form ? libAllNames().filter(x => libSectionOf(x) !== "cardio").length : Object.values(state.exerciseHistory || {}).filter(yzHasSets).length, head = yzHead(t("Hangi hareket?"), t("Soru: {s}", { s: yzQ().ad }), `yzOpen('${yz.tab}')`);
  if (!n) { yzSheet(head + `<div class="flex flex-col items-center text-center px-5 pt-6 pb-8"><span class="yz-ic">${svgI("chart", 24)}</span><b class="text-[17px] mt-4">${t("Henüz antrenman kaydın yok")}</b><p class="text-[14px] t-muted leading-snug mt-1.5">${t("Bir hareketi en az 4 antrenmanda kaydedince, takılıp takılmadığı burada görünür.")}</p></div>`, yzBtns("", "", t("Antrenmana git"), "closeModal('yzModal'); switchTab('gym')", "dumbbell")); return; }
  yzSheet(head + `<label class="yz-find">${svgI("search", 18)}<input type="text" id="yzFind" data-kb-search enterkeyhint="search" autocomplete="off" autocorrect="off" autocapitalize="none" spellcheck="false" value="${esc(yz.find)}" oninput="yz.find=this.value; $('yzExs').innerHTML=yzExList2()" class="t-search flex-1 min-w-0 min-h-[44px]" placeholder="${t("{n} hareket içinde ara", { n: String(n) })}" aria-label="${t("Hareket ara")}"></label><div id="yzExs" class="space-y-2 pt-2">${yzExList2()}</div>`,
    `<p class="text-[13px] t-muted px-1 pb-1 leading-snug">${form ? t("Sıradaki antrenmanının hareketleri. Başkasını arayabilirsin.") : t("En iyi seti 4 antrenmandır artmayanlar üstte görünür.")}</p>`);
}
function yzExGo(n) {
  if (!yz) return;
  if (document.activeElement && document.activeElement.id === "yzFind") document.activeElement.blur();
  yz.ex = n; yz.see = false;
  if (yz.q === "stuck") yz.on = new Set(["ex"].filter(k => YZ_DATA[k]().text));
  if (yz.q === "form") yzFormSheet(); else yzDataSheet();
  yzIn(1);
}
function yzSeeHtml() { return `<button type="button" id="yzSee" onclick="yzSee()" aria-expanded="${yz.see}" class="yz-see"><span>${t("Gidecek metni gör")}</span><span class="${yz.see ? "rotate-180" : ""}">${svgI("chevD", 18)}</span></button>${yz.see ? `<pre id="yzPre" class="yz-pre">${esc(yzText())}</pre>` : ""}`; }
function yzSendBtns() { return isNative() || navigator.share ? yzBtns(svgI("copy", 16) + `<span>${t("Kopyala|metin")}</span>`, "yzCopy()", t("Uygulama seç"), "yzShare()", "share").replace("t-btn-ghost", "t-btn-ghost flex items-center justify-center gap-1.5") : yzBtns("", "", t("Kopyala|metin"), "yzCopy()", "copy"); }
function yzBack() { return yz.q === "stuck" || yz.q === "form" ? "yzExSheet(); yzIn(-1)" : `yzOpen('${yz.tab}')`; }
// Çekim yönü: kol yana açılan hareket önden, yukarı çekilen arkadan, gerisi yandan görülür
function yzView(n) { const k = exKey(n); return /lateral raise|yana a[cç]|\bfly\b|pec deck|crossover|shrug|upright row|lateral lunge|cossack|adduct|abduct/.test(k) && !/bent|incline|dumbbell fly/.test(k) ? "front" : /pull-?up|chin-?up|pulldown/.test(k) ? "back" : "side"; }
function yzFormSheet(keep) {
  const st = (n, a, b) => `<div class="flex items-center gap-3 min-h-[52px]"><span class="t-display text-[22px] w-6 text-center shrink-0 yz-n2">${n}</span><span class="min-w-0"><span class="block text-[15px] font-semibold leading-snug">${a}</span><span class="block text-[12.5px] t-muted leading-snug">${b}</span></span></div>`, img = exImgTag(yz.ex, "w-full h-auto block mx-auto", t("Hareketin başlangıcı ve bitişi")), v = yzView(yz.ex);
  yzSheet(yzHead(t("Nasıl çekmelisin?"), esc(exNameL(yz.ex)), "yzExSheet()") + (img ? `<div class="yz-shot" data-ex-img>${img}<div class="grid grid-cols-2 text-center text-[12.5px] font-semibold t-muted"><span>${t("Başlangıç|yz")}</span><span>${t("Bitiş|yz")}</span></div></div>` : "") +
    `<div class="px-1 pt-2">${st(1, v === "front" ? t("Önden çek") : v === "back" ? t("Arkadan çek") : t("Yandan çek"), t("Telefon bel hizasında dursun."))}${st(2, t("Bütün vücudun görünsün"), t("Ayakların ve ağırlık da karede olsun."))}${st(3, t("İki fotoğraf yeter"), (img ? t("Yukarıdaki iki an.") : t("Hareketin başı ve sonu.")) + " " + t("Fotoğrafta yüzünü gizleyebilirsin."))}</div><div class="yz-pain">${svgI("warn", 19)}<span>${t("Ağrın veya sakatlığın varsa hareketi bırak, doktora danış. Yapay zekâ teşhis koymaz.")}</span></div>${yzSeeHtml()}`,
    yzNote(t("Fotoğrafı sohbete sen eklersin. AYK+ fotoğrafı almaz ve göndermez.")) + yzSendBtns(), keep);
}
function yzDataSheet(keep) {
  const q = yzQ();
  yzSheet(yzHead(t("Ne gönderilecek?"), t("Soru: {s}", { s: q.ad }), yzBack()) + `<div class="space-y-2">${yzKeys(q).map(k => { const d = YZ_DATA[k](), none = !d.text;
    return `<label class="pg-row yz-row ${none ? "opacity-50" : ""}"><span class="yz-ic">${svgI(d.i, 20)}</span><span class="flex-1 min-w-0"><b>${d.ad}</b><small>${none ? t("Henüz kayıt yok") : d.alt}</small></span><input type="checkbox" role="switch" data-yz-on="${k}" class="${nutriCtx() ? "n-sw" : "t-sw"}" ${yz.on.has(k) ? "checked" : ""} ${none ? "disabled" : ""} onchange="yzToggle('${k}', this.checked)"></label>`; }).join("")}</div>
    ${yzSeeHtml()}`,
    yzNote(t("Açık olanlar, seçeceğin uygulamaya gider. AYK+ gönderilenin kopyasını tutmaz.")) + yzSendBtns(), keep);
}
function yzToggle(k, on) { if (on) yz.on.add(k); else yz.on.delete(k); if (yz.see) $("yzPre").textContent = yzText(); }
function yzSee() { yz.see = !yz.see; if (yz.q === "form") yzFormSheet(true); else yzDataSheet(true); if (yz.see) $("yzPre").scrollIntoView({ block: "nearest" }); }
function yzSent(msg) {
  const q = yzQ(); state.settings.yzQ = { id: q.id, ts: Date.now() }; saveState();
  if (q.out) yzPasteSheet(); else closeModal("yzModal");
  if (msg) toast(msg);
}
async function yzCopy() {
  const ui = yz, ok = await copyText(yzText());
  if (yz !== ui) return;
  if (ok) yzSent(t("Kopyalandı. Yapay zekâ uygulamanı açıp yapıştır.")); else toast(t("Kopyalanamadı. \"Gidecek metni gör\"den elle seçebilirsin."), "error");
}
async function yzShare() {
  const ui = yz; if (!ui || ui.busy) return;
  ui.busy = true;
  let r = "failed"; const text = yzText();
  if (isNative()) r = await nativeShareText(t("Yapay zekâna sor"), text);
  else try { await navigator.share({ text }); r = "shared"; } catch (e) { r = e && e.name === "AbortError" ? "aborted" : "failed"; }
  ui.busy = false;
  if (yz !== ui || r === "aborted") return;
  if (r === "failed") { yzCopy(); return; }
  yzSent("");
}

/* v101 ANİM: pencere açılınca satırlar sırayla belirir; v103: adım değişince (dir ±1) içerik tek parça yandan gelir, boş kalmaz */
function yzIn(dir) {
  if (!animOK()) return;
  if (dir) {
    animPlay($("yzBody"), [{ opacity: 0.35, transform: `translateX(${dir * 24}px)` }, { opacity: 1, transform: "none" }], { duration: 220, easing: ANIM_EASE });
    const d = yzTop0 && yzTop0 - $("yzCard").getBoundingClientRect().top;   // pencerenin boyu değiştiyse zıplamaz
    if (Math.abs(d) > 1) animPlay($("yzCard"), [{ transform: `translateY(${d}px)` }, { transform: "none" }], { duration: 220, easing: ANIM_EASE });
    return;
  }
  document.querySelectorAll("#yzBody .pg-row").forEach((el, i) => animPlay(el, [{ opacity: 0, transform: "translateY(10px)" }, { opacity: 1, transform: "none" }], { duration: 220, delay: Math.min(i, 4) * 20, easing: ANIM_EASE, fill: "backwards" }));
}
