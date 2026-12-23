import Foundation
import ActivityKit

// v89 (Aşama 5): kilit ekranı / Dynamic Island dinlenme sayacının verisi.
// Bu dosya HEM uygulamada (AykLivePlugin başlatır) HEM AykSayac uzantısında (görünüm çizer) derlenir.
@available(iOS 16.1, *)
public struct AykSayacAttributes: ActivityAttributes {
    public struct ContentState: Codable, Hashable {
        public var startedAt: Date
        public var endsAt: Date
        public var title: String
        // v96: sıradaki set ("Sıradaki: 3. set · 80 kg × 8"); boş olabilir
        public var next: String?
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
