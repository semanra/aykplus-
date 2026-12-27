// ============================================================================
// v96 — EKRAN KLAVYESİ. iPhone'da klavye açılınca sayfanın yerleşim yüksekliği DEĞİŞMEZ, yalnız görünen alan (visualViewport)
// küçülür ve sayfa yukarı itilir: alt sekmeler klavyenin üstüne biner, başlık saatin altına kaçar, alttan açılan pencerelerin
// düğmeleri klavyenin arkasında kalır. Bu dosya görünen alanı ölçer ve <html>'e yazar:
//   kb-soon  yazı kutusuna dokunuldu (klavye geliyor): alt sekmeler gizlenir (klavyeyle birlikte yukarı fırlamaz)
//   kb-open  klavye gerçekten açık: --kb-top (görünen alanın üstü), --kb-bot (altta kapanan yükseklik), --kb-h (görünen yükseklik)
// Stiller src/markup.html "v96 KLAVYE" bölümünde. Kapanınca her şey HER ZAMAN sıfırlanır (iOS 26'da offsetTop 0'a dönmeyebiliyor).
// Fiziksel klavyede (iPad) görünen alan küçülmediği için hiçbir şey değişmez. Ek paket yok, web ve uygulamada aynı.
// ============================================================================
const KB_MIN = 120;   // bundan az küçülme klavye sayılmaz (Safari adres çubuğu ~50–90 px)
const kb = { open: false, soon: false, hard: false, el: null, base: 0, offT: 0, chkT: 0, raf: 0 };
const KB_VV = window.visualViewport || null;
const KB_TOUCH = !!(window.matchMedia && window.matchMedia("(pointer: coarse)").matches);

function kbEditable(el) {
  if (!(el instanceof Element) || el.disabled || el.readOnly) return false;
  if (el.tagName === "TEXTAREA") return true;
  return el.tagName === "INPUT" && !/^(checkbox|radio|range|file|button|submit|color|date|time)$/.test(el.type);
}
function kbLayoutH() { return document.documentElement.clientHeight || window.innerHeight; }
function kbClass(c, on) { document.documentElement.classList.toggle(c, on); }

function kbMeasure() {
  kb.raf = 0;
  if (!KB_VV || !kb.el) return;
  const vh = KB_VV.height * (KB_VV.scale || 1);   // yakınlaştırma klavye sanılmasın
  const full = Math.max(kb.base, kbLayoutH());
  if (full - vh < KB_MIN) { if (kb.open) kbReset(true); return; }
  const top = Math.max(0, Math.round(KB_VV.offsetTop)), h = Math.round(KB_VV.height);
  const st = document.documentElement.style;
  st.setProperty("--kb-top", top + "px");
  st.setProperty("--kb-h", h + "px");
  st.setProperty("--kb-bot", Math.max(0, Math.round(kbLayoutH() - top - h)) + "px");
  if (!kb.open) {
    kb.open = true; kb.hard = false;
    kbClass("kb-open", true);
    clearTimeout(kb.chkT);
    kb.chkT = setTimeout(kbReveal, 60);
  }
}
function kbQueue() { if (!kb.raf) kb.raf = requestAnimationFrame(kbMeasure); }
function kbReset(keepEl) {
  kb.open = false; kb.soon = false;
  if (!keepEl) kb.el = null;
  clearTimeout(kb.chkT);
  kbClass("kb-open", false); kbClass("kb-soon", false);
  ["--kb-top", "--kb-h", "--kb-bot"].forEach(k => document.documentElement.style.removeProperty(k));
}
// Yazılan kutu klavyenin (ya da dinlenme sayacının) arkasında kaldıysa görünür yere getir
function kbReveal() {
  const el = kb.el;
  if (!kb.open || !el || !el.isConnected) return;
  const r = el.getBoundingClientRect(), top = KB_VV.offsetTop, bot = top + KB_VV.height;
  const pill = $("restPill") && !$("restPill").classList.contains("hidden") && !$("restPill").classList.contains("ask-only") && el.closest("#gymRoot") ? 84 : 0;
  let lo = top + 64, hi = bot - 16 - pill;
  let box = el.parentElement;
  while (box && box !== document.body) {   // pencere / Profil içindeyse kendi kaydırılan kutusu
    const o = getComputedStyle(box).overflowY;
    if ((o === "auto" || o === "scroll") && box.scrollHeight > box.clientHeight + 4) break;
    box = box.parentElement;
  }
  if (box && box !== document.body) {   // pencerenin sabit başlığı ve Kaydet çubuğu da kapatmasın
    const b = box.getBoundingClientRect();
    lo = Math.max(top + 12, b.top + 12); hi = Math.min(hi, b.bottom - 12);
  }
  // data-kb-with: kutuyla birlikte görünmesi istenen düğme (ikisi birden sığıyorsa)
  const wEl = el.dataset.kbWith && $(el.dataset.kbWith), wBot = wEl ? wEl.getBoundingClientRect().bottom : 0;
  const rBot = wBot > r.bottom && wBot - r.top <= hi - lo ? wBot : r.bottom;
  let d = 0;
  if (rBot > hi) d = rBot - hi; else if (r.top < lo) d = r.top - lo;
  if (Math.abs(d) < 4) return;
  const beh = animOK() ? "smooth" : "auto";
  if (box && box !== document.body) box.scrollBy({ top: d, behavior: beh });
  else if (!el.closest(".fixed, #onboard")) window.scrollBy({ top: d, behavior: beh });
}

if (KB_VV) {
  document.addEventListener("focusin", e => {
    if (!kbEditable(e.target)) return;
    clearTimeout(kb.offT);
    if (!kb.open) kb.base = Math.max(kbLayoutH(), KB_VV.height * (KB_VV.scale || 1));
    kb.el = e.target;
    if (kb.open) { clearTimeout(kb.chkT); kb.chkT = setTimeout(kbReveal, 60); return; }
    if (KB_TOUCH && !kb.hard) {
      kb.soon = true; kbClass("kb-soon", true);
      clearTimeout(kb.chkT);
      kb.chkT = setTimeout(() => { if (!kb.open) { kb.hard = true; kb.soon = false; kbClass("kb-soon", false); } }, 900);   // klavye çıkmadı: fiziksel klavye
    }
    kbQueue();
  });
  document.addEventListener("focusout", () => {
    clearTimeout(kb.offT);
    kb.offT = setTimeout(() => { if (!kbEditable(document.activeElement)) kbReset(false); }, 90);   // kutudan kutuya geçişte yanıp sönmesin
  });
  KB_VV.addEventListener("resize", kbQueue);
  KB_VV.addEventListener("scroll", kbQueue);
  window.addEventListener("orientationchange", () => { if (kb.el) kb.base = 0; });
}

// "Bitti / Ara" tuşu klavyeyi kapatır (kendi Enter davranışı olan kutular hariç)
document.addEventListener("keydown", e => {
  const el = e.target;
  if (e.key !== "Enter" || e.defaultPrevented || e.isComposing || !(el instanceof HTMLInputElement) || !kbEditable(el)) return;
  if (el.hasAttribute("onkeydown") || el.closest("#onboard")) return;
  el.blur();
});
// Arama sonuçlarını kaydırmaya başlayınca klavye kapanır (iPhone'un kendi listeleri gibi)
let kbDragY = null;
document.addEventListener("touchstart", e => {
  const a = document.activeElement;
  kbDragY = a && a.matches && a.matches("[data-kb-search]") && e.touches.length === 1 && !a.contains(e.target) ? e.touches[0].clientY : null;
}, { passive: true });
document.addEventListener("touchmove", e => {
  if (kbDragY == null || Math.abs(e.touches[0].clientY - kbDragY) < 14) return;
  kbDragY = null;
  document.activeElement.blur();
}, { passive: true });
