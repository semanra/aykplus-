import UIKit
import WatchConnectivity

// v99: saatten gelen setlerin telefondaki kutusu (docs/PLAN-watch.md §4). JS karşılığı: src/app/62-saat.js.
//  • Her işlem ayrı dosyadır ve sistem "teslim edildi" saymadan ÖNCE diske yazılır; sayfa çalışmasa, telefon kapansa da kaybolmaz.
//  • Dosyayı yalnız JS'in "kayda geçti" demesi (ack) siler. Aynı işlem yeniden gelirse aynı dosyanın üstüne yazılır.
//  • Saate giden plan da saklanır: saat uygulaması sonradan kurulursa veya bağlantı o an yoksa yeniden gönderilir.
// Kutu ve plan yedeğe / iCloud'a girmez.
final class AykWatchBox: NSObject, WCSessionDelegate {
    static let shared = AykWatchBox()
    /// Yeni işlem geldi veya saat uygulaması kuruldu / kaldırıldı (ana iş parçacığında çağrılır)
    var onChange: (() -> Void)?

    private let q = DispatchQueue(label: "com.aykplus.watchbox")
    private var bg: UIBackgroundTaskIdentifier = .invalid
    private static let maxOps = 1000, maxBytes = 1_000_000

    private var dir: URL? {
        guard var u = FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask).first?.appendingPathComponent("AykSaat", isDirectory: true) else { return nil }
        if !FileManager.default.fileExists(atPath: u.path) {
            try? FileManager.default.createDirectory(at: u, withIntermediateDirectories: true)
            var v = URLResourceValues()
            v.isExcludedFromBackup = true
            try? u.setResourceValues(v)
        }
        return u
    }
    private var planFile: URL? { dir?.appendingPathComponent("plan.json") }

    /// Uygulama açılırken bir kez (arka planda açılışta da): oturum açılmadan sistem bekleyen paketleri vermez
    func start() {
        guard WCSession.isSupported() else { return }
        WCSession.default.delegate = self
        WCSession.default.activate()
    }
    var installed: Bool {
        guard WCSession.isSupported() else { return false }
        let s = WCSession.default
        return s.activationState == .activated && s.isPaired && s.isWatchAppInstalled
    }

    // MARK: JS

    func take() -> [[String: Any]] {
        q.sync {
            guard let dir, let names = try? FileManager.default.contentsOfDirectory(atPath: dir.path) else { return [] }
            return names.filter { $0.hasSuffix(".op") }.sorted().prefix(Self.maxOps).compactMap { (name: String) -> [String: Any]? in
                guard let d = try? Data(contentsOf: dir.appendingPathComponent(name)) else { return nil }
                return (try? JSONSerialization.jsonObject(with: d)) as? [String: Any]
            }
        }
    }
    func ack(_ w: String, _ n: Int64) {
        guard Self.idOk(w) else { return }
        q.sync {
            guard let dir, let names = try? FileManager.default.contentsOfDirectory(atPath: dir.path) else { return }
            for name in names where name.hasPrefix(w + "~") && name.hasSuffix(".op") {
                if let k = Int64(name.dropFirst(w.count + 1).dropLast(3)), k <= n { try? FileManager.default.removeItem(at: dir.appendingPathComponent(name)) }
            }
        }
        // onayı saate taşıyan plan birazdan gönderilir (62-saat.js watchSoon): uygulama arada durmasın
        DispatchQueue.main.async { [weak self] in
            guard let id = self?.bg else { return }
            DispatchQueue.main.asyncAfter(deadline: .now() + 3) { [weak self] in self?.endBackground(id) }
        }
    }
    func plan(_ json: String) throws {
        try q.sync { if let f = planFile { try Data(json.utf8).write(to: f, options: .atomic) } }
        try send(json)
    }
    private func send(_ json: String) throws {
        guard installed else { return }
        let s = WCSession.default
        // "t": aynı plan yeniden kurulan saate de gitsin (içerik değişmezse sistem yeniden iletmeyebilir)
        try s.updateApplicationContext(["p": json, "t": Date().timeIntervalSince1970])
        // saat uygulaması açıksa hemen görsün; ulaşmazsa üstteki zaten teslim eder
        if s.isReachable { s.sendMessage(["p": json], replyHandler: nil, errorHandler: { _ in }) }
    }
    private func resend() {
        guard installed, let json = q.sync(execute: { planFile.flatMap { try? String(contentsOf: $0, encoding: .utf8) } }) else { return }
        try? send(json)
    }

    // MARK: Saatten gelen

    private static func idOk(_ s: String) -> Bool { !s.isEmpty && s.count <= 24 && s.allSatisfy { $0.isASCII && ($0.isLetter || $0.isNumber) } }

    /// Zarf: { v, w, first, ops: [{ n, k, … }] }. Yazılamayan işlem varsa false: saat onay görmediği için yeniden gönderir.
    @discardableResult
    private func save(_ text: Any?) -> Bool {
        guard let text = text as? String, text.utf8.count <= Self.maxBytes, let dir,
              let z = (try? JSONSerialization.jsonObject(with: Data(text.utf8))) as? [String: Any],
              let w = z["w"] as? String, Self.idOk(w), let first = (z["first"] as? NSNumber)?.int64Value, let ops = z["ops"] as? [[String: Any]] else { return false }
        let ok: Bool = q.sync {
            var all = true
            for op in ops.prefix(Self.maxOps) {
                guard let n = (op["n"] as? NSNumber)?.int64Value, n > 0, n < 1_000_000_000_000 else { continue }
                var o = op
                o["w"] = w
                o["first"] = first
                let name = w + "~" + String(repeating: "0", count: max(0, 12 - String(n).count)) + String(n) + ".op"
                do { try JSONSerialization.data(withJSONObject: o).write(to: dir.appendingPathComponent(name), options: .atomic) } catch { all = false; break }   // sırada boşluk kalmasın
            }
            return all
        }
        notify(work: true)
        return ok
    }
    private func notify(work: Bool = false) {
        DispatchQueue.main.async {
            if work { self.beginBackground() }
            self.onChange?()
        }
    }

    // Telefon cepteyken saat uygulamayı kısa süre uyandırır: sayfa setleri diske yazıp onaylayana kadar (en çok 20 sn) zaman istenir
    private func beginBackground() {
        guard bg == .invalid, UIApplication.shared.applicationState == .background else { return }
        bg = UIApplication.shared.beginBackgroundTask(withName: "AykWatch") { [weak self] in guard let self else { return }; self.endBackground(self.bg) }
        let id = bg
        DispatchQueue.main.asyncAfter(deadline: .now() + 20) { [weak self] in self?.endBackground(id) }
    }
    // Ana iş parçacığında. Eski zamanlayıcı, sonradan açılan görevi kapatmasın diye kimlik karşılaştırılır
    private func endBackground(_ id: UIBackgroundTaskIdentifier) {
        guard bg != .invalid, bg == id else { return }
        UIApplication.shared.endBackgroundTask(bg)
        bg = .invalid
    }

    // MARK: WCSessionDelegate (arka plan iş parçacığında çağrılır)

    func session(_ session: WCSession, activationDidCompleteWith activationState: WCSessionActivationState, error: Error?) {
        guard activationState == .activated else { return }
        resend()
        notify()
    }
    func sessionDidBecomeInactive(_ session: WCSession) {}
    func sessionDidDeactivate(_ session: WCSession) { session.activate() }      // başka saate geçildi
    func sessionWatchStateDidChange(_ session: WCSession) {
        resend()
        notify()
    }
    func session(_ session: WCSession, didReceiveUserInfo userInfo: [String: Any] = [:]) { save(userInfo["z"]) }
    func session(_ session: WCSession, didReceiveMessage message: [String: Any]) { save(message["z"]) }
    /// "Ulaştı" saatin silmesine yetmez; saat yalnız plandaki onayla (ack) siler
    func session(_ session: WCSession, didReceiveMessage message: [String: Any], replyHandler: @escaping ([String: Any]) -> Void) {
        replyHandler(["ok": save(message["z"])])
    }
}
