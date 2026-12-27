import Foundation
import WatchKit

// Esneme sırasında bilek aşağıdayken de saymayı ve titreşimi sürdüren sistem oturumu ("physical-therapy": rehberli esneme ve hareket
// açıklığı için). İzin istemez, Sağlık'a hiçbir şey yazmaz, en çok 1 saat sürer. Açılamazsa esneme yine çalışır, yalnız ekran açıkken titrer.
@MainActor
final class SaatUzatma: NSObject, WKExtendedRuntimeSessionDelegate {
    private var oturum: WKExtendedRuntimeSession?

    func esitle(_ gerek: Bool) {
        if gerek {
            guard oturum == nil, WKApplication.shared().applicationState == .active else { return }     // yalnız ekrandayken açılabilir
            let o = WKExtendedRuntimeSession()
            o.delegate = self
            oturum = o
            o.start()
        } else if let o = oturum {
            oturum = nil
            if o.state != .invalid { o.invalidate() }
        }
    }

    nonisolated func extendedRuntimeSessionDidStart(_ extendedRuntimeSession: WKExtendedRuntimeSession) {}
    nonisolated func extendedRuntimeSessionWillExpire(_ extendedRuntimeSession: WKExtendedRuntimeSession) {}
    nonisolated func extendedRuntimeSession(_ extendedRuntimeSession: WKExtendedRuntimeSession, didInvalidateWith reason: WKExtendedRuntimeSessionInvalidationReason, error: Error?) {
        let k = ObjectIdentifier(extendedRuntimeSession)
        Task { @MainActor in self.kapandi(k) }
    }
    private func kapandi(_ k: ObjectIdentifier) { if let o = oturum, ObjectIdentifier(o) == k { oturum = nil } }
}
