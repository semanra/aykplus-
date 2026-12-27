// ============================================================================
// v96 — BESİN ARAMA KİPİ ve TEK DOKUNUŞLA EKLEME (Beslenme → Besinler)
// Kutuya dokununca üstteki hedef / öneri / Besin–İçecek bölümleri (yazarken kategori ve süzgeçler de) çekilir, kutu en üste gelir,
// sonuçlar klavyenin arkasında kalmaz. Boş kutuda son ve sık eklenenler çıkar. Satırdaki "+" son kullanılan miktarı hemen ekler
// (Geri al ile); satırın kendisi eskisi gibi miktar kartını açar.
// ============================================================================
function foodSearchBtns() {
  const has = !!$("foodSearch").value;
  $("foodSearchX").classList.toggle("hidden", !has); $("foodSearchX").classList.toggle("flex", has);
  $("foodSearchBc").classList.toggle("hidden", has); $("foodSearchBc").classList.toggle("flex", !has);
}
function foodQuickIds(limit = 12) {
  const db = getFoodDB();
  return [...new Set([...(foodUI.keep || state.recentFoods), ...frequentFoodsCached(40)])]
    .filter(id => db[id] && !isHiddenFood(db[id]) && foodKindOk(id, db[id]) && foodFiltersOk(db[id])).slice(0, limit);
}
function foodQuickAmt(id, f) {
  const last = state.foodAmts && Object.prototype.hasOwnProperty.call(state.foodAmts, id) ? num(state.foodAmts[id], 0) : 0;
  const def = round1(num(f.def, 1));
  return last > 0 ? round1(last) : def > 0 ? def : isScalable(f) ? 100 : 1;
}
function foodSearchMode() {
  const v = $("nvFoods");
  if (v.classList.contains("fs-focus")) return;
  const was = v.classList.contains("fs-on");
  v.classList.add("fs-on", "fs-focus");
  foodUI.quickList = true;
  if (!$("foodSearch").value.trim() && !foodUI.sel) renderFoodList();
  window.scrollTo(0, 0);
  if (!was && animOK()) ["foodMealChips", "foodList"].forEach(id => animPlay($(id), [{ opacity: 0, transform: "translateY(14px)" }, { opacity: 1, transform: "none" }], { duration: 230, easing: ANIM_EASE }));
}
let foodListTouch = 0;
document.addEventListener("pointerdown", e => { if (e.target instanceof Element && e.target.closest("#foodList")) foodListTouch = Date.now(); }, { capture: true, passive: true });
function foodSearchBlur() {
  // odak hemen geri gelirse (düğmeye dokunup kutuya dönme) kip bozulmasın
  setTimeout(() => {
    if (document.activeElement === $("foodSearch")) return;
    foodSearchLeave();
  }, 60);
}
// Üstteki bölümler geri gelirken bakılan satır yerinde kalır
function foodSearchLeave() {
  const v = $("nvFoods");
  if (!v.classList.contains("fs-focus") && !v.classList.contains("fs-on")) return;
  const list = $("foodList"), y0 = list.getBoundingClientRect().top;
  v.classList.remove("fs-focus");
  if (!$("foodSearch").value.trim()) {
    v.classList.remove("fs-on");
    // listeye dokunarak / kaydırarak çıkıldıysa son-sık listesi parmağın altında değişmez; yoksa seçili kategori geri gelir
    if (foodUI.quickList && Date.now() - foodListTouch < 1000) document.querySelectorAll("#foodCats .solid").forEach(b => { b.classList.remove("solid"); b.setAttribute("aria-pressed", "false"); });
    else if (foodUI.quickList) { foodUI.quickList = false; if (state.activeTab === "nutrition" && state.nutriView === "foods") renderFoodList(); }
  }
  const d = list.getBoundingClientRect().top - y0;
  if (Math.abs(d) > 1) window.scrollBy(0, d);
}
function foodSearchClear() {
  $("foodSearch").value = "";
  foodUI.limit = 0;
  foodSearchInput();
  $("foodSearch").focus();
}
// Sekme / alt ekran değişince kip kapanır
function foodSearchSync() {
  foodSearchBtns();
  if (document.activeElement !== $("foodSearch") && !$("foodSearch").value.trim()) $("nvFoods").classList.remove("fs-on", "fs-focus");
}
// Yeni kullanıcı "ekledim ama sayılmadı" demesin: öğün işaretli değilken ilk 5 eklemede söylenir, sonra susar
function eatHint(meal) {
  const n = num(state.settings.eatHint, 0);
  if (!meal || meal.done || n >= 5) return "";
  state.settings.eatHint = n + 1;
  saveState();
  return t("Öğünde \"Yedim\" deyince sayılır");
}
let quickAddAt = 0, quickAddId = "";
function quickAddFood(id) {
  const f = getFoodDB()[id], tIdx = foodTargetIdx();
  if (!f) return;
  if (tIdx < 0) { toast(t("Önce bir öğün oluştur"), "error"); return; }
  if (id === quickAddId && Date.now() - quickAddAt < 350) return;   // çift dokunma iki kez eklemesin
  quickAddAt = Date.now(); quickAddId = id;
  const amt = foodQuickAmt(id, f), menu = foodUI.dest === "menu";
  if (!foodUI.keep) foodUI.keep = state.recentFoods.slice();
  snapshot();
  const list = menu ? curMeals() : ensureDayCopy();
  const title = list[tIdx].title;
  quickAdd(tIdx, id, amt, list);
  offerUndo(t(menu ? "{a} {u} {f} → {m} (menüne, her gün)" : "{a} {u} {f} → {m} (yalnızca bugün)", { a: fmtNum(amt), u: unitL(amt, f.unit), f: foodNameL(f), m: title }), null, menu ? "" : eatHint(list[tIdx]));
  const btn = document.querySelector(`#foodList [data-food="${CSS.escape(id)}"] [data-food-plus]`);
  if (!btn) return;
  btn.innerHTML = svgI("check", 20, 2.8); btn.classList.add("fq-ok");
  if (animOK()) animPlay(btn, [{ transform: "scale(.7)" }, { transform: "scale(1.18)", offset: 0.55 }, { transform: "none" }], { duration: 320, easing: "ease-out" });
  if (typeof nativeHaptic === "function") nativeHaptic("set");
  setTimeout(() => { if (btn.isConnected) { btn.innerHTML = svgI("plus", 20, 2.4); btn.classList.remove("fq-ok"); } }, 1100);
}
