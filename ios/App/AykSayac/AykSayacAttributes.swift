import Foundation
import ActivityKit

// v89 (Aşama 5), v98: kilit ekranı / Dynamic Island kartının verisi.
// Bu dosya HEM uygulamada (AykLiveCore günceller) HEM AykSayac uzantısında (görünüm çizer) derlenir.
// v98 alanlarının hepsi isteğe bağlı: güncellemeden önce açılmış bir kart da okunabilsin.
@available(iOS 16.1, *)
public struct AykSayacAttributes: ActivityAttributes {
    // Karttaki set: "Set 2/4", "Bench Press", "80 kg × 8"
    public struct SetInfo: Codable, Hashable {
        public var id: String
        public var ex: String
        public var set: String
        public var count: String   // "2/4" (adanın küçük hâli)
        public var val: String
        public init(id: String, ex: String, set: String, count: String, val: String) {
            self.id = id; self.ex = ex; self.set = set; self.count = count; self.val = val
        }
    }
    // Düğme yazıları, uygulamanın dilinde
    public struct Labels: Codable, Hashable {
        public var complete: String
        public var plus: String
        public var skip: String
        public var skipLong: String
        public var undo: String
        public init(complete: String, plus: String, skip: String, skipLong: String, undo: String) {
            self.complete = complete; self.plus = plus; self.skip = skip; self.skipLong = skipLong; self.undo = undo
        }
    }
    public struct ContentState: Codable, Hashable {
        // Geri sayım; sayaç yokken ikisi aynı an
        public var startedAt: Date
        public var endsAt: Date
        public var title: String
        // v96: sıradaki set ("Sıradaki: 3. set · 80 kg × 8"); boş olabilir
        public var next: String?
        // v98
        public var head: String?        // "Dinlenme" / "Sayaç"
        public var step: SetInfo?       // yapılacak set (dinlenirken sıradaki); yoksa antrenman bitti ya da antrenman yok
        public var since: Date?         // antrenmanın başlangıcı (sağ üstteki süre)
        public var undo: String?        // kilit ekranından tamamlanan son setin kimliği
        public var doneHead: String?    // "Bütün setler tamam"
        public var doneTitle: String?
        public var doneLine: String?
        public var labels: Labels?
        public init(startedAt: Date, endsAt: Date, title: String, next: String? = nil) {
            self.startedAt = startedAt
            self.endsAt = endsAt
            self.title = title
            self.next = next
        }
    }
    // Sayaç bitince gösterilecek yazı ("BİTTİ!" / "DONE!") — uygulamanın dilinde
    public var doneText: String
    public init(doneText: String) { self.doneText = doneText }
}
