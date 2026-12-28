// ============================================================================
// v98 — APPLE SAĞLIK (yalnız iPhone uygulaması): bugünkü aktif enerji İlerleme → Genel'de. Swift: AykHealthPlugin.swift.
// Telefon yalnız OKUR ve yalnız gösterir (antrenmanı Sağlık'a saat yazar: ios/App/AykSaat/SaatSaglik.swift): kalori hedefini, koçu, hiçbir hesabı değiştirmez.
// Okunan sayı KAYDEDİLMEZ (state'e, yedeğe, iCloud'a girmez: Apple kuralı 5.1.3); yalnız ekrandayken bellekte durur.
// Ayar: settings.healthEnergy (varsayılan kapalı), Profil → Veri ve yedekleme. iPhone izni yalnız kullanıcı açınca sorar.
// iOS okuma izninin verilip verilmediğini söylemez: sayı gelmezse "Henüz veri yok" yazılır, "izin yok" denmez.
// ============================================================================
let healthOk = false, healthKcal = null, healthDay = "", healthAt = 0, healthBusy = false, healthShown = null;
function healthPlugin() { const p = isNative() ? capPlugin("AykHealth") : null; return p && p.today ? p : null; }
function healthOn() { return healthOk && state.settings.healthEnergy === true; }

function healthRowHtml() {
  if (!healthOk) return "";
  // v104 (Apple 2.5.1): Apple Sağlık arayüzde açıkça görünsün diye kapalıyken de satır durur; izin yalnız "Aç"a basınca sorulur
  if (!healthOn()) return `<div id="pHealth" class="p-health"><span class="pf-ic">${svgI("flame", 20, 1.9)}</span>
    <span class="min-w-0 flex-1"><b class="block text-[15px] font-semibold text-[var(--t-text)]">${t("Apple Sağlık")}</b><small class="block text-[13px] leading-snug text-[var(--t-dim)]">${t("Bugünkü aktif enerjini burada gösterir.")}</small></span>
    <button type="button" id="pHealthOn" onclick="healthTurnOn()" aria-label="${t("Apple Sağlık'ı aç")}" class="shrink-0 min-h-[44px] px-4 rounded-[14px] text-[14px] font-bold bg-[var(--t-text)] text-[var(--t-bg)]">${t("Aç|ayar")}</button></div>`;
  setTimeout(healthLoad, 0);
  const v = healthShown = healthDay === todayStr() ? healthKcal : null;
  return `<div id="pHealth" class="p-health"><span class="pf-ic">${svgI("flame", 20, 1.9)}</span>
    <span class="min-w-0 flex-1"><b class="block text-[15px] font-semibold text-[var(--t-text)]">${t("Aktif enerji")}</b><small class="block text-[13px] text-[var(--t-dim)]">${t(v == null ? "Apple Sağlık · Henüz veri yok" : "Bugün · Apple Sağlık")}</small></span>
    <span class="shrink-0 flex items-baseline gap-1"><b id="pHealthV" class="t-display text-[30px] leading-none text-[var(--t-text)] tabular-nums">${v == null ? "—" : fmtInt(v)}</b>${v == null ? "" : `<span class="text-[13px] text-[var(--t-muted)]">kcal</span>`}</span></div>`;
}
// Dakikada en çok bir kez; force: uygulamaya dönünce veya ayar açılınca
async function healthLoad(force) {
  const P = healthPlugin();
  if (!P || !healthOn() || healthBusy || (force !== true && Date.now() - healthAt < 60000)) return;
  healthBusy = true;
  try {
    const r = await P.today();
    if (r && r.ask) { state.settings.healthEnergy = false; saveState(); healthUI(); }   // başka telefondan gelen kayıt: bu telefonda izin hiç sorulmamış
    else { healthKcal = r && num(r.kcal) > 0 ? Math.round(num(r.kcal)) : null; healthDay = todayStr(); }
  } catch (e) { diagLog("saglik", e); }
  healthAt = Date.now(); healthBusy = false;
  const el = $("pHealth"), from = healthShown;
  if (!el) return;
  el.outerHTML = healthRowHtml();
  countTo($("pHealthV"), healthShown == null ? 0 : num(from), num(healthShown), fmtInt);   // v99: ekrandaki sayıdan (yoksa 0'dan) yenisine sayar
}
function healthTurnOn() { state.settings.healthEnergy = true; renderAll(); healthUI(); healthAsk(); }   // v104: İlerleme'deki "Aç"
// Ayar açıldı: iPhone izin penceresini gösterir
async function healthAsk() {
  const P = healthPlugin();
  if (!P) return;
  try { await P.request(); await healthLoad(true); }
  catch (e) {
    diagLog("saglik-izin", e);
    state.settings.healthEnergy = false; renderAll(); healthUI();
    toast(t("Apple Sağlık açılamadı. Biraz sonra yeniden dene."), "error");
  }
}
// Profil bölümü (fillProfileFields çağırır)
function healthUI() {
  const any = healthOk || watchOn;   // v99: saat satırları da bu bölümde
  $("pfHealth").classList.toggle("hidden", !any);
  $("pfHealthEnergy").classList.toggle("hidden", !healthOk);
  $("pfNavDataSub").textContent = t(healthOk ? "Apple Sağlık, yedek dosyası, iç yedekler" : "Yedek dosyası, iç yedekler, kayıt alanı");   // v104
  $("pfHHealth").textContent = t(watchOn ? "Apple Watch ve Apple Sağlık" : "Apple Sağlık");
  watchHealthUI();
  $("pfH6").classList.toggle("pf-dup", !any);   // bölümde iki başlık olunca "Yedekleme" de görünür
  const on = state.settings.healthEnergy === true;
  $("setHealth").checked = on;
  $("pfHealthNote").classList.toggle("hidden", !on);
}
async function healthBoot() {
  const P = healthPlugin();
  if (!P) return;
  try { const r = await P.available(); healthOk = !!(r && r.available); } catch (e) { return; }
  if (!healthOk) return;
  healthUI();
  if (state.activeTab === "progress") renderAll();
  document.addEventListener("visibilitychange", () => { if (document.visibilityState === "visible" && $("pHealth")) healthLoad(true); });
}
