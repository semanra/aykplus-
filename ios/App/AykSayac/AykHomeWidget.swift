import SwiftUI
import WidgetKit

// v98: ana ekran widget'ı. Yazılar uygulamadan hazır gelir (58-widget.js → AykShared.widgetJSON); burada hesap yapılmaz.
// Küçük: kalan kalori + protein. Orta: aynısı + sıradaki antrenman. Gün dönünce (flip) boş gün hâline kendisi geçer.

struct AykWidgetData: Decodable {
    struct Food: Decodable {
        var label: String
        var over: Bool
        var kcal: String
        var kcalBar: Double
        var pro: String
        var proDone: Bool
        var proBar: Double
    }
    struct Gym: Decodable {
        var kind: String      // next | rest | done
        var label: String
        var next: String
        var name: String
        var sub: String
    }
    struct Day: Decodable {
        var food: Food
        var gym: Gym
    }
    var flip: Double
    var unit: String
    var protein: String
    var today: Day
    var fresh: Day

    static func load() -> AykWidgetData? {
        guard let json = AykShared.widgetJSON, let data = json.data(using: .utf8) else { return nil }
        return try? JSONDecoder().decode(AykWidgetData.self, from: data)
    }
    // Widget eklerken görünen örnek
    static let sample: AykWidgetData = {
        let day = Day(food: Food(label: String(localized: "Remaining"), over: false, kcal: 1240.formatted(), kcalBar: 0.5, pro: String(localized: "84 g left"), proDone: false, proBar: 0.52),
                      gym: Gym(kind: "next", label: String(localized: "Up next"), next: "", name: String(localized: "UPPER BODY A"), sub: ""))
        return AykWidgetData(flip: 0, unit: "kcal", protein: "Protein", today: day, fresh: day)
    }()
}

struct AykHomeEntry: TimelineEntry {
    let date: Date
    let data: AykWidgetData?
    let day: AykWidgetData.Day?
}

struct AykHomeProvider: TimelineProvider {
    func placeholder(in context: Context) -> AykHomeEntry {
        AykHomeEntry(date: Date(), data: .sample, day: AykWidgetData.sample.today)
    }
    func getSnapshot(in context: Context, completion: @escaping (AykHomeEntry) -> Void) {
        let now = Date()
        if let data = AykWidgetData.load() {
            completion(entry(data, at: now))
        } else {
            completion(context.isPreview ? placeholder(in: context) : AykHomeEntry(date: now, data: nil, day: nil))
        }
    }
    func getTimeline(in context: Context, completion: @escaping (Timeline<AykHomeEntry>) -> Void) {
        let now = Date()
        guard let data = AykWidgetData.load() else {
            completion(Timeline(entries: [AykHomeEntry(date: now, data: nil, day: nil)], policy: .never))
            return
        }
        var entries = [entry(data, at: now)]
        let flip = Date(timeIntervalSince1970: data.flip / 1000)
        if flip > now { entries.append(entry(data, at: flip)) }
        completion(Timeline(entries: entries, policy: .never))   // sonrası uygulama açılınca yenilenir
    }
    private func entry(_ data: AykWidgetData, at date: Date) -> AykHomeEntry {
        AykHomeEntry(date: date, data: data, day: date.timeIntervalSince1970 * 1000 < data.flip ? data.today : data.fresh)
    }
}

struct AykHomeWidget: Widget {
    var body: some WidgetConfiguration {
        StaticConfiguration(kind: AykShared.widgetKind, provider: AykHomeProvider()) { entry in
            AykHomeView(entry: entry)
        }
        .configurationDisplayName("Today")
        .description("Remaining calories, protein and your next workout.")
        .supportedFamilies([.systemSmall, .systemMedium])
        .contentMarginsDisabled()
    }
}

// Beslenme ekranının renkleri (aydınlık / koyu)
struct AykPalette {
    let dark: Bool
    var card: Color { dark ? AykStyle.hex(0x0E1210) : .white }
    var text: Color { dark ? AykStyle.hex(0xF8FAFC) : AykStyle.hex(0x0F172A) }
    var muted: Color { dark ? AykStyle.hex(0x94A3B8) : AykStyle.hex(0x475569) }
    var accent: Color { dark ? AykStyle.hex(0x22C55E) : AykStyle.hex(0x059669) }
    var protein: Color { dark ? AykStyle.hex(0x58B9F7) : AykStyle.hex(0x0369A1) }
    var over: Color { dark ? AykStyle.hex(0xFB7185) : AykStyle.hex(0xBE123C) }
    var track: Color { dark ? AykStyle.hex(0x2A332E) : AykStyle.hex(0xDFE4DD) }
    var gym: Color { dark ? AykStyle.hex(0x1FD1C1) : AykStyle.hex(0x0E7C72) }
    var line: Color { dark ? Color.white.opacity(0.08) : Color.black.opacity(0.08) }
}

struct AykHomeView: View {
    @Environment(\.widgetFamily) private var family
    @Environment(\.colorScheme) private var scheme
    let entry: AykHomeEntry
    var body: some View {
        let colors = AykPalette(dark: scheme == .dark)
        content(colors).aykWidgetBackground(colors.card)
    }
    @ViewBuilder private func content(_ colors: AykPalette) -> some View {
        if let data = entry.data, let day = entry.day {
            if family == .systemMedium {
                HStack(spacing: 0) {
                    link(AykLinks.nutrition) { AykFoodPane(food: day.food, unit: data.unit, protein: data.protein, colors: colors).padding(.trailing, 16) }
                    Rectangle().fill(colors.line).frame(width: 1)
                    link(AykLinks.gym) { AykGymPane(gym: day.gym, colors: colors).padding(.leading, 16) }
                }
                .padding(16)
            } else {
                AykFoodPane(food: day.food, unit: data.unit, protein: data.protein, colors: colors).padding(16).widgetURL(AykLinks.nutrition)
            }
        } else {
            let layout = family == .systemMedium ? AnyLayout(HStackLayout(spacing: 16)) : AnyLayout(VStackLayout(alignment: .leading, spacing: 10))
            layout {
                AykLogoTile()
                Text("Open AYK+ once to see your numbers here.").font(.system(size: 14, weight: .semibold)).foregroundColor(colors.text).minimumScaleFactor(0.8)
            }
            .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .leading)
            .padding(16)
        }
    }
    @ViewBuilder private func link<V: View>(_ url: URL?, @ViewBuilder _ view: () -> V) -> some View {
        if let url { Link(destination: url, label: view) } else { view() }
    }
}

// Uygulamanın simgesi (dosya yerine çizilir). iOS'un renkli görünümünde renkler kalkar: zemin soluk, yazı düz
struct AykLogoTile: View {
    @Environment(\.widgetRenderingMode) private var mode
    var body: some View {
        let full = mode == .fullColor
        let name: Color = full ? .white : .primary
        let plus: Color = full ? AykStyle.hex(0x1FD1C1) : .primary
        let ground: Color = full ? .black : Color.primary.opacity(0.2)
        (Text(verbatim: "AYK").foregroundColor(name) + Text(verbatim: "+").foregroundColor(plus))
            .font(AykStyle.display(22)).lineLimit(1).fixedSize()
            .frame(width: 60, height: 60)
            .background(ground, in: RoundedRectangle(cornerRadius: 14, style: .continuous))
            .accessibilityHidden(true)
    }
}

struct AykFoodPane: View {
    let food: AykWidgetData.Food
    let unit: String
    let protein: String
    let colors: AykPalette
    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            HStack {
                Text(food.label).font(.system(size: 13, weight: .semibold)).foregroundColor(food.over ? colors.over : colors.muted)
                Spacer(minLength: 4)
                Image(systemName: "fork.knife").font(.system(size: 13, weight: .semibold)).foregroundColor(food.over ? colors.over : colors.accent)
                    .accessibilityHidden(true)
            }
            Spacer(minLength: 2)
            HStack(alignment: .firstTextBaseline, spacing: 4) {
                Text(food.kcal).font(AykStyle.display(44)).foregroundColor(colors.text).lineLimit(1).minimumScaleFactor(0.6)
                Text(unit).font(.system(size: 12, weight: .medium)).foregroundColor(colors.muted).fixedSize()
            }
            AykBar(value: food.kcalBar, color: food.over ? colors.over : colors.accent, track: colors.track)
            Spacer(minLength: 8)
            HStack(spacing: 4) {
                Text(protein).font(.system(size: 13, weight: .semibold)).foregroundColor(colors.muted).lineLimit(1).fixedSize()
                Spacer(minLength: 4)
                if food.proDone { Image(systemName: "checkmark").font(.system(size: 10, weight: .bold)).foregroundColor(colors.text) }
                Text(food.pro).font(.system(size: 15, weight: .bold)).foregroundColor(colors.text).lineLimit(1).minimumScaleFactor(0.6)
            }
            .padding(.bottom, 4)
            AykBar(value: food.proBar, color: colors.protein, track: colors.track)
        }
        .accessibilityElement(children: .combine)
    }
}

struct AykBar: View {
    @Environment(\.widgetRenderingMode) private var mode
    let value: Double
    let color: Color
    let track: Color
    var body: some View {
        GeometryReader { g in
            ZStack(alignment: .leading) {
                // Renkli (tinted) görünümde iOS renkleri kaldırır: zemin soluk kalsın diye saydam çizilir
                Capsule().fill(mode == .fullColor ? track : Color.primary.opacity(0.3))
                if value > 0 { Capsule().fill(color).frame(width: max(7, g.size.width * min(1, value))).widgetAccentable() }
            }
        }
        .frame(height: 7)
        .accessibilityHidden(true)
    }
}

struct AykGymPane: View {
    let gym: AykWidgetData.Gym
    let colors: AykPalette
    private var icon: String { gym.kind == "done" ? "checkmark" : gym.kind == "rest" ? "moon.fill" : "dumbbell.fill" }
    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            HStack(spacing: 6) {
                Image(systemName: icon).font(.system(size: 12, weight: .bold)).foregroundColor(colors.gym).accessibilityHidden(true)
                Text(gym.label).font(.system(size: 13, weight: .semibold)).foregroundColor(colors.muted).lineLimit(1).minimumScaleFactor(0.8)
            }
            Spacer(minLength: 4)
            if !gym.next.isEmpty { Text(gym.next).font(.system(size: 13, weight: .medium)).foregroundColor(colors.muted) }
            Text(gym.name).font(AykStyle.display(28)).foregroundColor(colors.text).lineLimit(2).minimumScaleFactor(0.75)
            if !gym.sub.isEmpty { Text(gym.sub).font(.system(size: 13, weight: .medium)).foregroundColor(colors.muted).lineLimit(1).minimumScaleFactor(0.8).padding(.top, 2) }
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .leading)
        .accessibilityElement(children: .combine)
    }
}

extension View {
    // iOS 17+: zemin sisteme bildirilir (renkli / saydam görünümde kendisi kaldırır); iOS 16: düz zemin
    @ViewBuilder func aykWidgetBackground(_ color: Color) -> some View {
        if #available(iOS 17.0, *) {
            containerBackground(for: .widget) { color }
        } else {
            frame(maxWidth: .infinity, maxHeight: .infinity).background(color)
        }
    }
}
