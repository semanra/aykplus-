import Foundation
import ActivityKit
import UserNotifications

// v98: kilit ekranı kartının kaydı ve kuralları. JS karşılığı: src/app/57-kilit-ekrani.js (kuralları tests/test_v98_kilit.py denetler).
//  • JS kalan BÜTÜN setleri baştan verir (steps); düğmeye basılınca uygulamanın sayfası çalışmasa da kart sıradaki sete geçer.
//  • Her basış sıra numarasıyla "events" içinde saklanır; JS alıp diske yazınca ack ile silinir. Uygulama kapansa da kaybolmaz.
//  • İşlenmemiş istek varken JS'in gönderdiği plan / kapatma kabul edilmez (JS'in bilgisi eskidir).
//  • Kart değiştikten sonraki ilk 3 saniyede "Seti tamamla" sayılmaz (üst üste basma).
// Kayıt uygulamanın kendi UserDefaults'unda; yalnız set adları, kilo / tekrar yazısı ve saatler durur.
@available(iOS 16.2, *)
@MainActor
final class AykLiveCore {
    static let shared = AykLiveCore()

    struct Step: Codable {
        var id: String
        var ex: String
        var set: String
        var n: String
        var val: String
        var rest: Double      // bu setten sonraki dinlenme (sn), 0 = yok
        var lb: String        // sayacın kayıttaki adı ("Dinlenme • Bench Press")
        var nt: String        // dinlenme bitince bildirimin başlığı ve yazısı
        var nb: String
    }
    struct Event: Codable {
        var n: Int
        var k: String         // done | undo | rest
        var id: String
        var at: Double        // ms
        var ends: Double      // bu istekten sonra dinlenmenin bitişi (ms), 0 = dinlenme yok
        var lb: String
    }
    struct Card: Codable {
        var steps: [Step] = []
        var workout = false
        var since: Double = 0
        var startedAt: Double = 0
        var endsAt: Double = 0
        var changedAt: Double = 0
        var title = ""
        var next = ""
        var head = ""
        var restHead = ""
        var lb = ""
        var nt = ""
        var nb = ""
        var doneText = ""
        var doneHead = ""
        var doneTitle = ""
        var doneLine = ""
        var labels = AykSayacAttributes.Labels(complete: "Complete set", plus: "+15 sec", skip: "Skip", skipLong: "Skip rest", undo: "Undo")
    }
    struct Store: Codable {
        var seq = 0
        var events: [Event] = []
        var card: Card?
        var prev: Step?           // geri alınabilecek set (yalnız kilit ekranından tamamlanan son set)
        var prevCard: String?     // kullanıcının elle kaldırdığı kart (antrenmanın başlangıç anı)
    }

    private static let key = "aykLive"
    private static let notificationId = "7001"      // 45-sayac-yerel.js NT_NOTIF_ID ile aynı
    private static let guardMs: Double = 3000
    // Atla ve geri al'dan sonra yalnız çift dokunuşu önleyecek kadar: hemen basılan "Seti tamamla" sessizce kaybolmasın
    private static let shortGuardMs: Double = 1000

    private var store: Store
    private var chain: Task<Void, Never>?
    // Yeni istek var: açık sayfa varsa haber verilir (AykLivePlugin)
    var onEvent: (() -> Void)?

    private init() {
        if let data = UserDefaults.standard.data(forKey: Self.key), let saved = try? JSONDecoder().decode(Store.self, from: data) {
            store = saved
        } else {
            store = Store()
        }
    }

    private func save() {
        if let data = try? JSONEncoder().encode(store) { UserDefaults.standard.set(data, forKey: Self.key) }
    }
    private var now: Double { Date().timeIntervalSince1970 * 1000 }

    // MARK: Düğmeler

    func complete(_ id: String) async {
        let at = now
        guard var card = store.card, let step = card.steps.first, step.id == id,
              card.endsAt <= at, at - max(card.changedAt, card.endsAt) >= Self.guardMs else { await render(); return }
        card.steps.removeFirst()
        store.prev = step
        card.startedAt = at
        card.changedAt = at
        card.endsAt = step.rest > 0 ? at + step.rest * 1000 : 0
        card.head = card.restHead
        card.title = ""
        card.next = ""
        card.lb = step.lb
        card.nt = step.nt
        card.nb = step.nb
        store.card = card
        push("done", id: id, at: at, ends: card.endsAt, lb: step.lb)
        notifySchedule(card)
        await render()
    }

    func undo(_ id: String) async {
        let at = now
        guard var card = store.card, let step = store.prev, step.id == id else { await render(); return }
        card.steps.insert(step, at: 0)
        store.prev = nil
        card.endsAt = 0
        card.changedAt = at - (Self.guardMs - Self.shortGuardMs)
        store.card = card
        push("undo", id: id, at: at, ends: 0, lb: "")
        notifySchedule(card)
        await render()
    }

    func plus() async {
        let at = now
        guard var card = store.card, card.endsAt > at else { await render(); return }
        card.endsAt += 15_000
        store.card = card
        push("rest", id: "", at: at, ends: card.endsAt, lb: card.lb)
        notifySchedule(card)
        await render()
    }

    func skip() async {
        let at = now
        guard var card = store.card, card.endsAt > at else { await render(); return }
        card.endsAt = 0
        card.changedAt = at - (Self.guardMs - Self.shortGuardMs)
        store.card = card.workout ? card : nil
        push("rest", id: "", at: at, ends: 0, lb: "")
        notifySchedule(card)
        await render()
    }

    private func push(_ kind: String, id: String, at: Double, ends: Double, lb: String) {
        store.seq += 1
        store.events.append(Event(n: store.seq, k: kind, id: id, at: at, ends: ends, lb: lb))
        save()
        onEvent?()
    }

    // MARK: Uygulama (AykLivePlugin)

    enum StartResult: Sendable { case shown, pending, dismissed, failed(String) }

    func start(_ fresh: Card, undo: String) async -> StartResult {
        guard store.events.isEmpty else { onEvent?(); return .pending }
        var card = fresh
        let at = now
        if let old = store.card, old.steps.first?.id == card.steps.first?.id, (old.endsAt > at) == (card.endsAt > at) {
            card.changedAt = old.changedAt
            // süren aynı dinlenmenin çubuğu baştan başlamasın
            if card.endsAt > at, abs(old.endsAt - card.endsAt) < 20_000, old.startedAt > 0 { card.startedAt = old.startedAt }
        } else {
            card.changedAt = at
        }
        if card.startedAt == 0 { card.startedAt = at }
        if store.prev?.id != undo { store.prev = nil }
        store.card = card
        let session = card.workout ? String(Int(card.since)) : ""
        let state = content(card)
        let doneText = card.doneText
        return await enqueue { [self] () -> StartResult in
            defer { save() }
            let open = Activity<AykSayacAttributes>.activities.filter { $0.activityState == .active || $0.activityState == .stale }
            if let first = open.first {
                await first.update(state)
                for extra in open.dropFirst() { await extra.end(nil, dismissalPolicy: .immediate) }
                store.prevCard = session.isEmpty ? store.prevCard : session
            } else if !session.isEmpty, store.prevCard == session {
                return .dismissed   // kullanıcı bu antrenmanın kartını kaldırmış: yeniden açılmaz
            } else {
                do {
                    _ = try Activity.request(attributes: AykSayacAttributes(doneText: doneText), content: state, pushType: nil)
                    if !session.isEmpty { store.prevCard = session }
                } catch { return .failed(error.localizedDescription) }
            }
            return .shown
        }
    }

    // false: işlenmemiş istek var, kart kapatılmadı
    func end() async -> Bool {
        guard store.events.isEmpty else { onEvent?(); return false }
        store.card = nil
        store.prev = nil
        store.prevCard = nil
        save()
        await render()
        return true
    }

    func pending() -> [Event] { store.events }

    func ack(_ upTo: Int) {
        store.events.removeAll { $0.n <= upTo }
        save()
    }

    // MARK: Kart

    private func content(_ card: Card) -> ActivityContent<AykSayacAttributes.ContentState> {
        let resting = card.endsAt > now
        let start = Date(timeIntervalSince1970: (card.startedAt > 0 ? card.startedAt : now) / 1000)
        var state = AykSayacAttributes.ContentState(startedAt: start, endsAt: resting ? Date(timeIntervalSince1970: card.endsAt / 1000) : start,
                                                    title: card.title, next: card.next.isEmpty ? nil : card.next)
        state.head = card.head.isEmpty ? nil : card.head
        state.labels = card.labels
        if card.workout {
            state.since = Date(timeIntervalSince1970: card.since / 1000)
            state.doneHead = card.doneHead
            state.doneTitle = card.doneTitle
            state.doneLine = card.doneLine
            if let s = card.steps.first { state.step = AykSayacAttributes.SetInfo(id: s.id, ex: s.ex, set: s.set, count: s.n, val: s.val) }
            state.undo = store.prev?.id
        }
        // Dinlenme bitince iOS kartı "eski" sayar ve yeniden çizer: görünüm kendiliğinden set hâline döner
        return ActivityContent(state: state, staleDate: resting ? state.endsAt : nil)
    }

    private func render() async {
        save()
        let state = store.card.map { content($0) }
        await enqueue {
            for a in Activity<AykSayacAttributes>.activities {
                if let state { await a.update(state) } else { await a.end(nil, dismissalPolicy: .immediate) }
            }
        }
    }

    // Kart işlemleri SIRAYLA çalışır (v89 inceleme bulgusu: sırasız koşunca "başlat → bitir" tersine dönüyordu)
    private func enqueue<T: Sendable>(_ op: @escaping @MainActor () async -> T) async -> T {
        let before = chain
        let task = Task { @MainActor () -> T in
            await before?.value
            return await op()
        }
        chain = Task { _ = await task.value }
        return await task.value
    }

    // MARK: Bildirim (uygulamanın sayfası çalışmıyorken; çalışınca JS aynı kimlikle yeniden kurar)

    private func notifySchedule(_ card: Card) {
        let center = UNUserNotificationCenter.current()
        center.removePendingNotificationRequests(withIdentifiers: [Self.notificationId])
        center.removeDeliveredNotifications(withIdentifiers: [Self.notificationId])
        let left = (card.endsAt - now) / 1000
        guard left > 1, !card.nt.isEmpty else { return }
        let body = UNMutableNotificationContent()
        body.title = card.nt
        body.body = card.nb
        body.sound = .default
        center.add(UNNotificationRequest(identifier: Self.notificationId, content: body,
                                         trigger: UNTimeIntervalNotificationTrigger(timeInterval: left, repeats: false)))
    }
}
