// ============================================================================
// v97 — PROGRAMI GÖNDER / PROGRAM EKLE pencereleri (#programModal). Dosya kuralları: 53-program.js.
// Gelen dosya üç yoldan açılır: Programım → "Program ekle", iPhone'da .aykprogram dosyasına dokunmak (quickTake), web'de dosya seçmek.
// ============================================================================
let progDlg = null;       // { mode: "send" | "add", days, on: Set(sıra) }; pencere kapalıyken null
let progPending = "";    // telefondan gelen, henüz açılamayan dosya (kurulum bitmedi ya da cevap bekleyen soru var)

function progEndHtml() {
  const btn = (fn, icon, label) => `<button onclick="${fn}" class="t-btn-ghost min-h-[48px] rounded-xl text-[13px] flex items-center justify-center gap-1.5 px-1.5 py-1.5 leading-tight">${svgI(icon, 16)}<span>${label}</span></button>`;
  return `<div class="space-y-2 pt-4 border-t border-[var(--t-line)]" data-prog-end>
      <div class="flex items-baseline justify-between"><span class="t-label">${t("Tüm program")}</span><span class="text-xs t-dim">${tn(state.workoutDays.length, "{n} gün")}</span></div>
      <div class="grid grid-cols-2 gap-2">${btn("openProgSend()", "share", t("Programı gönder"))}${btn("progPickFile()", "import", t("Program ekle"))}</div>${yzRowHtml("gym", t("Değerlendirsin, yenisini hazırlasın."))}${yzOldHtml()}</div>`;
}
function progDraw() {
  const add = progDlg.mode === "add", exN = progDlg.days.reduce((a, d) => a + d.exercises.length, 0);
  $("progBody").innerHTML = `<div class="px-1 pb-3"><h3 id="progTitle" class="text-xl font-bold">${add ? t("Program ekle") : t("Programı gönder")}</h3>
      <div class="text-[13px] t-muted">${add ? `${tn(progDlg.days.length, "{n} gün")} · ${tn(exN, "{n} hareket")}` : t("Göndereceğin günleri seç.")}</div></div>
    <div class="space-y-2">${progDlg.days.map((d, i) => `<button type="button" role="checkbox" aria-checked="true" data-prog-day="${i}" onclick="progToggle(${i})" class="pg-row">
        <span class="pg-ck">${svgI("check", 16, 3.2)}</span>
        <span class="flex-1 min-w-0 flex flex-col gap-1"><span class="text-[15px] font-semibold leading-snug [overflow-wrap:anywhere]">${esc(d.name)}</span><span class="text-[12.5px] t-muted">${tn(d.exercises.length, "{n} hareket")}</span>
          ${add ? `<span class="pg-names">${d.exercises.map(e => esc(exNameL(e.name))).join(" · ")}</span>` : ""}</span></button>`).join("")}</div>`;
  $("progFoot").innerHTML = `<p class="text-[13px] t-muted px-1 pb-3">${add ? t("Kendi programın silinmez, bu günler sona eklenir.") : t("Kiloların, notların ve geçmişin gitmez.")}</p>
    <div class="grid grid-cols-[1fr_1.6fr] gap-2"><button type="button" onclick="closeModal('programModal')" class="t-btn-ghost min-h-[52px] rounded-2xl text-[15px]">${t("Vazgeç")}</button>
      <button type="button" id="progGo" onclick="${add ? "progAddGo()" : "progSendGo()"}" class="pg-btn min-h-[52px] rounded-2xl text-[15px] flex items-center justify-center gap-2 px-2">${svgI(add ? "plus" : "share", 18, 2.4)}<span id="progGoN"></span></button></div>`;
  progPaint();
}
function progPaint() {
  document.querySelectorAll("#progBody [data-prog-day]").forEach(b => b.setAttribute("aria-checked", progDlg.on.has(+b.dataset.progDay)));
  const n = progDlg.on.size, b = $("progGo");
  b.disabled = !n;
  $("progGoN").textContent = !n ? t("Gün seç") : progDlg.mode === "add" ? tn(n, "{n} günü ekle") : tn(n, "{n} günü gönder");
}
function progShow(mode, days) {
  progDlg = { mode, days, on: new Set(days.map((d, i) => i)) };
  progDraw(); $("progBody").scrollTop = 0;
  openModal("programModal"); animProgIn();
}
function progToggle(i) {
  if (!progDlg) return;
  if (!progDlg.on.delete(i)) progDlg.on.add(i);
  progPaint();
  animProgTick(i, progDlg.on.has(i));
}

// ---- Gönder ----
function openProgSend() {
  const days = state.workoutDays.filter(d => d.exercises.length);
  if (!days.length) { uiAlert(t("Programın boş"), t("Göndermek için önce en az bir güne hareket ekle.")); return; }
  progShow("send", days.slice(0, PROG_MAX_DAYS));
}
async function progSendGo() {
  const ui = progDlg; if (!ui || ui.busy || !ui.on.size) return;
  ui.busy = true; animProgFly();
  const days = ui.days.filter((d, i) => ui.on.has(i));
  const r = await saveTextFile(JSON.stringify(progPack(days)), t("AYK-program-{d}", { d: todayStr() }) + "." + PROG_EXT, t("AYK+ antrenman programı"));
  ui.busy = false;
  if (r === "aborted") return;   // vazgeçti: pencere ve seçimler durur
  if (r === "failed") { toast(t("Dosya oluşturulamadı. Yeniden dene."), "error"); return; }
  if (progDlg === ui) closeModal("programModal");
  toast(t("Program hazır. Arkadaşın dosyaya dokunup AYK+ ile açsın."));
}

// ---- Ekle ----
function progPickFile() { const f = $("progFile"); f.value = ""; f.click(); }
function progFile(event) {
  const file = event.target.files[0];
  event.target.value = "";
  if (!file) return;
  if (file.size > 1000000) { progError("size"); return; }
  const rd = new FileReader();
  rd.onload = () => progOpen(String(rd.result || ""));
  rd.onerror = () => progError("bad");
  rd.readAsText(file);
}
function progError(err) {
  uiAlert(t("Program açılamadı"), err === "newer" ? t("Bu program AYK+'ın daha yeni bir sürümüyle hazırlanmış. Uygulamayı güncelleyip yeniden dene.")
    : err === "size" ? t("Bu dosya bir program olamayacak kadar büyük.") : t("Bu dosya bir AYK+ programı değil."));
}
function progOpen(text) {
  const r = text === "!" ? { err: "bad" } : progRead(text);
  if (r.err) { progError(r.err); return; }
  if (state.activeTab !== "gym") switchTab("gym");
  if (state.gymView !== "program") setGymView("program");   // süren antrenman durur, yalnız Programım görünür
  progShow("add", r.days);
}
// Telefondan gelen dosya: uygun an gelene kadar bekler (her çizimde ve pencere kapanınca yeniden denenir)
let progWait = 0;
function progRetry() { clearTimeout(progWait); progWait = setTimeout(() => progTryOpen(true), 350); }
function progTake(text) { progPending = String(text || ""); progTryOpen(); }
function progTryOpen(retry) {
  if (!progPending || !window.aykBooted || state.settings.onboarded === false || quickBlocked()) return;
  const a = document.activeElement;
  if (retry && (uiDlg || mobT || profileIsOpen() || (a && /^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName)) || document.querySelector('[id$="Modal"].flex, #exSheet.flex'))) return;   // bekleyen dosya kullanıcının işini bölmez
  const x = progPending; progPending = "";
  quickCloseWindows();
  progOpen(x);
}
function progAddGo() {
  const ui = progDlg; if (!ui || !ui.on.size) return;
  progDlg = null;   // çift dokunma günleri iki kez eklemesin
  closeModal("programModal");
  const first = state.workoutDays.length, n = progAdd(ui.days.filter((d, i) => ui.on.has(i)));
  state.gymView = "program";
  renderAll();
  offerUndo(tn(n, "{n} gün eklendi"));
  animProgAdded(first, n);
}

/* v97 ANİM: program */
// Pencerede günler sırayla belirir; işaret "pıt" yapar; gönderirken ok yukarı uçar; eklenen günler çubukta parlar.
function animProgIn() {
  if (!animOK()) return;
  document.querySelectorAll("#progBody [data-prog-day]").forEach((el, i) => animPlay(el, [{ opacity: 0, transform: "translateY(12px)" }, { opacity: 1, transform: "none" }], { duration: 300, delay: 90 + Math.min(i, 8) * 45, easing: ANIM_EASE, fill: "backwards" }));
}
function animProgTick(i, on) {
  if (!animOK()) return;
  const el = document.querySelector(`#progBody [data-prog-day="${i}"] .pg-ck`);
  if (el) animPlay(el, on ? [{ transform: "scale(.7)" }, { transform: "scale(1.18)", offset: 0.55 }, { transform: "none" }] : [{ transform: "scale(1.1)" }, { transform: "none" }], { duration: on ? 300 : 180, easing: "ease-out" });
  animPlay($("progGoN"), [{ opacity: 0.3, transform: "translateY(4px)" }, { opacity: 1, transform: "none" }], { duration: 200, easing: "ease-out" });
}
function animProgFly() {
  const el = document.querySelector("#progGo svg");
  if (el && animOK()) animPlay(el, [{ transform: "none", opacity: 1 }, { transform: "translateY(-16px)", opacity: 0, offset: 0.45 }, { transform: "translateY(12px)", opacity: 0, offset: 0.46 }, { transform: "none", opacity: 1 }], { duration: 520, easing: ANIM_EASE });
}
function animProgAdded(first, n) {
  requestAnimationFrame(() => {
    const chips = Array.from({ length: n }, (x, i) => document.querySelector(`[data-day-chip="${first + i}"]`)).filter(Boolean);
    if (!chips.length) return;
    const box = chips[0].parentElement;
    window.scrollTo({ top: 0, behavior: animOK() ? "smooth" : "auto" });
    box.scrollTo({ left: Math.max(0, chips[0].offsetLeft - box.offsetLeft - 12), behavior: animOK() ? "smooth" : "auto" });
    if (animOK()) chips.forEach((el, i) => animPlay(el, [{ opacity: 0, transform: "scale(.8)" }, { opacity: 1, transform: "scale(1.06)", offset: 0.6 }, { opacity: 1, transform: "none" }], { duration: 420, delay: 160 + i * 70, easing: ANIM_EASE, fill: "backwards" }));
  });
}
