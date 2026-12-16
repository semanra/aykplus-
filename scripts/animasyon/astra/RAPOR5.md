# AYK+ · 5. tur · Heykel hacmi ve kas ayrıntısı

[Çapraz video](squat_capraz.mp4) · [Yan video](squat_yan.mp4) · [Heykel ve Gemini karşılaştırması](heykel_karsilastirma.png) · [Siluetler](silu_karsilastirma.png)

## Hacim ve yüzey

TRELLIS ağını 1858 mm boya ölçekleyip tabana ve orta çizgiye hizaladım. Eşleme kopyasında omuz, dirsek ve bilek merkezlerini A duruşuna uyarladım. Gövde, deltoid, göğüs, kalça, uyluk, baldır, üst kol ve ön kolda en yakın yüzey farklarını ağ komşuluğunda yumuşattım. Ters iskelet dönüşümüyle taban ağa işledim. Kemikleri, iskelet ağırlıklarını, maske başı, elleri ve ayakları korudum. Omurganın iki yanındaki 6 cm’lik bölgede sağlam kesitleri ortalayıp sırt referansına göre hafif bir oluk bıraktım.

Üç Gemini görünüşünde yüksek geçiren filtre ve kenar analiziyle kas sınırlarını, gradyan tensörüyle lif yönlerini çıkardım. Işık değişimini eğim olarak bütünleştirdim. Görünüşleri UV üzerinde yumuşakça harmanladım. Kas kümeleri ve oluklar 1536² yer değiştirme, ince lifler 3072² teğet uzayı normal haritasıyla işlendi. Ayak sırtına tendon ayrımı ekledim. Mat gri albedo tekdüze. 13 grubun turkuaz nabzı ayrı çalışıyor.

## Ölçümler

| Siluet IoU | Önceki teslim | 5. tur | Fark |
|---|---:|---:|---:|
| Ön | %93,21 | %92,82 | −0,39 puan |
| Arka | %93,24 | %92,23 | −1,01 puan |
| Yan | %95,96 | %95,55 | −0,41 puan |

Üçüncü turun anatomi siluetleri kullanıldı. Bağımsız 3. tur IoU kaydı bulunmadığı için farkları [4. tur raporundaki](../onceki_sonuc/RAPOR.md) değerlerden hesapladım. Bu karşılaştırmada üç düşüş de 1,5 puanın altında. [45 bant ölçümünün](olcum.csv) 28’inde hata %3’ün altında. En büyük farklar yandan üst kol (+%14,95), dirsek (+%12,47) ve deltoidde (+%10,79).

## Bükülme ve video

[Çapraz](kontak_capraz.png) ve [yan](kontak_yan.png) kontaklarda özellikle 39–46. kareleri inceledim. Diz arkası, kasık ve koltuk altında ayrıntıyı azalttım. Mevcut temas düzeltmesiyle diz ve bacak hacmini destekledim, iki elin parmaklarını hafifçe gevşettim. Dipte kollar simetrik olarak öne uzanıyor, avuçlar aşağı ve içe bakıyor. Video çözünürlüğündeki ağda 84 kare boyunca komşu olmayan üçgenler arasında kesişim bulunmadı.

**Dipte bacak genişliği** · İki bacağın ortalamasını bükülme düzlemine dik yönde ölçtüm. Uyluk kesiti kemiğin ortasından, baldır kesiti dizden ayak bileğine giden yolun %36’sından alındı.

| Kare ve tur | Uyluk | Diz | Baldır |
|---|---:|---:|---:|
| 39 · 4. tur | 110,7 mm | 72,4 mm | 80,9 mm |
| 39 · 5. tur | 131,1 mm | 84,6 mm | 100,3 mm |
| 46 · 4. tur | 109,7 mm | 71,5 mm | 80,2 mm |
| 46 · 5. tur | 130,6 mm | 83,8 mm | 100,0 mm |

Dördüncü turun squat eğrisi, ayak teması, ışığı ve sabit 35° ve 90° kameraları korundu. [84 karelik hareket ölçümü](hareket_olcum.csv) önceki teslimle aynı. Diz aralığı 415,06–559,44 mm, en büyük iz sapması 0,00673 mm, taban kayması 0,01049 mm, kemik uzunluğu hatası 0,01641 mm. Ayaklar 18° dışa dönük. Dipte gövde eğimi 41,10°, diz bükülmesi 116,75°.

Hazır 13 dosya korundu. Kontaklarla aynı kayıtlı 5. tur sahnesinden tek Blender örneğinde 42’şer karelik bölümler halinde 168 PNG yazdım. Render kapandıktan sonra boş bir oturumda yerleşik FFmpeg ile iki sessiz H.264 yuv420p video kodladım. Her biri 720 × 720, 24 fps, 84 kare ve 3,5 saniye. İki videoyu yeniden açıp tüm kareleri doğruladım. İlk ve son kareler piksel düzeyinde eşleşiyor. Ayakta figür kadraj yüksekliğinin çaprazda %81,4’ünü, yanda %82,6’sını kaplıyor.

**Kalan farklar.** Gemini’ye göre özellikle iç uylukta ve arka baldırda lifler daha yumuşak. Bükülme sırasında iç uyluk ayrıntısı azalıyor. Baş ve el biçimi önceki figürün oranlarını koruyor. Yakın profilde kulak arkasındaki hafif ton geçişi sürüyor.
