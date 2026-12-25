import SwiftUI

// Set, süreli set / kardiyo ve dinlenme ekranları.

// MARK: Set

struct SetEkrani: View {
    @ObservedObject var model: SaatModel
    let kare: SetKare
    @Environment(\.olcu) private var o
    @Environment(\.sakin) private var sakin
    @Environment(\.isLuminanceReduced) private var kisik

    var body: some View {
        let m = model.m
        Kalip(baslik: model.bittiYazisi && !kare.bitti ? (o.kucuk ? m("Süre bitti", "Rest over") : m("Dinlenme bitti", "Rest over")) : kare.baslik,
              ok: true, geri: { model.git(.liste) }, geriAdi: m("Hareketler", "Exercises")) {
            VStack(spacing: 0) {
                // Sığmayınca sırayla gizlenir: süperset yazısı → "Hedef" → set çizgileri. Kilo, tekrar ve düğme hiç gizlenmez.
                ViewThatFits(in: .vertical) {
                    icerik(ustYazi: true, hedef: true, cizgi: true)
                    icerik(ustYazi: false, hedef: true, cizgi: true)
                    icerik(ustYazi: false, hedef: false, cizgi: true)
                    icerik(ustYazi: false, hedef: false, cizgi: false)
                    icerik(ustYazi: false, hedef: false, cizgi: false, tekSatir: true)
                }
                .frame(maxHeight: .infinity)
                if kare.sure != nil {
                    Button { model.sayacBaslat() } label: { Label(m("Başlat", "Start"), systemImage: "play.fill").labelStyle(DugmeYazisi()) }
                        .buttonStyle(SaatDugme())
                } else {
                    Button { model.tamamla() } label: {
                        HStack(spacing: 6) {
                            Tik(ciz: kare.bitti).frame(width: 17, height: 13)
                            Text(m("Tamamla", "Complete"))
                        }
                    }
                    .buttonStyle(SaatDugme())
                    .allowsHitTesting(!kare.bitti)
                    .handGestureShortcut(.primaryAction, isEnabled: !kare.bitti && !model.diskHatasi)     // çift dokunma yalnız burada: Atla, Kaydet ve değer ekranında çalışmaz
                }
            }
            .padding(.horizontal, o.kenar)
            .padding(.bottom, o.alt)
        }
        .gesture(DragGesture(minimumDistance: 24).onEnded { d in
            if d.translation.width > 44, abs(d.translation.width) > abs(d.translation.height) * 1.6 { model.git(.liste) }
        })
    }

    private var altindaKart: Bool { kare.yaptinYazi != nil && !o.kucuk }
    private func icerik(ustYazi: Bool, hedef: Bool, cizgi: Bool, tekSatir: Bool = false) -> some View {
        VStack(alignment: .leading, spacing: 0) {
            if cizgi { SetCizgisi(haller: kare.cizgi).padding(.top, 2) }
            Spacer(minLength: 2)
            baslik(ustYazi: ustYazi, notu: hedef, tekSatir: tekSatir)
            Spacer(minLength: 4)
            DegerSatiri(kare: kare, boy: altindaKart ? o.deger * 0.92 : o.deger, m: model.m) { alan in model.git(.deger(kare.set, alan)) }
                .padding(.horizontal, o.ic)
            Spacer(minLength: altindaKart ? 8 : 4)       // virgülün kuyruğu karta değmesin
            alt(hedef: hedef)
            Spacer(minLength: 3)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }

    @ViewBuilder private func baslik(ustYazi: Bool, notu: Bool, tekSatir: Bool) -> some View {
        let m = model.m
        VStack(alignment: .leading, spacing: 2) {
            if kare.ust == .drop {
                Label(m("Kiloyu düşür", "Drop the weight"), systemImage: "arrow.down").labelStyle(DugmeYazisi(ara: 4))
                    .font(.system(size: o.ad + 1, weight: .bold)).foregroundStyle(kisik ? Renk.vurguKisik : Renk.vurgu).lineLimit(1).minimumScaleFactor(0.7)
                if ustYazi { Text(kare.ad).font(.system(size: o.bilgi)).foregroundStyle(Renk.soluk).lineLimit(1) }
            } else {
                if kare.ust == .superset, ustYazi {
                    Label(m("Süperset", "Superset"), systemImage: "repeat").labelStyle(DugmeYazisi(ara: 4))
                        .font(.system(size: o.bilgi, weight: .semibold)).foregroundStyle(kisik ? Renk.vurguKisik : Renk.vurgu)
                }
                Text(kare.ust == .superset ? m("Şimdi: \(kare.ad)", "Now: \(kare.ad)") : kare.ad)
                    .font(.system(size: o.ad, weight: .semibold))
                    .foregroundStyle(kisik ? Renk.kisikYazi : Color.white)
                    .lineLimit(tekSatir ? 1 : 2)
                    .minimumScaleFactor(tekSatir ? 0.7 : 0.85)
                    .fixedSize(horizontal: false, vertical: true)
                    .id(kare.hareket)
                    .transition(adGecisi)
                if let n = kare.not, notu { NotSatiri(metin: n) }
            }
        }
        .padding(.horizontal, o.ic)
    }

    private var adGecisi: AnyTransition { sakin ? .opacity : .asymmetric(insertion: .move(edge: .bottom).combined(with: .opacity), removal: .opacity) }

    @ViewBuilder private func alt(hedef: Bool) -> some View {
        let m = model.m
        if let y = kare.yaptin, let yazi = kare.yaptinYazi, !o.kucuk {
            YaptinSatiri(etiket: m("Yaptın", "Done"), deger: yazi) { model.git(.deger(y, .tekrar)) }
        } else if let d = kare.dene, !kare.bitti {
            HStack(alignment: .center, spacing: 6) {
                VStack(alignment: .leading, spacing: 2) {
                    if hedef, let h = kare.hedef { Bilgi(etiket: m("Hedef", "Goal"), deger: h) }
                    if !hedef, let n = kare.not { NotSatiri(metin: n) }
                    if let g = kare.gecen { Bilgi(etiket: m("Geçen", "Last"), deger: g, simge: Self.gecenSimge) }
                }
                Spacer(minLength: 0)
                Button { model.oneriyiUygula() } label: {
                    VStack(spacing: 3) {
                        BuyukYazi(metin: d, boy: 20).fixedSize()
                        Text(m("dene", "try")).font(.system(size: 12, weight: .semibold))
                    }
                    .foregroundStyle(kisik ? Renk.kisikSilik : Renk.vurgu)
                    .padding(.horizontal, 6)
                    .frame(minWidth: o.kucuk ? 44 : 48)
                    .frame(height: 44)
                }
                .buttonStyle(SaatSatir(zemin: Renk.panel, cerceve: true, kose: 15))
                .accessibilityLabel(m("Önerilen kiloyu dene: \(d)", "Try the suggested weight: \(d)"))
            }
            .fixedSize(horizontal: false, vertical: true)
            .padding(.horizontal, o.ic)
        } else {
            VStack(alignment: .leading, spacing: 2) {
                // Süre ilk satırın sağındadır; alttaki "Geçen" bütün genişliği kullanır
                if hedef, let h = kare.hedef {
                    sureli { _ in BilgiYazisi(etiket: m("Hedef", "Goal"), deger: h) }
                    gecenSatiri
                } else if !hedef, let n = kare.not {
                    sureli { _ in NotSatiri(metin: n) }
                    gecenSatiri
                } else if let g = kare.gecen {
                    sureli { kisa in BilgiYazisi(etiket: m("Geçen", "Last"), deger: g, simge: kisa ? Self.gecenSimge : "") }
                } else {
                    GecenSure(model: model).frame(maxWidth: .infinity, alignment: .trailing)
                }
            }
            .padding(.horizontal, o.ic)
        }
    }
    private static let gecenSimge = "clock.arrow.circlepath"
    @ViewBuilder private var gecenSatiri: some View {
        if let g = kare.gecen { Bilgi(etiket: model.m("Geçen", "Last"), deger: g, simge: Self.gecenSimge) }
    }
    /// Solda bilgi, sağda süre; sığmazsa önce sürenin simgesi, sonra bilginin etiketi gider. Değer kesilmez.
    private func sureli<I: View>(@ViewBuilder _ bilgi: @escaping (Bool) -> I) -> some View {
        ViewThatFits(in: .horizontal) {
            HStack(spacing: 0) { bilgi(false); Spacer(minLength: 8); GecenSure(model: model) }
            HStack(spacing: 0) { bilgi(false); Spacer(minLength: 6); GecenSure(model: model, simgesiz: true) }
            HStack(spacing: 0) { bilgi(true); Spacer(minLength: 6); GecenSure(model: model, simgesiz: true) }
        }
    }
}

struct NotSatiri: View {
    let metin: String
    @Environment(\.olcu) private var o
    var body: some View {
        Label(metin, systemImage: "note.text").labelStyle(DugmeYazisi(ara: 4)).font(.system(size: o.bilgi)).foregroundStyle(Renk.soluk).lineLimit(1)
    }
}

struct DugmeYazisi: LabelStyle {
    var ara: CGFloat = 6
    func makeBody(configuration: Configuration) -> some View {
        HStack(spacing: ara) { configuration.icon.imageScale(.small); configuration.title }
    }
}

/// Tamamla'da çizilen ✓
struct Tik: View {
    let ciz: Bool
    @State private var oran: CGFloat = 1
    @Environment(\.sakin) private var sakin
    var body: some View {
        TikSekli().trim(from: 0, to: oran).stroke(style: StrokeStyle(lineWidth: 2.4, lineCap: .round, lineJoin: .round))
            .onChange(of: ciz) { _, yeni in
                guard yeni, !sakin else { return }
                oran = 0
                withAnimation(.easeInOut(duration: 0.28)) { oran = 1 }
            }
    }
}
struct TikSekli: Shape {
    func path(in r: CGRect) -> Path {
        var p = Path()
        p.move(to: CGPoint(x: r.minX + r.width * 0.08, y: r.minY + r.height * 0.52))
        p.addLine(to: CGPoint(x: r.minX + r.width * 0.36, y: r.minY + r.height * 0.92))
        p.addLine(to: CGPoint(x: r.minX + r.width * 0.92, y: r.minY + r.height * 0.08))
        return p
    }
}

/// "80 kg × 8": kiloya veya tekrara dokununca o değer açılır. Sığmayan sayı bütün olarak küçülür.
struct DegerSatiri: View {
    let kare: SetKare
    let boy: CGFloat
    let m: SaatMetin
    let ac: (SaatModel.Alan) -> Void
    @Environment(\.isLuminanceReduced) private var kisik
    var body: some View {
        ViewThatFits(in: .horizontal) {
            satir(boy)
            satir(boy * 0.92)
            satir(boy * 0.84)
            satir(boy * 0.76)
            satir(boy * 0.68)
            satir(boy * 0.6)
            satir(boy * 0.5)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .foregroundStyle(kisik ? Renk.kisikYazi : Color.white)
    }
    // Dokunma alanı 44 pt'nin altına inmesin diye düğmeler yukarı ve aşağı taşar, yerleşim değişmez
    private func dugme<I: View>(_ b: CGFloat, _ alan: SaatModel.Alan, _ ad: String, @ViewBuilder _ icerik: () -> I) -> some View {
        let tasma = max(0, (46 - b * 0.74) / 2)
        return Button { ac(alan) } label: { icerik().padding(.vertical, tasma) }
            .buttonStyle(CizgisizDugme())
            .padding(.vertical, -tasma)
            .accessibilityLabel(ad)
            .accessibilityHint(m("Değiştirmek için dokun", "Tap to change"))
    }
    private func sayi(_ s: String, _ b: CGFloat) -> some View {
        Text(s).font(AykStyle.display(b)).contentTransition(.numericText()).fixedSize().offset(y: -b * 0.05).frame(height: b * 0.74)
    }
    private func birim(_ s: String, _ b: CGFloat) -> some View {
        Text(s).font(AykStyle.display(b * 0.42)).foregroundStyle(kisik ? Renk.kisikSilik : Renk.acik).fixedSize()
            .frame(height: b * 0.74, alignment: .bottom).offset(y: b * 0.05)
    }
    @ViewBuilder private func satir(_ b: CGFloat) -> some View {
        HStack(spacing: 0) {
            if let kilo = kare.kilo, let tekrar = kare.tekrar {
                dugme(b, .kilo, m("Kilo \(kilo) \(kare.birim ?? "")", "Weight \(kilo) \(kare.birim ?? "")")) {
                    HStack(spacing: b * 0.03) {
                        sayi(kilo, b)
                        if let u = kare.birim { birim(u, b) }
                    }
                }
                Text("×").font(AykStyle.display(b * 0.56)).foregroundStyle(Renk.silik).fixedSize().frame(height: b * 0.74)
                    .padding(.horizontal, b * 0.12).accessibilityHidden(true)
                dugme(b, .tekrar, m("Tekrar \(tekrar)", "Reps \(tekrar)")) { sayi(tekrar, b).frame(minWidth: 44, alignment: .leading) }
            } else if let sure = kare.sure {
                dugme(b, .sure, m("Süre \(sure) \(kare.sureBirimi ?? "")", "Time \(sure) \(kare.sureBirimi ?? "")")) {
                    HStack(spacing: b * 0.03) {
                        sayi(sure, b)
                        birim(kare.sureBirimi ?? "", b)
                    }
                }
            }
        }
        .fixedSize()
    }
}

/// Sağda antrenmanın geçen süresi; dinlenme aşıldıysa nötr renkte "+0:35"
struct GecenSure: View {
    @ObservedObject var model: SaatModel
    var simgesiz = false
    @Environment(\.olcu) private var o
    @Environment(\.isLuminanceReduced) private var kisik
    var body: some View {
        TimelineView(.periodic(from: .now, by: 1)) { t in
            let an = t.date.timeIntervalSince1970 * 1000, bitis = model.c.durum.oturum?.bitis ?? 0, st = model.c.durum.oturum?.st ?? an
            let asim = bitis > 0 && an >= bitis && an - bitis < 20 * 60_000
            let dakikada = t.cadence == .minutes        // ekran kısıkken saniye yazılmaz: dakikada bir yenilenir
            let ms = asim ? an - bitis : an - st
            let yazi = (asim ? "+" : "") + (dakikada ? "\(Int(ms / 60_000)) \(model.m("dk", "min"))" : SaatYazi.sure(ms / 1000))
            HStack(spacing: 3) {
                if !kisik, !simgesiz { Image(systemName: asim ? "timer" : "clock").font(.system(size: o.bilgi - 2, weight: .medium)) }
                Text(yazi)
            }
            .font(.system(size: o.bilgi, weight: asim ? .semibold : .regular).monospacedDigit())
            .foregroundStyle(kisik ? Renk.kisikSilik : asim ? Color.white : Renk.soluk)
            .fixedSize()
            .accessibilityElement(children: .combine)
            .accessibilityLabel((asim ? model.m("Dinlenme aşıldı", "Past rest time") : model.m("Geçen süre", "Elapsed time")) + " " + yazi)
        }
    }
}

// MARK: Süreli set ve kardiyo

struct SayacEkrani: View {
    @ObservedObject var model: SaatModel
    let kare: SetKare
    let bas: Double
    @Environment(\.olcu) private var o
    @Environment(\.sakin) private var sakin
    @Environment(\.isLuminanceReduced) private var kisik

    var body: some View {
        let m = model.m
        Kalip(baslik: kare.baslik, ok: true, geri: { model.git(.liste) }, geriAdi: m("Hareketler", "Exercises")) {
            TimelineView(.periodic(from: Date(timeIntervalSince1970: bas / 1000 - 3600), by: 1)) { t in     // bas hazırlıkta ileridedir
                let an = max(t.date.timeIntervalSince1970 * 1000, model.an - 1500)
                let hazirlik = an < bas - 20, gecenSn = max(0, (an - bas) / 1000 + 0.02)     // vuruş tam saniyeye denk gelir, küsurat rakamı oynatmasın
                VStack(spacing: 0) {
                    if kare.cizgi.count > 1 { SetCizgisi(haller: kare.cizgi).padding(.top, 2) }       // tek setin çizgisi bir şey söylemez
                    Spacer(minLength: 2)
                    Text(kare.ad).font(.system(size: o.ad, weight: .semibold)).foregroundStyle(kisik ? Renk.kisikYazi : Color.white)
                        .lineLimit(1).minimumScaleFactor(0.7).fixedSize(horizontal: false, vertical: true)
                        .frame(maxWidth: .infinity, alignment: .leading).padding(.horizontal, o.ic)
                    Spacer(minLength: 4)
                    BuyukYazi(metin: hazirlik ? String(Int(((bas - an) / 1000 - 0.02).rounded(.up))) : gecen(gecenSn, t.cadence == .minutes), boy: o.sure * (o.kucuk ? 0.86 : 0.92))
                        .contentTransition(.numericText())
                        .animation(sakin ? nil : Canli.rakam, value: Int(gecenSn))
                        .foregroundStyle(hazirlik ? Color.white : kisik ? Renk.vurguKisik : Renk.vurgu)
                        .frame(maxWidth: .infinity, alignment: .leading).padding(.horizontal, o.ic)
                    Spacer(minLength: 5)
                    SureCubugu(oran: hazirlik || hedefMs <= 0 ? 0 : min(1, (an - bas) / hedefMs))
                    Spacer(minLength: 5)
                    HStack(spacing: 6) {
                        if hazirlik { Text(m("Hazırlan", "Get ready")).font(.system(size: o.bilgi)).foregroundStyle(Renk.soluk) }
                        else if hedefMs > 0 { Bilgi(etiket: m("Hedef", "Goal"), deger: "\(kare.sure ?? "") \(kare.sureBirimi ?? "")") }
                        Spacer(minLength: 0)
                        if kardiyo { Nabiz(deger: model.nabiz, m: m) }
                    }
                    .frame(maxWidth: .infinity, alignment: .leading).padding(.horizontal, o.ic)
                    Spacer(minLength: 4)
                    if hazirlik {
                        Button { model.sayacBirak() } label: { Text(m("Vazgeç", "Cancel")) }.buttonStyle(SaatDugme(tur: .koyu))
                    } else {
                        Button { model.sayacBitir() } label: { Label(m("Bitti", "Done"), systemImage: "checkmark").labelStyle(DugmeYazisi()) }.buttonStyle(SaatDugme())
                    }
                }
            }
            .padding(.horizontal, o.kenar)
            .padding(.bottom, o.alt)
        }
    }
    private var kardiyo: Bool { model.c.bul(kare.set)?.h.kd == "cardio" }
    private var hedefMs: Double {
        guard let b = model.c.bul(kare.set) else { return 0 }
        return b.h.kd == "cardio" ? (b.s.min ?? 0) * 60_000 : (b.s.sec ?? 0) * 1000
    }
    private func gecen(_ sn: Double, _ dakikada: Bool) -> String { dakikada ? "\(Int(sn / 60)) \(model.m("dk", "min"))" : SaatYazi.sure(sn) }
}

// MARK: Dinlenme

struct DinlenmeEkrani: View {
    @ObservedObject var model: SaatModel
    @Environment(\.olcu) private var o
    @Environment(\.isLuminanceReduced) private var kisik

    var body: some View {
        let m = model.m
        Kalip(baslik: m("Dinlenme", "Rest"), ok: true, geri: { model.git(.liste) }, geriAdi: m("Hareketler", "Exercises")) {
            if let z = model.c.zorlukSorusu(), !kisik {
                ScrollView {
                    VStack(spacing: 0) {
                        KalanSure(model: model, boy: o.sure * (o.kucuk ? 0.5 : 0.6), nabizYanda: true)     // dört seçenek kaydırmadan görünsün
                        Text(m("Son set nasıl geçti?", "How was the last set?")).font(.system(size: o.bilgi)).foregroundStyle(Renk.soluk)
                            .lineLimit(1).minimumScaleFactor(0.8)
                            .frame(maxWidth: .infinity, alignment: .leading).padding(.horizontal, o.ic).padding(.top, 7).padding(.bottom, 5)
                        ZorlukSecimi(m: m) { model.zorluk(z, $0) }
                        if let ad = model.siradakiKare?.ad { siradakiAd(ad).padding(.top, 7) }
                        dugmeler.padding(.top, 9)
                        kutular.padding(.top, 6)
                    }
                    .padding(.horizontal, o.kenar)
                    .padding(.bottom, o.alt)
                }
            } else {
                // Sayı, altındakilere yer bırakan en büyük boyda
                ViewThatFits(in: .vertical) {
                    govde(1); govde(0.92); govde(0.84); govde(0.76); govde(0.68); govde(0.6); govde(0.5)
                }
                .padding(.horizontal, o.kenar)
                .padding(.bottom, o.alt)
            }
        }
        .simultaneousGesture(DragGesture(minimumDistance: 24).onEnded { d in
            if d.translation.width > 44, abs(d.translation.width) > abs(d.translation.height) * 1.6 { model.git(.liste) }
        })
    }
    private func govde(_ oran: CGFloat) -> some View {
        let ad = model.siradakiKare?.ad
        return VStack(spacing: 0) {
            KalanSure(model: model, boy: o.sure * oran, nabizYanda: o.kucuk || ad != nil)
            Spacer(minLength: 5)
            kutular
            if let ad { siradakiAd(ad).padding(.top, 4) }
            Spacer(minLength: 4)
            dugmeler
        }
    }
    /// Solda az önce yapılan (tekrarı seçili açılır), sağda sıradaki (kilosu seçili açılır). İkisinde de sayaç sürer.
    private var kutular: some View {
        HStack(spacing: 5) {
            if let y = model.yaptin { DegerKutusu(etiket: model.m("Yaptın", "Done"), deger: y.yazi) { model.git(.deger(y.set, .tekrar)) } }
            if let s = model.siradakiKare { DegerKutusu(etiket: s.etiket, deger: s.yazi) { model.git(.deger(s.set, .kilo)) } }
        }
    }
    /// Başka harekete geçilirken adı, tek satır: sığmazsa "Sırada" yerine ok
    private func siradakiAd(_ s: String) -> some View {
        let ad = Text(s).fontWeight(.semibold).foregroundStyle(kisik ? Renk.kisikYazi : Color.white)
        return ViewThatFits(in: .horizontal) {
            HStack(spacing: 4) { Text(model.m("Sırada", "Next")).foregroundStyle(kisik ? Renk.kisikSilik : Renk.soluk); ad }.fixedSize()
            HStack(spacing: 4) { Image(systemName: "arrow.right").font(.system(size: 11, weight: .semibold)).foregroundStyle(Renk.silik).accessibilityLabel(model.m("Sırada", "Next")); ad.minimumScaleFactor(0.7) }
        }
        .font(.system(size: o.bilgi))
        .lineLimit(1)
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(.horizontal, o.ic)
        .accessibilityElement(children: .combine)
    }
    private var dugmeler: some View {
        HStack(spacing: 6) {
            Button { model.dinlenmeUzat() } label: { Text(model.m("+15 sn", "+15 sec")) }.buttonStyle(SaatDugme(tur: .koyu, yari: true))
            Button { model.dinlenmeAtla() } label: { Text(model.m("Atla", "Skip")) }.buttonStyle(SaatDugme(tur: .beyaz, yari: true))
        }
    }
}

struct ZorlukSecimi: View {
    let m: SaatMetin
    let sec: (Int) -> Void
    @Environment(\.olcu) private var o
    var body: some View {
        VStack(spacing: 5) {
            HStack(spacing: 5) { dugme(1); dugme(2) }
            HStack(spacing: 5) { dugme(3); dugme(4) }
        }
    }
    private func dugme(_ e: Int) -> some View {
        Button { sec(e) } label: {
            HStack(spacing: 5) {
                Egik().fill(Renk.zorluk[e - 1]).frame(width: 7, height: 16)
                Text(m.zorluk(e)).font(.system(size: o.ad - 2, weight: .semibold)).foregroundStyle(Color.white).lineLimit(1).minimumScaleFactor(0.7)
            }
            .padding(.horizontal, 4)
            .frame(maxWidth: .infinity)
            .frame(height: 44)
        }
        .buttonStyle(SaatSatir(zemin: AykStyle.hex(0x1E1E21)))
    }
}

/// Büyük kalan süre ve boşalan çubuk; son 10 saniyede sayı hafifçe atar
struct KalanSure: View {
    @ObservedObject var model: SaatModel
    let boy: CGFloat
    var nabizYanda = false          // nabız sayının yanında; büyük sayıda yer kalmaz, çubuğun yanına iner
    @State private var at = false
    @Environment(\.olcu) private var o
    @Environment(\.sakin) private var sakin
    @Environment(\.isLuminanceReduced) private var kisik
    var body: some View {
        let bitis = model.c.durum.oturum?.bitis ?? 0, bas = model.c.durum.oturum?.dinBas ?? 0
        TimelineView(.periodic(from: Date(timeIntervalSince1970: bitis / 1000 - 3600), by: 1)) { t in
            let kalan = max(0, (bitis - max(t.date.timeIntervalSince1970 * 1000, model.an - 1500)) / 1000), sn = Int(max(0, kalan - 0.02).rounded(.up))
            VStack(spacing: 7) {
                HStack(alignment: .bottom, spacing: 4) {
                    BuyukYazi(metin: t.cadence == .minutes ? "\(max(1, Int((kalan / 60).rounded(.up)))) \(model.m("dk", "min"))" : SaatYazi.sure(Double(sn)), boy: boy)
                        .contentTransition(.numericText(countsDown: true))
                        .animation(sakin ? nil : Canli.rakam, value: sn)
                        .foregroundStyle(kisik ? Renk.vurguKisik : Renk.vurgu)
                        .scaleEffect(at ? 1.055 : 1, anchor: .leading)
                        .frame(maxWidth: .infinity, alignment: .leading)
                        .accessibilityLabel(model.m("Kalan süre \(sn) saniye", "\(sn) seconds left"))
                    if nabizYanda { Nabiz(deger: model.nabiz, m: model.m) }
                }
                .padding(.horizontal, o.ic)
                HStack(spacing: 0) {
                    SureCubugu(oran: bitis > bas ? min(1, kalan * 1000 / (bitis - bas)) : 0)
                        .animation(sakin ? nil : .linear(duration: 1), value: sn)
                    if !nabizYanda, model.nabiz != nil, !kisik { Nabiz(deger: model.nabiz, m: model.m).padding(.trailing, o.ic) }
                }
            }
            .onChange(of: sn) { _, yeni in
                guard yeni <= 10, yeni > 0, !sakin else { return }
                withAnimation(.easeOut(duration: 0.12)) { at = true }
                withAnimation(.easeOut(duration: 0.22).delay(0.12)) { at = false }
            }
        }
        .padding(.top, 2)
    }
}
