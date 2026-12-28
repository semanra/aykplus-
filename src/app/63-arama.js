// ============================================================================
// v100 — UYGULAMADA ARA (başlıktaki büyüteç, her sekmede). Özellik, ayar, hareket ve besin tek kutudan bulunur.
// Yeni özellik eklenince araFeats() listesine satır ekle: aranmayan özellik bulunamaz. "k" ekranda görünmeyen arama
// kelimeleridir (TR + EN birlikte, her dilde ikisi de aranır); ad ve yer t() ile yazılır.
// Sonuca dokununca önce arama kapanır, sonra ilgili ekran açılır (araGo). Ekran #araPage: src/markup.html.
// ============================================================================
Object.assign(ICON, {
  barcode: "M4 6v12M7 6v12M10.5 6v12M13 6v12M17 6v12M20 6v12",
  label: "M4 8V5.5A1.5 1.5 0 0 1 5.5 4H8M16 4h2.5A1.5 1.5 0 0 1 20 5.5V8M20 16v2.5a1.5 1.5 0 0 1-1.5 1.5H16M8 20H5.5A1.5 1.5 0 0 1 4 18.5V16M8 9h8M8 12h8M8 15h5",
  db: "M5 6c0-1.5 3.1-2.8 7-2.8S19 4.5 19 6s-3.1 2.8-7 2.8S5 7.5 5 6zM5 6v12c0 1.6 3.1 2.8 7 2.8s7-1.2 7-2.8V6M5 12c0 1.6 3.1 2.8 7 2.8s7-1.2 7-2.8",
  fork: "M7 3v8M5 3v4a2 2 0 0 0 4 0V3M7 11v10M17 3c-2 0-3.2 2.2-3.2 5.2S15 12 17 12zM17 12v9",
  stretch: "M12 6.5a2 2 0 1 0 0-4 2 2 0 0 0 0 4zM4 9.5l8 2 8-2M12 11.5v4.5M8 21l4-5 4 5",
  send: "M20 4L3.5 10.5l6.5 3 3 6.5zM10 13.5L20 4", ruler: "M3 8h18v8H3zM7 8v3.5M11 8v5M15 8v3.5M19 8v3", arIn: "M12 4v11M7 10l5 5 5-5M5 16v4h14v-4"
});
const araNut = v => { switchTab("nutrition"); setNutriView(v); };
const araGym = v => { state.gymActive = false; switchTab("gym"); setGymView(v); };   // süren antrenman kaybolmaz: Bugün'de "Devam et" durur
const araProg = v => { switchTab("progress"); setProgressView(v); };
function araFlash(el) {
  if (!el) return;
  requestAnimationFrame(() => {
    el.scrollIntoView({ block: "center" });
    el.classList.remove("pf-flash"); void el.offsetWidth; el.classList.add("pf-flash");
    setTimeout(() => el.classList.remove("pf-flash"), 1700);
  });
}
function araTo(el) {   // kutuyu başlığın hemen altına getirir
  requestAnimationFrame(() => { if (el) window.scrollTo(0, Math.max(0, el.getBoundingClientRect().top + window.scrollY - document.querySelector(".sticky-bar").getBoundingClientRect().height - 12)); });
}
function araSet(el) { openProfile(); const i = pfRows().indexOf(el && el.closest("[data-pf-row]")); if (i >= 0) pfGo(i); }
function araRem(key) { openProfile(); pfOpen("rem"); araFlash(document.querySelector(`#remBox [data-rem="${key}"]`)); }
function araPlate() {
  const day = workoutDay(), ok = day ? day.exercises.map((e, i) => [e, i]).filter(([e]) => e.kind === "weight" && equipOf(e) !== "bodyweight") : [];
  const x = ok.find(([e]) => !usesLevels(e) && workSets(e).some(s => !s.done)) || ok.find(([e]) => !usesLevels(e)) || ok[0];
  if (!x) { araGym("today"); sayAlert(t("Plaka hesabı"), t("Bu hesap bir hareketin kilosuyla açılır. Önce programına kilolu bir hareket ekle.")); return; }
  switchTab("gym");
  setDayIdx(state.workoutDays.indexOf(day)); renderAll();
  openPlateTool(x[1]);
}
function araShare() {
  araGym("history");
  const l = state.workoutLogs, i = l.reduce((a, x, k) => a < 0 || num(x.ts) >= num(l[a].ts) ? k : a, -1);
  if (i < 0) sayAlert(t("Paylaşım kartı"), t("Kart, kaydedilmiş bir antrenmandan hazırlanır. İlk antrenmanını bitirince burada olur."));
  else openShareCard(i, l[i].id);
}
// { id, s: bölüm rengi, i: simge, ad, yer, k: arama kelimeleri, go, no: bu cihazda yok }
function araFeats() {
  const yer = (...a) => a.join(" › "), B = t("Beslenme"), A = t("Antrenman"), P = t("Profil"), I = t("İlerleme"), M = t("Mobilite"), web = !isNative();
  const f = (id, s, i, ad, y, k, go, no) => ({ id, s, i, ad, yer: y, k, go, no });
  return [
    f("label", "nut", "label", t("Etiketten besin ekle"), yer(B, t("Besinler")), "etiket okuma besin değeri paket ambalaj fotoğraf kamera tara label nutrition facts scan photo camera package", () => { araNut("foods"); openCustomFoodModal(); }, !ocrPlugin()),
    f("barcode", "nut", "barcode", t("Barkod okut"), yer(B, t("Besinler")), "barkod tara kamera paket ürün market barcode scan camera product package", () => { araNut("foods"); openBarcode(); }),
    f("food", "nut", "plus", t("Besin ekle"), yer(B, t("Besinler")), "yemek ekle öğün kalori yiyecek içecek add food meal calories log drink", () => { switchTab("nutrition"); goAddFood(null, "day"); }),
    f("say", "nut", "edit", t("Ne yedin?"), yer(B, t("Bugün")), "öğünü yaz cümle yazarak ekle sesle söyle mikrofon dikte hızlı ekle type say voice dictate log meal sentence", () => { araNut("today"); nyOpen(); }),
    f("own", "nut", "edit", t("Kendi besinini ekle"), yer(B, t("Besinler")), "özel besin yeni besin tanımla custom own create food", () => { araNut("foods"); openCustomFoodModal(); }),
    f("out", "nut", "fork", t("Dışarıda yedim"), yer(B, t("Bugün")), "restoran serbest öğün tahmini kalori hızlı kalori ate out restaurant quick calories free meal", () => { araNut("today"); if (dayMeals().length) openFreeMealQuick(); else toast(t("Önce bir öğün oluştur"), "error"); }),
    f("water", "nut", "drop", t("Su ekle"), yer(B, t("Bugün")), "su içtim bardak litre ml water drink glass hydration", () => { araNut("today"); araFlash($("waterCard")); }),
    f("supp", "nut", "check", t("Takviyeler"), yer(B, t("Bugün")), "takviye vitamin kreatin omega magnezyum ilaç supplements vitamins creatine", () => { araNut("today"); araFlash($("suppCard")); }),
    f("recipe", "nut", "pot", t("Tarif oluştur"), yer(B, t("Menülerim")), "tarif yemek yap ev yemeği porsiyon recipe cook homemade", () => { araNut("menus"); openRecipeModal(); }),
    f("shop", "nut", "cart", t("Alışveriş listesi"), yer(B, t("Menülerim")), "alışveriş market liste sepet shopping list groceries cart", () => { araNut("menus"); openShopList(); }),
    f("menus", "nut", "copy", t("Menülerim"), B, "menü plan diyet öğün planı menus meal plan diet", () => araNut("menus")),
    f("nhist", "nut", "cal", t("Beslenme geçmişi"), yer(B, t("Geçmiş")), "geçmiş dün eski gün unuttum food history yesterday past day", () => araNut("history")),
    f("start", "gym", "play", t("Antrenmanı başlat"), yer(A, t("Bugün")), "antrenman spor başla idman set kilo yaz start workout training log sets gym", () => quickRun("workout")),
    f("plate", "gym", "calc", t("Plaka hesabı"), yer(A, t("Bugün")), "plaka bar ağırlık hesapla disk ısınma seti kademe plate calculator plates barbell warm-up sets", araPlate),
    f("short", "gym", "clock", t("Bugün vaktim az"), yer(A, t("Bugün")), "kısalt kısa antrenman hızlı 30 45 dakika vakit yok acele short quick workout less time busy", () => { araGym("today"); openTrim(); }, workoutInProgress() || !(activeDay().trim || trimOpts(activeDay()).length)),
    f("gyms", "gym", "pin", t("İkinci salon"), yer(P, t("Antrenman ve mobilite")), "salon ev spor salonu iki salon makine kilosu ayrı kademe gym home second gym location", () => { openProfile(); pfOpen("train"); }),
    f("timer", "gym", "clock", t("Sayaç"), A, "sayaç kronometre süre dinlenme süresi zamanlayıcı timer stopwatch rest time", () => { switchTab("gym"); openQuickTimer(); }),
    f("prog", "gym", "edit", t("Programı düzenle"), yer(A, t("Programım")), "program gün ekle hareket ekle bölge sıra süperset dinlenme süresi routine edit add day split superset rest time", () => araGym("program")),
    f("psend", "gym", "send", t("Programı gönder"), yer(A, t("Programım")), "program paylaş aktar arkadaş dosya dışa send share routine export friend", () => { araGym("program"); openProgSend(); }),
    f("padd", "gym", "arIn", t("Program ekle"), yer(A, t("Programım")), "program aktar içe yükle dosya aç import program open file load", () => { araGym("program"); progPickFile(); }),
    f("lib", "gym", "dumbbell", t("Hareketler ve kas haritası"), yer(A, t("Hareketler")), "kas haritası kas yükü hareket kütüphanesi nasıl yapılır muscle map exercise library how to", () => araGym("library")),
    f("cal", "gym", "cal", t("Antrenman takvimi"), yer(A, t("Geçmiş")), "takvim hangi gün seri geçmiş calendar workout days history", () => { araGym("history"); openWorkoutCalendar(); }),
    f("share", "gym", "share", t("Paylaşım kartı"), yer(A, t("Geçmiş")), "paylaş hikaye instagram görsel resim kart share card story image", araShare),
    f("mob", "mob", "stretch", t("Esneme rutinleri"), M, "esneme mobilite ısınma esneklik germe yoga bel ağrısı stretching mobility flexibility warm-up", () => switchTab("mobility")),
    f("flex", "mob", "ruler", t("Esnekliğini ölç"), M, "esneklik ölçüm test mezura öne uzanma ayak bileği omuz flexibility test measure stretch reach ankle", () => { switchTab("mobility"); flexOpen(0); }),
    f("mnew", "mob", "plus", t("Yeni esneme rutini"), M, "rutin oluştur esneme ekle new routine create stretch", () => { switchTab("mobility"); mobNewRoutine(); }),
    f("weight", "pf", "scale", t("Kilo grafiği ve tartı"), yer(I, t("Kilo")), "kilo tartı tartıldım grafik zayıflama weight weigh-in scale chart", () => araProg("kilo")),
    f("foto", "pf", "ftCamera", t("Değişim fotoğrafları"), yer(I, t("Kilo")), "vücut resim fotoğraf karşılaştır kamera progress photos pictures compare body camera", ftSearch, !state.settings.photosShow),
    f("strength", "pf", "chart", t("Güç grafikleri"), yer(I, t("Güç")), "güç rekor 1rm maksimum gelişim strength personal record pr", () => araProg("guc")),
    f("measure", "pf", "ruler", t("Ölçü ekle"), yer(I, t("Kilo")), "ölçü bel kalça kol göğüs mezura santim measurements waist hips tape", () => { araProg("kilo"); openMeasureModal(); }),
    f("recap", "pf", "star", t("Aylık ve yıllık özet"), yer(I, t("Genel")), "özet ay yıl rapor istatistik recap monthly yearly summary", () => { araProg("genel"); openRecap(); }),
    f("backup", "pf", "db", t("Yedek al"), yer(P, t("Veri ve yedekleme")), "yedek yedekle kaydet icloud telefon değiştirme veri backup save new phone data", () => araSet($("pfBackupStatus"))),
    f("restore", "pf", "undo", t("Yedekten geri yükle"), yer(P, t("Veri ve yedekleme")), "geri yükle yedek kurtar eski telefon veri restore backup recover import", () => araSet($("pfBackupStatus"))),
    f("csv", "pf", "arIn", t("Tabloya aktar (CSV)"), yer(P, t("Veri ve yedekleme")), "excel csv tablo dışa aktar indir spreadsheet export", () => araSet($("pfCsv"))),
    f("rwater", "pf", "bell", t("Su hatırlatması"), yer(P, t("Hatırlatmalar")), "su hatırlat bildirim alarm water reminder notification alert", () => araRem("water"), web),
    f("rgym", "pf", "bell", t("Antrenman hatırlatması"), yer(P, t("Hatırlatmalar")), "hatırlat bildirim alarm spor saati workout reminder notification", () => araRem("workout"), web),
    f("target", "pf", "flame", t("Günlük kalori ve makro hedefim"), yer(P, t("Kilo ve hedefler")), "kalori hedefi protein hedefi karbonhidrat yağ hedef kilo ver kilo al calorie goal macro target lose gain", () => { openProfile(); pfOpen("body"); }),
    f("health", "pf", "flame", t("Apple Sağlık"), yer(P, t("Veri ve yedekleme")), "sağlık health apple nabız kalori adım", () => araSet($("pfHealthEnergy")), web || $("pfHealthEnergy").classList.contains("hidden")),
    f("watch", "pf", "watch", "Apple Watch", yer(P, t("Veri ve yedekleme")), "saat apple watch akıllı saat", () => araSet($("pfWatchRow")), web || $("pfWatchRow").classList.contains("hidden")),
    ...[["gym", "gym", A, () => { araGym("program"); yzOpen("gym"); }], ["nutrition", "nut", B, () => { araNut("today"); yzOpen("nutrition"); }], ["mobility", "mob", M, () => { switchTab("mobility"); yzOpen("mobility"); }], ["progress", "pf", I, () => { araProg("genel"); yzOpen("progress"); }]]
      .map(([id, s, y, go]) => f("yz-" + id, s, "talk", t("Yapay zekâna sor"), y, "yapay zeka ai chatgpt claude gemini koç soru sor cevabı yapıştır öneri artificial intelligence ask coach paste", go)),
    f("lang", "pf", "talk", t("Uygulamanın dili"), yer(P, t("Görünüm ve dil")), "dil ingilizce türkçe language english turkish", () => araSet($("pfLang")), !langAvailable()),
    f("theme", "pf", "moon", t("Karanlık tema"), yer(P, t("Görünüm ve dil")), "karanlık koyu siyah gece modu aydınlık açık beyaz görünüm tema dark mode light theme appearance", () => araSet($("pfTheme")))
  ].filter(x => !x.no);
}
const ARA_SEC_ICON = { me: "user", body: "scale", app: "moon", train: "dumbbell", nutri: "fork", data: "db", about: "list" };
const ARA_TOP = ["label", "barcode", "plate", "share", "backup", "rwater", "theme", "psend", "timer", "weight"];   // ilk 8'i görünür (bu cihazda olmayan atlanır)

// Eşleşme: her kelime, metindeki bir kelimenin başıyla tutmalı. 1–2 harfte yalnız adın başı ya da tam kelime ("su" → "süre", "supplement" çıkmaz).
const araWords = s => normSearch(s).split(/[^a-z0-9ı-ž]+/).filter(Boolean);
function araHit(hay, q) { const h = araWords(hay); return q.every(w => h.some(x => x.startsWith(w))); }
function araRank(ad, k) {
  const n = normSearch(ad.replace(/ \([^)]*\)$/, ""));
  return n === k ? 0 : n.startsWith(k + " ") ? 1 : n.startsWith(k) ? 2 : araHit(ad, araWords(k)) ? 3 : 4;
}
function araSort(list, k, ad) { return list.map((x, i) => [x, araRank(ad(x), k), i]).sort((a, b) => a[1] - b[1] || a[2] - b[2]).map(x => x[0]); }
// Besinlerde sık kullanılan önce gelir (searchFoods); yalnız adı birebir yazılan öne alınır
function araExact(list, k, ad) { return [...list.filter(x => !araRank(ad(x), k)), ...list.filter(x => araRank(ad(x), k))]; }
function araSettings(q) {
  // Bu satırları Profil açılırken gösterir / gizler; Profil hiç açılmadan arananda da doğru olsun
  document.querySelectorAll("#profilePage [data-native-only]").forEach(e => e.classList.toggle("hidden", !isNative()));
  document.querySelectorAll("#profilePage [data-web-only]").forEach(e => e.classList.toggle("hidden", isNative()));
  $("pfLang").classList.toggle("hidden", !langAvailable());
  const page = $("profilePage"), gizli = r => { for (let e = r; e && e !== page; e = e.parentElement) if (e.classList.contains("hidden")) return true; return false; };
  return pfRows().map(r => ({ r, ad: pfRowTitle(r).replace(/ \((L|kg|lb|cm|in|%)\)$/, "") }))
    .filter(x => x.ad && !x.ad.endsWith("…") && !x.r.closest("#remBox") && !gizli(x.r) && araHit(x.ad, q));
}
function araSearch(text) {
  const k = normSearch(text).trim(), q = araWords(k), kisa = k.length <= 2;
  if (!q.length) return null;
  const f = araFeats().filter(x => kisa ? normSearch(x.ad).startsWith(k) || araWords(x.ad + " " + x.k).includes(k) : araHit(x.ad + " " + x.k, q));
  const ex = libGrouped(k, "all", null).flatMap(g => g.items.map(n => ({ n, sec: g.sec }))).filter(x => kisa ? araRank(exNameL(x.n), k) < 3 : araHit(x.n + " " + exNameL(x.n) + " " + libSectionL(x.sec), q));
  const db = getFoodDB(), all = searchFoods(Object.keys(db).filter(id => !isHiddenFood(db[id])), k), named = all.filter(id => araHit(foodNameL(db[id]), q));
  const food = named.length || k.length < 4 ? named : all;   // adla çıkmadıysa Besinler ekranıyla aynı: eş anlamlı ve yazım hatası
  // özellikte sıra listedeki öncelik: adı tutan önce, sonra arama kelimesi tutan
  const fr = x => { const r = araRank(x.ad, k); return r === 0 ? 0 : r < 4 || normSearch(x.ad).replace(/ /g, "").startsWith(k) ? 1 : 2; };
  return { f: f.map((x, i) => [x, fr(x), i]).sort((a, b) => a[1] - b[1] || a[2] - b[2]).map(x => x[0]), set: araSort(araSettings(q), k, x => x.ad), ex: araSort(ex, k, x => exNameL(x.n)), food: kisa ? araSort(food, k, id => foodNameL(db[id])) : araExact(food, k, id => foodNameL(db[id])) };
}

// Çizim. Dokunulacak işler araActs'te durur; satır yalnız sırasını bilir (kullanıcı metni onclick'e girmez).
let araActs = [], araT = 0;
function araAct(fn) { araActs.push(fn); return `onclick="araGo(${araActs.length - 1})"`; }
function araIc(s, i) { return `<span class="ar-ic ${s === "gym" ? "ar-gym" : s === "nut" ? "ar-nut" : s === "mob" ? "ar-mob" : "ar-pf"}">${svgI(i, 20, 2.1)}</span>`; }
function araRow(s, i, ad, alt, fn) { return `<button type="button" class="ar-row" ${araAct(fn)}>${araIc(s, i)}<span><b>${esc(ad)}</b><small>${esc(alt)}</small></span>${svgI("chevR", 18, 2.2)}</button>`; }
function araAll(ad, fn) { return `<button type="button" class="ar-all" ${araAct(fn)}><span>${esc(ad)}</span>${svgI("chevR", 18, 2.2)}</button>`; }
function araGroup(ad, rows, more) { return rows.length ? `<div class="ar-h" role="heading" aria-level="2">${esc(ad)}</div><div class="ar-card">${rows.join("")}${more || ""}</div>` : ""; }
function araTiles(n, skip) {
  const F = araFeats(), l = ARA_TOP.filter(id => id !== skip).map(id => F.find(x => x.id === id)).filter(Boolean).slice(0, n);
  return `<div class="ar-h" role="heading" aria-level="2">${esc(t("Sık arananlar"))}</div><div class="ar-grid">${l.map(x => `<button type="button" class="ar-tile" data-ara="${x.id}" ${araAct(x.go)}>${araIc(x.s, x.i)}<span>${esc(x.ad)}</span></button>`).join("")}</div>`;
}
function araHtml(text) {
  araActs = [];
  const r = araSearch(text), q = text.trim();
  if (!r) return araTiles(8) + `<p class="ar-note">${esc(t("Besin, hareket ve ayar adı da yazabilirsin."))}</p>`;
  if (!r.f.length && !r.set.length && !r.ex.length && !r.food.length) return `<div class="ar-none"><h3>${t("“{q}” bulunamadı", { q: esc(q) })}</h3><p>${esc(t("Daha kısa yaz ya da kendin ekle."))}</p></div>
    <div class="ar-card mt-3">${araRow("nut", "plus", t("Besin olarak ekle"), t("Adı hazır gelir, değerlerini yazarsın"), () => { araNut("foods"); openCustomFoodModal(); $("cfName").value = q.slice(0, 80); })}${
    araRow("gym", "plus", t("Hareket olarak ekle"), t("Programına kendi hareketini ekle"), () => { araGym("program"); openExerciseModal({ name: q.slice(0, 80), kind: detectKind(q) }); })}${
    araRow("nut", "barcode", t("Barkod okut"), t("Paketli bir ürün arıyorsan"), () => { araNut("foods"); openBarcode(); })}</div>${araTiles(6, "barcode")}`;
  const db = getFoodDB(), P = t("Profil") + " › ", H = t("Antrenman") + " › " + t("Hareketler"), B = t("Beslenme") + " › " + t("Besinler");
  return araGroup(t("Özellikler"), r.f.slice(0, 4).map(x => araRow(x.s, x.i, x.ad, x.yer, x.go)))
    + araGroup(t("Ayarlar"), r.set.slice(0, 3).map(x => araRow("pf", ARA_SEC_ICON[x.r.closest("[data-pf-sec]").dataset.pfSec] || "edit", x.ad, P + pfSecTitle(x.r.closest("[data-pf-sec]").dataset.pfSec), () => araSet(x.r))))
    + araGroup(t("Hareketler"), r.ex.slice(0, 3).map(x => araRow("gym", "dumbbell", exNameL(x.n), H + " › " + libSectionL(x.sec), () => { switchTab("gym"); openExInfo(x.n); })),
      r.ex.length > 3 ? araAll(t("Hareketlerde tümünü gör"), () => { libEq = "all"; state.libMuscle = null; libSearchQ = q; araGym("library"); araTo(document.querySelector("#gymRoot [data-kb-search]")); }) : "")
    + araGroup(t("Besinler"), r.food.slice(0, 3).map(id => { const x = db[id], d = foodQuickAmt(id, x); return araRow("nut", "fork", foodNameL(x), `${B} · ${fmtNum(d)} ${unitL(d, x.unit)}, ${fmtInt(kcalPerUnit(x) * d)} kcal`, () => araFood("", id)); }),
      r.food.length > 3 ? araAll(t("Besinlerde tümünü gör"), () => araFood(q, "", isDrinkFood(r.food[0], db[r.food[0]]))) : "");
}
// Besin ekranı: ya besinin miktar kartı ya da aynı kelimeyle bütün sonuçlar
function araFood(q, id, drink) {
  switchTab("nutrition");
  $("foodSearch").value = q;
  if (!id) setFoodKind(drink ? "drink" : "food");
  goAddFood(null, "day");
  if (id) { selectFood(id); return; }
  foodSearchInput(); $("nvFoods").classList.add("fs-on");   // arama kipi: kutu ve sonuçlar üstte
  window.scrollTo(0, 0);
}
function araDraw() {
  const v = $("araInp").value, x = $("araX");
  x.classList.toggle("hidden", !v); x.classList.toggle("flex", !!v);
  $("araBody").innerHTML = araHtml(v);
  $("araBody").scrollTop = 0;
}
function araInput() { clearTimeout(araT); if (!$("araInp").value.trim()) araDraw(); else araT = setTimeout(araDraw, 130); }
function araClear() { $("araInp").value = ""; araDraw(); $("araInp").focus(); }
function araIsOpen() { const el = $("araPage"); return !!el && !el.classList.contains("hidden"); }
function openAra() {
  if (araIsOpen()) return;
  commitActiveInput();
  const el = $("araPage");
  $("araInp").value = "";
  overlayShow(el);
  document.body.classList.add("ara-open");
  $("araInp").focus();   // dokunma anında: iPhone klavyeyi yalnız o zaman açar
  araDraw();
  if (animOK()) animPlay(el, [{ opacity: 0, transform: "translateY(10px)" }, { opacity: 1, transform: "none" }], { duration: 200, easing: ANIM_EASE });
}
function araCancel() { closeAra(); $("araBtn").focus({ preventScroll: true }); }
function closeAra() {
  if (!araIsOpen()) return;
  clearTimeout(araT);
  $("araInp").blur();
  document.body.classList.remove("ara-open");
  araActs = [];
  pageHide($("araPage"), "", () => { $("araBody").innerHTML = ""; });   // v103 ANİM
}
function araGo(i) {
  const fn = araActs[i];
  if (!fn) return;
  closeAra();
  if (profileIsOpen()) closeProfile();
  fn();
}
document.addEventListener("keydown", e => { if (e.key === "Escape" && araIsOpen()) araCancel(); });
