import Foundation
import UIKit
import Capacitor

// v87 (Aşama B2): iCloud Drive → "AYK+" klasörü → AYK-yedek.json
// JS tarafı: src/app/43-icloud.js (window.Capacitor.Plugins.AykICloud)
//   status() -> { available, exists: true | false | "unknown", modified (ms), uploaded, uploadError }
//       iCloud'un dosya listesi NSMetadataQuery ile beklenir (yeni kurulumda liste henüz gelmemiş olabilir);
//       gelmezse exists = "unknown" → JS yazmaz.
//   write({ text }) -> { ok, modified, uploaded }
//       önce eski dosya AYK-yedek-onceki.json'a kopyalanır; yeni dosya atomik yazılır (yarım dosya kalmaz);
//       çözülmemiş iCloud çakışma sürümleri temizlenir.
//   read() -> { text }   (dosya iCloud'da duruyorsa önce indirilir)
// Hata kodları: "unavailable", "full", "notfound", "timeout", "error"
@objc(AykICloudPlugin)
public class AykICloudPlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "AykICloudPlugin"
    public let jsName = "AykICloud"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "status", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "write", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "read", returnType: CAPPluginReturnPromise)
    ]

    static let containerId = "iCloud.com.aykplus.app"
    static let fileName = "AYK-yedek.json"
    static let prevName = "AYK-yedek-onceki.json"
    private let queue = DispatchQueue(label: "com.aykplus.icloud", qos: .utility)

    // Kapsayıcının Documents klasörü (Dosyalar uygulamasında "AYK+"). Ana iş parçacığında çağrılmamalı.
    private func documentsURL() -> URL? {
        let fm = FileManager.default
        guard fm.ubiquityIdentityToken != nil,
              let root = fm.url(forUbiquityContainerIdentifier: AykICloudPlugin.containerId) else { return nil }
        let docs = root.appendingPathComponent("Documents", isDirectory: true)
        if !fm.fileExists(atPath: docs.path) {
            try? fm.createDirectory(at: docs, withIntermediateDirectories: true, attributes: nil)
        }
        return docs
    }

    private func errCode(_ error: Error) -> String {
        let ns = error as NSError
        if ns.domain == NSCocoaErrorDomain {
            if ns.code == NSFileWriteOutOfSpaceError || ns.code == NSUbiquitousFileUbiquityServerNotAvailable { return "full" }
            if ns.code == NSUbiquitousFileUnavailableError { return "unavailable" }
        }
        if ns.domain == NSPOSIXErrorDomain && ns.code == Int(ENOSPC) { return "full" }
        if let under = ns.userInfo[NSUnderlyingErrorKey] as? Error, (under as NSError) !== ns { return errCode(under) }
        return "error"
    }

    // iCloud dosya listesinde AYK-yedek.json'u arar. Liste toplanamazsa gathered = false.
    private struct MetaInfo { var gathered = false; var found = false; var modified: Double = 0; var uploaded = false; var uploadError = "" }
    private func metadata(timeout: TimeInterval) -> MetaInfo {
        var info = MetaInfo()
        let sem = DispatchSemaphore(value: 0)
        var query: NSMetadataQuery?
        var token: NSObjectProtocol?
        DispatchQueue.main.async {
            let q = NSMetadataQuery()
            q.searchScopes = [NSMetadataQueryUbiquitousDocumentsScope]
            q.predicate = NSPredicate(format: "%K == %@", NSMetadataItemFSNameKey, AykICloudPlugin.fileName)
            token = NotificationCenter.default.addObserver(forName: .NSMetadataQueryDidFinishGathering, object: q, queue: .main) { _ in
                q.disableUpdates()
                info.gathered = true
                if let item = q.results.first as? NSMetadataItem {
                    info.found = true
                    if let d = item.value(forAttribute: NSMetadataItemFSContentChangeDateKey) as? Date { info.modified = d.timeIntervalSince1970 * 1000 }
                    info.uploaded = (item.value(forAttribute: NSMetadataUbiquitousItemIsUploadedKey) as? NSNumber)?.boolValue ?? false
                    if let e = item.value(forAttribute: NSMetadataUbiquitousItemUploadingErrorKey) as? NSError { info.uploadError = self.errCode(e) == "error" ? "error" : self.errCode(e) }
                }
                q.stop()
                if let t = token { NotificationCenter.default.removeObserver(t) }
                sem.signal()
            }
            query = q
            if !q.start() { sem.signal() }
        }
        if sem.wait(timeout: .now() + timeout) == .timedOut {
            DispatchQueue.main.async {
                query?.stop()
                if let t = token { NotificationCenter.default.removeObserver(t) }
            }
            return MetaInfo()
        }
        return info
    }

    @objc func status(_ call: CAPPluginCall) {
        queue.async {
            guard self.documentsURL() != nil else {
                call.resolve(["available": false, "exists": false, "modified": 0, "uploaded": false, "uploadError": ""])
                return
            }
            let m = self.metadata(timeout: 15)
            if !m.gathered {
                call.resolve(["available": true, "exists": "unknown", "modified": 0, "uploaded": false, "uploadError": ""])
                return
            }
            call.resolve(["available": true, "exists": m.found, "modified": m.modified, "uploaded": m.uploaded, "uploadError": m.uploadError])
        }
    }

    @objc func write(_ call: CAPPluginCall) {
        guard let text = call.getString("text"), !text.isEmpty, let data = text.data(using: .utf8) else {
            call.reject("text missing", "error")
            return
        }
        // Uygulama arka plana geçerken çağrılır: iOS'tan yazmayı bitirecek kadar süre istenir
        var task: UIBackgroundTaskIdentifier = .invalid
        let begin = {
            task = UIApplication.shared.beginBackgroundTask(withName: "AykICloudWrite") {
                if task != .invalid { UIApplication.shared.endBackgroundTask(task); task = .invalid }
            }
        }
        if Thread.isMainThread { begin() } else { DispatchQueue.main.sync(execute: begin) }
        let finish = {
            DispatchQueue.main.async {
                if task != .invalid { UIApplication.shared.endBackgroundTask(task); task = .invalid }
            }
        }
        queue.async {
            let fm = FileManager.default
            guard let docs = self.documentsURL() else {
                call.reject("iCloud unavailable", "unavailable")
                finish()
                return
            }
            let url = docs.appendingPathComponent(AykICloudPlugin.fileName, isDirectory: false)
            let prev = docs.appendingPathComponent(AykICloudPlugin.prevName, isDirectory: false)
            let coord = NSFileCoordinator(filePresenter: nil)
            // 1) Eski dosyanın bir kopyası (yalnız telefonda inmiş ve güncelse; inmemiş dosyayı arka planda indirmeye çalışmayız)
            let current = (try? url.resourceValues(forKeys: [.ubiquitousItemDownloadingStatusKey]))?.ubiquitousItemDownloadingStatus == URLUbiquitousItemDownloadingStatus.current
            if fm.fileExists(atPath: url.path) && current {
                var e: NSError?
                coord.coordinate(readingItemAt: url, options: .withoutChanges, writingItemAt: prev, options: .forReplacing, error: &e) { src, dst in
                    if let d = try? Data(contentsOf: src) { try? d.write(to: dst, options: .atomic) }
                }
            }
            // 2) Yeni dosya: .atomic önce geçici dosyaya yazar, tamamlanınca eskisinin yerine koyar
            var coordErr: NSError?
            var writeErr: Error?
            coord.coordinate(writingItemAt: url, options: .forReplacing, error: &coordErr) { target in
                do {
                    try data.write(to: target, options: .atomic)
                    // 3) Başka cihazdan kalan çözülmemiş sürümler: bizim yazdığımız geçerli olsun
                    if let others = NSFileVersion.unresolvedConflictVersionsOfItem(at: target) {
                        for v in others { v.isResolved = true }
                    }
                    try? NSFileVersion.removeOtherVersionsOfItem(at: target)
                } catch {
                    writeErr = error
                }
            }
            if let e = writeErr ?? coordErr {
                call.reject(e.localizedDescription, self.errCode(e))
            } else {
                let v = try? url.resourceValues(forKeys: [.contentModificationDateKey, .ubiquitousItemIsUploadedKey])
                let mod = (v?.contentModificationDate ?? Date()).timeIntervalSince1970 * 1000
                call.resolve(["ok": true, "modified": mod, "uploaded": v?.ubiquitousItemIsUploaded ?? false])
            }
            finish()
        }
    }

    @objc func read(_ call: CAPPluginCall) {
        queue.async {
            let fm = FileManager.default
            guard let docs = self.documentsURL() else {
                call.reject("iCloud unavailable", "unavailable")
                return
            }
            let url = docs.appendingPathComponent(AykICloudPlugin.fileName, isDirectory: false)
            let m = self.metadata(timeout: 15)
            if !m.found && !fm.fileExists(atPath: url.path) {
                call.reject("not found", m.gathered ? "notfound" : "timeout")
                return
            }
            // iCloud'da duruyor ama telefona inmemiş olabilir → indir, en fazla 30 sn bekle
            try? fm.startDownloadingUbiquitousItem(at: url)
            var waited = 0.0
            while waited < 30 {
                if let v = try? url.resourceValues(forKeys: [.ubiquitousItemDownloadingStatusKey]),
                   v.ubiquitousItemDownloadingStatus == URLUbiquitousItemDownloadingStatus.current {
                    break
                }
                Thread.sleep(forTimeInterval: 0.25)
                waited += 0.25
            }
            var coordErr: NSError?
            var text: String?
            var readErr: Error?
            NSFileCoordinator(filePresenter: nil).coordinate(readingItemAt: url, options: [], error: &coordErr) { target in
                do {
                    let data = try Data(contentsOf: target)
                    text = String(data: data, encoding: .utf8)
                } catch {
                    readErr = error
                }
            }
            if let e = readErr ?? coordErr {
                call.reject(e.localizedDescription, waited >= 30 ? "timeout" : self.errCode(e))
            } else if let s = text {
                call.resolve(["text": s])
            } else {
                call.reject("file is not text", "error")
            }
        }
    }
}
