import UIKit
import Capacitor

// v87: uygulamanın kendi eklentileri (npm paketi olmayanlar) burada kaydedilir.
class AykBridgeViewController: CAPBridgeViewController {
    override open func capacitorDidLoad() {
        bridge?.registerPluginInstance(AykICloudPlugin())
    }
}
