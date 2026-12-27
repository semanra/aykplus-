// v47: İngilizce sözlük, ortak metinler (bildirim, pencere, depolama/yedek uyarıları, üst panel). Anahtar = Türkçe metin.
Object.assign(EN, {
  // ortak düğme ve pencere kelimeleri
  "Tamam": "OK", "Vazgeç": "Cancel", "Kaydet": "Save", "Geri al": "Undo", "Geri alındı": "Undone",
  "Değiştir": "Change", "Atla": "Skip", "Yedekle": "Back up", "Profil": "Profile",
  // bildirimler
  "Hata: {m}": "Error: {m}", "bilinmeyen": "unknown",
  // dinlenme sayacı
  "Dinlenme": "Rest", "Dinlenme • {ad}": "Rest • {ad}", "{ad} bitti!": "{ad}: done", "BİTTİ!": "DONE",
  // gün dönümü
  "Yeni gün! Su, takviye, öğün ve mobilite tikleri sıfırlandı.": "New day started. Water, supplement, meal and mobility ticks have been reset.",
  "Yeni güne geçilsin mi?": "Start a new day?",
  "Su, takviye, öğün ve mobilite tikleri sıfırlanır. Bugünün özeti Beslenme → Geçmiş'e kaydedilir.": "Water, supplement, meal and mobility ticks will be reset. Today's summary is saved in Nutrition → History.",
  "Yeni güne geç": "Start new day",
  // tema düğmesi, profil fotoğrafı
  "Koyu temaya geç": "Switch to dark theme", "Aydınlık temaya geç": "Switch to light theme",
  "Fotoğraf seç": "Choose photo", "Profil fotoğrafı güncellendi": "Profile photo updated",
  "Fotoğraf yüklenemedi": "Couldn't upload photo",
  "Bu fotoğraf açılamadı. Başka bir fotoğraf seçmeyi dene.": "This photo couldn't be opened. Try choosing a different one.",
  "Profil fotoğrafı kaldırıldı": "Profile photo removed",
  // depolama, kurtarma, yedek uyarıları
  "Bu verilerle devam ediliyor": "Continuing with this data",
  "Bu verilerle devam": "Continue with this data", "Yeniden dene": "Try again",
  "Veriler kaydedilemedi! Hemen yedek al.": "Your data couldn't be saved. Back it up now.",
  "Kayıt deposu açılamadı. Verilerin güvende; uygulamayı tamamen kapatıp yeniden aç. Bu açılışta yapılan değişiklikler kaydedilmez.": "Couldn't open the storage. Your data is safe: fully close the app and reopen it. Changes made in this session won't be saved.",
  "Kayıtlı veriler okunamadı. Okunamayan hâli saklandı: Profil → Yedekleme'den indirebilir veya geri yüklemeyi deneyebilirsin.": "Your saved data couldn't be read. The unreadable copy was kept: you can download it or try restoring it from Profile → Backup.",
  "Son yedeğin {n} gün önce. Verilerini korumak için yedekle.": {
    one: "Your last backup was {n} day ago. Back up to keep your data safe.",
    other: "Your last backup was {n} days ago. Back up to keep your data safe."
  },
  "Henüz hiç yedek almadın. Verilerin sadece bu telefonda.": "You haven't made a backup yet. Your data is only on this phone.",
  "Uyarıyı 3 gün gizle": "Hide reminder for 3 days",
  // besin veritabanı sağlığı
  "Besin veritabanı yüklenemedi. Uygulamayı tamamen kapatıp yeniden aç.": "Couldn't load the food database. Fully close the app and reopen it.",
  "{n} besin veritabanında bulunamadı; \"⚠\" işaretliler son kayıtlı değerleriyle hesaplanıyor.": {
    one: "{n} food wasn't found in the database; items marked \"⚠\" use their last saved values.",
    other: "{n} foods weren't found in the database; items marked \"⚠\" use their last saved values."
  },
  "Bulunamayan besin": "Missing food",
});

// v97: simge kısayolları
Object.assign(EN, {
  "Antrenmanı başlat": "Start workout", "Su ekle": "Add water",
  "250 ml su eklendi. Bugün {n} L": "250 ml of water added. Today: {n} L",
});
// v100: uygulamada ara
Object.assign(EN, {
  "Uygulamada ara": "Search the app", "Aramayı temizle": "Clear search", "Sık arananlar": "Popular searches", "Besin, hareket ve ayar adı da yazabilirsin.": "You can also type a food, exercise or setting.",
  "Özellikler": "Features", "Ayarlar": "Settings", "Hareketlerde tümünü gör": "See all in Exercises", "Besinlerde tümünü gör": "See all in Foods",
  "“{q}” bulunamadı": "No results for “{q}”", "Daha kısa yaz ya da kendin ekle.": "Try a shorter word or add it yourself.",
  "Besin olarak ekle": "Add as a food", "Adı hazır gelir, değerlerini yazarsın": "The name is filled in; you add the values", "Hareket olarak ekle": "Add as an exercise", "Programına kendi hareketini ekle": "Add your own exercise to your program", "Paketli bir ürün arıyorsan": "If it's a packaged product",
  "Etiketten besin ekle": "Add food from a label", "Kendi besinini ekle": "Add your own food", "Beslenme geçmişi": "Food history", "Antrenmanı başlat": "Start workout", "Plaka hesabı": "Plate calculator",
  "Programı düzenle": "Edit program", "Hareketler ve kas haritası": "Exercises and muscle map", "Paylaşım kartı": "Share card", "Esneme rutinleri": "Stretch routines", "Yeni esneme rutini": "New stretch routine",
  "Kilo grafiği ve tartı": "Weight chart and weigh-ins", "Güç grafikleri": "Strength charts", "Aylık ve yıllık özet": "Monthly and yearly recap", "Yedek al": "Back up", "Yedekten geri yükle": "Restore from backup",
  "Tabloya aktar (CSV)": "Export to a spreadsheet (CSV)", "Su hatırlatması": "Water reminder", "Antrenman hatırlatması": "Workout reminder", "Karanlık tema": "Dark theme", "Günlük kalori ve makro hedefim": "My daily calorie and macro goal", "Uygulamanın dili": "App language",
  "Bu hesap bir hareketin kilosuyla açılır. Önce programına kilolu bir hareket ekle.": "This opens with an exercise's weight. Add a weighted exercise to your program first.",
  "Kart, kaydedilmiş bir antrenmandan hazırlanır. İlk antrenmanını bitirince burada olur.": "The card is made from a saved workout. It will be here after you finish your first one."
});
