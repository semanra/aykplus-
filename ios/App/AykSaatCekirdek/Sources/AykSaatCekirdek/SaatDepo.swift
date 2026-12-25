import Foundation

// Saatin diski: tek dosya + bir önceki hâli. Dosya bütün olarak yer değiştirir (yarım yazılmış kayıt oluşmaz).
// Bozuk dosya silinmez, kenara alınır; OKUNAMAYAN dosyaya (saat kilitli, disk hatası) dokunulmaz: hata fırlatılır, çağıran sonra yeniden dener.
// Yedeğe dönülürse saat YENİ kimlik alır: aynı sıra numarası iki ayrı set için kullanılmasın.
struct SaatDepo {
    enum Kaynak: Equatable { case asil, yedek, yeni }
    let klasor: URL
    private var asil: URL { klasor.appendingPathComponent("saat.json") }
    private var yedek: URL { klasor.appendingPathComponent("saat-onceki.json") }

    init(klasor: URL) { self.klasor = klasor }

    func oku() throws -> (durum: SaatDurum, kaynak: Kaynak) {
        if let veri = try icerik(asil) {
            if let d = coz(veri) { return (d, .asil) }
            let kenar = klasor.appendingPathComponent("saat-bozuk.json")
            try? FileManager.default.removeItem(at: kenar)
            try? FileManager.default.moveItem(at: asil, to: kenar)
        }
        if let veri = try icerik(yedek), var d = coz(veri) { d.w = SaatCekirdek.kimlik(); return (d, .yedek) }
        return (SaatDurum(w: SaatCekirdek.kimlik()), .yeni)
    }
    func yaz(_ d: SaatDurum) throws {
        let veri = try JSONEncoder().encode(d)
        try FileManager.default.createDirectory(at: klasor, withIntermediateDirectories: true)
        if let eski = try? Data(contentsOf: asil) { try? eski.write(to: yedek, options: .atomic) }
        try veri.write(to: asil, options: .atomic)
    }
    private func icerik(_ u: URL) throws -> Data? { FileManager.default.fileExists(atPath: u.path) ? try Data(contentsOf: u) : nil }
    private func coz(_ veri: Data) -> SaatDurum? { try? JSONDecoder().decode(SaatDurum.self, from: veri) }
}

/// Telefona giden zarf: onaylanmamış BÜTÜN işlemler; first = kuyruğun başı (paket bölünürse de her parçada aynı kalır; yoksa telefon eksik parçayı işlenmiş sayar)
struct SaatZarf: Codable {
    var v = 1
    var w: String
    var first: Int64
    var ops: [SaatIslem]
    init?(_ d: SaatDurum) {
        guard let ilk = d.kuyruk.first else { return nil }
        w = d.w; first = ilk.n; ops = d.kuyruk
    }
    private init(_ d: SaatDurum, _ ilk: Int64, _ ops: [SaatIslem]) { w = d.w; first = ilk; self.ops = ops }
    /// Uzun süre telefonsuz kalındıysa kuyruk tek pakete sığmayabilir: sırayı bozmadan bölünür
    static func parcalar(_ d: SaatDurum, boy: Int = 40_000) -> [SaatZarf] {
        guard let ilk = d.kuyruk.first else { return [] }
        var hepsi: [SaatZarf] = [], parca: [SaatIslem] = [], toplam = 0
        for i in d.kuyruk {
            let b = (try? JSONEncoder().encode(i).count) ?? 0
            if !parca.isEmpty, toplam + b > boy { hepsi.append(SaatZarf(d, ilk.n, parca)); parca = []; toplam = 0 }
            parca.append(i); toplam += b
        }
        hepsi.append(SaatZarf(d, ilk.n, parca))
        return hepsi
    }
}
