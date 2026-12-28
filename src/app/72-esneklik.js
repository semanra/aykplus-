// ============================================================================
// v104 — ESNEKLİK ÖLÇÜMÜ (Mobilite'nin en altında; isteğe bağlı, hatırlatma ve puan yok)
// state.flexLog = [{ d: "YYYY-AA-GG", reach, ankR, ankL, shR, shL }] gün başına tek kayıt, eskiden yeniye; değerler hep cm, ölçülmeyen alan yoktur.
// Öne uzanma ve omuz: küçük iyi (0 = değiyor). Ayak bileği: büyük iyi. Çizgilerde yukarı = daha esnek.
// ============================================================================
const FLEX = [
  { k: "reach", f: ["reach"], up: false, ad: "Öne uzanma", alt: "Arka bacak ve bel", kisa: "Parmak ucu ile ayak ucu arası", kutu: "Aradaki mesafe", adim: ["Isındıktan sonra yere otur. Bacakların düz, ayak uçların tavana baksın.", "Mezurayı bacağının yanına ser, 0 ayak ucu hizasında olsun. Dizlerini bükmeden uzan, 2 saniye kal.", "Parmak ucunun hizasındaki sayıyı yaz. Ayak ucuna değiyor ya da geçiyorsan 0 yaz."] },
  { k: "ankle", f: ["ankR", "ankL"], up: true, ad: "Ayak bileği", alt: "Diz duvara değerken ayak ucu ile duvar arası", kutu: "Öndeki ayağa göre", adim: ["Duvarın önünde tek diz üstüne çök, öndeki ayağın ucu duvara baksın.", "Topuğun yerde, dizin ayak ucunla aynı yönde duvara değsin. Değiyorsa ayağını biraz geri al, değmiyorsa yaklaştır.", "Dizin değdiği en uzak yerde ayak ucundan duvara ölç, sonra ayak değiştir."] },
  { k: "shoulder", f: ["shR", "shL"], up: false, ad: "Omuz|esneklik", alt: "Omuz ve arka kol", kisa: "İki elin arası", kutu: "Üstteki kola göre", adim: ["Mezuranın 0 ucunu bir elinle başının arkasında tut, kalanını sırtına sarkıt. Öbür elinle alttan yakala.", "Ellerini yaklaştırabildiğin kadar yaklaştır; mezurayı çekerek zorlama.", "Alttaki elini açmadan mezurayı öne al, tuttuğun yerdeki sayıyı yaz. Sonra kol değiştir. Ellerin değiyorsa 0 yaz."] }];
const FLEX_KEYS = FLEX.flatMap(x => x.f), FLEX_MAX = 100;   // cm

function flexClean(s) {   // normalizeState: bozuk kayıt atılır, aynı gün birleşir
  const days = new Map();
  (Array.isArray(s.flexLog) ? s.flexLog : []).forEach(x => {
    if (!isObj(x) || typeof x.d !== "string" || !/^\d{4}-\d{2}-\d{2}$/.test(x.d)) return;
    const o = days.get(x.d) || { d: x.d };
    FLEX_KEYS.forEach(k => { const v = typeof x[k] === "number" ? x[k] : NaN; if (isFinite(v) && v >= 0 && v <= FLEX_MAX) o[k] = round2(v); });
    if (Object.keys(o).length > 1) days.set(x.d, o);
  });
  s.flexLog = [...days.values()].sort((a, b) => a.d < b.d ? -1 : 1);
}
function flexOf(m) { return state.flexLog.filter(x => m.f.some(k => x[k] != null)); }
function flexLast(k) { const l = state.flexLog.filter(x => x[k] != null); return l.length ? l[l.length - 1][k] : null; }
function flexFirst(k) { const x = state.flexLog.find(y => y[k] != null); return x ? x[k] : null; }
// İlk ölçüme göre fark (cm, + = gelişti); alan verilmezse iki tarafın ortalaması. Tek ölçüm: null
function flexDiff(m, k) {
  const l = (k ? [k] : m.f).filter(f => state.flexLog.filter(x => x[f] != null).length > 1).map(f => (flexLast(f) - flexFirst(f)) * (m.up ? 1 : -1));
  return l.length ? l.reduce((a, b) => a + b, 0) / l.length : null;
}
function flexDiffHtml(m, k) {
  const d = flexDiff(m, k), fs = k ? [k] : m.f; if (d == null) return { up: false, txt: fs.some(f => flexLast(f) != null) ? t("İlk ölçüm yapıldı") : t("Henüz ölçülmedi") };
  if (Math.abs(d) < 1) return { up: false, txt: t("İlk ölçümle aynı") };
  if (d > 0) return { up: true, txt: t("{n} gelişti", { n: fmtLen(d) + "\u00a0" + lenUnit() }) };
  return { up: false, txt: t("İlk: {n}", { n: fs.map(flexFirst).filter(v => v != null).map(fmtLen).join(" · ") + " " + lenUnit() }) };
}
function flexSpark(m, k) {
  const fs = k ? [k] : m.f.filter(f => flexLast(f) != null), l = state.flexLog.filter(x => fs.length && fs.every(f => x[f] != null)).slice(-12);
  return pSpark(l.map(x => fs.reduce((a, f) => a + x[f], 0) / fs.length * (m.up ? 1 : -1)), "var(--t-acc-text)");
}

// ---- Mobilite'nin en altı
function flexHomeHtml() {
  if (!state.flexLog.length) return `<button type="button" id="flexRow" onclick="flexOpen(0)" aria-haspopup="dialog" class="yz-ask mt-2.5"><span class="yz-ic">${svgI("ruler", 21)}</span><span class="flex-1 min-w-0"><strong>${t("Esnekliğini ölç")}</strong><small>${t("Ayda bir, 3 kolay ölçüm. Bir mezura yeter.")}</small></span>${svgI("chevR", 20)}</button>`;
  const ago = mobDaysAgo(state.flexLog[state.flexLog.length - 1].d);
  return `<div id="flexCard"><div class="m-lbl">${t("Esneklik")}</div><div class="es-in">${FLEX.map((m, i) => {
    const d = flexDiffHtml(m), v = m.f.map(flexLast), any = v.some(x => x != null);
    return `<button type="button" data-flex="${m.k}" onclick="flexOpen(${i}, true)" aria-haspopup="dialog" class="es-row"><span class="n"><b>${t(m.ad)}</b><small class="${d.up ? "up" : ""}">${esc(d.txt)}</small></span>${flexSpark(m)}<span class="es-v"><b class="t-display">${any ? v.map(x => x == null ? "—" : fmtLen(x)).join(" · ") : "—"}</b>${any ? `<i>${lenUnit()}</i>` : ""}${any && v.length > 1 ? `<small>${t("sağ · sol")}</small>` : ""}</span></button>`; }).join("")}
    <div class="es-ft"><span>${t("Son ölçüm: {d}", { d: lowerL(ago == null ? fmtDate(keyToDate(state.flexLog[state.flexLog.length - 1].d).getTime()) : mobAgoText(ago)) })}</span><button type="button" id="flexAgain" onclick="flexOpen(0)">${t("Yeniden ölç")}</button></div></div></div>`;
}

// ---- Pencere. one: yalnız bu ölçüm (gelişim + bugünkü değer); yoksa üç ölçüm sırayla
let flex = null;   // { i, one, how, old }
function flexArt(m) {
  const u = lenUnit(), T = w => `style="stroke:var(--t-acc-text)" stroke-width="${w}" stroke-linecap="round"`, L = (a, b, c, d, w) => `<line x1="${a}" y1="${b}" x2="${c}" y2="${d}" ${T(w)}/>`;
  const dash = (a, b, c, d) => `<line x1="${a}" y1="${b}" x2="${c}" y2="${d}" style="stroke:var(--t-acc-text)" stroke-width="3" stroke-dasharray="6.6 6" opacity=".8"/>`, lab = (x, y, a) => `<text x="${x}" y="${y}" text-anchor="${a}" class="es-q" style="fill:var(--t-acc-text)">? ${u}</text>`;
  const img = (ad, x, w) => `<image href="img/esneklik/${ad}.webp" x="${x}" y="0" width="${w}" height="576"/>`, svg = (vb, s) => `<div class="es-art"><svg viewBox="${vb}" role="img" aria-label="${esc(t("{ad}: nasıl ölçülür", { ad: t(m.ad) }))}">${s}</svg></div>`;
  if (m.k === "reach") return svg("0 165 660 372", img("uzanma", 70, 512) + dash(484, 384, 484, 500) + dash(526, 384, 526, 500) + L(484, 509, 526, 509, 4) + L(484, 496, 484, 522, 4) + L(526, 496, 526, 522, 4) + lab(558, 517, "start"));
  if (m.k === "ankle") return svg("0 222 620 340", img("bilek", 40, 620) + `<rect x="0" y="521" width="620" height="3" style="fill:var(--t-faint)" opacity=".6"/><rect x="519" y="222" width="20" height="301" style="fill:var(--t-faint)"/>` + L(456, 539, 518, 539, 4) + L(456, 526, 456, 552, 4) + L(518, 526, 518, 552, 4) + lab(440, 549, "end"));
  return svg("0 18 620 330", img("omuz", 54, 512) + dash(118, 76, 238, 76) + dash(118, 256, 200, 256) + L(112, 76, 112, 256, 4) + L(99, 76, 125, 76, 4) + L(99, 256, 125, 256, 4) + lab(94, 174, "end"));
}
function flexToday() { return state.flexLog.find(x => x.d === todayStr()) || null; }
function flexOpen(i, one) { flex = { i, one: !!one, how: false, old: false }; flexDraw(); openModal("flexModal"); $("flexBody").scrollTop = 0; }
function flexDraw() {
  const m = FLEX[flex.i], one = flex.one, day = flexToday(), l = flexOf(m), two = m.f.length > 1, side = [t("Sağ"), t("Sol")];
  const box = (k, j) => `<label class="es-bx ${two ? "two" : ""}">${two ? `<span class="s">${side[j]}</span>` : ""}<input type="text" inputmode="decimal" enterkeyhint="done" data-flex-in="${k}" value="${day && day[k] != null ? esc(fmtLen(day[k])) : ""}" placeholder="—" aria-label="${esc(t(m.ad) + (two ? ", " + side[j] : ""))}, ${lenUnit()}" onkeydown="if (event.key === 'Enter') this.blur()"><span class="u">${lenUnit()}</span></label>`;
  const boxes = `<span class="es-lb">${one ? t("Bugünkü ölçüm") + (two && m.k !== "ankle" ? " · " + lowerL(t(m.kutu)) : "") : t(m.kutu)}</span>${two ? `<div class="es-g">${m.f.map(box).join("")}</div>` : box(m.f[0], 0)}`;
  const steps = `<ol class="es-st">${m.adim.map((s, j) => `<li><i>${j + 1}</i><span>${t(s)}</span></li>`).join("")}</ol>`, note = `<p class="es-nt">${t("Zorlama; ağrı olursa bırak.")}</p>`;
  const head = `<div class="es-hd"><div class="min-w-0"><h3 id="flexTitle" class="text-xl font-bold">${t(m.ad)}</h3><p>${t(one && m.kisa ? m.kisa : m.alt)}</p></div>${one ? "" : `<span class="c">${flex.i + 1} / ${FLEX.length}</span>`}<button type="button" onclick="closeModal('flexModal')" aria-label="${t("Kapat")}" class="es-x">${svgI("x", 20, 2.2)}</button></div>`;
  const tiles = l.length ? `<div class="${two ? "es-g" : ""}">${m.f.map((k, j) => { const v = flexLast(k), d = flexDiffHtml(m, k); return `<div class="es-tl"><div class="k"><span>${two ? side[j] : t("Son ölçüm")}</span>${flexSpark(m, k)}</div><div class="v"><b class="t-display">${v == null ? "—" : fmtLen(v)}</b> ${lenUnit()}</div><div class="d ${d.up ? "up" : ""}">${esc(d.txt)}</div></div>`; }).join("")}</div><div class="h-2.5"></div>` : "";
  const fold = (id, ad, n, h) => `<button type="button" class="es-fold" aria-expanded="${flex[id]}" onclick="flexFold('${id}', this)">${ad}<span>${n}${svgI("chevD", 18)}</span></button><div class="fold ${flex[id] ? "open" : ""}"><div>${h}</div></div>`;
  const old = l.slice().reverse().map(x => `<div class="es-old"><span class="flex-1 min-w-0">${fmtDate(keyToDate(x.d).getTime())}</span><b>${m.f.map(k => x[k] == null ? "—" : fmtLen(x[k])).join(" · ")} ${lenUnit()}</b><button type="button" onclick="flexDel('${x.d}')" aria-label="${esc(t("{d} ölçümünü sil", { d: fmtDate(keyToDate(x.d).getTime()) }))}">${svgI("trash", 18, 1.9)}</button></div>`).join("");
  $("flexBody").classList.toggle("run", !one);
  $("flexBody").innerHTML = one ? head + tiles + flexArt(m) + boxes + note + `<div class="h-3.5"></div>` + fold("how", t("Nasıl ölçülür?"), "", steps + `<div class="h-3"></div>`) + (l.length ? fold("old", t("Önceki ölçümler"), l.length + " ", old) : "") : head + flexArt(m) + steps + boxes + note;
  $("flexFoot").innerHTML = `<div class="es-bt"><button type="button" onclick="${one ? "closeModal('flexModal')" : "flexNext()"}" class="m-btn ghost">${one ? t("Vazgeç") : t("Geç|ölçüm")}</button><button type="button" id="flexSave" onclick="flexSave()" class="m-btn pri">${t("Kaydet")}</button></div>`;
}
function flexFold(id, b) { flex[id] = !flex[id]; b.setAttribute("aria-expanded", flex[id]); b.nextElementSibling.classList.toggle("open", flex[id]); }
function flexNext() {
  if (flex.i + 1 >= FLEX.length) { closeModal("flexModal"); return; }
  flex.i++; flexDraw(); $("flexBody").scrollTop = 0;
  if (animOK()) animPush([...$("flexBody").children], 1);
  $("flexTitle").tabIndex = -1; $("flexTitle").focus({ preventScroll: true });
}
function flexSave() {
  const m = FLEX[flex.i], day = flexToday(), got = {}; let any = false, bad = null;
  document.querySelectorAll("#flexBody [data-flex-in]").forEach(e => {
    const s = e.value.trim(), k = e.dataset.flexIn; if (!s) return;
    any = true;
    if (day && day[k] != null && s === fmtLen(day[k])) return;   // dokunulmayan değer kaymaz (in ↔ cm)
    const v = num(dispToCm(num(s, NaN)), NaN); if (!isFinite(v) || v < 0 || v > FLEX_MAX) bad = bad || e; else got[k] = round2(v);
  });
  if (bad) { toast(t("0 ile {n} arasında bir sayı yaz.", { n: fmtLen(FLEX_MAX) + " " + lenUnit() }), "error"); bad.focus(); return; }
  if (!any) { toast(t("Önce ölçtüğün sayıyı yaz."), "error"); return; }
  if (Object.keys(got).length) {
    const o = day || { d: todayStr() }; Object.assign(o, got);
    if (!day) { state.flexLog.push(o); state.flexLog.sort((a, b) => a.d < b.d ? -1 : 1); }
  }
  const last = flex.one || flex.i + 1 >= FLEX.length;
  if (last) { closeModal("flexModal"); renderAll(); toast(t("Ölçüm kaydedildi")); } else { renderAll(); flexNext(); }
}
function flexDel(d) {   // yalnız açık olan ölçüm silinir, o günün öbür ölçümleri durur
  const x = state.flexLog.find(y => y.d === d); if (!x) return;
  snapshot(); FLEX[flex.i].f.forEach(k => { delete x[k]; });
  if (Object.keys(x).length < 2) state.flexLog = state.flexLog.filter(y => y !== x);
  const typed = d === todayStr() ? [] : [...document.querySelectorAll("#flexBody [data-flex-in]")].map(e => [e.dataset.flexIn, e.value]);   // kutuya yazılmış yeni ölçüm silinmesin
  flexDraw(); typed.forEach(([k, v]) => { document.querySelector(`#flexBody [data-flex-in="${k}"]`).value = v; }); renderAll(); offerUndo(t("Ölçüm silindi"), null, "");
}
