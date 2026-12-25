import Foundation

// Saatte görünen sayılar. Telefondaki karşılıkları: 26-birim.js (kg ↔ lb), fmtKg (01), nextLevel / prevLevel ve estimateMinutes (10), kgTxt (46).
// Kayıt hep kg'dır; lb yalnız gösterim ve giriştir.
struct SaatYazi: Equatable {
    var en = false
    var lb = false
    static let lbKg = 0.45359237

    var birim: String { lb ? "lb" : "kg" }
    func goster(_ kg: Double) -> Double { lb ? (kg / Self.lbKg * 2).rounded() / 2 : kg }
    func kayit(_ v: Double) -> Double { lb ? (v * Self.lbKg * 1000).rounded() / 1000 : (v * 100).rounded() / 100 }

    /// En çok iki ondalık; Türkçede virgül: 82,5
    func sayi(_ v: Double) -> String {
        let yuz = Int64((v * 100).rounded()), tam = abs(yuz) / 100, ond = abs(yuz) % 100
        let isaret: String = yuz < 0 ? "-" : ""
        guard ond > 0 else { return isaret + String(tam) }
        let kesir: String = ond % 10 == 0 ? String(ond / 10) : ond < 10 ? "0\(ond)" : String(ond)
        return "\(isaret)\(tam)\(en ? "." : ",")\(kesir)"
    }
    /// Binlik ayraçlı tam sayı: 6.240 / 6,240
    func binlik(_ v: Double) -> String {
        var s = String(Int64(v.rounded())), sonuc = ""
        while s.count > 3 { sonuc = (en ? "," : ".") + s.suffix(3) + sonuc; s = String(s.dropLast(3)) }
        return s + sonuc
    }
    static func sure(_ sn: Double) -> String {
        let t = Int64(Swift.max(0, sn)), s = t % 60, d = t / 60 % 60, sa = t / 3600
        let iki = { (x: Int64) in (x < 10 ? "0" : "") + String(x) }
        return sa > 0 ? "\(sa):\(iki(d)):\(iki(s))" : "\(d):\(iki(s))"
    }
    func kilo(_ h: SaatHareket, _ kg: Double) -> String { h.bw == 1 && kg <= 0 ? (en ? "BW" : "Vücut") : sayi(goster(kg)) }
    /// "80 × 8" · "Vücut × 12" · "45 sn" · "12 dk"
    func set(_ h: SaatHareket, _ s: SaatSet) -> String {
        switch h.kd {
        case "time": return sayi(s.sec ?? 0) + (en ? " sec" : " sn")
        case "cardio": return sayi(((s.min ?? 0) * 10).rounded() / 10) + (en ? " min" : " dk")
        default: return kilo(h, s.kg ?? 0) + " × " + sayi(s.reps ?? 0)
        }
    }

    /// − / + (ince = false) ve dönen teker (ince = true). Makinenin kademesi varsa ona gider; yoksa değere EKLER, yuvarlamaz.
    func adim(_ h: SaatHareket, kg: Double, yon: Int, ince: Bool) -> Double {
        if let l = h.lv, let v = yon > 0 ? l.first(where: { $0 > kg + 0.01 }) : l.last(where: { $0 < kg - 0.01 }) { return v }
        let a = ince ? (lb ? 1 : 0.5) : (h.st ?? (lb ? 5 : 2.5))
        return Swift.min(9999, Swift.max(0, kayit(goster(kg) + Double(yon) * a)))
    }

    /// Hareketin ilk ısınma seti: çalışma kilosunun yarısı, aletin adımına aşağı yuvarlanır
    func isinmaKilosu(_ h: SaatHareket) -> Double {
        let yari: Double = (SaatSira.calisma(h).first?.kg ?? 0) / 2
        guard yari > 0 else { return 0 }
        if let v = h.lv?.last(where: { $0 <= yari + 0.01 }) { return v }
        let a: Double = h.st ?? (lb ? 5 : 2.5)
        let v: Double = a > 0 ? (goster(yari) / a + 0.001).rounded(.down) * a : 0
        return kayit(v > 0 ? v : goster(yari))
    }

    /// Günün tahmini dakikası (telefonda: estimateMinutes)
    static func tahmin(_ g: SaatGun) -> Int {
        var sn = 0.0
        for h in g.ex {
            for s in h.sets {
                if h.kd == "cardio" { sn += (s.min ?? 0) * 60 }
                else { sn += SaatSira.isinma(h, s) ? 30 + Swift.min(h.rest, 60) : 40 + h.rest }
            }
        }
        return Swift.max(5, Int((sn / 60 / 5).rounded()) * 5)
    }
}
