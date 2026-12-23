import Foundation
import WidgetKit
import Capacitor

// v98: ana ekran widget'ının verisi. JS tarafı: src/app/58-widget.js (window.Capacitor.Plugins.AykWidget)
//   set({ json })   hazır yazılar; "" = kurulum bitmedi (widget "AYK+'ı bir kez aç" der). Değiştiyse widget yenilenir.
@objc(AykWidgetPlugin)
public class AykWidgetPlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "AykWidgetPlugin"
    public let jsName = "AykWidget"
    public let pluginMethods: [CAPPluginMethod] = [CAPPluginMethod(name: "set", returnType: CAPPluginReturnPromise)]

    @objc func set(_ call: CAPPluginCall) {
        let json = call.getString("json") ?? ""
        guard json.utf8.count < 20_000 else { call.reject("size"); return }
        if (AykShared.widgetJSON ?? "") != json {
            AykShared.setWidgetJSON(json)
            WidgetCenter.shared.reloadTimelines(ofKind: AykShared.widgetKind)
        }
        call.resolve()
    }
}
