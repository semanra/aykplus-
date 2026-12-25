import Foundation
import UserNotifications

// Dinlenme ve süre bitince saatin yerel bildirimi (docs/PLAN-watch.md §6). Uygulama o anda çalışıyorsa kendisi titreşir ve bildirimi
// iptal eder; durmuşsa (bilek aşağıda, Sağlık oturumu yok) haberi sistem verir. Uygulama ekrandayken bildirim gösterilmez.
@MainActor
final class SaatBildirim: NSObject, UNUserNotificationCenterDelegate {
    enum Kimlik: String { case dinlenme, sayac }
    private(set) var izinli = false
    private(set) var bilindi = false        // izin sistemden okundu mu; okunmadan "haber veremem" denmez
    private var soruldu = false
    var izinDegisti: (() -> Void)?
    private let merkez = UNUserNotificationCenter.current()

    func basla() {
        merkez.delegate = self
        izneBak()
    }
    func izneBak() {
        merkez.getNotificationSettings { @Sendable [weak self] a in
            let acik = a.authorizationStatus == .authorized || a.authorizationStatus == .provisional
            Task { @MainActor in self?.izinYaz(acik) }
        }
    }
    private func izinYaz(_ acik: Bool) {
        guard acik != izinli || !bilindi else { return }
        bilindi = true
        izinli = acik
        izinDegisti?()
    }
    /// Yalnız Sağlık oturumu kullanılmayacaksa (veya kesildiyse) istenir: o zaman bilek aşağıdayken tek haber yolu budur. Cevap verildiyse sistem yeniden sormaz
    func izinIste() {
        guard !soruldu else { return }
        soruldu = true
        merkez.requestAuthorization(options: [.alert, .sound]) { @Sendable [weak self] acik, _ in
            Task { @MainActor in self?.izinYaz(acik) }
        }
    }
    /// Aynı kimlikle kurulan bildirim eskisinin yerine geçer
    func kur(_ k: Kimlik, an: Double, baslik: String, govde: String) {
        let sn = an / 1000 - Date().timeIntervalSince1970
        guard izinli, sn > 0.5 else { iptal(k); return }
        let i = UNMutableNotificationContent()
        i.title = baslik
        i.body = govde
        i.sound = .default
        merkez.add(UNNotificationRequest(identifier: k.rawValue, content: i, trigger: UNTimeIntervalNotificationTrigger(timeInterval: sn, repeats: false)))
    }
    func iptal(_ k: Kimlik) {
        merkez.removePendingNotificationRequests(withIdentifiers: [k.rawValue])
        merkez.removeDeliveredNotifications(withIdentifiers: [k.rawValue])
    }
    nonisolated func userNotificationCenter(_ center: UNUserNotificationCenter, willPresent notification: UNNotification, withCompletionHandler completionHandler: @escaping (UNNotificationPresentationOptions) -> Void) {
        completionHandler([])
    }
}
