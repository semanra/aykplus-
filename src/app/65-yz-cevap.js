// ============================================================================
// v101 — YAPAY ZEKÂDAN GELEN CEVAP: oku → önizle → onayla ekle (program, öğün, esneme rutini). Sorular: 64-yapay-zeka.js.
// Yapıştırılan metin güvenilmez veridir: yalnız "ad | miktar" satırları okunur, sayılar sınırlanır, ekranda esc().
// Ad kütüphaneyle birebir aynı değilse uygulama kendisi karar vermez, "hangisi?" diye sorar (en yakını işaretli gelir).
// Program: aynı günün hareketi korunur (kilo, kademe, dinlenme, ekipman); yalnız set / hedef değişir. Değişmeden önceki program
// state.oldPrograms'ta saklanır (en çok 3) → Programım'ın sonundan geri gelir. Besinde sohbetin kalorisi ALINMAZ.
// ============================================================================
const YZ_MAX = 60000, YZ_TYPES = { program: "prog", ogun: "meal", meal: "meal", menu: "menu", rutin: "rut", routine: "rut" };
let yzIn2 = null;   // önizlenen cevap: { type, … }

// ---- Okuma
function yzCleanLine(s) { return progText(s.replace(/(\S)\t+(?=\S)/g, "$1 | "), 300).replace(/[*_`]{1,3}/g, "").replace(/^\s*(?:[-•–·]|\d+[.)](?=\s+\S.*(?:\||\d\s*[x×]|\d\s*sets?\b)))\s*/i, "").replace(/^\|\s*|\s*\|$/g, "").trim(); }
// "|" yazılmamış satır: "Bench Press: 3x8", "Muz — 120 g" → "Bench Press | 3x8"
const YZ_LOOSE = {
  prog: /^(.{2,90}?)\s*(?:[:–—]|\s-\s)\s*((?:\d{1,2}\s*(?:[x×]|sets?\b)|\d+\s*(?:dk|dakika|min|sn|saniye|sec)).*)$/i,
  meal: /^(.{2,90}?)\s*(?:[:–—]|\s-\s)\s*(\d[\d.,]*\s*(?:g|gr|gram|grams|ml|adet|dilim|pcs|pieces?|slices?)\b.*)$/i
};
function yzLoose(s, type) {
  const m = (type === "meal" || type === "menu" ? YZ_LOOSE.meal : YZ_LOOSE.prog).exec(s);
  return !m || /^#|^(?:toplam|total|protein|karb|carb|yağ\b|fat\b|kalori|calorie|not\b|note)/i.test(m[1]) || yzDayNo(m[1]) ? s : m[1] + " | " + m[2];
}
function yzParse(text, want) {
  const raw = String(text || "").slice(0, YZ_MAX).split(/\r?\n/), L = raw.map(yzCleanLine);
  // Başlık en az bir geçerli satırla birlikte aranır; sohbet örnek biçimi tekrar ettiyse SON başlık geçerlidir
  let type = "", title = "", at = -1;
  L.forEach((s, i) => { const m = /^#*\s*AYK\s*\+?\s+(PROGRAM|ÖĞÜN|OGUN|MEAL|MEN[ÜU]|RUTİN|RUTIN|ROUTINE)\w*\s*(?:[:–-]\s*(.*))?$/i.exec(s); if (m && L.slice(i + 1, i + 6).some(x => yzLoose(x, YZ_TYPES[normSearch(m[1])]).includes("|"))) { type = YZ_TYPES[normSearch(m[1])] || ""; title = (m[2] || "").trim(); at = i; } });
  if (at < 0) { if (L.filter(s => s.includes("|")).length < 2) return null; type = want; }
  if (!type) return null;
  const days = []; let cur = null, cut = String(text || "").length > YZ_MAX;
  for (let i = at + 1; i < L.length; i++) {
    if (/^\s*```/.test(raw[i]) && at >= 0 && cur) break;   // kod kutusu bitti
    const s = at >= 0 && !L[i].includes("|") ? yzLoose(L[i], type) : L[i];
    if (!s || /^[\s|:–-]+$/.test(s)) continue;
    if (!s.includes("|")) {
      const d = /^#+\s*(.+)$/.exec(s) || /^((?:\d+\.\s*g[üu]n|g[üu]n\s*\d+|day\s*\d+)\b.*)$/i.exec(s);
      if (d) { cur = { name: d[1].replace(/:$/, "").trim().slice(0, 60), rows: [] }; days.push(cur); }
      continue;
    }
    const f = s.split("|").map(x => x.trim()).filter(Boolean);
    if (f.length < 2 || !/\d/.test(f.slice(1).join(" ")) || !/\p{L}/u.test(f[0])) continue;   // tablo başlığı ("Hareket | Set | Tekrar")
    if (at < 0 && type !== "meal") { const p = yzSpec(f.slice(1).join(" | ")); if (!(p.s > 0 || p.min > 0 || p.sec > 0)) continue; }   // başlıksız metin: sıradan bir tablo program sayılmaz
    if (!cur) { cur = { name: "", rows: [] }; days.push(cur); }
    if (cur.rows.length < PROG_MAX_EX) cur.rows.push({ n: f[0].replace(/^#+\s*/, "").slice(0, 100), f: f.slice(1).join(" | ") }); else cut = true;
  }
  const all = days.filter(d => d.rows.length), ok = all.slice(0, PROG_MAX_DAYS); if (ok.length < all.length) cut = true;
  const menu = type === "menu"; if (menu) type = "meal";
  return ok.length ? { type, menu, cut, title: title.slice(0, 40), days: ok } : null;
}
function yzNum(re, s) { const m = re.exec(s); return m ? num(m[1], NaN) : NaN; }
// "3 set | 6–10 tekrar", "3x8-12", "4 | 45 sn", "20 dk | 3 km" → { s, sec, min, km, t }
function yzSpec(f) {
  const o = {}, x = f.replace(/[×х]/g, "x"), sx = /(\d{1,2})\s*(?:x|sets?\s*(?:of|x)?)\s*(\d[^|]*)/i.exec(x);
  o.min = yzNum(/([\d.,]+)\s*(?:dk|dakika|min)/i, x); o.km = yzNum(/([\d.,]+)\s*km/i, x); o.sec = yzNum(/(\d+)\s*(?:sn|saniye|seconds?|secs?|s)\b/i, x);
  if (sx) { o.s = +sx[1]; o.t = sx[2]; }
  else { const p = x.split("|").map(s => s.trim()), si = p.findIndex(s => /^\d{1,2}\s*(?:sets?)?$/i.test(s)); if (si >= 0) { o.s = parseInt(p[si], 10); o.t = p.filter((s, i) => i !== si).find(s => /\d|amrap|max/i.test(s) && !/kg|lb|rpe|rir|dinlen|rest/i.test(s)); } else o.t = p.find(s => /^\d[\d\s–-]*(?:tekrar|reps?)\b/i.test(s)); }
  o.t = progTarget(String(o.t || "").replace(/\s*\d+\s*(?:sn|saniye|seconds?|secs?|s)\b.*$/i, ""));   // süre, tekrar hedefi değildir
  o.side = /iki taraf|her taraf|each side|both sides|per side|her iki/i.test(x);
  return o;
}

// ---- Ad eşleştirme
const YZ_SYN = { cekic: "hammer", halter: "barbell", dambil: "dumbbell", dumbell: "dumbbell", db: "dumbbell", bb: "barbell", makine: "machine", makinesi: "machine", makinede: "machine", kablo: "cable", kabloda: "cable", ters: "reverse", omuz: "shoulder", gogus: "chest", sirt: "back", bacak: "leg", egimli: "incline", oturarak: "seated", ayakta: "standing", barfiks: "pull-up", pullup: "pull-up", pullups: "pull-up", sinav: "push-up", pushup: "push-up", pushups: "push-up", mekik: "crunch", germe: "stretch", esneme: "stretch", esnetme: "stretch", boyun: "neck", bilek: "wrist", kalca: "hip" };
function yzTok(s) { return normSearch(s).replace(/pull[ -]ups?/g, "pull-up").replace(/push[ -]ups?/g, "push-up").replace(/chin[ -]ups?/g, "chin-up").split(/[^\p{L}\p{N}-]+/u).filter(x => x && x !== "-").map(x => { const y = YZ_SYN[x] || x; return y.length > 4 && y.endsWith("s") && !y.endsWith("ss") ? y.slice(0, -1) : y; }); }
function yzCore(s) { return yzTok(String(s).replace(/\([^)]*\)?/g, " ")).sort().join(" "); }
// list: [{ id, names: [ad, öbür dildeki ad] }] → { id } (kesin) | { opts: [id, …] } (sor)
function yzMatch(name, list) {
  const k = exKey(name), c = yzCore(name), part = n => String(n).split(/\s\/\s/), pr = yzTok((String(name).match(/\([^)]*\)?/g) || []).join(" "));
  const fit = x => !pr.length || x.names.some(n => { const w = yzTok(n); return pr.every(a => w.includes(a)); });   // "(Single Leg)" gibi ayrıntı adda yoksa kendisi karar vermez, sorar
  const exact = list.find(x => x.names.some(n => exKey(n) === k)) || (c && (list.find(x => x.names.some(n => yzCore(n) === c) && fit(x)) || list.find(x => x.names.some(n => part(n).length > 1 && part(n).some(y => yzCore(y) === c)) && fit(x))));
  if (exact) return { id: exact.id };
  const q = [...new Set(yzTok(name))], hit = (a, b) => a === b ? 1 : a.length > 3 && b.length > 3 && (a.startsWith(b) || b.startsWith(a) || editDist(a, b) <= 1) ? 0.8 : 0;
  const sc = list.map((x, i) => [x.id, Math.max(...x.names.map(n => { const w = [...new Set(yzTok(n))], main = new Set(yzTok(n.replace(/\([^)]*\)?/g, " "))); const h = q.reduce((s, a) => s + Math.max(0, ...w.map(b => hit(a, b))), 0); return 2 * h / (q.length + Math.max(main.size, h)); })), i]).filter(x => x[1] >= 0.34).sort((a, b) => b[1] - a[1] || a[2] - b[2]);
  return { opts: sc.slice(0, 2).map(x => x[0]) };
}
function yzExList() {
  const seen = new Set(), out = [];
  [...state.workoutDays.flatMap(d => d.exercises.map(e => e.name)), ...libAllNames(), ...libUserExtras().map(x => x.name)].forEach(n => { const k = exKey(n); if (k && !seen.has(k)) { seen.add(k); out.push({ id: n, names: [n, exNameL(n)] }); } });
  return out;
}
const YZ_COOKED = /\b(haslan\w*|pismis|izgara\w*|kavrulmus|kizar\w*|firin\w*|buharda|cooked|boiled|grilled|baked|roasted|fried|steamed)\b/;   // pişmiş gram çiğ besine kendiliğinden bağlanmaz
// Sohbetlerin en sık yazdığı besin adları (TR + EN) → uygulamadaki karşılığı. Çiğ / kuru ölçü varsayılır; soruda da çiğ gram istenir.
// Aynı ad iki satırdaysa birimi tutan seçilir (yumurta: gram ve adet). Besin kimlikleri değişmez.
const YZ_FOODS = {
  u171287: "yumurta|bütün yumurta|tam yumurta|egg|eggs|whole egg|whole eggs|large egg|large eggs",
  tam_yumurta: "yumurta|bütün yumurta|tam yumurta|egg|eggs|whole egg|whole eggs|large egg|large eggs",
  u172183: "yumurta akı|yumurta beyazı|egg white|egg whites",
  yumurta_beyazi: "yumurta akı|yumurta beyazı|egg white|egg whites",
  u171077: "tavuk göğsü|tavuk göğüs|derisiz tavuk göğsü|tavuk göğsü derisiz|kemiksiz tavuk göğsü|tavuk göğüs eti|chicken breast|skinless chicken breast|boneless skinless chicken breast|boneless chicken breast|chicken breast fillet",
  u173627: "tavuk but|derisiz tavuk but|kemiksiz tavuk but|chicken thigh|chicken thighs|skinless chicken thigh|boneless skinless chicken thigh",
  u174515: "hindi göğsü|hindi göğüs|hindi eti|turkey breast|skinless turkey breast",
  hindi_fume: "hindi füme|füme hindi|smoked turkey",
  dana_kiyma: "yağsız dana kıyma|yağsız kıyma|az yağlı dana kıyma|az yağlı kıyma|lean ground beef|lean beef mince|extra lean ground beef",
  u173402: "dana antrikot|antrikot|ribeye|ribeye steak|rib eye steak",
  u171206: "dana kuşbaşı|kuşbaşı|dana kuşbaşı et|beef cubes|stewing beef",
  u173988: "dana bonfile|bonfile|beef tenderloin",
  u175167: "somon|somon fileto|somon balığı|salmon|salmon fillet|atlantic salmon",
  u173709: "ton balığı|ton balığı konservesi|konserve ton balığı|suda ton balığı|light ton balığı|ton balığı suda|tuna|canned tuna|canned tuna in water|tuna in water",
  u175142: "levrek|levrek fileto|sea bass",
  u174182: "hamsi|anchovy|anchovies",
  u175119: "uskumru|mackerel",
  u175179: "karides|shrimp|prawns",
  pirinc: "pirinç|beyaz pirinç|baldo pirinç|yasemin pirinç|rice|white rice|jasmine rice",
  basmati: "basmati pirinç|basmati|basmati rice",
  u169703: "esmer pirinç|kepekli pirinç|brown rice",
  bulgur: "bulgur|pilavlık bulgur|bulgur wheat",
  u169736: "makarna|spagetti|penne|pasta|spaghetti|dry pasta",
  makarna_tam: "tam buğday makarna|tam buğdaylı makarna|kepekli makarna|whole wheat pasta|wholewheat pasta|whole grain pasta",
  u173904: "yulaf|yulaf ezmesi|oats|rolled oats|oatmeal|old fashioned oats",
  u168874: "kinoa|quinoa",
  u174284: "kırmızı mercimek|red lentils|red lentil",
  u172420: "yeşil mercimek|green lentils|green lentil",
  u173756: "kuru nohut|dry chickpeas|dried chickpeas",
  u173800: "konserve nohut|canned chickpeas",
  u175202: "kuru fasulye|dry white beans",
  u170026: "patates|potato|potatoes",
  u168482: "tatlı patates|sweet potato|sweet potatoes",
  u172688: "tam buğday ekmeği|tam buğday ekmek|tam buğdaylı ekmek|whole wheat bread|wholewheat bread|whole grain bread",
  tam_bugday_ekmek: "tam buğday ekmeği|tam buğday ekmek|tam buğdaylı ekmek|ekşi mayalı ekmek|whole wheat bread|wholewheat bread|whole grain bread|sourdough bread",
  u174924: "beyaz ekmek|white bread",
  tr_beyaz_ekmek: "beyaz ekmek|ekmek|white bread|bread",
  u172684: "çavdar ekmeği|rye bread",
  lavas: "lavaş|tam buğday lavaş|lavash",
  u171267: "yarım yağlı süt|semi skimmed milk|2% milk|reduced fat milk",
  u171265: "süt|tam yağlı süt|inek sütü|milk|whole milk|full fat milk",
  u171269: "yağsız süt|skim milk|skimmed milk|nonfat milk",
  u171284: "yoğurt|tam yağlı yoğurt|sade yoğurt|ev yoğurdu|yogurt|yoghurt|plain yogurt|whole milk yogurt",
  u170886: "yarım yağlı yoğurt|az yağlı yoğurt|light yoğurt|low fat yogurt",
  u170903: "süzme yoğurt|yunan yoğurdu|az yağlı süzme yoğurt|greek yogurt|greek yoghurt|low fat greek yogurt",
  u170894: "yağsız süzme yoğurt|nonfat greek yogurt|fat free greek yogurt|0% greek yogurt",
  kefir: "kefir|sade kefir|plain kefir",
  lor_peyniri: "lor|lor peyniri|curd cheese",
  u172179: "cottage peyniri|cottage cheese",
  tr_beyaz_peynir: "beyaz peynir|tam yağlı beyaz peynir|white cheese|turkish white cheese",
  u173420: "feta|feta peyniri|feta cheese",
  tr_kasar: "kaşar|kaşar peyniri|taze kaşar|taze kaşar peyniri|kashar cheese",
  u170845: "mozzarella|mozzarella peyniri|mozzarella cheese",
  u173414: "cheddar|cheddar peyniri|çedar peyniri|cheddar cheese",
  u173418: "krem peynir|cream cheese",
  u173430: "tereyağı|tuzsuz tereyağı|butter|unsalted butter",
  u171413: "zeytinyağı|sızma zeytinyağı|natürel sızma zeytinyağı|olive oil|extra virgin olive oil",
  zeytin: "zeytin|siyah zeytin|yeşil zeytin|olives|olive",
  u169096: "yeşil zeytin|green olives",
  u169094: "siyah zeytin|black olives",
  u170567: "badem|almonds|almond|raw almonds",
  u170187: "ceviz|ceviz içi|walnuts|walnut",
  u170581: "fındık|fındık içi|hazelnuts|hazelnut",
  u170162: "kaju|cashews|cashew|cashew nuts",
  u170184: "antep fıstığı|pistachios|pistachio",
  u172430: "yer fıstığı|peanuts|peanut",
  u172470: "fıstık ezmesi|şekersiz fıstık ezmesi|yer fıstığı ezmesi|peanut butter|natural peanut butter|unsweetened peanut butter",
  u170554: "chia|chia tohumu|chia seeds|chia seed",
  u169414: "keten tohumu|flaxseed|flax seeds|flaxseeds",
  u170556: "kabak çekirdeği|kabak çekirdeği içi|pumpkin seeds",
  u170562: "ay çekirdeği içi|ayçekirdeği içi|sunflower seeds",
  u173944: "muz|banana|bananas|ripe banana",
  muz: "muz|orta boy muz|banana|bananas|medium banana",
  u171688: "elma|apple|apples",
  yesil_elma: "elma|yeşil elma|apple|apples|green apple",
  u169097: "portakal|orange|oranges",
  u169105: "mandalina|mandarin|tangerine",
  u167762: "çilek|taze çilek|strawberries|strawberry",
  u171711: "yaban mersini|blueberries|blueberry",
  u167755: "ahududu|raspberries",
  u173946: "böğürtlen|blackberries",
  u174683: "üzüm|grapes",
  u167765: "karpuz|watermelon",
  u168153: "kivi|kiwi|kiwifruit",
  u169118: "armut|pear|pears",
  u169124: "ananas|pineapple",
  u169134: "nar|pomegranate",
  u171719: "kiraz|cherries",
  u171697: "kayısı|apricot|apricots",
  u173941: "kuru kayısı|dried apricots",
  u168165: "kuru üzüm|raisins",
  u173033: "greyfurt|grapefruit",
  u171705: "avokado|avocado",
  u168191: "hurma|medjool hurma|dates|medjool dates",
  u170457: "domates|cherry domates|çeri domates|tomato|tomatoes|cherry tomatoes",
  u168409: "salatalık|cucumber|cucumbers",
  u170000: "soğan|kuru soğan|onion|onions",
  u169230: "sarımsak|garlic",
  u169247: "marul|lettuce|romaine lettuce",
  u169387: "roka|arugula|rocket",
  u168462: "ıspanak|spinach|baby spinach",
  u170379: "brokoli|broccoli",
  u169986: "karnabahar|cauliflower",
  u170393: "havuç|carrot|carrots",
  u169291: "kabak|zucchini|courgette",
  u169228: "patlıcan|eggplant|aubergine",
  u169251: "mantar|kültür mantarı|mushroom|mushrooms|white mushrooms",
  u169961: "taze fasulye|yeşil fasulye|green beans",
  u170419: "bezelye|peas|green peas",
  u168389: "kuşkonmaz|asparagus",
  u169145: "pancar|beetroot|beets",
  u170108: "kırmızı biber|kapya biber|kırmızı dolmalık biber|red bell pepper",
  u170427: "yeşil biber|dolmalık biber|yeşil dolmalık biber|green bell pepper",
  u169214: "mısır konservesi|konserve mısır|canned corn|sweet corn",
  u167746: "limon|lemon",
  u167747: "limon suyu|lemon juice",
  u169640: "bal|honey",
  u168604: "tahin|tahini",
  u169593: "kakao|kakao tozu|cocoa powder|cocoa",
  u170273: "bitter çikolata|dark chocolate",
  u173180: "whey|whey protein|protein tozu|whey protein tozu|whey protein powder|protein powder",
  whey_shake: "whey|whey protein|protein tozu|whey protein tozu|whey protein powder|protein powder",
  pirinc_patlagi: "pirinç patlağı|rice cake|rice cakes",
  u172475: "tofu|firm tofu",
  u174832: "badem sütü|şekersiz badem sütü|almond milk|unsweetened almond milk",
  u169715: "irmik|semolina",
};
const YZ_FOODS_COOKED = {
  tavuk_gogsu_pismis: "tavuk göğsü|tavuk göğüs|chicken breast|skinless chicken breast",
  u173424: "yumurta|egg|eggs",
  tam_yumurta: "yumurta|egg|eggs",
};   // adında "haşlanmış / ızgara" geçenler
let yzFoodIdx = null;
function yzFoodCore(s) { return normSearch(String(s).replace(/\([^)]*\)?/g, " ")).replace(YZ_FOOD_SKIP, " ").split(/[^\p{L}\p{N}%]+/u).filter(Boolean).sort().join(" "); }
function yzFoodAlias(name, cooked) {
  if (!yzFoodIdx) yzFoodIdx = [YZ_FOODS, YZ_FOODS_COOKED].map(o => { const m = new Map(); Object.keys(o).forEach(id => o[id].split("|").forEach(a => { const k = yzFoodCore(a); m.set(k, [...(m.get(k) || []), id]); })); return m; });
  return yzFoodIdx[cooked ? 1 : 0].get(yzFoodCore(name)) || [];
}
const YZ_FOOD_SKIP = /\b(cig|taze|haslanmis|izgara|pismis|raw|fresh|cooked|boiled|grilled)\b/g;
// "(Zero Sugar)", "(yağsız)", "(konserve)" anlamı değiştirir: parantez atılmaz, adın parçası olur
const YZ_VARIANT = /zero|light|diet|diyet|sekersiz|sugar|yagsiz|yagli|fat|skim|whole|derili|skin on|konserve|canned|kuru|dried|dry|kavrulmus|roasted|dondurulmus|frozen/;
function yzFoodMatch(name, unitOk) {
  name = String(name).replace(/\(([^)]*)\)?/g, (m, a) => YZ_VARIANT.test(normSearch(a)) ? " " + a + " " : m);
  const db = getFoodDB(), ids = Object.keys(db).filter(id => !isHiddenFood(db[id]) && unitOk(db[id])), idSet = new Set(ids), core = yzFoodCore, cooked = YZ_COOKED.test(normSearch(name));
  const k = exKey(name), c = core(name), used = new Set(frequentFoodsCached(40)), refs = foodRefIds(), same = Object.keys(db).filter(id => (idSet.has(id) || refs.has(id) && !db[id]._lost && unitOk(db[id])) && (exKey(db[id].name) === k || exKey(foodNameL(db[id])) === k));
  if (same.length) return { id: same.find(id => used.has(id)) || same[0] };
  const al = yzFoodAlias(name, cooked).find(id => db[id] && !db[id]._lost && unitOk(db[id]));
  if (al) return { id: al };
  const cs = c ? ids.filter(id => core(db[id].name) === c || core(foodNameL(db[id])) === c) : [];
  if (cs.length === 1 && (!cooked || YZ_COOKED.test(normSearch(db[cs[0]].name)))) return { id: cs[0] };
  const q = normSearch(name.replace(/\([^)]*\)?/g, " ")).replace(YZ_FOOD_SKIP, " ").replace(/[^\p{L}\p{N}]+/gu, " ").trim(), w = q.split(" ").filter(x => x.length > 1);
  let r = cooked ? searchFoods(ids, normSearch(name)) : [];
  r.push(...cs);
  if (q) r.push(...searchFoods(ids, q));
  if (r.length < 2) w.slice().sort((a, b) => b.length - a.length).forEach((x, i) => { if (r.length < 2 && w.length > 1) { const rest = w.filter(y => y !== w[w.length - 1 - i]).join(" "); if (rest) r.push(...searchFoods(ids, rest)); } });
  return { opts: [...new Set(r)].slice(0, 2) };
}

// ---- Yapıştırma penceresi
function yzPasteSheet(hand) {
  if (!yz) yz = { tab: state.activeTab, q: "", on: new Set() };
  yz.hand = !!hand;
  const st = (n, a) => `<div class="flex items-center gap-3 min-h-[44px]"><span class="t-display text-[22px] w-6 shrink-0 text-center yz-n2">${n}</span><span class="text-[15px] leading-snug">${a}</span></div>`;
  yzSheet(yzHead(t("Cevabı yapıştır"), t("Yalnız AYK+ metni okunur, sohbetin kalanı alınmaz."), `yzOpen('${yz.tab}')`) + (hand
    ? `<textarea id="yzInp" class="yz-inp" rows="7" autocapitalize="none" autocorrect="off" spellcheck="false" placeholder="${t("Buraya basılı tut ve Yapıştır'ı seç")}" aria-label="${t("Yapay zekânın cevabı")}"></textarea>`
    : `<div class="px-1 pb-2">${st(1, t("Sohbette AYK+ metnini kopyala."))}${st(2, t("Buraya dön, Yapıştır'a bas."))}${st(3, t("Önizlemeye bak, istersen ekle."))}</div>`),
    (hand ? "" : yzNote(t("iPhone yapıştırmak için izin sorabilir."))) + yzBtns(t("Vazgeç"), "closeModal('yzModal')", hand ? t("Devam et") : t("Yapıştır"), hand ? "yzTake($('yzInp').value)" : "yzPaste()", hand ? "check" : "clip"));
}
async function yzPaste() {
  const ui = yz; let s = null;
  try { s = await navigator.clipboard.readText(); } catch (e) { s = null; }
  if (yz !== ui || $("yzModal").classList.contains("hidden")) return;   // beklerken kapatıldı
  if (s === null) { yzPasteSheet(true); $("yzInp").focus(); return; }   // izin verilmedi ya da desteklenmiyor: elle yapıştırma
  yzTake(s);
}
function yzTake(s) {
  const want = { gym: "prog", nutrition: "meal", mobility: "rut" }[yz.tab] || "", r = yzParse(s, want);
  if (!r) { uiAlert(t("AYK+ metni bulunamadı"), String(s || "").trim() ? t("Sohbette kod kutusundaki AYK+ metnini kopyalayıp yeniden dene. Yoksa yapay zekâya \"AYK+ biçiminde yaz\" de.") : t("Panoda metin yok. Önce sohbetteki AYK+ metnini kopyala.")); return; }
  const tab = { prog: "gym", meal: "nutrition", rut: "mobility" }[r.type];
  if (state.activeTab !== tab) { closeModal("yzModal"); switchTab(tab); }   // pencerenin rengi sekmeden gelir
  yz.tab = tab;
  if (r.type === "prog") yzProgLoad(r); else if (r.type === "meal") yzMealLoad(r); else yzRutLoad(r);
  if (r.cut && yzIn2) toast(t("Cevap çok uzun, sonu alınmadı."), "error");
}
// "… hangisi?" kutusu. x: { n, opts, pick, own }; pick: seçilen kimlik ("" = kendi yazdığı gibi / ekleme)
function yzPickHtml(x, i, label, sub, none, all) {
  const on = id => !x.fresh && x.pick === id;   // fresh: daha seçilmedi (besinde hazır seçim yok, yanlış kalori kaydedilmesin)
  const o = (id, ad, alt) => `<button type="button" role="radio" aria-checked="${on(id)}" data-yz-o="${i}-${esc(id)}" onclick="yzPick(${i}, ${esc(JSON.stringify(id))})" class="yz-opt"><span class="yz-rd ${on(id) ? "on" : ""}"></span><span class="flex-1 min-w-0">${esc(ad)}</span>${alt ? `<span class="text-[12px] t-muted font-normal shrink-0">${alt}</span>` : ""}</button>`;
  return `<div class="yz-warn space-y-2" data-yz-ask="${i}" role="radiogroup" aria-label="${esc(t("“{ad}” hangisi?", { ad: x.n }))}"><div class="text-[14px] font-semibold yz-warn-t">${esc(t("“{ad}” hangisi?", { ad: x.n }))}</div>${x.opts.map(id => o(id, label(id), sub(id))).join("")}${o("", none, "")}
    <button type="button" onclick="yzPickAll(${i})" class="yz-opt"><span class="t-muted">${svgI("search", 20)}</span><span class="flex-1">${all}</span><span class="t-dim">${svgI("chevR", 18)}</span></button></div>`;
}
function yzPick(i, id) { const x = yzIn2 && yzIn2.asks[i]; if (!x) return; x.pick = id; x.sel = true; x.fresh = false; yzIn2.draw(true); }
function yzPickAll(i) {
  const v = yzIn2, x = v && v.asks[i]; if (!x) return;
  const done = it => { if (yzIn2 !== v) return; if (!x.opts.includes(it.id)) x.opts = [it.id, ...x.opts].slice(0, 3); x.pick = it.id; x.sel = true; x.fresh = false; v.draw(true); };
  if (v.type === "prog") openPicker(t("Hareket Kütüphanesi"), exPickerGroups(), done);
  else if (v.type === "rut") openPicker(t("Hareket seç"), [...MOB_REGION_KEYS, ""].map(k => ({ label: mobRegionL(k) || t("Diğer (bilek, ön kol)"), short: mobRegionL(k) || t("Diğer"), items: mobLibAll().filter(m => m.region === k).map(m => ({ id: m.m.name, label: mobNameL(m.m.name), img: m.m.name })) })).filter(g => g.items.length), done);
  else yzFoodPicker(x.unitOk, (id, f) => `${fmtInt(kcalPerUnit(f) * x.g)} kcal`, done);
}
function yzFoodPicker(unitOk, sub, done) {
  const db = getFoodDB(), cats = new Map();
  Object.keys(db).forEach(id => { const f = db[id]; if (isHiddenFood(f) || !unitOk(f)) return; const c = t(stripEmoji(f.cat || "Diğer")); if (!cats.has(c)) cats.set(c, []); cats.get(c).push({ id, label: foodNameL(f), sub: sub(id, f) }); });
  openPicker(t("Besin seç"), [...cats].map(([c, items]) => ({ label: c, short: c.replace(/\s*[&/].*$/, ""), items })), done);
}

// ---- PROGRAM
function yzDayNo(s) { const m = /^\s*(?:(\d+)\.\s*g[uü]n|g[uü]n\s*(\d+)|day\s*(\d+))\b/i.exec(s); return m ? +(m[1] || m[2] || m[3]) : 0; }
function yzProgLoad(r) {
  const list = yzExList(), inProg = new Set(state.workoutDays.flatMap(d => d.exercises.map(e => exKey(e.name)))), mine = state.workoutDays.map((d, i) => ({ d, i })).filter(x => x.d.exercises.length), left = new Set(mine.map(x => x.i));
  const sig = yzSig(), last = r.days.some(d => /\((hafif|light)\)/i.test(d.name)) ? "pain" : yzLast();   // hafif gün hiçbir zaman programın yerine geçmez
  const v = yzIn2 = { type: "prog", src: r, sig, asks: [], days: [], inProg, whole: last === "new" || last === "photo", draw: yzProgDraw, mode: "swap" };
  const nm = s => lowerL(s).replace(/[\s:.–-]+/g, " ").trim();
  const rest = s => nm(s).replace(/^(?:\d+ g[uü]n|g[uü]n \d+|day \d+)\s*/i, "");   // "1. Gün: Göğüs" → "göğüs"
  r.days.forEach((d, i) => {
    const ex = d.rows.map(o => { const m = yzMatch(o.n, list), x = { n: o.n, spec: yzSpec(o.f), id: m.id || "", opts: m.opts || [], pick: m.id || "" }; if (!m.id) { x.fresh = x.opts.length > 0; x.ask = v.asks.length; v.asks.push(x); } return x; });
    const same = x => { const a = rest(d.name), b = rest(x.d.name); return !a || !b || a === b || x.d.exercises.some(e => ex.some(y => y.id && exKey(y.id) === exKey(e.name))); };   // numara aynı ama konu ve hareketler bambaşkaysa o gün değildir
    let to = mine.find(x => left.has(x.i) && d.name && nm(x.d.name) === nm(d.name));
    if (!to && !v.whole && yzDayNo(d.name) && !/\((hafif|light)\)/i.test(d.name)) to = mine.find(x => left.has(x.i) && yzDayNo(x.d.name) === yzDayNo(d.name) && same(x));
    if (to) left.delete(to.i);
    v.days.push({ name: to ? to.d.name : d.name || t("{n}. gün", { n: String(i + 1) }), to: to ? to.i : -1, ex });
  });
  if (!v.whole && last !== "pain" && !v.days.some(d => d.to >= 0)) { v.whole = true; if (!last || r.days.length < mine.length) v.mode = "add"; }   // hiçbir gün eşleşmedi: baştan yazılmış program
  if (!mine.length) v.mode = "add"; else if (last === "pain" && !v.days.some(d => d.to >= 0)) { v.mode = "add"; v.only = true; }
  yzProgDraw();
}
function yzSig() { return JSON.stringify(state.workoutDays.map(d => [d.id, d.exercises.map(e => e.name)])); }
function yzExName(x) { return x.pick || x.n; }
// Eski hareketin ayarları korunarak yeni set / hedef. keep: aynı günde kalıyor (kimlik ve süperset de kalır)
function yzExBuild(x, old, keep) {
  const name = yzExName(x), p = x.spec, kind = old ? old.kind : p.min > 0 && !(p.s > 0) ? "cardio" : p.sec > 0 && !p.t ? "time" : detectKind(name);
  if (!old) { const o = { n: name, k: kind, s: p.s || 3, t: p.t, sec: p.sec > 0 ? p.sec : 45, min: p.min > 0 ? p.min : 30 }; if (p.km > 0) o.km = p.km; return progReadEx(o, []); }
  const ex = clone(old);
  if (!keep) { ["id", "ss", "ssW", "sw", "swR"].forEach(k => delete ex[k]); ex.sets.forEach(s => { delete s.id; }); }
  ex.sets.forEach(s => { if (s.done) ["pr", "e", "at"].forEach(k => delete s[k]); s.done = false; });
  if (kind === "cardio") {
    if (p.min > 0) { const m = Math.min(1440, round1(p.min)), km = p.km > 0 ? Math.min(1000, Math.round(p.km * 100) / 100) : ""; ex.targetInfo = targetInfoFor("cardio", { min: m, km }, null); if (ex.sets[0]) { ex.sets[0].min = m; if (km) ex.sets[0].km = km; } }
    return ex;
  }
  const n = p.s > 0 ? Math.min(PROG_MAX_SETS, p.s) : workSets(ex).length, w = workSets(ex).slice();   // süreli harekette workSets, ex.sets'in kendisini verir
  while (w.length > n) { const s = w.pop(); ex.sets.splice(ex.sets.lastIndexOf(s), 1); }
  while (w.length < n) { const b = { ...clone(w[w.length - 1] || progReadEx({ n: name, k: kind, s: 1 }, []).sets[0]), done: false }; ["id", "tp", "e", "at", "vt", "pr", "tmp"].forEach(k => delete b[k]); ex.sets.push(b); w.push(b); }
  if (kind === "time") { if (p.sec > 0) { const s = Math.max(5, Math.min(3600, Math.round(p.sec))); w.forEach(q => { q.sec = s; q.target = s + " sn"; }); ex.targetInfo = targetInfoFor("time", { sec: s }, ex); } }
  else if (p.t) { w.forEach(q => { q.target = p.t; }); ex.targetInfo = targetInfoFor("weight", { target: p.t }, ex); }
  syncTargetCount(ex);
  return ex;
}
function yzOldDay(i) { const cp = clone(state.workoutDays[i]); swapSettle(cp, []); return cp; }   // bugünlük değiştirilen hareket asıl hâliyle karşılaştırılır
function yzDayBuild(d) {
  const od = d.to >= 0 ? yzOldDay(d.to) : null, pool = od ? od.exercises.slice() : [], all = state.workoutDays.flatMap((x, i) => yzOldDay(i).exercises);
  return { old: od, ex: d.ex.map(x => { const k = exKey(yzExName(x)), at = pool.findIndex(e => exKey(e.name) === k), same = at >= 0 ? pool.splice(at, 1)[0] : null; return { x, old: same, ex: yzExBuild(x, same || all.find(e => exKey(e.name) === k) || null, !!same) }; }), gone: pool };
}
function yzExInfo(ex) { return yzExLine(ex).split(" | ").slice(1).join(" · "); }
function yzProgDraw(keep) {
  const v = yzIn2, row = (k, i, tag, name, sub) => `<div class="pg-row yz-row yz-df"><span class="yz-mk yz-${k}">${svgI(i, 16, 2.8)}</span><span class="flex-1 min-w-0"><b>${esc(name)}</b><small>${esc(sub)}</small></span><span class="yz-tag yz-${k}-t">${tag}</span></div>`;
  let n = 0;
  const html = v.days.map(d => {
    const b = yzDayBuild(d), sub = d.to < 0 || v.whole && !b.old; let h = "";
    const ss = l => l.filter(e => e.ss).length, cl = clone({ exercises: b.ex.map(o => o.ex) }), s0 = ss(cl.exercises); ssCleanDay(cl);
    if (!d.ex.some(x => x.fresh)) b.gone.forEach(e => { h += row("del", "minus", t("Çıkan"), exNameL(e.name), yzExInfo(e)); });
    b.ex.forEach(({ x, old, ex }) => {
      if (x.ask != null) h += yzPickHtml(x, x.ask, exNameL, id => v.inProg.has(exKey(id)) ? t("Programında var") : "", t("Yazıldığı gibi ekle"), t("Kütüphaneden seç"));
      const a = old ? yzExInfo(old) : "", c = yzExInfo(ex);
      if (!old) { if (x.ask == null) h += row("add", "plus", sub ? "" : t("Eklenen"), exNameL(ex.name), c); }
      else if (a !== c) h += row("chg", "edit", t("Değişen"), exNameL(ex.name), a + " → " + c);
    });
    if (v.mode === "swap" && ss(cl.exercises) < s0) h += `<p class="text-[13px] yz-warn-t px-1">${t("Sıra değiştiği için bir süperset ayrılıyor.")}</p>`;
    d.same = !!b.old && !h && b.ex.every((o, i) => o.old && exKey(o.ex.name) === exKey(b.old.exercises[i].name));
    if (d.same) return "";
    n++;
    if (!h) h = `<p class="text-[13px] t-muted px-1">${t("Hareketlerin sırası değişiyor.")}</p>`;
    return `<div class="yz-lab">${esc(d.name)}${d.to < 0 && !v.whole ? " · " + t("yeni gün") : ""}</div>${h}`;
  }).join("");
  const total = state.workoutDays.filter(x => x.exercises.length).length;
  if (!n) { closeModal("yzModal"); uiAlert(t("Değişiklik yok"), t("Gelen metin programınla aynı.")); return; }
  const adds = v.days.filter(d => d.to < 0 && !d.same).length, after = v.whole ? v.days.length : total + adds;
  const opt = (m, a, b) => `<button type="button" role="radio" aria-checked="${v.mode === m}" data-yz-mode="${m}" onclick="yzIn2.mode='${m}'; yzIn2.draw(true)" class="yz-opt yz-big"><span class="yz-rd ${v.mode === m ? "on" : ""}"></span><span class="flex-1 min-w-0"><b>${a}</b><small>${b}</small></span></button>`;
  const how = !total || v.only ? "" : `<div class="yz-lab">${t("Nasıl eklensin?")}</div><div role="radiogroup" aria-label="${t("Nasıl eklensin?")}" class="space-y-2">${opt("swap", v.whole ? t("Şimdiki programın yerine koy") : t("Eski günlerin yerine koy"), after === total ? tn(after, "Programın {n} gün kalır.") : tn(after, "Programın {n} gün olur."))}${opt("add", t("Sona ekle"), tn(total + n, "Programın {n} gün olur."))}</div>`;
  yzSheet(yzHead(t("Program önizlemesi"), v.whole || !total ? tn(v.days.length, "{n} gün") + " · " + tn(v.days.reduce((a, d) => a + d.ex.length, 0), "{n} hareket") : tn(n, "{n} gün değişiyor") + (total - (n - adds) > 0 ? tn(total - (n - adds), ", diğer {n} gün aynı.") : ".")) + `<div class="space-y-2">${html}${how}</div>`,
    yzNote(v.mode === "swap" ? t("Şimdiki hâli saklanır, Programım'ın sonundan geri getirebilirsin. Antrenman geçmişin silinmez.") : t("Kiloların ve antrenman geçmişin silinmez.")) + yzBtns(t("Vazgeç"), "closeModal('yzModal')", v.mode === "add" ? tn(n, "{n} günü ekle") : v.whole ? t("Programı değiştir") : tn(n, "{n} günü yenile"), "yzProgGo()", v.mode === "add" ? "plus" : "check"), keep);
  v.n = n;
}
function yzKeepProgram() {   // şimdiki program saklanır (en yeni üstte, en çok 3)
  const days = state.workoutDays.map((d, i) => { const c = yzOldDay(i); delete c.swaps; c.exercises.forEach(e => e.sets.forEach(s => { s.done = false; })); return c; });
  if (days.some(d => d.exercises.length)) state.oldPrograms = [{ ts: Date.now(), days }, ...(state.oldPrograms || [])].slice(0, 3);
}
function yzBusyGym() {
  if (!workoutInProgress() && !state.gymActive) return false;
  uiAlert(t("Antrenman sürüyor"), t("Programı değiştirmek için önce antrenmanını bitir.")); return true;
}
function yzProgGo() {
  const v = yzIn2; if (!v || v.type !== "prog") return;
  if (v.sig !== yzSig()) { yzProgLoad(v.src); toast(t("Programın bu arada değişti, önizleme yenilendi.")); return; }   // açıkken "Geri al": gün sırası kaymış olabilir
  if (yzUnpicked()) return;
  const days = v.days.filter(d => !d.same);
  if (v.mode === "swap" && yzBusyGym()) return;
  yzIn2 = null;   // çift dokunma iki kez eklemesin
  const fresh = d => { const e = yzDayBuild(d).ex.map(o => o.ex); return { name: d.name, exercises: e }; };
  closeModal("yzModal");
  state.gymView = "program";
  if (v.mode === "add") {
    const first = state.workoutDays.length;
    const n = progAdd(days.map(d => { const x = fresh(d); x.exercises.forEach(e => { ["id", "ss", "ssW"].forEach(k => delete e[k]); e.sets.forEach(s => { delete s.id; }); }); return x; }));
    renderAll(); offerUndo(tn(n, "{n} gün eklendi")); animProgAdded(first, n);
    return;
  }
  snapshot(); yzKeepProgram();
  const tag = Date.now().toString(36), mk = (d, i) => ({ id: "day_y" + tag + "_" + i, ...fresh(d) });
  if (v.whole) { const built = v.days.map((d, i) => { const o = mk(d, i); if (d.to >= 0) { const s = state.workoutDays[d.to]; o.id = s.id; if (s.lastAt) o.lastAt = s.lastAt; } return o; }); state.workoutDays = built; state.activeWorkoutDayIdx = 0; }
  else {
    const made = days.map(mk);   // önce hepsi kurulur: başka güne taşınan hareket ayarlarını eski gününden alır
    days.forEach((d, i) => { if (d.to < 0) { state.workoutDays.push(made[i]); return; } const day = state.workoutDays[d.to]; day.exercises = made[i].exercises; delete day.swaps; delete day.trim; });
  }
  state.workoutDays.forEach(ssCleanDay);
  autoSelectNextDay();
  const n = days.length;
  renderAll();
  offerUndo(v.whole ? t("Program değişti") : tn(n, "{n} gün yenilendi"), null, t("Eskisi Programım'ın sonunda duruyor"));
}
// Programım'ın sonu: saklanan programlar
function yzOldHtml() {
  return (state.oldPrograms || []).map((p, i) => `<div class="yz-old" data-yz-old="${i}"><span class="flex-1 min-w-0"><b>${t("Önceki programın")}</b><small>${fmtDate(p.ts)} · ${tn(p.days.filter(d => d.exercises.length).length, "{n} gün")}</small></span><button type="button" onclick="yzOldBack(${i})" class="t-btn-outline min-h-[44px] px-3.5 rounded-xl text-[13px] shrink-0">${t("Geri getir")}</button><button type="button" onclick="yzOldDel(${i})" aria-label="${t("Önceki programı sil")}" class="w-11 h-11 shrink-0 grid place-items-center t-muted">${svgI("trash", 18)}</button></div>`).join("");
}
function yzOldBack(i) {
  const p = (state.oldPrograms || [])[i]; if (!p || yzBusyGym()) return;
  snapshot();
  state.oldPrograms.splice(i, 1); yzKeepProgram();   // yer değiştirirler: şimdiki program da kaybolmaz
  state.workoutDays = clone(p.days);
  state.activeWorkoutDayIdx = 0; autoSelectNextDay();
  renderAll(); offerUndo(t("Önceki programın geri geldi")); window.scrollTo(0, 0);
}
function yzOldDel(i) {
  if (!(state.oldPrograms || [])[i]) return;
  snapshot(); state.oldPrograms.splice(i, 1); renderAll(); offerUndo(t("Önceki program silindi"));
}

// ---- ÖĞÜN ve MENÜ
// "150-200 g" → ortası · "1/2 kg" · "1.500 g" / "1,500 g" → 1500 (gramda üç basamak binliktir) · "1 kaşık (10 g)" → 10 g
function yzAmt(s) {
  const n = (x, big) => { x = x.replace(/[.,]$/, ""); const a = x.lastIndexOf(","), b = x.lastIndexOf("."); if (a >= 0 && b >= 0) return parseFloat(x.replace(a > b ? /\./g : /,/g, "").replace(",", ".")); return big && /^[1-9]\d{0,2}(?:[.,]\d{3})+$/.test(x) ? parseFloat(x.replace(/[.,]/g, "")) : num(x, 0); };
  const N = "(\\d[\\d.,]*)(?:\\s*([/–—-])\\s*(\\d[\\d.,]*))?\\s*", m = new RegExp(N + "(g|gr|gram|grams|ml)(?![\\p{L}])", "iu").exec(s) || new RegExp(N + "(\\p{L}*)", "u").exec(s);
  if (!m) return { g: 0, u: "" };
  const u = normSearch(m[4]), big = /^(g|gr|gram|grams|ml|)$/.test(u), a = n(m[1], big), b = m[3] ? n(m[3], big) : 0;
  return { g: !m[3] ? a : m[2] === "/" ? (b > 0 ? a / b : 0) : (a + b) / 2, u };
}
function yzMealLoad(r) {
  const menu = r.menu || r.days.length > 1;
  const v = yzIn2 = { type: "meal", menu, asks: [], draw: yzMealDraw, dest: menu ? dayKind() : "day", title: (r.title || r.days[0].name || t("Öğün|yz")).slice(0, 40), meals: [], items: [] };
  if (r.days.length > 8 || r.days.some(d => d.rows.length > 20)) r.cut = true;
  const db = getFoodDB(), units = new Set(Object.keys(db).flatMap(id => isScalable(db[id]) ? [] : [db[id].unit, unitL(1, db[id].unit), unitL(2, db[id].unit)].map(normSearch)));
  r.days.slice(0, 8).forEach((d, di) => {
    v.meals.push((d.name || tn(di + 1, "{n}. öğün|yz")).slice(0, 40));
    d.rows.slice(0, 20).forEach(o => {
      const { g, u } = yzAmt(o.f), gr = /^(g|gr|gram|grams|ml|)$/.test(u), kg = /^(kg|l|lt|litre|liter)$/.test(u);
      const need = !(g > 0) || !(gr || kg || units.has(u));   // "1 yemek kaşığı": gramı uydurulmaz, kullanıcı yazar
      const unitOk = gr || kg || need ? isScalable : f => normSearch(f.unit) === u || normSearch(unitL(1, f.unit)) === u || normSearch(unitL(2, f.unit)) === u;
      const f = yzFoodMatch(o.n, unitOk), x = { n: o.n, m: di, raw: need ? o.f.slice(0, 40) : "", g: need ? 0 : Math.min(gr || kg ? 5000 : 100, round1(kg ? g * 1000 : g)), unitOk, id: f.id || "", opts: f.opts || [], pick: f.id || "" };
      if (!f.id) { x.fresh = x.opts.length > 0; x.ask = v.asks.length; v.asks.push(x); }
      v.items.push(x);
    });
  });
  if (!v.items.length) { yzIn2 = null; uiAlert(t("AYK+ metni bulunamadı"), t("Metinde gramı yazılı bir besin yok.")); return; }
  yzMealDraw();
}
function yzItem(x) { const f = getFoodDB()[x.pick]; return f && x.g > 0 ? { foodId: x.pick, amount: rawFromEff(f, x.g) } : null; }
function yzMac3(s) { return `<span class="n-p">${Math.round(s.p)} g ${t("P|makro")}</span> · <span class="n-k">${Math.round(s.c)} g ${t("K|makro")}</span> · <span class="n-y">${Math.round(s.f)} g ${t("Y|makro")}</span>`; }
function yzTargets(kind) { const old = state.dayType; try { state.dayType = kind; return getTargets(); } finally { state.dayType = old; } }
function yzMealDraw(keep) {
  const v = yzIn2, db = getFoodDB(), items = v.items.map(yzItem).filter(Boolean), s = nutritionTotals([{ items }]), kc = (f, x) => !(x.g > 0) ? esc(x.raw) : fmtInt(kcalPerUnit(f) * x.g) + " kcal";
  const amt = (x, i, f) => !(x.g > 0) ? `<button type="button" onclick="yzGram(${i})" data-yz-gram class="yz-g yz-warn-t" aria-label="${esc(t("{ad} miktarı", { ad: foodNameL(f) }))}">${t("Gram yaz")}</button>` : `<button type="button" onclick="yzGram(${i})" class="yz-g" aria-label="${esc(t("{ad} miktarı", { ad: foodNameL(f) }))}: ${fmtNum(x.g)} ${esc(unitL(x.g, f.unit))}">${fmtNum(x.g)} ${esc(unitL(x.g, f.unit))}</button>`;
  const ask = x => yzPickHtml(x, x.ask, id => foodNameL(db[id]), id => kc(db[id], x), t("Bunu ekleme"), t("Besin listesinden seç"));
  const seg = l => `<div class="pb-3"><div class="yz-seg" style="grid-template-columns:${l.length > 2 ? "repeat(3,auto)" : "1fr 1fr"}" role="group" aria-label="${v.menu ? t("Menü nereye konsun?") : t("Öğün nereye eklensin?")}">${l.map(([d, x]) => `<button type="button" data-yz-dest="${d}" aria-pressed="${v.dest === d}" onclick="yzIn2.dest='${d}'; yzIn2.draw(true)">${x}</button>`).join("")}</div></div>`;
  const KCAL = t("Kalori AYK+'ın besin listesinden hesaplanır, sohbetteki sayılar alınmaz."), alt = tn(items.length, "{n} besin. Miktara dokunup değiştirebilirsin.");
  if (!v.menu) yzSheet(yzHead(t("Öğün önizlemesi"), alt) + `<div class="space-y-2"><div class="yz-tot"><span><b class="t-display text-[28px] leading-none">${fmtInt(s.cal)}</b> <span class="text-[13px] t-muted">kcal</span></span><span class="text-[13px] font-semibold">${yzMac3(s)}</span></div>${v.items.map((x, i) => {
    const f = db[x.pick], line = f ? `<div class="pg-row yz-row yz-df"><span class="flex-1 min-w-0"><b>${esc(foodNameL(f))}</b><small>${kc(f, x)}</small></span>${amt(x, i, f)}</div>` : "";
    return x.ask == null ? line : ask(x) + line; }).join("")}</div>`,
    yzNote(KCAL) + seg([["day", t("Yalnız bugün")], ["menu", t("Menüme")]]) + yzBtns(t("Vazgeç"), "closeModal('yzModal')", t("Öğünü ekle"), "yzMealGo()", "plus"), keep);
  else {
    const kept = v.dest === "day" ? dayMeals().filter(yzKept) : [], ks = nutritionTotals(kept); ["cal", "p", "c", "f"].forEach(k => { s[k] += ks[k]; });   // bugün yenenler de toplamda
    const T = yzTargets(v.dest === "day" ? dayKind() : v.dest), diff = Math.round(s.cal) - T.calTarget, ok = Math.abs(diff) <= Math.max(50, Math.round(T.calTarget * 0.05)), open = v.asks.filter(x => !x.sel).length, eaten = kept.length > 0;
    const st = ok ? `<span class="font-bold n-accent flex items-center gap-1">${svgI("check", 16, 2.6)}${t("Hedefe uygun")}</span>` : `<span class="font-bold ${diff > 0 ? "n-over" : "n-k"}">${diff > 0 ? t("{n} kcal fazla", { n: fmtInt(diff) }) : t("{n} kcal eksik", { n: fmtInt(-diff) })}</span>`;
    const row = (x, i) => { const f = db[x.pick]; if (x.ask != null && !x.sel) return ask(x);
      return `<div class="yz-it">${x.ask == null ? `<span class="flex-1 min-w-0"><b>${esc(foodNameL(f))}</b><small>${kc(f, x)}</small></span>` : `<button type="button" onclick="yzAgain(${x.ask})" class="flex-1 min-w-0 min-h-[44px] text-left"><b>${f ? esc(foodNameL(f)) : t("Eklenmeyecek")}</b><small>“${esc(x.n)}”${f ? " · " + kc(f, x) : ""}</small></button>`}${f ? amt(x, i, f) : ""}</div>`; };
    yzSheet(yzHead(t("Menü önizlemesi"), tn(v.meals.filter((m, k) => v.items.some(x => x.m === k)).length, "{n} öğün") + ", " + alt) + `<div class="yz-stick"><div class="yz-tot2"><div><span><b class="t-display text-[28px] leading-none">${fmtInt(s.cal)}</b> <span class="text-[13px] t-muted">${t("/ {n} kcal hedef", { n: fmtInt(T.calTarget) })}</span></span><span class="text-[13px]">${st}</span></div><div class="text-[13px]"><span class="font-semibold">${yzMac3(s)}</span><span class="t-muted">${t("Protein hedefi {n} g", { n: String(T.proTarget) })}</span></div></div></div>
      <div class="space-y-2">${eaten ? `<div class="yz-mh"><span>${t("Bugün yediğin")}</span><span>${fmtInt(ks.cal)} kcal</span></div>` : ""}${open ? `<button type="button" id="yzNeed" onclick="yzNeed()" class="yz-need"><span>${tn(open, "{n} besin tanınmadı, sen seç")}</span>${svgI("chevD", 18)}</button>` : ""}${v.meals.map((ad, k) => { const l = v.items.map((x, i) => [x, i]).filter(x => x[0].m === k); if (!l.length) return "";
      return `<div class="yz-mh"><span>${esc(ad)}</span><span>${fmtInt(nutritionTotals([{ items: l.map(x => yzItem(x[0])).filter(Boolean) }]).cal)} kcal</span></div><div class="yz-meal">${l.map(x => row(...x)).join("")}</div>`; }).join("")}<p class="text-[13px] t-muted px-1 pt-1 leading-snug">${KCAL}</p></div>`,
      yzNote(v.dest === "day" ? (eaten ? t("Yalnız bugünü değiştirir. Yediğin öğünler kalır, menülerin aynı kalır.") : t("Yalnız bugünü değiştirir, menülerin aynı kalır.")) : v.dest === "rest" ? t("Dinlenme günü menünün yerine geçer. Eskisi silinmez, Menülerim'de saklanır.") : t("Antrenman günü menünün yerine geçer. Eskisi silinmez, Menülerim'de saklanır.")) + seg([["day", t("Yalnız bugün")], ["train", t("Antrenman")], ["rest", t("Dinlenme|yz")]]) + yzBtns(t("Vazgeç"), "closeModal('yzModal')", v.dest === "day" ? t("Bugüne koy") : t("Menüyü değiştir"), "yzMenuGo()", "check"), keep);
  }
  $("yzGo").disabled = !items.length && !v.asks.some(x => x.fresh);
}
function yzUnpicked() {   // seçilmemiş besin varken eklenmez: hangisi olduğu gösterilir
  const v = yzIn2, ask = v.asks.some(x => x.fresh), gram = v.type === "meal" && v.items.some(x => x.pick && !(x.g > 0));
  if (ask) { yzNeed(); toast(t("Önce sarı kutuda seçim yap.")); }
  else if (gram) { yzNeed("[data-yz-gram]"); toast(t("Önce gramı eksik olan besinin gramını yaz.")); }
  return ask || gram;
}
function yzNeed(sel) { const e = [...document.querySelectorAll("#yzBody " + (sel || "[data-yz-ask]"))].find(x => sel || yzIn2.asks[+x.dataset.yzAsk].fresh || !yzIn2.asks.some(a => a.fresh)), b = $("yzBody"), s = document.querySelector("#yzBody .yz-stick"); if (e) b.scrollTo({ top: b.scrollTop + e.getBoundingClientRect().top - b.getBoundingClientRect().top - (s ? s.offsetHeight : 0) - 8, behavior: animOK() ? "smooth" : "auto" }); }
function yzAgain(i) { const x = yzIn2 && yzIn2.asks[i]; if (x) { x.sel = false; yzIn2.draw(true); } }
async function yzGram(i) {
  const v = yzIn2, x = v && v.items[i]; if (!x) return;
  const f = getFoodDB()[x.pick], a = await askText(foodNameL(f), x.g > 0 ? fmtNum(x.g) : "", x.raw || "", unitL(x.g, f.unit), t("Tamam"), true);
  if (yzIn2 !== v || a == null) return;
  const n = num(a, 0); if (n > 0) x.g = Math.min(5000, round1(n)); else toast(t("Miktar 0'dan büyük olmalı."), "error");
  v.draw(true);
}
function yzMealGo() {
  const v = yzIn2; if (!v || v.type !== "meal") return;
  if (yzUnpicked()) return;
  const items = v.items.map(yzItem).filter(Boolean); if (!items.length) return;
  yzIn2 = null;
  closeModal("yzModal");
  snapshot();
  const meal = { id: (v.dest === "menu" ? "meal_yz" : "meal_yd") + Date.now().toString(36), title: v.title, targetNote: "", done: false, items };
  if (v.dest === "menu") { const c = dayCopy(); curMeals().push(meal); if (c) c.push(clone(meal)); }
  else ensureDayCopy().push(meal);
  state.nutriView = v.dest === "menu" ? "menus" : "today";
  renderAll();
  offerUndo(v.dest === "menu" ? t("\"{ad}\" menüne eklendi", { ad: v.title }) : t("\"{ad}\" bugüne eklendi", { ad: v.title }));
  const at = (v.dest === "menu" ? curMeals() : dayMeals()).findIndex(m => m.id === meal.id);
  setTimeout(() => { const el = document.querySelector(`#${v.dest === "menu" ? "nvMenus" : "nvToday"} [data-meal-card="${at}"]`); if (el) el.scrollIntoView({ behavior: animOK() ? "smooth" : "auto", block: "center" }); }, 60);
}
// Menü: seçilen günün menüsünün yerine geçer; eskisi state.oldMenus'te (her gün türü için en çok 3) saklanır.
// Bugün yenmiş (✓) ya da elle yazılmış öğün hiçbir yolda kaybolmaz: "bugün" seçilince kalır, menü değişince bugün eski planında kalır.
function yzKept(m) { return !!m.done || mealHasEst(m); }
function yzMenuList(kind) { return kind === "rest" ? state.restMeals : state.meals; }
function yzMenuSwap(kind, meals, keepOld) {
  const cur = yzMenuList(kind), dp = state.dayPlan, ok = dp && dp.date === dayKey(), froze = !(ok && Array.isArray(dp[kind])) && cur.some(yzKept);   // gün türü sonradan değiştirilmiş olabilir: öbür türde yenen de korunur
  if (froze) { if (!ok) state.dayPlan = { date: dayKey(), train: null, rest: null }; state.dayPlan[kind] = clone(cur); }
  const old = cur.some(m => m.items.length) ? clone(cur) : []; old.forEach(m => { m.done = false; });
  if (keepOld) { const o = state.oldMenus || []; state.oldMenus = [...[...(old.length ? [{ ts: Date.now(), kind, meals: old }] : []), ...o.filter(x => x.kind === kind)].slice(0, 3), ...o.filter(x => x.kind !== kind)]; }
  if (kind === "rest") { state.restMeals = meals; if (meals.length) delete state.restMealsEmptyOk; } else state.meals = meals;
  return froze && kind === dayKind();
}
function yzMenuGo() {
  const v = yzIn2; if (!v || v.type !== "meal" || !v.menu || yzUnpicked()) return;
  const tag = Date.now().toString(36), day = v.dest === "day", meals = v.meals.map((ad, k) => ({ id: (day ? "meal_ym" : "meal_yz") + tag + "_" + k, title: ad, targetNote: "", done: false, items: v.items.filter(x => x.m === k).map(yzItem).filter(Boolean) })).filter(m => m.items.length);
  if (!meals.length) return;
  yzIn2 = null;
  closeModal("yzModal");
  snapshot();
  let msg, note = "";
  if (day) { const c = ensureDayCopy(); c.splice(0, c.length, ...c.filter(yzKept), ...meals); state.nutriView = "today"; msg = t("Bugünün menüsü değişti"); }
  else {
    const froze = yzMenuSwap(v.dest, meals, true);   // bugünün gün türü değiştirilmez (hedefi de değişirdi)
    state.nutriView = "menus"; msg = v.dest === "rest" ? t("Dinlenme günü menün değişti") : t("Antrenman günü menün değişti");
    if (froze) note = t("Bugün yediklerin için bugünkü planın aynı kaldı");
  }
  renderAll(); window.scrollTo(0, 0); offerUndo(msg, null, note);
}
function yzOldMenuHtml() {
  return (state.oldMenus || []).map((o, i) => o.kind !== dayKind() ? "" : `<section class="n-card rounded-[22px] pl-4 pr-2 py-2.5 flex items-center gap-2" data-yz-oldmenu="${i}"><span class="flex-1 min-w-0"><strong class="block text-[15px] font-bold">${t("Önceki menün")}</strong><small class="block text-[12.5px] n-muted">${fmtDate(o.ts)} · ${tn(o.meals.filter(m => m.items.length).length, "{n} öğün")} · ${fmtInt(nutritionTotals(o.meals).cal)} kcal</small></span><button type="button" onclick="yzOldMenuBack(${i})" class="n-btn-outline min-h-[44px] px-4 rounded-full text-[13px] shrink-0">${t("Geri getir")}</button><button type="button" onclick="yzOldMenuDel(${i})" aria-label="${t("Önceki menüyü sil")}" class="w-11 h-11 shrink-0 grid place-items-center n-muted">${svgI("trash", 18)}</button></section>`).join("");
}
function yzOldMenuBack(i) {
  const o = (state.oldMenus || [])[i]; if (!o || o.kind !== dayKind()) return;
  snapshot(); state.oldMenus.splice(i, 1);   // yer değiştirirler: şimdiki menü de saklanır
  const froze = yzMenuSwap(o.kind, clone(o.meals), true);
  renderAll(); offerUndo(t("Önceki menün geri geldi"), null, froze ? t("Bugün yediklerin için bugünkü planın aynı kaldı") : "");
}
function yzOldMenuDel(i) { if (!(state.oldMenus || [])[i]) return; snapshot(); state.oldMenus.splice(i, 1); renderAll(); offerUndo(t("Önceki menü silindi")); }

// ---- ESNEME RUTİNİ
function yzRutLoad(r) {
  const list = mobLibAll().map(x => ({ id: x.m.name, names: [x.m.name, mobNameL(x.m.name)] }));
  const v = yzIn2 = { type: "rut", asks: [], draw: yzRutDraw, title: (r.title || r.days[0].name || t("Yeni rutin")).slice(0, 40), items: [] };
  if (r.days.flatMap(d => d.rows).length > 40) r.cut = true;
  r.days.flatMap(d => d.rows).slice(0, 40).forEach(o => { const m = yzMatch(o.n, list), x = { n: o.n, spec: yzSpec(o.f), rep: yzNum(/(\d+)\s*(?:tekrar|reps?|tur)/i, o.f), id: m.id || "", opts: m.opts || [], pick: m.id || "" }; if (!m.id) { x.fresh = x.opts.length > 0; x.ask = v.asks.length; v.asks.push(x); } v.items.push(x); });
  yzRutDraw();
}
function yzRutItem(x) {
  const p = x.spec, lib = mobLibAll().find(m => m.m.name === x.pick), it = lib ? mobSuggestNewItem(lib) : { name: x.n, type: "static", region: "", sets: 1, sides: 1, mode: "time", sec: 30, reps: 10 };
  if (p.sec > 0) { it.mode = "time"; it.sec = p.sec; } else if (x.rep > 0) { it.mode = "reps"; it.reps = x.rep; }
  if (p.s > 0) it.sets = p.s;
  if (p.side) it.sides = 2;
  delete it.id;
  return normMobItem({ ...it, rx: "", rxOk: true });
}
function yzRutDraw(keep) {
  const v = yzIn2, its = v.items.map(yzRutItem).filter(Boolean), min = Math.max(1, Math.round(its.reduce((a, x) => a + mobItemSec(x), 0) / 60));
  yzSheet(yzHead(t("Rutin önizlemesi"), `${esc(v.title)} · ${tn(its.length, "{n} hareket")} · ${t("yaklaşık {n} dk", { n: String(min) })}`) + `<div class="space-y-2">${v.items.map((x, i) => x.ask != null ? yzPickHtml(x, x.ask, mobNameL, () => "", t("Yazıldığı gibi ekle"), t("Kütüphaneden seç")) : `<div class="pg-row yz-row yz-df"><span class="yz-mk yz-add">${svgI("check", 16, 3)}</span><span class="flex-1 min-w-0"><b>${esc(mobNameL(x.pick))}</b><small>${esc(mobSummary(yzRutItem(x)))}</small></span></div>`).join("")}</div>`,
    yzNote(t("Yeni rutin olarak eklenir, öbür rutinlerin değişmez.")) + yzBtns(t("Vazgeç"), "closeModal('yzModal')", t("Rutini ekle"), "yzRutGo()", "plus"), keep);
}
function yzRutGo() {
  const v = yzIn2; if (!v || v.type !== "rut" || yzUnpicked()) return;
  const items = v.items.map(yzRutItem).filter(Boolean); if (!items.length) return;
  yzIn2 = null;
  closeModal("yzModal");
  snapshot();
  const r = { id: mobNewRoutineId(), name: v.title, items };
  mobRoutines().push(r);
  mobUI.view = "routine"; mobUI.rid = r.id; mobUI.edit = false;
  window.scrollTo(0, 0);
  renderAll();
  offerUndo(t("\"{ad}\" eklendi", { ad: r.name }));
}
