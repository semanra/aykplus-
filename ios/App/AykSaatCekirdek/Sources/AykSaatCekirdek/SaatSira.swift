import Foundation

// Sıradaki set ve dinlenme. JS karşılığı: nextSetPtr (09), ssPick (34), restAfterSet (05). İki dilin aynı sonucu verdiği
// Tests/ornekler.json ile denenir (üreten: scripts/ios/saat_ornekleri.py). Kural değişirse örnekler yeniden üretilir.
enum SaatSira {
    struct Yer: Equatable, Codable { var e: Int; var s: Int }

    static func isinma(_ h: SaatHareket, _ s: SaatSet) -> Bool { h.kd == "weight" && s.tp == "w" }
    static func calisma(_ h: SaatHareket) -> [SaatSet] { h.sets.filter { !isinma(h, $0) } }
    private static func ilkEksik(_ h: SaatHareket) -> Int? { h.sets.firstIndex { $0.d != 1 } }

    /// Art arda aynı süperset kimliğini taşıyan hareketler (tek kalan grup sayılmaz)
    static func grup(_ hs: [SaatHareket], _ i: Int) -> ClosedRange<Int>? {
        guard hs.indices.contains(i), let id = hs[i].ss, !id.isEmpty else { return nil }
        var a = i, b = i
        while a > 0, hs[a - 1].ss == id { a -= 1 }
        while b + 1 < hs.count, hs[b + 1].ss == id { b += 1 }
        return b > a ? a...b : nil
    }

    /// Grupta en az set yapılmış (eşitse öndeki) hareketin ilk eksik seti: A1 B1 A2 B2. Önce ısınmalar.
    static func grupSecimi(_ hs: [SaatHareket], _ i: Int) -> Yer? {
        guard let g = grup(hs, i) else { return nil }
        var sonuc: Yer?
        var enAz = Int.max
        for k in g {
            guard let s = ilkEksik(hs[k]) else { continue }
            if isinma(hs[k], hs[k].sets[s]) { return Yer(e: k, s: s) }
            let yapilan = calisma(hs[k]).filter { $0.d == 1 }.count
            if yapilan < enAz { sonuc = Yer(e: k, s: s); enAz = yapilan }
        }
        return sonuc
    }

    /// kal: kullanıcının listeden seçtiği hareket; bitene kadar orada kalınır (alet dolu)
    static func siradaki(_ hs: [SaatHareket], kal: String? = nil) -> Yer? {
        if let kal, let e = hs.firstIndex(where: { $0.x == kal }), let s = ilkEksik(hs[e]) { return grupSecimi(hs, e) ?? Yer(e: e, s: s) }
        for e in hs.indices {
            if let s = ilkEksik(hs[e]) { return grupSecimi(hs, e) ?? Yer(e: e, s: s) }
        }
        return nil
    }

    /// Set "yapıldı" işaretliyken sorulur. sn · 0 = yok · -1 = drop sete dinlenmeden geçilir
    static func dinlenme(_ hs: [SaatHareket], _ y: Yer) -> Double {
        guard hs.indices.contains(y.e), hs[y.e].sets.indices.contains(y.s) else { return 0 }
        let h = hs[y.e]
        if h.kd == "cardio" { return 0 }
        let g = grup(hs, y.e)
        if g != nil, let p = grupSecimi(hs, y.e), p.e > y.e { return 0 }
        if h.sets.indices.contains(y.s + 1) {
            let sonraki = h.sets[y.s + 1]
            if sonraki.tp == "d", sonraki.d != 1 { return -1 }
        }
        let eksik = { (o: SaatHareket) in o.sets.contains { $0.d != 1 } }
        if !eksik(h) {
            // öndeki hareket yarım kaldıysa da dinlenilir; orada yalnız ısınma kaldıysa dinlenilmez
            let baskaVar = hs.indices.contains { i in
                guard i != y.e else { return false }
                if i > y.e { return eksik(hs[i]) }
                if let g, i >= g.lowerBound { return eksik(hs[i]) }
                return calisma(hs[i]).contains { $0.d != 1 }
            }
            if !baskaVar { return 0 }
        }
        let sure = g.map { hs[$0.upperBound].rest } ?? h.rest
        return isinma(h, h.sets[y.s]) ? min(sure, 60) : sure
    }
}
