# AYK+ • İkinci tur

**Teşhis.** MPFB kas ayarı zaten 1,0. Önceki heykel işlemi göğüs derinliğini %11,1’e, dış kolu %5,5’e kadar azaltıyor, deltoidi yalnız yana biçimlendiriyordu. Önden omuz genişliğini başın tepesinden aşağıya doğru toplam boyun %47’sinde ölçülen kalça genişliğine böldüm. Şablonda 618/428 ≈ **1,44**, önceki modelde 200/116 ≈ **1,72**, yeni modelde 174/116 = **1,50**.

**Biçim.** `heykel.py` deltoidin üç başını, pektoral çıkıntıyı, trapez eğimini ve sırtın V hattını yeniden şekillendiriyor. Bel, kalça ve bacaklar korundu. `yuzey_disa.py` lifleri hacim değişikliğinden önce örnekliyor. `lif.py` ense liflerini başa yaklaşırken yumuşatıyor.

**Hareket.** Koltuk altı ve omuz ağırlıkları düzeltildi. `duzeltici.py` kol açısıyla çalışan üçer şekil anahtarı kuruyor. Kemik adları ve konumları aynı. Alt bölümleme ile kabartma Armature’dan önce. `sema_malzeme.py` yakın çekimleri ve `squat.py` eğrisinin 42. karesini üretiyor.

**Kontrol.** `omuz_test.py` iki omzu temel ağda 84 squat karesinde, render ayrıntısında 0, 18, 24, 30, 34, 37 ve 42. karelerde taradı. Kollar düz öndeyken de iki ağ sınandı. Kesişme saptanmadı. Tam animasyon render edilmedi.

**Kalan farklar.** Omuz/kalça oranı şablonun biraz üzerinde. Baş ayrı bir ağ olduğu için yakın profilde kulak altındaki birleşim hâlâ seçiliyor.

**Üretim.** `.\scripts\animasyon\uret.ps1` sahneyi ve görselleri yeniler. `karsilastir.ps1` beş figürü 860 piksel boya eşitler. Sahne `build/animasyon/sema/ayk.blend` içinde.

