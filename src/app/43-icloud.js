// ============================================================================
// v87 (Aşama B2) — iCloud yedeği. YALNIZ iPhone uygulamasında (isNative + AykICloud eklentisi); web'de hiçbir şey yapmaz.
// iCloud Drive → "AYK+" klasörü → AYK-yedek.json. Her yazmadan önce eskisi AYK-yedek-onceki.json'a kopyalanır (Swift).
// Biçim: {app, v, device, at, state}; restoreFromText bu sarmalı tanır (Dosyalar'dan "Dosyadan geri yükle" de açar).
// GÜVENLİK KURALLARI (veri kaybı olmasın; bağımsız inceleme bulguları F1–F8 dahil):
//  1) Kurulum bitmemişse (boş yeni kayıt) ASLA yazılmaz.
//  2) iCloud'da BAŞKA bir kurulumun (yeniden yükleme, yeni telefon, fabrika ayarı) yedeği varsa kullanıcı karar verene dek
//     üzerine yazılmaz. iCloud'un dosya listesi henüz gelmediyse ("unknown") hiç yazılmaz, bu kurulum sahiplenmez.
//  3) Her yazmadan önce dosya yeniden denetlenir: bizim son yazmamızdan sonra başka cihaz yazdıysa yine sorulur.
//  4) Veri birden yarıdan fazla küçüldüyse (büyük kayıtta) sorulmadan yazılmaz.
//  5) "Başarılı" sayılması için dosyanın iCloud'a gerçekten yüklendiği görülmeli (yalnız telefona yazılması yetmez).
//  6) Salt okunur açılışta ve depolama hazır değilken yazılmaz.
// Durum bilgisi kullanıcı kaydında DEĞİL, bu cihaza özel ayrı anahtarda (ICLOUD_KEY; yazılamazsa bellekte).
// Testler window.Capacitor taklidiyle (tests/test_v87_icloud.py).
// ============================================================================
const ICLOUD_KEY = "ayk_icloud";
const ICLOUD_DEV_KEY = "ayk_cihaz";
const ICLOUD_MIN_MS = 10 * 60 * 1000;   // en sık 10 dakikada bir
const ICLOUD_OK_DAYS = 2;               // son 2 günde yüklendiyse "telefon dışına yedek al" uyarısı çıkmaz
const ICLOUD_SHRINK_MIN = 20000;        // bu boyuttan büyük kayıt yarıdan fazla küçülürse sorulur
let icloudBusy = false, icloudMem = null, icloudDevMem = "";

function icloudPlugin() { return isNative() ? capPlugin("AykICloud") : null; }
// localStorage yazılamıyorsa (dolu / kapalı) bu oturumda bellekteki kopya kullanılır (F6)
function icloudMeta() {
  if (icloudMem) return Object.assign({}, icloudMem);
  try { const m = JSON.parse(localStorage.getItem(ICLOUD_KEY) || "{}"); return isObj(m) ? m : {}; } catch (e) { return {}; }
}
function icloudSetMeta(patch) {
  const m = Object.assign(icloudMeta(), patch);
  try { localStorage.setItem(ICLOUD_KEY, JSON.stringify(m)); icloudMem = null; }
  catch (e) { icloudMem = Object.assign({}, m); }
  return m;
}
function icloudDeviceId() {
  let id = "";
  try { id = localStorage.getItem(ICLOUD_DEV_KEY) || ""; } catch (e) {}
  if (!id) id = icloudDevMem;
  if (!id) {
    id = Date.now().toString(36) + "-" + Math.random().toString(36).slice(2, 10);
    icloudDevMem = id;
    try { localStorage.setItem(ICLOUD_DEV_KEY, id); } catch (e) {}
  }
  return id;
}
// Fabrika ayarlarına dönünce bu kurulum "yeni" sayılır: iCloud'daki eski yedeğin üzerine sormadan yazılmaz (F3)
function icloudForget() {
  icloudDevMem = ""; icloudMem = null;
  try { localStorage.removeItem(ICLOUD_DEV_KEY); localStorage.removeItem(ICLOUD_KEY); } catch (e) {}
}
// İçerik imzası (aynı veri tekrar yazılmasın): uzunluk + FNV-1a
function icloudSig(s) {
  let h = 0x811c9dc5;
  for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); }
  return s.length + ":" + (h >>> 0).toString(36);
}
function icloudParse(text) {
  try { const p = JSON.parse(String(text || "")); return isObj(p) && p.app === "AYK+" && isObj(p.state) ? p : null; } catch (e) { return null; }
}
function icloudErrCode(e) {
  const c = String((e && (e.code || e.message)) || e || "");
  return /unavailable|no.?account|disabled/i.test(c) ? "unavailable" : /full|space|quota/i.test(c) ? "full" : /notfound/i.test(c) ? "notfound" : "error";
}
// Son DOĞRULANMIŞ (iCloud'a yüklenmiş) yedek zamanı — yalnız uygulamada; web'de 0
function icloudOkAt() { return icloudPlugin() ? num(icloudMeta().up, 0) : 0; }
function icloudRecent() { const a = icloudOkAt(); return a > 0 && Date.now() - a < ICLOUD_OK_DAYS * DAY_MS; }
function icloudConflict(kind, other, st) {
  icloudSetMeta({ conflict: { kind, at: other ? num(other.at, 0) : num(st && st.modified, 0), ok: !!other }, err: "" });
  icloudRender();
  return "conflict";
}
// Son yazdığımız dosya iCloud'a yüklendi mi? (F4) Yüklendiyse "up" işaretlenir; yükleme hatası açıkça görünür.
async function icloudCheckUpload(P, st) {
  const m = icloudMeta();
  if (!m.at || num(m.up, 0) >= m.at) return;
  if (!st) { try { st = await P.status(); } catch (e) { return; } }
  if (!st || st.available === false) return;
  if (st.uploadError) { icloudSetMeta({ err: icloudErrCode(st.uploadError), errAt: Date.now() }); return; }
  if (st.uploaded === true && st.exists === true && Math.abs(num(st.modified, 0) - num(m.fileMod, 0)) < 5000) icloudSetMeta({ up: m.at, err: "" });
}

// Yedekle. force: 10 dk sınırını ve "içerik aynı" kontrolünü atlar ("Şimdi yedekle").
// opts.override: kullanıcı "Bu telefondakini kullan" dedi (çakışma ve küçülme denetimi bir kez atlanır).
// Dönüş: "written" | "same" | "wait" | "skip" | "conflict" | "unavailable" | "full" | "error"
async function icloudSync(force = false, opts = {}) {
  const P = icloudPlugin();
  if (!P || icloudBusy) return "skip";
  if (typeof storeReady !== "undefined" && !storeReady) return "skip";
  if (typeof storeReadOnly !== "undefined" && storeReadOnly) return "skip";
  if (!state || !state.settings || !state.settings.onboarded) return "skip";   // kural 1
  icloudBusy = true;
  try {
    let meta = icloudMeta();
    if (meta.conflict && !opts.override) return "conflict";
    const body = JSON.stringify(state), sig = icloudSig(body);
    if (!force && meta.at && Date.now() - meta.at < ICLOUD_MIN_MS) { await icloudCheckUpload(P); icloudRender(); return "wait"; }
    if (!force && meta.sig === sig && meta.at) {
      await icloudCheckUpload(P);
      meta = icloudMeta();
      if (num(meta.up, 0) >= meta.at && !meta.err) icloudSetMeta({ up: Date.now(), at: Date.now() });   // dosya güncel ve yüklü
      icloudRender();
      return "same";
    }
    const dev = icloudDeviceId();
    let st;
    try { st = await P.status(); }
    catch (e) { const c = icloudErrCode(e); icloudSetMeta({ err: c, errAt: Date.now() }); icloudRender(); return c; }
    if (!st || st.available === false) { icloudSetMeta({ err: "unavailable", errAt: Date.now() }); icloudWarn("unavailable"); icloudRender(); return "unavailable"; }
    if (st.exists !== true && st.exists !== false) return "skip";   // iCloud dosya listesi henüz gelmedi (F1): bekle
    if (!opts.override && st.exists === true) {
      const fresh = !meta.adopted, changed = meta.adopted && num(st.modified, 0) > num(meta.fileMod, 0) + 5000;   // F2
      if (fresh || changed) {
        let other = null;
        try { other = icloudParse((await P.read()).text); } catch (e) { other = null; }
        if (!other || other.device !== dev) return icloudConflict(fresh ? "other" : "newer", other, st);
      }
    }
    // kural 4: büyük kayıt birden yarıdan fazla küçüldüyse sor (yanlışlıkla silinen veri iCloud'a gitmesin)
    const lastLen = num(meta.len, 0);
    if (!opts.override && lastLen > ICLOUD_SHRINK_MIN && body.length < lastLen * 0.5) return icloudConflict("shrink", null, null);
    const at = Date.now();
    const text = '{"app":"AYK+","v":1,"device":' + JSON.stringify(dev) + ',"at":' + at + ',"state":' + body + "}";
    let res;
    try { res = await P.write({ text }); }
    catch (e) { const c = icloudErrCode(e); icloudSetMeta({ err: c, errAt: Date.now() }); diagLog("icloud-yaz", e); icloudWarn(c); icloudRender(); return c; }
    icloudSetMeta({ adopted: true, at, sig, len: body.length, fileMod: num(res && res.modified, at), err: "", errAt: 0, conflict: null });
    if (res && res.uploaded === true) icloudSetMeta({ up: at });
    icloudRender();
    if (typeof renderBanner === "function") renderBanner();
    return "written";
  } finally { icloudBusy = false; }
}
// Hata uyarısı: en fazla günde bir (sessizce yedek alıyormuş gibi davranmaz; Profil'de her zaman görünür)
function icloudWarn(code) {
  const m = icloudMeta();
  if (Date.now() - num(m.warnAt, 0) < DAY_MS) return;
  icloudSetMeta({ warnAt: Date.now() });
  toast(code === "full" ? t("iCloud dolu; yedek alınamadı. Profil → Yedekleme'ye bak.") : code === "unavailable" ? t("iCloud Drive kapalı; yedek alınamadı. Profil → Yedekleme'ye bak.") : t("iCloud yedeği alınamadı. Profil → Yedekleme'ye bak."), "error");
}

// Profil → Yedekleme: iCloud satırı + düğmeler (yalnız uygulamada)
function icloudRender() {
  const box = $("pfICloud"); if (!box) return;
  const P = icloudPlugin();
  box.classList.toggle("hidden", !P);
  if (!P) { box.innerHTML = ""; return; }
  const m = icloudMeta(), up = num(m.up, 0);
  let lvl = "none", val = t("Henüz alınmadı"), note = "";
  if (m.conflict) {
    lvl = "warn"; val = t("Karar bekliyor");
    const c = m.conflict;
    note = c.kind === "shrink" ? t("Bu telefondaki veriler iCloud'daki son yedeğin yarısından az. Yanlışlıkla bir şey silindiyse iCloud'daki yedeği geri yükle; bilerek sildiysen bu telefondakini kullan.")
      : (c.kind === "newer" ? t("iCloud'daki yedek başka bir cihazda güncellenmiş.") : c.ok && c.at ? t("iCloud'da başka bir kurulumdan kalmış bir yedek var ({d}).", { d: fmtDate(c.at, true) }) : t("iCloud'da başka bir kurulumdan kalmış bir yedek var."))
        + " " + t("Üzerine yazmadan önce sana soruyorum: o yedeği geri yükleyebilir ya da bu telefondaki verileri kullanmaya devam edebilirsin.");
  } else if (m.err === "unavailable") { lvl = "bad"; val = t("Kapalı|icloud"); note = t("iPhone Ayarlar → adın → iCloud → iCloud Drive açık olmalı."); }
  else if (m.err === "full") { lvl = "bad"; val = t("iCloud dolu"); note = t("iCloud alanın dolu; yedek alınamıyor. Yer açınca kendiliğinden devam eder."); }
  else if (m.err) { lvl = "bad"; val = t("Alınamadı"); note = t("Son deneme başarısız oldu; uygulamadan çıkınca yeniden denenir."); }
  else if (up) {
    const mins = Math.max(0, Math.round((Date.now() - up) / 60000));
    lvl = icloudRecent() ? "ok" : "warn";
    val = mins < 1 ? t("Az önce") : mins < 60 ? tn(mins, "{n} dk önce") : mins < 1440 ? tn(Math.round(mins / 60), "{n} saat önce") : tn(Math.floor(mins / 1440), "{n} gün önce");
  } else if (m.at) { lvl = "warn"; val = t("Yükleniyor"); note = t("Yedek telefona yazıldı; iCloud'a yüklenmesi bekleniyor (internet gerekir)."); }
  const html = bkRow("pfBkICloud", lvl, t("iCloud yedeği"), esc(val))
    + (note ? `<p class="text-[12.5px] leading-snug ${lvl === "bad" ? "text-[var(--t-danger-text)]" : "text-[var(--t-warn-text)]"}">${esc(note)}</p>` : `<p class="text-[12.5px] leading-snug text-[var(--t-dim)]">${esc(t("Uygulamadan çıkınca verilerin kendiliğinden iCloud Drive'a (AYK+ klasörü) yedeklenir."))}</p>`)
    + `<div class="grid grid-cols-2 gap-2">`
    + (m.conflict
      ? `<button data-icloud-restore onclick="icloudRestore()" class="t-btn h-11 rounded-xl text-[13px]">${esc(t("Geri yükle|icloud"))}</button><button data-icloud-keep onclick="icloudKeepLocal()" class="t-btn-ghost h-11 rounded-xl text-[13px]">${esc(t("Bu telefondakini kullan"))}</button>`
      : `<button data-icloud-now onclick="icloudNow()" class="t-btn-ghost h-11 rounded-xl text-[13px]">${esc(t("Şimdi yedekle"))}</button><button data-icloud-restore onclick="icloudRestore()" class="t-btn-ghost h-11 rounded-xl text-[13px]">${esc(t("iCloud'dan geri yükle"))}</button>`)
    + `</div>`;
  if (box.dataset.h !== html) { box.innerHTML = html; box.dataset.h = html; }
}
// Profil açılınca: bekleyen yükleme doğrulanır (bulunduysa satır yenilenir)
function icloudRefresh() {
  const P = icloudPlugin(); if (!P || icloudBusy) return;
  const m = icloudMeta(); if (!m.at || num(m.up, 0) >= m.at) return;
  icloudCheckUpload(P).then(() => { icloudRender(); if (typeof renderBanner === "function") renderBanner(); });
}
async function icloudNow(opts = {}) {
  const r = await icloudSync(true, opts);
  if (r === "written") { const m = icloudMeta(); toast(num(m.up, 0) >= num(m.at, 0) ? t("iCloud'a yedeklendi") : t("Yedek hazır, iCloud'a yükleniyor")); }
  else if (r === "conflict") toast(t("iCloud'da başka bir yedek var; önce karar ver."), "error");
  else if (r === "skip") toast(t("Şu an yedeklenemiyor."), "error");
  else if (r !== "same") toast(r === "full" ? t("iCloud dolu; yedek alınamadı.") : r === "unavailable" ? t("iCloud Drive kapalı; yedek alınamadı.") : t("iCloud yedeği alınamadı."), "error");
  return r;
}
// Geri yükleme her zamanki yoldan: onay → o anki hâl iç yedeğe → doğrulama (bozuksa mevcut veri değişmez)
async function icloudRestore() {
  const P = icloudPlugin(); if (!P || icloudBusy) return false;
  icloudBusy = true;
  try {
    let res;
    try { res = await P.read(); }
    catch (e) { const c = icloudErrCode(e); sayAlert(t("iCloud yedeği okunamadı"), c === "unavailable" ? t("iCloud Drive kapalı görünüyor. Verilerin değişmedi.") : c === "notfound" ? t("iCloud'da AYK+ yedeği bulunamadı. Verilerin değişmedi.") : t("Dosya okunamadı. Verilerin değişmedi.")); return false; }
    const ok = await restoreFromText(res && res.text);
    if (ok) {
      // geri yüklenen dosya artık bu kurulumun: sonraki yazma bu cihaz adına; dosyanın şimdiki zamanı not edilir ki
      // bundan SONRA başka cihaz yazarsa yine sorulsun (F2). Küçülme denetimi yeni boyuttan.
      let mod = 0;
      try { mod = num((await P.status()).modified, 0); } catch (e) { mod = 0; }
      icloudSetMeta({ adopted: true, conflict: null, at: 0, up: 0, sig: "", len: JSON.stringify(state).length, fileMod: mod || Date.now(), err: "" });
      icloudRender();
    }
    return ok;
  } finally { icloudBusy = false; }
}
async function icloudKeepLocal() {
  if (!(await askConfirm(t("Bu telefondakiler kullanılsın mı?"), t("iCloud'daki yedeğin üzerine bu telefondaki veriler yazılacak. Eski yedek bir kez \"AYK-yedek-onceki\" adıyla iCloud Drive'daki AYK+ klasöründe saklanır."), t("Üzerine yaz"), true))) return;
  icloudSetMeta({ conflict: null });
  const r = await icloudNow({ override: true });
  if (r !== "written") icloudRender();
}

// Tetikler: uygulama arka plana geçince ve açılıştan 3 sn sonra (10 dk sınırıyla). bootApp çağırır (Profil'deki
// yazılmakta olan değer önce kaydedilsin diye ayna dinleyicisinden SONRA bağlanır).
function icloudInit() {
  if (!icloudPlugin()) return;
  document.addEventListener("visibilitychange", () => { if (document.visibilityState === "hidden") icloudSync(); });
  window.addEventListener("pagehide", () => { icloudSync(); });
  setTimeout(() => { icloudSync(); }, 3000);
}
