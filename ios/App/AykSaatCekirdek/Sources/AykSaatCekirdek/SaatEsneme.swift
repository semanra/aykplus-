import Foundation

// Saatte rehberli esneme (v100). Telefondaki seansın karşılığı: src/app/06-mobilite.js → mobSes*, mobTimerTick. Rutin düzenleme telefondadır.
//  • Süreli hareket: 5 sn hazırlık → süre → 5 sn taraf değiştirme → süre … Kendi ilerler, ekrana bakmak gerekmez.
//  • Tekrarlı harekette sayaç yoktur, "Bitti" beklenir.
//  • Biten her hareket O ANDA telefona yazılmak üzere kuyruğa girer; ayrıca "Kaydet" yoktur. Atlanan hareket yapılmış sayılmaz.
//  • Uygulama arada durduysa (geç kalındıysa) yalnız süren bölüm biter; sonrakiler kendiliğinden "yapıldı" olmaz.

struct SaatEsnemeHareketi: Codable, Equatable {
    var i: String               // rutindeki kimliği; öneride ""
    var ex: String              // kayıttaki ad (telefona hep bu döner)
    var l: String?              // ekranda görünen ad
    var sec: Double?            // varsa süreli
    var reps: Double?
    var sets: Int
    var sides: Int              // 2 = önce sağ, sonra sol
    var ad: String { l ?? ex }
    var sureli: Bool { (sec ?? 0) > 0 }
    var ikiTaraf: Bool { sides == 2 }
    var turSayisi: Int { Swift.max(1, Swift.min(sets, 20)) * (ikiTaraf ? 2 : 1) }
}

struct SaatRutin: Codable, Equatable {
    var id: String              // öneride ""
    var ad: String
    var dk: Int
    var og: Int?                // 1 = çalışan kaslara göre öneri
    var hr: [SaatEsnemeHareketi]
}

/// Telefonun saydığı esneme günleri; "son" anına kadar geçerlidir
struct SaatEsnemeHafta: Codable, Equatable {
    var n: Int                  // bu hafta yapılan gün
    var sr: Int                 // üst üste gün (bugün yapılmadıysa düne kadar)
    var bu: Int                 // 1 = bugün sayıldı
    var son: Double
}

struct SaatEsneme: Codable, Equatable {
    enum Evre: String, Codable { case hazirlik, calis, gecis, tekrar }
    enum Taraf: Equatable { case sag, sol }
    enum Olay: Equatable {
        case titret(SaatTitresim)
        case yapildi(SaatEsnemeHareketi, at: Double)
        case son(at: Double)
    }
    static let ara: Double = 5000, gecKalma: Double = 30_000, unutma: Double = 30 * 60_000

    var sid: String
    var rutin: SaatRutin
    var st: Double
    var sira = 0                // kaçıncı hareket
    var tur = 0                 // o hareketin kaçıncı turu (set × taraf)
    var evre: Evre = .tekrar
    var bitis: Double = 0       // süren bölümün sonu; tekrarlı harekette 0
    var sure: Double = 0        // o bölümün bütün süresi (çubuk ve nefes için)
    var kalan: Double?          // duraklatıldıysa bölümün kalan süresi
    var yapilan: [Int] = []
    var sonAt: Double           // son dokunuşun anı
    var kilit: Double = 0       // bu ana kadar "Bitti" sayılmaz (üst üste basma)

    init(sid: String, rutin: SaatRutin, an: Double) {
        self.sid = sid
        self.rutin = rutin
        st = an
        sonAt = an
        yukle(0, an)
    }

    var hareket: SaatEsnemeHareketi? { rutin.hr.indices.contains(sira) ? rutin.hr[sira] : nil }
    var duruyor: Bool { kalan != nil }
    var taraf: Taraf? { hareket?.ikiTaraf == true ? (tur % 2 == 0 ? .sag : .sol) : nil }
    var setNo: Int { tur / (hareket?.ikiTaraf == true ? 2 : 1) + 1 }
    /// Süren bölümün ne kadarı kaldı (1 → 0)
    func oran(an: Double) -> Double { sure > 0 ? Swift.min(1, Swift.max(0, (bitis - an) / sure)) : 0 }
    /// Sayım sürerken nefes: 4 sn al, 6 sn ver
    func nefesAl(an: Double) -> Bool { (an - (bitis - sure)).truncatingRemainder(dividingBy: 10_000) < 4000 }

    private mutating func kur(_ e: Evre, _ bas: Double, _ ms: Double) { evre = e; sure = ms; bitis = bas + ms }
    private mutating func yukle(_ i: Int, _ an: Double) {
        sira = i
        tur = 0
        kalan = nil
        if hareket?.sureli == true { kur(.hazirlik, an, Self.ara) } else { evre = .tekrar; bitis = 0; sure = 0; kilit = an + 1000 }
    }
    private mutating func sonraki(_ an: Double) -> [Olay] {
        guard sira + 1 < rutin.hr.count else { bitis = 0; return [.son(at: an)] }
        yukle(sira + 1, an)
        return []
    }
    private mutating func hareketBitti(_ an: Double) -> [Olay] {
        guard let h = hareket else { return [] }
        if !yapilan.contains(sira) { yapilan.append(sira) }
        return [.yapildi(h, at: an)] + sonraki(an)
    }

    /// Süresi dolan bölümleri geçer. Zamanında çağrılırsa bir bölüm ilerler ve titretir.
    mutating func ilerle(an: Double) -> [Olay] {
        var olaylar: [Olay] = []
        while kalan == nil, bitis > 0, an >= bitis, let h = hareket {
            let ne = bitis, gec = an - ne, bas = gec > Self.gecKalma ? an : ne
            var titresim = SaatTitresim.basla
            switch evre {
            case .hazirlik, .gecis:
                if evre == .gecis { tur += 1 }
                kur(.calis, bas, (h.sec ?? 0) * 1000)
            case .calis where tur + 1 < h.turSayisi:
                kur(.gecis, bas, Self.ara)
                titresim = .taraf
            case .calis:
                olaylar += hareketBitti(ne)         // son hareketse bitis 0 olur, döngü biter
                if bas != ne, bitis > 0 { kur(.hazirlik, bas, Self.ara) }
                titresim = .tamam
            case .tekrar:
                return olaylar
            }
            if gec < 2500 { olaylar.append(.titret(titresim)) }
        }
        return olaylar
    }

    /// Geçişte gösterilecek taraf: bir sonraki turunki
    var gecilecekTaraf: Taraf? { hareket?.ikiTaraf == true ? ((tur + 1) % 2 == 0 ? .sag : .sol) : nil }

    /// Tekrarlı harekette "Bitti"
    mutating func bitti(an: Double) -> [Olay] {
        guard kalan == nil, evre == .tekrar, an >= kilit, let h = hareket else { return [] }
        sonAt = an
        kilit = an + 1000
        if tur + 1 < h.turSayisi { tur += 1; return [.titret(.dugme)] }
        return hareketBitti(an) + [.titret(.tamam)]
    }
    /// Hazırlığı veya taraf değiştirme arasını beklemeden başlat
    mutating func hemen(an: Double) -> [Olay] {
        guard kalan == nil, evre == .hazirlik || evre == .gecis, an < bitis else { return [] }
        sonAt = an
        bitis = an
        return ilerle(an: an)
    }
    /// Hareketi yapılmış saymadan geç
    mutating func atla(an: Double) -> [Olay] {
        guard hareket != nil else { return [] }
        sonAt = an
        return sonraki(an) + [.titret(.dugme)]
    }
    mutating func onceki(an: Double) -> [Olay] {
        sonAt = an
        yukle(Swift.max(0, sira - 1), an)
        return [.titret(.dugme)]
    }
    mutating func uzat(an: Double, sn: Double = 15) -> [Olay] {
        guard kalan == nil, evre == .calis, an < bitis else { return [] }
        sonAt = an
        bitis += sn * 1000
        sure += sn * 1000
        return [.titret(.dugme)]
    }
    mutating func duraklat(an: Double) -> [Olay] {
        guard kalan == nil else { return [] }
        sonAt = an
        kalan = bitis > 0 ? Swift.max(0, bitis - an) : 0
        return [.titret(.dugme)]
    }
    mutating func surdur(an: Double) -> [Olay] {
        guard let k = kalan else { return [] }
        sonAt = an
        kalan = nil
        if bitis > 0 { bitis = an + k } else { kilit = an + 1000 }
        return [.titret(.dugme)]
    }
    /// Uzun süredir dokunulmamış seans kaldığı yerden sürmez (biten hareketler zaten yazıldı)
    func unutuldu(an: Double) -> Bool { an - Swift.max(kalan == nil ? bitis : 0, sonAt) > Self.unutma }
}
