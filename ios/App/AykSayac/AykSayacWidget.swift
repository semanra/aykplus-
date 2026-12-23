import SwiftUI
import WidgetKit
import ActivityKit

// v89 (Aşama 5): kilit ekranında ve Dynamic Island'da dinlenme geri sayımı.
// Uygulama arka planda / kapalıyken de saniye saniye ilerler (Text(timerInterval:) sistem tarafından çizilir).
private let aykAccent = Color(red: 31 / 255, green: 209 / 255, blue: 193 / 255)   // #1FD1C1

@main
struct AykSayacBundle: WidgetBundle {
    var body: some Widget {
        AykSayacLive()
    }
}

struct AykSayacLive: Widget {
    var body: some WidgetConfiguration {
        ActivityConfiguration(for: AykSayacAttributes.self) { context in
            AykSayacLockView(state: context.state, doneText: context.attributes.doneText, stale: context.isStale)
                .activityBackgroundTint(Color.black)
                .activitySystemActionForegroundColor(aykAccent)
        } dynamicIsland: { context in
            DynamicIsland {
                DynamicIslandExpandedRegion(.leading) {
                    Image(systemName: "timer").foregroundColor(aykAccent).font(.title2)
                }
                DynamicIslandExpandedRegion(.center) {
                    Text(context.state.title).font(.headline).lineLimit(1)
                }
                DynamicIslandExpandedRegion(.trailing) {
                    AykSayacTime(state: context.state, doneText: context.attributes.doneText, stale: context.isStale).font(.title2.monospacedDigit().weight(.bold)).foregroundColor(aykAccent)
                }
            } compactLeading: {
                Image(systemName: "timer").foregroundColor(aykAccent)
            } compactTrailing: {
                AykSayacTime(state: context.state, doneText: context.attributes.doneText, stale: context.isStale).monospacedDigit().foregroundColor(aykAccent).frame(maxWidth: 52)
            } minimal: {
                Image(systemName: "timer").foregroundColor(aykAccent)
            }
        }
    }
}

// Geri sayım: başlangıç ≤ bitiş olmalı (aksi hâlde aralık geçersiz olur). Bitince (stale) "BİTTİ!" yazar.
struct AykSayacTime: View {
    let state: AykSayacAttributes.ContentState
    let doneText: String
    let stale: Bool
    var body: some View {
        if stale || state.endsAt <= Date() {
            Text(doneText.isEmpty ? "0:00" : doneText)
        } else {
            Text(timerInterval: min(state.startedAt, state.endsAt)...state.endsAt, countsDown: true)
        }
    }
}

struct AykSayacLockView: View {
    let state: AykSayacAttributes.ContentState
    let doneText: String
    let stale: Bool
    var body: some View {
        HStack(spacing: 14) {
            Image(systemName: "timer").font(.system(size: 28, weight: .semibold)).foregroundColor(aykAccent)
            VStack(alignment: .leading, spacing: 2) {
                Text("AYK+").font(.caption.weight(.bold)).foregroundColor(.gray)
                Text(state.title).font(.headline).foregroundColor(.white).lineLimit(state.next == nil ? 2 : 1).minimumScaleFactor(0.8)
                if let next = state.next {
                    Text(next).font(.subheadline.weight(.semibold)).foregroundColor(Color(white: 0.8)).lineLimit(1).minimumScaleFactor(0.8)
                }
            }
            Spacer(minLength: 8)
            AykSayacTime(state: state, doneText: doneText, stale: stale)
                .font(.system(size: 36, weight: .heavy).monospacedDigit())
                .foregroundColor(aykAccent)
                .multilineTextAlignment(.trailing)
                .frame(maxWidth: 120, alignment: .trailing)
        }
        .padding(.horizontal, 18)
        .padding(.vertical, 14)
    }
}
