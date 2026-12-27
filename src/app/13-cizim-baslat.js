// ---------------------------------------------------------------------------
// GENEL RENDER
// ---------------------------------------------------------------------------
// Bir kutuya yazıp başka bir kutuya dokunduğunda, sayfa yenilense bile
// dokunulan kutu odakta kalsın (klavye kapanmasın).
let pendingFocus = { key: "", at: 0 };
document.addEventListener("pointerdown", e => {
  const el = e.target && e.target.closest ? e.target.closest("[data-fk]") : null;
  pendingFocus = el ? { key: el.dataset.fk, at: Date.now() } : { key: "", at: 0 };
}, { capture: true, passive: true });

function restorePendingFocus() {
  if (!pendingFocus.key || Date.now() - pendingFocus.at > 800) return;
  const el = document.querySelector(`[data-fk="${pendingFocus.key}"]`);
  if (el && document.activeElement !== el) {
    el.focus();
    try { const v = el.value || ""; el.setSelectionRange(v.length, v.length); } catch (e) { /* yoksay */ }
  }
}

function renderAll() {
  if (typeof syncAnimClass === "function") syncAnimClass();   // v55
  if (typeof animStreakBase === "function") animStreakBase();   // v57 ANİM: seri (günün ilk çiziminde bugünkü durum)
  invalidateFoodDB();
  refreshFoodSnaps();
  applyCustomIcon();
  applyStaticI18n();   // v46
  applyTabVisibility();
  syncGymTimerBtn();   // v96
  // v34: yalnızca açık sekme çizilir (sekme değişimi switchTab → renderAll ile yeni sekmeyi çizer)
  const tab = state.activeTab;
  if (tab === "nutrition") renderNutrition();
  else if (tab === "gym") renderGym();
  else if (tab === "mobility") renderMobility();
  else if (tab === "progress") renderProgress();
  if (tab !== "progress") ftLeave();   // v102
  if (profileIsOpen()) renderProfile();
  renderBanner();
  syncOnboarding();   // v44: kurulum ekranı kayda göre açılır/kapanır
  effAskPaint();   // v103
  if (typeof animEmptyIn === "function") animEmptyIn();   /* v80 ANİM: boş ekran */
  saveState();
  nativeTimerNext();   // v96: kilit ekranındaki "Sıradaki" güncel kalsın
  quickSync();   // v97: simge kısayollarının adları (dil, kurulum)
  remSyncSoon();   // v97: hatırlatmalar
  widgetSoon();   // v98: ana ekran widget'ı
  glassSoon();   // v98: cam alt menü (iOS 26+)
  restorePendingFocus();
}

// ---------------------------------------------------------------------------
// BAŞLAT
// ---------------------------------------------------------------------------
// v41: açılış, kayıt depolamadan yüklendikten sonra (storageInit → bootApp). Açılış ekranı (splash) bu sırada görünür.
function bootApp() {
  (function hideSplash() {
    const sp = document.getElementById("splash");
    if (!sp) return;
    if (state.settings.splash === false) { sp.remove(); return; }
    // v55: açılış kendi süresinde (Portal Zoom ~1,45 sn, animationend) / markup'taki 3 sn güvenlik sayacıyla kalkar;
    // açılışı (veri yüklemesini) beklemez, burada yalnızca ek güvenlik.
    setTimeout(() => { if (sp.parentNode) sp.remove(); }, 3000);
  })();
  checkNewDay();
  autoSelectNextDay();
  if (workoutInProgress()) { state.gymActive = true; state.gymView = "today"; }
  resetTimerUI();
  resumeTimer();   // v36
  renderAll();
  updateWakeLock();
  // v37: eski sürümlerden kalan yük. (1) Küçültülmemiş eski fotoğraf. (2) Bu uygulamanın ilk sürümlerinin kaydı
  // (ayk_plus_v4_state): içindekiler ilk açılışta bugünkü kayda taşındı, sonra hiç okunmadı ama yer tutmaya devam ediyordu.
  // Yalnızca açılışta bugünkü kayıt zaten vardı ve sorunsuz okunduysa silinir (ilk taşıma açılışında dokunulmaz).
  slimOldPhoto();
  try { if (hadV5State && !loadFailed && localStorage.getItem("ayk_plus_v4_state") != null) localStorage.removeItem("ayk_plus_v4_state"); } catch (e) { /* yok sayılır */ }
  setTimeout(checkFoodHealth, 1500);
  setTimeout(checkStorageWarn, 2500);   // v36
  if (storeReadOnly) setTimeout(() => toast(t("Kayıt deposu açılamadı. Verilerin güvende; uygulamayı tamamen kapatıp yeniden aç. Bu açılışta yapılan değişiklikler kaydedilmez."), "error", storageReadOnlyAct()), 300);
  if (loadFailed) setTimeout(() => toast(t("Kayıtlı veriler okunamadı. Okunamayan hâli saklandı: Profil → Yedekleme'den indirebilir veya geri yüklemeyi deneyebilirsin."), "error"), 300);

  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "visible") {
      if (checkNewDay()) { autoSelectNextDay(); renderAll(); autoSnapshot(); }
      if (timer.running) tickTimer();
      if (mobT) mobTimerTick();
      updateWakeLock();
    }
  });

  // v36: uygulama gece yarısı ekranda açık kalırsa da gün değişsin (eskiden yalnızca açılışta / uygulamaya dönüşte bakılıyordu;
  // 00:05'te içilen su önceki güne yazılıyordu). Yarım dakikada bir, yalnızca ekran görünürken.
  setInterval(() => { if (document.visibilityState === "visible" && checkNewDay()) { autoSelectNextDay(); renderAll(); autoSnapshot(); } }, 30000);
  autoSnapshot();   // v41: günün iç yedeği (yoksa)
  profileAutoSaveInit();   // v42
  // v41: arka plana geçerken / sayfa kapanırken localStorage aynası güncellenir
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState !== "hidden") return;
    // v42: iOS'ta yazarken ana ekrana geçilirse alan kutudan çıkmayabilir → Profil'de yazılmakta olan değer önce kaydedilsin
    const a = document.activeElement;
    if (profileIsOpen() && a && a.blur && $("profilePage").contains(a)) a.blur();
    writeMirror();
  });
  window.addEventListener("pagehide", () => writeMirror());
  icloudInit();   // v87: iPhone uygulamasında iCloud yedeği (web'de hiçbir şey yapmaz)
  if (state.settings.onboarded === false) openOnboarding();   // v44: yeni kurulum → ilk açılış kurulumu
  loadFoodsEn();   // v51: İngilizceyse besin adları dosyası (Türkçede istek yok)
  window.aykBootMs = performance.now();   // v86: Tanılama'da açılış süresi (B12)
  window.aykBooted = true;
  liveInit();   // v98: kilit ekranı düğmeleri
  watchInit();   // v99: Apple Watch
  nativeTimerBoot();   // v89: önceki oturumdan kalan kilit ekranı sayacı / bildirim
  quickBoot();   // v97: simge kısayolu ile açıldıysa
  remBoot();   // v97: hatırlatmalar
  widgetSync();   // v98
  healthBoot();
  glassBoot();
  setTimeout(ntAskOnce, state.settings.splash === false ? 300 : 1700);   // v98: bildirim izni, açılış ekranı bitince (yalnız ilk açılışta soru çıkar)
}
storageInit().then(bootApp, e => { console.error(e); storageUseLegacy(); bootApp(); });

try { if (navigator.storage && navigator.storage.persist) navigator.storage.persist(); } catch (e) { /* yoksay */ }
if ("serviceWorker" in navigator && !isNative()) {   // v86: iPhone uygulamasında dosyalar zaten içeride
  window.addEventListener("load", () => navigator.serviceWorker.register("sw.js").catch(() => {}));
}
