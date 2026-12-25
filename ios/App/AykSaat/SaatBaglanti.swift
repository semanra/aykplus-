import Foundation
import WatchConnectivity

// Telefonla bağlantı (karşısı: App/AykWatchBox.swift). Her gönderim, telefonun "kayda geçti" demediği BÜTÜN işlemleri taşır;
// bu yüzden yolda bekleyen eski paket geri çekilip yenisi konur. Silme kararı burada verilmez: kuyruğu yalnız plandaki onay kısaltır.
final class SaatBaglanti: NSObject, WCSessionDelegate {
    /// İkisi de ana iş parçacığında çağrılır
    var planGeldi: ((SaatPlan) -> Void)?
    var durumDegisti: (() -> Void)?
    private var yolda: Int64 = 0        // garantili yola en son konan işlemin numarası

    func basla() {
        guard WCSession.isSupported() else { return }
        WCSession.default.delegate = self
        WCSession.default.activate()
    }

    /// Ana iş parçacığında. yeniden: numara aynı olsa da paketi yeniden kur (uygulama açılınca)
    func gonder(_ d: SaatDurum, yeniden: Bool = false) {
        guard WCSession.isSupported() else { return }
        let s = WCSession.default
        guard s.activationState == .activated, let son = d.kuyruk.last?.n else { return }
        let metinler = SaatZarf.parcalar(d).compactMap { z in (try? JSONEncoder().encode(z)).flatMap { String(data: $0, encoding: .utf8) } }
        let bekleyen = s.outstandingUserInfoTransfers.filter { $0.userInfo["z"] != nil }
        if son != yolda || (yeniden && bekleyen.isEmpty) {
            metinler.forEach { s.transferUserInfo(["z": $0]) }      // telefon uzaktaysa da Apple teslim eder
            bekleyen.forEach { $0.cancel() }                        // yenisi eskisinin hepsini içerir
            yolda = son
        }
        if s.isReachable { metinler.forEach { s.sendMessage(["z": $0], replyHandler: nil, errorHandler: { _ in }) } }
    }

    func sonPlaniOku() {
        guard WCSession.isSupported(), WCSession.default.activationState == .activated else { return }
        oku(WCSession.default.receivedApplicationContext)
    }
    private func oku(_ sozluk: [String: Any]) {
        guard let metin = sozluk["p"] as? String, let plan = SaatPlan.oku(Data(metin.utf8)) else { return }
        DispatchQueue.main.async { self.planGeldi?(plan) }
    }

    // MARK: WCSessionDelegate (arka plan iş parçacığında çağrılır)

    func session(_ session: WCSession, activationDidCompleteWith activationState: WCSessionActivationState, error: Error?) {
        guard activationState == .activated else { return }
        oku(session.receivedApplicationContext)
        DispatchQueue.main.async { self.durumDegisti?() }
    }
    func sessionReachabilityDidChange(_ session: WCSession) { DispatchQueue.main.async { self.durumDegisti?() } }
    func session(_ session: WCSession, didReceiveApplicationContext applicationContext: [String: Any]) { oku(applicationContext) }
    func session(_ session: WCSession, didReceiveMessage message: [String: Any]) { oku(message) }
}
