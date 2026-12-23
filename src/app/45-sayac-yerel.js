// ============================================================================
// v89 (Aşama 5) — iPhone uygulamasında dinlenme sayacı: bildirim, titreşim, kilit ekranı sayacı (Live Activity).
// YALNIZ uygulamada (isNative); web'de hiçbir şey yapmaz.
//  • Bildirim: sayaç başlayınca bitiş anına yerel bildirim kurulur (telefon kilitli / uygulama kapalı olsa da çalar);
//    süre değişince yeniden kurulur, sayaç durunca / bitince iptal. Uygulama açıkken bildirim GÖSTERİLMEZ
//    (capacitor.config presentationOptions: []), uygulamanın kendi sesi ve "bitti" yazısı yeter.
//  • Titreşim: set tamamlanınca hafif, sayaç bitince "başarılı" titreşimi (settings.haptic).
//  • Live Activity: kilit ekranında ve Dynamic Island'da geri sayım (AykLive eklentisi + AykSayac uzantısı, iOS 16.2+).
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
async function ntEnsurePermission(LN) {
  try {
    let p = await LN.checkPermissions();
    if (p && p.display === "granted") return true;
    if (p && p.display === "denied") {
      if (!ntPermAsked) { ntPermAsked = true; toast(t("Bildirimler kapalı; dinlenme bitince haber veremem. iPhone'da Ayarlar → Bildirimler → AYK+ yolundan açabilirsin."), "error"); }
      return false;
    }
    if (ntPermAsked) return false;
    ntPermAsked = true;
    p = await LN.requestPermissions();
    return !!(p && p.display === "granted");
  } catch (e) { diagLog("bildirim-izin", e); return false; }
}

// Sayaç durumu değişti: bildirim ve kilit ekranı sayacını eşitle
async function nativeTimerSync(force = false) {
  const P = ntPlugins(); if (!P) return;
  if (force) ntLastKey = "zorla";
  const running = !!(timer && timer.running && timer.endAt > Date.now());
  const key = running ? timer.endAt + "|" + timer.label : "";
  if (key === ntLastKey) return;
  ntLastKey = key;
  // önce eski bildirimi kaldır (süre uzatıldı / sayaç durdu / bitti); teslim edilmişse Bildirim Merkezi'nden de
  if (P.LN) {
    try { await P.LN.cancel({ notifications: [{ id: NT_NOTIF_ID }] }); } catch (e) { /* yoksay */ }
    if (!running) { try { await P.LN.removeDeliveredNotifications({ notifications: [{ id: NT_NOTIF_ID }] }); } catch (e) { /* yoksay */ } }
  }
  if (ntLastKey !== key) return;   // beklerken sayaç değişti: yeni çağrı halleder (inceleme bulgusu: durmuş sayaç kilit ekranında kalıyordu)
  if (!running || !ntSettingOn("restNotify")) { ntLiveEnd(P); return; }
  const label = timerLabelText(timer.label);
  ntNextSent = ntNextText();
  if (P.LN && await ntEnsurePermission(P.LN)) {
    if (ntLastKey !== key) return;
    try {
      await P.LN.schedule({ notifications: [{
        id: NT_NOTIF_ID, title: t("{ad} bitti!", { ad: label }), body: ntNextText() || t("Sıradaki sete geç."),
        schedule: { at: new Date(timer.endAt), allowWhileIdle: true }, sound: "default"
      }] });
    } catch (e) { diagLog("bildirim-kur", e); }
  }
  if (ntLastKey !== key) return;
  ntLiveStart(P, label);
}
// v96: kilit ekranında ve bildirimde sıradaki set ("Sıradaki: 3. set · 80 kg × 8"; başka hareketse adı da). Antrenman yoksa "".
function ntNextText() {
  if (!state || !state.gymActive || !workoutInProgress()) return "";
  let day = activeDay(), p = nextSetPtr(day);
  // Süreli setin kendi sayacı çalışıyorsa (plank) "sıradaki" o set değil, ondan sonraki
  if (p && day.exercises[p.e].kind === "time" && timer.label === day.exercises[p.e].name.slice(0, 40)) {
    day = clone(day); day.exercises[p.e].sets[p.s].done = true; p = nextSetPtr(day);
  }
  if (!p) return "";
  const ex = day.exercises[p.e], s = ex.sets[p.s];
  const kg = ex.kind === "weight" ? num(s.kg) || setKgFill(ex, p.s) : 0;
  const val = ex.kind === "weight" ? (kg > 0 ? `${fmtW(kg)} × ${num(s.reps)}` : tn(num(s.reps), "{n} tekrar")) : ex.kind === "time" ? t("{n} sn", { n: String(num(s.sec)) }) : t("{n} dk", { n: fmtNum(num(s.min)) });
  const same = String(timer.label || "").endsWith("• " + ex.name) || timer.label === ex.name.slice(0, 40);
  return t("Sıradaki: {x}", { x: [same ? "" : exNameL(ex.name), ex.kind === "cardio" ? "" : setNameL(ex, p.s), val].filter(Boolean).join(" · ") }).slice(0, 60);
}
// Dinlenirken sıradaki set değişti (kilo, tür, silme, ekleme): bildirim ve kilit ekranı yeni metinle yeniden kurulur.
// Her çizimde çağrılır; metin aynıysa hiçbir şey yapmaz. Bitmeye 2 sn'den az kaldıysa kurulu bildirime dokunulmaz.
let ntNextT = 0, ntNextSent = "";
function nativeTimerNext() {
  if (!timer || !timer.running || !isNative()) return;
  clearTimeout(ntNextT);
  ntNextT = setTimeout(() => {
    if (timer.running && ntNextText() !== ntNextSent && timer.endAt - Date.now() > 2000) nativeTimerSync(true);
  }, 400);
}
function ntLiveStart(P, label) {
  if (!P.LIVE) return;
  try {
    Promise.resolve(P.LIVE.start({ endsAt: timer.endAt, title: label, done: t("BİTTİ!"), next: ntNextText() }))
      .catch(e => { if (!/unsupported|disabled/i.test(String(e && (e.code || e.message)))) diagLog("canli-sayac", e); });
  } catch (e) { /* yoksay */ }
}
// Her durumda kaldır (iOS uygulamayı kapattıysa önceki oturumdan kalmış olabilir); eklenti sıralı çalışır
function ntLiveEnd(P) {
  if (!P.LIVE) return;
  try { Promise.resolve(P.LIVE.end()).catch(() => {}); } catch (e) { /* yoksay */ }
}
// Açılışta: sayaç sürmüyorsa önceki oturumdan kalan kilit ekranı sayacı / bildirim temizlenir
function nativeTimerBoot() { if (ntPlugins()) nativeTimerSync(true); }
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
