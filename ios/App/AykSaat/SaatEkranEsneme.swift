import Accessibility
import SwiftUI

// Esneme ekranları (görsel 8, kullanıcı 25 Aralık'ta onayladı): antrenmanla aynı düzen, elektrik mor. Kurallar SaatEsneme.swift'te.

/// Telefondaki rutinler; dokununca başlar. İlk satır çalışan kaslara göre öneridir.
struct RutinlerEkrani: View {
    @ObservedObject var model: SaatModel
    @Environment(\.olcu) private var o
    var body: some View {
        let m = model.m, hepsi = model.c.rutinler
        Kalip(baslik: m("Esneme", "Stretch"), ok: true, geri: { model.git(.akis) }, geriAdi: m("Geri", "Back")) {
            ScrollView {
                VStack(spacing: 5) {
                    ForEach(hepsi.indices, id: \.self) { i in
                        Button { model.esnemeBaslat(hepsi[i]) } label: { RutinSatiri(rutin: hepsi[i], m: m) }
                            .buttonStyle(SaatSatir(zemin: Palet.esneme.kart))
                    }
                }
                .padding(.top, 44 - o.ust > 0 ? 44 - o.ust : 6)
                .padding(.horizontal, o.kenar)
                .padding(.bottom, o.alt + 8)
            }
        }
        .environment(\.palet, .esneme)
    }
}
private struct RutinSatiri: View {
    let rutin: SaatRutin
    let m: SaatMetin
    @Environment(\.olcu) private var o
    @Environment(\.isLuminanceReduced) private var kisik
    var body: some View {
        HStack(spacing: 7) {
            VStack(alignment: .leading, spacing: 1) {
                Text(rutin.ad).font(.system(size: o.ad - 1.5, weight: .semibold)).foregroundStyle(kisik ? Renk.kisikYazi : Color.white)
                    .lineLimit(2).multilineTextAlignment(.leading).minimumScaleFactor(0.85)
                Text("\(m.hareket(rutin.hr.count)) · ~\(rutin.dk) \(m("dk", "min"))").font(.system(size: o.bilgi)).foregroundStyle(kisik ? Renk.kisikSilik : Renk.soluk).lineLimit(1).minimumScaleFactor(0.65)
            }
            Spacer(minLength: 0)
            Image(systemName: "play.fill").font(.system(size: 13)).foregroundStyle(kisik ? Palet.esneme.kisik : Palet.esneme.vurgu)
        }
        .padding(.horizontal, 11)
        .padding(.vertical, 7)
        .frame(maxWidth: .infinity, minHeight: 48)
        .accessibilityElement(children: .combine)
        .accessibilityHint(m("Başlatır", "Starts"))
    }
}

struct EsnemeEkrani: View {
    @ObservedObject var model: SaatModel
    let e: SaatEsneme
    @Environment(\.olcu) private var o
    @Environment(\.sakin) private var sakin
    @Environment(\.isLuminanceReduced) private var kisik

    var body: some View {
        let m = model.m
        Group {
            if e.duruyor { durdu } else {
                Kalip(baslik: "\(e.sira + 1)/\(e.rutin.hr.count)", ok: true, geri: { model.esnemeDuraklat() }, geriAdi: m("Hareket \(e.sira + 1)/\(e.rutin.hr.count). Duraklat", "Move \(e.sira + 1) of \(e.rutin.hr.count). Pause")) {
                    VStack(spacing: 0) {
                        cizgi
                        switch e.evre {
                        case .calis: sureli
                        case .gecis: gecis(e.gecilecekTaraf == .sol ? m("Sola geç", "Switch to left") : e.gecilecekTaraf == .sag ? m("Sağa geç", "Switch to right") : m("Sıradaki set", "Next set"))
                        case .hazirlik: gecis(m("Hazırlan", "Get ready"))
                        case .tekrar: tekrarli
                        }
                    }
                    .padding(.horizontal, o.kenar)
                    .padding(.bottom, o.alt)
                }
            }
        }
        .environment(\.palet, .esneme)
        .onChange(of: sozlu) { _, y in AccessibilityNotification.Announcement(y).post() }      // VoiceOver: taraf ve hareket kendiliğinden değişince duyulsun
    }
    private var sozlu: String {
        let m = model.m, ad = e.hareket?.ad ?? "", yan = { (t: SaatEsneme.Taraf?) in t == .sag ? m("Sağ taraf", "Right side") : t == .sol ? m("Sol taraf", "Left side") : "" }
        switch e.evre {
        case .hazirlik: return ad + ". " + m("Hazırlan", "Get ready")
        case .gecis: return yan(e.gecilecekTaraf)
        case .calis: return yan(e.taraf) + " " + m("Başla", "Start")
        case .tekrar: return ad + ". " + yan(e.taraf)
        }
    }

    private var cizgi: some View {
        let n = e.hareket?.turSayisi ?? 1, simdi = e.evre == .gecis ? e.tur + 1 : e.tur
        return SetCizgisi(haller: (0..<n).map { $0 < simdi ? .yapildi : $0 == simdi ? .simdi : .bos }).padding(.top, 2)
    }
    private func ad(_ satir: Int) -> some View {
        Text(e.hareket?.ad ?? "").font(.system(size: o.ad, weight: .semibold)).foregroundStyle(kisik ? Renk.kisikYazi : Color.white)
            .lineLimit(satir).minimumScaleFactor(0.8).fixedSize(horizontal: false, vertical: true)
            .frame(maxWidth: .infinity, alignment: .leading).padding(.horizontal, o.ic)
    }
    /// "Sağ 1/2" · tek tarafta "Set 1/2" · tek setli tek tarafta boş
    private var nerede: some View {
        let m = model.m, h = e.hareket, setler = max(1, h?.sets ?? 1)
        let yan = e.taraf.map { $0 == .sag ? m("Sağ", "Right") : m("Sol", "Left") } ?? (setler > 1 ? "Set" : "")
        return HStack(spacing: 4) {
            Text(yan).fontWeight(.bold).foregroundStyle(kisik ? Renk.kisikYazi : Color.white)
            if setler > 1 { Text("\(e.setNo)/\(setler)").foregroundStyle(kisik ? Renk.kisikSilik : Renk.soluk) }
        }
        .font(.system(size: o.bilgi + 1)).monospacedDigit().lineLimit(1).fixedSize()
        .accessibilityElement(children: .combine)
    }
    private func sayac<V: View>(@ViewBuilder _ icerik: @escaping (Double, Bool) -> V) -> some View {
        TimelineView(.periodic(from: Date(timeIntervalSince1970: e.bitis / 1000 - 3600), by: 1)) { t in
            icerik(max(t.date.timeIntervalSince1970 * 1000, model.an - 1500), t.cadence == .minutes)
        }
    }
    private func saniye(_ an: Double) -> Int { Int(max(0, (e.bitis - an) / 1000 - 0.02).rounded(.up)) }

    private var sureli: some View {
        let m = model.m
        return VStack(spacing: 0) {
            Spacer(minLength: 2)
            ad(2)
            Spacer(minLength: 4)
            sayac { an, dakikada in
                let sn = saniye(an)
                VStack(spacing: 6) {
                    ViewThatFits(in: .vertical) {
                        rakam(sn, dakikada, o.sure * 0.92); rakam(sn, dakikada, o.sure * 0.78); rakam(sn, dakikada, o.sure * 0.62)
                    }
                    SureCubugu(oran: e.oran(an: an)).animation(sakin ? nil : .linear(duration: 1), value: sn)
                    HStack(spacing: 6) {
                        nerede
                        Spacer(minLength: 0)
                        if !kisik {
                            Text(e.nefesAl(an: an) ? m("Nefes al", "Breathe in") : m("Nefes ver", "Breathe out")).font(.system(size: o.bilgi, weight: .semibold)).foregroundStyle(Palet.esneme.vurgu)
                                .lineLimit(1).minimumScaleFactor(0.8).contentTransition(.opacity).animation(sakin ? nil : Canli.soluk, value: e.nefesAl(an: an)).accessibilityHidden(true)
                        }
                    }
                    .padding(.horizontal, o.ic)
                }
            }
            Spacer(minLength: 4)
            HStack(spacing: 6) {
                Button { model.esnemeUzat() } label: { Text(m("+15 sn", "+15 sec")) }.buttonStyle(SaatDugme(tur: .koyu, yari: true))
                Button { model.esnemeAtla() } label: { Text(m("Atla", "Skip")) }.buttonStyle(SaatDugme(tur: .beyaz, yari: true)).accessibilityLabel(m("Hareketi atla", "Skip this move"))
            }
        }
    }
    private func rakam(_ sn: Int, _ dakikada: Bool, _ boy: CGFloat) -> some View {
        BuyukYazi(metin: dakikada ? "\(max(1, Int((Double(sn) / 60).rounded(.up)))) \(model.m("dk", "min"))" : SaatYazi.sure(Double(sn)), boy: boy)
            .contentTransition(.numericText(countsDown: true))
            .animation(sakin ? nil : Canli.rakam, value: sn)
            .foregroundStyle(kisik ? Palet.esneme.kisik : Palet.esneme.vurgu)
            .frame(maxWidth: .infinity, alignment: .leading).padding(.horizontal, o.ic)
            .accessibilityLabel(model.m("Kalan süre \(sn) saniye", "\(sn) seconds left"))
    }

    /// Taraf değiştirme ve ilk hazırlık: 5 saniye sayar, kendisi başlar
    private func gecis(_ yazi: String) -> some View {
        let m = model.m, ilk = e.evre == .hazirlik
        return VStack(spacing: 0) {
            Spacer(minLength: 4)
            BuyukYazi(metin: m.buyuk(yazi), boy: o.kucuk ? 32 : 40).foregroundStyle(kisik ? Renk.kisikYazi : Color.white)
                .frame(maxWidth: .infinity, alignment: .leading).padding(.horizontal, o.ic)
            Spacer(minLength: 6)
            sayac { an, dakikada in
                let sn = saniye(an)
                ViewThatFits(in: .vertical) { BuyukYazi(metin: String(sn), boy: o.sure * 0.86); BuyukYazi(metin: String(sn), boy: o.sure * 0.66); BuyukYazi(metin: String(sn), boy: o.sure * 0.5) }
                    .opacity(dakikada ? 0 : 1)      // ekran dakikada bir yenilenirken donuk rakam görünmesin
                    .contentTransition(.numericText(countsDown: true)).animation(sakin ? nil : Canli.rakam, value: sn)
                    .foregroundStyle(kisik ? Palet.esneme.kisik : Palet.esneme.vurgu)
                    .frame(maxWidth: .infinity, alignment: .leading).padding(.horizontal, o.ic)
                    .accessibilityLabel(m("\(sn) saniye", "\(sn) seconds"))
            }
            Spacer(minLength: 6)
            if ilk { ad(2) } else {
                Text(e.hareket?.ad ?? "").font(.system(size: o.bilgi)).foregroundStyle(kisik ? Renk.kisikSilik : Renk.soluk).lineLimit(1)
                    .frame(maxWidth: .infinity, alignment: .leading).padding(.horizontal, o.ic)
            }
            Spacer(minLength: 4)
            HStack(spacing: 6) {
                if ilk {
                    Button { model.esnemeAtla() } label: { Text(m("Atla", "Skip")) }.buttonStyle(SaatDugme(tur: .koyu, yari: true)).accessibilityLabel(m("Hareketi atla", "Skip this move"))
                    Button { model.esnemeHemen() } label: { Text(m("Başla", "Start")) }.buttonStyle(SaatDugme(tur: .beyaz, yari: true))
                } else {
                    Button { model.esnemeHemen() } label: { Text(m("Başla", "Start")) }.buttonStyle(SaatDugme(tur: .beyaz)).accessibilityLabel(m("Beklemeden başla", "Start now"))
                }
            }
        }
    }

    private var tekrarli: some View {
        let m = model.m, sayi = String(Int(e.hareket?.reps ?? 0))
        return VStack(spacing: 0) {
            Spacer(minLength: 2)
            ad(2)
            Spacer(minLength: 4)
            HStack(alignment: .bottom, spacing: 4) {
                BuyukYazi(metin: sayi, boy: o.deger).fixedSize(horizontal: true, vertical: false)
                BuyukYazi(metin: m("tekrar", "reps"), boy: o.deger * 0.45)
            }
            .foregroundStyle(kisik ? Renk.kisikYazi : Color.white)
            .frame(maxWidth: .infinity, alignment: .leading).padding(.horizontal, o.ic)
            .accessibilityElement(children: .ignore)
            .accessibilityLabel(m("\(sayi) tekrar", "\(sayi) reps"))
            Spacer(minLength: 4)
            nerede.frame(maxWidth: .infinity, alignment: .leading).padding(.horizontal, o.ic)
            Spacer(minLength: 4)
            HStack(spacing: 6) {
                Button { model.esnemeAtla() } label: { Text(m("Atla", "Skip")) }.buttonStyle(SaatDugme(tur: .koyu, yari: true)).frame(width: o.genis * 0.36).accessibilityLabel(m("Hareketi atla", "Skip this move"))
                Button { model.esnemeBitti() } label: { Label(m("Bitti", "Done"), systemImage: "checkmark").labelStyle(DugmeYazisi()) }.buttonStyle(SaatDugme(yari: true))
            }
        }
    }

    /// "‹ 3/8"e dokununca: süre durur
    private var durdu: some View {
        let m = model.m
        return Kalip(baslik: m("Duraklatıldı", "Paused")) {
            VStack(spacing: 6) {
                Spacer(minLength: 0)
                ad(2)
                Text(m("Hareket \(e.sira + 1)/\(e.rutin.hr.count)", "Move \(e.sira + 1) of \(e.rutin.hr.count)")).font(.system(size: o.bilgi)).foregroundStyle(kisik ? Renk.kisikSilik : Renk.soluk)
                    .frame(maxWidth: .infinity, alignment: .leading).padding(.horizontal, o.ic)
                Spacer(minLength: 0)
                Button { model.esnemeSurdur() } label: { Label(m("Sürdür", "Resume"), systemImage: "play.fill").labelStyle(DugmeYazisi()) }.buttonStyle(SaatDugme())
                HStack(spacing: 6) {
                    if e.sira > 0 { Button { model.esnemeOnceki() } label: { Text(m("Önceki", "Previous")) }.buttonStyle(SaatDugme(tur: .koyu, yari: true)).accessibilityLabel(m("Önceki hareket", "Previous move")) }
                    Button { model.esnemeBitir() } label: { Text(m("Bitir", "End")) }.buttonStyle(SaatDugme(tur: .koyu, yari: true))
                }
            }
            .padding(.horizontal, o.kenar)
            .padding(.bottom, o.alt)
        }
    }
}

/// Bitiş: biten her hareket zaten yazılmıştır, "Kaydet" yoktur
struct EsnemeOzetEkrani: View {
    @ObservedObject var model: SaatModel
    let kare: SaatEsnemeOzeti
    @State private var say = false
    @Environment(\.olcu) private var o
    @Environment(\.sakin) private var sakin
    @Environment(\.isLuminanceReduced) private var kisik
    var body: some View {
        let m = model.m
        Kalip(baslik: m("Esneme", "Stretch")) {
            VStack(alignment: .leading, spacing: 0) {
                Spacer(minLength: 2)
                Text(kare.hepsi ? m("\(kare.ad) bitti", "\(kare.ad) done") : kare.ad).font(.system(size: o.ad, weight: .semibold)).foregroundStyle(kisik ? Renk.kisikYazi : Color.white)
                    .lineLimit(2).minimumScaleFactor(0.8).fixedSize(horizontal: false, vertical: true).padding(.horizontal, o.ic).padding(.bottom, 7)
                HStack(alignment: .top, spacing: o.kucuk ? 22 : 28) {
                    sayi(kare.hareket, m("hareket", kare.hareket == 1 ? "move" : "moves"), 0)
                    sayi(kare.dakika, m("dakika", kare.dakika == 1 ? "minute" : "minutes"), 1)
                }
                .padding(.horizontal, o.ic)
                Spacer(minLength: 6)
                if let n = kare.hafta { hafta(n) }
                Spacer(minLength: 6)
                Button { model.esnemeOzetiKapat() } label: { Text(m("Tamam", "Done")) }.buttonStyle(SaatDugme())
            }
            .padding(.horizontal, o.kenar)
            .padding(.bottom, o.alt)
        }
        .environment(\.palet, .esneme)
        .onAppear { say = true }
    }
    private func sayi(_ v: Int, _ ad: String, _ sira: Int) -> some View {
        let b: CGFloat = o.kucuk ? 32 : 38, son = Double(v)
        return VStack(alignment: .leading, spacing: 3) {
            BuyukYazi(metin: String(v), boy: b).hidden()
                .overlay(alignment: .leading) {
                    SayanYazi(deger: say || sakin ? son : 0, boy: b) { String(Int($0.rounded())) }
                        .animation(sakin ? nil : .easeOut(duration: 0.45).delay(0.3 + Double(sira) * 0.13), value: say)
                }
                .foregroundStyle(kisik ? Renk.kisikYazi : Color.white)
            Text(ad).font(.system(size: o.bilgi)).foregroundStyle(kisik ? Renk.kisikSilik : Renk.soluk).lineLimit(1)
        }
        .fixedSize()
        .accessibilityElement(children: .ignore)
        .accessibilityLabel("\(v) \(ad)")
    }
    private func hafta(_ n: Int) -> some View {
        let m = model.m
        return HStack(spacing: 8) {
            Image(systemName: "flame").font(.system(size: 14, weight: .semibold)).foregroundStyle(kisik ? Palet.esneme.kisik : Palet.esneme.vurgu)
            VStack(alignment: .leading, spacing: 1) {
                Text(m("Bu hafta \(n). gün", "Day \(n) this week"))
                if let s = kare.seri, s > 1 { Text(m("\(s) gün üst üste", "\(s) days in a row")) }
            }
            .font(.system(size: o.bilgi, weight: .medium)).foregroundStyle(kisik ? Renk.kisikYazi : Color.white).lineLimit(1).minimumScaleFactor(0.8)
            Spacer(minLength: 0)
        }
        .padding(.horizontal, 11).padding(.vertical, 6)
        .frame(maxWidth: .infinity, minHeight: 38)
        .background {
            let s = RoundedRectangle(cornerRadius: 13, style: .continuous)
            if kisik { s.strokeBorder(Renk.kisikCizgi, lineWidth: 1) } else { s.fill(Palet.esneme.kart) }
        }
        .accessibilityElement(children: .combine)
    }
}
