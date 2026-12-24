import Foundation
import Capacitor

// v99: Apple Watch köprüsü. Kutu ve bağlantı AykWatchBox'ta; burası yalnız JS'e aktarır (src/app/62-saat.js).
//   status() -> { installed }                saat eşli ve AYK+ saatte kurulu mu
//   plan({ json })                           saate giden plan (metin)
//   take() -> { events: [{ w, first, n, k, … }] }   silmez; ack({ list: [{ w, n }] }) o saatin n'ye kadar olanlarını siler
//   "watch" olayı: yeni işlem geldi ya da saatin durumu değişti (veri taşımaz)
@objc(AykWatchPlugin)
public class AykWatchPlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "AykWatchPlugin"
    public let jsName = "AykWatch"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "status", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "plan", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "take", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "ack", returnType: CAPPluginReturnPromise)
    ]

    override public func load() {
        AykWatchBox.shared.onChange = { [weak self] in self?.notifyListeners("watch", data: [:]) }
    }

    @objc func status(_ call: CAPPluginCall) { call.resolve(["installed": AykWatchBox.shared.installed]) }

    @objc func plan(_ call: CAPPluginCall) {
        guard let json = call.getString("json"), !json.isEmpty else { call.reject("json", "error"); return }
        do {
            try AykWatchBox.shared.plan(json)
            call.resolve()
        } catch { call.reject(error.localizedDescription, "error") }
    }

    @objc func take(_ call: CAPPluginCall) { call.resolve(["events": AykWatchBox.shared.take()]) }

    @objc func ack(_ call: CAPPluginCall) {
        for x in (call.options?["list"] as? [Any]) ?? [] {
            guard let o = x as? [String: Any], let w = o["w"] as? String, let n = (o["n"] as? NSNumber)?.int64Value else { continue }
            AykWatchBox.shared.ack(w, n)
        }
        call.resolve()
    }
}
