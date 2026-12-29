// AYK+ 1.3 mağaza filmi: gerçek uygulama (iframe, 390×740) + üstte tek renk bant. adim(n, s): n = kare, s = kare içi an (0–0,5).
// Uygulamanın saati kare başında bir kez ilerler (sayılar hep net); CSS geçişleri ve bant kare içinde de ilerler (gerçek hareket bulanıklığı).
const T = "#1FD1C1", G = "#22C55E", V = "#A364FF", INK = "#090A0B", W = 886, H = 1920, B = 240, FPS = 30, BPM = window.BPM, L = window.DIL, tt = (a, b) => L === "tr" ? a : b;
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k, out = k => k >= 1 ? 1 : 1 - 2 ** (-10 * k), out3 = k => 1 - (1 - k) ** 3, in3 = k => k ** 3, io = k => k < .5 ? 4 * k ** 3 : 1 - (-2 * k + 2) ** 3 / 2, ioS = k => .5 - .5 * Math.cos(Math.PI * k);
const P = (b, s, d, e = io) => e(cl((b - s) / d));
const film = document.getElementById("film"), fr = document.getElementById("app"), A = () => fr.contentWindow, q = s => typeof s === "function" ? s(A()) : A().document.querySelector(s);
function el(par, css = "", html = "", cls = "") { const e = document.createElement("div"); e.className = cls; e.style.cssText = "position:absolute;left:0;top:0;" + css; e.innerHTML = html; par.appendChild(e); return e; }
const yaziEn = (s, px) => { const o = el(film, `font-size:${px}px;white-space:nowrap;visibility:hidden`, s, "h"), w = o.offsetWidth; o.remove(); return w; };

// ---- Başlık: kelime kelime. "buyuk" yerleşim (kapakta, satır satır) ↔ "bant" yerleşimi (tek satır, 100 px)
const BP = 100, BY = 72;
function baslik(par, satirlar, renk = INK) {   // satirlar: [["Vaktin"], ["mi", "az?"]]
  const top = satirlar.flat(), bos = yaziEn("a a", BP) - 2 * yaziEn("a", BP), gen = top.map(k => yaziEn(k, BP)); let px = BP; const t0 = gen.reduce((a, b) => a + b, 0) + bos * (top.length - 1); if (t0 > 806) px = BP * 806 / t0;
  let x = 40; const kx = gen.map(g => { const r = x; x += (g + bos) * px / BP; return r; });
  const en = Math.max(...satirlar.map(s => s.reduce((a, k) => a + yaziEn(k, BP), 0) + bos * (s.length - 1))), bp = Math.min(290, BP * 800 / en), ys = 960 - satirlar.length * bp * .93 / 2; let no = 0; const buy = [];
  satirlar.forEach((s, i) => { let bx = 40; s.forEach(k => { buy.push([bx, ys + i * bp * .93, i]); bx += (gen[no] + bos) * bp / BP; no++; }); });
  const g = el(par), kel = top.map((k, i) => { const m = el(g, "overflow:hidden;transform-origin:0 0"), ic = el(m, `position:relative;font-size:${bp}px;line-height:1.24;padding:0 .06em 0 0;white-space:nowrap;color:${renk}`, k, "h"); return { m, ic, i, h: bp * 1.24 }; });
  const pay = bp * .155;   // maske payı (ç, ğ kuyruğu kesilmesin)
  // buyukten: 1 = kapak yerleşimi, 0 = bant yerleşimi · gir 0–1 maskeden yükselir · cik 0–1 yukarı çıkar
  return { ciz(buyuk, gir, cik) { kel.forEach(({ m, ic, i, h }) => { const n = kel.length, k = 1 - io(cl((1 - buyuk) * (1 + .035 * (n - 1)) - i * .035)), s = lerp(px / bp, 1, k), xx = lerp(kx[i], buy[i][0], k), yy = lerp(BY - pay * px / bp, buy[i][1] - pay, k); m.style.transform = `translate(${xx}px,${yy}px) scale(${s})`; const gg = out(cl(gir * (1 + .14 * (n - 1)) - i * .14)), cc = in3(cik); ic.style.transform = `translateY(${((1 - gg) - cc) * h * 1.02}px)`; m.style.visibility = gir <= 0 || cik >= 1 ? "hidden" : "visible"; }); } };
}

// ---- Bant
const kat = el(film, `width:${W}px;height:${H}px;z-index:2;overflow:hidden;pointer-events:none`);
const cizim = []; const ciz = f => cizim.push(f);
const alan = (renk, z) => el(kat, `width:${W}px;height:${H}px;background:${renk};z-index:${z};transform-origin:0 0;overflow:hidden`);
// Açılış: üç renk sırayla
const ac = [T, G, V].map((r, i) => alan(r, 1 + i)), acK = [tt("Kaldır.", "Lift."), tt("Ye.", "Eat."), tt("Esne.", "Stretch.")], acX = tt([0, 330, 540], [0, 250, 480]), acP = [40, 36, 36], acB = [-9, .95, 2.2];
const acH = ac.map((a, i) => { const m = el(a, `left:${acP[i]}px;top:${BY - 20}px;overflow:hidden;height:150px;width:420px`); return el(m, `font-size:${BP}px;color:${INK};top:4px;line-height:1.24;white-space:nowrap`, acK[i], "h"); });
ciz(b => ac.forEach((a, i) => { const v = b < 6.4; a.style.display = v ? "" : "none"; if (!v) return; const g = i ? P(b, acB[i], .7, out) : 1; a.style.width = W + "px"; a.style.height = B + "px"; a.style.transform = `translateX(${lerp(W + 4, acX[i], g)}px)`; acH[i].style.transform = `translateY(${(1 - (i ? P(b, acB[i] + .15, .8, out) : 1)) * 150}px)`; }));
// Kepenk: iner (.62), dolu durur, kalkar (.95). Başlık dolu alanda büyük doğar, bant toplanırken kelime kelime yerine oturur
function kepenk(b0, renk, satir, bitis, z, tut = 1.5, bitirme = "cik") {
  const a = alan(renk, z), h = baslik(a, satir);
  ciz(b => { const v = b >= b0 && b < bitis + .7; a.style.display = v ? "" : "none"; if (!v) return; const in_ = P(b, b0, .62, k => 1 - (1 - k) ** 2.6), kal = P(b, b0 + tut, .95, io); a.style.height = lerp(lerp(b0 < 6 ? 0 : B, H, in_), B, kal) + "px"; h.ciz(1 - cl((b - b0 - tut + .1) / 1.0), cl((b - b0 - .24) / .7), bitirme === "cik" ? cl((b - bitis + .08) / .34) : 0); });
}
// Bantta satır değişimi (renk de değişebilir: alt kenardan yükselir)
function satir(b0, renk, soz, bitis, z, cizgi) {
  const a = alan(renk, z), h = baslik(a, [soz.split(" ")]);
  ciz(b => { const v = b >= b0 && b < bitis + .7; a.style.display = v ? "" : "none"; if (!v) return; a.style.height = B + "px"; a.style.clipPath = `inset(${(1 - P(b, b0, .5, out3)) * 100}% 0 0 0)`; h.ciz(0, cl((b - b0 - .04) / .62), cl((b - bitis + .08) / .34)); if (cizgi) cizgi(b, a); });
}
// ---- Dokunuş
const nokta = el(film, "width:92px;height:92px;margin:-46px 0 0 -46px;border-radius:50%;background:rgba(255,255,255,.2);border:5px solid #fff;box-sizing:border-box;z-index:3;box-shadow:0 2px 14px rgba(0,0,0,.35)"); const dok = [];
const K = 886 / 390, kon = e => { const r = e.getBoundingClientRect(); return [(r.left + r.width / 2) * K, B + (r.top + r.height / 2) * K]; };
ciz(b => { const d = dok.find(d => b > d.b - .55 && b < d.b + .22); nokta.style.display = d ? "" : "none"; if (!d) return; if (!d.p || b < d.b - .02) { const e = q(d.s); if (e) d.p = kon(e); } if (!d.p) { nokta.style.display = "none"; return; } const g = P(b, d.b - .5, .4, out3), c = P(b, d.b + .06, .15, out3), bas = P(b, d.b - .12, .12) * (1 - P(b, d.b + .02, .15)); nokta.style.transform = `translate(${d.p[0]}px,${d.p[1]}px) scale(${lerp(1.5, 1, g) - .16 * bas + .3 * c})`; nokta.style.opacity = g * (1 - c); });
// ---- Olaylar: [vuruş, iş]. Dokunuş = nokta + 2 kare sonra gerçek düğmeye tıklama
const DON = [];   // uygulama saatinin durduğu aralıklar (kapak örterken): sayılar kapak kalkınca başlar
const olay = []; const isle = (b, f) => olay.push({ b, f }); const VK = BPM / 60 / FPS;
// Basma tepkisi: uygulamanın kendi ":active" kuralları .film-bas sınıfına kopyalanır (betikle tıklama :active'i tetiklemez)
function basKurali() { const d = A().document; if (d.getElementById("filmBas")) return; const y = []; for (const ss of d.styleSheets) { let r; try { r = ss.cssRules; } catch (e) { continue; } for (const k of r) if (k.selectorText && k.selectorText.includes(":active")) y.push(k.cssText.replaceAll(":active", ".film-bas")); } const st = d.createElement("style"); st.id = "filmBas"; st.textContent = y.join("\n"); d.head.appendChild(st); }
const bas = (b, s, son) => { dok.push({ b, s }); isle(b - 2 * VK, () => { basKurali(); const e = q(s); if (e) e.classList.add("film-bas"); }); isle(b + 2 * VK, async () => { const e = q(s); if (!e) throw new Error("düğme yok: " + s); e.classList.remove("film-bas"); e.click(); if (son) await son(A()); }); };
const metin = (s, m) => a => [...a.document.querySelectorAll(s)].find(e => e.textContent.includes(m) && e.offsetParent);
const sek = i => `#tabBar button:nth-of-type(${i})`;
// Kaydırma: kare içinde de ilerler
const kay = []; const kaydir = (b, sure, kap, dy) => kay.push({ b, sure, kap, dy });
ciz(Object.assign(b => kay.forEach(k => { if (b < k.b || k.bit) return; const e = k.kap ? q(k.kap) : A(); if (k.y0 === undefined) k.y0 = k.kap ? e.scrollTop : A().scrollY; const hedef = typeof k.dy === "function" ? (k.h ??= k.dy(A(), k.y0)) : k.y0 + k.dy, y = lerp(k.y0, hedef, P(b, k.b, k.sure, ioS)); k.kap ? e.scrollTop = y : A().scrollTo(0, y); if (b > k.b + k.sure) k.bit = 1; }), { uyg: 1 }));

// ================= ZAMAN ÇİZGİSİ (49 vuruş) =================
const S = window.SAHNE = {};   // durum hazırlıkları: akis-durum.js
const setDugme = r => a => a.document.querySelector(`[data-set-row="${r}"] button[onclick*="toggleSetDone"]`);
// 1 · Kaldır. Ye. Esne.
bas(.45, setDugme("1-0")); bas(1.25, a => S.sekme(a, "nutrition"), a => S.dinlenmeKalk(a)); bas(2.55, a => S.sekme(a, "mobility"));
// 2 · Vaktin mi az? → 30 dakikaya sığdır.
kepenk(4.3, T, tt([["Vaktin"], ["mi", "az?"]], [["Short"], ["on", "time?"]]), 8.35, 5, 1.5); isle(5.15, () => { S.gun(); q('#restPill').style.visibility = ''; });
bas(7.3, "[data-trim-open]"); bas(8.35, '[data-trim-min="30"]'); satir(8.4, T, tt("30 dakikaya sığdır.", "Make it 30 minutes."), 12.85, 6); bas(10.45, "[data-trim-go]");
bas(11.65, a => a.document.querySelector('#gymRoot button[onclick="startWorkout()"]'), a => S.antrenmanda(a));
// 3 · Yeni rekor. Dinlen.
bas(12.8, setDugme("0-0")); satir(12.9, T, tt("Yeni rekor. Dinlen.", "New record. Now rest."), 16.1, 7);
// 4 · Hangi kaslar çalıştı?
kepenk(15.5, T, tt([["Hangi"], ["kaslar"], ["çalıştı?"]], [["Muscles"], ["you"], ["worked."]]), 20.85, 8, 1.45); isle(16.25, () => S.bitir()); isle(16.8, () => S.kasOynat()); DON.push([16.9, 17.35]);
kaydir(19.6, .85, "#finishModal .sheet", (a, y) => S.finKay(a, y)); bas(20.75, "#finStretch");
// 5 · Şimdi onları esnet.
satir(20.8, V, tt("Şimdi onları esnet.", "Now stretch them."), 26.1, 9); bas(22.7, "#mobSuggestStart", a => S.hazirKisa(a));
// 6 · Esnekliğini ölç.
isle(26.15, () => S.esnedi()); satir(26.1, V, tt("Esnekliğini ölç.", "Track your flexibility."), 29.45, 10); kaydir(26.5, .95, null, a => S.esnekKay(a));
bas(29.4, a => S.sekme(a, "nutrition"));
// 7 · Yaz, eklensin.
satir(29.45, G, tt("Yaz, eklensin.", "Type it. Logged."), 35.75, 11); bas(30.4, a => S.neYedin(a));
S.cumle = tt("2 yumurta, 1 dilim ekmek, 1 muz", "2 eggs, 1 slice bread, 1 banana"); [...S.cumle].forEach((c, i, h) => isle(31.0 + 1.6 * i / (h.length - 1), () => S.yaz(i + 1)));
isle(33.4, () => S.onceki()); bas(33.85, "#yzGo"); bas(35.55, "#yzGo", a => S.eklendi(a));
// 8 · Günün güncellendi.
satir(35.75, G, tt("Günün güncellendi.", "Your day, updated."), 38.95, 12); isle(36.6, () => S.halkaOynat());
bas(38.85, a => S.sekme(a, "progress"), () => S.duaKalk());
// 9 · Haftan tek ekranda.
satir(38.9, "#fff", tt("Haftan tek ekranda.", "Your whole week."), 44.15, 13, (b, a) => { a.cz ??= [T, G, V].map((r, i) => el(a, `width:${W}px;height:12px;top:${204 + i * 12}px;background:${r};transform-origin:0 0`)); a.cz.forEach((c, i) => { c.style.transform = `scaleX(${P(b, 39.15 + i * .1, .7, out3)})`; }); });
kaydir(40.75, 1.0, null, a => S.hafta(a));
// 10 · Kapanış
{
  const Y = 330, z = el(kat, `width:${W}px;height:${H}px;z-index:20;overflow:hidden`), alt = el(z, `width:${W}px;height:${H - 3 * Y}px;top:${3 * Y}px;background:${INK}`), ust = el(z, `width:${W}px;height:${H}px;background:#fff`), bt = [T, G, V].map(r => el(z, `width:${W}px;background:${r};overflow:hidden`)), hh = bt.map((e, i) => el(e, `left:40px;top:28px;font-size:232px;color:${INK};line-height:1.15;white-space:nowrap`, acK[i], "h"));
  const lg = el(alt, "left:40px;top:110px;width:640px;height:220px;overflow:hidden"), li = el(lg, "width:640px", window.YAZI, "logo"), so = [tt("Tek uygulama.", "One app."), tt("Hesap yok. Reklam yok.", "No account. No ads.")].map((m, i) => { const k = el(alt, `left:40px;top:${430 + i * 108}px;height:138px;width:840px;overflow:hidden`); return el(k, `font-size:${Math.min(108, 108 * 806 / yaziEn(m, 108))}px;line-height:1.24;color:${i ? "#fff" : T};white-space:nowrap`, m, "h"); }), B0 = 44;
  ciz(b => { z.style.display = b >= B0 ? "" : "none"; if (b < B0) return; const g = P(b, B0, 1.05, io); bt.forEach((e, i) => { e.style.transform = `translateY(${lerp(204 + i * 12, i * Y, g)}px)`; e.style.height = lerp(12, Y + 1, g) + "px"; hh[i].style.transform = `translateY(${(1 - P(b, B0 + .35 + i * .14, .9, out)) * 330}px)`; }); ust.style.height = lerp(204, 0, g) + 2 + "px"; alt.style.transform = `translateY(${(1 - P(b, B0 + .05, 1.0, io)) * 1000}px)`; li.style.transform = `translateY(${(1 - P(b, B0 + .85, .9, out)) * 230}px)`; so.forEach((e, i) => { e.style.transform = `translateY(${(1 - P(b, B0 + 1.0 + i * .18, .9, out)) * 145}px)`; }); });
}
// ================= SÜRÜCÜ =================
olay.sort((a, b) => a.b - b.b); let oi = 0; const an = new Map();
function animler(t) {   // CSS geçişi / animasyonu: film zamanına bağla
  for (const d of [A().document, document]) d.getAnimations().forEach(x => { let k = an.get(x); if (!k) { x.pause(); k = { t0: t }; an.set(x, k); } const c = x.effect.getComputedTiming(), son = c.endTime; const u = t - k.t0; if (u >= son && isFinite(son)) { try { x.finish(); } catch (e) { x.cancel(); } } else x.currentTime = u; });
}
window.olaylar = async n => { const b = n * VK; let is = 0; while (oi < olay.length && olay[oi].b <= b + 1e-6) { const o = olay[oi++]; await o.f(); animler(uygMs(n)); is = 1; }   // kısa geçişler (sekme 180 ms) gerçek beklemede bitmesin: hemen film saatine bağlanır
  return is; };
const uyg = b => b - DON.reduce((a, [x, y]) => a + cl(b, x, y) - x, 0);   // film vuruşu → uygulama vuruşu
window.uygMs = n => uyg(n * VK) / VK * 1000 / FPS;
window.adim = (n, s) => { const b = (n + s) * VK, bu = (n + s * .35) * VK; cizim.forEach(f => f(f.uyg ? bu : b)); animler(uyg(bu) / VK * 1000 / FPS); };   // uygulamanın kendi hareketinde bulanıklık üçte bir
