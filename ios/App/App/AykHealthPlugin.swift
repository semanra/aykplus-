import Foundation
import HealthKit
import Capacitor

// v98: Apple Sağlık, YALNIZ okur (bugünkü aktif enerji). JS tarafı: src/app/59-saglik.js (window.Capacitor.Plugins.AykHealth)
//   available() -> { available }     iPad'in eski sürümlerinde Sağlık yok
//   request()                        iPhone'un izin penceresi; yalnız kullanıcı ayarı açınca çağrılır
//   today() -> { kcal } | { } (veri yok / izin yok: iOS hangisi olduğunu söylemez) | { ask } (izin bu telefonda hiç sorulmamış)
// Okunan sayı burada da saklanmaz.
@objc(AykHealthPlugin)
public class AykHealthPlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "AykHealthPlugin"
    public let jsName = "AykHealth"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "available", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "request", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "today", returnType: CAPPluginReturnPromise)
    ]

    private lazy var store = HKHealthStore()
    private let energy = HKQuantityType(.activeEnergyBurned)

    @objc func available(_ call: CAPPluginCall) {
        call.resolve(["available": HKHealthStore.isHealthDataAvailable()])
    }

    @objc func request(_ call: CAPPluginCall) {
        guard HKHealthStore.isHealthDataAvailable() else { call.reject("unavailable"); return }
        store.requestAuthorization(toShare: nil, read: [energy]) { ok, error in
            if ok { call.resolve() } else { call.reject(error?.localizedDescription ?? "error") }
        }
    }

    @objc func today(_ call: CAPPluginCall) {
        guard HKHealthStore.isHealthDataAvailable() else { call.resolve(); return }
        store.getRequestStatusForAuthorization(toShare: [], read: [energy]) { [weak self] status, _ in
            guard let self else { call.resolve(); return }
            if status == .shouldRequest { call.resolve(["ask": true]); return }
            let start = Calendar.current.startOfDay(for: Date())
            let predicate = HKQuery.predicateForSamples(withStart: start, end: nil, options: .strictStartDate)
            let query = HKStatisticsQuery(quantityType: self.energy, quantitySamplePredicate: predicate, options: .cumulativeSum) { _, result, _ in
                if let kcal = result?.sumQuantity()?.doubleValue(for: .kilocalorie()) {
                    call.resolve(["kcal": kcal])
                } else {
                    call.resolve()
                }
            }
            self.store.execute(query)
        }
    }
}
