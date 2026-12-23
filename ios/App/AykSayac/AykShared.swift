import Foundation

// v98: uygulama ile AykSayac uzantısının (widget, Denetim Merkezi) ortak alanı. HER İKİ hedefte derlenir.
// Buraya yalnız iki şey yazılır: widget'ın göstereceği hazır yazılar ve uygulama kapalıyken eklenen suyun saati.
// Asıl kayıt (öğünler, setler, geçmiş) buraya TAŞINMAZ.
enum AykShared {
    static let group = "group.com.aykplus.app"
    static let widgetKind = "AykHome"
    private static let widgetKey = "aykWidget"
    private static let waterPrefix = "aykSu."
    static let waterAdded = Notification.Name("aykWaterAdded")

    static var defaults: UserDefaults? { UserDefaults(suiteName: group) }

    static var widgetJSON: String? { defaults?.string(forKey: widgetKey) }
    static func setWidgetJSON(_ json: String) {
        if json.isEmpty { defaults?.removeObject(forKey: widgetKey) } else { defaults?.set(json, forKey: widgetKey) }
    }

    // Siri / Kısayollar / Denetim Merkezi "su ekle": her ekleme AYRI anahtar (iki süreç aynı anda yazsa da biri ötekini ezmez).
    // Uygulama açılınca hepsini kendi gününe işler ve diske yazdıktan sonra siler (50-kisayol.js quickTake).
    @discardableResult
    static func addWater() -> Bool {
        guard let store = defaults else { return false }
        store.set(Date().timeIntervalSince1970 * 1000, forKey: waterPrefix + UUID().uuidString)
        NotificationCenter.default.post(name: waterAdded, object: nil)
        return true
    }
    static func pendingWater() -> [(id: String, at: Double)] {
        guard let store = defaults else { return [] }
        return store.dictionaryRepresentation().compactMap { (key, value) -> (id: String, at: Double)? in
            guard key.hasPrefix(waterPrefix), let at = (value as? NSNumber)?.doubleValue else { return nil }
            return (String(key.dropFirst(waterPrefix.count)), at)
        }.sorted { $0.at < $1.at }
    }
    static func removeWater(_ ids: [String]) {
        for id in ids { defaults?.removeObject(forKey: waterPrefix + id) }
    }
}
