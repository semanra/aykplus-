# v1.3 mağaza görselleri, kampanya "Kaldır. Ye. Esne. +" (28 Aralık 2026; fikir: Astra, uygulama: Claude). Üç renk, üç fiil; dördüncü vuruş AYK+.
# Kurallar: yalnız düz renk (turkuaz / yeşil / mor / mürekkep / kâğıt), ışıma-degrade-gölge yok; ekranlar gerçek (cekim.py); her görselde tek odak.
# Kullanım: python scripts/magaza/vitrin.py [--dil tr] [--yalniz 01] [--boy iphone]   → build/magaza/v6/<dil>/<boy>/NN.png
import os, sys, base64
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ekranlar as E
from playwright.sync_api import sync_playwright
KOK = os.path.join(E.REPO, "build", "magaza", "v6"); HAM = os.path.join(KOK, "ham")
T, G, V, INK, PAPER = "#1FD1C1", "#22C55E", "#A364FF", "#090A0B", "#F5F3EB"
FONT = '<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@700;800&family=Manrope:wght@600;700;800&display=block" rel="stylesheet">'
CSS = """*{box-sizing:border-box;margin:0}body{position:relative;overflow:hidden;-webkit-font-smoothing:antialiased}
.f{position:absolute}.k{position:absolute;overflow:hidden;background-repeat:no-repeat;background-color:#000}
h1{position:absolute;font:800 72px/.94 'Barlow Condensed';letter-spacing:-.014em;white-space:nowrap}
.s{position:absolute;font:700 19px/1.3 Manrope;letter-spacing:-.015em}.w{position:absolute;background:#000;overflow:hidden}.w img{position:absolute;display:block}"""
YAZI = open(os.path.join(E.REPO, "scripts", "simge", "ayk-yazi.svg"), encoding="utf-8").read()
_c = {}
def uri(p):
    if p not in _c: _c[p] = "data:image/png;base64," + base64.b64encode(open(p, "rb").read()).decode()
    return _c[p]
class S:   # bir dil + cihaz için parça üretici
    def __init__(s, lang, view): s.l, s.v, s.rw = lang, view, (390 if view == "phone" else 820)
    def t(s, tr, en): return tr if s.l == "tr" else en
    def crop(s, ad, x, y, w, h, rx, ry, rw, r="0", st=""):   # ham ekranın (rx, ry) köşesinden rw genişliğinde bölümü (x, y, w, h) kutusuna
        k = w / rw; return f'<div class="k" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:{r};background-image:url({uri(os.path.join(HAM, s.l, s.v, ad + ".png"))});background-size:{s.rw * k:.2f}px auto;background-position:{-rx * k:.2f}px {-ry * k:.2f}px;{st}"></div>'
    def saat(s, ad, x, y, w, st="", kenar=.045):
        h = w * 502 / 410; k = w * kenar; return f'<div class="w" style="left:{x}px;top:{y}px;width:{w}px;height:{h + 0:.1f}px;border-radius:{w * .235:.1f}px;{st}"><img src="{uri(os.path.join(HAM, "saat", s.l + "-" + ad + ".png"))}" style="left:{k:.1f}px;top:{k:.1f}px;width:{w - 2 * k:.1f}px"></div>'
    def b(s, txt, x, y, px, c=INK, st=""): return f'<h1 style="left:{x}px;top:{y}px;font-size:{px}px;color:{c};{st}">{txt}</h1>'
    def alt(s, txt, x, y, c=INK, px=19, st=""): return f'<div class="s" style="left:{x}px;top:{y}px;color:{c};font-size:{px}px;{st}">{txt}</div>'
    def figur(s, x, y, w): return f'<img class="f" style="left:{x}px;top:{y}px;width:{w}px" src="{uri(os.path.join(HAM, "tr", "phone", "07-figur.png"))}">'   # uygulamanın kendi haritası, tam çözünürlük
    def yazi(s, x, y, w, c="mono-ink"): return f'<div class="f yz {c}" style="left:{x}px;top:{y}px;width:{w}px">{YAZI}</div>'
def blok(x, y, w, h, c): return f'<div class="f" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{c}"></div>'

def iphone(s):
    t = s.t; P = []
    # 01 üç vuruş: aynı boy üç fiil, altlarında ürünün kendisi
    P.append((T, blok(0, 308, 440, 328, G) + blok(0, 636, 440, 320, V)
      + s.b(t("Kaldır.", "Lift."), 20, 10, 98) + s.crop("06-antrenman", 20, 106, 400, 202, 17, 351, 356, "20px 20px 0 0")
      + s.b(t("Ye.", "Eat."), 20, 318, 98) + s.crop("01-beslenme", 20, 416, 400, 220, 17, 204, 356, "26px 26px 0 0", "background-color:#0d2417")
      + s.b(t("Esne.", "Stretch."), 20, 646, 98) + s.crop("12-olcum", 20, 744, 400, 212, 6, 324, 377, "20px 20px 0 0") + s.yazi(310, 678, 110)))
    # 02 bilek
    P.append((INK, s.b(t('Seti <span style="color:%s">bileğinden</span><br>bitir.' % T, 'Finish sets from<br>your <span style="color:%s">wrist.</span>' % T), 20, 26, t(78, 74), "#fff")
      + blok(0, 400, 440, 556, T) + s.saat("set", 12, 292, 416, "", .06)))
    # 03 tik
    P.append((T, s.b(t("Her seti kaydet.", "Log every set."), 20, 28, t(76, 84)) + s.alt(t("Dinlenme sayacı kendi başlar.", "The rest timer starts itself."), 22, t(116, 124))
      + s.crop("06-antrenman", 20, 176, 400, 780, 0, 5, 390, "34px 34px 0 0")))
    # 04 cümle
    c = t("“2 yumurta, 1 dilim ekmek, 100&nbsp;g yoğurt, 1&nbsp;muz”", "“2 eggs, a slice of bread, 100&nbsp;g yogurt and a banana”")
    P.append((PAPER, s.b(t("Öğününü tek<br>cümleyle ekle.", "Log a meal in<br>one sentence."), 20, 20, t(76, 78), INK, "line-height:1.03") + s.alt(c, 22, 200, INK, 29, "width:396px;line-height:1.22;font-weight:800;letter-spacing:-.035em")
      + blok(0, 520, 440, 436, G) + s.crop("02-ne-yedin", 20, 372, 400, 700, 0, 262, 390, "30px 30px 0 0")))
    # 05 halka, başlık altta
    P.append((G, s.crop("01-beslenme", 0, 0, 440, 640, 4, 119, 382) + s.b(t("Kalorini ve<br>makrolarını gör.", "See your calories<br>and macros."), 20, 716, t(78, 74))))
    # 06 otuz
    P.append((INK, s.b("30", 8, -40, 330, T, "letter-spacing:-.035em") + s.b(t("dakikan<br>mı var?", "minutes<br>today?"), 290, 166, t(46, 48), "#fff") + s.crop("05-vaktim-az", 20, 306, 400, 760, 0, 208, 390, "30px 30px 0 0")))
    # 07 beden
    P.append(("#1E1E21", s.b(t("Bugün hangi<br>kasların çalıştı?", "Which muscles<br>did you train?"), 20, 26, t(76, 74), "#fff") + s.figur(4, 262, 432)))
    # 08 esneme
    P.append((V, s.b(t("Esnekliğini<br>ölç.", "Measure your<br>flexibility."), 20, 26, 112) + s.crop("12-olcum", 0, 402, 440, 554, 4, 183, 382, "0")))
    # 09 grafik
    P.append((PAPER, s.b(t("Güçlendiğini<br>gör.", "Watch yourself<br>get stronger."), 20, 26, t(86, 76)) + s.crop("08-guc", 0, 226, 440, 740, 8, 126, 374, "0")))
    # 10 sessizlik
    P.append((INK, s.b(t("Verilerin senin.", "Your data<br>is yours."), 20, 40, t(82, 96), "#fff") + s.alt(t("Hesap yok.<br>Reklam yok.<br>Verilerin telefonunda.", "No account.<br>No ads.<br>Your data, on your phone."), 22, t(170, 262), "#fff", 31, "line-height:1.45")
      + s.crop("14-gizlilik", 20, t(450, 520), 400, 178, 16, 104, 358, "26px") + s.yazi(20, 818, 300, "mono-beyaz")))
    return P
def ipad(s):   # 1032×1376: yan yana / çapraz düzen, iPad'in kendi ekranları
    t = s.t; P = []
    P.append((T, blok(0, 458, 1032, 459, G) + blok(0, 917, 1032, 459, V)
      + s.b(t("Kaldır.", "Lift."), 44, t(120, 135), t(210, 180)) + s.crop("06-antrenman", 560, 0, 472, 458, 593, 419, 194)
      + s.b(t("Ye.", "Eat."), 44, t(578, 593), t(210, 180)) + s.crop("01-beslenme", 380, 458, 652, 459, 139, 203, 542, "0", "background-color:#0d2417")
      + s.b(t("Esne.", "Stretch."), 44, t(960, 985), t(210, 180)) + s.saat("esneme", 676, 941, 336) + s.yazi(48, 1256, 230)))
    P.append((INK, s.b(t('Seti <span style="color:%s">bileğinden</span><br>bitir.' % T, 'Finish sets from<br>your <span style="color:%s">wrist.</span>' % T), 44, 40, t(182, 172), "#fff")
      + blok(0, 520, 1032, 616, T) + s.saat("set", 206, 420, 620, "", .06) + s.crop("06-antrenman", 116, 1212, 800, 300, 0, 0, 820, "40px 40px 0 0", "box-shadow:0 0 0 2px #2b2d30")))
    P.append((T, s.b(t("Her seti kaydet.", "Log every set."), 44, 40, t(172, 190)) + s.alt(t("Dinlenme sayacı kendi başlar.", "The rest timer starts itself."), 50, t(236, 250), INK, 38) + s.crop("06-antrenman", 98, 330, 836, 1046, 0, 76, 820, "44px 44px 0 0")))
    c = t("“2 yumurta, 1 dilim ekmek,<br>100&nbsp;g yoğurt, 1&nbsp;muz”", "“2 eggs, a slice of bread,<br>100&nbsp;g yogurt and a banana”")
    P.append((PAPER, s.b(t("Öğününü tek<br>cümleyle ekle.", "Log a meal in<br>one sentence."), 44, 26, t(156, 158), INK, "line-height:1.02") + blok(0, 760, 1032, 616, G) + s.alt(c, 48, 380, INK, 46, "line-height:1.22;font-weight:800;letter-spacing:-.035em")
      + s.crop("02-ne-yedin", 156, 530, 720, 846, 155, 594, 510, "44px 44px 0 0")))
    P.append((G, s.crop("01-beslenme", 0, 0, 1032, 960, 120, 128, 580) + s.b(t("Kalorini ve<br>makrolarını gör.", "See your calories<br>and macros."), 44, 1010, t(174, 164))))
    P.append((INK, s.b("30", 20, -78, 720, T, "letter-spacing:-.035em") + s.b(t("dakikan<br>mı var?", "minutes<br>today?"), 660, 340, t(124, 124), "#fff") + s.crop("05-vaktim-az", 156, 620, 720, 756, 155, 576, 510, "44px 44px 0 0")))
    P.append(("#1E1E21", s.b(t("Bugün hangi<br>kasların çalıştı?", "Which muscles<br>did you train?"), 44, 40, t(168, 166), "#fff") + s.figur(154, 392, 724)))
    P.append((V, s.b(t("Esnekliğini ölç,<br>adım adım geliş.", "Measure your<br>flexibility."), 44, 36, t(164, 166)) + s.crop("12-olcum", 156, 400, 720, 976, 155, 372, 510, "44px 44px 0 0")))
    P.append((PAPER, s.b(t("Güçlendiğini<br>gör.", "Watch yourself<br>get stronger."), 44, 40, t(190, 172)) + s.crop("08-guc", 0, 430, 1032, 946, 8, 128, 804)))
    P.append((INK, s.b(t("Verilerin senin.", "Your data is yours."), 44, 50, t(180, 170), "#fff") + s.alt(t("Hesap yok.<br>Reklam yok.<br>Verilerin iPad’inde.", "No account.<br>No ads.<br>Your data, on your iPad."), 50, 270, "#fff", 46, "line-height:1.45")
      + s.crop("14-gizlilik", 44, 600, 944, 312, 170, 105, 480, "48px") + s.yazi(48, 1090, 560, "mono-beyaz")))
    return P
def ust(s):   # App Store üst görseli 3840×1646 (iOS 27+); yazılar güvenli alanda: x 548–1372, y 246–577 (yarım ölçek)
    t = s.t
    return [(T, blok(820, 0, 265, 823, G) + blok(1085, 0, 835, 823, V)
      + s.b(t("Kaldır.", "Lift."), t(560, 668), 250, t(104, 94)) + s.b(t("Ye.", "Eat."), 838, 250, t(104, 94)) + s.b(t("Esne.", "Stretch."), 1103, 250, t(104, 94)) + s.yazi(1106, 500, 190)
      + s.crop("06-antrenman", 60, 390, 742, 433, 18, 357, 354, "26px 26px 0 0") + s.crop("01-beslenme", 838, 390, 230, 230, 29, 268, 132, "26px", "background-color:#0d2417") + s.saat("esneme", 1420, 180, 420))]
SIRA = (1, 4, 6, 3, 7, 2, 8, 5, 9, 10)   # mağazadaki sıra (ilk üçü üç ayrı neden söylesin: üç iş tek uygulama, tek cümleyle öğün, 30 dakika)
BOY = {"iphone": (440, 956, 3, "phone", iphone), "ipad": (1032, 1376, 2, "ipad", ipad), "ust": (1920, 823, 2, "phone", ust)}
def uret(p, lang, boy, yalniz):
    w, h, k, view, f = BOY[boy]; s = S(lang, view); d = os.path.join(KOK, lang, boy); os.makedirs(d, exist_ok=True)
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=k)
    sayfa = f(s); sayfa = [sayfa[j - 1] for j in SIRA] if len(sayfa) == 10 else sayfa
    for i, (bg, ic) in enumerate(sayfa, 1):
        if yalniz and "%02d" % i not in yalniz: continue
        pg.set_content(f'<!doctype html><html lang="{lang}"><meta charset="utf-8">{FONT}<style>{CSS}.yz svg{{width:100%;height:auto;display:block}}.mono-ink svg *{{fill:{INK}!important}}.mono-beyaz svg *{{fill:#fff!important}}body{{width:{w}px;height:{h}px;background:{bg}}}</style><body>{ic}</body></html>', wait_until="networkidle")
        assert pg.evaluate("Promise.all(['800 20px \"Barlow Condensed\"', '700 20px Manrope'].map(f => document.fonts.load(f, 'şığ'))).then(r => r.every(x => x.length))"), "yazı tipi yok"
        pg.evaluate("document.querySelectorAll('h1').forEach(e => { let k = parseFloat(e.style.fontSize); while (e.getBoundingClientRect().right > innerWidth * .955 && k > 20) e.style.fontSize = (k -= 1) + 'px'; })")
        tas = pg.evaluate("[...document.querySelectorAll('h1,.s')].filter(e => { const r = e.getBoundingClientRect(); return r.right > innerWidth - 10 || r.left < 0 }).map(e => e.textContent)")
        if tas: print("TAŞAN YAZI", lang, i, tas)
        pg.screenshot(path=os.path.join(d, "%02d.png" % i))
    b.close()
def saat_yaz():   # Apple Watch: düz ekran görüntüsü, 410×502, saydamlık yok
    from PIL import Image
    for l in ("tr", "en"):
        d = os.path.join(KOK, l, "saat"); os.makedirs(d, exist_ok=True)
        for i, a in enumerate(("set", "dinlenme", "esneme", "ana", "rutinler", "ozet"), 1):
            m = Image.open(os.path.join(HAM, "saat", f"{l}-{a}.png")).convert("RGBA"); z = Image.new("RGB", m.size, "#000"); z.paste(m, (0, 0), m); z.save(os.path.join(d, "%02d.png" % i))
if __name__ == "__main__":
    y = E.arg("--yalniz", None); saat_yaz()
    with sync_playwright() as p:
        for l in E.arg("--dil", ["tr", "en"]):
            for b in E.arg("--boy", [",".join(BOY)])[0].split(","): uret(p, l, b, y)
