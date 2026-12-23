import Foundation
import ActivityKit
import Capacitor

// v89 (Aşama 5), v98: kilit ekranı / Dynamic Island kartı (Live Activity). iOS 16.2+; daha eskide "unsupported".
// Düğmeler iOS 17+ (AykLiveIntents.swift). Kayıt ve kurallar AykLiveCore'da; burası yalnız JS köprüsü.
// JS tarafı: src/app/57-kilit-ekrani.js (window.Capacitor.Plugins.AykLive)
//   start({ endsAt (ms, 0 = sayaç yok), title, next, head, lb, nt, nb, done, labels, undo, since, steps, doneHead, doneTitle, doneLine })
//       kartı açar / günceller -> { ok } | { pending } (işlenmemiş istek var, önce take) | { dismissed } (kullanıcı kartı kaldırmış)
//   end()  -> { } | { pending }
//   take() -> { events: [{ n, k, id, at, ends, lb }] }   silmez; ack({ upTo }) siler
//   "live" olayı: yeni istek geldi (veri taşımaz)
// Hata kodları: "unsupported", "disabled" (kullanıcı Live Activity'yi kapatmış), "error"
@objc(AykLivePlugin)
public class AykLivePlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "AykLivePlugin"
    public let jsName = "AykLive"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "start", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "end", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "take", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "ack", returnType: CAPPluginReturnPromise)
    ]

    override public func load() {
        guard #available(iOS 16.2, *) else { return }
        Task { @MainActor [weak self] in
            AykLiveCore.shared.onEvent = { [weak self] in self?.notifyListeners("live", data: [:]) }
        }
    }

    private static func text(_ v: Any?, _ max: Int) -> String { String(((v as? String) ?? "").prefix(max)) }
    private static func number(_ v: Any?) -> Double {
        let d = (v as? NSNumber)?.doubleValue ?? 0
        return d.isFinite ? d : 0
    }

    @available(iOS 16.2, *)
    private static func card(_ call: CAPPluginCall) -> AykLiveCore.Card {
        var card = AykLiveCore.Card()
        let o = call.options ?? [:]
        card.endsAt = number(o["endsAt"])
        card.title = text(o["title"], 60)
        card.next = text(o["next"], 60)
        card.head = text(o["head"], 60)
        card.restHead = text(o["restHead"], 30)
        card.lb = text(o["lb"], 80)
        card.nt = text(o["nt"], 80)
        card.nb = text(o["nb"], 60)
        card.doneText = text(o["done"], 20)
        if let l = o["labels"] as? [String: Any] {
            card.labels = AykSayacAttributes.Labels(complete: text(l["complete"], 30), plus: text(l["plus"], 12), skip: text(l["skip"], 16),
                                                    skipLong: text(l["skipLong"], 40), undo: text(l["undo"], 20))
        }
        if let steps = o["steps"] as? [Any] {
            card.workout = true
            card.since = number(o["since"])
            card.doneHead = text(o["doneHead"], 40)
            card.doneTitle = text(o["doneTitle"], 60)
            card.doneLine = text(o["doneLine"], 60)
            card.steps = steps.prefix(40).compactMap { el in
                guard let s = el as? [String: Any], let id = s["id"] as? String, !id.isEmpty, id.count <= 300 else { return nil }
                return AykLiveCore.Step(id: id, ex: text(s["ex"], 60), set: text(s["set"], 30), n: text(s["n"], 8), val: text(s["val"], 30),
                                        rest: min(max(number(s["rest"]), 0), 3600), lb: text(s["lb"], 80), nt: text(s["nt"], 80), nb: text(s["nb"], 60))
            }
        }
        return card
    }

    @objc func start(_ call: CAPPluginCall) {
        guard #available(iOS 16.2, *) else { call.reject("unsupported", "unsupported"); return }
        guard ActivityAuthorizationInfo().areActivitiesEnabled else { call.reject("disabled", "disabled"); return }
        let card = AykLivePlugin.card(call)
        guard card.workout || card.endsAt > Date().timeIntervalSince1970 * 1000 else { call.reject("past", "error"); return }
        let undo = AykLivePlugin.text(call.getString("undo"), 300)
        Task { @MainActor in
            switch await AykLiveCore.shared.start(card, undo: undo) {
            case .shown: call.resolve(["ok": true])
            case .pending: call.resolve(["pending": true])
            case .dismissed: call.resolve(["dismissed": true])
            case .failed(let message): call.reject(message, "error")
            }
        }
    }

    @objc func end(_ call: CAPPluginCall) {
        guard #available(iOS 16.2, *) else { call.resolve(); return }
        Task { @MainActor in
            if await AykLiveCore.shared.end() { call.resolve() } else { call.resolve(["pending": true]) }
        }
    }

    @objc func take(_ call: CAPPluginCall) {
        guard #available(iOS 16.2, *) else { call.resolve(["events": []]); return }
        Task { @MainActor in
            let events: [[String: Any]] = AykLiveCore.shared.pending().map {
                ["n": $0.n, "k": $0.k, "id": $0.id, "at": $0.at, "ends": $0.ends, "lb": $0.lb]
            }
            call.resolve(["events": events])
        }
    }

    @objc func ack(_ call: CAPPluginCall) {
        let upTo = call.getInt("upTo") ?? 0
        guard #available(iOS 16.2, *) else { call.resolve(); return }
        Task { @MainActor in
            AykLiveCore.shared.ack(upTo)
            call.resolve()
        }
    }
}
