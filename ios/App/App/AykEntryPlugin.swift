import Foundation
import UIKit
import Capacitor

// v97: uygulamaya dışarıdan girişler: (1) simgeye basılı tutunca çıkan kısayollar, (2) dokunulan .aykprogram dosyası.
// JS tarafı: src/app/50-kisayol.js, 53-program.js (window.Capacitor.Plugins.AykEntry)
//   setItems({ items: [{ type, title, subtitle?, icon }] })   kısayol listesi (uygulamanın dilinde)
//   take() -> { type, program, water }   bekleyen istekleri verir ve siler (su hariç); istek yoksa "".
//       water = [{ id, at }]: v98, Siri / Kısayollar / Denetim Merkezi'nden eklenen 250 ml'lik sular; ackWater({ ids }) siler
//       program = dosyanın metni; dosya okunamadıysa veya çok büyükse "!" (JS nazikçe söyler)
//   openSettings()   iPhone Ayarlar'da AYK+ bildirim sayfasını açar (bildirim izni kapalıyken, kullanıcı dokununca)
//   setPrivate({ on })   v102: ekranda açık (bulanık olmayan) değişim fotoğrafı var mı; SceneDelegate perdesi buna bakar
//   "entry" olayı: yeni istek geldi (veri taşımaz, JS take() çağırır)
// İstek burada saklandığı için uygulama kapalıyken gelen kısayol, sayfa hazır olunca işlenir ve bir kez işlenir.
@objc(AykEntryPlugin)
public class AykEntryPlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "AykEntryPlugin"
    public let jsName = "AykEntry"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "setItems", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "take", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "ackWater", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "openSettings", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "setPrivate", returnType: CAPPluginReturnPromise)
    ]

    // Yalnız ana iş parçacığında okunur ve yazılır.
    private static var pendingType: String?
    private static var pendingProgram: String?
    private static weak var live: AykEntryPlugin?
    static var photosVisible = false
    private static let known: Set<String> = ["workout", "food", "water"]
    private static let tabs: Set<String> = ["nutrition", "gym", "finish"]   // v98: widget / kilit ekranı kartı (aykplus://gym)

    @objc func setPrivate(_ call: CAPPluginCall) {
        let on = call.getBool("on") ?? false
        DispatchQueue.main.async {
            AykEntryPlugin.photosVisible = on
            call.resolve()
        }
    }

    override public func load() {
        AykEntryPlugin.live = self
        AykEntryPlugin.photosVisible = false   // sayfa yeniden yüklendi
        NotificationCenter.default.addObserver(forName: AykShared.waterAdded, object: nil, queue: .main) { _ in AykEntryPlugin.poke() }
    }

    // Bekleyen bir şey olabilir: JS take() ile bakar. Uygulama öne gelince de çağrılır (Denetim Merkezi sayfayı gizlemez).
    static func poke() {
        live?.notifyListeners("entry", data: [:])
    }

    // v98: Siri / Kısayollar / Denetim Merkezi "Antrenmanı başlat" (ana iş parçacığı)
    static func receive(type: String) {
        guard known.contains(type) || tabs.contains(type) else { return }
        pendingType = type
        poke()
    }

    // SceneDelegate çağırır (ana iş parçacığı).
    @discardableResult
    static func receive(_ item: UIApplicationShortcutItem) -> Bool {
        guard known.contains(item.type) else { return false }
        pendingType = item.type
        live?.notifyListeners("entry", data: [:])
        return true
    }

    static let programExtension = "aykprogram"
    static let maxProgramBytes = 1_000_000

    // SceneDelegate çağırır (ana iş parçacığı). Program dosyası değilse false: bağlantı Capacitor'a bırakılır.
    @discardableResult
    static func receive(url: URL) -> Bool {
        if url.scheme == "aykplus", let tab = url.host, tabs.contains(tab) {
            receive(type: tab)
            return true
        }
        guard url.isFileURL, url.pathExtension.lowercased() == programExtension else { return false }
        DispatchQueue.global(qos: .userInitiated).async {
            let text = readProgram(url) ?? "!"
            DispatchQueue.main.async {
                pendingProgram = text
                live?.notifyListeners("entry", data: [:])
            }
        }
        return true
    }

    private static func readProgram(_ url: URL) -> String? {
        let scoped = url.startAccessingSecurityScopedResource()
        defer { if scoped { url.stopAccessingSecurityScopedResource() } }
        var text: String?
        var coordError: NSError?
        NSFileCoordinator().coordinate(readingItemAt: url, options: [], error: &coordError) { real in
            guard let size = try? real.resourceValues(forKeys: [.fileSizeKey]).fileSize, size <= maxProgramBytes,
                  let data = try? Data(contentsOf: real) else { return }
            text = String(data: data, encoding: .utf8)
        }
        // iOS dosyanın bir kopyasını uygulamanın kendi klasörüne koyar (Documents/Inbox veya tmp/<paket>-Inbox);
        // okununca yalnız o kopya silinir, kullanıcının asıl dosyasına dokunulmaz
        let home = URL(fileURLWithPath: NSHomeDirectory()).resolvingSymlinksInPath().path + "/"
        let file = url.resolvingSymlinksInPath()
        if file.path.hasPrefix(home), file.deletingLastPathComponent().lastPathComponent.hasSuffix("Inbox") {
            try? FileManager.default.removeItem(at: url)
        }
        return text
    }

    @objc func setItems(_ call: CAPPluginCall) {
        let raw = call.getArray("items") ?? []
        DispatchQueue.main.async {
            let items: [UIApplicationShortcutItem] = raw.compactMap { el in
                guard let o = el as? [String: Any],
                      let type = o["type"] as? String, AykEntryPlugin.known.contains(type),
                      let title = o["title"] as? String, !title.isEmpty else { return nil }
                let icon = (o["icon"] as? String).map { UIApplicationShortcutIcon(systemImageName: $0) }
                return UIApplicationShortcutItem(type: type, localizedTitle: title, localizedSubtitle: o["subtitle"] as? String, icon: icon, userInfo: nil)
            }
            UIApplication.shared.shortcutItems = items
            call.resolve()
        }
    }

    @objc func openSettings(_ call: CAPPluginCall) {
        DispatchQueue.main.async {
            let address: String
            if #available(iOS 16.0, *) {
                address = UIApplication.openNotificationSettingsURLString
            } else {
                address = UIApplication.openSettingsURLString   // iOS 15: uygulamanın ayar sayfası (Bildirimler orada)
            }
            guard let url = URL(string: address) else { call.reject("url"); return }
            UIApplication.shared.open(url, options: [:]) { ok in
                if ok { call.resolve() } else { call.reject("open") }
            }
        }
    }

    @objc func take(_ call: CAPPluginCall) {
        DispatchQueue.main.async {
            let type = AykEntryPlugin.pendingType ?? ""
            let program = AykEntryPlugin.pendingProgram ?? ""
            AykEntryPlugin.pendingType = nil
            AykEntryPlugin.pendingProgram = nil
            let water: [[String: Any]] = AykShared.pendingWater().map { ["id": $0.id, "at": $0.at] }
            call.resolve(["type": type, "program": program, "water": water])
        }
    }

    @objc func ackWater(_ call: CAPPluginCall) {
        AykShared.removeWater((call.getArray("ids") ?? []).compactMap { $0 as? String })
        call.resolve()
    }
}
