# v1.3 mağaza paketi: görseller + video + metinler tek klasörde, tarayıcıda açılan önizlemeyle. python scripts/magaza/paket.py "<hedef klasör>"
import os, sys, shutil, html
from PIL import Image
KOK = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "build", "magaza", "v6")
M = {
 "tr": {
  "Tanıtım metni": (170, "Kaldır. Ye. Esne. Setini bileğinden bitir, ne yediğini tek cümleyle yaz, vaktin azsa antrenmanını 30 dakikaya sığdır. Hesap yok, reklam yok."),
  "Yenilikler": (4000, """AYK+ artık Apple Watch'ta (watchOS 11 ve üstü).
Setini bileğinden tek dokunuşla tamamla, dinlenme bitince bileğin titreşsin, esneme rutinini saatten izle. Telefon yanında değilse setlerin saatte bekler, sonra kendiliğinden geçer. İzin verirsen nabzını görürsün ve antrenmanın Apple Sağlık'a yazılır.

• Ne yedin? Tek cümleyle yaz ya da söyle, AYK+ besinleri bulsun.
• Bugün vaktim az: antrenmanını 45 ya da 30 dakikaya sığdır, programın değişmesin.
• İki salon: makine kiloların her salonda ayrı tutulsun.
• Esneklik ölçümü: bugünkü hâlini ölç, gelişimini gör.
• Yapay zekâna sor: kendi yapay zekâ uygulamandan program, menü ve rutin al.
• Değişim fotoğrafları: yalnız telefonunda kalır.
• Uygulamada ara: besin, hareket ya da ayar, aradığını hemen bul."""),
  "Yenilikler sonuna ek (1.1 hiç yayımlanmazsa)": (4000, """• Kilit ekranından setini tamamla (iOS 17 ve üstü), ana ekrana widget ekle, Siri'yle su ekle.
• Antrenman, tartı, takviye ve su için hatırlatma kur.
• Programını arkadaşına gönder."""),
  "Açıklama": (4000, """Kaldır. Ye. Esne. AYK+ antrenmanını, beslenmeni ve mobiliteni tek yerde toplar. Hesap açman gerekmez, reklam yoktur, verilerin bize hiç ulaşmaz.

ANTRENMAN
• Kendi programını kur; set, tekrar, kilo ve zorluk kaydet
• Vaktin azsa bugünkü antrenmanı 45 ya da 30 dakikaya sığdır
• Bir sonraki seferde ne kaldıracağını söyleyen ilerleme önerileri
• Dinlenme sayacı kendi başlar; bitince bildirim ve titreşim
• Kilit ekranında ve Dynamic Island'da sıradaki set ve geri sayım; iOS 17 ve üstünde seti oradan tamamla
• 190'ı aşkın hareketlik kütüphane, görseller, adım adım yapılış, süperset ve devre
• İki salona gidiyorsan makine kiloların ayrı tutulur
• Plaka hesaplayıcı, kişisel rekorlar, ayrıntılı takvim
• Hangi kası ne kadar çalıştırdığını gösteren 3D kas haritası

APPLE WATCH (watchOS 11 ve üstü)
• Setini bileğinden tamamla, dinlenme bitince titreşimle haber al
• Esneme rutinini saatten izle
• Sıradaki antrenmanın kadranda

BESLENME
• Ne yediğini tek cümleyle yaz ya da söyle; besinler ve miktarlar hazır gelsin
• Hedefine göre kalori ve makro hesabı: kilo ver, koru ya da al
• Antrenman günü ve dinlenme günü için ayrı menüler
• 1.800'den fazla besin, Türk mutfağından 120'yi aşkın tarif, markalı içecekler
• Barkod okut ya da besin değeri etiketinin fotoğrafını çek, değerler forma dolsun
• Su ve takviye takibi, günlük ve haftalık geçmiş
• Kilo trendine bakıp hedefini ayarlamanı öneren kalori koçu

MOBİLİTE
• Hazır rutinler ya da kendi rutinin; nefes dairesiyle süre sayacı
• Esnekliğini ölç, gelişimini gör
• Çalıştığın kaslara göre esneme önerisi, isteğe bağlı sesli yönlendirme

İLERLEME
• Kilo, ölçü, güç ve beslenme grafikleri, aylık ve yıllık özet
• Yalnız telefonunda kalan değişim fotoğrafları
• Antrenmanını hikâye ya da gönderi kartı olarak paylaş

IPHONE İLE
• Ana ekran widget'ı (iOS 16.2 ve üstü): kalan kalori, protein ve sıradaki antrenman
• Siri ve Kısayollar ile su ekle, antrenmanı başlat (iOS 16.4 ve üstü); iOS 18 ve üstünde Denetim Merkezi düğmeleri
• Apple Sağlık (isteğe bağlı): bugünkü aktif enerjini gösterir; Apple Watch'ta istersen antrenmanını Sağlık'a yazar
• Kendi yapay zekâ uygulamana sor: soruyu kopyala, cevabı yapıştır; program, menü ya da rutin hazır

VERİLERİN SENİN
• Her şey telefonunda saklanır; iCloud Drive'a otomatik yedek
• Yedek dosyası ve tabloya (CSV) aktarma
• Türkçe ve İngilizce, kg ve lb, koyu ve aydınlık tema, büyük yazı desteği

AYK+ genel bilgi amaçlıdır, tıbbi tavsiye yerine geçmez. Beslenme ya da egzersiz planını değiştirmeden önce bir doktora veya diyetisyene danış."""),
  "Anahtar kelimeler (değişmiyor)": (100, "protein,diyet,fitness,egzersiz,kilo,beslenme,barkod,ağırlık,takip,vücut,kas,sayacı,öğün,zayıflama")},
 "en": {
  "Promotional text": (170, "Lift. Eat. Stretch. Finish sets from your wrist, log a meal in one sentence, fit your workout into 30 minutes. No account, no ads."),
  "What's New": (4000, """AYK+ is now on Apple Watch (watchOS 11 or later).
Complete sets from your wrist, feel a tap when your rest ends, and follow your stretching routine on the watch. If your phone isn't nearby, your sets wait on the watch and transfer on their own later. If you allow it, you'll see your heart rate and your workouts are saved to Apple Health.

• What did you eat? Type or say it in one sentence and AYK+ finds the foods.
• Short on time: fit today's workout into 45 or 30 minutes. Your program stays the same.
• Two gyms: keep separate machine weights for each one.
• Flexibility test: measure where you are and watch it improve.
• Ask your AI: bring programs, menus and routines from your own AI app.
• Progress photos: they stay only on your phone.
• Search the app: find any food, exercise or setting right away."""),
  "What's New, extra lines (only if 1.1 is never released)": (4000, """• Complete sets from the Lock Screen (iOS 17 or later), add the Home Screen widget, and log water with Siri.
• Set reminders for training, weigh-ins, supplements and water.
• Send your program to a friend."""),
  "Description": (4000, """Lift. Eat. Stretch. AYK+ brings your training, nutrition and mobility together in one place. No account to create, no ads, and we never receive your data.

TRAINING
• Build your own program; log sets, reps, weight and effort
• Short on time? Fit today's workout into 45 or 30 minutes
• Progression tips that tell you what to lift next time
• A rest timer that starts itself, with notification and haptics
• Your next set and countdown on the Lock Screen and in the Dynamic Island; complete sets right there on iOS 17 or later
• 190+ exercise library with images, step-by-step instructions, supersets and circuits
• Train at two gyms? Machine weights are kept separately
• Plate calculator, personal records and a detailed calendar
• A 3D muscle map that shows how much each muscle worked

APPLE WATCH (watchOS 11 or later)
• Complete sets from your wrist and feel a tap when your rest ends
• Follow your stretching routine on the watch
• See your next workout on the watch face

NUTRITION
• Type or say what you ate in one sentence; foods and amounts are filled in
• Calorie and macro targets for your goal: lose, maintain or gain
• Separate menus for training days and rest days
• 1,800+ foods, 120+ Turkish recipes and branded drinks
• Scan a barcode or snap the nutrition label and the values fill in for you
• Water and supplement tracking, daily and weekly history
• A calorie coach that watches your weight trend and suggests adjustments

MOBILITY
• Ready-made routines or your own, with a breathing-circle timer
• Measure your flexibility and see it improve
• Stretch suggestions based on the muscles you trained, with optional voice guidance

PROGRESS
• Weight, measurement, strength and nutrition charts, monthly and yearly recap
• Progress photos that stay only on your phone
• Share your workout as a story or post card

WORKS WITH YOUR IPHONE
• Home Screen widget (iOS 16.2 or later): remaining calories, protein and your next workout
• Add water or start a workout with Siri and Shortcuts (iOS 16.4 or later); Control Center buttons on iOS 18 or later
• Apple Health (optional): shows today's active energy; on Apple Watch, saves your workouts to Health if you agree
• Ask your own AI app: copy the question, paste the answer, and your program, menu or routine is ready

YOUR DATA STAYS YOURS
• Everything is stored on your phone, with automatic backup to iCloud Drive
• Backup file and spreadsheet (CSV) export
• English and Turkish, kg and lb, dark and light themes, larger text support

AYK+ is for general information only and is not medical advice. Talk to a doctor or dietitian before changing your diet or exercise plan."""),
  "Keywords (unchanged)": (100, "protein,diet,counter,meal,food,tracker,weight,lifting,bodybuilding,strength,nutrition,barcode,loss")}}
BOYUT = {"iphone": (1320, 2868), "iphone-orta": (1206, 2622), "ipad": (2064, 2752), "saat": (410, 502), "ust": (3840, 1646)}
def main(hedef):
    b = []; os.makedirs(hedef, exist_ok=True)
    for l, ad in (("tr", "Türkçe"), ("en", "English")):
        d = os.path.join(hedef, l); os.makedirs(d, exist_ok=True); v = f"AYK-tanitim-1.3-{l}.mp4"; shutil.copy(os.path.join(KOK, "film", f"akis-{l}.mp4"), os.path.join(d, v)); os.makedirs(os.path.join(hedef, "eski-video"), exist_ok=True); shutil.copy(os.path.join(KOK, "video5", l, v), os.path.join(hedef, "eski-video", f"eski-{l}.mp4")); shutil.copy(os.path.join(KOK, "film", f"film-{l}.mp4"), os.path.join(hedef, "eski-video", f"sosyal-medya-{l}.mp4")); sat = {}
        for boy, olcu in BOYUT.items():
            k = os.path.join(KOK, l, "iphone" if boy == "iphone-orta" else boy); h = os.path.join(d, boy); os.makedirs(h, exist_ok=True); sat[boy] = []
            for f in sorted(os.listdir(k)):
                i = Image.open(os.path.join(k, f)).convert("RGB"); g = f
                if boy == "ust" and i.size != olcu: i = i.crop((0, 0, *olcu)) if i.size[0] == olcu[0] else i.resize(olcu, Image.LANCZOS)
                if boy == "iphone-orta": i = i.resize(olcu, Image.LANCZOS)
                assert i.size == olcu, (boy, f, i.size); i.save(os.path.join(h, g), optimize=True); sat[boy].append(f"{l}/{boy}/{g}")
        with open(os.path.join(d, "metinler.txt"), "w", encoding="utf-8") as t:
            for a, (n, m) in M[l].items(): assert len(m) <= n, (a, len(m)); t.write(f"=== {a} ({len(m)}/{n}) ===\n{m}\n\n")
        img = lambda y, c: "".join(f'<img loading="lazy" class="{c}" src="{x}">' for x in sat[y])
        b.append(f'<section id="{l}"><h1>{ad}</h1><div class="r"><div><h2>Yeni film (28 sn, şimdilik sessiz: müziği birlikte seçeceğiz)</h2><video controls playsinline preload="auto" src="{l}/{v}#t=0.4"></video></div><div><h2>Önceki video (karşılaştırma)</h2><video controls playsinline preload="metadata" src="eski-video/eski-{l}.mp4#t=1.9"></video></div><div><h2>Sosyal medya için (mağazaya uygun değil)</h2><video controls playsinline preload="metadata" src="eski-video/sosyal-medya-{l}.mp4#t=1.2"></video></div></div><h2>iPhone</h2><div class="r">{img("iphone", "t")}</div><h2>iPad</h2><div class="r">{img("ipad", "p")}</div><h2>Apple Watch</h2><div class="r">{img("saat", "w")}</div><h2>Sayfanın üst görseli (iOS 27)</h2>{img("ust", "u")}<h2>Metinler</h2>' + "".join(f'<h3>{html.escape(a)} <small>{len(m)} / {n}</small></h3><pre>{html.escape(m)}</pre>' for a, (n, m) in M[l].items()) + "</section>")
    open(os.path.join(hedef, "ONIZLEME.html"), "w", encoding="utf-8").write('<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>AYK+ 1.3 mağaza paketi</title><style>body{margin:0;background:#fff;color:#111;font:16px/1.5 system-ui,sans-serif}nav{position:sticky;top:0;background:#fff;padding:12px 32px;border-bottom:1px solid #ddd;z-index:2}nav a{margin-right:20px;color:#0E7C72;font-weight:700}section{padding:8px 32px 48px}h1{font-size:40px;margin:24px 0 0}h2{font-size:22px;margin:36px 0 12px}.r{display:flex;gap:16px;overflow-x:auto;padding-bottom:12px}.t{height:680px;border-radius:26px}.p{height:620px;border-radius:18px}.w{height:260px;border-radius:52px}.u{width:min(1200px,100%);border-radius:18px}video{height:720px;border-radius:26px;background:#000}pre{white-space:pre-wrap;font:inherit;max-width:760px;background:#f5f5f3;padding:16px 20px;border-radius:12px}small{color:#666;font-weight:400}</style><nav><a href="#tr">Türkçe</a><a href="#en">English</a></nav>' + "".join(b) + "</html>"); print("paket:", hedef)
if __name__ == "__main__": main(sys.argv[1])
