import UIKit
import Capacitor

// v87: uygulamanın kendi eklentileri (npm paketi olmayanlar) burada kaydedilir.
class AykBridgeViewController: CAPBridgeViewController {
    override open func capacitorDidLoad() {
        bridge?.registerPluginInstance(AykICloudPlugin())
        bridge?.registerPluginInstance(AykOcrPlugin())   // v88: etiket okuma
        bridge?.registerPluginInstance(AykLivePlugin())   // v89: kilit ekranı sayacı
        bridge?.registerPluginInstance(AykEntryPlugin())   // v97: simge kısayolları
        bridge?.registerPluginInstance(AykWidgetPlugin())   // v98: ana ekran widget'ı
        bridge?.registerPluginInstance(AykHealthPlugin())   // v98: Apple Sağlık (yalnız okur)
        bridge?.registerPluginInstance(AykTabsPlugin())   // v98: cam alt menü (iOS 26+)
        bridge?.registerPluginInstance(AykWatchPlugin())   // v99: Apple Watch
    }
}
