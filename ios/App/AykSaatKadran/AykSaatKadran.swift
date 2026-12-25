import SwiftUI
import WidgetKit

// Kadran kısayolu: dokununca AYK+ saatte açılır. Bilgiyi saat uygulaması yazar (SaatModel.kadranYaz) ve değişince yeniden çizdirir.
// Seyrek kendi yenilemesi yalnız kaçan bir çizimi toparlar (ör. saat yeniden başlayıp kilidi açılmadan boş okunan bilgi).
@main
struct AykSaatKadran: Widget {
    var body: some WidgetConfiguration {
        StaticConfiguration(kind: KadranBilgi.tur, provider: KadranKaynak()) { an in
            KadranKoku(bilgi: an.bilgi).containerBackground(.clear, for: .widget)
        }
        .configurationDisplayName("AYK+")
        .description("kadran.aciklama")
        .supportedFamilies([.accessoryCorner, .accessoryCircular, .accessoryRectangular])
    }
}

struct KadranKoku: View {
    let bilgi: KadranBilgi?
    @Environment(\.widgetFamily) private var aile
    var body: some View { KadranGorunum(bilgi: bilgi, aile: aile) }
}

struct KadranAni: TimelineEntry {
    let date: Date
    let bilgi: KadranBilgi?
}

struct KadranKaynak: TimelineProvider {
    private var ornek: KadranBilgi {
        let en = !(Locale.preferredLanguages.first ?? "en").hasPrefix("tr")
        return KadranBilgi(ad: en ? "Upper Body A" : "Üst Vücut A", hareket: 6, dk: 55, en: en)
    }
    func placeholder(in context: Context) -> KadranAni { KadranAni(date: Date(), bilgi: ornek) }
    func getSnapshot(in context: Context, completion: @escaping (KadranAni) -> Void) {
        completion(KadranAni(date: Date(), bilgi: KadranBilgi.oku() ?? (context.isPreview ? ornek : nil)))
    }
    func getTimeline(in context: Context, completion: @escaping (Timeline<KadranAni>) -> Void) {
        let b = KadranBilgi.oku()
        completion(Timeline(entries: [KadranAni(date: Date(), bilgi: b)], policy: .after(Date().addingTimeInterval(b == nil ? 1800 : 6 * 3600))))
    }
}
