// ============================================================================
// v88 (Aşama B3) — Etiket fotoğrafından besin değeri okuma. YALNIZ iPhone uygulamasında (AykOcr eklentisi, iOS Vision;
// fotoğraf telefonda işlenir, hiçbir yere gönderilmez, saklanmaz). Web'de düğme görünmez.
// Akış: elle giriş formu (customFoodModal) → "Fotoğraf çek" / "Galeriden" → AykOcr.scan → satırlar (metin + kutu,
// 0–1 arası, sol üst köşe başlangıç) → parseLabelLines → forma dolar, okunan kutular işaretli; kullanıcı kontrol edip kaydeder.
// KURAL: okunamayan değer BOŞ kalır, uydurulmaz (kJ'den kcal hesaplanmaz; tablo sütunu anlaşılmazsa açıkça söylenir).
// Ayrıştırıcı saf fonksiyon; testler gerçek Türkçe / İngilizce etiket düzenleriyle (tests/test_v88_etiket.py).
// ============================================================================

// Küçük harf + Türkçe harfler sadeleşir (OCR "ğ/g", "ı/i" karıştırabilir)
function lblNorm(s) {
  return String(s || "").toLocaleLowerCase("tr").replace(/[ıİ]/g, "i").replace(/ğ/g, "g").replace(/ş/g, "s").replace(/ç/g, "c").replace(/ö/g, "o").replace(/ü/g, "u").replace(/â/g, "a");
}
// Satırdaki sayılar: metin içindeki konumdan tahmini x (kutunun soldan oranı). OCR'nin "O" → 0 karışıklığı düzeltilir.
function lblNumbers(obs) {
  const out = [], s = String(obs.text || ""), L = Math.max(1, s.length);
  const re = /(<\s*)?(\d+(?:[.,]\d+)?)(?:\s*\/\s*(\d+(?:[.,]\d+)?))?\s*(kcal|kj|mg|µg|mcg|g|ml)?/gi;
  const fixed = s.replace(/(\d)[oO](?=\d|\b)/g, "$10").replace(/\b[oO](?=[.,]\d)/g, "0")
    .replace(/(^|[^\d.,])([1-9]\d?)[. ](\d{3})(?=\s*(?:kj|kcal|\/))/gi, "$1$2$3");   // v100: "1.966 kJ / 470": binlik ayraç (yoksa kalori 1,966 okunurdu)
  let m;
  while ((m = re.exec(fixed))) {
    if (!m[2]) continue;
    const prev = fixed.slice(Math.max(0, m.index - 1), m.index);
    if (/[a-zçğıöşü%]/i.test(prev)) continue;   // "omega3", "B12" gibi adların parçası
    if (/^\s*%/.test(fixed.slice(m.index + m[0].length))) continue;   // "%10" / "10 %" günlük değer yüzdesi
    const mid = m.index + m[0].length / 2;
    out.push({ v: parseFloat(m[2].replace(",", ".")), v2: m[3] != null ? parseFloat(m[3].replace(",", ".")) : null, lt: !!m[1], unit: (m[4] || "").toLowerCase(), x: num(obs.x, 0) + num(obs.w, 0) * (mid / L), idx: m.index });
  }
  return out;
}
// Gözlemleri satırlara ayır (dikey orta noktası yakın olanlar aynı satır), satır içinde soldan sağa
function lblRows(lines) {
  const obs = (Array.isArray(lines) ? lines : []).filter(o => o && typeof o.text === "string" && o.text.trim()).map(o => ({ text: o.text.trim(), x: num(o.x, 0), y: num(o.y, 0), w: num(o.w, 0), h: num(o.h, 0), a: num(o.a, 0) }));
  // v100: eğik çekilen fotoğraf (a = satırın eğimi, Vision'ın köşelerinden). Düzeltilmezse değer bir alt satırın adıyla eşleşir.
  // Uzun yazıların eğimi güvenilir olduğundan genişliğe göre ortanca alınır.
  { const egim = obs.filter(o => o.w > 0.06 && Math.abs(o.a) < 0.4).sort((a, b) => a.a - b.a), top = egim.reduce((n, o) => n + o.w, 0);
    let s = 0, k = 0; for (const o of egim) { k += o.w; if (k >= top / 2) { s = o.a; break; } }
    if (s) obs.forEach(o => { const cy = o.y + o.h / 2 - s * (o.x + o.w / 2); o.h = Math.max(o.h * 0.4, o.h - Math.abs(s) * o.w); o.y = cy - o.h / 2; }); }
  const hs = obs.map(o => o.h).filter(h => h > 0).sort((a, b) => a - b);
  const tol = (hs.length ? hs[Math.floor(hs.length / 2)] : 0.02) * 0.6;
  const rows = [];
  obs.slice().sort((a, b) => (a.y + a.h / 2) - (b.y + b.h / 2)).forEach(o => {
    const cy = o.y + o.h / 2, r = rows.find(r => Math.abs(r.cy - cy) <= tol);
    if (r) { r.items.push(o); r.cy = (r.cy * (r.items.length - 1) + cy) / r.items.length; } else rows.push({ cy, items: [o] });
  });
  rows.forEach(r => { r.items.sort((a, b) => a.x - b.x); r.text = r.items.map(o => o.text).join(" "); r.norm = lblNorm(r.text); r.nums = [].concat(...r.items.map(lblNumbers)); });
  return rows;
}
const LBL_KEYS = {
  p: { yes: /\bprotein/, no: /^$/ },
  c: { yes: /karbonhidrat|carbohydrate|\bcarbs?\b|karb\b/, no: /seker|sugar|lif\b|fiber|fibre|polyol/ },
  f: { yes: /\byag\b|\byag[^ ]*\b|\bfat\b|\bfats\b|total fat|\blipid/, no: /doymus|saturated|trans|tekli|coklu|mono|poly|asit|acid/ },
  k: { yes: /enerji|energy|kalori|calorie|\bkcal\b/, no: /^$/ }
};
const LBL_SERV = /(porsiyon|portion|serving|servis|per serve|\bolcek|\bscoop|\b1 (?:dilim|adet|bar|paket)\s*\()/;
// Satırdaki kcal adayları (enerji satırı değilse boş)
function lblKcals(r) {
  const kc = [];
  if (!LBL_KEYS.k.yes.test(r.norm)) return kc;
  const kcalRow = /kcal|calorie|kalori/.test(r.norm) && !/kj/.test(r.norm);   // ayrı "kcal" satırı, ABD "Calories 250"
  r.nums.forEach(n => {
    if (n.unit === "kj") { if (n.v2 != null) kc.push({ v: n.v2, x: n.x }); return; }
    if (n.unit === "kcal") { kc.push({ v: n.v2 != null ? n.v2 : n.v, x: n.x }); return; }
    if (n.v2 != null) { kc.push({ v: Math.min(n.v, n.v2), x: n.x }); return; }   // "1550/370"
    if (kcalRow) kc.push({ v: n.v, x: n.x });
  });
  return kc;
}
// Etiket satırlarından değerler. Dönüş: { basis: "100"|"serv"|"", serv, unit: "g"|"ml", k, p, c, f, found: [...], unsure, clash }  (clash: kalori, makrolardan hesaplananla uyuşmuyor)
function parseLabelLines(lines) {
  const rows = lblRows(lines);
  const res = { basis: "", serv: null, unit: "g", k: null, p: null, c: null, f: null, found: [], unsure: false, clash: false };
  // v100: tablo enerji satırıyla başlar. Üstündeki ürün adı ve içindekiler ("yağlı protein bar 35 g") değer sayılmaz; başlık olarak da
  // enerjiye en yakın olan alınır ("100 g sucuk 130 g etten" cümlesi değil).
  const kcs = rows.map(lblKcals), e0 = kcs.findIndex(k => k.length);
  const uzak = i => e0 < 0 ? i : i <= e0 ? e0 - i : 100 + i;
  const basliklar = (re, haric) => { const l = []; rows.forEach((r, i) => r.items.forEach(o => { const n = lblNorm(o.text), m = re.exec(n); if (m && !haric.test(n)) l.push({ o, m, n, i }); })); return l.sort((a, b) => uzak(a.i) - uzak(b.i)); };
  // 1) Sütun başlıkları: "100 g" / "100 ml" ve "porsiyon" / "serving" / "1 ölçek (30 g)"
  let col100 = null, colServ = null;
  const orta = b => b.o.x + b.o.w * ((b.m.index + b.m[0].length / 2) / Math.max(1, b.o.text.length));
  const b100 = basliklar(/(?:100|l00|1oo)\s*(g|gr|ml)\b/, /protein|yag|fat|karb|carb/)[0];
  if (b100) { col100 = orta(b100); if (b100.m[1] === "ml") res.unit = "ml"; }
  const bs = basliklar(LBL_SERV, /protein|yag|\bfat|karb|carb|enerji|energy/)[0];
  if (bs) {
    colServ = orta(bs);
    const g = /(\d+(?:[.,]\d+)?)\s*(g|gr|ml)\b/.exec(bs.n.replace(/100\s*(g|gr|ml)\b/, ""));
    if (g) { res.serv = parseFloat(g[1].replace(",", ".")); if (col100 == null && g[2] === "ml") res.unit = "ml"; }
  }
  // "Porsiyon: 30 g" / "Serving size 30 g" ayrı satırda da olabilir
  if (res.serv == null) rows.forEach(r => {
    if (res.serv != null || !/(porsiyon|serving size|portion|servis)/.test(r.norm)) return;
    const g = /(\d+(?:[.,]\d+)?)\s*(g|gr|ml)\b/.exec(r.norm.replace(/100\s*(g|gr|ml)\b/g, ""));
    if (g) { res.serv = parseFloat(g[1].replace(",", ".")); if (col100 == null && g[2] === "ml") res.unit = "ml"; }
  });
  res.basis = col100 != null ? "100" : colServ != null ? "serv" : "";
  const colX = col100 != null ? col100 : colServ;
  // Tek başlık "1 adet (200 g)" ise bu, tablonun değil paketin yazısı olabilir ("100 g" başlığı okunamadıysa): kullanıcıya sorulur
  if (res.basis === "" || (res.basis === "serv" && !/(porsiyon|portion|serving|servis|per serve)/.test(bs.n))) res.unsure = true;
  // Satırdan sütundaki değeri seç: başlık varsa x'i en yakın sayı, yoksa ilk sayı
  const pick = nums => {
    if (!nums.length) return null;
    if (colX == null) return nums[0];
    return nums.slice().sort((a, b) => Math.abs(a.x - colX) - Math.abs(b.x - colX))[0];
  };
  const degerMi = (r, k) => LBL_KEYS[k].yes.test(r.norm) && !LBL_KEYS[k].no.test(r.norm) && r.nums.some(n => n.unit !== "kcal" && n.unit !== "kj");
  const alt = e0 < 0 ? rows : rows.slice(e0), tablo = ["p", "c", "f"].filter(k => alt.some(r => degerMi(r, k))).length >= 2 ? alt : rows;   // enerji en altta da yazılabilir
  ["p", "c", "f"].forEach(k => {
    const r = tablo.find(r => degerMi(r, k));
    if (!r) return;
    const n = pick(r.nums.filter(n => n.unit !== "kcal" && n.unit !== "kj" && n.unit !== "mg" && !(n.v === 100 && /100\s*(g|ml)/.test(r.norm))));
    if (n && isFinite(n.v) && n.v >= 0 && n.v <= 100) { res[k] = n.v; res.found.push(k); }
  });
  // 2) Enerji: "kcal" yazan sayı; "kJ/kcal" çiftinde küçük olan; ayrı "kcal" satırı
  const kc = [].concat(...kcs);
  // "kJ ... / ... kcal" aynı satırda birimsiz yazılmış ve kcal sonra geliyorsa: birimli sayılar yeterli; yoksa boş
  if (kc.length) {
    const n = colX == null ? kc[0] : kc.slice().sort((a, b) => Math.abs(a.x - colX) - Math.abs(b.x - colX))[0];
    if (n && isFinite(n.v) && n.v >= 0 && n.v <= 950) { res.k = n.v; res.found.push("k"); }
  }
  // v100: son denetim. Dördü de okunduysa kalori ≈ 4·protein + 4·karbonhidrat + 9·yağ olmalı (lif ve tatlandırıcı payı bırakılır).
  if (res.found.length === 4) {
    const h = 4 * res.p + 4 * res.c + 9 * res.f;
    res.clash = Math.abs(h - res.k) > Math.max(30, 0.3 * Math.max(h, res.k)) || (res.basis === "100" && res.p + res.c + res.f > 105);
  }
  return res;
}

// ---------------------------------------------------------------------------
// Arayüz: formdaki düğmeler ve doldurma
// ---------------------------------------------------------------------------
function ocrPlugin() { return isNative() ? capPlugin("AykOcr") : null; }
const OCR_MARK = ["ring-2", "ring-[var(--w-acc)]"];
function ocrSync() {
  const box = $("cfOcr"); if (!box) return;
  box.classList.toggle("hidden", !ocrPlugin());
  ["cfK", "cfP", "cfC", "cfF", "cfUnit", "cfDef"].forEach(id => { const el = $(id); if (el) el.classList.remove(...OCR_MARK); });
  const st = $("cfOcrMsg"); if (st) { st.textContent = ""; st.classList.add("hidden"); }
}
async function ocrScan(source) {
  const P = ocrPlugin(); if (!P) return;
  let res;
  try { res = await P.scan({ source: source === "photos" ? "photos" : "camera" }); }
  catch (e) {
    const c = String((e && (e.code || e.message)) || e);
    if (/cancel/i.test(c)) return;
    diagLog("etiket-oku", e);
    sayAlert(t("Etiket okunamadı"), /denied|izin|permission/i.test(c) ? t("Kamera izni yok. iPhone'da Ayarlar → Gizlilik ve Güvenlik → Kamera yolundan AYK+'ı aç.") : t("Fotoğraf işlenemedi. Değerleri elle yazabilirsin."));
    return;
  }
  ocrApply(parseLabelLines(res && res.lines));
}
// Okunanları forma yaz; okunamayan kutu boş kalır. Okunan her kutu işaretli; kullanıcı yazınca işaret kalkar.
function ocrApply(r) {
  const set = (id, v) => { const el = $(id); el.value = v == null ? "" : fmtNum(v); el.classList.toggle("ring-2", v != null); el.classList.toggle("ring-[var(--w-acc)]", v != null); };
  const names = { k: t("kalori"), p: t("protein"), c: t("karbonhidrat"), f: t("yağ") };
  const msg = $("cfOcrMsg");
  if (!r || !r.found.length) {
    msg.textContent = t("Etikette besin tablosu bulunamadı. Tablo net ve düz görünecek şekilde yeniden çek ya da değerleri elle yaz.");
    msg.classList.remove("hidden");
    return false;
  }
  set("cfK", r.k); set("cfP", r.p); set("cfC", r.c); set("cfF", r.f);
  if (r.basis === "serv") {
    $("cfUnit").value = "serv";
    if (r.serv) $("cfDef").value = fmtNum(r.serv);
    else $("cfDef").value = "";
  } else $("cfUnit").value = "100g";
  if (r.unit === "ml" && typeof cfSetKind === "function" && cfKind !== "drink") cfSetKind("drink");
  cfUnitChanged();
  ["cfUnit", "cfDef"].forEach(id => { $(id).classList.add(...OCR_MARK); });
  const miss = ["k", "p", "c", "f"].filter(k => !r.found.includes(k)).map(k => names[k]);
  let txt = t("Etiketten okundu; işaretli kutuları paketle karşılaştırıp kaydet.");
  if (r.basis === "serv") txt += " " + (r.serv ? t("Değerler 1 porsiyon ({g}) için.", { g: fmtNum(r.serv) + (r.unit === "ml" ? " ml" : " g") }) : t("Değerler 1 porsiyon için; porsiyonun kaç gram olduğunu yaz."));
  if (r.unsure) txt += " " + t("Değerlerin 100 g'a mı porsiyona mı ait olduğu anlaşılamadı; kontrol et.");
  if (r.clash) txt += " " + t("Kalori ile protein, karbonhidrat ve yağ birbirini tutmuyor; bir değer yanlış okunmuş olabilir.");
  if (miss.length) txt += " " + t("Okunamayan: {l}. Elle yaz.", { l: miss.join(", ") });
  msg.textContent = txt;
  msg.classList.remove("hidden");
  return true;
}
// Kullanıcı bir kutuya yazınca o kutunun işareti kalkar (değeri artık o onayladı)
document.addEventListener("input", e => {
  const el = e.target;
  if (el && ["cfK", "cfP", "cfC", "cfF", "cfDef"].includes(el.id)) el.classList.remove(...OCR_MARK);
});
