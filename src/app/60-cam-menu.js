// ============================================================================
// v98 — CAM ALT MENÜ (yalnız iPhone uygulaması, iOS 26+): menüyü Apple'ın camıyla iPhone çizer (UIGlassEffect, AykTabsPlugin.swift).
// HTML menü yerinde durur ama görünmez (html.glass-nav); cam açılamazsa eskisi gibi görünür. Eski iPhone ve web: değişmez.
// iOS'un çubuğu sayfanın HER ZAMAN üstündedir. Bu yüzden bir pencere, klavye, Profil, kurulum veya açılış ekranı menünün
// üstüne gelince çubuk gizlenir: menünün ortasındaki noktada en üstte menü mü var diye bakılır (navOnTop).
// Pencereler <body>'nin doğrudan çocuğudur; yalnız onların class / style değişikliği izlenir (içerik çizimleri izlenmez).
// ============================================================================
const NAV_IDS = { nutrition: "navBtnNutrition", gym: "navBtnGym", mobility: "navBtnMobility", progress: "navBtnProgress" };
let glassSig = "", glassDead = false, glassRaf = 0, glassWatch = null, glassIcons = null;
function glassPlugin() { const p = isNative() && !glassDead ? capPlugin("AykTabs") : null; return p && p.show ? p : null; }

// Sayfa yeniden yüklendiyse (iOS belleği boşalttı) önceki cam çubuk açılış ekranının üstünde kalmasın
if (glassPlugin()) { try { Promise.resolve(glassPlugin().hide()).catch(() => {}); } catch (e) { /* yoksay */ } }

function navOnTop() {
  const nav = document.querySelector(".bottom-nav"), cl = document.documentElement.classList;
  if (!nav || cl.contains("kb-open") || cl.contains("kb-soon")) return false;
  // v103: kayarak gelen tam ekran sayfa henüz menünün üstünde olmayabilir; kapanan pencere / sayfa inerken çubuk üstüne binmesin
  if (["profilePage", "araPage", "mobTimer", "fotoPage"].some(id => $(id) && !$(id).classList.contains("hidden")) || document.querySelector("body > .ayk-out")) return false;
  const r = nav.getBoundingClientRect(), el = document.elementFromPoint(innerWidth / 2, r.top + r.height / 2);
  return !el || nav.contains(el);
}
// Menünün kendi simgeleri (markup.html'deki SVG) → iOS'un renklendireceği PNG
function navIconPng(btn, on) {
  const svg = btn.querySelector("svg"), c = document.createElement("canvas"), g = c.getContext("2d"), px = 78;
  c.width = c.height = px; g.scale(px / 24, px / 24);
  g.lineWidth = on ? 2.3 : num(svg.getAttribute("stroke-width"), 2); g.lineCap = g.lineJoin = "round"; g.strokeStyle = "#000";
  svg.querySelectorAll("path, circle").forEach(e => {
    const p = new Path2D(e.tagName === "path" ? e.getAttribute("d") : undefined);
    if (e.tagName === "circle") p.arc(num(e.getAttribute("cx")), num(e.getAttribute("cy")), num(e.getAttribute("r")), 0, Math.PI * 2);
    g.stroke(p);
  });
  return c.toDataURL("image/png").split(",")[1];
}
function cssColorHex(name) {   // CSS değişkeni → "#rrggbb"
  const g = document.createElement("canvas").getContext("2d");
  g.fillStyle = getComputedStyle(document.body).getPropertyValue(name).trim();
  return g.fillStyle;
}
function glassData() {
  if (!glassIcons) glassIcons = TABS.map(k => { const b = $(NAV_IDS[k]); return { icon: navIconPng(b, false), iconOn: navIconPng(b, true) }; });
  return {
    items: TABS.map((k, i) => ({ key: k, title: t(TAB_TITLES[k]), ...glassIcons[i] })), selected: state.activeTab,
    tint: cssColorHex(state.activeTab === "nutrition" ? "--n-accent-text" : "--t-acc-text"), light: themeIsLight()
  };
}
function glassSoon() {
  if (!glassPlugin() || !window.aykBooted || glassRaf) return;
  glassRaf = requestAnimationFrame(() => { glassRaf = 0; glassSync(); });
}
function glassSync() {
  const P = glassPlugin();
  if (!P) return;
  try {
    const d = navOnTop() ? glassData() : null, sig = d ? JSON.stringify([d.items.map(x => x.title), d.selected, d.tint, d.light]) : "off";
    if (sig === glassSig) return;
    glassSig = sig;
    Promise.resolve(d ? P.show(d) : P.hide()).then(r => { if (d) glassSet(r && r.ok ? num(r.height) : 0); }).catch(glassFail);
  } catch (e) { glassFail(e); }
}
// Camın ekranın altından yüksekliği: sayaç, bildirim ve "Başla" çubuğu buna göre durur
function glassSet(h) {
  const el = document.documentElement;
  if (!(h >= 50 && h <= 200)) { glassFail(h ? "yukseklik " + h : ""); return; }
  el.style.setProperty("--bar-h", h + "px");
  el.classList.add("glass-nav");
}
function glassFail(e) {   // eski iPhone ya da hata: bugünkü menü
  if (glassDead) return;
  const P = glassPlugin();
  glassDead = true;
  document.documentElement.classList.remove("glass-nav");
  if (glassWatch) glassWatch.disconnect();
  if (e) diagLog("cam-menu", e);
  try { if (P) Promise.resolve(P.hide()).catch(() => {}); } catch (x) { /* yoksay */ }
}
function glassBoot() {
  const P = glassPlugin();
  if (!P) return;
  try { if (P.addListener) P.addListener("tab", r => { if (r && TABS.includes(r.key)) switchTab(r.key); }); } catch (e) { /* yoksay */ }
  const opt = { attributes: true, attributeFilter: ["class", "style"] }, watch = el => { if (el.nodeType === 1 && !el.matches(".bottom-nav, script, style")) glassWatch.observe(el, opt); };
  glassWatch = new MutationObserver(list => {
    list.forEach(m => m.addedNodes.forEach(watch));
    glassSync();   // hemen: pencere çizilmeden önce çubuk gizlenmeye başlasın
  });
  glassWatch.observe(document.documentElement, opt);
  glassWatch.observe(document.body, { ...opt, childList: true });
  [...document.body.children].forEach(watch);
  glassSync();
}
