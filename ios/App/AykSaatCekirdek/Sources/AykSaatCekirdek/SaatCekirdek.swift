import Foundation

// Saatin bütün kuralları (docs/PLAN-watch.md §3–4). Ekran, titreşim, ağ ve dosya bilmez: işlem + an → yeni durum + yapılacaklar.
// Çağıran sırayla: (1) durumu diske yazar, (2) titretir, (3) kuyruğu gönderir. Disk yazılamazsa set yapılmış sayılmaz.
//  • Asıl kayıt telefondadır; saat "şu set şu değerle, şu anda yapıldı" der ve telefon "kayda geçti" diyene kadar kuyrukta tutar.
//  • Ekranda görünen = telefonun planı + saatin kendi yaptıkları; ✓'de ve değerde zamanı yeni olan geçerlidir. Bu yüzden geç gelen
//    eski plan bir seti geri alamaz.

/// Telefona giden işlem. Alan adları src/app/62-saat.js ile birebir aynıdır.
struct SaatIslem: Codable, Equatable {
    var n: Int64
    var k: String               // start | set | add | skip | effort | rest | finish | leave | buzz | health | mob (esneme: s hareketin, x rutinin kimliği)
    var ep: String
    var sid: String
    var day: String
    var dn: String
    var st: Double
    var at: Double
    var s: String?
    var x: String?
    var ex: String?
    var kd: String?
    var tp: String?
    var kg: Double?
    var reps: Double?
    var sec: Double?
    var min: Double?
    var z: Int?
    var d: Int?                 // buzz: 0 = saat artık haber veremez, telefon devralır
    var vt: Double?
    var ok: Double?             // kullanıcı kiloyu değiştirdiyse eski kilo (telefonda da sonraki setlere geçer)
    var e: Int?
    var ends: Double?
    var vb: Int?                // 1 = bu dinlenmenin sonunda saat titreyecek, telefon susar
    var iz: Int?                // health: 0 = saatte Apple Sağlık izni kapalı
    var ma: Double?             // geri alma (d = 0): hangi işaret; telefonda sonradan konan ✓ kalkmaz
    var list: [Yapilan]?

    struct Yapilan: Codable, Equatable {
        var s: String, x: String, ex: String, kd: String, at: Double, vt: Double
        var tp: String?, kg: Double?, reps: Double?, sec: Double?, min: Double?, z: Int?, e: Int?
    }
}

/// Saatte bir sete yapılanlar
struct SaatKayit: Codable, Equatable {
    var d: Int?
    var at: Double = 0
    var vt: Double = 0          // 0 = değere dokunulmadı
    var gor: Double?            // dokunulmadan işaretlendiyse: değerin görüldüğü planın anı
    var kg: Double?
    var reps: Double?
    var sec: Double?
    var min: Double?
    var z: Int?
    var e: Int?
    var atla: Bool?
    var ma: Double?             // geri alındıysa: kaldırılan işaretin anı
}

struct SaatOturum: Codable, Equatable {
    struct Ek: Codable, Equatable { var x: String; var set: SaatSet }
    var sid: String
    var gun: String
    var dn: String
    var st: Double
    var kayit: [String: SaatKayit] = [:]
    var ek: [Ek] = []           // saatte eklenen setler
    var kal: String?            // listeden seçilen hareket
    var bitis: Double = 0       // dinlenmenin bitişi, 0 = dinlenme yok
    var dinBas: Double = 0
    var son: String?            // "Yaptın 80 × 8" satırındaki set
    var kilit: Double = 0       // bu ana kadar "Tamamla" sayılmaz (üst üste basma)
    var sonAt: Double = 0       // son işlemin anı
    var soz: Double?            // telefona "sonunda ben haber vereceğim" denen dinlenmenin bitişi
    var kesildi: Bool?          // Sağlık oturumunu başka uygulama kesti: ondan geri alınmaya çalışılmaz
    var sayac: Sayac?           // süren süreli set veya kardiyo; uygulama kapanıp açılsa da sürer

    /// bas = saymanın başladığı an (süreli sette hazırlıktan sonra, yani başta ileridedir)
    struct Sayac: Codable, Equatable { var s: String; var bas: Double }
}

// Saatin diskteki kaydı. Buraya, SaatPlan'a ve içlerindekilere sonradan eklenen her alan İSTEĞE BAĞLI (?) olur:
// zorunlu alan eski kaydı okunmaz yapar, gönderilmemiş setler kaybolur.
struct SaatDurum: Codable, Equatable {
    var w: String               // saatin kimliği
    var n: Int64 = 0            // verilen son sıra numarası; hiç geri gitmez
    var plan: SaatPlan?
    var kuyruk: [SaatIslem] = []
    var oturum: SaatOturum?
    var biten: [String] = []    // saatte bitirilen antrenmanlar
    var birakilan: SaatOturum?  // "bırak" denen antrenman: aynı güne dönülürse kaldığı yerden sürer
    var esneme: SaatEsneme?     // süren esneme (v100); antrenmanla aynı anda olmaz
    var saglik: Bool?           // antrenman Apple Sağlık'a yazılsın mı; yok = sorulmadı. Asıl kayıt telefonda (plan.hw)
}

enum SaatTitresim: Equatable { case tamam, dugme, siradaki, hata, taraf, basla }     // taraf: esnemede taraf değişti (bakmadan anlaşılsın) · basla: sayım başladı
enum SaatYapilacak: Equatable {
    case kaydet
    case titret(SaatTitresim)
    case gonder
    case dinlenme(bitis: Double)        // 0 = sayacı ve kurulu bildirimi kaldır
    case telefondaBitti
    case esnemeBitti(SaatEsnemeOzeti)
}
struct SaatEsnemeOzeti: Equatable { var ad: String; var hareket: Int; var dakika: Int; var hepsi: Bool; var hafta: Int?; var seri: Int? }
struct SaatDeger: Equatable { var kg: Double?; var reps: Double?; var sec: Double?; var min: Double? }

struct SaatCekirdek {
    private(set) var durum: SaatDurum
    var titrer = false          // dinlenme bitince saat haber verebilecek mi (kaydedilmez; her işlemden önce SaatModel yazar)
    static let basmaArasi: Double = 3000, kisaAra: Double = 1000, enUzun: Double = 5 * 3_600_000

    init(_ durum: SaatDurum) { self.durum = durum }
    static func kimlik(_ uzunluk: Int = 10) -> String { String((0..<uzunluk).map { _ in "abcdefghijklmnopqrstuvwxyz0123456789".randomElement() ?? "a" }) }

    // MARK: Görünüm

    /// Planın gününe saatte yapılanlar işlenmiş hâli
    func hareketler() -> [SaatHareket] {
        guard let o = durum.oturum, let gun = durum.plan?.gun(o.gun) else { return [] }
        // telefondaki ✓'ler yalnız aynı antrenmanınsa geçerlidir (unutulmuş eski antrenmanın ✓'leri değil)
        let ayni = durum.plan?.open.map { $0.day == o.gun && $0.ayni(o.sid) } ?? false
        return gun.ex.map { h in
            var h = h
            for e in o.ek where e.x == h.x && !h.sets.contains(where: { $0.s == e.set.s }) {
                let yer = e.set.tp == "w" ? (h.sets.lastIndex(where: { $0.tp == "w" }).map { $0 + 1 } ?? 0) : h.sets.count
                h.sets.insert(e.set, at: yer)
            }
            h.sets = h.sets.map { s in
                var s = s
                if !ayni { s.d = 0; s.at = nil; s.vt = nil }      // telefondaki BAŞKA antrenmanın işareti ve değeri buraya karışmaz
                guard let k = o.kayit[s.s] else { return s }
                // geri alma yalnız gördüğü işareti kaldırır: telefonda ondan sonra konan ✓ görünür
                if let d = k.d, d == 1 ? k.at >= (s.at ?? 0) : (s.at ?? 0) <= (k.ma ?? k.at) { s.d = d; s.at = k.at }
                if k.vt > 0 ? k.vt >= (s.vt ?? 0) : (!ayni && k.d == 1) {
                    s.kg = k.kg ?? s.kg; s.reps = k.reps ?? s.reps; s.sec = k.sec ?? s.sec; s.min = k.min ?? s.min; s.z = k.z; s.vt = k.vt > 0 ? k.vt : k.gor
                }
                return s
            }
            return h
        }
    }
    /// Atlanan setler sırada "yapılmış" gibi geçilir
    private func sira() -> [SaatHareket] {
        guard let o = durum.oturum else { return [] }
        return hareketler().map { h in
            var h = h
            h.sets = h.sets.map { s in var s = s; if o.kayit[s.s]?.atla == true { s.d = 1 }; return s }
            return h
        }
    }
    func siradaki() -> SaatSira.Yer? { SaatSira.siradaki(sira(), kal: durum.oturum?.kal) }
    /// Yapılan ve toplam çalışma seti (ısınma sayılmaz)
    func sayim() -> (yapilan: Int, toplam: Int) {
        hareketler().reduce(into: (0, 0)) { t, h in let c = SaatSira.calisma(h); t.0 += c.filter { $0.d == 1 }.count; t.1 += c.count }
    }
    func tonaj() -> Double {
        hareketler().filter { $0.kd == "weight" }.flatMap { SaatSira.calisma($0) }.filter { $0.d == 1 }.reduce(0) { $0 + ($1.kg ?? 0) * ($1.reps ?? 0) }
    }
    /// Telefonun henüz kayda geçirmediği işlem sayısı ("18 set telefonu bekliyor")
    var bekleyenSet: Int { Set(durum.kuyruk.compactMap { $0.k == "set" && $0.d == 1 ? $0.s : nil }).count }

    /// Kiloya dokunulmadıysa hareketin ilk çalışma setinden önce koçun önerisi ("82,5 dene")
    func oneri() -> SaatHareket.Oneri? {
        guard let y = siradaki() else { return nil }
        let h = hareketler()[y.e], s = h.sets[y.s]
        guard let g = h.sg, !SaatSira.isinma(h, s), s.tp != "d", !SaatSira.calisma(h).contains(where: { $0.d == 1 }),
              durum.oturum?.kayit[s.s]?.vt ?? 0 == 0, abs((s.kg ?? 0) - g.kg) > 0.01 else { return nil }
        return g
    }
    /// Zorluk sorulacak set: son yapılan set, hareketinin son çalışma setiyse ve cevap verilmediyse
    func zorlukSorusu() -> String? {
        guard let o = durum.oturum, let son = o.son, let b = bul(son), b.h.kd == "weight", b.s.d == 1, !SaatSira.isinma(b.h, b.s),
              b.s.tp != "f", o.kayit[son]?.e == nil, !SaatSira.calisma(b.h).contains(where: { $0.d != 1 && o.kayit[$0.s]?.atla != true }) else { return nil }
        return son
    }
    /// Bu antrenmanda kırılan rekorlar; kural telefondakiyle aynı (woPr): geçmişteki en iyi 1 tekrar tahminini geçen set
    func rekorlar() -> [(h: SaatHareket, s: SaatSet)] {
        hareketler().compactMap { h in
            guard h.kd == "weight", var enIyi = h.e1 else { return nil }
            var son: SaatSet?
            for s in SaatSira.calisma(h) where s.d == 1 {
                let v = Self.tekTekrar(s.kg ?? 0, s.reps ?? 0)
                if v > enIyi + 0.01 { son = s; enIyi = v }
            }
            return son.map { (h, $0) }
        }
    }
    static func tekTekrar(_ kg: Double, _ tekrar: Double) -> Double {
        kg <= 0 || tekrar <= 0 ? 0 : tekrar == 1 ? kg : kg * (1 + tekrar / 30)
    }
    /// Antrenmanın dakikası. Son setten çok sonra bitirildiyse son sete kadar (telefonda: workoutEndTs)
    func dakika(an: Double) -> Double {
        guard let o = durum.oturum else { return 0 }
        return Swift.max(0, (bitisAni(an: an) - o.st) / 60_000)
    }
    /// Son yapılan setin anı (ısınma dahil); set yoksa nil
    var sonSet: Double? { hareketler().flatMap { $0.sets }.compactMap { $0.d == 1 ? $0.at : nil }.max() }
    /// Antrenman şimdi biterse bitiş anı: son setten çok sonraysa son set
    func bitisAni(an: Double) -> Double {
        guard let o = durum.oturum else { return an }
        let yapilan = hareketler().flatMap { h in h.sets.filter { $0.d == 1 }.map { (h.kd, $0) } }
        let son = yapilan.compactMap { $0.1.at }.max() ?? 0
        let kardiyo: Double = yapilan.filter { $0.0 == "cardio" }.reduce(0) { $0 + ($1.1.min ?? 0) }
        let bekle: Double = (20 + kardiyo) * 60_000
        return son > o.st && an - son > bekle ? son : an
    }
    /// Apple Sağlık'taki antrenman türü: kuvvet veya karışık gün "strength", hepsi karınsa "core", yalnız kardiyoysa hareketin türü (birden çoksa "mixed")
    func saglikTuru() -> String {
        let hs = hareketler(), kardiyo = Set(hs.filter { $0.kd == "cardio" }.map { $0.tu ?? "mixed" }), kuvvet = hs.filter { $0.kd != "cardio" }
        if kuvvet.isEmpty { return kardiyo.count == 1 ? kardiyo.first ?? "mixed" : kardiyo.isEmpty ? "strength" : "mixed" }
        return kardiyo.isEmpty && kuvvet.allSatisfy { $0.tu == "core" } ? "core" : "strength"
    }
    func kardiyoDakikasi() -> Double {
        hareketler().filter { $0.kd == "cardio" }.flatMap { $0.sets }.filter { $0.d == 1 }.reduce(0) { $0 + ($1.min ?? 0) }
    }
    /// Çalışan sayaç; yalnız sıradaki set hâlâ aynıysa geçerlidir
    var sayac: SaatOturum.Sayac? {
        guard let c = durum.oturum?.sayac, let y = siradaki(), hareketler()[y.e].sets[y.s].s == c.s else { return nil }
        return c
    }

    func bul(_ kimlik: String) -> (h: SaatHareket, s: SaatSet)? {
        for h in hareketler() { if let s = h.sets.first(where: { $0.s == kimlik }) { return (h, s) } }
        return nil
    }

    /// Ana ekranın önerdiği gün. Saatte biten antrenman telefona ulaşmadıysa plan hâlâ o günü söyler: telefondaki gibi bir sonrakine geçilir.
    var siradakiGun: SaatGun? {
        guard let p = durum.plan else { return nil }
        if let son = durum.kuyruk.last(where: { $0.k == "finish" }), let i = p.days.firstIndex(where: { $0.id == son.day }) { return p.days[(i + 1) % p.days.count] }
        return p.gun(p.next ?? "") ?? p.days.first
    }

    // MARK: Antrenman

    /// Telefonda aynı gün süren antrenman varsa ona katılır, yoksa yeni başlatır
    mutating func basla(_ gunId: String, an: Double) -> [SaatYapilacak] {
        guard durum.oturum == nil, durum.esneme == nil, let plan = durum.plan, let gun = plan.gun(gunId) else { return [] }
        // bırakılan antrenmana dönüş: telefon henüz işlememiş olabilir, saat kendi yaptığını (ve geri aldığını) unutmaz
        if var b = durum.birakilan, b.gun == gunId, abs(an - b.st) < Self.enUzun, !plan.bitti(b.sid), !durum.biten.contains(b.sid) {
            if let a = plan.open, a.day == gunId, a.ayni(b.sid) { b.sid = a.sid; b.st = Swift.min(b.st, a.st) }
            b.bitis = 0; b.dinBas = 0; b.son = nil; b.kal = nil; b.kilit = 0
            durum.oturum = b
            durum.birakilan = nil
            return [.kaydet, .titret(.dugme), .dinlenme(bitis: 0)]
        }
        durum.birakilan = nil
        if let a = plan.open, a.day == gunId, abs(an - a.st) < Self.enUzun, !durum.biten.contains(a.sid) {
            var o = SaatOturum(sid: a.sid, gun: gun.id, dn: gun.dn, st: a.st)
            if let b = a.ends, b > an { o.bitis = b; o.dinBas = an }
            durum.oturum = o
            return [.kaydet, .dinlenme(bitis: o.bitis)]
        }
        durum.oturum = SaatOturum(sid: Self.kimlik(), gun: gun.id, dn: gun.dn, st: an)
        ekle("start", an)
        return [.kaydet, .titret(.dugme), .gonder]
    }

    /// Sıradaki seti tamamlar. olculen: süreli sette sn, kardiyoda dk
    mutating func tamamla(an: Double, olculen: Double? = nil) -> [SaatYapilacak] {
        guard let o = durum.oturum, an >= o.kilit, let y = siradaki() else { return [] }
        let h = hareketler()[y.e], s = h.sets[y.s]
        if let olculen {
            var d = SaatDeger()
            if h.kd == "time" { d.sec = olculen.rounded() } else if h.kd == "cardio" { d.min = (olculen * 10).rounded() / 10 }
            yazDeger(s.s, d, an)
        }
        isaretle(s.s, 1, an)
        durum.oturum?.sayac = nil
        let dinlenme = SaatSira.dinlenme(sira(), y)
        durum.oturum?.bitis = dinlenme > 0 ? an + dinlenme * 1000 : 0
        durum.oturum?.dinBas = dinlenme > 0 ? an : 0
        durum.oturum?.son = s.s
        durum.oturum?.kilit = an + Self.basmaArasi
        ekleSet(s.s, an, d: 1, bitis: durum.oturum?.bitis ?? 0)
        return [.kaydet, .titret(dinlenme > 0 ? .tamam : .siradaki), .gonder, .dinlenme(bitis: durum.oturum?.bitis ?? 0)]
    }

    // MARK: Süreli set ve kardiyo

    static let hazirlik: Double = 5000
    /// Süreli sette 5 sn hazırlık, sonra sayar; kardiyo hemen sayar
    mutating func sayacBaslat(an: Double) -> [SaatYapilacak] {
        guard let o = durum.oturum, an >= o.kilit, let y = siradaki() else { return [] }
        let h = hareketler()[y.e]
        guard h.kd == "time" || h.kd == "cardio" else { return [] }
        let bas = h.kd == "time" ? an + Self.hazirlik : an
        durum.oturum?.sayac = .init(s: h.sets[y.s].s, bas: bas)
        durum.oturum?.bitis = 0
        durum.oturum?.kilit = bas + Self.basmaArasi / (h.kd == "time" ? 3 : 1)     // "Başlat" ile "Bitti" aynı yerde: üst üste basma sayılmaz
        return [.kaydet, .titret(.dugme), .dinlenme(bitis: 0)]
    }
    mutating func sayacBirak() -> [SaatYapilacak] {
        guard durum.oturum?.sayac != nil else { return [] }
        durum.oturum?.sayac = nil
        durum.oturum?.kilit = 0
        return [.kaydet, .titret(.dugme)]
    }
    /// Seti ölçülen süreyle tamamlar
    mutating func sayacBitir(an: Double) -> [SaatYapilacak] {
        guard let c = sayac, an > c.bas, let y = siradaki() else { return [] }
        let kardiyo = hareketler()[y.e].kd == "cardio"
        return tamamla(an: an, olculen: kardiyo ? Swift.max(0.1, (an - c.bas) / 60_000) : Swift.max(1, (an - c.bas) / 1000))
    }

    mutating func geriAl(_ set: String, an: Double) -> [SaatYapilacak] {
        guard let b = bul(set), b.s.d == 1 else { return [] }
        isaretle(set, 0, an)
        durum.oturum?.kayit[set]?.ma = b.s.at
        durum.oturum?.sayac = nil
        durum.oturum?.bitis = 0
        durum.oturum?.son = nil
        durum.oturum?.kilit = an + Self.kisaAra
        ekleSet(set, an, d: 0, bitis: 0, ma: b.s.at)
        return [.kaydet, .titret(.dugme), .gonder, .dinlenme(bitis: 0)]
    }

    /// Değer değiştirme ve yapılan seti düzeltme. Yeni kilo, aynı eski kilodaki sonraki aynı tür setlere geçer. Sayaç sürer.
    mutating func degistir(_ set: String, _ yeni: SaatDeger, an: Double) -> [SaatYapilacak] {
        guard let b = bul(set) else { return [] }
        var d = yeni
        d.kg = d.kg.map { Swift.min(9999, Swift.max(0, $0)) }
        d.reps = d.reps.map { Swift.min(9999, Swift.max(0, $0.rounded())) }
        d.sec = d.sec.map { Swift.min(36000, Swift.max(0, $0.rounded())) }
        d.min = d.min.map { Swift.min(1000, Swift.max(0, $0)) }
        let eskiKg = b.s.kg ?? 0, kgDegisti = b.h.kd == "weight" && d.kg != nil && d.kg != b.s.kg
        guard kgDegisti || (d.reps ?? b.s.reps) != b.s.reps || (d.sec ?? b.s.sec) != b.s.sec || (d.min ?? b.s.min) != b.s.min else { return [] }
        yazDeger(set, d, an)
        if kgDegisti, let i = b.h.sets.firstIndex(where: { $0.s == set }) {
            let tur = { (s: SaatSet) -> String? in s.tp == "w" || s.tp == "d" ? s.tp : nil }
            for s in b.h.sets[(i + 1)...] where s.d != 1 && tur(s) == tur(b.s) && (s.kg ?? 0) == eskiKg {
                // taşınan değer kullanıcının yazdığı değer değildir: telefonda o sete yazılmış, saatin henüz görmediği değer kazansın
                yazDeger(s.s, SaatDeger(kg: d.kg), Swift.max(s.vt ?? 0, durum.plan?.at ?? an))
            }
        }
        ekleSet(set, an, d: nil, bitis: nil, eski: kgDegisti ? eskiKg : nil)
        return [.kaydet, .gonder]
    }

    mutating func setEkle(_ hareket: String, isinma: Bool, an: Double) -> [SaatYapilacak] {
        guard let h = hareketler().first(where: { $0.x == hareket }), !isinma || h.kd == "weight" else { return [] }
        let kaynak = isinma ? h.sets.last(where: { $0.tp == "w" }) : h.sets.last
        var s = SaatSet(s: Self.kimlik())
        s.tp = isinma ? "w" : nil
        switch h.kd {
        case "time": s.sec = kaynak?.sec ?? 45
        case "cardio": s.min = kaynak?.min ?? 10
        default: s.kg = kaynak?.kg ?? SaatYazi(lb: durum.plan?.lb == true).isinmaKilosu(h); s.reps = kaynak?.reps ?? 10
        }
        durum.oturum?.ek.append(.init(x: hareket, set: s))
        ekle("add", an) { $0.s = s.s; $0.x = hareket; $0.ex = h.ex; $0.kd = h.kd; $0.tp = s.tp; $0.kg = s.kg; $0.reps = s.reps; $0.sec = s.sec; $0.min = s.min }
        return [.kaydet, .titret(.dugme), .gonder]
    }

    mutating func atla(_ set: String, an: Double) -> [SaatYapilacak] {
        guard let b = bul(set), b.s.d != 1 else { return [] }
        durum.oturum?.kayit[set, default: SaatKayit()].atla = true
        durum.oturum?.sayac = nil
        ekle("skip", an) { $0.s = set; $0.x = b.h.x; $0.ex = b.h.ex; $0.kd = b.h.kd }
        return [.kaydet, .titret(.dugme), .gonder]
    }
    /// Hareketin kalan bütün ısınma setlerini atlar
    mutating func isinmayiGec(_ hareket: String, an: Double) -> [SaatYapilacak] {
        guard let h = hareketler().first(where: { $0.x == hareket }) else { return [] }
        let kalan = h.sets.filter { SaatSira.isinma(h, $0) && $0.d != 1 && durum.oturum?.kayit[$0.s]?.atla != true }
        return kalan.reduce([]) { son, s in let y = atla(s.s, an: an); return y.isEmpty ? son : y }
    }
    /// Alet dolu: bu hareket bitene kadar burada kalınır, sonra programdaki ilk eksiğe dönülür. Atlanmış setleri de geri açar.
    /// atlananiAc = false: yalnız yeni eklenen sete geçilir, bilerek atlanmış ısınma geri gelmez.
    mutating func gec(_ hareket: String, an: Double, atlananiAc: Bool = true) -> [SaatYapilacak] {
        guard let h = hareketler().first(where: { $0.x == hareket }) else { return [] }
        if atlananiAc { for s in h.sets { durum.oturum?.kayit[s.s]?.atla = nil } }
        durum.oturum?.sayac = nil
        durum.oturum?.kal = hareket
        durum.oturum?.sonAt = an        // kullanıcının işlemidir: uzun kardiyodan geçince "20 dakikadır işlem yok" sayılmasın
        return [.kaydet]
    }
    mutating func zorluk(_ set: String, _ e: Int, an: Double) -> [SaatYapilacak] {
        guard (1...4).contains(e), let b = bul(set), b.s.d == 1 else { return [] }
        durum.oturum?.kayit[set, default: SaatKayit()].e = e
        ekle("effort", an) { $0.s = set; $0.x = b.h.x; $0.ex = b.h.ex; $0.kd = b.h.kd; $0.e = e }
        return [.kaydet, .titret(.dugme), .gonder]
    }

    // MARK: Dinlenme

    mutating func dinlenmeUzat(an: Double, sn: Double = 15) -> [SaatYapilacak] {
        guard let o = durum.oturum, o.bitis > an else { return [] }
        let b = o.bitis + sn * 1000
        durum.oturum?.bitis = b
        ekle("rest", an) { $0.ends = b }
        return [.kaydet, .titret(.dugme), .gonder, .dinlenme(bitis: b)]
    }
    mutating func dinlenmeAtla(an: Double) -> [SaatYapilacak] {
        guard let o = durum.oturum, o.bitis > 0 else { return [] }
        durum.oturum?.bitis = 0
        durum.oturum?.kilit = an + Self.kisaAra
        ekle("rest", an) { $0.ends = 0 }
        return [.kaydet, .titret(.dugme), .gonder, .dinlenme(bitis: 0)]
    }

    /// Süren dinlenmenin sonunda kim haber verecek: saat üstlenir ya da verdiği sözü tutamayacaksa telefona geri verir.
    /// Telefon sözü duymazsa kendi bildirimi durur: en kötü ikisi de haber verir, hiçbiri susmaz.
    mutating func haberEsitle(an: Double) -> [SaatYapilacak] {
        guard let o = durum.oturum, o.bitis > an else { return [] }
        if titrer {
            guard o.soz != o.bitis else { return [] }
            ekle("buzz", an) { $0.ends = o.bitis }
        } else {
            guard o.soz == o.bitis else { return [] }
            ekle("buzz", an) { $0.d = 0 }
            durum.oturum?.soz = nil
        }
        durum.oturum?.sonAt = o.sonAt       // kullanıcının işlemi değil
        return [.kaydet, .gonder]
    }

    // MARK: Apple Sağlık (yalnız ayar; ölçülen hiçbir sayı buraya girmez)

    mutating func saglikSec(_ evet: Bool, an: Double) -> [SaatYapilacak] {
        guard durum.oturum != nil else { return [] }
        durum.saglik = evet
        ekle("health", an) { $0.d = evet ? 1 : 0 }
        return [.kaydet, .titret(.dugme), .gonder]
    }
    /// Saatteki izin telefonun bildiğinden farklıysa söylenir ki Profil'deki anahtar boşuna açık görünmesin
    mutating func izinBildir(_ acik: Bool, an: Double) -> [SaatYapilacak] {
        let bilinen = durum.kuyruk.last(where: { $0.k == "health" && $0.iz != nil })?.iz ?? durum.plan?.hp ?? 1
        guard let o = durum.oturum, durum.saglik == true, bilinen != (acik ? 1 : 0) else { return [] }
        ekle("health", an) { $0.d = 1; $0.iz = acik ? 1 : 0 }
        durum.oturum?.sonAt = o.sonAt       // kullanıcının işlemi değil
        return [.kaydet, .gonder]
    }
    mutating func saglikKesildi() -> [SaatYapilacak] {
        guard let o = durum.oturum, o.kesildi != true else { return [] }
        durum.oturum?.kesildi = true
        return [.kaydet]
    }

    // MARK: Esneme (kurallar: SaatEsneme.swift)

    var rutinler: [SaatRutin] { (durum.plan?.mob ?? []).filter { !$0.hr.isEmpty } }

    mutating func esnemeBaslat(_ r: SaatRutin, an: Double) -> [SaatYapilacak] {
        guard durum.oturum == nil, durum.esneme == nil, durum.plan != nil, !r.hr.isEmpty else { return [] }
        durum.esneme = SaatEsneme(sid: Self.kimlik(), rutin: r, an: an)
        return [.kaydet, .titret(.dugme)]
    }
    /// Seansın bir işlemi: biten hareket kuyruğa girer, son hareketten sonra seans kapanır
    mutating func esnemeYap(an: Double, _ islem: (inout SaatEsneme) -> [SaatEsneme.Olay]) -> [SaatYapilacak] {
        guard var e = durum.esneme else { return [] }
        let olaylar = islem(&e)
        guard !olaylar.isEmpty || e != durum.esneme else { return [] }
        durum.esneme = e
        var isler: [SaatYapilacak] = [.kaydet], son: [SaatYapilacak] = [], gonder = false
        for o in olaylar {
            switch o {
            case .titret(let t): isler.append(.titret(t))
            case .yapildi(let h, let at): ekleEsneme(e, h, at); gonder = true
            case .son(let at): son = esnemeKapat(an: at)
            }
        }
        if gonder { isler.append(.gonder) }
        return isler + son
    }
    /// Yarıda bırakma: biten hareketler yazılmış durur
    mutating func esnemeBitir(an: Double) -> [SaatYapilacak] {
        guard durum.esneme != nil else { return [] }
        return [.kaydet, .titret(.dugme)] + esnemeKapat(an: an)
    }
    /// Unutulan seans özet göstermeden kapanır (SaatEsneme.unutuldu)
    mutating func esnemeKapatSessiz() -> [SaatYapilacak] {
        guard durum.esneme != nil else { return [] }
        durum.esneme = nil
        return [.kaydet]
    }
    private mutating func esnemeKapat(an: Double) -> [SaatYapilacak] {
        guard let e = durum.esneme else { return [] }
        durum.esneme = nil
        guard !e.yapilan.isEmpty else { return [] }
        let dakika: Double = Swift.max(1, ((an - e.st) / 60_000).rounded())
        var o = SaatEsnemeOzeti(ad: e.rutin.ad, hareket: e.yapilan.count, dakika: Int(dakika), hepsi: e.yapilan.count == e.rutin.hr.count)
        if let h = durum.plan?.mh, an < h.son {      // eski planın haftası yarın yanlış sayı göstermesin
            o.hafta = h.n + (h.bu == 1 ? 0 : 1)
            o.seri = h.sr + (h.bu == 1 ? 0 : 1)
        }
        return [.esnemeBitti(o)]
    }
    private mutating func ekleEsneme(_ e: SaatEsneme, _ h: SaatEsnemeHareketi, _ at: Double) {
        durum.n += 1
        var i = SaatIslem(n: durum.n, k: "mob", ep: durum.plan?.ep ?? "", sid: e.sid, day: "", dn: e.rutin.ad, st: e.st, at: at)
        i.s = h.i; i.x = e.rutin.id; i.ex = h.ex
        durum.kuyruk.append(i)
    }

    // MARK: Bitirme

    /// Çalışma seti yoksa bitirmez (yalnız ısınma kayda sayılmaz; ekran bunu söyler)
    mutating func bitir(an: Double) -> [SaatYapilacak] {
        guard let o = durum.oturum, sayim().yapilan > 0 else { return [] }
        let liste = hareketler().flatMap { h in
            h.sets.filter { $0.d == 1 }.map { s in
                SaatIslem.Yapilan(s: s.s, x: h.x, ex: h.ex, kd: h.kd, at: s.at ?? an, vt: s.vt ?? durum.plan?.at ?? an, tp: s.tp, kg: s.kg, reps: s.reps, sec: s.sec, min: s.min, z: s.z, e: o.kayit[s.s]?.e)
            }
        }
        ekle("finish", an) { $0.list = liste }
        kapat(o.sid)
        return [.kaydet, .titret(.tamam), .gonder, .dinlenme(bitis: 0)]
    }
    /// Yalnız saatin oturumu kapanır; yapılan setler telefondaki antrenmanda kalır
    mutating func birak(an: Double) -> [SaatYapilacak] {
        guard let o = durum.oturum else { return [] }
        ekle("leave", an)
        kapat(o.sid, bitti: false)
        durum.birakilan = o
        return [.kaydet, .gonder, .dinlenme(bitis: 0)]
    }
    private mutating func kapat(_ sid: String, bitti: Bool = true) {
        durum.oturum = nil
        if bitti { durum.biten = Array((durum.biten + [sid]).suffix(20)); durum.birakilan = nil }
    }

    // MARK: Telefondan gelen

    mutating func planGeldi(_ p: SaatPlan, an: Double) -> [SaatYapilacak] {
        guard p != durum.plan else { return [] }
        if let a = p.ack.first(where: { $0.w == durum.w }) {
            durum.kuyruk.removeAll { $0.n <= a.n }
            durum.n = max(durum.n, a.n)     // saatin kaydı eskiye döndüyse numaralar yeniden kullanılmaz
        }
        // iki kanaldan gelen planlar sıra değiştirebilir: az önceki plan yenisinin yerine geçmez. Fark büyükse telefonun saati geri alınmıştır, kabul edilir.
        if let eski = durum.plan, eski.ep == p.ep, p.at < eski.at, eski.at - p.at < 600_000 { return [.kaydet] }
        durum.plan = p
        if p.days.isEmpty, (p.mob ?? []).isEmpty { durum.esneme = nil }     // telefon sıfırlandı
        if !durum.kuyruk.contains(where: { $0.k == "health" }) { durum.saglik = p.hw }     // saatte verilen cevap telefona ulaşana kadar saatinki geçerlidir
        guard let o = durum.oturum else { return [.kaydet] }
        if p.bitti(o.sid) {                  // antrenman telefonda kaydedildi
            kapat(o.sid)
            return [.kaydet, .dinlenme(bitis: 0), .telefondaBitti]
        }
        if let a = p.open, a.day == o.gun, a.ayni(o.sid) {
            durum.oturum?.sid = a.sid        // iki yerde başlatılan antrenman birleşti
            durum.oturum?.st = Swift.min(o.st, a.st)
            // saatin gönderilmemiş işi yoksa ve telefonun bilgisi daha yeniyse dinlenmeyi telefon söyler
            if durum.kuyruk.isEmpty, p.at > o.sonAt, let b = a.ends, b != o.bitis, b == 0 ? o.bitis > an : b > an {     // süresi dolmuş dinlenme silinmez: "+0:35" ondan sayılır
                durum.oturum?.bitis = b
                durum.oturum?.dinBas = b > 0 ? an : 0
                return [.kaydet, .dinlenme(bitis: b)]
            }
        }
        return [.kaydet]
    }

    // MARK: İç işler

    private mutating func isaretle(_ set: String, _ d: Int, _ an: Double) {
        let gorunen = bul(set)?.s
        durum.oturum?.kayit[set, default: SaatKayit()].d = d
        durum.oturum?.kayit[set]?.at = an
        durum.oturum?.kayit[set]?.atla = nil
        durum.oturum?.kayit[set]?.ma = nil
        if d == 0 { durum.oturum?.kayit[set]?.e = nil }
        // değere dokunulmadıysa gördüğü değer not edilir: plan sonradan değişse de "yaptığım kilo" değişmez
        if d == 1, let s = gorunen, var k = durum.oturum?.kayit[set], k.vt == 0 {
            k.kg = s.kg; k.reps = s.reps; k.sec = s.sec; k.min = s.min; k.z = s.z; k.gor = durum.plan?.at
            durum.oturum?.kayit[set] = k
        }
    }
    private mutating func yazDeger(_ set: String, _ d: SaatDeger, _ an: Double) {
        guard let s = bul(set)?.s else { return }
        var k = durum.oturum?.kayit[set] ?? SaatKayit()
        k.kg = d.kg ?? s.kg; k.reps = d.reps ?? s.reps; k.sec = d.sec ?? s.sec; k.min = d.min ?? s.min
        k.z = k.kg == 0 && d.kg != nil ? 1 : (k.kg == 0 ? s.z : nil)
        k.vt = an
        durum.oturum?.kayit[set] = k
    }
    private mutating func ekle(_ k: String, _ an: Double, _ doldur: (inout SaatIslem) -> Void = { _ in }) {
        guard let o = durum.oturum, let plan = durum.plan else { return }
        durum.n += 1
        var i = SaatIslem(n: durum.n, k: k, ep: plan.ep, sid: o.sid, day: o.gun, dn: o.dn, st: o.st, at: an)
        doldur(&i)
        if titrer, let b = i.ends, b > 0 { i.vb = 1; durum.oturum?.soz = b }
        durum.kuyruk.append(i)
        durum.oturum?.sonAt = an
    }
    private mutating func ekleSet(_ set: String, _ an: Double, d: Int?, bitis: Double?, eski: Double? = nil, ma: Double? = nil) {
        guard let b = bul(set) else { return }
        let vt = durum.oturum?.kayit[set]?.vt ?? 0, planAt = durum.plan?.at ?? an
        ekle("set", an) {
            $0.s = set; $0.x = b.h.x; $0.ex = b.h.ex; $0.kd = b.h.kd; $0.tp = b.s.tp
            $0.kg = b.s.kg; $0.reps = b.s.reps; $0.sec = b.s.sec; $0.min = b.s.min; $0.z = b.s.z
            $0.d = d; $0.vt = vt > 0 ? vt : planAt; $0.ok = eski; $0.ends = bitis; $0.ma = ma
        }
    }
}
