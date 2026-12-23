// ============================================================================
// v97 — PROFİL → HATIRLATMALAR ekranı (yalnız iPhone uygulaması). Motor ve bildirim yazıları: 52-hatirlatma.js.
// Satırlar bir kez kurulur (dil veya takviye listesi değişince yeniden), sonra yalnız değişen parçalar güncellenir (remPaint):
// anahtar ve açılma animasyonu bozulmaz, saat seçici açıkken kapanmaz. Aynı anda tek satır açık durur (remFold).
// ============================================================================
const REM_ROWS = {
  workout: { icon: "dumbbell", title: () => t("Antrenman günü"), sub: () => t("Antrenman yapacağın günler.") },
  weigh: { icon: "scale", title: () => t("Tartılma"), sub: () => t("Kilonu düzenli kaydetmek için.") },
  am: { icon: "sun", title: () => t("Sabah takviyeleri"), sub: null },
  mid: { icon: "zap", title: () => t("Gün içi takviyeleri"), sub: null },
  pm: { icon: "moon", title: () => t("Akşam takviyeleri"), sub: null },
  water: { icon: "drop", title: () => t("Su iç"), sub: () => t("Gün içinde ara ara hatırlatır.") }
};
let remFold = "", remShell = "", remWarned = false;
function remR(key) { return state.settings.reminders[key]; }
function remScreenOpen() { return profileIsOpen() && (pfSec === "rem" || pfFlat()) && isNative(); }
function remDaysText(days) {
  if (days.length === 7) return t("Her gün");
  if (days.join() === "1,2,3,4,5") return t("Hafta içi");
  if (days.join() === "6,7") return t("Hafta sonu");
  return days.map(d => dayShort()[d - 1]).join(", ");
}
function remSumText(key) {
  const r = remR(key);
  if (!r.on) return REM_ROWS[key].sub ? REM_ROWS[key].sub() : remListText(remSupps(key).map(s => s.name)) || t("Takviye seçilmedi");
  if (REM_SUPP_KEYS.includes(key) && !remSupps(key).length) return t("Takviye seçilmedi");
  return remDaysText(r.days) + " · " + (key === "water" ? t("günde {n} kez", { n: String(remTimes("water").length) }) : r.at);
}
function remDayName(i) { return fmtDay(new Date(2026, 0, 5 + i, 12), { weekday: "long" }); }
function remPanelHtml(key) {
  const r = remR(key), time = (field, label) => `<label class="flex items-center justify-between gap-3 min-h-[48px]"><span class="text-[15px] text-[var(--t-text2)]">${label}</span>
      <input type="time" class="t-in rem-time" data-rem-time="${field}" data-fk="rem-${key}-${field}" value="${r[field]}" oninput="remTime('${key}', '${field}', this)" onchange="remTime('${key}', '${field}', this)" onblur="remTimeBlur('${key}', '${field}', this)" /></label>`;
  const days = `<div class="rem-days" role="group" aria-label="${esc(t("Günler"))}">${dayShort().map((d, i) => `<button type="button" class="rem-day" data-rem-day="${i + 1}" aria-label="${esc(remDayName(i))}" onclick="remDay('${key}', ${i + 1})"><span>${d}</span></button>`).join("")}</div>`;
  const picks = REM_SUPP_KEYS.includes(key) ? `<div class="space-y-2"><div class="text-[13px] font-semibold text-[var(--t-muted)]">${t("Bu vakitte aldıkların")}</div>
      <div class="flex flex-wrap gap-2">${state.supplementList.map((s, i) => `<button type="button" class="rem-chip" data-rem-pick="${i}" onclick="remPick('${key}', ${i})"><i>${svgI("check", 13, 3.2)}</i><span>${esc(s.name)}</span></button>`).join("")}</div></div>` : "";
  const when = key === "water" ? `<div class="space-y-2">${time("from", t("Başlangıç|su"))}${time("to", t("Bitiş|su"))}
      <div class="t-seg grid-cols-3" role="group" aria-label="${esc(t("Ne sıklıkta"))}">${REM_EVERY.map(n => `<button type="button" data-rem-every="${n}" onclick="remEvery(${n})">${t("{n} saatte bir", { n: String(n) })}</button>`).join("")}</div></div>` : time("at", t("Saat"));
  return `${picks}${days}${when}
    <div class="space-y-1.5"><div class="text-[13px] font-semibold text-[var(--t-muted)]">${t("Böyle görünecek")}</div>
      <div class="rem-prev" data-rem-prev><img src="icon-192.png" alt="" width="38" height="38" /><span class="min-w-0 flex-1"><b data-rem-pt></b><span data-rem-pb></span></span></div></div>`;
}
function remRowHtml(key) {
  const x = REM_ROWS[key], ttl = x.title();
  return `<div class="rem-row" data-rem="${key}" data-pf-row>
      <div class="flex items-center gap-3 min-h-[66px] pl-4 pr-3.5 py-2">
        <button type="button" onclick="remTap('${key}')" class="flex-1 min-w-0 min-h-[50px] flex items-center gap-3 text-left" aria-controls="remP_${key}">
          <span class="pf-ic rem-ic">${svgI(x.icon, 20, 1.9)}</span>
          <span class="min-w-0 flex-1"><span class="block text-[15px] font-semibold text-[var(--t-text)]" data-pf-title>${ttl}</span><span class="rem-sr">${t("Hatırlatma bildirimi")}</span><span class="block text-[13px] leading-snug text-[var(--t-dim)]" data-rem-sum></span></span>
          <span class="rem-chev">${svgI("chevD", 18, 2.2)}</span>
        </button>
        <label class="shrink-0 h-[50px] flex items-center"><input type="checkbox" role="switch" class="t-sw" aria-label="${esc(ttl)}" onchange="remSet('${key}', this.checked)" /></label>
      </div>
      <div class="rem-fold" id="remP_${key}"><div><div class="px-4 pb-4 pt-1 space-y-3.5" data-rem-panel>${remPanelHtml(key)}</div></div></div>
    </div>`;
}
function remShellHtml() {
  const card = (label, keys, foot) => `<section class="space-y-2.5"><div class="t-label">${label}</div><div class="t-card rounded-[22px] overflow-hidden">${keys.map(remRowHtml).join("")}</div>${foot ? `<p class="px-4 text-[13px] text-[var(--t-dim)]">${foot}</p>` : ""}</section>`;
  const supp = state.supplementList.length ? card(t("Takviyeler"), REM_SUPP_KEYS, t("Bildirimde yalnız o gün henüz işaretlemediklerin yazar; hepsi tamamsa bildirim gelmez.") + `<span id="remOff" class="hidden mt-1 font-semibold text-[var(--t-warn-mid)]"></span>`)
    : `<section class="space-y-2.5"><div class="t-label">${t("Takviyeler")}</div><div class="t-card rounded-[22px] p-4 space-y-3" data-pf-row><p class="text-[14px] text-[var(--t-text2)]">${t("Takviye listen boş. Önce kullandığın takviyeleri ekle, sonra hatırlatmasını burada aç.")}</p>
        <button type="button" onclick="remGoSupps()" class="t-btn-ghost w-full min-h-[48px] rounded-2xl text-[15px]">${t("Takviye ekle")}</button></div></section>`;
  return `<div id="remDenied"></div>${card(t("Antrenman ve tartı"), ["workout", "weigh"], t("O gün zaten yaptıysan hatırlatma gelmez."))}${supp}${card(t("Su"), ["water"], t("Günlük su hedefine ulaşınca o gün durur. Uygulamayı birkaç gün hiç açmazsan su hatırlatması ara verir, açınca sürer."))}`;
}
function remDeniedHtml() {
  return `<div class="bg-[var(--t-warn-bg)] border border-[var(--t-warn-line)] rounded-2xl p-3.5 space-y-3" role="status">
      <div class="flex gap-3"><span class="shrink-0 text-[var(--t-warn-icon)] pt-0.5">${svgI("bellOff", 22, 2)}</span>
      <p class="text-[13px] leading-snug text-[var(--t-warn-hi)] min-w-0"><b class="block text-[15px]">${t("Bildirimler kapalı")}</b>${t("Hatırlatmaların gelmesi için iPhone'da Ayarlar → Bildirimler → AYK+ yolundan izin ver.")}</p></div>
      ${remSettingsOk() ? `<button type="button" onclick="remOpenSettings()" class="w-full min-h-[44px] rounded-xl bg-[var(--t-warn-hi)] text-[var(--t-warn-bg)] text-[14px] font-bold">${t("Ayarları aç")}</button>` : ""}</div>`;
}
// Kabuk: ekran açılınca, dil veya takviye listesi değişince. Renk ve seçimler remPaint'te.
function remRender() {
  const box = $("remBox"); if (!box || !isNative()) return;
  const key = curLang() + "|" + state.supplementList.map(s => s.id + ":" + s.name).join("|");
  if (remShell !== key || !box.firstElementChild) { remShell = key; box.innerHTML = remShellHtml(); }
  remPaint();
}
function remPaint() {
  const box = $("remBox"); if (!box || !box.firstElementChild) return;
  REM_KEYS.forEach(key => {
    const row = box.querySelector(`[data-rem="${key}"]`); if (!row) return;
    const r = remR(key), open = r.on && remFold === key, set = (el, v) => { if (el && el.textContent !== v) el.textContent = v; };
    const sw = row.querySelector(".t-sw"); if (sw.checked !== r.on) sw.checked = r.on;
    row.classList.toggle("on", r.on); row.classList.toggle("open", open);
    row.querySelector("button[aria-controls]").setAttribute("aria-expanded", open);
    const sum = row.querySelector("[data-rem-sum]"), empty = REM_SUPP_KEYS.includes(key) && !remSupps(key).length;
    set(sum, remSumText(key)); sum.classList.toggle("rem-warn", r.on && empty);
    row.querySelectorAll("[data-rem-day]").forEach(b => b.setAttribute("aria-pressed", r.days.includes(+b.dataset.remDay)));
    row.querySelectorAll("[data-rem-every]").forEach(b => { const on = +b.dataset.remEvery === r.every; b.classList.toggle("on", on); b.setAttribute("aria-pressed", on); });
    row.querySelectorAll("[data-rem-pick]").forEach(b => { const s = state.supplementList[+b.dataset.remPick]; b.setAttribute("aria-pressed", !!s && remSuppIn(key, s)); });
    row.querySelectorAll("[data-rem-time]").forEach(i => { if (i !== document.activeElement && i.value !== r[i.dataset.remTime]) i.value = r[i.dataset.remTime]; });
    const next = remNext(key);
    row.querySelector("[data-rem-prev]").parentElement.classList.toggle("hidden", empty);
    if (!empty) { const [a, b] = remTexts(key, next.at, next.now, next.n); set(row.querySelector("[data-rem-pt]"), a); set(row.querySelector("[data-rem-pb]"), b); }
  });
  const off = $("remOff");
  if (off) {   // hiçbir vakitte seçili olmayan takviye sessizce unutulmasın
    const l = state.supplementList.filter(s => !REM_SUPP_KEYS.some(k => remSuppIn(k, s))), on = l.length > 0 && REM_SUPP_KEYS.some(k => remR(k).on);
    off.classList.toggle("hidden", !on); off.classList.toggle("block", on);
    off.textContent = on ? t("Hatırlatılmayacak: {liste}", { liste: remListText(l.map(s => s.name)) }) : "";
  }
  const den = $("remDenied"), show = remPerm === "denied" && REM_KEYS.some(k => remR(k).on);
  if (show !== !!den.firstElementChild) { den.innerHTML = show ? remDeniedHtml() : ""; if (show) animRemDrop(den.firstElementChild); }
}
// Örnek yazı için bu satırın bir sonraki bildirimi (kapalı izin / yapılmış iş fark etmez)
function remNext(key) {
  const now = Date.now(), b = new Date(now), r = remR(key);
  for (let i = 0; i < 8; i++) for (const [n, tm] of remTimes(key).entries()) {
    const d = new Date(b.getFullYear(), b.getMonth(), b.getDate() + i, +tm.slice(0, 2), +tm.slice(3));
    if (d.getTime() > now && r.days.includes((d.getDay() + 6) % 7 + 1)) return { at: d.getTime(), now: remDayOf(d.getTime()) === logicalToday() && !remDone(key), n };
  }
  return { at: now, now: false, n: 0 };
}
function remChanged() { renderAll(); remPaint(); }

// ---- Dokunuşlar ----
function remTap(key) {
  if (!remR(key).on) { remSet(key, true); return; }
  remOpenRow(key, remFold !== key, remPaint);
}
// Satırı açar / kapatır. Öteki satır kapanırken dokunulan satır parmağın altından kaymaz (kaydırma eşlik eder);
// açılan ayarlar ekranın altında kalırsa sonunda görünür alana çekilir.
function remOpenRow(key, open, draw) {
  const row = document.querySelector(`#remBox [data-rem="${key}"]`), sc = $("pfScroll"), y0 = row ? row.getBoundingClientRect().top : 0;
  remFold = open ? key : remFold === key ? "" : remFold;
  draw();
  if (!open || !row) return;
  animRemPanel(key);
  const hold = () => { const d = row.getBoundingClientRect().top - y0; if (Math.abs(d) > 0.5) sc.scrollTop += d; };
  const show = () => {
    if (!row.isConnected || remFold !== key) return;
    const r = row.getBoundingClientRect(), v = sc.getBoundingClientRect(), pad = 12, over = r.bottom + pad - v.bottom, room = r.top - pad - v.top;
    const by = room < 0 ? room : over > 0 ? Math.min(over, room) : 0;
    if (Math.abs(by) > 1) sc.scrollBy({ top: by, behavior: animOK() ? "smooth" : "auto" });
  };
  if (!animOK()) { hold(); show(); return; }
  const end = performance.now() + 350, step = () => { hold(); if (performance.now() < end) requestAnimationFrame(step); else show(); };
  requestAnimationFrame(step);
}
async function remSet(key, on) {
  remR(key).on = !!on;
  remOpenRow(key, !!on, remChanged);
  if (!on) return;
  const denied = (await remAskPerm()) === "denied";
  remPaint();   // izin yoksa üstte uyarı kartı
  if (!denied) return;
  if (remWarned) { toast(t("Bildirimler kapalı"), "error"); return; }   // pencere her anahtarda yeniden çıkmaz
  remWarned = true;
  const ok = remSettingsOk();
  const go = await uiAsk({ title: t("Bildirimler kapalı"), message: t("Hatırlatmaların gelmesi için iPhone'da Ayarlar → Bildirimler → AYK+ yolundan izin ver."), ok: ok ? t("Ayarları aç") : t("Tamam"), cancel: ok ? t("Şimdi değil") : null });
  if (go && ok) remOpenSettings();
}
function remDay(key, d) {
  const r = remR(key), on = r.days.includes(d), el = document.querySelector(`#remBox [data-rem="${key}"] [data-rem-day="${d}"]`);
  if (on && r.days.length === 1) { animRemNo(el); toast(t("En az bir gün seçili kalmalı."), "error"); return; }
  r.days = REM_ALL_DAYS.filter(n => (n === d ? !on : r.days.includes(n)));
  remChanged(); animRemPop(el); animRemText(key);
}
function remTime(key, field, el) {
  if (!remTimeOk(el.value) || remR(key)[field] === el.value) return;   // iPhone'da "Temizle": eski saat kalır (remTimeBlur geri yazar)
  remR(key)[field] = el.value;
  remChanged(); animRemText(key);
}
function remTimeBlur(key, field, el) {
  const r = remR(key);
  if (key === "water" && r.to < r.from) {   // seçerken değil, kutudan çıkınca. Girilen saat kalır, öteki bir aralık öteye kayar
    const h = +r[field].slice(0, 2) + (field === "from" ? r.every : -r.every), m = r[field].slice(3);
    r[field === "from" ? "to" : "from"] = h > 23 ? "23:59" : h < 0 ? "00:00" : String(h).padStart(2, "0") + ":" + m;
  }
  remChanged();
  setTimeout(remPaint, 0);   // odak artık kutuda değil: kayıtlı saat yazılır
}
function remEvery(n) { remR("water").every = REM_EVERY.includes(n) ? n : 3; remChanged(); animRemText("water"); }
// Bir takviye tek vakitte durur (günde bir kez işaretleniyor): burada seçilince öteki vakitten buraya taşınır.
function remPick(key, i) {
  const s = state.supplementList[i]; if (!s) return;
  const on = remSuppIn(key, s), own = remSuppSlot(s), from = REM_SUPP_KEYS.find(k => k !== key && remSuppIn(k, s));
  remSuppFree(s.id);   // başka vakte alınmışsa işareti kalkınca kendi vaktine döner
  if (own === key ? on : !on) remR(own).skip.push(s.id);
  if (!on && own !== key) remR(key).add.push(s.id);
  if (on && own !== key) toast(t("{ad} yeniden şurada: {vakit}", { ad: remListText([s.name]), vakit: REM_ROWS[own].title() }));
  if (!on && from) toast(t("{ad} buraya taşındı", { ad: remListText([s.name]) }));
  remChanged();
  animRemPop(document.querySelector(`#remBox [data-rem="${key}"] [data-rem-pick="${i}"]`)); animRemText(key);
}
function remGoSupps() { closeProfile(); state.nutriView = "today"; switchTab("nutrition"); suppEdit = true; renderAll(); requestAnimationFrame(() => { $("suppCard").scrollIntoView({ block: "center" }); animFlash("#suppCard"); }); }
function remSettingsOk() { const p = quickPlugin(); return !!(p && p.openSettings); }
function remOpenSettings() { const p = quickPlugin(); if (p && p.openSettings) Promise.resolve(p.openSettings()).catch(e => diagLog("ayar-ac", e)); }
// Bölüm açılınca / telefon ayarlarından dönünce: izin okunur. Hatırlatma açık ama izin hiç sorulmamışsa (yedekten geldi) burada sorulur.
async function remScreenBack() {
  if (!remScreenOpen()) return;
  const p = await remReadPerm();
  if (p === "prompt" && remScreenOpen() && REM_KEYS.some(k => remR(k).on)) await remAskPerm();
  remPaint();
}

/* v97 ANİM: hatırlatma */
// Panel açılınca içi sırayla belirir, örnek bildirim kilit ekranındaki gibi yukarıdan iner; gün ve takviye "pıt" yapar.
function animRemPanel(key) {
  if (!animOK()) return;
  const p = document.querySelector(`#remBox [data-rem="${key}"] [data-rem-panel]`); if (!p) return;
  [...p.children].forEach((el, i) => animPlay(el, [{ opacity: 0, transform: "translateY(8px)" }, { opacity: 1, transform: "none" }], { duration: 260, delay: 60 + i * 50, easing: ANIM_EASE, fill: "backwards" }));
  animPlay(p.querySelector("[data-rem-prev]"), [{ opacity: 0, transform: "translateY(-14px) scale(.96)" }, { opacity: 1, transform: "none" }], { duration: 420, delay: 240, easing: "cubic-bezier(.34, 1.3, .64, 1)", fill: "backwards" });
}
function animRemPop(el) { if (el && animOK()) animPlay(el, [{ transform: "scale(.9)" }, { transform: "scale(1.05)", offset: 0.55 }, { transform: "none" }], { duration: 260, easing: "ease-out" }); }
function animRemNo(el) { if (el && animOK()) animPlay(el, [{ transform: "none" }, { transform: "translateX(-5px)" }, { transform: "translateX(5px)" }, { transform: "translateX(-3px)" }, { transform: "none" }], { duration: 280 }); }
function animRemText(key) {
  if (!animOK()) return;
  document.querySelectorAll(`#remBox [data-rem="${key}"] [data-rem-sum], #remBox [data-rem="${key}"] [data-rem-prev] > span`).forEach(el => animPlay(el, [{ opacity: 0.25 }, { opacity: 1 }], { duration: 260, easing: "ease-out" }));
}
function animRemDrop(el) { if (el && animOK()) animPlay(el, [{ opacity: 0, transform: "translateY(-10px)" }, { opacity: 1, transform: "none" }], { duration: 300, easing: ANIM_EASE }); }
