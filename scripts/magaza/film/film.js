// AYK+ 1.3 tanıtım filmi: uygulamanın gerçek öğeleri (parca.py) ayrı ayrı hareket eder. seek(b): b = müzik vuruşu, kare tamamen b'ye bağlıdır.
const W = 886, H = 1920, T = "#1FD1C1", G = "#22C55E", V = "#A364FF", INK = "#090A0B", PAPER = "#F5F3EB", GRI = "#1A1B1E";
const D = window.DATA, L = window.DIL, tt = (tr, en) => L === "tr" ? tr : en;
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k;
const io = k => k < .5 ? 16 * k ** 5 : 1 - (-2 * k + 2) ** 5 / 2, ioS = k => .5 - .5 * Math.cos(Math.PI * k), out = k => k >= 1 ? 1 : 1 - 2 ** (-10 * k), out3 = k => 1 - (1 - k) ** 3, in3 = k => k ** 3;
const yay = k => k <= 0 ? 0 : k >= 1 ? 1 : 1 - Math.exp(-6.2 * k) * Math.cos(9.5 * k);   // küçük taşmalı yay
const P = (b, s, d, e = io) => e(cl((b - s) / d));
const say = n => Math.round(n).toLocaleString(L === "tr" ? "tr-TR" : "en-US"), ond = (n, k = 1) => n.toLocaleString(L === "tr" ? "tr-TR" : "en-US", { minimumFractionDigits: 0, maximumFractionDigits: k });
const film = document.getElementById("film");
function el(par, css = "", html = "", cls = "") { const e = document.createElement("div"); e.className = cls; e.style.cssText = "position:absolute;left:0;top:0;" + css; e.innerHTML = html; par.appendChild(e); return e; }
function M(e, { x = 0, y = 0, s = 1, sx, sy, r = 0, o } = {}) { e.style.transform = `translate(${x}px,${y}px) rotate(${r}deg) scale(${sx ?? s},${sy ?? s})`; if (o !== undefined) { e.style.opacity = o; e.style.visibility = o <= .001 ? "hidden" : "visible"; } }
const gor = (e, v) => { e.style.display = v ? "" : "none"; };
// Gerçek uygulama parçası; k = büyütme
function parca(par, ek, ad, i, k, css = "") {
  const s = D[ek], q = s.p[ad][i], d = el(par, `width:${q.w * k}px;height:${q.h * k}px;${css}`), ic = el(d, `width:${q.w}px;height:${q.h}px;transform-origin:0 0;transform:scale(${k});color:${q.color};font-size:${q.fs}`, q.html, "app");
  for (const n in s.vars) ic.style.setProperty(n, s.vars[n]);
  ic.querySelectorAll("[loading]").forEach(x => x.removeAttribute("loading")); d.w = q.w * k; d.h = q.h * k; d.ic = ic; return d;
}
// Maskeli başlık: satırlar alttan yükselir, yukarı çıkar
function baslik(par, satir, px, renk, x, y, cls = "h") {
  const olc = el(film, `font-size:${px}px;white-space:nowrap;visibility:hidden`, satir.join("<br>"), cls); px = Math.min(px, Math.floor(px * 796 / olc.offsetWidth)); olc.remove();   // en uzun satır 796 px'e sığar
  const g = el(par, `transform:translate(${x}px,${y}px)`); g.px = px;
  g.s = satir.map((t, i) => { const m = el(g, `top:${i * px * .93 - px * .22}px;height:${px * 1.36}px;width:${W}px;overflow:hidden`), q = el(m, `top:${px * .22}px;font-size:${px}px;color:${renk};white-space:nowrap`, t, cls); return q; });
  return g;
}
function yaz(g, b, gir, cik = 99, ara = .16) { g.s.forEach((q, i) => { const a = P(b, gir + i * ara, 1.05, out), c = P(b, cik + i * .08, .55, in3); q.style.transform = `translateY(${(1 - a) * g.px * 1.3 - c * g.px * 1.35}px)`; }); }
function rakam(par, px, renk, css = "") { return el(par, `font-size:${px}px;color:${renk};line-height:.8;white-space:nowrap;${css}`, "", "t-display tn"); }
function dokun(par) { return el(par, "width:150px;height:150px;margin:-75px 0 0 -75px;border-radius:50%;background:rgba(255,255,255,.28);border:6px solid #fff"); }
function dokunAn(e, b, an, x, y) { const g = P(b, an - .5, .42, out3), c = P(b, an, .5, out3); M(e, { x, y, s: c > 0 ? .72 + .75 * c : 1.55 - .75 * g, o: g * (1 - c) }); }
const poz = (no, a, k1, k2, w) => { const pc = v => (v / 10.24).toFixed(2) + "%", h = w * 576 / 1024, im = (clip, dx) => `<img src="img/hareket/${no}.webp" style="position:absolute;left:0;top:0;width:${w}px;height:${h}px;clip-path:${clip};transform:translateX(${dx * w / 1024}px)">`; return im(`inset(0 ${pc(1024 - a)} 0 0)`, k1) + im(`inset(0 0 0 ${pc(a)})`, k2); };

const kur = [];   // [başlangıç, bitiş, çiz(b)]
function sahne(a, z, bg, zi, f) { const s = el(film, `width:${W}px;height:${H}px;overflow:hidden;background:${bg};z-index:${zi}`); const c = f(s); kur.push(b => { const v = b >= a && b < z; gor(s, v); if (v) c(b); }); return s; }

// ---------- 1 · KALDIR. YE. ESNE. (0–4) → turkuaz alan 2. sahnenin zemini olur (4–7)
const POZ = D.poz;
sahne(0, 7.6, INK, 1, s => {
  const bant = [T, G, V].map((c, i) => el(s, `width:${W}px;height:${H}px;background:${c};overflow:hidden`)), kel = [tt("Kaldır.", "Lift."), tt("Ye.", "Eat."), tt("Esne.", "Stretch.")];
  const h = kel.map((k, i) => baslik(bant[i], [k], 236, INK, 40, 22));
  // setler
  const K = 2.42, RY = 330, rows = [0, 1, 2, 3].map(i => { const kart = el(bant[0], `width:${W - 80}px;height:${66 * K}px;background:${INK};border-radius:40px;overflow:hidden`); const a = parca(kart, "set", "satir", i, K, `left:${11}px;top:${5 * K}px`), z = i === 2 ? parca(kart, "setok", "satir", 2, K, `left:11px;top:${5 * K}px`) : null; kart.a = a; kart.z = z; return kart; });
  const tik = el(rows[2], `width:${44 * K}px;height:${44 * K}px;border-radius:${13 * K}px;background:${T};left:${11 + 276 * K}px;top:${11 * K}px`, `<svg viewBox="0 0 24 24" width="${44 * K}" height="${44 * K}" fill="none" stroke="#00201D" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="padding:${11 * K}px;box-sizing:border-box"><path id="tikYol" pathLength="1" d="M5 12.5l4.5 4.5L19 7.5" stroke-dasharray="1"/></svg>`);
  const yol = tik.querySelector("#tikYol"), dk = dokun(bant[0]), h2 = baslik(bant[0], [tt("Seti bitir.", "Finish the set.")], tt(206, 168), INK, 40, 74);
  // halka
  const ye = el(bant[1], `width:${W - 80}px;height:760px;background:#0A1A11;border-radius:44px 44px 0 0;overflow:hidden`), hero = parca(ye, "sonra", "hero", 0, 2.25, ""), hz = hero.ic.querySelector("section"); hz.style.background = "none"; hz.style.border = "0";
  const q = id => hero.ic.querySelector("#" + id), kal = kcalAyar(q);
  // poz
  const es = el(bant[2], `width:${W - 80}px;height:760px;background:${INK};border-radius:44px 44px 0 0;overflow:hidden`), p1 = el(es, "width:806px;height:454px", poz(POZ[1].no, ...POZ[1].t, 940)); const pi = p1.querySelectorAll("img");
  return b => {
    // yükseklikler: etkin bant büyür
    const e1 = P(b, 1.1, .9), e2 = P(b, 2.4, .9), f = P(b, 3.85, 1.1), a = lerp(lerp(960, 480, e1), 480, e2), c = lerp(lerp(480, 960, e1), 480, e2), y1 = lerp(a, H + 20, f), y2 = lerp(a + c, H + 40 + c, f);
    M(bant[0], {}); M(bant[1], { y: y1 }); M(bant[2], { y: y2 });
    const g = P(b, 3.9, 1);
    h.forEach((x, i) => { x.s[0].style.transform = `translateY(${i ? 0 : -g * 330}px)`; });
    M(ye, { x: 40, y: 292 }); M(es, { x: 40, y: 292 }); M(hero, { x: 0, y: 6 });
    kal(P(b, 1.35, 1.2, out3)); hero.style.visibility = "visible";
    const pz = P(b, 2.75, .35, ioS) * (1 - P(b, 3.55, .3, ioS)); pi[0].style.opacity = 1 - pz; pi[1].style.opacity = pz; M(p1, { x: -66, y: lerp(-235, -20, e2) + 10 * Math.sin(b) });
    // set satırları: bantta sıkışık, sonra ekranı doldurur
    yaz(h2, b, 4.35, 6.75);
    const bas = 5.5, oldu = b >= bas, v = P(b, bas, .55, yay), odak = P(b, 4.9, .6, io) * (1 - P(b, 6.05, .55, io));
    const top = i => lerp(292 + i * 176, 560 + i * 268, g);
    rows.forEach((r, i) => { const gir = P(b, -1 + i * .12, .9, out), ben = i === 2, cik = P(b, 6.35 + (3 - i) * .07, .75, in3); r.style.transformOrigin = "50% 50%"; M(r, { x: 40, y: top(i) - cik * 1700, s: 1 + (ben ? .075 : -.045) * odak + (ben && oldu ? .05 * (1 - P(b, bas, .5, out3)) : 0) }); r.style.filter = `brightness(${ben ? 1 : 1 - .45 * odak})`; });
    gor(rows[2].z, oldu); rows[2].a.style.visibility = oldu ? "hidden" : "visible"; gor(tik, oldu); if (oldu) { M(tik, { s: .55 + .45 * v }); yol.setAttribute("stroke-dashoffset", 1 - P(b, bas + .05, .4, out3)); }
    dokunAn(dk, b, bas, 40 + 11 + 298 * K, top(2) + 33 * K);
  };
});
function kcalAyar(q) {   // öğünden önceki ve sonraki gerçek değerler arasında sayar
  const s = document.createElement("div"); s.innerHTML = D.beslenme.p.hero[0].html; const o = id => s.querySelector("#" + id), n = x => +x.textContent.replace(/[^\d]/g, "");
  const ids = ["calConsumed", "calLeft", "proConsumed", "carbConsumed", "fatConsumed", "mmEatenVal"], A = ids.map(i => n(o(i))), Z = ids.map(i => n(q(i))), ring = q("calRing"), ra = parseFloat(o("calRing").style.strokeDashoffset), rz = parseFloat(ring.style.strokeDashoffset), br = ["proBar", "carbBar", "fatBar"], ba = br.map(i => parseFloat(o(i).style.width)), bz = br.map(i => parseFloat(q(i).style.width));
  ring.style.transition = "none";
  return (k, dolu = 1) => { ids.forEach((i, j) => { q(i).textContent = say(lerp(A[j], Z[j], k) * (dolu < 1 && i !== "calLeft" ? dolu : 1)); }); ring.style.strokeDashoffset = lerp(301.59, lerp(ra, rz, k), dolu); br.forEach((i, j) => { q(i).style.width = lerp(0, lerp(ba[j], bz[j], k), dolu) + "%"; }); };
}

// ---------- 2 · DİNLEN: ekranın kendisi sayaç (6.6–10.2)
sahne(6.55, 10.6, "transparent", 2, s => {
  const kat = [[INK, T], [T, INK]].map(([bg, fg]) => { const k = el(s, `width:${W}px;height:${H}px;background:${bg};overflow:hidden`); const h = baslik(k, [tt("Dinlen.", "Rest.")], 206, fg, 40, 74), r = rakam(k, 452, fg, "width:886px;text-align:center;transform-origin:50% 50%"); return { k, h, r }; });
  const hap = parca(s, "setok", "hap", 0, 2.2, `border-radius:44px;overflow:hidden;box-shadow:0 0 0 3px #2A2B2F`), z = hap.ic.querySelector("#restPillTime");
  return b => {
    const gir = P(b, 6.6, .95, io), sn = Math.max(0, Math.round(90 * (1 - P(b, 7.55, 2.45, ioS)))), dk = Math.floor(sn / 60) + ":" + String(sn % 60).padStart(2, "0"), dol = 1 - P(b, 7.55, 2.45, ioS);
    s.style.clipPath = `inset(${(1 - gir) * 100}% 0 0 0)`;
    kat.forEach(x => { yaz(x.h, b, 7, 99); x.r.textContent = dk; const v = Math.abs((b * 2) % 1); M(x.r, { y: 760 + (1 - P(b, 6.8, 1, out)) * 500, sy: 1.62, sx: 1 }); });
    kat[1].k.style.clipPath = `inset(${(1 - dol) * 100}% 0 0 0)`; z.textContent = "0" + dk;
    M(hap, { x: (W - hap.w) / 2, y: 1470 + (1 - P(b, 7.15, .9, yay)) * 620 });
  };
});

// ---------- 3 · 30 DAKİKA (10–15)
sahne(9.95, 15.4, INK, 3, s => {
  const h = baslik(s, [tt("Bugün", "Short on"), tt("vaktin mi az?", "time today?")], tt(150, 160), "#fff", 40, 92), r = rakam(s, 620, T, "transform-origin:0 0"), dk = rakam(s, tt(190, 140), T);
  dk.textContent = tt("dk", "min");
  const v = D.vaktim, K = 2.36, n = v.p.li.length, kal = 4, li = v.p.li.map((q, i) => { const k = el(s, `width:806px;height:${q.h * K + 34}px;background:${GRI};border-radius:32px`); parca(k, "vaktim", "li", i, K, "left:16px;top:17px"); const x = k.querySelector(".tm-li"); x.style.border = "0"; x.firstElementChild.className = "font-semibold"; x.firstElementChild.style.color = "#fff"; const c = el(k, `left:32px;height:6px;border-radius:3px;background:${T};top:${(q.h * K + 34) / 2 - 3}px;width:0`); return { k, c, h: q.h * K + 34 }; });
  const oz = el(s, `width:806px;height:250px;background:${T};border-radius:40px`), o1 = el(oz, `left:36px;top:34px;font-size:104px;color:${INK};white-space:nowrap`, tt("4 hareket, 14 set", "4 exercises, 14 sets"), "h"), o2 = el(oz, `left:38px;top:154px;font-size:44px;color:${INK};font-weight:600`, tt("Programın değişmez.", "Your plan stays the same."), "ui");
  const yy = []; li.reduce((a, q, i) => (yy[i] = a, a + q.h + 14), 0);
  return b => {
    yaz(h, b, 10.15, 14.3); const d = P(b, 11.7, 1.5, io), sayi = Math.round(50 - 20 * d), cik = P(b, 14.55, .8, in3);
    M(oz, { x: 40, y: 1035 + yy[kal] + 14 + (1 - P(b, 13.15, .9, yay)) * 700 + P(b, 14.45, .8, in3) * 900 });
    r.textContent = sayi; const g = P(b, 10.3, 1, out), vur = b > 13.2 ? 1 - P(b, 13.2, .7, out3) : 0; M(r, { x: 26, y: 460 + (1 - g) * 700 - cik * 1300, s: 1 + .06 * vur }); M(dk, { x: 640, y: 776 + (1 - g) * 700 - cik * 1300 });
    li.forEach((q, i) => { const gi = P(b, 10.55 + i * .1, .95, out), at = i >= kal, c = at ? P(b, 11.75 + (i - kal) * .42, .3, out3) : 0, u = at ? P(b, 12.1 + (i - kal) * .42, .6, in3) : 0; q.c.style.width = c * 560 + "px"; M(q.k, { x: 40 + u * 960, y: 1035 + yy[i] + (1 - gi) * 1000 + P(b, 14.45 + (n - i) * .03, .8, in3) * 1000, r: u * 5 }); q.k.style.zIndex = 9 - i; });
  };
});

// ---------- 4 · KASLAR (15–20): önde göğüs, kamera sırta kayar, sonra iki figür birden
sahne(14.85, 20.6, GRI, 4, s => {
  const kam = el(s, "width:900px;height:1210px;transform-origin:0 0"), im = [0, 1, 2, 3, 4, 5, 6].map(i => el(kam, `width:900px;height:1210px;background:url(/film/kas${i}.png) 0 0/900px 1210px`)), h = baslik(s, tt(["Hangi kaslar", "çalıştı?"], ["Which muscles", "did you train?"]), tt(170, 152), "#fff", 40, 92);
  const AN = [0, 15.55, 15.95, 17.25, 16.35, 17.6, 17.95];
  return b => {
    yaz(h, b, 15.3, 20.05); s.style.clipPath = `inset(${(1 - P(b, 14.85, .8, io)) * 100}% 0 0 0)`;
    im.forEach((e, i) => { e.style.opacity = i ? P(b, AN[i] + (i === 3 ? 0 : 0), .5, ioS) : 1; });
    // kamera: [merkez x, merkez y, büyütme]
    const k = [[230, 330, 2.35], [670, 340, 2.35], [450, 600, .985]], a = P(b, 16.6, 1.15), c = P(b, 18.1, 1.25), yk = P(b, 14.9, 1.9, out3), mix = j => lerp(lerp(k[0][j], k[1][j], a), k[2][j], c), z = mix(2) * (1 + .1 * (1 - yk)) * (1 + .03 * P(b, 19.2, 1.4, ioS)), cy = lerp(1205, 1180, c) + (1 - P(b, 14.85, 1.1, out)) * 900;
    M(kam, { x: W / 2 - mix(0) * z, y: cy - mix(1) * z, s: z });
  };
});

// ---------- 5 · TEK CÜMLEYLE ÖĞÜN (20–27)
sahne(20, 27.5, G, 5, s => {
  const h = baslik(s, tt(["Yaz, eklensin."], ["Type it. Logged."]), tt(160, 156), INK, 40, 74), cum = D.cumle, par = tt(["2 yumurta,", "1 dilim ekmek,", "100 g yoğurt,", "1 muz"], ["2 eggs,", "a slice of bread,", "100 g yogurt", "and a banana"]);
  const w = el(s, "", "", "cumle"); w.style.cssText += `left:40px;top:330px;width:820px;color:${INK}`;
  const top = par.join(" ").length; let no = 0; w.innerHTML = par.map((p, i) => `<span class="pr" data-i="${i}">${[...p].map(c => `<i data-n="${no++}">${c === " " ? "&nbsp;" : c}</i>`).join("")}</span>`).join(" ") + '<b class="im"></b>';
  const hrf = [...w.querySelectorAll("i")], im = w.querySelector(".im"), pr = [...w.querySelectorAll(".pr")];
  const K = 2.42, st = D.yedin.p.satir.map((q, i) => { const k = el(s, `width:806px;height:${66 * K}px;background:#0A0F0C;border-radius:38px;overflow:hidden`); parca(k, "yedin", "satir", i, K, `top:${4 * K}px;left:30px`).querySelectorAll(".yz-it").forEach(x => { x.style.border = "0"; x.style.width = "310px"; }); return k; });
  const alt = el(s, `width:806px;height:240px`), kc = rakam(alt, 205, INK), bir = el(alt, `font-size:62px;color:${INK};white-space:nowrap`, "kcal", "h"), pro = el(alt, `font-size:44px;color:${INK};white-space:nowrap`, tt("20 g protein", "20 g protein"), "h");
  const bt = el(s, `width:262px;height:150px;border-radius:44px;background:${INK};color:#fff;display:flex;align-items:center;justify-content:center;font-size:58px`, "+ " + tt("Ekle", "Add"), "ui"), dk = dokun(s);
  return b => {
    s.style.clipPath = `inset(${(1 - P(b, 20, .95, io)) * 100}% 0 0 0)`; yaz(h, b, 20.35, 25.95);
    const n = Math.floor(P(b, 20.95, 1.75, x => x) * hrf.length); hrf.forEach((c, i) => { c.style.opacity = i < n ? 1 : 0; });
    const son = hrf[Math.max(0, n - 1)]; im.style.left = (n ? son.offsetLeft + son.offsetWidth + 6 : 0) + "px"; im.style.top = son.offsetTop + 12 + "px"; im.style.opacity = b < 22.9 && (n < hrf.length || Math.floor(b * 3) % 2 === 0) ? 1 : 0;
    const yk = P(b, 22.85, .8, io); w.style.transform = `translateY(${-P(b, 25.95, .7, in3) * 1300}px)`;
    pr.forEach((x, i) => { const p = P(b, 22.75 + i * .32, .3, out3); x.style.backgroundSize = `${p * 100}% 100%`; x.style.color = p > .5 ? "#fff" : INK; });
    st.forEach((k, i) => { const g = P(b, 22.85 + i * .32, .85, yay), c = P(b, 26.1 + (3 - i) * .06, .75, in3); M(k, { x: 40, y: 905 + i * 170 + (1 - g) * 260 + c * 1300, s: .8 + .2 * g, o: cl(g * 3) }); });
    const t = P(b, 24.05, .95, out3), g = P(b, 23.95, .9, out), c = P(b, 26.05, .7, in3); kc.textContent = say(387 * t); M(alt, { x: 40, y: 1650 + (1 - g) * 420 + c * 500 }); M(bir, { x: kc.offsetWidth + 22, y: 44 }); M(pro, { x: kc.offsetWidth + 22, y: 108, o: P(b, 24.5, .6, out3) });
    const bg = P(b, 24.2, .8, yay), bas = 25.55, bb = b > bas - .1 ? Math.sin(cl((b - bas + .1) / .5) * Math.PI) * .08 : 0; M(bt, { x: 584, y: 1668 + (1 - bg) * 420 + c * 500, s: 1 - bb }); dokunAn(dk, b, bas, 716, 1745);
  };
});

// ---------- 6 · KALORİ VE MAKROLAR (27–31)
sahne(26.3, 31.6, "#07130C", 6, s => {
  const h = baslik(s, tt(["Kalorin ve", "makroların."], ["Calories", "and macros."]), tt(184, 184), "#fff", 40, 92);
  const kut = el(s, `width:${W}px;height:${H}px`), hero = parca(kut, "sonra", "hero", 0, 1, "visibility:hidden"), sec = hero.ic.querySelector("section"), q = id => kut.querySelector("#" + id), D1 = sec.firstElementChild, hal = D1.firstElementChild, sag = D1.lastElementChild;
  const K1 = 5.3, tut = (n, w, k) => { const o = el(kut, `width:${w * k}px`), i = el(o, `width:${w}px;transform-origin:0 0;transform:scale(${k});color:#fff`, "", "app"); i.appendChild(n); for (const a in D.sonra.vars) i.style.setProperty(a, D.sonra.vars[a]); return o; };
  const kal = kcalAyar(q), blk = [...sag.children], halka = tut(hal, 124, K1), sb = blk.map((n, i) => { n.style.margin = "0"; return tut(n, i ? 330 : 150, i ? 2.42 : 2.6); });
  return b => {
    s.style.clipPath = `inset(${(1 - P(b, 26.3, .95, io)) * 100}% 0 0 0)`; yaz(h, b, 26.75, 31);
    kal(P(b, 28.55, 1.1, io), P(b, 26.8, 1.4, io)); const g = P(b, 26.6, 1.3, out), z = 1 + .035 * P(b, 28.55, .35, out3) * (1 - P(b, 28.9, .6, ioS));
    halka.style.transformOrigin = `${62 * K1}px ${62 * K1}px`; M(halka, { x: (W - 124 * K1) / 2, y: 500 + (1 - g) * 500, s: (.7 + .3 * g) * z });
    M(sb[0], { x: 40, y: 1000, o: 0 }); sb.slice(1).forEach((o, i) => M(o, { x: 44, y: 1290 + i * 178 + (1 - P(b, 27.3 + i * .16, .95, out)) * 700 }));
  };
});

// ---------- 7 · ESNEKLİK (31–35.5)
sahne(30.9, 36, V, 7, s => {
  const h = baslik(s, tt(["Esnekliğini", "ölç."], ["Measure your", "flexibility."]), tt(196, 168), INK, 40, 92), pan = el(s, `width:${W}px;height:1360px;background:${INK};border-radius:60px 60px 0 0;overflow:hidden`), re = el(pan, "width:1010px;height:1136px;background:url(img/esneklik/uzanma.webp) 0 0/1010px 1136px"), cz = el(pan, "", `<svg width="${W}" height="1360" fill="none" stroke="#B98AFF" stroke-width="7" stroke-linecap="round"><line id="c1"/><line id="c2"/><line id="c3"/></svg>`), r = rakam(pan, 330, "#fff"), cm = el(pan, "font-size:110px;color:#fff", "cm", "t-display"), al = el(pan, "font-size:58px;color:#B98AFF", tt("12 cm gelişti", "Improved 12 cm"), "ui");
  const LOG = [16, 13.5, 11, 9, 6.5, 4], c1 = cz.querySelector("#c1"), c2 = cz.querySelector("#c2"), c3 = cz.querySelector("#c3"), ln = (l, x1, y1, x2, y2) => { l.setAttribute("x1", x1); l.setAttribute("y1", y1); l.setAttribute("x2", x2); l.setAttribute("y2", y2); };
  return b => {
    s.style.clipPath = `inset(0 0 0 ${(1 - P(b, 30.9, .95, io)) * 100}%)`; yaz(h, b, 31.35, 35.15);
    const g = P(b, 31.2, 1.2, out); M(pan, { y: 560 + (1 - g) * 1400 }); M(re, { x: -62, y: -170 + (1 - P(b, 31.4, 1.6, out)) * 160 });
    const u = cl((b - 32.3) / 2) * 5, i = Math.min(4, Math.floor(u)), f = io(u - i), v = lerp(LOG[i], LOG[i + 1], f); r.textContent = ond(Math.round(v * 2) / 2); M(r, { x: 48, y: 960 + (1 - P(b, 31.7, 1, out)) * 500 }); M(cm, { x: 60 + r.offsetWidth, y: 1100 + (1 - P(b, 31.8, 1, out)) * 500 });
    const a = P(b, 32, .7, io); cz.style.opacity = a; const sol = lerp(792, 709, a); ln(c1, 792, 610, 792, 760); ln(c2, sol, 610, sol, 760); ln(c3, sol, 790, 792, 790);
    M(al, { x: 60, y: 1255 + (1 - P(b, 34.2, .8, yay)) * 260 });
  };
});

// ---------- 8 · ADIM ADIM ESNE (35.5–40)
sahne(35.35, 40.5, INK, 8, s => {
  const h = baslik(s, tt(["Adım adım", "esne."], ["Stretch", "step by step."]), tt(200, 172), "#fff", 40, 92), kart = POZ.map((p, i) => { const k = el(s, `width:806px;height:1190px;background:${V};border-radius:60px;overflow:hidden`), ic = el(k, `width:806px;height:1190px`), z = el(ic, `left:18px;top:18px;width:770px;height:950px;background:${INK};border-radius:46px;overflow:hidden`), g = el(z, "width:1400px;height:788px", poz(p.no, ...p.t, 1400)); el(ic, `left:44px;top:992px;width:740px;font-size:78px;white-space:nowrap;line-height:.98;color:${INK}`, p.ad, "h"); const no = el(ic, `left:46px;top:1098px;font-size:46px;color:${INK}`, p.alt, "ui"); return { k, g, im: g.querySelectorAll("img") }; });
  const cub = POZ.map((_, i) => { const c = el(s, `width:${(806 - 2 * 16) / 3}px;height:12px;border-radius:6px;background:rgba(255,255,255,.18);overflow:hidden`); c.d = el(c, `width:100%;height:12px;background:${V};transform-origin:0 0`); return c; });
  return b => {
    s.style.clipPath = `inset(${(1 - P(b, 35.35, .95, io)) * 100}% 0 0 0)`; yaz(h, b, 35.8, 39.95); const A = [35.6, 37.35, 38.7], D2 = [37.35, 38.7, 40.1];
    const kay = P(b, 37.0, .8) + P(b, 38.35, .8);
    kart.forEach((q, i) => { const g = P(b, 35.7, 1.1, out), d = i - kay; M(q.k, { x: 40 + d * 850, y: 628 + (1 - g) * 900 + Math.abs(d) * 30, r: d * 3, s: 1 - Math.min(1, Math.abs(d)) * .05 }); const x = (b - A[i] - .35) % 1.3, p = ioS(cl(x / .4)) * (1 - ioS(cl((x - .75) / .4))); q.im[0].style.opacity = 1 - p; q.im[1].style.opacity = p; M(q.g, { x: -315, y: 80 }); });
    cub.forEach((c, i) => { M(c, { x: 40 + i * ((806 - 32) / 3 + 16), y: 560, o: P(b, 36, .5, out3) }); c.d.style.transform = `scaleX(${cl((b - A[i]) / (D2[i] - A[i]))})`; });
  };
});

// ---------- 9 · GÜÇ (40–44)
sahne(39.95, 45.4, PAPER, 9, s => {
  const h = baslik(s, tt(["Güçlendiğini", "gör."], ["Watch yourself", "get stronger."]), tt(178, 160), INK, 40, 92), r = rakam(s, 300, INK), kg = el(s, `font-size:120px;color:${INK}`, "kg", "t-display"), ad = el(s, `font-size:44px;color:${INK}`, "Barbell Bench Press · " + tt("tahmini 1RM", "estimated 1RM"), "ui"), g = parca(s, "guc", "svg", 0, 1, "overflow:visible"), sv = g.ic.querySelector("svg");
  g.ic.style.setProperty("--t-grid", "rgba(9,10,11,.13)"); g.ic.style.setProperty("--d-tq", "#0FB5A6"); g.ic.style.setProperty("--t-surface", PAPER);
  g.ic.style.width = "340px"; g.ic.style.transform = "scale(2.72)"; sv.style.width = "340px"; sv.style.overflow = "visible"; sv.querySelectorAll("text").forEach(x => { if (x.classList.contains("p-vl") || x.classList.contains("p-nm")) x.remove(); else x.style.fill = "rgba(9,10,11,.55)"; });
  const pl = sv.querySelector("polyline"), n = pl.getTotalLength(), pt = sv.querySelector("circle"), ys = y => 107 - (y - 14) / 132 * 18; pl.setAttribute("stroke-width", 5); pt.setAttribute("r", 8); pt.setAttribute("stroke-width", 3); pl.style.strokeDasharray = n;
  sv.querySelectorAll("line").forEach(x => x.setAttribute("x2", 268));
  return b => {
    s.style.clipPath = `inset(${(1 - P(b, 39.95, .95, io)) * 100}% 0 0 0)`; yaz(h, b, 40.4, 43.95); const k = P(b, 40.9, 2, ioS), q = pl.getPointAtLength(n * k); pl.style.strokeDashoffset = n * (1 - k); pt.setAttribute("cx", q.x); pt.setAttribute("cy", q.y); pt.setAttribute("r", 8 + 5 * (b > 42.9 ? 1 - P(b, 42.9, .7, out3) : 0));
    r.textContent = ond(Math.round(lerp(ys(130.8), 104.5, cl((ys(q.y) - ys(130.8)) / (ys(29.2) - ys(130.8)))) * 2) / 2); const e = P(b, 40.5, 1, out); M(ad, { x: 44, y: 560 + (1 - e) * 300, o: e }); M(r, { x: 30, y: 660 + (1 - e) * 500 }); M(kg, { x: 48 + r.offsetWidth, y: 786 + (1 - e) * 500 }); M(g, { x: 0, y: 1150 + (1 - P(b, 40.55, 1.1, out)) * 900 });
  };
});

// ---------- 10 · KAPANIŞ (44–48)
sahne(43.95, 60, "transparent", 10, s => {
  const bt = [T, G, V].map(c => el(s, `width:${W}px;height:${H}px;background:${c};overflow:hidden`)), a = baslik(bt[0], [tt("Hesap yok.", "No account.")], tt(188, 188), INK, 40, 150), c = baslik(bt[1], [tt("Reklam yok.", "No ads.")], tt(188, 188), INK, 40, 150), lg = el(bt[2], "width:740px", window.YAZI, "logo");
  return b => {
    const g = i => 1 - P(b, 43.95 + i * .22, 1, io), u = P(b, 45.7, 1, io), y1 = lerp(640, 330, u), y2 = lerp(1280, 660, u); M(bt[0], { y: g(0) * (H + 20) }); M(bt[1], { y: y1 + g(1) * H }); M(bt[2], { y: y2 + g(2) * H });
    yaz(a, b, 44.3); yaz(c, b, 44.75); [a, c].forEach(x => { x.style.transform = `translate(40px,${lerp(220, 62, u)}px)`; }); const l = P(b, 45.95, 1.1, yay); M(lg, { x: (W - 740) / 2, y: 540 + (1 - l) * 700, s: .8 + .2 * l, o: cl(l * 4) });
  };
});
window.seek = b => { kur.forEach(f => f(b)); };
