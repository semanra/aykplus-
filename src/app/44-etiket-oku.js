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
  const fixed = s.replace(/(\d)[oO](?=\d|\b)/g, "$10").replace(/\b[oO](?=[.,]\d)/g, "0");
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
  const obs = (Array.isArray(lines) ? lines : []).filter(o => o && typeof o.text === "string" && o.text.trim()).map(o => ({ text: o.text.trim(), x: num(o.x, 0), y: num(o.y, 0), w: num(o.w, 0), h: num(o.h, 0) }));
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
// Etiket satırlarından değerler. Dönüş: { basis: "100"|"serv"|"", serv, unit: "g"|"ml", k, p, c, f, found: [...], unsure }
function parseLabelLines(lines) {
  const rows = lblRows(lines);
  const res = { basis: "", serv: null, unit: "g", k: null, p: null, c: null, f: null, found: [], unsure: false };
  // 1) Sütun başlıkları: "100 g" / "100 ml" ve "porsiyon" / "serving"
  let col100 = null, colServ = null;
  rows.forEach(r => {
    r.items.forEach(o => {
      const n = lblNorm(o.text), L = Math.max(1, o.text.length);
      const m100 = /100\s*(g|gr|ml)\b/.exec(n);
      if (m100 && col100 == null && !LBL_KEYS.p.yes.test(n) && !/protein|yag|fat|karb|carb/.test(n)) {
        col100 = o.x + o.w * ((m100.index + m100[0].length / 2) / L);
        if (m100[1] === "ml") res.unit = "ml";
      }
      const ms = /(porsiyon|portion|serving|servis|per serve)/.exec(n);
      if (ms && colServ == null && !/protein|yag|\bfat|karb|carb|enerji|energy/.test(n)) {
        colServ = o.x + o.w * ((ms.index + ms[0].length / 2) / L);
        const g = /(\d+(?:[.,]\d+)?)\s*(g|gr|ml)\b/.exec(n.replace(/100\s*(g|gr|ml)\b/, ""));
        if (g) res.serv = parseFloat(g[1].replace(",", "."));
      }
    });
  });
  // "Porsiyon: 30 g" / "Serving size 30 g" ayrı satırda da olabilir
  if (res.serv == null) rows.forEach(r => {
    if (res.serv != null || !/(porsiyon|serving size|portion|servis)/.test(r.norm)) return;
    const g = /(\d+(?:[.,]\d+)?)\s*(g|gr|ml)\b/.exec(r.norm.replace(/100\s*(g|gr|ml)\b/g, ""));
    if (g) res.serv = parseFloat(g[1].replace(",", "."));
  });
  res.basis = col100 != null ? "100" : colServ != null ? "serv" : "";
  const colX = col100 != null ? col100 : colServ;
  if (res.basis === "") res.unsure = true;
  // Satırdan sütundaki değeri seç: başlık varsa x'i en yakın sayı, yoksa ilk sayı
  const pick = nums => {
    if (!nums.length) return null;
    if (colX == null) return nums[0];
    return nums.slice().sort((a, b) => Math.abs(a.x - colX) - Math.abs(b.x - colX))[0];
  };
  ["p", "c", "f"].forEach(k => {
    const r = rows.find(r => LBL_KEYS[k].yes.test(r.norm) && !LBL_KEYS[k].no.test(r.norm) && r.nums.some(n => n.unit !== "kcal" && n.unit !== "kj"));
    if (!r) return;
    const n = pick(r.nums.filter(n => n.unit !== "kcal" && n.unit !== "kj" && n.unit !== "mg" && !(n.v === 100 && /100\s*(g|ml)/.test(r.norm))));
    if (n && isFinite(n.v) && n.v >= 0 && n.v <= 100) { res[k] = n.v; res.found.push(k); }
  });
  // 2) Enerji: "kcal" yazan sayı; "kJ/kcal" çiftinde küçük olan; ayrı "kcal" satırı
  const eRows = rows.filter(r => LBL_KEYS.k.yes.test(r.norm));
  let kc = [];
  eRows.forEach(r => {
    const kcalRow = /kcal|calorie|kalori/.test(r.norm) && !/kj/.test(r.norm);   // ayrı "kcal" satırı, ABD "Calories 250"
    r.nums.forEach(n => {
      if (n.unit === "kj") { if (n.v2 != null) kc.push({ v: n.v2, x: n.x }); return; }
      if (n.unit === "kcal") { kc.push({ v: n.v2 != null ? n.v2 : n.v, x: n.x }); return; }
      if (n.v2 != null) { kc.push({ v: Math.min(n.v, n.v2), x: n.x }); return; }   // "1550/370"
      if (kcalRow) kc.push({ v: n.v, x: n.x });
    });
  });
  // "kJ ... / ... kcal" aynı satırda birimsiz yazılmış ve kcal sonra geliyorsa: birimli sayılar yeterli; yoksa boş
  if (kc.length) {
    const n = colX == null ? kc[0] : kc.slice().sort((a, b) => Math.abs(a.x - colX) - Math.abs(b.x - colX))[0];
    if (n && isFinite(n.v) && n.v >= 0 && n.v <= 950) { res.k = n.v; res.found.push("k"); }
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
  if (r.basis === "serv") txt += " " + (r.serv ? t("Değerler 1 porsiyon ({g} g) için.", { g: fmtNum(r.serv) }) : t("Değerler 1 porsiyon için; porsiyonun kaç gram olduğunu yaz."));
  if (r.unsure) txt += " " + t("Değerlerin 100 g'a mı porsiyona mı ait olduğu anlaşılamadı; kontrol et.");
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
