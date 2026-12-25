import Foundation

// Saat uygulaması ile kadran kısayolunun ortak alanı. HER İKİ hedefte derlenir. Buraya yalnız kadranda görünecek hazır bilgi yazılır;
// setler, kuyruk ve plan buraya taşınmaz (onlar SaatDepo'dadır). Telefondaki widget'ın alanıyla adı aynıdır ama ayrı cihazdır, karışmaz.
struct KadranBilgi: Codable, Equatable {
    var ad: String
    var hareket: Int
    var dk: Int
    var en: Bool

    static let tur = "AykKadran"
    private static let anahtar = "aykKadran"
    private static var alan: UserDefaults? { UserDefaults(suiteName: "group.com.aykplus.app") }

    static func oku() -> KadranBilgi? {
        alan?.data(forKey: anahtar).flatMap { try? JSONDecoder().decode(KadranBilgi.self, from: $0) }
    }
    /// true: kadrandaki bilgi değişti, yeniden çizilsin (günlük yenileme hakkı sınırlıdır, aynı bilgi için harcanmaz)
    static func yaz(_ b: KadranBilgi?) -> Bool {
        guard let alan, b != oku() else { return false }
        if let b, let d = try? JSONEncoder().encode(b) { alan.set(d, forKey: anahtar) } else { alan.removeObject(forKey: anahtar) }
        return true
    }
}
