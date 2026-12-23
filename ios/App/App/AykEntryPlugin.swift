import Foundation
import UIKit
import Capacitor

// v97: uygulamaya dışarıdan girişler. Simgeye basılı tutunca çıkan kısayollar.
// JS tarafı: src/app/50-kisayol.js (window.Capacitor.Plugins.AykEntry)
//   setItems({ items: [{ type, title, subtitle?, icon }] })   kısayol listesi (uygulamanın dilinde)
//   take() -> { type }   bekleyen isteği verir ve siler; istek yoksa type = ""
//   "entry" olayı: yeni istek geldi (veri taşımaz, JS take() çağırır)
// İstek burada saklandığı için uygulama kapalıyken gelen kısayol, sayfa hazır olunca işlenir ve bir kez işlenir.
@objc(AykEntryPlugin)
public class AykEntryPlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "AykEntryPlugin"
    public let jsName = "AykEntry"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "setItems", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "take", returnType: CAPPluginReturnPromise)
    ]

    // Yalnız ana iş parçacığında okunur ve yazılır.
    private static var pendingType: String?
    private static weak var live: AykEntryPlugin?
    private static let known: Set<String> = ["workout", "food", "water"]

    override public func load() {
        AykEntryPlugin.live = self
    }

    // SceneDelegate çağırır (ana iş parçacığı).
    @discardableResult
    static func receive(_ item: UIApplicationShortcutItem) -> Bool {
        guard known.contains(item.type) else { return false }
        pendingType = item.type
        live?.notifyListeners("entry", data: [:])
        return true
    }

    @objc func setItems(_ call: CAPPluginCall) {
        let raw = call.getArray("items") ?? []
        let items: [UIApplicationShortcutItem] = raw.compactMap { any in
            guard let o = any as? [String: Any],
                  let type = o["type"] as? String, AykEntryPlugin.known.contains(type),
                  let title = o["title"] as? String, !title.isEmpty else { return nil }
            let icon = (o["icon"] as? String).map { UIApplicationShortcutIcon(systemImageName: $0) }
            return UIApplicationShortcutItem(type: type, localizedTitle: title, localizedSubtitle: o["subtitle"] as? String, icon: icon, userInfo: nil)
        }
        DispatchQueue.main.async {
            UIApplication.shared.shortcutItems = items
            call.resolve()
        }
    }

    @objc func take(_ call: CAPPluginCall) {
        DispatchQueue.main.async {
            let type = AykEntryPlugin.pendingType ?? ""
            AykEntryPlugin.pendingType = nil
            call.resolve(["type": type])
        }
    }
}
