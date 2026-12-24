import SwiftUI
import WidgetKit
import ActivityKit
import AppIntents

// v89 (Aşama 5), v98: kilit ekranında ve Dynamic Island'da antrenman kartı.
// Set sırasında: set, hareket, kilo × tekrar, "Seti tamamla". Dinlenirken: kalan süre, sıradaki set, geri al, +15 sn, Atla.
// Uygulama arka planda / kapalıyken de ilerler: süreleri sistem çizer, düğmeler AykLiveIntents.swift ile çalışır (iOS 17+).
// v99 animasyon: kartta yalnız sistemin geçişleri çalışır (contentTransition, transition); withAnimation / animation yok sayılır,
// hep açık ekranda hiçbiri oynamaz. Düğmelere .id / .transition verilmez: basarken düğme değişmesin.
@main
struct AykSayacBundle: WidgetBundle {
    // Sürüme göre dallanma gövdenin EN ÜSTÜNDE: paket içinde "if #available" eski iOS'ta çöküyordu (Apple forumu 759670, 762688)
    var body: some Widget {
        if #available(iOS 18.0, *) {
            return withControls
        }
        return basic
    }

    @WidgetBundleBuilder
    private var basic: some Widget {
        AykHomeWidget()
        AykSayacLive()
    }

    @available(iOS 18.0, *)
    @WidgetBundleBuilder
    private var withControls: some Widget {
        AykHomeWidget()
        AykSayacLive()
        AykWaterControl()
        AykWorkoutControl()
    }
}

struct AykSayacLive: Widget {
    var body: some WidgetConfiguration {
        ActivityConfiguration(for: AykSayacAttributes.self) { context in
            AykLockCard(card: AykCard(context.state, doneText: context.attributes.doneText, stale: context.isStale))
                .activityBackgroundTint(Color.black)
                .activitySystemActionForegroundColor(AykStyle.accent)
        } dynamicIsland: { context in
            let card = AykCard(context.state, doneText: context.attributes.doneText, stale: context.isStale)
            return DynamicIsland {
                DynamicIslandExpandedRegion(.leading) { AykCardHead(card: card).padding(.leading, 4) }
                DynamicIslandExpandedRegion(.trailing) { AykElapsed(since: card.state.since).padding(.trailing, 4) }
                DynamicIslandExpandedRegion(.bottom) { AykCardBody(card: card, bar: false) }
            } compactLeading: {
                AykCompactIcon(card: card)
            } compactTrailing: {
                AykCompactText(card: card)
            } minimal: {
                AykCompactIcon(card: card)
            }
            .widgetURL(card.link)
            .keylineTint(AykStyle.accent)
        }
    }
}

// Karta dokununca uygulama Antrenman'da açılır (SceneDelegate → AykEntryPlugin → 50-kisayol.js)
enum AykLinks {
    static let gym = URL(string: "aykplus://gym")
    static let finish = URL(string: "aykplus://finish")   // bütün setler tamam: kaydetme sorusu açılır
    static let nutrition = URL(string: "aykplus://nutrition")
}

// Kartın o anki hâli
struct AykCard {
    enum Phase { case rest, set, allDone, over }
    let state: AykSayacAttributes.ContentState
    let doneText: String
    let phase: Phase

    init(_ state: AykSayacAttributes.ContentState, doneText: String, stale: Bool) {
        self.state = state
        self.doneText = doneText
        if !stale && state.endsAt > Date() { phase = .rest }
        else if state.step != nil { phase = .set }          // dinlenme bitti: kart kendiliğinden set hâline döner
        else if state.doneHead != nil { phase = .allDone }
        else { phase = .over }                              // antrenmansız sayaç bitti
    }

    var link: URL? { phase == .allDone ? AykLinks.finish : AykLinks.gym }
    var icon: String {
        switch phase {
        case .rest, .over: return "timer"
        case .set: return "dumbbell.fill"
        case .allDone: return "checkmark"
        }
    }
    var head: String {
        switch phase {
        case .rest, .over: return state.head ?? state.title
        case .set: return state.step?.set ?? ""
        case .allDone: return state.doneHead ?? ""
        }
    }
    // Geri sayım aralığı: başlangıç bitişten sonra olamaz
    var range: ClosedRange<Date> { min(state.startedAt, state.endsAt)...state.endsAt }
}

struct AykLockCard: View {
    let card: AykCard
    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack(spacing: 8) {
                AykCardHead(card: card)
                Spacer(minLength: 8)
                AykElapsed(since: card.state.since)
            }
            AykCardBody(card: card, bar: true)
        }
        .padding(.horizontal, 16)
        .padding(.vertical, 12)
        .widgetURL(card.link)
    }
}

struct AykCardHead: View {
    let card: AykCard
    var body: some View {
        HStack(spacing: 6) {
            Image(systemName: card.icon).font(.system(size: 13, weight: .bold))
            Text(card.head).font(.system(size: 14, weight: .semibold)).lineLimit(1).minimumScaleFactor(0.8).contentTransition(.numericText())
            if card.phase == .rest, card.state.undo != nil {   // v99: basılan set kaydedildi
                Image(systemName: "checkmark.circle.fill").font(.system(size: 13, weight: .bold)).transition(.push(from: .leading)).accessibilityHidden(true)
            }
        }
        .foregroundColor(AykStyle.accent)
        .accessibilityElement(children: .combine)
    }
}

// Antrenmanın süresi
struct AykElapsed: View {
    let since: Date?
    var body: some View {
        if let since {
            (Text(Image(systemName: "clock")) + Text(" ") + Text(since, style: .timer))
                .font(.system(size: 13, weight: .medium).monospacedDigit())
                .foregroundColor(AykStyle.muted)
                .multilineTextAlignment(.trailing)
                .lineLimit(1)
                .frame(maxWidth: 92, alignment: .trailing)
        }
    }
}

struct AykCardBody: View {
    let card: AykCard
    let bar: Bool
    var body: some View {
        switch card.phase {
        case .rest: AykRestBody(card: card, bar: bar)
        case .set: AykSetBody(card: card)
        case .allDone: AykDoneBody(state: card.state)
        case .over: Text(card.doneText.isEmpty ? "0:00" : card.doneText).font(AykStyle.display(36)).foregroundColor(AykStyle.accent)
        }
    }
}

struct AykSetBody: View {
    let card: AykCard
    var body: some View {
        if let step = card.state.step {
            VStack(alignment: .leading, spacing: 6) {
                Text(step.ex).font(.system(size: 16, weight: .semibold)).foregroundColor(.white).lineLimit(1).minimumScaleFactor(0.75)
                    .id(step.ex).transition(.push(from: .bottom))   // v99: hareket değişince ad aşağıdan gelir
                if #available(iOS 17.0, *) {
                    // Dar ekranda önce düğmenin ✓ simgesi kalkar, kilo okunur kalır
                    ViewThatFits(in: .horizontal) {
                        AykSetRow(state: card.state, step: step, compact: false)
                        AykSetRow(state: card.state, step: step, compact: true)
                    }
                } else {
                    AykSetValue(text: step.val)
                }
            }
        }
    }
}

struct AykSetValue: View {
    let text: String
    var body: some View {
        Text(text).font(AykStyle.display(34)).foregroundColor(.white).lineLimit(1).minimumScaleFactor(0.5).contentTransition(.numericText())
    }
}

@available(iOS 17.0, *)
struct AykSetRow: View {
    let state: AykSayacAttributes.ContentState
    let step: AykSayacAttributes.SetInfo
    let compact: Bool
    var body: some View {
        HStack(spacing: compact ? 8 : 10) {
            AykSetValue(text: step.val).frame(minWidth: 0, idealWidth: 96, maxWidth: .infinity, alignment: .leading)
            AykUndoButton(state: state, width: 44)
            Button(intent: AykSetDoneIntent(step: step.id)) {
                HStack(spacing: 7) {
                    if !compact { Image(systemName: "checkmark").font(.system(size: 14, weight: .bold)) }
                    Text(state.labels?.complete ?? "Complete set").font(.system(size: 16, weight: .bold)).lineLimit(1)
                }
                .foregroundColor(AykStyle.onAccent)
                .padding(.horizontal, compact ? 12 : 18)
                .frame(height: 44)
                .background(AykStyle.accent, in: Capsule())
            }
            .buttonStyle(.plain)
            .fixedSize()
        }
    }
}

// Kilit ekranından basılan son seti geri alır; o set yoksa hiç çizilmez
@available(iOS 17.0, *)
struct AykUndoButton: View {
    let state: AykSayacAttributes.ContentState
    let width: CGFloat
    var body: some View {
        if let undo = state.undo {
            Button(intent: AykSetUndoIntent(step: undo)) {
                Image(systemName: "arrow.counterclockwise").font(.system(size: 16, weight: .semibold))
                    .foregroundColor(.white).frame(width: width, height: 44).background(AykStyle.elev, in: Capsule())
            }
            .buttonStyle(.plain)
            .accessibilityLabel(state.labels?.undo ?? "Undo")
        }
    }
}

struct AykRestBody: View {
    let card: AykCard
    let bar: Bool
    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            // Küçük ekranda uzun ad: iki satıra iner, ince çubuk kalkar (kart 160 pt'yi aşmaz)
            ViewThatFits(in: .horizontal) {
                AykRestTop(card: card, bar: bar, wrap: false)
                AykRestTop(card: card, bar: false, wrap: true)
            }
            if #available(iOS 17.0, *) { AykRestButtons(state: card.state) }
        }
    }
}

struct AykRestTop: View {
    let card: AykCard
    let bar: Bool
    let wrap: Bool
    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack(alignment: .center, spacing: 10) {
                VStack(alignment: .leading, spacing: 2) {
                    if let step = card.state.step {
                        Text(step.ex).font(.system(size: wrap ? 15 : 16, weight: .semibold)).foregroundColor(.white)
                            .lineLimit(wrap ? 2 : 1).minimumScaleFactor(wrap ? 0.8 : 1)
                        Text("\(step.set) · \(step.val)").font(.system(size: 14, weight: .medium)).foregroundColor(AykStyle.muted).lineLimit(1).minimumScaleFactor(0.8)
                            .contentTransition(.numericText())
                    } else if let next = card.state.next {
                        Text(next).font(.system(size: 15, weight: .semibold)).foregroundColor(.white).lineLimit(2).minimumScaleFactor(0.8)
                    }
                }
                Spacer(minLength: 6)
                Text(timerInterval: card.range, countsDown: true, showsHours: false)
                    .font(AykStyle.display(44))
                    .foregroundColor(AykStyle.accent)
                    .multilineTextAlignment(.trailing)
                    .lineLimit(1)
                    .minimumScaleFactor(0.6)
                    .fixedSize(horizontal: false, vertical: true)
                    .frame(width: 104, height: 40, alignment: .trailing)   // satır yüksekliği 53 pt; kart en çok 160 pt olabilir
            }
            .frame(minHeight: 40)
            if bar {
                ProgressView(timerInterval: card.range, countsDown: true, label: { EmptyView() }, currentValueLabel: { EmptyView() })
                    .progressViewStyle(.linear)
                    .tint(AykStyle.accent)
                    .frame(minWidth: 0, idealWidth: 100, maxWidth: .infinity)   // ViewThatFits çubuğun genişliğine takılmasın
            }
        }
    }
}

@available(iOS 17.0, *)
struct AykRestButtons: View {
    let state: AykSayacAttributes.ContentState
    var body: some View {
        HStack(spacing: 8) {
            AykUndoButton(state: state, width: 52)
            Button(intent: AykRestPlusIntent()) {
                Text(state.labels?.plus ?? "+15 sec").font(.system(size: 16, weight: .semibold)).lineLimit(1)
                    .foregroundColor(.white).frame(maxWidth: .infinity).frame(height: 44).background(AykStyle.elev, in: Capsule())
            }
            .buttonStyle(.plain)
            Button(intent: AykRestSkipIntent()) {
                Text(state.labels?.skip ?? "Skip").font(.system(size: 16, weight: .bold)).lineLimit(1)
                    .foregroundColor(.black).frame(maxWidth: .infinity).frame(height: 44).background(Color.white, in: Capsule())
            }
            .buttonStyle(.plain)
            .accessibilityLabel(state.labels?.skipLong ?? "Skip rest")
        }
    }
}

struct AykDoneBody: View {
    let state: AykSayacAttributes.ContentState
    var body: some View {
        HStack(spacing: 10) {
            VStack(alignment: .leading, spacing: 3) {
                Text(state.doneTitle ?? "").font(.system(size: 17, weight: .semibold)).foregroundColor(.white).lineLimit(1).minimumScaleFactor(0.75)
                Text(state.doneLine ?? "").font(.system(size: 14, weight: .medium)).foregroundColor(AykStyle.muted).lineLimit(1).minimumScaleFactor(0.8)
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            if #available(iOS 17.0, *) { AykUndoButton(state: state, width: 52) }
        }
    }
}

// Adanın küçük hâlleri: set sırasında halter + "2/4", dinlenirken azalan halka + süre
struct AykCompactIcon: View {
    let card: AykCard
    var body: some View {
        if card.phase == .rest {
            ProgressView(timerInterval: card.range, countsDown: true, label: { EmptyView() }, currentValueLabel: { EmptyView() })
                .progressViewStyle(.circular)
                .tint(AykStyle.accent)
                .frame(width: 20, height: 20)
        } else {
            Image(systemName: card.icon).font(.system(size: 14, weight: .bold)).foregroundColor(AykStyle.accent)
        }
    }
}

struct AykCompactText: View {
    let card: AykCard
    var body: some View {
        Group {
            switch card.phase {
            case .rest:
                Text(timerInterval: card.range, countsDown: true, showsHours: false).monospacedDigit().multilineTextAlignment(.trailing).frame(maxWidth: 46, alignment: .trailing)
            case .set: Text(card.state.step?.count ?? "").contentTransition(.numericText())
            case .allDone: Text("")
            case .over: Text(card.doneText).lineLimit(1).minimumScaleFactor(0.7).frame(maxWidth: 60)
            }
        }
        .font(.system(size: 14, weight: .semibold))
        .foregroundColor(AykStyle.accent)
    }
}
