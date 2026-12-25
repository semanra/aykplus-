// ============================================================================
// v89 (Aşama 5) — iPhone uygulamasında dinlenme sayacı: bildirim, titreşim, kilit ekranı sayacı (Live Activity).
// YALNIZ uygulamada (isNative); web'de hiçbir şey yapmaz.
//  • Bildirim: sayaç başlayınca bitiş anına yerel bildirim kurulur (telefon kilitli / uygulama kapalı olsa da çalar);
//    süre değişince yeniden kurulur, sayaç durunca / bitince iptal. Uygulama açıkken bildirim GÖSTERİLMEZ
//    (capacitor.config presentationOptions: []), uygulamanın kendi sesi ve "bitti" yazısı yeter.
//  • Titreşim: set tamamlanınca hafif, sayaç bitince "başarılı" titreşimi (settings.haptic).
//  • Live Activity: kilit ekranında ve Dynamic Island'da antrenman kartı ve geri sayım (57-kilit-ekrani.js, iOS 16.2+).
// Ayarlar: settings.restNotify (bildirim + kilit ekranı), settings.haptic; ikisi de varsayılan açık, Profil → Antrenman.
// Sayaç kodu (02-arayuz.js) her değişiklikte nativeTimerSync() çağırır. Testler window.Capacitor taklidiyle.
// ============================================================================
const NT_NOTIF_ID = 7001;
let ntPermAsked = false, ntLastKey = "";

function ntPlugins() {
  if (!isNative()) return null;
  return { LN: capPlugin("LocalNotifications"), H: capPlugin("Haptics"), LIVE: capPlugin("AykLive") };
}
function ntSettingOn(k) { return !(state && state.settings && state.settings[k] === false); }

// Bildirim izni: ilk sayaçta bir kez sorulur (iOS kendi penceresini gösterir). Reddedilmişse bir kez nazikçe söylenir.
// v98 (kullanıcı kararı): bildirim izni uygulama İLK açıldığında bir kez sorulur, sonra hiçbir yerde sorulmaz. iOS'ta tek izin
// vardır (dinlenme ve hatırlatmalar aynı izni kullanır) ve cevap verildiyse iOS da yeniden sormaz.
// Uygulama arka planda uyandıysa (Siri, kilit ekranı düğmesi) soru, uygulama öne gelince çıkar.
let ntAsking = null;
async function ntAskOnce() {
  const P = ntPlugins();
  if (!P || !P.LN || ntPermAsked) return;
  if (document.visibilityState !== "visible") { document.addEventListener("visibilitychange", ntAskOnce, { once: true }); return; }
  try { const p = await P.LN.checkPermissions(); if (p && /^prompt/.test(String(p.display)) && await ntEnsurePermission(P.LN) && timer.running) nativeTimerSync(true); } catch (e) { diagLog("bildirim-izin", e); }
}
async function ntEnsurePermission(LN) {
  try {
    let p = await LN.checkPermissions();
    if (p && p.display === "granted") { state.settings.notifWarned = false; return true; }
    if (p && p.display === "denied") {
      if (!state.settings.notifWarned) { state.settings.notifWarned = true; saveState(); toast(t("Bildirimler kapalı; dinlenme bitince haber veremem. iPhone'da Ayarlar → Bildirimler → AYK+ yolundan açabilirsin."), "error"); }
      return false;
    }
    if (!ntPermAsked) {
      if (document.visibilityState !== "visible") return false;   // arka planda soru çıkmaz; ntAskOnce öne gelince sorar
      ntPermAsked = true;
      ntAsking = Promise.resolve(LN.requestPermissions()).then(x => !!(x && x.display === "granted"));
    }
    return await ntAsking;   // soru açıkken başlayan sayaç cevabı bekler
  } catch (e) { diagLog("bildirim-izin", e); return false; }
}

// Sayaç durumu değişti: bildirim ve kilit ekranı sayacını eşitle
async function nativeTimerSync(force = false) {
  const P = ntPlugins(); if (!P) return;
  watchSoon();   // v99: süren dinlenme saatte de görünür
  if (force) ntLastKey = "zorla";
  if (liveWait()) { ntLastKey = "zorla"; return; }   // v98: önce kilit ekranındaki istekler işlenir
  const running = !!(timer && timer.running && timer.endAt > Date.now());
  const key = running ? timer.endAt + "|" + timer.label + (timer.watch ? "|saat" : "") : "";
  if (key === ntLastKey) return;
  ntLastKey = key;
  // sayaç durdu / bitti: bildirimi kaldır; teslim edilmişse Bildirim Merkezi'nden de. Sayaç SÜRÜYORSA silinmez: aynı kimlikle
  // kurulan bildirim eskisinin yerine geçer. Önce silinip sonra kurulsaydı iOS arada uygulamayı dondurunca bildirim kaybolurdu (v98).
  if (P.LN && (!running || timer.watch || !ntSettingOn("restNotify"))) {   // v99: saat titreyecekse telefonun bildirimi kurulmaz
    try { await P.LN.cancel({ notifications: [{ id: NT_NOTIF_ID }] }); } catch (e) { /* yoksay */ }
    if (!running) { try { await P.LN.removeDeliveredNotifications({ notifications: [{ id: NT_NOTIF_ID }] }); } catch (e) { /* yoksay */ } }
  }
  if (ntLastKey !== key) return;   // beklerken sayaç değişti: yeni çağrı halleder (inceleme bulgusu: durmuş sayaç kilit ekranında kalıyordu)
  if (!running || !ntSettingOn("restNotify")) { liveCard(P, true); return; }
  const label = timerLabelText(timer.label);
  ntNextSent = ntNextText();
  if (P.LN && !timer.watch && await ntEnsurePermission(P.LN)) {
    if (ntLastKey !== key) return;
    try {
      await P.LN.schedule({ notifications: [{
        id: NT_NOTIF_ID, title: t("{ad} bitti!", { ad: label }), body: ntNextText() || t("Sıradaki sete geç."),
        schedule: { at: new Date(timer.endAt), allowWhileIdle: true }, sound: "default"
      }] });
    } catch (e) { diagLog("bildirim-kur", e); }
  }
  if (ntLastKey !== key) return;
  liveCard(P, true);   // v98: 57-kilit-ekrani.js
}
// v96: kilit ekranında ve bildirimde sıradaki set ("Sıradaki: 3. set · 80 kg × 8"; başka hareketse adı da). Antrenman yoksa "".
function ntNextText() {
  if (!state || !state.gymActive || !workoutInProgress()) return "";
  let day = workoutDay(), p = nextSetPtr(day);
  // Süreli setin kendi sayacı çalışıyorsa (plank) "sıradaki" o set değil, ondan sonraki
  if (p && day.exercises[p.e].kind === "time" && timer.label === day.exercises[p.e].name.slice(0, 40)) {
    day = clone(day); day.exercises[p.e].sets[p.s].done = true; p = nextSetPtr(day);
  }
  if (!p) return "";
  const ex = day.exercises[p.e], val = setValL(ex, p.s);
  const same = String(timer.label || "").endsWith("• " + ex.name) || timer.label === ex.name.slice(0, 40);
  return t("Sıradaki: {x}", { x: [same ? "" : exNameL(ex.name), ex.kind === "cardio" ? "" : setNameL(ex, p.s), val].filter(Boolean).join(" · ") }).slice(0, 60);
}
// Dinlenirken sıradaki set değişti (kilo, tür, silme, ekleme): bildirim ve kilit ekranı yeni metinle yeniden kurulur.
// Her çizimde çağrılır; metin aynıysa hiçbir şey yapmaz. Bitmeye 2 sn'den az kaldıysa kurulu bildirime dokunulmaz.
let ntNextT = 0, ntNextSent = "";
// v98: sayaç çalışmasa da kilit ekranındaki set kartı eşitlenir (liveCard; içerik aynıysa gönderilmez).
function nativeTimerNext() {
  if (!isNative()) return;
  watchSoon();   // v99
  clearTimeout(ntNextT);
  ntNextT = setTimeout(nativeTimerNow, 400);
}
function nativeTimerNow() {
  ntNextT = 0;
  if (timer.running && ntNextText() !== ntNextSent && timer.endAt - Date.now() > 2000) nativeTimerSync(true);
  else liveCard(ntPlugins());
}
function nativeTimerFlush() { if (ntNextT) { clearTimeout(ntNextT); nativeTimerNow(); } }   // telefon kilitleniyor
// Açılışta: önce kilit ekranında yapılanlar işlenir (v98), sonra kart / bildirim uygulamadaki hâle eşitlenir
// (sayaç ve antrenman sürmüyorsa önceki oturumdan kalanlar temizlenir)
function nativeTimerBoot() {
  if (!ntPlugins()) return;
  let ok = false;
  const go = () => { if (ok) return; ok = true; liveReady = true; nativeTimerSync(true); if (timer.running) tickTimer(); };
  liveTake().then(any => { if (any) ok = true; else go(); }, go);
  setTimeout(go, 1500);
}
// Uzun süre arka planda kalıp dönünce biten sayaç için geç "bitti" sesi/titreşimi çalınmaz
function nativeTimerLate() { return isNative() && timer && timer.endAt && Date.now() - timer.endAt > 3000; }

// Titreşim: kind = "set" (hafif dokunuş) | "done" (sayaç bitti)
function nativeHaptic(kind) {
  const P = ntPlugins(); if (!P || !P.H || !ntSettingOn("haptic")) return;
  try {
    const r = kind === "done" ? P.H.notification({ type: "SUCCESS" }) : P.H.impact({ style: "LIGHT" });
    Promise.resolve(r).catch(() => {});
  } catch (e) { /* yoksay */ }
}
