import SwiftUI
import WatchKit

// Saat ekranlarının ölçüleri, renkleri ve ortak parçaları (tasarım A "Sayı önde", docs/PLAN-watch.md §3).
// Ölçüler üç boyda çizildi (40 / 45 / 49 mm); aradaki boylar genişliğe göre orantılanır. Yazı tipi AykStyle.display.

struct Olcu: Equatable {
    var en: CGFloat = 198
    var boy: CGFloat = 242
    var saatY: CGFloat = 21.5       // sistem saatinin (12:36) dikey ortası: başlık da bu hizada durur
    var ust: CGFloat { saatY + 13 } // sistem saatinin durduğu üst şerit; içerik buradan başlar

    private func ara(_ k: CGFloat, _ o: CGFloat, _ b: CGFloat) -> CGFloat {
        if en <= 198 {
            let t: CGFloat = max(0, en - 162) / 36
            return k + (o - k) * t
        }
        let t: CGFloat = min(1, (en - 198) / 13)
        return o + (b - o) * t
    }
    var kucuk: Bool { en < 170 }    // 40 mm
    var kenar: CGFloat { ara(7, 9, 11) }
    var baslikX: CGFloat { ara(14, 19, 23) }
    var ic: CGFloat { baslikX - kenar - 4 }
    var alt: CGFloat { ara(5, 8, 10) }
    var baslikYazi: CGFloat { ara(14, 15.5, 16) }
    var dugme: CGFloat { ara(44, 50, 52) }
    var ad: CGFloat { ara(15, 17, 18) }
    var bilgi: CGFloat { ara(12.5, 14, 14.5) }
    var deger: CGFloat { ara(52, 66, 70) }
    var sure: CGFloat { ara(72, 90, 96) }
    var genis: CGFloat { en - 2 * kenar }

    /// Sistemin güvenli alanı saatten epey aşağıda biter; hepsi boş bırakılırsa 40 mm'de içerik sığmaz. Saatin ortası güvenli alandan
    /// hesaplanır (benzetici görüntülerinde ölçüldü: 40 mm 39,7 → 15,5 · 49 mm 54,5 → 27); alışılmadık değerde çizimdeki ölçü kullanılır.
    init(en: CGFloat, boy: CGFloat, guvenliUst: CGFloat) {
        self.en = en
        self.boy = boy
        saatY = guvenliUst >= 34 && guvenliUst <= 62 ? guvenliUst * 0.777 - 15.3 : ara(15.5, 21.5, 27.5)
    }
    init() {}
}

private struct OlcuAnahtar: EnvironmentKey { static let defaultValue = Olcu() }
private struct AzaltAnahtar: EnvironmentKey { static let defaultValue = false }
private struct PaletAnahtar: EnvironmentKey { static let defaultValue = Palet.antrenman }
extension EnvironmentValues {
    var olcu: Olcu { get { self[OlcuAnahtar.self] } set { self[OlcuAnahtar.self] = newValue } }
    /// Hareketi Azalt açık ya da ekran kısık (bilek aşağıda): kayma, büyüme ve sayma yok
    var sakin: Bool { get { self[AzaltAnahtar.self] } set { self[AzaltAnahtar.self] = newValue } }
    /// Ortak parçaların (başlık, çizgi, çubuk, düğme) rengi: antrenmanda turkuaz, esnemede elektrik mor
    var palet: Palet { get { self[PaletAnahtar.self] } set { self[PaletAnahtar.self] = newValue } }
}

struct Palet: Equatable, Sendable {
    var vurgu: Color, ustu: Color, kisik: Color, koyu: Color, bos: Color, kart: Color
    static let antrenman = Palet(vurgu: Renk.vurgu, ustu: Renk.vurguUstu, kisik: Renk.vurguKisik, koyu: Renk.koyu, bos: Renk.bos, kart: Renk.kart)
    /// Telefondaki Mobilite'nin renkleri (body.theme-mob)
    static let esneme = Palet(vurgu: AykStyle.hex(0xA364FF), ustu: AykStyle.hex(0x17062E), kisik: AykStyle.hex(0x8455CC), koyu: AykStyle.hex(0x2A2738), bos: AykStyle.hex(0x2E2A40), kart: AykStyle.hex(0x171522))
}

enum Renk {
    static let vurgu = AykStyle.accent, vurguUstu = AykStyle.onAccent
    static let vurguKisik = AykStyle.hex(0x138A80), panel = AykStyle.hex(0x0B2624)
    static let kart = AykStyle.hex(0x1B1B1E), satir = AykStyle.hex(0x17171A), koyu = AykStyle.elev, bos = AykStyle.hex(0x2E2E33)
    static let soluk = AykStyle.muted, silik = AykStyle.hex(0x8B8B93), acik = AykStyle.hex(0xD4D4D8)
    static let kisikYazi = AykStyle.hex(0xA9A9B1), kisikSilik = AykStyle.hex(0x7C7C84), kisikCizgi = AykStyle.hex(0x3A3A40)
    static let nabiz = AykStyle.hex(0xFF4D57)
    static let zorluk = [AykStyle.hex(0x4ADE80), AykStyle.hex(0x1FD1C1), AykStyle.hex(0xFBBF24), AykStyle.hex(0xFF7A7F)]
}

enum Canli {
    static let gecis = Animation.timingCurve(0.2, 0.8, 0.2, 1, duration: 0.32)
    static let alttan = Animation.timingCurve(0.2, 0.8, 0.2, 1, duration: 0.42)
    static let rakam = Animation.easeOut(duration: 0.26)
    static let soluk = Animation.easeOut(duration: 0.24)
}

/// Sayı yazısıyla aynı açıda eğik kutu (14°)
struct Egik: Shape {
    var oran: CGFloat = 1
    var animatableData: CGFloat { get { oran } set { oran = newValue } }
    func path(in r: CGRect) -> Path {
        let kay = r.height * 0.249, w = max(0, r.width - kay) * min(1, max(0, oran))
        var p = Path()
        p.move(to: CGPoint(x: r.minX + kay, y: r.minY))
        p.addLine(to: CGPoint(x: r.minX + kay + w, y: r.minY))
        p.addLine(to: CGPoint(x: r.minX + w, y: r.maxY))
        p.addLine(to: CGPoint(x: r.minX, y: r.maxY))
        p.closeSubpath()
        return p
    }
}

/// Setlerin çizgisi: dolu = yapıldı, beyaz = sıradaki
struct SetCizgisi: View {
    enum Hal: Equatable { case yapildi, simdi, bos }
    let haller: [Hal]
    @Environment(\.olcu) private var o
    @Environment(\.palet) private var palet
    @Environment(\.isLuminanceReduced) private var kisik
    var body: some View {
        HStack(spacing: 2) {
            ForEach(haller.indices, id: \.self) { i in
                let h = haller[i]
                if kisik {
                    Egik().stroke(h == .yapildi ? palet.kisik : h == .simdi ? Renk.soluk : Renk.kisikCizgi, lineWidth: 1)
                } else {
                    Egik().fill(h == .simdi ? Color.white : palet.bos)
                        .overlay { Egik(oran: h == .yapildi ? 1 : 0).fill(palet.vurgu) }
                }
            }
        }
        .frame(height: 5)
        .padding(.horizontal, o.ic)
        .accessibilityHidden(true)
    }
}

/// Kalan (veya geçen) süre çubuğu
struct SureCubugu: View {
    let oran: Double
    @Environment(\.olcu) private var o
    @Environment(\.palet) private var palet
    @Environment(\.isLuminanceReduced) private var kisik
    var body: some View {
        ZStack {
            if !kisik {
                Egik().fill(palet.bos)
                Egik(oran: CGFloat(oran)).fill(palet.vurgu)
            }
        }
        .frame(height: 6)
        .padding(.horizontal, o.ic)
        .accessibilityHidden(true)
    }
}

/// Eğik büyük yazı. Satır yüksekliği harfin boyuna indirilir ki sayı ekranda gerçekten büyük kalsın.
struct BuyukYazi: View {
    let metin: String
    let boy: CGFloat
    var body: some View {
        Text(metin)
            .font(AykStyle.display(boy))
            .monospacedDigit()
            .lineLimit(1)
            .minimumScaleFactor(0.45)
            .fixedSize(horizontal: false, vertical: true)       // yoksa aşağıdaki alçak satıra sığsın diye yazı da küçülür
            .offset(y: -boy * 0.05)
            .frame(height: boy * 0.74)
    }
}

// MARK: Düğmeler

struct SaatDugme: ButtonStyle {
    enum Tur { case ana, beyaz, koyu }
    var tur: Tur = .ana
    var yari = false            // yan yana iki düğmeden biri: yazı biraz küçük
    func makeBody(configuration: Configuration) -> some View { Govde(tur: tur, yari: yari, yapi: configuration) }

    private struct Govde: View {
        let tur: Tur
        let yari: Bool
        let yapi: ButtonStyleConfiguration
        @Environment(\.olcu) private var o
        @Environment(\.isLuminanceReduced) private var kisik
        @Environment(\.isEnabled) private var acik
        @Environment(\.palet) private var palet
        var body: some View {
            let zemin = tur == .ana ? palet.vurgu : tur == .beyaz ? Color.white : palet.koyu
            let yazi = tur == .ana ? palet.ustu : tur == .beyaz ? Color.black : Color.white
            yapi.label
                .font(.system(size: yari ? o.ad - 0.5 : o.ad + 1, weight: tur == .koyu ? .semibold : .bold))
                .lineLimit(1)
                .minimumScaleFactor(0.7)
                .padding(.horizontal, 6)
                .frame(maxWidth: .infinity)
                .frame(height: o.dugme)
                .foregroundStyle(kisik ? Renk.kisikSilik : yazi)
                .background {
                    if kisik { Capsule().strokeBorder(Renk.kisikCizgi, lineWidth: 1) } else { Capsule().fill(zemin) }
                }
                .contentShape(Capsule())
                .scaleEffect(yapi.isPressed ? 0.955 : 1)
                .opacity(acik ? 1 : 0.45)
                .animation(.easeOut(duration: 0.12), value: yapi.isPressed)
        }
    }
}

/// Liste satırı, "Yaptın 80 × 8" satırı, sayı kutusu: yalnız basınca küçülür
struct SaatSatir: ButtonStyle {
    var zemin = Renk.kart
    var cerceve = false
    var kose: CGFloat = 14
    func makeBody(configuration: Configuration) -> some View { Govde(zemin: zemin, cerceve: cerceve, kose: kose, yapi: configuration) }

    private struct Govde: View {
        let zemin: Color
        let cerceve: Bool
        let kose: CGFloat
        let yapi: ButtonStyleConfiguration
        @Environment(\.isLuminanceReduced) private var kisik
        var body: some View {
            let sekil = RoundedRectangle(cornerRadius: kose, style: .continuous)
            yapi.label
                .background {
                    if kisik { sekil.strokeBorder(Renk.kisikCizgi, lineWidth: 1) } else {
                        sekil.fill(zemin).overlay { if cerceve { sekil.strokeBorder(Renk.vurgu, lineWidth: 1.5) } }
                    }
                }
                .contentShape(sekil)
                .scaleEffect(yapi.isPressed ? 0.955 : 1)
                .animation(.easeOut(duration: 0.12), value: yapi.isPressed)
        }
    }
}

struct CizgisizDugme: ButtonStyle {
    func makeBody(configuration: Configuration) -> some View {
        configuration.label.contentShape(Rectangle()).opacity(configuration.isPressed ? 0.6 : 1)
    }
}

// MARK: Ekran kalıbı

/// Üstte turkuaz başlık (sağ üst sistem saatinin), altta içerik. geri: başlığa dokununca yapılacak iş.
struct Kalip<Icerik: View>: View {
    var baslik: String
    var ok = false                                  // başlığın solunda "‹"
    var geri: (() -> Void)?
    var geriAdi = ""
    var arkada = false                              // içerik başlığın dokunma alanına giriyorsa içerik öndedir (değer kutuları)
    @ViewBuilder var icerik: Icerik
    @Environment(\.olcu) private var o
    @Environment(\.palet) private var palet
    @Environment(\.isLuminanceReduced) private var kisik

    var body: some View {
        ZStack(alignment: .topLeading) {
            VStack(spacing: 0) {
                Color.clear.frame(height: o.ust).allowsHitTesting(false)
                icerik.frame(maxWidth: .infinity, maxHeight: .infinity)
            }
            .zIndex(arkada ? 2 : 0)
            baslikGorunumu.zIndex(1)
        }
        .frame(width: o.en, height: o.boy, alignment: .topLeading)      // taşan içerik başlığı yukarı itmesin
        .background(Color.black)
    }
    @ViewBuilder private var baslikGorunumu: some View {
        let yazi = HStack(spacing: 3) {
            if ok { Image(systemName: "chevron.left").font(.system(size: o.baslikYazi - 2.5, weight: .semibold)) }
            Text(baslik).font(.system(size: o.baslikYazi, weight: .semibold)).lineLimit(1).minimumScaleFactor(0.75)
                .contentTransition(.numericText())
        }
        .foregroundStyle(kisik ? palet.kisik : palet.vurgu)
        .padding(.leading, ok ? o.baslikX - 5 : o.baslikX)
        .frame(width: o.en * 0.6, height: 20, alignment: .leading)
        .padding(.top, o.saatY - 10)
        if let geri {
            Button(action: geri) { yazi.frame(height: max(44, o.ust + 4), alignment: .top) }
                .buttonStyle(CizgisizDugme())
                .accessibilityLabel(geriAdi.isEmpty ? baslik : geriAdi)
        } else {
            yazi.accessibilityAddTraits(.isHeader)
        }
    }
}

/// "Hedef 8–12": soluk etiket, beyaz değer. Sığmazsa etiketin yerine simgesi gelir, değer kesilmez.
struct Bilgi: View {
    let etiket: String
    let deger: String
    var simge = ""
    var body: some View {
        if simge.isEmpty { BilgiYazisi(etiket: etiket, deger: deger) } else {
            ViewThatFits(in: .horizontal) {
                BilgiYazisi(etiket: etiket, deger: deger)
                BilgiYazisi(etiket: etiket, deger: deger, simge: simge)
            }
        }
    }
}
/// Kırmızı kalp ve sayı: yalnız dinlenme ve kardiyoda. Yorum yazılmaz ("hazırsın" gibi); kısık ekranda ve ölçüm yokken görünmez
struct Nabiz: View {
    let deger: Int?
    let m: SaatMetin
    @Environment(\.olcu) private var o
    @Environment(\.isLuminanceReduced) private var kisik
    var body: some View {
        if let deger, !kisik {
            HStack(spacing: 3) {
                Image(systemName: "heart.fill").font(.system(size: o.bilgi - 2)).foregroundStyle(Renk.nabiz)
                Text(String(deger)).font(.system(size: o.bilgi, weight: .semibold)).monospacedDigit().foregroundStyle(Color.white)
            }
            .fixedSize()
            .accessibilityElement(children: .ignore)
            .accessibilityLabel(m("Nabız \(deger)", "Heart rate \(deger)"))
        }
    }
}
struct BilgiYazisi: View {
    let etiket: String
    let deger: String
    var simge = ""
    @Environment(\.olcu) private var o
    @Environment(\.isLuminanceReduced) private var kisik
    var body: some View {
        HStack(spacing: 4) {
            Group {
                if simge.isEmpty { Text(etiket) } else { Image(systemName: simge).font(.system(size: o.bilgi - 2, weight: .medium)).accessibilityLabel(etiket) }
            }
            .foregroundStyle(kisik ? Renk.kisikSilik : Renk.soluk)
            Text(deger).fontWeight(.semibold).foregroundStyle(kisik ? Renk.kisikYazi : Color.white)
        }
        .font(.system(size: o.bilgi))
        .lineLimit(1)
        .minimumScaleFactor(0.85)
        .accessibilityElement(children: .combine)
    }
}

/// Dokununca düzeltme ekranını açan "Yaptın 80 × 8 ›"
struct YaptinSatiri: View {
    let etiket: String
    let deger: String
    let islem: () -> Void
    @Environment(\.olcu) private var o
    @Environment(\.isLuminanceReduced) private var kisik
    var body: some View {
        Button(action: islem) {
            HStack(spacing: 6) {
                Text(etiket).font(.system(size: o.bilgi)).foregroundStyle(kisik ? Renk.kisikSilik : Renk.soluk)
                Text(deger).font(.system(size: o.bilgi + 1, weight: .semibold)).foregroundStyle(kisik ? Renk.kisikYazi : Color.white)
                Spacer(minLength: 0)
                Image(systemName: "chevron.right").font(.system(size: 12, weight: .semibold)).foregroundStyle(Renk.silik)
            }
            .lineLimit(1)
            .minimumScaleFactor(0.7)
            .padding(.leading, 11)
            .padding(.trailing, 9)
            .frame(maxWidth: .infinity)
            .frame(height: 44)
        }
        .buttonStyle(SaatSatir(kose: 13))
    }
}

/// Dinlenmede yan yana iki kutu: "Yaptın / 80 × 8" ve "Sırada / 80 × 8". Dokununca o set düzeltilir.
struct DegerKutusu: View {
    let etiket: String
    let deger: String
    let islem: () -> Void
    @Environment(\.olcu) private var o
    @Environment(\.isLuminanceReduced) private var kisik
    var body: some View {
        Button(action: islem) {
            VStack(alignment: .leading, spacing: 1) {
                HStack(spacing: 3) {
                    Text(etiket).font(.system(size: o.bilgi)).foregroundStyle(kisik ? Renk.kisikSilik : Renk.soluk)
                    Spacer(minLength: 0)
                    Image(systemName: "chevron.right").font(.system(size: 10, weight: .semibold)).foregroundStyle(Renk.silik)
                }
                Text(deger).font(.system(size: o.bilgi + 1, weight: .semibold)).foregroundStyle(kisik ? Renk.kisikYazi : Color.white)
            }
            .lineLimit(1)
            .minimumScaleFactor(0.7)
            .padding(.leading, 10)
            .padding(.trailing, 8)
            .frame(maxWidth: .infinity, alignment: .leading)
            .frame(height: o.kucuk ? 44 : 46)
        }
        .buttonStyle(SaatSatir(kose: 13))
        .accessibilityElement(children: .combine)
    }
}

/// 0'dan sayarak artan sayı (özet). Sakin ekranda doğrudan son değer.
struct SayanYazi: View, Animatable {
    var deger: Double
    let boy: CGFloat
    let yaz: (Double) -> String
    var animatableData: Double { get { deger } set { deger = newValue } }
    var body: some View { BuyukYazi(metin: yaz(deger), boy: boy) }
}
