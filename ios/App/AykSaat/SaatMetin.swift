import Foundation

// Saatin metinleri. Dil telefondaki uygulamadan gelir (planın dili), saatin sistem dilinden değil; plan gelmediyse sistem dili.
// Her metin iki dilde yan yana yazılır: eksik çeviri olamaz.
struct SaatMetin: Equatable {
    var en = false
    func callAsFunction(_ tr: String, _ ing: String) -> String { en ? ing : tr }

    /// "SWITCH" / "ÜST VÜCUT": büyük harf dile göre çevrilir
    func buyuk(_ s: String) -> String { s.uppercased(with: Locale(identifier: en ? "en_US" : "tr_TR")) }

    func hareket(_ n: Int) -> String { self("\(n) hareket", n == 1 ? "\(n) exercise" : "\(n) exercises") }
    func set(_ n: Int) -> String { self("\(n) set", n == 1 ? "\(n) set" : "\(n) sets") }
    func bekliyor(_ n: Int) -> String { n > 0 ? self("\(n) set telefonu bekliyor", n == 1 ? "1 set waiting for iPhone" : "\(n) sets waiting for iPhone") : self("Telefonu bekliyor", "Waiting for iPhone") }
    func kaydedilsinMi(_ n: Int) -> String { self("\(n) set kaydedilsin mi?", n == 1 ? "Save 1 set?" : "Save \(n) sets?") }
    func yapildi(_ n: Int, _ toplam: Int) -> String { self("\(toplam) setten \(n) tanesi yapıldı.", "\(n) of \(toplam) sets done.") }
    func zorluk(_ e: Int) -> String {
        switch e {
        case 1: return self("Kolay", "Easy")
        case 2: return self("Orta", "Moderate")
        case 3: return self("Zor", "Hard")
        default: return self("Tükeniş", "Failure")
        }
    }
}
