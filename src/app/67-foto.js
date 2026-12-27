
// ============================================================================
// v102 — Değişim fotoğrafları. state'e yalnız iki görünüm tercihi girer.
// "liste" aynı işlemin küçük kopyasıdır. Kilo ekranında foto.getAll() büyük JPEG'leri de okurdu.
// ============================================================================
const FT_ANGLES = ["on", "yan", "arka"];
const ft = { rows: null, epoch: 0, loading: null, busy: false, stack: [], sheet: "", angle: "on", wipes: 0 };
const ftActive = () => state.settings.photosShow && state.activeTab === "progress" && state.progressView === "kilo";
const ftView = () => ft.stack[ft.stack.length - 1];
const ftAngle = key => ({ on: t("Ön"), yan: t("Yan"), arka: t("Arka") })[key];
const ftSort = (a, b) => b.gun.localeCompare(a.gun) || b.ts - a.ts;
const ftSmall = ({ id, aci, gun, kg, ts, kucuk }) => ({ id, aci, gun, kg, ts, kucuk });
const ftByAngle = angle => ft.rows.filter(row => row.aci === angle);
const ftFind = id => ft.rows.find(row => row.id === id);

// undo: "Geri al" yazması sekme değişince veya fotoğraflar gizlenince de tamamlanır; yalnız sıfırlama durdurur
const FT_WAIT = 10000;   // telefon yanıt vermezse ekran kilitli kalmasın
function ftStore(mode, value, undo = false) {
  const epoch = ft.epoch, wipes = ft.wipes;
  const stale = () => undo ? wipes !== ft.wipes : !state.settings.photosShow || epoch !== ft.epoch;
  return new Promise((resolve, reject) => {
    if (stale()) return reject();
    let tx, late = false;
    setTimeout(() => {
      late = true;
      try { if (tx) tx.abort(); } catch (e) { /* işlem zaten bitmiş */ }
      reject();
    }, FT_WAIT);
    const open = indexedDB.open("aykplus_foto", 1);
    open.onupgradeneeded = () => {
      for (const name of ["foto", "liste"]) open.result.createObjectStore(name, { keyPath: "id" });
    };
    open.onerror = () => reject(open.error);
    open.onsuccess = () => {
      const db = open.result;
      let request;
      try {
        if (late || stale()) return reject();
        const write = mode === "put" || mode === "delete";
        tx = db.transaction(write ? ["foto", "liste"] : mode === "list" ? "liste" : "foto", write ? "readwrite" : "readonly");
        tx.onabort = () => reject(tx.error);
        tx.oncomplete = () => resolve(request && request.result);
        if (mode === "list") request = tx.objectStore("liste").getAll();
        else if (mode === "get") request = tx.objectStore("foto").get(value);
        else if (mode === "put") {
          tx.objectStore("foto").put(value);
          tx.objectStore("liste").put(ftSmall(value));
        } else {
          tx.objectStore("foto").delete(value);
          tx.objectStore("liste").delete(value);
        }
      } catch (err) {
        if (tx) tx.abort();
        reject(err);
      } finally { db.close(); }
    };
  });
}

// Fabrika ayarlarına sıfırla: bağlantılar işlem bitince kapandığı için silme beklemez; olmazsa kullanıcıya söylenir
function ftWipe() {
  ftLeave();
  ft.wipes++;
  dropUndo("own");   // silinen fotoğraf, sıfırladıktan sonra geri gelmesin
  return new Promise(ok => {
    setTimeout(() => ok(false), FT_WAIT / 2);
    try {
      const r = indexedDB.deleteDatabase("aykplus_foto");
      r.onsuccess = () => ok(true);
      r.onerror = () => ok(false);   // başka sekme kullanıyorsa (onblocked) kapanınca silinir; süre yukarıda sınırlı
    } catch (e) { ok(!window.indexedDB); }
  });
}

// Her URL yalnızca onu kullanan DOM parçası kadar yaşar.
function ftMount(root, html, preview) {
  // v103: aynı fotoğraf yeni çizimde de varsa adresi hemen verilir (her dokunuşta boş kare ve kırık resim simgesi yanıp sönüyordu)
  const old = new Map();
  root.querySelectorAll("img[src]").forEach(img => { if (img.ftKey && !old.has(img.ftKey)) old.set(img.ftKey, img.src); else URL.revokeObjectURL(img.src); });
  root.innerHTML = html;
  const imgs = [...root.querySelectorAll("img[data-ft]")].filter(img => {
    const k = img.dataset.ft && img.dataset.ft + (img.hasAttribute("data-big") ? "|b" : "|s"), src = k && old.get(k);
    if (!src || !ftActive()) return true;
    old.delete(k); img.ftKey = k; img.src = src;
    return false;
  });
  old.forEach(src => URL.revokeObjectURL(src));
  const url = data => URL.createObjectURL(new Blob([data], { type: "image/jpeg" }));
  imgs.forEach(async img => {
    const id = img.dataset.ft, live = () => img.isConnected && ftActive();
    try {
      if (!id) { if (live()) img.src = url(preview); return; }
      const small = ftFind(id).kucuk;
      if (small && live()) { img.src = url(small); img.ftKey = id + "|s"; }
      if (!img.hasAttribute("data-big")) return;
      const big = url((await ftStore("get", id)).img), pre = new Image();   // büyüğü hazır olunca küçüğün yerine geçer
      pre.src = big;
      try { await pre.decode(); } catch (e) { URL.revokeObjectURL(big); throw e; }
      if (!live()) { URL.revokeObjectURL(big); return; }
      if (img.src) URL.revokeObjectURL(img.src);
      img.src = big; img.ftKey = id + "|b";
    } catch {
      if (img.isConnected && ftActive()) toast(t("Fotoğraf açılamadı."), "error");
    }
  });
}
function ftLeave() {
  if (!ft.rows && !ft.loading && !ft.stack.length && !ft.sheet) return;
  ft.epoch++;
  ft.rows = ft.loading = null;
  ft.stack = [];
  ftCloseSheet();
  ftPage();
  if ($("ftCard")) { ftMount($("ftCard"), ""); $("ftCard").remove(); }
  ftBlur(true);   // perdeyi de kapatır
}
function ftSync() {
  if (!ftActive() || !$("ftCard")) return ftLeave();
  if (ft.rows) return ftCardDraw();
  if (ft.loading) return ft.loading;
  ftBlur(true);
  const epoch = ft.epoch;
  ft.loading = ftStore("list").then(rows => {
    if (epoch !== ft.epoch || !ftActive()) return;
    ft.rows = rows.filter(row => FT_ANGLES.includes(row.aci) && typeof row.id === "string" &&
      /^\d{4}-\d\d-\d\d$/.test(row.gun) && Number.isFinite(row.ts) &&
      row.kucuk instanceof ArrayBuffer).map(row => Number.isFinite(row.kg) ? row : { ...row, kg: null }).sort(ftSort);
    ftCardDraw();
  }).catch(() => {
    if (epoch === ft.epoch) $("ftCard")?.remove();
  }).finally(() => { if (epoch === ft.epoch) ft.loading = null; });
  return ft.loading;
}
async function ftSearch() {
  if (!state.settings.photosShow) return;
  araProg("kilo");
  await ft.loading;
  if (ftActive() && ft.rows) araTo($("ftCard"));
  else if (ftActive()) toast(t("Bu cihazda fotoğraf saklama alanı açılamadı."), "error");
}
async function ftWrite(record, remove, done) {
  if (ft.busy || !state.settings.photosShow) return;
  ft.busy = true;
  const epoch = ft.epoch;
  try {
    await ftStore(remove ? "delete" : "put", remove ? record.id : record);
  } catch {
    toast(t("Fotoğraf değişikliği kaydedilemedi. Telefondaki boş alanı kontrol edip tekrar dene."), "error");
    return;
  } finally { ft.busy = false; }
  if (epoch !== ft.epoch || !ft.rows) return;
  ftRowsPut(record, remove);
  done();
}
function ftRowsPut(record, remove) {
  ft.rows = ft.rows.filter(row => row.id !== record.id);
  if (!remove) ft.rows.push(ftSmall(record));
  ft.rows.sort(ftSort);
  ftCardDraw();
}
// Silinen fotoğraf yalnız "Geri al" düğmesinde durur: yazılamazsa düğme yeniden gösterilir, fotoğraf kaybolmaz
async function ftRestore(record) {
  const wipes = ft.wipes;
  try { await ftStore("put", record, true); }
  catch {
    if (wipes === ft.wipes) offerUndo(t("Fotoğraf geri getirilemedi"), () => ftRestore(record), t("Telefondaki boş alanı kontrol edip yeniden dene."));
    return;
  }
  await ft.loading;   // liste o sırada okunuyorsa üstüne yazmasın
  if (!ft.rows) return;
  ftRowsPut(record);
  if (["list", "compare"].includes(ftView()?.type) && !ft.sheet) ftPage();
}

function ftBlur(blur) {
  document.body.classList.toggle("ft-blur", blur);
  const eye = $("ftEye");
  if (eye) {
    eye.innerHTML = svgI(blur ? "ftClosed" : "ftEye", 22);
    eye.setAttribute("aria-label", blur ? t("Fotoğrafları göster") : t("Fotoğrafları gizle"));
  }
  ftCurtain();
}
// Açık fotoğraf varken uygulama değiştiricide yerel perde çekilir (yalnız iPhone uygulaması)
let ftCurtainOn = false;
function ftCurtain() {
  const on = ftActive() && (ftView()?.type === "save" || !!(ft.rows && ft.rows.length) && !document.body.classList.contains("ft-blur"));
  if (on === ftCurtainOn) return;
  ftCurtainOn = on;
  const p = quickPlugin();
  if (p && p.setPrivate) Promise.resolve(p.setPrivate({ on })).catch(() => {});
}
function ftBackground() {
  if (ft.rows) ftBlur(true);
  $("ftPreview")?.parentElement.classList.add("ft-private");
}
document.addEventListener("visibilitychange", () => {
  if (document.hidden || document.visibilityState === "hidden") ftBackground();
});
window.addEventListener("pagehide", ftBackground);
function ftShow(show, notify = false) {
  const st = state.settings, hint = !st.photosHideTip;
  st.photosShow = show;
  if (!show && notify) st.photosHideTip = true;
  ftBlur(true);
  renderAll();
  if (!show && notify) offerUndo(t("Fotoğraflar gizlendi"), () => ftShow(true), hint ? t("Geri getirmek için: Profil → Görünüm ve dil") : "");
}
function ftPrivacy() {
  if (document.body.classList.contains("ft-blur")) return ftBlur(false);
  const choice = (action, icon, title, hint) => `<button class="ft-choice ft-flex" onclick="ftCloseSheet(); ${action}">
    <span class="ft-tile">${svgI(icon)}</span><span class="ft-grow">${title}<span class="ft-sub">${hint}</span></span></button>`;
  ftSheetOpen("privacy", t("Fotoğrafları gizle"),
    choice("ftBlur(true)", "ftClosed", t("Bulanıklaştır"), t("Kart kalır, fotoğraflar belli olmaz.")) +
    choice("ftShow(false,true)", "ftGone", t("Tamamen gizle"), t("Kart da görünmez. Fotoğrafların silinmez.")));
}
function ftGuard(html, preview = false) {
  return `<div class="ft-guard ${preview ? "" : "ft-private"}">${html}<button class="ft-show" onclick="ftBlur(false)"><i>${svgI("ftEye",18)}${t("Göstermek için dokun")}</i></button></div>`;
}
function ftLock() {
  return `<div class="ft-lock">${svgI("ftLock",17)}${t("Yalnız bu telefonda durur, AYK+ hiçbir yere göndermez.")}</div>`;
}
function ftDate(gun, year = false, long = false) {
  return esc(fmtDay(gun + "T12:00:00", { day:"numeric", month:long ? "long" : "short", year:year ? "numeric" : undefined }));
}
function ftWeight(kg) { return kg == null ? "" : esc(fmtW(kg, { body:true })); }
function ftDelta(a, b, unit = true) {
  if (a == null || b == null) return "";
  const diff = round1(bodyKgToDisp(b - a));
  return (diff < 0 ? "−" : diff > 0 ? "+" : "") + esc(fmtNum(Math.abs(diff))) + (unit ? " " + wUnit() : "");
}
function ftDuration(a, b) {
  const days = Math.round((Date.parse(b.gun) - Date.parse(a.gun)) / DAY_MS);
  return days < 14 ? tn(days, "{n} gün") : tn(Math.round(days / 7), "{n} hafta");
}
function ftImg(row, big = false) {
  return `<img data-ft="${esc(row.id)}" ${big ? "data-big" : 'loading="lazy"'} alt="${big ? esc(ftName(row)) : ""}" draggable="false">`;
}
// En yeni günün açılarından (önce Ön, Yan, Arka) başka günde de çekilmiş olan
function ftMain() {
  const two = key => new Set(ftByAngle(key).map(row => row.gun)).size > 1;
  for (const gun of new Set(ft.rows.map(row => row.gun))) {
    const key = FT_ANGLES.find(k => two(k) && ft.rows.some(row => row.gun === gun && row.aci === k));
    if (key) return key;
  }
  return FT_ANGLES.find(k => ftByAngle(k).length > 1);
}
function ftLatest() { return FT_ANGLES.map(k => ft.rows.find(row => row.gun === ft.rows[0].gun && row.aci === k)).find(Boolean); }
function ftName(row) { return ftAngle(row.aci) + ", " + fmtDay(row.gun + "T12:00:00", { day:"numeric", month:"long", year:"numeric" }); }
function ftPair(angle, id) {
  const a = angle || ftMain();
  if (!a) return [];
  const rows = ftByAngle(a);
  if (rows.length < 2) return [];
  return [id && id !== rows[0].id ? ftFind(id) : rows.find(row => row.gun !== rows[0].gun) || rows[1], rows[0]];
}
function ftCompareButton(pair, primary = false) {
  return `<button class="p-btn ${primary ? "pri" : ""}" onclick="ftCompare()" ${pair.length ? "" : "disabled"}>${svgI("ftCompare",19)}${t("Karşılaştır")}</button>`;
}
function ftCardDraw() {
  const root = $("ftCard");
  if (!root || !ftActive()) return;
  const title = t("Değişim fotoğrafları"), count = ft.rows.length;
  if (!count) return ftMount(root, `<button class="ft-row" onclick="ftAdd()"><span class="ft-tile">${svgI("ftCamera",22)}</span>
    <span class="ft-tx"><b>${title}</b><span>${t("İstersen ekle. Yalnız bu telefonda durur.")}</span></span>${svgI("chevR")}</button>`);
  const pair = ftPair(), [a,b] = pair, photos = a ? pair : [ftLatest()];
  const cards = photos.map(row => `<button onclick="ftDetail(${esc(JSON.stringify(row.id))})">
    <span class="ft-ph">${ftImg(row)}<span class="ft-tag top">${ftAngle(row.aci)}</span></span>
    <span class="ft-cap"><b>${ftDate(row.gun)}</b>${ftWeight(row.kg)}</span></button>`).join("");
  const prompt = `<button class="ft-prompt" onclick="ftAdd(ftLatest().aci)">${svgI("ftCamera",24)}${t("Aynı açıdan bir fotoğraf daha ekle")}</button>`;
  ftMount(root, `<div class="p-card ft-card">
    <div class="p-sec"><h3>${title}</h3><button id="ftEye" class="ft-ic" onclick="ftPrivacy()"></button></div>
    ${a ? ftGuard(`<div class="ft-two">${cards}</div>`) : `<div class="ft-two"><div class="ft-n" style="--n:3" data-one>${ftGuard(cards)}</div>${prompt}</div>`}
    ${a && a.gun !== b.gun ? `<div class="ft-diff"><span>${t("Aradaki fark")}</span><b class="t-display">${upperL(ftDuration(a,b))}</b>
      ${ftDelta(a.kg,b.kg) ? `<b class="t-display">${upperL(ftDelta(a.kg,b.kg))}</b>` : ""}</div>` : ""}
    <div class="ft-btns">${ftCompareButton(pair)}<button class="p-btn" onclick="ftAdd()">${svgI("ftCamera",19)}${t("Ekle")}</button></div>
    <button class="ft-all" onclick="ftList()">${t("Bütün fotoğraflar")}<span>${count}${svgI("chevR",17)}</span></button></div>`);
  ftBlur(document.body.classList.contains("ft-blur"));
}

// Aynı tam ekran içinde geri dönülecek görünüm ve kaydırma konumu saklanır.
function ftPush(view) {
  if (ftView()) ftView().scroll = $("ftBody").scrollTop;
  else ft.opener = document.activeElement;
  ft.stack.push(view);
  ftPage(1);
}
async function ftBack(saved) {
  if (ft.busy) return;
  if (ft.sheet) return ftCloseSheet();
  const view = ftView();
  if (!view) return;
  if (view.type === "save" && !saved && (!(await askConfirm(t("Fotoğraf kaydedilmedi"), t("Çıkarsan bu fotoğraf kaybolur."), t("Çık|kaydetmeden"), true)) || ftView() !== view)) return;
  ft.stack.pop();
  ftPage(-1);
}
function ftPage(animate = 0) {   // 1: ileri, -1: geri
  const page = $("fotoPage"), view = ftView();
  page.classList.toggle("hidden", !view);
  document.body.classList.toggle("ft-open", !!view);
  ftCurtain();
  if (!view) {
    const was = page.innerHTML !== "";
    ftMount(page, "");
    if (was && animate) (ft.opener && ft.opener.isConnected ? ft.opener : $("ftCard")?.querySelector("button"))?.focus({preventScroll:true});   // VoiceOver yerini kaybetmesin
    return;
  }
  const { title, end = "", body, foot = "" } = ({ save:ftSaveHtml, list:ftListHtml, detail:ftDetailHtml, compare:ftCompareHtml })[view.type](view);
  ftMount(page, `<header class="ft-top"><div>
    <button class="ft-rnd" aria-label="${t("Geri")}" onclick="ftBack()">${svgI("chevL",22,2.2)}</button>
    <h2 class="t-display" tabindex="-1" id="ftTitle">${upperL(title)}</h2>${end}</div></header>
    <div id="ftBody" class="ft-body">${body}</div>${foot ? `<footer class="ft-foot ${view.type === "list" ? "one" : ""}">${foot}</footer>` : ""}`, view.img);
  $("ftBody").scrollTop = view.scroll || 0;
  const active = page.querySelector(".ft-strip .on");
  if (active) active.parentElement.scrollLeft = active.offsetLeft - active.parentElement.clientWidth / 2;
  if (animate) {
    $("ftTitle").focus({preventScroll:true});
    /* v55 ANİM: fotoğraf ekranı */
    if (animOK()) animPlay($("ftBody"), [{opacity:.4,transform:`translateX(${animate * 16}px)`},{opacity:1,transform:"none"}], {duration:200,easing:ANIM_EASE});
  }
}
function ftSheetOpen(kind, title, body) {
  ft.sheetOpener = document.activeElement;
  ft.sheet = kind;
  ftMount($("ftSheet"), `${kind === "privacy" ? '<div class="ft-handle"></div>' : ""}
    <div class="ft-flex"><h3 id="ftSheetTitle">${title}</h3>
    <button aria-label="${t("Kapat")}" class="ft-tile" onclick="ftCloseSheet()">${svgI("x")}</button></div>${body}`);
  openModal("fotoModal");
  $("ftSheet").scrollTop = 0;
  $("ftSheet").querySelector("button").focus({preventScroll:true});
}
function ftCloseSheet() {
  if (!ft.sheet) return;
  ft.sheet = "";
  closeModal("fotoModal");
  ftMount($("ftSheet"), "");
  if (ft.sheetOpener && ft.sheetOpener.isConnected) ft.sheetOpener.focus({preventScroll:true});
}
document.addEventListener("keydown", event => {
  if (event.key === "Escape" && (ft.sheet || ftView()) && !uiDlg) {
    event.preventDefault();
    ftBack();
  }
});
let ftSwipe;
$("fotoPage").addEventListener("touchstart", event => {
  const p = event.touches[0];
  ftSwipe = event.touches.length === 1 && !event.target.closest(".ft-strip,.ft-sl,input") &&
    p.clientX < 35 ? [p.clientX,p.clientY] : null;   // yalnız sol kenar: altta "Kaydet" düğmeleri var
}, {passive:true});
$("fotoPage").addEventListener("touchend", event => {
  if (!ftSwipe) return;
  const [x,y] = ftSwipe, p = event.changedTouches[0];
  ftSwipe = null;
  if (p.clientX - x > 60 && Math.abs(p.clientY - y) < 45) ftBack();
}, {passive:true});

function ftSeg(keys, labels, selected, handler, disabled = []) {
  return `<div class="t-seg" style="grid-template-columns:repeat(${keys.length},minmax(0,1fr))">${keys.map((key,i) =>
    `<button class="${selected === key ? "on" : ""}" aria-pressed="${selected === key}" onclick="${handler}('${key}',this)" ${disabled.includes(key) ? "disabled" : ""}>${labels[i]}</button>`).join("")}</div>`;
}
function ftSelect(angle, btn) {
  if (ft.sheet === "add") ft.angle = angle;
  else ftView().aci = angle;
  for (const el of btn.parentNode.children) {
    el.classList.toggle("on", el === btn);
    el.setAttribute("aria-pressed", el === btn);
  }
}
function ftFigure(angle) {
  const side = angle === "yan";
  const path = side ? "M31 5a6 6 0 1 1-6 8l-2-1 2-4Q27 5 31 5M30 17Q38 21 34 40L36 51 33 85H22L28 80 27 56Q25 50 28 42L25 29 28 18M31 25L30 47"
    : "M30 5a6 6 0 1 1 0 12 6 6 0 1 1 0-12M26 18 16 23 10 48 14 49 21 31 22 44 21 53 24 81 20 85H28L30 56 32 85H40L36 81 39 53 38 44 39 31 46 49 50 48 44 23 34 18M22 44H38" +
      (angle === "on" ? "M23 25Q30 29 37 25M30 37v1" : "M30 21V38M23 28 27 33M37 28 33 33");
  return `<svg viewBox="0 0 60 90" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.6" aria-hidden="true" class="ft-figure"><path d="${path}"/></svg>`;
}
function ftAdd(angle = "on") {
  if (!ft.rows || !ftActive()) return;
  ft.angle = angle;
  const options = FT_ANGLES.map(key => {
    const row = ftByAngle(key)[0];
    return `<button class="${key === angle ? "on" : ""}" aria-pressed="${key === angle}" onclick="ftSelect('${key}',this)">
      <span class="ft-ph">${row ? ftImg(row) : ftFigure(key)}<span class="ft-ck">${svgI("check",16,3)}</span></span>
      ${ftAngle(key)}<small>${row ? ftDate(row.gun) : "—"}</small></button>`;
  }).join("");
  ftSheetOpen("add", t("Fotoğraf ekle"), `<p class="ft-hint">${t("Hangi açı?")}</p>
    <div class="ft-ang ft-private">${options}</div>
    <button class="ft-action w-btn" onclick="$('ftCamera').click()">${svgI("ftCamera")}${t("Kamerayı aç")}</button>
    <button class="ft-action" onclick="$('ftGallery').click()">${svgI("ftPic")}${t("Galeriden seç")}</button>${ftLock()}`);
}
async function ftJpeg(img, limit) {
  const scale = Math.min(1,limit / Math.max(img.naturalWidth,img.naturalHeight));
  const canvas = document.createElement("canvas");
  canvas.width = Math.max(1,Math.round(img.naturalWidth * scale));
  canvas.height = Math.max(1,Math.round(img.naturalHeight * scale));
  try {
    canvas.getContext("2d").drawImage(img,0,0,canvas.width,canvas.height);
    const blob = await new Promise(resolve => canvas.toBlob(resolve,"image/jpeg",.85));
    if (!blob || blob.type !== "image/jpeg") throw Error();
    return await blob.arrayBuffer();
  } finally { canvas.width = canvas.height = 0; }
}
function ftWeigh(day) {
  const log = state.weightLogs.slice().reverse().find(row => row.ts && num(row.weight) > 0 && todayStr(new Date(row.ts)) === day);
  return log ? num(log.weight) : null;
}
async function ftFile(input) {
  const file = input.files[0], epoch = ft.epoch;
  input.value = "";
  if (!file || !ftActive() || ft.busy) return;
  const retake = ftView()?.type === "save", url = URL.createObjectURL(file);
  ft.busy = true;
  try {
    const photo = new Image();
    photo.src = url;
    await photo.decode();
    const img = await ftJpeg(photo,1600), kucuk = await ftJpeg(photo,480);
    if (epoch !== ft.epoch || !ftActive()) return;
    if (retake) {
      Object.assign(ftView(), {img,kucuk});
      $("ftPreview").parentElement.classList.remove("ft-private");
      ftMount($("ftPreview"), '<img data-ft="" alt="">', img);
    } else {
      ftCloseSheet();
      const gun = todayStr();
      ftPush({type:"save", aci:ft.angle, gun, kg:ftWeigh(gun), img,kucuk});
    }
  } catch {
    toast(t("Fotoğraf açılamadı. JPEG veya PNG biçiminde başka bir fotoğraf seç."), "error");
  } finally {
    ft.busy = false;
    URL.revokeObjectURL(url);
  }
}
function ftDateInput(day) {
  return `<label class="ft-hint">${t("Tarih")}<span class="ft-input"><span id="ftDateLabel" class="ft-date" aria-hidden="true">${ftDate(day,true,true)}</span>
    <input type="date" id="ftDay" value="${esc(day)}" max="${todayStr()}" required onchange="ftDateChange()"></span></label>`;
}
function ftKgValue(kg) { return kg == null ? "" : fmtWNum(kg,{body:true}); }
function ftKgInput(kg) {
  return `<label class="ft-hint">${t("O günkü kilo ({unit})",{unit:wUnit()})}<span class="ft-input">
    <input id="ftKg" class="t-in" type="text" inputmode="decimal" value="${esc(ftKgValue(kg))}" autocomplete="off"></span></label>`;
}
function ftHint(view) {
  const source = view.kg == null ? "" : view.gun === todayStr() ? t("Kilo bugünkü tartından geldi.") : t("Kilo o günkü tartından geldi.");
  return source + " " + t("Boş bırakabilirsin; tartı geçmişini değiştirmez.");
}
function ftDateChange() {
  const day = $("ftDay").value, view = ftView();
  $("ftDateLabel").textContent = day ? fmtDay(day+"T12:00:00",{day:"numeric",month:"long",year:"numeric"}) : "—";
  if (view.type === "save" && day !== view.gun) {
    view.gun = day;
    if ($("ftKg").value.trim() === ftKgValue(view.kg)) {   // elle yazılan kilo tarih değişince silinmez
      view.kg = ftWeigh(day);
      $("ftKg").value = ftKgValue(view.kg);
      $("ftHint").textContent = ftHint(view);
    }
  }
}
function ftSaveHtml(view) {
  return {title:t("Fotoğrafı kaydet"),
    body:`${ftGuard('<div class="ft-preview ft-ph" id="ftPreview"><img data-ft="" alt=""></div>',true)} 
      ${ftSeg(FT_ANGLES,FT_ANGLES.map(ftAngle),view.aci,"ftSelect")}
      <div class="ft-f">${ftDateInput(view.gun)}${ftKgInput(view.kg)}</div>
      <p class="p-fine" id="ftHint">${ftHint(view)}</p>
      ${ft.rows.length ? "" : `<p class="p-fine">${t("Fotoğraflar AYK+ yedeğine girmez. Uygulamayı silersen onlar da silinir.")}</p>`}`,
    foot:`<button class="p-btn" onclick="$('ftCamera').click()">${t("Yeniden çek")}</button><button class="p-btn pri" id="ftSave" onclick="ftSave()">${t("Kaydet")}</button>`};
}
async function ftSave() {
  if (ft.busy) return;
  const view = ftView(), fresh = view.type === "save", row = fresh ? view : ftFind(view.id);
  const gun = $("ftDay") ? $("ftDay").value : row.gun;
  if (!gun || gun > todayStr() || !/^\d{4}-\d\d-\d\d$/.test(gun)) return toast(t("Bugünü veya geçmiş bir tarihi seç."),"error");
  let kg = row.kg;
  if ($("ftKg")) {
    const raw = $("ftKg").value.trim();
    if (raw && (!/^\d+(?:[.,]\d+)?$/.test(raw) || num(raw) <= 0 || !(keepBodyKg(num(raw),kg) > 0))) return toast(t("Geçerli bir kilo yaz veya alanı boş bırak."),"error");
    if (raw !== ftKgValue(kg)) kg = raw ? keepBodyKg(num(raw),kg) : null;
  }
  if (fresh) {
    const ts = Date.now(), id = ts.toString(36) + Math.random().toString(36).slice(2);
    await ftWrite({id,aci:view.aci,gun,kg,ts,img:view.img,kucuk:view.kucuk},false,() => ftBack(true));
  } else {
    await ftChange(row.id, {gun,kg});
  }
}

function ftList() { ftPush({type:"list", filter:"all"}); }
function ftFilter(key) { Object.assign(ftView(), {filter:key,scroll:0}); ftPage(); }
function ftListHtml(view) {
  const angle = view.filter === "all" ? null : view.filter;
  const days = new Map();
  ft.rows.forEach(row => {
    if (angle && row.aci !== angle) return;
    if (!days.has(row.gun)) days.set(row.gun, {gun:row.gun, kg:null, items:[]});
    const day = days.get(row.gun);
    if (day.kg == null) day.kg = row.kg;
    day.items.push(row);
  });
  const groups = Array.from(days.values());
  const timeline = groups.map(({gun,kg,items},i) => {
    const prev = groups[i+1]?.kg, diff = ftDelta(prev, kg, false);
    const tiles = items.sort((a,b) => FT_ANGLES.indexOf(a.aci) - FT_ANGLES.indexOf(b.aci)).map(row =>
      `<button class="ft-gi" aria-label="${esc(ftName(row))}" onclick="ftDetail(${esc(JSON.stringify(row.id))})"><span class="ft-ph">${ftImg(row)}</span>${ftAngle(row.aci)}</button>`).join("");
    return `<section class="ft-day"><div class="ft-dh"><h3>${ftDate(gun,true,true)}</h3><span><b>${ftWeight(kg)}</b>
      ${diff && kg !== prev ? svgI(kg < prev ? "down" : "up",16) : ""}${diff}</span></div><div class="ft-n" style="--n:${Math.min(3, items.length)}"${items.length === 1 ? ' data-one' : ""}>${ftGuard(`<div class="ft-g">${tiles}</div>`)}</div></section>`;
  }).join("");
  return {title:t("Fotoğraflar"), end:`<button class="ft-rnd pri" aria-label="${t("Fotoğraf ekle")}" onclick="ftAdd('${angle || "on"}')">${svgI("plus",24)}</button>`,
    body:ftSeg(["all",...FT_ANGLES],[t("Tümü"),...FT_ANGLES.map(ftAngle)],view.filter,"ftFilter") + ftLock() +
      (timeline || `<div class="grid place-items-center text-center px-6" style="min-height:46vh"><div>
        <span class="yz-ic mx-auto mb-3">${svgI("ftCamera",22)}</span><b class="block text-[17px]">${t("Henüz fotoğraf yok.")}</b>
        <p class="text-[13px] t-muted mt-1">${t("Aynı açı ve ışıkta çekersen değişim daha net görünür.")}</p></div></div>`),
    foot:timeline ? ftCompareButton(ftPair(angle),true) : `<button class="p-btn pri" onclick="ftAdd('${angle || "on"}')">${svgI("plus",19)}${t("Fotoğraf ekle")}</button>`};
}
function ftDetail(id) { ftPush({type:"detail",id}); }
function ftDetailHtml(view) {
  const row = ftFind(view.id);
  const field = (name,label,text) => `<button class="ft-flex" onclick="ftEdit('${name}')">${label}<b>${text}</b>${svgI("chevR",17)}</button>`;
  return {title:ftAngle(row.aci),
    body:ftGuard(`<div class="ft-detail ft-ph">${ftImg(row,true)}</div>`) + `<div class="ft-fields">${field("day",t("Tarih"),ftDate(row.gun,true,true))}${field("kg",t("Kilo"),ftWeight(row.kg) || "—")}</div>`,
    foot:`<button class="p-btn ft-danger" onclick="ftChange(ftView().id)">${svgI("trash")}${t("Sil")}</button>${ftCompareButton(ftPair(row.aci),true)}`};
}
function ftEdit(field) {
  const row = ftFind(ftView().id);
  ftSheetOpen("edit",field === "day" ? t("Tarih") : t("Kilo"),
    (field === "day" ? ftDateInput(row.gun) : ftKgInput(row.kg)) +
    `<button class="ft-action w-btn" onclick="ftSave()">${t("Kaydet")}</button>`);
}
async function ftChange(id, changes) {
  if (ft.busy) return;
  ft.busy = true;
  let record;
  try {
    record = await ftStore("get",id);
    if (!record) throw Error();
  } catch {
    toast(t("Fotoğraf açılamadı."),"error");
    return;
  } finally { ft.busy = false; }
  if (ftView()?.id !== id) return;
  if (changes) return ftWrite({...record,...changes},false,() => { ftCloseSheet(); ftPage(); });
  return ftWrite(record,true,() => {
    ftBack();
    offerUndo(t("Fotoğraf silindi"), () => ftRestore(record));
  });
}

function ftCompare() {
  const view = ftView(), id = view?.id;
  const angle = id ? ftFind(id).aci : view?.filter === "all" ? null : view?.filter;
  const pair = ftPair(angle,id);
  if (pair.length) ftPush({type:"compare",mode:"side",pair,slot:0,split:50});
}
function ftMode(key) { ftView().mode = key; ftPage(); }
function ftCompareAngle(key) { ftView().pair = ftPair(key); ftPage(); }
function ftSlot(index) {
  const view = ftView();
  view.slot = index;
  $("fotoPage").querySelectorAll("[data-slot],[data-choice]").forEach(el => {
    const on = el.dataset.slot != null ? Number(el.dataset.slot) === index : el.dataset.choice === view.pair[index].id;
    el.classList.toggle("on", on);
    el.setAttribute("aria-pressed", on);
    if (on && el.dataset.choice) el.scrollIntoView({block:"nearest",inline:"nearest"});
  });
}
function ftPick(id) {
  const view = ftView(), row = ftFind(id), at = view.pair.findIndex(x => x.id === id);
  if (at >= 0) return ftSlot(at);
  view.pair[view.slot] = row;
  view.pair.sort((a,b) => ftSort(b,a));
  view.slot = view.pair.indexOf(row);
  view.scroll = $("ftBody").scrollTop;
  ftPage();
}
// Ayraç parmak yana gidince oynar; dikey kaydırma sayfayı kaydırır, ayraca dokunmaz
let ftDragAt = null;
function ftDrag(event) {
  const box = event.currentTarget, input = box.querySelector("input");
  if (event.type === "pointerdown") { ftDragAt = { x:event.clientX, y:event.clientY, on:false }; return; }
  if (!ftDragAt) return;
  const dx = Math.abs(event.clientX - ftDragAt.x), dy = Math.abs(event.clientY - ftDragAt.y), up = event.type === "pointerup";
  if (!ftDragAt.on && (up ? dx < 7 && dy < 7 : dx > 6 && dx > dy)) {
    ftDragAt.on = true;
    if (!up) { try { box.setPointerCapture(event.pointerId); } catch (e) { /* parmak kalkmış */ } }
  }
  if (ftDragAt.on) {
    const rect = box.getBoundingClientRect();
    input.value = Math.round((event.clientX - rect.left) * 100 / rect.width);
    ftSlide(input);
  }
  if (up) ftDragAt = null;
}
function ftSlide(input) {
  ftView().split = input.valueAsNumber;
  input.parentElement.style.setProperty("--x",input.value+"%");
  input.setAttribute("aria-valuenow",input.value);
}
function ftCompareHtml(view) {
  const [a,b] = view.pair, diff = ftDelta(a.kg,b.kg);
  const tag = (row,i) => `<span class="ft-tag top ${i ? "r" : ""}">${ftDate(row.gun)}</span>`;
  const side = () => `<div class="ft-two">${view.pair.map((row,i) => `<div class="ft-ph">${ftImg(row,true)}${tag(row,i)}</div>`).join("")}</div>`;
  const overlay = () => `<div class="ft-sl" style="--x:${view.split}%" onpointerdown="ftDrag(event)" onpointermove="ftDrag(event)" onpointerup="ftDrag(event)" onpointercancel="ftDragAt=null">${ftImg(b,true)}
    <img data-ft="${esc(a.id)}" class="ft-before" data-big alt="${esc(ftName(a))}" draggable="false">
    ${tag(a,0)}${tag(b,1)}<span class="ft-ln"></span><span class="ft-kn">${svgI("ftSlide",23,2.7)}</span>
    <input type="range" role="slider" min="0" max="100" value="${view.split}" aria-valuenow="${view.split}" aria-label="${t("Önce ve sonra ayracı")}" oninput="ftSlide(this)"></div>`;
  const slots = view.pair.map((row,i) => `<button class="${i === view.slot ? "on" : ""}" data-slot="${i}" aria-pressed="${i === view.slot}" onclick="ftSlot(${i})">
    <span>${i ? t("Sonra") : t("Önce")}</span><em>${ftWeight(row.kg)}</em><b>${ftDate(row.gun,true)}</b></button>`).join("");
  const strip = ftByAngle(a.aci).reverse().map(row => `<button data-choice="${esc(row.id)}" class="${view.pair[view.slot].id === row.id ? "on" : ""}" aria-pressed="${view.pair[view.slot].id === row.id}"
    onclick="ftPick(${esc(JSON.stringify(row.id))})"><span class="ft-ph">${ftImg(row)}</span>${ftDate(row.gun)}</button>`).join("");
  return {title:t("Karşılaştır"), end:`<div class="ft-dif2"><b class="t-display">${upperL(diff)}</b><span>${a.gun === b.gun ? "" : ftDuration(a,b)}</span></div>`,
    body:ftSeg(["side","over"],[t("Yan yana"),t("Üst üste")],view.mode,"ftMode") +
      ftGuard(`<div class="ft-cmp">${view.mode === "side" ? side() : overlay()}</div>`) +
      `<div class="ft-dt">${slots}</div>` +
      ftSeg(FT_ANGLES,FT_ANGLES.map(ftAngle),a.aci,"ftCompareAngle",FT_ANGLES.filter(key => ftByAngle(key).length < 2)) +
      `<div class="ft-strip ft-private">${strip}</div>`};
}

Object.assign(ICON, {
  ftCamera:"M3 7h4l2-3h6l2 3h4v13H3zM12 9a4 4 0 1 0 0 8 4 4 0 1 0 0-8",
  ftEye:"M2.5 12Q12-3 21.5 12Q12 27 2.5 12M12 9a3 3 0 1 0 0 6 3 3 0 1 0 0-6",
  ftClosed:"M3 3l18 18M9 5Q16 3 22 12l-3 4M5 8l-3 4Q8 21 16 18M9 10a3 3 0 0 0 5 5",
  ftCompare:"M4 5h16v14H4zM12 2v20",
  ftLock:"M6 10h12v10H6zM8 10V7a4 4 0 1 1 8 0v3",
  ftSlide:"M9 8l-4 4 4 4M15 8l4 4-4 4",
  ftPic:"M3 4h18v16H3zM3 16l5-5 5 5 3-3 5 5M15 9h.2",
  ftGone:"M3 3l18 18M7 4h13v13M4 7v13h13M4 16l4-4 7 7"
});

