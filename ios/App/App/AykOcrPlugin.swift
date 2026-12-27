import Foundation
import UIKit
import Vision
import AVFoundation
import PhotosUI
import Capacitor

// v88 (Aşama B3): etiket fotoğrafındaki metni okur (iOS Vision, telefonda; fotoğraf saklanmaz, gönderilmez).
// JS tarafı: src/app/44-etiket-oku.js (window.Capacitor.Plugins.AykOcr)
//   scan({ source: "camera" | "photos" }) -> { lines: [{ text, x, y, w, h, a }] }   (0–1 arası, sol üst köşe başlangıç; a: satırın eğimi, aşağı doğru +)
// Hata kodları: "cancelled", "denied" (kamera izni yok), "error"
@objc(AykOcrPlugin)
public class AykOcrPlugin: CAPPlugin, CAPBridgedPlugin, UIImagePickerControllerDelegate, UINavigationControllerDelegate, PHPickerViewControllerDelegate {
    public let identifier = "AykOcrPlugin"
    public let jsName = "AykOcr"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "scan", returnType: CAPPluginReturnPromise)
    ]

    private var pending: CAPPluginCall?

    @objc func scan(_ call: CAPPluginCall) {
        let source = call.getString("source") ?? "camera"
        DispatchQueue.main.async {
            guard let vc = self.bridge?.viewController else { call.reject("no view controller", "error"); return }
            if self.pending != nil { self.pending?.reject("cancelled", "cancelled") }
            self.pending = call
            if source == "camera" && UIImagePickerController.isSourceTypeAvailable(.camera) {
                let status = AVCaptureDevice.authorizationStatus(for: .video)
                if status == .denied || status == .restricted {
                    self.pending = nil
                    call.reject("camera permission denied", "denied")
                    return
                }
                let p = UIImagePickerController()
                p.sourceType = .camera
                p.delegate = self
                vc.present(p, animated: true)
            } else {
                var cfg = PHPickerConfiguration()
                cfg.filter = .images
                cfg.selectionLimit = 1
                let p = PHPickerViewController(configuration: cfg)
                p.delegate = self
                vc.present(p, animated: true)
            }
        }
    }

    // Kamera
    public func imagePickerControllerDidCancel(_ picker: UIImagePickerController) {
        picker.dismiss(animated: true)
        finishCancelled()
    }
    public func imagePickerController(_ picker: UIImagePickerController, didFinishPickingMediaWithInfo info: [UIImagePickerController.InfoKey: Any]) {
        let img = info[.originalImage] as? UIImage
        picker.dismiss(animated: true)
        guard let image = img else { finishError("no image"); return }
        recognize(image)
    }

    // Galeri (izin gerektirmez)
    public func picker(_ picker: PHPickerViewController, didFinishPicking results: [PHPickerResult]) {
        picker.dismiss(animated: true)
        guard let item = results.first?.itemProvider, item.canLoadObject(ofClass: UIImage.self) else { finishCancelled(); return }
        item.loadObject(ofClass: UIImage.self) { obj, _ in
            guard let image = obj as? UIImage else { self.finishError("no image"); return }
            self.recognize(image)
        }
    }

    // v94: pending yalnız ana iş parçacığında okunur/yazılır (Vision arka planda biter; yarış → nadir çökme)
    private func finishCancelled() {
        DispatchQueue.main.async {
            let c = self.pending; self.pending = nil
            c?.reject("cancelled", "cancelled")
        }
    }
    private func finishError(_ msg: String) {
        DispatchQueue.main.async {
            let c = self.pending; self.pending = nil
            c?.reject(msg, "error")
        }
    }

    // Bellek için en uzun kenar 2000 px; yön düzeltilmiş
    private func prepared(_ image: UIImage) -> CGImage? {
        let maxSide: CGFloat = 2000
        let size = image.size
        let scale = min(1, maxSide / max(size.width, size.height))
        let target = CGSize(width: floor(size.width * scale), height: floor(size.height * scale))
        let fmt = UIGraphicsImageRendererFormat.default()
        fmt.scale = 1
        let out = UIGraphicsImageRenderer(size: target, format: fmt).image { _ in image.draw(in: CGRect(origin: .zero, size: target)) }
        return out.cgImage
    }

    private func recognize(_ image: UIImage) {
        DispatchQueue.global(qos: .userInitiated).async {
            guard let cg = autoreleasepool(invoking: { self.prepared(image) }) else { self.finishError("image"); return }
            let req = VNRecognizeTextRequest { request, error in
                if let e = error { self.finishError(e.localizedDescription); return }
                let obs = (request.results as? [VNRecognizedTextObservation]) ?? []
                var lines: [[String: Any]] = []
                for o in obs {
                    guard let cand = o.topCandidates(1).first else { continue }
                    let b = o.boundingBox   // Vision: sol alt köşe başlangıç → sol üste çevrilir
                    let en = o.topRight.x - o.topLeft.x
                    let egim = en > 0.001 ? Double((o.topLeft.y - o.topRight.y) / en) : 0   // v100: eğik fotoğrafta satırlar düzeltilsin
                    lines.append(["text": cand.string, "x": b.origin.x, "y": 1 - b.origin.y - b.size.height, "w": b.size.width, "h": b.size.height, "a": egim])
                }
                DispatchQueue.main.async {
                    let c = self.pending; self.pending = nil
                    c?.resolve(["lines": lines])
                }
            }
            req.recognitionLevel = .accurate
            req.usesLanguageCorrection = false   // sayılar düzeltilmesin
            let wanted = ["tr-TR", "en-US"]
            if let supported = try? req.supportedRecognitionLanguages() {
                let langs = wanted.filter { supported.contains($0) }
                if !langs.isEmpty { req.recognitionLanguages = langs }
            }
            do {
                try VNImageRequestHandler(cgImage: cg, options: [:]).perform([req])
            } catch {
                self.finishError(error.localizedDescription)
            }
        }
    }
}
