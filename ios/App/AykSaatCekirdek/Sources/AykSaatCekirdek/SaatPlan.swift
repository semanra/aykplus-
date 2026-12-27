import Foundation

// Telefondan gelen plan (src/app/62-saat.js → watchPlan). Kilo hep kg.
// ZAMAN HEP Double (ms, 1970'ten beri): Series 6–8 ve SE 2'de Int 32 bittir, milisaniye sığmaz. Sıra numaraları Int64.

// Soru işareti olmayan alanları telefon HER ZAMAN gönderir; biri eksikse plan okunmaz ve eldeki plan kalır.
struct SaatSet: Codable, Equatable {
    var s: String               // kalıcı set kimliği
    var d: Int = 0              // 1 = yapıldı
    var at: Double?             // işaretin anı
    var vt: Double?             // değerin anı
    var tp: String?             // w ısınma · d drop · f tükeniş
    var kg: Double?
    var reps: Double?
    var sec: Double?
    var min: Double?
    var z: Int?                 // bilerek 0 kg
    var pv: String?             // geçen seferki, yazılacağı gibi ("77,5 × 9", "45 sn")
}

struct SaatHareket: Codable, Equatable {
    var x: String               // kalıcı hareket kimliği
    var ex: String              // kayıttaki ad (telefona hep bu döner)
    var l: String?              // ekranda görünen ad
    var kd: String              // weight | time | cardio
    var rest: Double = 90
    var ss: String?             // süperset kimliği
    var nt: String?             // hareketin notu
    var gl: String?             // hedef tekrar aralığı ("8–12")
    var st: Double?             // − / + adımı (kg; imperial'de lb)
    var lv: [Double]?           // makinenin kademeleri (kg), programdaki kilonun çevresi; dışına çıkınca st
    var sg: Oneri?              // koç önerisi
    var bw: Int?                // 1 = vücut ağırlığıyla yapılabilir (0 kg "Vücut" yazılır)
    var tu: String?             // Apple Sağlık'taki tür: karın hareketi "core"; kardiyoda run | walk | bike | row | elliptical | stairs | rope
    var e1: Double?             // geçmişteki en iyi 1 tekrar tahmini; geçmişi olmayan harekette yok (rekor sayılmaz)
    var sets: [SaatSet] = []

    struct Oneri: Codable, Equatable { var kg: Double; var reps: Double }
    var ad: String { l ?? ex }
}

struct SaatGun: Codable, Equatable {
    var id: String
    var dn: String
    var ex: [SaatHareket] = []
    var es: SaatRutin?          // bu günün kaslarına göre esneme önerisi (v100)
}

struct SaatPlan: Codable, Equatable {
    struct Onay: Codable, Equatable { var w: String; var n: Int64 }
    struct Acik: Codable, Equatable {
        var sid: String
        var al: [String]?
        var day: String
        var st: Double
        var ends: Double?       // telefonda süren dinlenmenin bitişi
        func ayni(_ kimlik: String) -> Bool { sid == kimlik || (al ?? []).contains(kimlik) }
    }
    var v: Int = 1
    var ep: String              // telefondaki kaydın kimliği (yedekten dönünce değişir)
    var at: Double
    var ack: [Onay] = []
    var lang: String?
    var lb: Bool?
    var hw: Bool?               // antrenman Apple Sağlık'a yazılsın mı; yok = henüz sorulmadı
    var hp: Int?                // telefonun bildiği Sağlık izni: 0 = saatte kapalı
    var next: String?
    var open: Acik?
    var done: [[String]] = []   // telefonda kaydedilmiş antrenmanların kimlikleri
    var days: [SaatGun] = []
    var mob: [SaatRutin]?       // esneme rutinleri; öneri varsa ilk sırada (v100)
    var mh: SaatEsnemeHafta?

    static let enYeniSurum = 1
    /// Okunamayan ya da daha yeni biçimdeki plan nil döner; eldeki plan kullanılmaya devam eder.
    static func oku(_ json: Data) -> SaatPlan? {
        guard let p = try? JSONDecoder().decode(SaatPlan.self, from: json), p.v <= enYeniSurum, !p.ep.isEmpty else { return nil }
        return p
    }
    func gun(_ id: String) -> SaatGun? { days.first { $0.id == id } }
    func bitti(_ sid: String) -> Bool { done.contains { $0.contains(sid) } }
}
