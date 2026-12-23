import Foundation
import ActivityKit
import Capacitor

// v89 (Aşama 5): kilit ekranı / Dynamic Island dinlenme sayacı (Live Activity). iOS 16.2+; daha eskide "unsupported".
// JS tarafı: src/app/45-sayac-yerel.js (window.Capacitor.Plugins.AykLive)
//   start({ endsAt (ms), title, done, next (isteğe bağlı: sıradaki set) }) — varsa eskisini günceller, yoksa yenisini başlatır
//   end() — hepsini hemen kaldırır
// Hata kodları: "unsupported", "disabled" (kullanıcı Live Activity'yi kapatmış), "error"
@objc(AykLivePlugin)
public class AykLivePlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "AykLivePlugin"
    public let jsName = "AykLive"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "start", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "end", returnType: CAPPluginReturnPromise)
    ]

    // Çağrılar SIRAYLA çalışır (inceleme bulgusu: ayrı Task'ler sırasız koşunca "başlat → bitir" tersine dönüp sayaç kalabiliyordu)
    private var chain: Task<Void, Never>?
    private func enqueue(_ op: @escaping () async -> Void) {
        let prev = chain
        chain = Task { await prev?.value; await op() }
    }

    @objc func start(_ call: CAPPluginCall) {
        guard #available(iOS 16.2, *) else { call.reject("unsupported", "unsupported"); return }
        guard ActivityAuthorizationInfo().areActivitiesEnabled else { call.reject("disabled", "disabled"); return }
        let endsMs = call.getDouble("endsAt") ?? 0
        let endsAt = Date(timeIntervalSince1970: endsMs / 1000)
        guard endsAt > Date() else { call.reject("past", "error"); return }
        let title = String((call.getString("title") ?? "AYK+").prefix(60))
        let done = String((call.getString("done") ?? "").prefix(20))
        let next = String((call.getString("next") ?? "").prefix(60))
        let state = AykSayacAttributes.ContentState(startedAt: Date(), endsAt: endsAt, title: title, next: next.isEmpty ? nil : next)
        // Bitiş anında "eski" olur → görünüm "BİTTİ!" yazar
        let content = ActivityContent(state: state, staleDate: endsAt)
        enqueue {
            let existing = Activity<AykSayacAttributes>.activities
            if let first = existing.first {
                await first.update(content)
                for extra in existing.dropFirst() { await extra.end(nil, dismissalPolicy: .immediate) }
                call.resolve(["ok": true])
                return
            }
            do {
                _ = try Activity.request(attributes: AykSayacAttributes(doneText: done), content: content, pushType: nil)
                call.resolve(["ok": true])
            } catch {
                call.reject(error.localizedDescription, "error")
            }
        }
    }

    @objc func end(_ call: CAPPluginCall) {
        guard #available(iOS 16.2, *) else { call.resolve(); return }
        enqueue {
            for a in Activity<AykSayacAttributes>.activities { await a.end(nil, dismissalPolicy: .immediate) }
            call.resolve()
        }
    }
}
