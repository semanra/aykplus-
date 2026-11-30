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
        public init(startedAt: Date, endsAt: Date, title: String) {
            self.startedAt = startedAt
            self.endsAt = endsAt
            self.title = title
        }
    }
    // Sayaç bitince gösterilecek yazı ("BİTTİ!" / "DONE!") — uygulamanın dilinde
    public var doneText: String
    public init(doneText: String) { self.doneText = doneText }
}
