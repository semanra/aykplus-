// ============================================================================
// v97 — YAPILIŞ ADIMLARININ EKRANI. Metinler: 51-hareket-rehberi.js (exGuide).
// (1) Hareket seçenekleri penceresinde (openExSheet) görselin altında kapalı satır, dokununca yerinde açılır.
// (2) Hareketler listesinde satıra dokununca bilgi penceresi (#exInfoModal): görsel, kaslar, son yapılan, adımlar.
// Rehberi olmayan harekette (özel ad, kardiyo) adım bölümü hiç çizilmez.
// ============================================================================
function guideStepsHtml(g) {
  return `<ol>${g.steps.map(x => `<li>${esc(x)}</li>`).join("")}</ol><p class="m-guide-w">${esc(t("Dikkat: {uyari}", { uyari: g.warn }))}</p>`;
}
function exGuideRowHtml(name) {
  const g = exGuide(name); if (!g) return "";
  return `<div class="ex-guide" data-ex-guide><button type="button" aria-expanded="false" onclick="exGuideToggle(this)" class="w-full min-h-[60px] px-2.5 py-2 flex items-center gap-3.5 text-left">
      <span class="w-10 h-10 shrink-0 rounded-xl bg-[var(--t-elev2)] flex items-center justify-center" style="color:var(--t-acc-text)">${svgI("list", 20, 2.1)}</span>
      <span class="flex-1 min-w-0 flex flex-col gap-0.5"><span class="text-[15px] font-semibold">${t("Nasıl yapılır")}</span><span class="text-xs t-muted">${tn(g.steps.length, "{n} adım ve dikkat notu")}</span></span>
      <span class="fold-chev t-dim">${svgI("chevD", 18)}</span></button>
    <div class="fold"><div><div class="m-guide ex-guide-b">${guideStepsHtml(g)}</div></div></div></div>`;
}
function exGuideToggle(btn) {
  const box = btn.parentElement, fold = box.querySelector(".fold"), open = !fold.classList.contains("open");
  fold.classList.toggle("open", open); btn.querySelector(".fold-chev").classList.toggle("open", open);
  btn.setAttribute("aria-expanded", open);
  if (!open) return;
  animGuideIn(box);
  setTimeout(() => { if (box.isConnected && fold.classList.contains("open")) box.scrollIntoView({ block: "nearest", behavior: animOK() ? "smooth" : "auto" }); }, animOK() ? 340 : 0);   // açılan adımlar ekranın altında kalmasın
}

let exInfoName = "";
function openExInfo(name) {
  exInfoName = name;
  const cardio = detectKind(name) === "cardio", sec = cardio ? "cardio" : libSectionOf(name, libMuscleHint(name)), g = exGuide(name), h = historyFor(name), last = h[h.length - 1];
  const more = cardio ? "" : secondaryMuscles(name, sec).map(muscleL).join(", "), eq = libEquipsOf(name).map(libEquipL).join(", ");
  const row = (a, b) => `<dt>${a}</dt><dd>${b}</dd>`;
  $("exInfoBody").innerHTML = `<div class="flex items-start gap-2 px-1"><div class="flex-1 min-w-0"><h3 id="exInfoTitle" class="text-xl font-bold leading-snug [overflow-wrap:anywhere]">${esc(exNameL(name))}</h3>${eq ? `<div class="text-[13px] t-muted">${esc(eq)}</div>` : ""}</div>
      <button type="button" id="exInfoFav" onclick="exInfoFavTap()" data-fav-key="${esc(exKey(name))}" class="w-11 h-11 -mt-1.5 shrink-0 rounded-xl flex items-center justify-center"></button></div>
    ${exImgBigHtml(name, "exInfoImg", "ex-info-img mb-1") || '<div class="h-3"></div>'}
    <dl class="ex-info px-1 pb-3">${cardio ? row(t("Tür"), t("Kardiyo")) : sec === "other" ? "" : row(t("Ana kas"), esc(muscleL(sec)))}${more ? row(t("Yardımcı|kas"), esc(more)) : ""}${row(t("Son yapılan"), last ? `${esc(sessionSummary(last))} · <span class="whitespace-nowrap">${esc(fmtDate(last.ts))}</span>` : t("Henüz yapılmadı"))}</dl>
    ${exNote(name) ? `<div class="px-1 pb-3">${exNoteLine(name, "text-[13px]")}</div>` : ""}
    ${g ? `<div class="m-guide ex-guide-in" data-ex-guide><div class="m-guide-h">${t("Nasıl yapılır")}</div>${guideStepsHtml(g)}</div>` : ""}`;
  $("exInfoFoot").innerHTML = `<div class="grid grid-cols-[1fr_1.6fr] gap-2"><button type="button" onclick="closeModal('exInfoModal')" class="t-btn-ghost min-h-[52px] rounded-2xl text-[15px]">${t("Kapat")}</button>
      <button type="button" onclick="exInfoAdd()" class="pg-btn min-h-[52px] py-1.5 px-2 rounded-2xl flex flex-col items-center justify-center leading-tight min-w-0"><span class="text-[15px]">${t("Programa ekle")}</span><span class="text-[12px] font-semibold truncate max-w-full">${esc(activeDay().name)}</span></button></div>`;
  exInfoFavPaint();
  $("exInfoBody").scrollTop = 0;
  openModal("exInfoModal");
  animGuideIn($("exInfoBody"), 180);
}
function exInfoFavPaint() {
  const on = isFavExercise(exInfoName), b = $("exInfoFav");
  b.setAttribute("aria-pressed", on); b.setAttribute("aria-label", on ? t("Favorilerden çıkar") : t("Favorilere ekle"));
  b.style.color = on ? "var(--t-warn-mid)" : "var(--t-dim)";
  b.innerHTML = `<svg width="22" height="22" viewBox="0 0 24 24" fill="${on ? "currentColor" : "none"}" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${ICON.star}"></path></svg>`;
}
function exInfoFavTap() { libToggleFav(exInfoName); exInfoFavPaint(); }
function exInfoAdd() { closeModal("exInfoModal"); openExerciseModal({ name: exInfoName, kind: detectKind(exInfoName) }); }

/* v97 ANİM: yapılış adımları */
// Adımlar yukarıdan aşağı sırayla belirir, en sonda "Dikkat" notu.
function animGuideIn(box, delay = 80) {
  if (!animOK() || !box) return;
  box.querySelectorAll("[data-ex-guide] li, .fold li, .m-guide-w").forEach((el, i) => animPlay(el, [{ opacity: 0, transform: "translateY(8px)" }, { opacity: 1, transform: "none" }], { duration: 280, delay: delay + i * 60, easing: ANIM_EASE, fill: "backwards" }));
}
