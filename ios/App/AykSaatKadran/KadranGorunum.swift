import SwiftUI
import WidgetKit

// Kadran kısayolunun üç biçimi (Masaüstü "AYK+ Saat örnekleri", görsel 5). Tek renk kadranlarda da okunur: vurgulu parçalar widgetAccentable.
// Benzetici görüntüsü için saat uygulamasında da derlenir (SaatOrnek "kadran").
struct KadranGorunum: View {
    let bilgi: KadranBilgi?         // yok = telefondan plan gelmedi
    let aile: WidgetFamily

    private var halter: some View { Image(systemName: "dumbbell").fontWeight(.semibold).foregroundStyle(AykStyle.accent).widgetAccentable() }

    var body: some View {
        switch aile {
        case .accessoryCorner:
            halter.font(.system(size: 20))
                .widgetLabel { Text(bilgi?.ad ?? "AYK+") }
                .accessibilityLabel("AYK+ " + (bilgi?.ad ?? ""))
        case .accessoryRectangular:
            ViewThatFits(in: .vertical) {
                dikdortgen(ad: 30, alt: true)       // büyük saatler
                dikdortgen(ad: 25, alt: true)
                dikdortgen(ad: 25, alt: false)      // alçak kutulu kadranlar
            }
            .accessibilityElement(children: .combine)
        default:
            ZStack {
                AccessoryWidgetBackground()
                VStack(spacing: 3) {
                    halter.font(.system(size: 15))
                    Image("Logo").resizable().widgetAccentedRenderingMode(.accented).scaledToFit().frame(height: 8)
                }
            }
            .accessibilityElement(children: .ignore)
            .accessibilityLabel("AYK+")
        }
    }

    private func dikdortgen(ad: CGFloat, alt: Bool) -> some View {
        VStack(alignment: .leading, spacing: 1) {
            if bilgi != nil || alt {
                HStack(spacing: 4) {
                    halter
                    Text(bilgi.map { $0.en ? "Up next" : "Sıradaki" } ?? "AYK+").foregroundStyle(AykStyle.accent).widgetAccentable()
                }
                .font(.system(size: 13, weight: .semibold)).lineLimit(1)
            }
            if let b = bilgi {
                Text(b.ad.uppercased(with: Locale(identifier: b.en ? "en_US" : "tr_TR")))
                    .font(AykStyle.display(ad)).foregroundStyle(.white).lineLimit(1).minimumScaleFactor(0.36)      // 30 pt'den de 25 pt'deki kadar küçülebilsin
                if alt { altSatir(b).font(.system(size: 13, weight: .medium)).lineLimit(1).minimumScaleFactor(0.8) }
            } else {
                Text("kadran.bos").font(.system(size: 14, weight: .semibold)).foregroundStyle(.white).lineLimit(2).minimumScaleFactor(0.8)
            }
        }
        .fixedSize(horizontal: false, vertical: true)
        .frame(maxWidth: .infinity, alignment: .leading)
    }

    private func altSatir(_ b: KadranBilgi) -> Text {
        let sayi = { (n: Int) -> Text in Text(verbatim: "\(n)").foregroundStyle(.white) }
        let yazi = { (s: String) -> Text in Text(verbatim: s).foregroundStyle(AykStyle.muted) }
        return sayi(b.hareket) + yazi(b.en ? " exercise\(b.hareket == 1 ? "" : "s") · ~" : " hareket · ~") + sayi(b.dk) + yazi(b.en ? " min" : " dk")
    }
}
