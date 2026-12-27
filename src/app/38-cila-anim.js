// ============================================================================
// v80 — CİLA ANİMASYONLARI (v73–v79'da eklenen özellikler için)
// 27-animasyon.js ile aynı kurallar: animOK() false ise hiçbir şey oynamaz (son hâl anında); yalnız transform / opacity;
// Web Animations API (bitince öğede stil kalmaz). Her blok "v80 ANİM: <ad>" etiketli; çağrı yerleri typeof denetimli.
// ============================================================================

// ---- v103: TEK HAREKET SETİ (yeni animasyon bunlardan birini kullanır):
//   sekme / küçük geliş 180 ANIM_EASE · kart, iç ekran, bildirim gelişi 220 ANIM_EASE · küçük çıkış 160 OUT_EASE
//   alttan pencere 340 / 220 SHEET_EASE, ortadaki pencere 220 ANIM_EASE / 150 OUT_EASE · tam sayfa 320 / 240 SHEET_EASE
const OUT_EASE = "ease-out";

/* v103 ANİM: pencere ve sayfa kapanışı */
// Pencere kodda ANINDA kapanır (.hidden hemen eklenir; testler ve "açık mı" denetimleri değişmez). .ayk-out yalnız görüntüyü
// kısa süre daha ekranda tutar: inert (dokunulmaz, odak ve klavye bırakılır). Süre bitince ya da yeniden açılınca kalkar.
const animOuts = new Map();   // öğe → bitir()
function animOut(el, play, ms, after) {
  const fin = () => { if (animOuts.get(el) !== fin) return; animOuts.delete(el); el.classList.remove("ayk-out"); el.inert = false; anims.forEach(a => { try { a && a.cancel(); } catch (e) { /* yoksay */ } }); if (after) after(); };
  el.classList.add("ayk-out"); el.inert = true;
  const anims = play();
  animOuts.set(el, fin);
  setTimeout(fin, ms);
}
function animOutEnd(el) { const f = animOuts.get(el); if (f) f(); return !!f; }
function animOutAll(but) { let n = 0; [...animOuts.keys()].forEach(el => { if (el !== but) { animOutEnd(el); n++; } }); return n; }
// Karartma pencerenin ::before katmanıdır (markup.html); böylece pencereden bağımsız solar ve parmakla çekerken açılır (--scrim-o)
function animScrim(m, from, to, ms) { return animPlay(m, [{ opacity: from }, { opacity: to }], { duration: ms, easing: OUT_EASE, fill: to ? "none" : "forwards", pseudoElement: "::before" }); }
// Kapanan pencerenin üstüne yapılan ikinci hızlı dokunuş alttaki düğmeye geçmesin (aynı yer, 300 ms)
// Yerinde duran aç / kapa anahtarı korunmaz: hemen geri açmak isteyenin dokunuşu boşa düşmesin (sw = dokunulan anahtar)
const tapLast = { x: 0, y: 0, sw: null }, tapGuard = { x: 0, y: 0, sw: null, until: 0 };
function tapSwitch(el) { const l = el.closest && el.closest("label"), c = l && l.control; return c && c.getAttribute("role") === "switch" ? c : null; }
function tapGuardArm() { Object.assign(tapGuard, tapLast, { until: Date.now() + 300 }); }
window.addEventListener("click", e => {
  if (!e.isTrusted || window.AYK_NO_ANIM === true) return;
  const sw = tapSwitch(e.target);
  if (Date.now() < tapGuard.until && !(sw && sw === tapGuard.sw) && Math.hypot(e.clientX - tapGuard.x, e.clientY - tapGuard.y) < 24) { e.preventDefault(); e.stopImmediatePropagation(); return; }
  tapLast.x = e.clientX; tapLast.y = e.clientY; tapLast.sw = sw;
}, true);
// Alttan açılan pencere aşağı iner, ortadaki kart hafif küçülerek solar
function overlayShow(m) { if (sheetDrag.gone === m) { sheetDrag.gone = null; sheetReset(m.firstElementChild); } animOutEnd(m); m.classList.remove("hidden"); m.classList.add("flex"); }
function overlayHide(m) {
  const was = !m.classList.contains("hidden"), box = m.firstElementChild;
  animOutEnd(m);
  m.classList.add("hidden"); m.classList.remove("flex");
  if (was) tapGuardArm();
  if (!was || !box || !animOK() || sheetDrag.closing || document.visibilityState !== "visible") return;
  animOut(m, () => {
    if (!(box.classList.contains("sheet") && box.getBoundingClientRect().bottom >= innerHeight - 2))
      return [animPlay(m, [{ opacity: 1 }, { opacity: 0 }], { duration: 150, easing: OUT_EASE, fill: "forwards" }), animPlay(box, [{ transform: "none" }, { transform: "scale(.97)" }], { duration: 150, easing: OUT_EASE, fill: "forwards" })];
    return [animScrim(m, 1, 0, 220), animPlay(box, [{ transform: "none" }, { transform: "translateY(100%)" }], { duration: 220, easing: SHEET_EASE, fill: "forwards" })];
  }, box.classList.contains("sheet") ? 220 : 150);
}
// Tam ekran sayfalar opaktır, saydamlaşmaz (iki ekranın yazısı üst üste binerdi): Profil sağdan (geri oku olan sayfa),
// esneme seansı alttan gelir ve geldiği yöne gider. Arama yalnız kısa solar (klavye de kapanıyor).
function animPageIn(el, from) { animPlay(el, [{ transform: from }, { transform: "none" }], { duration: 320, easing: SHEET_EASE }); }
function pageHide(el, to, after) {
  const was = !el.classList.contains("hidden");
  animOutEnd(el);
  el.classList.add("hidden"); el.classList.remove("flex");
  if (was) tapGuardArm();
  if (!was || !animOK() || document.visibilityState !== "visible") { if (after) after(); return; }
  const ms = to ? 240 : 140;
  animOut(el, () => [animPlay(el, to ? [{ transform: "none" }, { transform: to }] : [{ opacity: 1 }, { opacity: 0 }], { duration: ms, easing: to ? SHEET_EASE : "linear", fill: "forwards" })], ms, after);
}
// İç ekranlar (Profil bölümü, rutin, hareket ayrıntısı, kurulum adımı): ileri sağdan, geri soldan gelir. dir 0 = oynamaz
function animPush(els, dir) {
  if (dir) [].concat(els).forEach(el => { if (el) animPlay(el, [{ opacity: 0.2, transform: `translateX(${dir * 24}px)` }, { opacity: 1, transform: "none" }], { duration: 220, easing: ANIM_EASE }); });
}

/* v103 ANİM: bildirim ve dinlenme çubuğu çıkışı */
function toastDrop(el) {   // her bildirim buradan kalkar; giderken dokunulmaz
  if (!el || el.dataset.out) return;
  el.dataset.out = "1"; el.removeAttribute("data-undo"); el.inert = true; el.style.pointerEvents = "none";
  const up = el.parentElement && el.parentElement.classList.contains("toast-top");
  if (animPlay(el, [{ opacity: 1, transform: "none" }, { opacity: 0, transform: `translateY(${up ? -8 : 8}px)` }], { duration: 160, easing: OUT_EASE, fill: "forwards" })) setTimeout(() => toastFlip(() => el.remove()), 160);
  else el.remove();
}
// Bildirimlerin yeri değişince (biri gitti, yenisi geldi, pencere açıldı) kalanlar yerine kayar; uzağa gidecekse yeni yerinde belirir
function toastFlip(fn) {
  const at = animOK() ? [...$("toastWrap").children].filter(c => !c.dataset.out).map(el => [el, el.getBoundingClientRect().top]) : [];
  fn();
  at.forEach(([el, y]) => {
    const d = el.isConnected ? y - el.getBoundingClientRect().top : 0;
    if (Math.abs(d) >= 1) animPlay(el, Math.abs(d) > 200 ? [{ opacity: 0 }, { opacity: 1 }] : [{ transform: `translateY(${d}px)` }, { transform: "none" }], { duration: Math.abs(d) > 200 ? 180 : 220, easing: ANIM_EASE });
  });
}
function toastIn(el) {
  const up = el.parentElement.classList.contains("toast-top");
  animPlay(el, [{ opacity: 0, transform: `translateY(${up ? -12 : 12}px)` }, { opacity: 1, transform: "none" }], { duration: 220, easing: ANIM_EASE });
}
function animPillIn() { animPlay(document.getElementById("restPillInner"), [{ opacity: 0, transform: "translateY(16px)" }, { opacity: 1, transform: "none" }], { duration: 220, easing: ANIM_EASE }); }
function animPillGhost() { const p = document.getElementById("restPill"); return animOK() && !p.classList.contains("hidden") ? p.cloneNode(true) : null; }
function animPillOut(g) {   // çubuk gizlendi: son hâlinin kopyası aşağı kayarak solar
  if (!g || !document.getElementById("restPill").classList.contains("hidden")) return;
  g.inert = true; g.setAttribute("aria-hidden", "true"); g.style.pointerEvents = "none";
  document.body.appendChild(g);
  animPlay(g, [{ opacity: 1, transform: "none" }, { opacity: 0, transform: "translateY(16px)" }], { duration: 160, easing: OUT_EASE, fill: "forwards" });
  setTimeout(() => g.remove(), 160);
}
function animAskIn() { animPlay(document.getElementById("restAsk"), [{ opacity: 0, transform: "translateY(8px)" }, { opacity: 1, transform: "none" }], { duration: 220, easing: ANIM_EASE }); }
// Zorluk seçilince etiketi set numarasının altında "pıt" ile belirir: cevabın nereye yazıldığı görülür
function animEffLabel(exIdx, sIdx) { animPlay(document.querySelector(`#gymRoot [data-set-row="${exIdx}-${sIdx}"] [data-eff]`), [{ opacity: 0, transform: "scale(.6)" }, { opacity: 1, transform: "scale(1.15)", offset: 0.6 }, { opacity: 1, transform: "none" }], { duration: 300, easing: "ease-out" }); }

/* v103 ANİM: alt sekme çizgisi */
// Alt sekme değişince altındaki çizgi eski yerinden yenisine kayar. Menü her çizimde yenilendiği için yer önceden ölçülür.
const NAV_ON = "#nutriNav .on, nav.gym-subnav [aria-current], #progNav .on";
function navOnEl() { return [...document.querySelectorAll(NAV_ON)].find(e => e.offsetParent); }
function animNavLine(render) {
  const a = animOK() ? navOnEl() : null, r0 = a && a.getBoundingClientRect(), nav0 = a && a.closest("nav"), sc = nav0 ? nav0.scrollLeft : 0, cls = nav0 && (nav0.id || nav0.className);
  render();
  const b = r0 && navOnEl(), nav = b && b.closest("nav");
  if (!b || (nav.id || nav.className) !== cls) return;
  if (sc && nav !== nav0) nav.scrollLeft = sc;
  const r1 = b.getBoundingClientRect();
  if (r1.left < 0 || r1.right > innerWidth) nav.scrollLeft += r1.left < 0 ? r1.left - 16 : r1.right - innerWidth + 16;
  const r = b.getBoundingClientRect(), dx = r0.left - r.left;
  if (Math.abs(dx) < 1 || !r.width) return;
  const line = document.createElement("i"), h = getComputedStyle(b);
  line.className = "ayk-line"; line.style.height = h.borderBottomWidth; line.style.background = h.borderBottomColor; line.style.bottom = "-" + h.borderBottomWidth;
  b.classList.add("ayk-lined"); b.appendChild(line);
  animPlay(line, [{ transform: `translateX(${dx}px) scaleX(${r0.width / r.width})` }, { transform: "none" }], { duration: 220, easing: ANIM_EASE });
  setTimeout(() => { line.remove(); b.classList.remove("ayk-lined"); }, 220);
}

/* v103 ANİM: bölümlü seçim düğmeleri */
// Seçili zemin eski düğmeden yenisine kayar (.t-seg / .n-seg / .m-seg / .yz-seg, hepsi). Yer dokunuştan önce ölçülür, ekran
// çizildikten sonra (aynı dokunuşun son dinleyicisi) yenisiyle karşılaştırılır; kap yeniden çizildiyse aynı sıradaki bulunur.
const SEG_SEL = ".t-seg, .n-seg, .m-seg, .yz-seg";
let segWas = null;
function segOn(c) { return [...c.children].find(b => b.classList.contains("on") || b.getAttribute("aria-pressed") === "true"); }
function segLike(c) { const k = c.className + "|" + (c.getAttribute("aria-label") || "") + "|" + c.children.length; return [...document.querySelectorAll(SEG_SEL)].filter(x => x.offsetParent && x.className + "|" + (x.getAttribute("aria-label") || "") + "|" + x.children.length === k); }
document.addEventListener("click", e => {
  segWas = null;
  const c = animOK() && e.target instanceof Element ? e.target.closest(SEG_SEL) : null, on = c && segOn(c);
  if (on) segWas = { c, i: segLike(c).indexOf(c), like: segLike(c).length, x: on.offsetLeft, w: on.offsetWidth, y: on.offsetTop };
}, true);
document.addEventListener("click", () => {
  const s = segWas; segWas = null;
  if (!s) return;
  let c = s.c;
  if (!c.isConnected) { const l = segLikeOf(s); c = l; }
  const on = c && c.offsetParent && segOn(c);
  if (!on || on.offsetTop !== s.y || Math.abs(on.offsetLeft - s.x) < 1) return;
  const cs = getComputedStyle(on), g = document.createElement("i");
  g.className = "ayk-segbg"; g.style.background = cs.backgroundColor; g.style.boxShadow = cs.boxShadow; g.style.borderRadius = cs.borderRadius;
  on.classList.add("ayk-seg"); on.appendChild(g);
  animPlay(g, [{ transform: `translateX(${s.x - on.offsetLeft}px) scaleX(${s.w / on.offsetWidth})` }, { transform: "none" }], { duration: 220, easing: ANIM_EASE });
  setTimeout(() => { g.remove(); on.classList.remove("ayk-seg"); }, 220);
});
function segLikeOf(s) { const l = segLike(s.c); return l.length === s.like ? l[s.i] : null; }

/* v103 ANİM: çubuk */
// Genişlik hemen doğru yazılır, eski orandan yenisine transform ile kayar. key değişirse (başka gün, başka görünüm) oynamaz.
const animBars = {};
function animBar(id, key, pct) {
  const p = animBars[id], el = document.getElementById(id);
  animBars[id] = { key, pct };
  if (!el || !p || p.key !== key || p.pct === pct || !(pct > 0)) return;
  el.style.transformOrigin = "0 50%";
  animPlay(el, [{ transform: `scaleX(${p.pct / pct})` }, { transform: "none" }], { duration: 220, easing: ANIM_EASE });
}

/* v103 ANİM: silinen satırın yeri kapanır */
function animGapClose(path, sel, H) {
  const up = el => animPlay(el, [{ transform: `translateY(${H}px)` }, { transform: "none" }], { duration: 220, easing: ANIM_EASE });
  let el = animFromPath(path), n = 0;
  const root = document.getElementById(path.root), list = (el && el.parentElement) || animFromPath({ root: path.root, p: path.p.slice(0, -1) });
  for (; el && n < 10; n++, el = el.nextElementSibling) if (el.matches(sel)) up(el);
  const card = list && list.closest("[data-today-meal], [data-meal-card]");   // alttaki öğün kartları da birlikte kayar
  if (card && root) for (el = card.nextElementSibling, n = 0; el && n < 6; n++, el = el.nextElementSibling) up(el);
}

/* v80 ANİM: yıldız */
// Favori yıldızına dokununca yeniden çizilen yıldız kısa bir "pıt" ile büyüyüp oturur.
function animStarPop(key) {
  if (!animOK() || !key) return;
  requestAnimationFrame(() => {
    document.querySelectorAll(`[data-fav-key="${CSS && CSS.escape ? CSS.escape(key) : key}"]`).forEach(el => {
      animPlay(el, [{ transform: "scale(.6)" }, { transform: "scale(1.25)", offset: 0.55 }, { transform: "none" }], { duration: 320, easing: "ease-out" });
    });
  });
}

/* v80 ANİM: vurgu */
// Değiştirilen / eklenen / süpersete bağlanan hareket ve yeni eklenen set satırı: kısa "belirme" (ölçek + saydamlık),
// gözün değişen yeri bulması için. sel: CSS seçicileri (bulunamayan atlanır).
function animFlash(sels) {
  if (!animOK()) return;
  requestAnimationFrame(() => {
    (Array.isArray(sels) ? sels : [sels]).forEach(sel => {
      const el = typeof sel === "string" ? document.querySelector(sel) : sel;
      if (el) animPlay(el, [{ opacity: 0.35, transform: "scale(.96)" }, { opacity: 1, transform: "scale(1.015)", offset: 0.6 }, { opacity: 1, transform: "none" }], { duration: 360, easing: ANIM_EASE });
    });
  });
}
// Antrenman sürerken kart, değilse Programım satırı
function animFlashEx(idxs) {
  const list = (Array.isArray(idxs) ? idxs : [idxs]).map(i => state.gymView === "today" && state.gymActive ? `#exCard_${i}` : `[data-ex-row="${i}"]`);
  animFlash(list);
}
// Yeni eklenen set satırı (son set)
function animNewSet(exIdx) {
  if (!animOK()) return;
  const ex = activeDay().exercises[exIdx];
  if (!ex) return;
  requestAnimationFrame(() => {
    const btn = document.querySelector(`#gymRoot button[onclick="toggleSetDone(${exIdx}, ${ex.sets.length - 1})"]`);
    const row = btn && btn.closest(".rounded-2xl");
    if (row) animPlay(row, [{ opacity: 0, transform: "translateY(-6px)" }, { opacity: 1, transform: "none" }], { duration: 220, easing: "ease-out" });
  });
}

/* v80 ANİM: liste geçişi */
// Kütüphanede bölüm / ekipman değişince ve seçicide çip değişince liste yumuşakça belirir (aramada oynamaz).
function animListIn(id) {
  if (!animOK()) return;
  const el = document.getElementById(id);
  if (el) animPlay(el, [{ opacity: 0, transform: "translateY(6px)" }, { opacity: 1, transform: "none" }], { duration: 170, easing: "ease-out" });
}

/* v80 ANİM: takvim ay geçişi */
// Önceki / sonraki aya geçerken ızgara geldiği yönden kayarak belirir.
function animCalSlide(dir) {
  if (!animOK()) return;
  const el = document.querySelector("#calBody .cal-grid");
  if (el) animPlay(el, [{ opacity: 0, transform: `translateX(${dir > 0 ? 18 : -18}px)` }, { opacity: 1, transform: "none" }], { duration: 220, easing: ANIM_EASE });
}

/* v80 ANİM: özet */
// Özet açılınca ve dönem değişince kutular sırayla belirir; tam sayılar 0'dan sayarak gelir.
function animRecapIn() {
  if (!animOK()) return;
  const tiles = [...document.querySelectorAll("#recapBody .grid > div")];
  tiles.forEach((el, i) => animPlay(el, [{ opacity: 0, transform: "translateY(8px)" }, { opacity: 1, transform: "none" }], { duration: 240, delay: i * 40, easing: "ease-out", fill: "backwards" }));
  document.querySelectorAll("#recapBody section").forEach((el, i) => animPlay(el, [{ opacity: 0 }, { opacity: 1 }], { duration: 260, delay: 200 + i * 60, easing: "ease-out", fill: "backwards" }));
  tiles.forEach(tile => {
    const el = tile.querySelector(".t-display");
    if (!el || !/^\d+$/.test(el.textContent.trim())) return;   // yalnız tam sayılar (ondalıklı ve binlik ayraçlı metin olduğu gibi)
    const to = +el.textContent.trim();
    if (to < 2) return;
    const t0 = performance.now(), dur = 520;
    const step = now => {
      if (!el.isConnected) return;
      const p = Math.max(0, Math.min(1, (now - t0) / dur)), v = Math.round(to * (1 - Math.pow(1 - p, 3)));
      el.textContent = String(v);
      if (p < 1) requestAnimationFrame(step); else el.textContent = String(to);
    };
    el.textContent = "0";
    requestAnimationFrame(step);
  });
}

/* v80 ANİM: hareket kartı geçişi */
// Antrenmanda sıradaki harekete (hareket bitince / süperset sırası) kaydırılınca kart kaydırma bitince hafifçe öne çıkar
// ve kenarında kısa bir turkuaz parıltı (ayk-glow) oynar.
function animNextCard(idx) {
  if (!animOK()) return;
  setTimeout(() => {
    const el = document.getElementById("exCard_" + idx);
    if (!el) return;
    animPlay(el, [{ transform: "scale(.985)" }, { transform: "scale(1.008)", offset: 0.55 }, { transform: "none" }], { duration: 360, easing: ANIM_EASE });
    el.classList.remove("ayk-glow"); void el.offsetWidth; el.classList.add("ayk-glow");
    setTimeout(() => el.classList.remove("ayk-glow"), 620);
  }, 380);
}
// v103: hareket bitince önce tik / rekor görülür, sonra sıradakine kaydırılır. Bu arada ekrana dokunulursa kaydırma iptal.
function gymGoNext(e, pr) {
  gymGoStop();
  const day = activeDay(), go = () => { if (state.activeTab !== "gym" || !state.gymActive || activeDay() !== day || mobT || profileIsOpen() || toastOverlayOpen()) return; scrollToExercise(e); animNextCard(e); };
  if (!animOK()) { go(); return; }
  gymGoNext.tm = setTimeout(go, pr ? 600 : 220);
}
function gymGoStop() { clearTimeout(gymGoNext.tm); }
["pointerdown", "touchmove", "wheel"].forEach(ev => document.addEventListener(ev, gymGoStop, { passive: true }));

/* v80 ANİM: kas haritası */
// Antrenman → Hareketler KAS YÜKÜ haritası (görünüme girince / aralık değişince) ve aylık özet haritası: çalışan kaslar
// set çoktan aza sırayla boştaki griden kendi rengine geçer (bitiş özetindeki v68 animasyonu animFinishMap ile aynı).
let animBodyMapArm = false;
function animBodyMapArmNext() { animBodyMapArm = true; }

/* v80 ANİM: makro çubukları */
// Protein / karb / yağ çubuğu eski oranından yenisine kayar; YENEN değer hedefe o an ulaştıysa bir kez parlar. İlk çizimde
// oynamaz. v103: "Menü / Yenen" ya da gün tipi değişince değer artmış sayılmaz (hiçbir şey yenmeden parlıyordu).
const animMacroPrev = {};
function animMacroBar(prefix, val, target) {
  const src = dayKey() + "|" + state.dayType + "|" + (state.settings.macroView === "plan" ? "plan" : "eaten"), p = animMacroPrev[prefix];
  animMacroPrev[prefix] = { val, src };
  animBar(prefix + "Bar", dayKey(), target > 0 ? Math.min(100, Math.round(val / target * 100)) : 0);
  if (!p || p.src !== src || !src.endsWith("eaten") || !(target > 0 && p.val < target && val >= target)) return;
  animPlay(document.getElementById(prefix + "Bar"), [{ opacity: 1 }, { opacity: 0.45, offset: 0.3 }, { opacity: 1, offset: 0.6 }, { opacity: 0.6, offset: 0.8 }, { opacity: 1 }], { duration: 900, delay: 120, easing: "ease-out" });
}

/* v80 ANİM: seri */
// Mobilite ana ekranındaki "gün üst üste" ve "gün bu hafta" sayısı ARTINCA (ör. bugün seans bitti) sayı önceki değerden
// sayarak gelir ve "pıt" yapar. Son görülen değer bu cihazda hatırlanır (yalnız görsel kolaylık; kayıt değil).
const ANIM_SERI_KEY = "ayk_anim_seri";
function animSeriGrow() {
  let seen = {};
  try { seen = JSON.parse(localStorage.getItem(ANIM_SERI_KEY) || "{}") || {}; } catch (e) { seen = {}; }
  const now = {};
  document.querySelectorAll("[data-seri]").forEach(el => {
    const k = el.getAttribute("data-seri"), v = +el.textContent.trim();
    if (!Number.isFinite(v)) return;
    now[k] = v;
    const from = seen[k];
    if (from == null || v <= from || !animOK()) return;
    let t0 = 0;
    const dur = 520;
    const step = ts => {
      if (!el.isConnected) return;
      if (!t0) t0 = ts;
      const p = Math.min(1, (ts - t0) / dur);
      el.textContent = String(Math.round(from + (v - from) * (1 - Math.pow(1 - p, 3))));
      if (p < 1) requestAnimationFrame(step); else el.textContent = String(v);
    };
    el.textContent = String(from);
    requestAnimationFrame(step);
    animPlay(el, [{ transform: "scale(.7)" }, { transform: "scale(1.25)", offset: 0.6 }, { transform: "none" }], { duration: 480, delay: 380, easing: "ease-out" });
  });
  if (Object.keys(now).length) { try { localStorage.setItem(ANIM_SERI_KEY, JSON.stringify(Object.assign(seen, now))); } catch (e) { /* özel pencere */ } }
}

/* v80 ANİM: boş ekran */
// "Menün henüz boş", "Bu günde henüz hareket yok" gibi boş kartlar EKRANA YENİ GELDİĞİNDE bir kez yukarı kayarak belirir,
// ana düğmesi iki kez hafifçe "buraya dokun" der. Her çizimde değil: önceki çizimde de görünen kart oynamaz.
let animEmptyPrev = new Set();
function animEmptyIn() {
  const els = [...document.querySelectorAll("[data-empty-menu], [data-empty-day]")].filter(el => el.offsetParent !== null);
  const keys = new Set(els.map(el => (el.hasAttribute("data-empty-menu") ? "menu" : "day") + ":" + state.activeTab));
  const fresh = els.filter(el => !animEmptyPrev.has((el.hasAttribute("data-empty-menu") ? "menu" : "day") + ":" + state.activeTab));
  animEmptyPrev = keys;
  if (!animOK()) return;
  fresh.forEach(el => {
    animPlay(el, [{ opacity: 0, transform: "translateY(10px)" }, { opacity: 1, transform: "none" }], { duration: 320, easing: ANIM_EASE, fill: "backwards" });
    const btn = el.querySelector("button");
    if (btn) animPlay(btn, [{ transform: "none" }, { transform: "scale(1.05)", offset: 0.25 }, { transform: "none", offset: 0.5 }, { transform: "scale(1.05)", offset: 0.75 }, { transform: "none" }], { duration: 1100, delay: 450, easing: "ease-in-out" });
  });
}
