// ============================================================================
// v104 — NE YEDİN? Bugün ekranında öğün tek cümleyle yazılır ("2 yumurta, 1 dilim ekmek, 200 g yoğurt"). İnternet ve yapay zekâ yok:
// besinler ve kaloriler yalnız uygulamanın listesinden gelir. Emin olunmayan besin / miktar sorulur; kendiliğinden doldurulan miktar işaretlenir.
// Pencere #yzModal (yzSheet). Yazarken etiketler, "Kontrol et" ile önizleme; yazı kutusu yerinde kalır (yalnız #nyOut ve #yzFoot çizilir).
// ============================================================================
// Günlük kelime → yenmiş hâli (bugün yenen makarna haşlanmıştır). Tek kimlik: bulundu; birden çok: sorulur, seçim hatırlanır (state.foodPicks). "?": tekken de sorulur; "!": sorulmaz, yazılan ölçüye uyan alınır.
const NY_WORDS = {
  "yumurta|egg": "u173424", "kola|coca cola|coca-cola|cola|coke": "u174852", "şekersiz kola|kola şekersiz|diyet kola|kola zero|zero kola|kola light|diet coke|coke zero|diet cola|cola diet|cola sugar free|sugar free cola": "u175099", "yarım yağlı süt|light süt|half fat milk|semi skimmed milk|semi-skimmed milk|reduced fat milk|milk half fat": "u171267",
  "peynir|cheese": "tr_beyaz_peynir tr_kasar", "çay|siyah çay|demli çay|tea|black tea": "u173227", "yeşil çay|green tea": "u171917", "bitki çayı|ıhlamur|herbal tea": "u173232",
  "kahve|filtre kahve|sade kahve|americano|coffee|black coffee|filter coffee": "u171890", "espresso": "u171891", "nescafe|hazır kahve|instant coffee": "u174130",
  "pilav|pirinç|rice|white rice|cooked rice": "tr_pirinc_pilavi pirinc", "pirinç pilavı": "tr_pirinc_pilavi", "bulgur": "tr_bulgur_pilavi u170287 bulgur", "bulgur pilavı": "tr_bulgur_pilavi",
  "makarna|spagetti|penne|pasta|spaghetti|noodles": "u169737 u169736", "çorba|soup": "tr_mercimek_corba tr_yayla_corba tr_tavuk_corba", "tavuk çorbası|chicken soup": "tr_tavuk_corba", "lentil soup": "tr_mercimek_corba", "yayla": "tr_yayla_corba", "ezogelin": "tr_ezogelin",
  "tavuk|chicken": "tavuk_gogsu_pismis u172388 u171077", "tavuk göğsü|tavuk göğüs|chicken breast": "tavuk_gogsu_pismis u171077", "tavuk but|chicken thigh": "u172388 u172380", "tavuk kanat|kanat|chicken wings|wings": "u173630", "tavuk şiş|chicken skewer": "tr_tavuk_sis",
  "et|kırmızı et|dana eti|meat|beef": "u170609 r_et_kavurma", "kıyma|ground beef|minced beef|mince": "u172161 dana_kiyma", "biftek|steak": "u168727 u172164", "bonfile|tenderloin": "u170237", "antrikot|ribeye": "u172164", "kuzu pirzola|pirzola|lamb chop|lamb chops": "u174415",
  "balık|fish": "tr_izgara_balik u175168", "levrek|çupra|çipura|sea bass|sea bream": "tr_izgara_balik", "somon|salmon": "u175168 u175167", "hindi|hindi göğsü|turkey|turkey breast": "u174516 hindi_gogsu",
  "köfte|meatball|meatballs": "tr_izgara_kofte", "çiğ köfte": "?cig_kofte_durum", "çiğ köfte dürüm": "cig_kofte_durum", "döner|doner": "tr_tavuk_doner tr_et_doner tr_tavuk_doner_durum", "tavuk döner|chicken doner": "tr_tavuk_doner tr_tavuk_doner_durum", "et döner|beef doner": "tr_et_doner",
  "kebap|kebab": "tr_adana r_urfa_kebap tr_iskender", "adana": "tr_adana", "urfa": "r_urfa_kebap", "dürüm|wrap": "tr_tavuk_doner_durum cig_kofte_durum", "pide": "tr_pide r_kasarli_pide r_kusbasili_pide", "tost|kaşarlı tost|grilled cheese": "tr_tost", "toast": "tr_beyaz_ekmek tr_tost",
  "börek": "tr_su_boregi r_peynirli_kol_boregi r_kiymali_borek", "gözleme": "tr_gozleme r_kiymali_gozleme r_patatesli_gozleme", "sarma|yaprak sarma": "tr_yaprak_sarma r_etli_yaprak_sarma", "dolma|biber dolması": "r_etli_biber_dolmasi r_zeytinyagli_biber_dolmasi",
  "salam|salami": "u172935 u172937", "sosis|sausage|hot dog": "u173862 u171624", "salata|yeşil salata|salad|green salad": "yesil_salata r_coban_salata", "fıstık": "u173806 u170184", "mercimek|lentils": "tr_mercimek_corba u172421", "nohut|chickpeas": "tr_nohut u173757",
  "fasulye|kuru fasulye|white beans|beans": "tr_kuru_fasulye u175203", "patates|potato|potatoes": "u170438 patates_kizartmasi", "haşlanmış patates|boiled potato|boiled potatoes": "u170438", "fırın patates|fırında patates|baked potato": "u170093", "patates kızartması|kızartma|fries|french fries|chips and fries": "patates_kizartmasi",
  "hamburger|burger": "peynirsiz_whopper", "pizza": "ince_pizza_dilim", "cips|patates cipsi|chips|crisps|potato chips": "u169677", "çikolata|chocolate": "u167587 u170273", "sütlü çikolata|milk chocolate": "u167587", "bisküvi|biscuit|biscuits": "u171867 u168014", "kurabiye|cookie|cookies": "r_un_kurabiyesi u172716",
  "kraker|cracker|crackers": "u172746", "dondurma|ice cream": "u167575 u168809", "kek|cake": "r_islak_kek u172709", "portakal suyu|orange juice": "u169098", "elma suyu|apple juice": "u167771", "meyve suyu|juice|fruit juice": "u169098 u167771", "şarap|wine": "u173190 u174837", "yulaf lapası|porridge": "u173905",
  "sahanda yumurta|göz yumurta|fried egg|fried eggs": "u173423", "çırpılmış yumurta|scrambled egg|scrambled eggs": "u172187", "ıspanak|spinach": "r_ispanak_yemegi u168463", "whey|protein tozu|whey protein|protein powder": "!u173180 whey_shake", "protein shake|whey shake": "whey_shake", "avokado|avocado": "!u171705 u171706", "su|water": "u174158", "yumurta akı|yumurta beyazı|egg white|egg whites": "yumurta_beyazi", "ekmek|bread": "!tr_beyaz_ekmek u174924", "tam buğday ekmeği|whole wheat bread": "!tam_bugday_ekmek u172688",
};
// Hazır miktarı bu iş için anlamsız olanlar (tereyağında bir kalıp, çilekte bir tane yazıyordu)
const NY_DEF = { u169094: 20, u173430: 10, u173410: 10, u167762: 100, u168462: 100, u170379: 100, u171891: 30, u173190: 150, u174837: 150, u169737: 150, u170287: 150, u170438: 150, u170093: 150, u172388: 150, u172421: 150, u173757: 150, u175203: 150 };
const NY_UNITS = [["yemek kasigi", "yk"], ["tatli kasigi", "tk"], ["cay kasigi", "ck"], ["su bardagi", "bardak"], ["cay bardagi", "cb"], ["yemek kasik", "yk"], ["tatli kasik", "tk"], ["cay kasik", "ck"], ["kasigi", "yk?"], ["kasik", "yk?"],
  ..."g gr gram grams grami".split(" ").map(x => [x, "g", 1]), ..."kg kilo kilogram".split(" ").map(x => [x, "g", 1000]), ["ml", "g", 1], ["cl", "g", 10], ..."l lt litre liter liters litres".split(" ").map(x => [x, "g", 1000]), ..."oz ounce ounces".split(" ").map(x => [x, "g", 28.35]), ..."lb lbs pound pounds".split(" ").map(x => [x, "g", 453.6]),
  ..."adet tane piece pieces".split(" ").map(x => [x, "adet"]), ..."parca".split(" ").map(x => [x, "parca"]), ..."dilim slice slices".split(" ").map(x => [x, "dilim"]), ..."porsiyon tabak serving servings plate plates".split(" ").map(x => [x, "porsiyon"]), ..."kase bowl bowls".split(" ").map(x => [x, "kase"]),
  ..."bardak glass glasses".split(" ").map(x => [x, "bardak"]), ..."cup cups".split(" ").map(x => [x, "cup"]), ..."fincan kupa mug mugs".split(" ").map(x => [x, "fincan"]), ..."tbsp tablespoon tablespoons".split(" ").map(x => [x, "yk"]), ..."tsp teaspoon teaspoons".split(" ").map(x => [x, "tk"]), ["spoon", "yk?"], ["spoons", "yk?"],
  ..."avuc handful handfuls".split(" ").map(x => [x, "avuc"]), ..."olcek scoop scoops".split(" ").map(x => [x, "olcek"]), ..."sise kutu bottle bottles can cans".split(" ").map(x => [x, "kutu"]), ..."paket pack packs packet packets".split(" ").map(x => [x, "paket"])];
const NY_NUM = { tr: { bir: 1, iki: 2, uc: 3, dort: 4, bes: 5, alti: 6, yedi: 7, sekiz: 8, dokuz: 9, on: 10, yirmi: 20, otuz: 30, kirk: 40, elli: 50, altmis: 60, yetmis: 70, seksen: 80, doksan: 90, yuz: 100, yarim: 0.5, ceyrek: 0.25, bucuk: 0.5 },
  en: { a: 1, an: 1, one: 1, two: 2, three: 3, four: 4, five: 5, six: 6, seven: 7, eight: 8, nine: 9, ten: 10, eleven: 11, twelve: 12, fifteen: 15, twenty: 20, thirty: 30, forty: 40, fifty: 50, sixty: 60, seventy: 70, eighty: 80, ninety: 90, hundred: 100, half: 0.5, quarter: 0.25 } };
const NY_FILL = { tr: "yedim ictim yedik ictik aldim sabah ogle ogleden oglen ogleyin aksam aksamustu kahvaltida kahvaltiya bugun ben biraz bide de da sonra ayrica yaninda ustune uzerine buyuk kucuk orta boy dolusu".split(" "),
  en: "i ate had drank have eaten for breakfast lunch dinner today some the of my then also small medium large big".split(" ") };
const NY_MAX = 20;

let ny = null, nyIdx = null, nyT = 0, nyC = new Map();   // ny: { text, view: "type" | "check", items, pick: Map, amt: Map, ask: Set, meal }
function nyToks(s) { return s.split(/\s+/).filter(Boolean).map(w => ({ w, k: normSearch(w).replace(/^[^\p{L}\p{N}%½¼¾]+|[^\p{L}\p{N}%½¼¾]+$/gu, "") })).filter(x => x.k); }
function nyNum(k, L) {
  if (/^\d+(\.\d+)?$/.test(k)) return parseFloat(k);
  const m = /^(\d+)\/(\d+)$/.exec(k); if (m && +m[2]) return +m[1] / +m[2];
  if (k === "½") return 0.5; if (k === "¼") return 0.25; if (k === "¾") return 0.75;
  return Object.prototype.hasOwnProperty.call(NY_NUM[L], k) ? NY_NUM[L][k] : null;
}
// tk[i]'den başlayan miktar: { q, u, f (çarpan), to } | null
function nyQty(tk, i, L) {
  let j = i, q = null;
  for (; j < tk.length; j++) {
    const v = nyNum(tk[j].k, L);
    if (v == null || /^(yarim|half)$/.test(tk[j].k) && tk[j + 1] && /^(yagli|fat)/.test(tk[j + 1].k)) break;   // "yarım yağlı süt"
    if (q != null && q < 1 && /^(a|an)$/.test(tk[j].k)) continue;   // "half an avocado"
    if (/^(a|an)$/.test(tk[j].k) && tk[j + 1] && nyNum(tk[j + 1].k, L) != null) continue;   // "a half"
    if (v === 100 && !/\d/.test(tk[j].k)) q = (q || 1) * 100; else if (q == null) q = v;
    else if (v < 1 || (q >= 10 && v < 10 && q % 10 === 0 || q >= 100 && v < 100 && q % 100 === 0) && !/\d/.test(tk[j].k)) q += v; else break;
  }
  if (q == null) return null;
  const u = nyUnit(tk, j); if (u) j = u.to;
  return { q, u: u ? u.u : "", f: u ? u.f : 1, to: j };
}
function nyUnit(tk, j) {
  const two = tk[j + 1] ? tk[j].k + " " + tk[j + 1].k : "", a = NY_UNITS.find(x => x[0] === two); if (a) return { u: a[1], f: a[2] || 1, to: j + 2 };
  const b = tk[j] && NY_UNITS.find(x => x[0] === tk[j].k); return b ? { u: b[1], f: b[2] || 1, to: j + 1 } : null;
}
// Metin → [{ raw, n, q, u, qt (kullanıcının yazdığı miktar) }]
function nyParse(text) {
  const L = curLang() === "en" ? "en" : "tr", out = [], fill = new Set(NY_FILL[L]);
  const s = String(text).slice(0, 600).replace(/[’']/g, "'").replace(/\(([^)]*)\)?/g, (m, a) => /\d/.test(a) || YZ_VARIANT.test(normSearch(a)) || YZ_COOKED.test(normSearch(a)) ? " " + a.replace(/[,;]/g, " ") + " " : " ")   // "süt (yağsız)"
    .replace(/(^|\s)\.(\d)/g, (m, a, b) => a + "0." + b).replace(/\bhundred and (?=\d|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)/gi, "hundred ").replace(/\bthree[- ]quarters?\b/gi, "¾").replace(/\b([1-9]\d{0,2})[.,](\d{3})(?=\s*(?:g|gr|gram|grams|ml)\b)/gi, "$1$2").replace(/(\d)\s*[-–]\s*(\d+)/g, (m, a, b) => a + "-" + b).replace(/(\d+)-(\d+)/g, (m, a, b) => String((+a + +b) / 2)).replace(/(\d),(\d)/g, "$1.$2")
    .replace(/(\d)([\p{L}½¼¾])/gu, "$1 $2").replace(/\b(\d+|one|two|three|four|five|six) and (?:a |one )?(half|quarter|[½¼¾]|\d\/\d)(?![\p{L}\d])/giu, (m, a, b) => a + " " + ({ half: "½", quarter: "¼" }[b.toLowerCase()] || b));
  const add = (tk, qty, qtk) => {
    let n = tk.filter(x => !fill.has(x.k)), q = qty; if (!n.length) return;
    if (!q) { const u = n.length > 1 && nyUnit(n, 0); if (u && u.to < n.length) { q = { q: 1, u: u.u, f: u.f }; qtk = n.slice(0, u.to); n = n.slice(u.to); } }
    const o = { q: q ? q.q * q.f : null, u: q ? q.u : "", qt: q && qtk ? qtk.map(x => x.w).join(" ") : "" }, w = x => x.map(y => y.w).join(" ").replace(/^[^\p{L}\p{N}%]+|[^\p{L}\p{N}%)]+$/gu, "");
    const put = (l, first) => out.push({ ...(first ? o : { q: null, u: "", qt: "" }), n: w(l), raw: (first && o.qt ? o.qt + " " : "") + w(l) });
    if (L === "tr") o.qt = o.qt.replace(/(\d)\.(\d)/g, "$1,$2");
    // virgülsüz "yumurta ekmek peynir": bütünü bulunmuyorsa ve bütün parçaları biliniyorsa ayrılır
    if (n.length > 1 && n.length <= 10 && !nyFind(w(n), o).ids.length) { const cut = nyCut(n, w); if (cut) { cut.forEach((l, i) => put(l, !i)); return; } }
    put(n, true);
  };
  s.split(/\r?\n|[;+•]|,|\.(?=\s|$)|\s(?:ve|ile|artı|bir de|and|with|plus)\s|\s&\s/iu).forEach(part => {
    const tk = nyToks(part).filter((x, i, a) => !(fill.has(x.k) && nyNum(x.k, L) == null)); if (!tk.length) return;
    const Q = []; for (let i = 0; i < tk.length; i++) { const q = nyQty(tk, i, L); if (q) { Q.push({ ...q, at: i }); i = q.to - 1; } }
    if (!Q.length) return add(tk, null);
    const post = Q[0].at > 0 && Q[Q.length - 1].to === tk.length;   // "yoğurt 200 g": miktar sonda
    if (post) { let p = 0; Q.forEach(q => { add(tk.slice(p, q.at), q, tk.slice(q.at, q.to)); p = q.to; }); return; }
    if (Q[0].at > 0) add(tk.slice(0, Q[0].at), null);
    Q.forEach((q, i) => add(tk.slice(q.to, i + 1 < Q.length ? Q[i + 1].at : tk.length), q, tk.slice(q.at, q.to)));
  });
  const seen = new Map();
  return out.slice(0, NY_MAX).map(x => { const k = lowerL(x.raw), c = seen.get(k) || 0; seen.set(k, c + 1); return { ...x, k: k + (c ? "#" + c : "") }; });
}
function nyCut(n, w) {
  for (let i = n.length - 1; i > 0; i--) {
    const a = n.slice(0, i), b = n.slice(i); if (!nyKnown(w(a))) continue;
    if (nyKnown(w(b))) return [a, b];
    const c = b.length > 1 && nyCut(b, w); if (c) return [a, ...c];
  }
  return null;
}
function nyKnown(n) { return !!nyMap(n) || nyFind(n, { q: null, u: "" }).hit; }
function nyMap(n) {
  if (!nyIdx) { nyIdx = new Map(); Object.keys(NY_WORDS).forEach(k => k.split("|").forEach(a => nyIdx.set(normSearch(a), NY_WORDS[k]))); }
  const k = normSearch(n), g = x => nyIdx.get(x);
  return g(k) || (curLang() === "en" ? (/s$/.test(k) ? g(k.slice(0, -1)) : g(k + "s")) : undefined);   // "chicken thighs"
}
function nyKey(n) { return normSearch(n).replace(/\s+/g, " ").trim().slice(0, 60); }
// → { hit: kesin bulundu, ids: [ilk = seçilen / en yakın, …] }
function nyFind(n, o) {
  const u = o.u || (o.q != null ? "adet" : ""), ck = u + "|" + n; if (nyC.has(ck)) return nyC.get(ck);
  const db = getFoodDB(), ok = id => db[id] && !db[id]._lost, r = (hit, ids) => { const x = { hit, ids: [...new Set(ids.filter(ok))].slice(0, 3) }; x.hit = x.hit && x.ids.length > 0; nyC.set(ck, x); return x; };
  const fit = f => u === "g" ? isScalable(f) : u === "" ? true : !isScalable(f) ? u === "adet" || normSearch(f.unit) === u : u === "adet" ? !!naturalUnit(f) : nyPor(f, u) > 0;
  const key = nyKey(n), mine = state.foodPicks && Object.prototype.hasOwnProperty.call(state.foodPicks, key) ? state.foodPicks[key] : "";
  const own = Object.keys(state.customFoods || {}).filter(id => ok(id) && !isHiddenFood(db[id]) && normSearch(stripEmoji(db[id].name)).trim() === key);
  if (own.length) return r(true, own);
  const cooked = YZ_COOKED.test(normSearch(n));
  let m = nyMap(n);
  if (!m && cooked) {   // "ızgara somon": kelimenin yalnız pişmiş hâlleri
    const b = nyMap(key.replace(new RegExp(YZ_COOKED.source, "g"), " ").replace(/\s+/g, " ").trim()), l = (b || "").replace(/^[?!]/, "").split(" ").filter(id => ok(id) && (YZ_COOKED.test(normSearch(db[id].name)) || /^(tr_|r_)/.test(id)));
    if (l.length) m = l.join(" ");
  }
  if (m) {
    const ask = m[0] === "?", auto = m[0] === "!", ids = m.replace(/^[?!]/, "").split(" ").filter(ok), good = ids.filter(id => fit(db[id])), l = good.length && (auto || u === "g" || u === "olcek" || u === "dilim") ? good : ids;
    if (mine && ok(mine) && (fit(db[mine]) || !good.length)) return r(true, [mine, ...ids]);
    return r((u === "g" ? ids : l).length === 1 && !ask || auto, l);   // yalnız gramı tutuyor diye başka besin seçilmez ("200 g balık")
  }
  if (mine && ok(mine)) return r(true, [mine]);
  const al = yzFoodAlias(n, cooked).filter(ok), a1 = al.find(id => fit(db[id])) || al[0]; if (a1) return r(true, [a1]);
  const same = (nyNames().get(yzFoodCore(n)) || []).filter(id => !cooked || YZ_COOKED.test(normSearch(db[id].name))); if (same.length) return r(same.length === 1, same);
  if (/^(yemek|ogun|food|meal)$/.test(key)) return r(false, []);
  const w = key.split(" ").filter(x => x.length > 1), idx = w.length ? searchFoodsPass(Object.keys(db).filter(id => !isHiddenFood(db[id])), key, false) : [];
  const near = idx.filter(id => { const tk = normSearch(db[id].name + " " + foodNameL(db[id])).split(/[^\p{L}\p{N}%]+/u); return w.every(x => tk.some(y => y.startsWith(x) || curLang() === "en" && x.length > 3 && y + "s" === x || x.length > 4 && y.length > 3 && x.startsWith(y))); });
  if (near.length) return r(false, near);
  // yazım hatası: bilinen bir kelimeye tek harf uzaksa o sorulur
  if (key.length > 3) { const c = [...nyIdx.keys()].find(x => nyNear(x, key)); if (c) return r(false, nyIdx.get(c).replace(/^[?!]/, "").split(" ")); const a = nyAlias().find(x => nyNear(x[0], key)); if (a) return r(false, [a[1]]); }
  return r(false, []);
}
let nyNm = null, nyNmV = "";
function nyNames() {   // sade ad → görünen besinler (veritabanı ya da dil değişince yenilenir)
  const db = getFoodDB(), v = foodDbVer + curLang();
  if (!nyNm || nyNmV !== v) { nyNm = new Map(); nyNmV = v; Object.keys(db).forEach(id => { if (isHiddenFood(db[id])) return; new Set([yzFoodCore(db[id].name), yzFoodCore(foodNameL(db[id]))]).forEach(k => { if (k) nyNm.set(k, [...(nyNm.get(k) || []), id]); }); }); }
  return nyNm;
}
let nyAl = null;
function nyAlias() { return nyAl || (nyAl = Object.keys(YZ_FOODS).flatMap(id => YZ_FOODS[id].split("|").map(a => [normSearch(a), id]))); }
function nyNear(a, b) {   // tek harf ekleme, çıkarma, değiştirme ya da yan yana yer değiştirme
  if (Math.abs(a.length - b.length) > 1 || a === b || a[0] !== b[0]) return false;
  let i = 0; while (i < a.length && a[i] === b[i]) i++;
  const x = a.slice(i), y = b.slice(i);
  return x.slice(1) === y || x === y.slice(1) || x.slice(1) === y.slice(1) || x[0] === y[1] && x[1] === y[0] && x.slice(2) === y.slice(2);
}

// ---- Miktar
function nyPor(f, u) {   // porsiyon listesinden bir ölçünün gramı
  const rx = { dilim: /^dilim/, parca: /^parça/, porsiyon: /^porsiyon(?! \(ABD)/, yk: /^yemek kaşığı/, tk: /^tatlı kaşığı/, cup: /^cup/, kutu: /^kutu|^şişe/, paket: /^paket/, bardak: /^bardak/, adet: /^adet/ }[u];
  if (!rx || !Array.isArray(f.portions)) return 0;
  for (const p of f.portions) { const m = /^([\d.,/]+)\s+(.*)$/.exec(p[0]); if (m && rx.test(m[2])) { const n = num(m[1], 0); if (n > 0 && p[1] > 0) return p[1] / n; } }
  return 0;
}
// → { g, lab: düğmede yazan, src: "" | "def" | "last" } ; g = 0: miktar sorulur
function nyAmt(it, id, f) {
  const cap = v => { const g = round1(v); return g > 0 && g <= (isScalable(f) ? 5000 : 100) ? g : 0; }, mine = ny.amt.get(it.k + "|" + id);
  if (mine) return { g: mine, src: "" };
  const dflt = Object.prototype.hasOwnProperty.call(NY_DEF, id) ? NY_DEF[id] : num(f.def, 0) || (isScalable(f) ? 100 : 1), n = it.q, u = it.u, lab = it.qt;
  if (n == null) { const last = state.foodAmts && Object.prototype.hasOwnProperty.call(state.foodAmts, id) ? num(state.foodAmts[id], 0) : 0; return last > 0 ? { g: cap(last), src: "last" } : { g: cap(dflt), src: "def" }; }
  if (!isScalable(f)) {
    const fu = normSearch(f.unit);
    if ((!u || u === "adet") && fu === "dilim" && /ekmek|pizza/.test(normSearch(f.name))) return { g: 0 };   // "yarım ekmek", "1 pizza": dilim sayısı bilinmez
    if (!u || u === fu || u === "adet" || u === "parca" && fu === "adet" || u === "porsiyon" && fu === "kase" || u === "kase" && fu === "porsiyon") return { g: cap(n), src: "" };
    return u === "porsiyon" ? { g: cap(n * dflt), src: "def" } : { g: 0 };
  }
  if (u === "g") return { g: cap(n), src: "" };
  const drink = isDrinkFood(id, f) || /^(sut|ayran|kefir)\b/.test(normSearch(f.name)), big = drink || nyPor(f, "porsiyon") > 0 || dflt >= 150, por = nyPor(f, u);
  if (!u || u === "adet") {
    const nu = naturalUnit(f);
    if (nu && !/^(çubuk|stick)/.test(nu.label) && !/^1 çubuk/.test((f.portions[0] || [""])[0])) return { g: cap(n * nu.g), src: "", lab: fmtNum(n) + " " + unitL(n, "adet") };
    return big ? { g: cap(n * dflt), src: "def" } : { g: 0 };
  }
  if (por) return { g: cap(n * por), src: "", lab };
  if (u === "bardak") { const c = nyPor(f, "cup"); return drink ? { g: cap(n * 200), src: "", lab } : c ? { g: cap(n * c * 200 / 240), src: "", lab } : { g: 0 }; }
  if (u === "cb" && drink) return { g: cap(n * 100), src: "", lab };
  if (u === "cup" && drink) return { g: cap(n * 240), src: "", lab };
  if (u === "yk?" && nyPor(f, "yk")) return { g: cap(n * nyPor(f, "yk")), src: "def", lab };
  if (u === "ck" && nyPor(f, "tk")) return { g: cap(n * nyPor(f, "tk") / 2), src: "def", lab };
  if ((u === "porsiyon" || u === "kase") && dflt >= 50 || u === "fincan" && drink || u === "avuc" && dflt <= 40 || u === "olcek" && dflt <= 40 || u === "kutu" && f.unit === "ml") return { g: cap(n * dflt), src: "def" };
  return { g: 0 };
}
function nyRead() {
  const db = getFoodDB();
  ny.items = nyParse(ny.text).map(it => {
    const f = nyFind(it.n, it), has = ny.pick.has(it.k), id = has ? ny.pick.get(it.k) : f.hit && !ny.ask.has(it.k) ? f.ids[0] : null;   // null: soruluyor, "": eklenmeyecek
    const x = { ...it, ids: f.ids, id: ny.ask.has(it.k) ? null : id };
    if (x.id && db[x.id]) x.a = nyAmt(it, x.id, db[x.id]); else if (x.id) x.id = null;
    return x;
  });
}

// ---- Ekran
function nyOpen(text) {
  ny = { text: text || "", view: "type", items: [], pick: new Map(), amt: new Map(), ask: new Set(), meal: "" };
  nyC = new Map();
  yzIn2 = null;
  yzSheet(yzHead(t("Ne yedin?"), `<span id="nySub"></span>`) + `<textarea id="nyInp" class="yz-inp" rows="2" maxlength="600" autocapitalize="none" enterkeyhint="enter" placeholder="${t("2 yumurta, 1 dilim ekmek, 200 g yoğurt")}" aria-label="${t("Ne yedin?")}" oninput="nyType()" onfocus="nyView('type')">${esc(ny.text)}</textarea><div id="nyOut" aria-live="polite"></div>`, "");
  nyDraw();
  $("nyInp").focus();
}
function nyType() { ny.text = $("nyInp").value; nyGrow(); clearTimeout(nyT); nyT = setTimeout(() => { if (ny && $("nyInp") && ny.view === "type") nyDraw(); }, 260); nyGoBtn(); }
function nyGrow() { const e = $("nyInp"); e.style.height = "auto"; e.style.height = Math.min(170, Math.max(72, e.scrollHeight + 2)) + "px"; }
function nyGoBtn() { const b = $("yzGo"); if (b && ny.view === "type") b.disabled = !ny.text.trim(); }
function nyView(v) { if (!ny || ny.view === v) return; ny.view = v; nyDraw(); }
function nyCheck() {
  clearTimeout(nyT); ny.text = $("nyInp").value; nyRead();
  if (!ny.items.length) { toast(t("Yazdıklarında besin bulunamadı."), "error"); return; }
  $("nyInp").blur(); ny.view = "check"; nyDraw(); $("yzBody").scrollTop = 0;
}
function nyChip(x, last) {
  const need = x.id && !(x.a.g > 0), ok = x.id && !need, s = ok || x.id === "" ? x.raw : need ? t("{ad}: ne kadar?", { ad: x.n }) : x.ids.length ? t("{ad}: hangisi?", { ad: x.n }) : t("{ad}: listede yok", { ad: x.n });
  if (last && !x.id && !x.ids.length) return "";   // son kelime daha yazılıyor olabilir
  return `<span class="ny-chip${ok ? "" : " w"}">${svgI(ok ? "check" : "list", 15, ok ? 2.8 : 2.4)}<span class="min-w-0 [overflow-wrap:anywhere]">${esc(s)}</span></span>`;
}
function nyDraw() {
  if (!ny || !$("nyInp")) return;
  nyRead(); nyGrow();
  const db = getFoodDB(), typing = ny.view === "type", kc = (f, g) => fmtInt(kcalPerUnit(f) * g) + " kcal";
  $("nyOut").setAttribute("aria-live", typing ? "polite" : "off");   // önizlemede bütün liste yeniden okunmasın
  $("nySub").textContent = typing ? t("Yaz ya da klavyenin mikrofonuna söyle.") : t("Miktara dokunup değiştirebilirsin.");
  if (typing) {
    $("nyOut").innerHTML = ny.items.length ? `<div class="flex flex-wrap gap-2 pt-3 px-0.5">${ny.items.map((x, i) => nyChip(x, i === ny.items.length - 1 && !/[\s,.]$/.test(ny.text))).join("")}</div>` : "";
    if (!$("nyChk")) $("yzFoot").innerHTML = `<div id="nyChk"><button type="button" id="yzGo" onclick="nyCheck()" class="pg-btn w-full min-h-[52px] rounded-2xl text-[15px]">${t("Kontrol et")}</button></div>`;
    nyGoBtn(); return;
  }
  const ix = ny.items.map((x, i) => [x, i]), open = ix.filter(([x]) => x.id === null), rows = ix.filter(([x]) => x.id !== null), rank = x => x.id === "" ? 0 : !(x.a.g > 0) ? 1 : x.a.src ? 2 : 3;
  const two = i => `<div class="ny-2"><button type="button" onclick="nyList(${i})">${svgI("search", 17)}<span>${t("Listeden seç")}</span></button><button type="button" onclick="nyPick(${i}, '')">${svgI("x", 17, 2.2)}<span>${t("Bunu ekleme")}</span></button></div>`;
  const ask = ([x, i]) => { const h = esc(x.ids.length ? t("“{ad}” hangisi?", { ad: x.n }) : t("“{ad}” listede yok", { ad: x.n }));
    return `<div class="yz-warn space-y-2" data-ny-ask="${i}" role="group" aria-label="${h}"><div class="text-[14px] font-semibold yz-warn-t [overflow-wrap:anywhere]">${h}</div>${x.ids.map(id => { const a = nyAmt(x, id, db[id]); return `<button type="button" data-ny-o="${esc(id)}" onclick="nyPick(${i}, ${esc(JSON.stringify(id))})" class="yz-opt"><span class="yz-rd"></span><span class="flex-1 min-w-0">${esc(foodNameL(db[id]))}</span>${a.g > 0 ? `<span class="text-[12px] t-muted font-normal shrink-0">${fmtNum(a.g)} ${esc(unitL(a.g, db[id].unit))} · ${kc(db[id], a.g)}</span>` : ""}</button>`; }).join("")}${two(i)}</div>`; };
  const row = ([x, i]) => {
    if (x.id === "") return `<div class="yz-it"><button type="button" onclick="nyAgain(${i})" class="flex-1 min-w-0 min-h-[44px] text-left"><b class="t-muted">${esc(x.raw)}</b><small>${t("Eklenmeyecek")}</small></button></div>`;
    const f = db[x.id], a = x.a, unit = fmtNum(a.g) + " " + unitL(a.g, f.unit), nm = foodNameL(f), sub = a.g > 0 ? (a.lab ? esc(unit) + " · " : "") + kc(f, a.g) : "“" + esc(x.raw) + "”", w = a.src === "last" ? t("son kullandığın miktar") : a.src ? t("varsayılan miktar") : "";
    return `<div class="yz-it"><button type="button" data-ny-food="${i}" onclick="nyAgain(${i})" aria-label="${esc(t("{ad}: başka besin seç", { ad: nm }))}" class="flex-1 min-w-0 min-h-[44px] text-left"><b>${esc(nm)}</b><small>${sub}${w ? ` · <span class="yz-warn-t font-semibold whitespace-nowrap">${w}</span>` : ""}</small></button><button type="button" data-ny-amt="${i}" onclick="nyGram(${i})" aria-label="${esc(t("{ad} miktarı", { ad: nm }))}: ${esc(a.g > 0 ? a.lab || unit : t("Miktar yaz"))}" class="yz-g ny-g ${a.src || !(a.g > 0) ? "ny-def" : ""}">${a.g > 0 ? esc(a.lab || unit) : t("Miktar yaz")}</button></div>`; };
  rows.sort((a, b) => rank(a[0]) - rank(b[0]) || a[1] - b[1]);
  $("nyOut").innerHTML = `<div class="space-y-2 pt-2">${open.map(ask).join("")}${rows.length ? `<div class="yz-meal">${rows.map(row).join("")}</div>` : ""}</div>`;
  const its = nyItems(), s = nutritionTotals([{ items: its }]), meals = dayMeals(), m = meals.find(x => x.id === ny.meal);
  if (!m) ny.meal = "";
  $("yzFoot").innerHTML = `<label class="ny-sel"><span class="text-[14px] t-muted shrink-0">${t("Hangi öğüne?")}</span><span class="flex-1 min-w-0 text-right text-[15px] font-bold truncate">${esc(m ? m.title : t("Yeni öğün"))}</span><span class="t-muted">${svgI("chevD", 18)}</span>
      <select id="nyMeal" onchange="ny.meal = this.value; nyDraw()" aria-label="${t("Hangi öğüne?")}"><option value="">${t("Yeni öğün")}</option>${meals.map(x => `<option value="${esc(x.id)}" ${x.id === ny.meal ? "selected" : ""}>${esc(x.title)}</option>`).join("")}</select></label>
    <p class="text-[13px] t-muted px-1 pt-1.5 pb-2.5 leading-snug">${!m || m.done ? t("Yediğin sayılır, bugünün toplamına hemen eklenir.") : t("Öğünde \"Yedim\" deyince sayılır")}</p>
    <div class="flex items-center gap-3"><div class="flex-1 min-w-0 pl-1"><div class="whitespace-nowrap"><b id="nyKcal" class="t-display text-[28px] leading-none">${fmtInt(s.cal)}</b> <span class="text-[13px] t-muted">kcal</span></div><div class="text-[13px] font-semibold n-p mt-0.5 whitespace-nowrap">${t("{n} g protein", { n: Math.round(s.p) })}</div></div>
      <button type="button" id="yzGo" onclick="nyGo()" class="pg-btn min-h-[52px] rounded-2xl text-[15px] flex items-center justify-center gap-2 px-2" style="flex:1.5">${svgI("plus", 18, 2.4)}<span>${t("Ekle")}</span></button></div>`;
  $("yzGo").disabled = !its.length && !open.length && !rows.some(([x]) => x.id);
}
function nyItems() {   // aynı besin iki kez yazıldıysa tek kalem
  const db = getFoodDB(), out = [];
  ny.items.forEach(x => { if (!x.id || !(x.a.g > 0)) return; const o = out.find(y => y.foodId === x.id), r = rawFromEff(db[x.id], x.a.g); if (o) o.amount = round1(o.amount + r); else out.push({ foodId: x.id, amount: r }); });
  return out;
}
function nyPick(i, id) { const x = ny.items[i]; if (!x) return; ny.pick.set(x.k, id); ny.ask.delete(x.k); nyDraw(); nyNext(); }
// Seçimden sonra odak: sıradaki soru, yoksa başlık (VoiceOver yerini kaybetmesin)
function nyNext() { const e = document.querySelector("#nyOut [data-ny-ask] button") || $("yzTitle"); if (!e) return; if (e.id) e.tabIndex = -1; e.focus({ preventScroll: true }); }
function nyAgain(i) {
  const x = ny.items[i]; if (!x) return;
  if (x.id && x.ids.length === 1 && x.ids[0] === x.id) { nyList(i); return; }   // başka öneri yok: doğrudan liste
  ny.pick.delete(x.k); ny.ask.add(x.k); nyDraw(); nyShow(`[data-ny-ask="${i}"]`);
}
function nyList(i) {
  const v = ny, x = ny.items[i]; if (!x) return;
  yzFoodPicker(() => true, (id, f) => { const a = nyAmt(x, id, f); return a.g > 0 ? `${fmtNum(a.g)} ${unitL(a.g, f.unit)} · ${fmtInt(kcalPerUnit(f) * a.g)} kcal` : ""; }, it => { if (ny === v) nyPick(i, it.id); });
}
async function nyGram(i) {
  const v = ny, x = v.items[i], f = x && x.id && getFoodDB()[x.id]; if (!f) return;
  const a = await askText(foodNameL(f), x.a.g > 0 ? fmtNum(x.a.g) : "", "", t("“{ad}” · {birim} olarak yaz", { ad: x.raw, birim: unitL(2, f.unit) }), t("Tamam"), true);
  if (ny !== v || a == null) return;
  const n = num(a, 0), max = isScalable(f) ? 5000 : 100;
  if (n > 0) v.amt.set(x.k + "|" + x.id, Math.min(max, round1(n))); else toast(t("Miktar 0'dan büyük olmalı."), "error");
  nyDraw();
}
function nyShow(sel) { const e = document.querySelector("#yzBody " + sel), b = $("yzBody"); if (e) b.scrollTo({ top: b.scrollTop + e.getBoundingClientRect().top - b.getBoundingClientRect().top - 8, behavior: animOK() ? "smooth" : "auto" }); }
function nyGo() {
  if (!ny || ny.view !== "check") return;
  if (ny.items.some(x => x.id === null)) { nyShow("[data-ny-ask]"); toast(t("Önce sarı kutuda seçim yap.")); return; }
  if (ny.items.some(x => x.id && !(x.a.g > 0))) { nyShow(".ny-def"); toast(t("Önce miktarı eksik olan besinin miktarını yaz.")); return; }
  const v = ny, items = nyItems(); if (!items.length) return;
  ny = null; closeModal("yzModal"); snapshot();
  // seçimler hatırlanır: "peynir" bir daha sorulmaz (yine değiştirilebilir)
  const fp = state.foodPicks || (state.foodPicks = {});
  v.items.forEach(x => { if (x.id && v.pick.has(x.k)) { const k = nyKey(x.n); if (k && k !== "__proto__") { delete fp[k]; fp[k] = x.id; } } });
  Object.keys(fp).slice(0, -200).forEach(k => delete fp[k]);
  const c = ensureDayCopy(), kcal = fmtInt(nutritionTotals([{ items }]).cal);
  let m = v.meal && c.find(x => x.id === v.meal);
  if (m) items.forEach(it => { const o = m.items.find(y => y.foodId === it.foodId); if (o) o.amount = round1(o.amount + it.amount); else m.items.push(it); });
  else {
    const ad = t("Ek öğün|cümle"), n = c.filter(x => x.title === ad || String(x.title).startsWith(ad + " ")).length;
    m = { id: "meal_yd" + Date.now().toString(36), title: ad + (n ? " " + (n + 1) : ""), targetNote: "", done: true, items }; c.push(m);
  }
  state.recentFoods = [...new Set([...items.map(x => x.foodId), ...state.recentFoods])].slice(0, 8);
  state.nutriView = "today"; renderAll();
  offerUndo(t("{m}: {k} kcal eklendi", { m: m.title, k: kcal }), null, eatHint(m));
  const at = dayMeals().findIndex(x => x.id === m.id);
  setTimeout(() => { const el = document.querySelector(`#nvToday [data-meal-card="${at}"], #nvToday [data-today-meal="${at}"]`); if (el) el.scrollIntoView({ behavior: animOK() ? "smooth" : "auto", block: "center" }); }, 60);
}
function nyPicksClean(s) {   // normalizeState
  const o = {}; if (isObj(s.foodPicks)) Object.keys(s.foodPicks).slice(-200).forEach(k => { const v = s.foodPicks[k]; if (k && k !== "__proto__" && k.length <= 60 && typeof v === "string" && v && v.length < 80) o[k] = v; });
  s.foodPicks = o;
}
