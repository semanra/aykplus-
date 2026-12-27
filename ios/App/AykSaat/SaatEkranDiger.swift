import SwiftUI

// Ana ekran, listeler, değer değiştirme, bitirme ve özet.

// MARK: Antrenman dışında

struct KilitliEkran: View {
    let m: SaatMetin
    @Environment(\.olcu) private var o
    var body: some View {
        VStack(spacing: 8) {
            Image(systemName: "lock").font(.system(size: 26, weight: .medium)).foregroundStyle(Renk.vurgu)
            Text(m("Kaydın okunamadı. Saatin kilidini aç.", "Couldn't read your data. Unlock your watch.")).font(.system(size: o.bilgi + 1, weight: .semibold)).multilineTextAlignment(.center)
        }
        .padding(.horizontal, o.baslikX)
        .frame(width: o.en, height: o.boy)
    }
}

/// Saatin diski dolu: işlem kaydedilemedi, ekranda da yapılmış görünmez
struct DiskUyarisi: View {
    @ObservedObject var model: SaatModel
    @Environment(\.olcu) private var o
    var body: some View {
        let m = model.m
        Kalip(baslik: m("Kaydedilemedi", "Not saved")) {
            VStack(spacing: 6) {
                Spacer(minLength: 0)
                Text(m("Son işlem saate yazılamadı. Saatte yer aç ve yeniden dene.", "The last change couldn't be written. Free up space on your watch and try again."))
                    .font(.system(size: o.bilgi + 1, weight: .semibold)).minimumScaleFactor(0.8).frame(maxWidth: .infinity, alignment: .leading).padding(.horizontal, o.ic)
                Spacer(minLength: 0)
                Button { model.diskUyarisiniKapat() } label: { Text(m("Tamam", "OK")) }.buttonStyle(SaatDugme(tur: .koyu))
            }
            .padding(.horizontal, o.kenar)
            .padding(.bottom, o.alt)
        }
    }
}

struct PlansizEkran: View {
    let m: SaatMetin
    @Environment(\.olcu) private var o
    @Environment(\.isLuminanceReduced) private var kisik
    var body: some View {
        LogoKalip {
            VStack(spacing: 8) {
                Image(systemName: "iphone").font(.system(size: o.kucuk ? 24 : 28, weight: .medium)).foregroundStyle(Renk.vurgu)
                    .frame(width: o.kucuk ? 54 : 66, height: o.kucuk ? 54 : 66)
                    .background { if !kisik { RoundedRectangle(cornerRadius: 18, style: .continuous).fill(Renk.panel) } }
                Text(m("Telefonda AYK+'ı bir kez aç", "Open AYK+ on your iPhone once")).font(.system(size: o.ad, weight: .semibold))
                Text(m("Programın saate gelir.", "Your program comes to your watch.")).font(.system(size: o.bilgi)).foregroundStyle(Renk.soluk)
            }
            .multilineTextAlignment(.center)
            .minimumScaleFactor(0.8)
            .padding(.horizontal, o.ic)
            .frame(maxHeight: .infinity)
        }
    }
}

/// Başlık yerinde AYK+ logosu olan kalıp
struct LogoKalip<Icerik: View>: View {
    @ViewBuilder var icerik: Icerik
    @Environment(\.olcu) private var o
    var body: some View {
        ZStack(alignment: .topLeading) {
            VStack(spacing: 0) {
                Color.clear.frame(height: o.ust)
                icerik.frame(maxWidth: .infinity, maxHeight: .infinity).padding(.horizontal, o.kenar).padding(.bottom, o.alt)
            }
            Image("Logo").resizable().scaledToFit().frame(height: o.kucuk ? 12 : 14)
                .frame(height: 20).padding(.leading, o.baslikX).padding(.top, o.saatY - 10)
                .accessibilityLabel("AYK+")
        }
        .frame(width: o.en, height: o.boy, alignment: .topLeading)
    }
}

struct AnaEkran: View {
    @ObservedObject var model: SaatModel
    @Environment(\.olcu) private var o
    @Environment(\.isLuminanceReduced) private var kisik

    var body: some View {
        let m = model.m, plan = model.c.durum.plan
        LogoKalip {
            if let plan, let s = suren(plan), model.secilenGun == nil || model.secilenGun == s.gun.id {
                // telefon bir süredir haber vermediyse ne zamanki bilgi olduğu yazar
                govde(etiket: model.an - plan.at < 120_000 ? m("Telefonda sürüyor", "In progress on iPhone") : m("Telefonda · son bilgi \(saat(plan.at))", "On iPhone · as of \(saat(plan.at))"),
                      gun: s.gun, alt: telefondaki(s), dugme: m("Sürdür", "Resume"), plan: plan)
            } else if let plan, let gun = plan.gun(model.secilenGun ?? "") ?? model.c.siradakiGun {
                govde(etiket: gun.id == model.c.siradakiGun?.id ? m("Sıradaki", "Up next") : m("Seçtiğin gün", "Your pick"), gun: gun,
                      alt: Text("\(m.hareket(gun.ex.count)) · ~\(SaatYazi.tahmin(gun)) \(m("dk", "min"))"), dugme: m("Başlat", "Start"), plan: plan)
            }
        }
    }

    private func suren(_ p: SaatPlan) -> (gun: SaatGun, acik: SaatPlan.Acik)? {
        guard let a = p.open, let g = p.gun(a.day), abs(model.an - a.st) < SaatCekirdek.enUzun, !model.c.durum.biten.contains(a.sid) else { return nil }
        return (g, a)
    }
    private func telefondaki(_ s: (gun: SaatGun, acik: SaatPlan.Acik)) -> Text {
        let cs = s.gun.ex.flatMap { SaatSira.calisma($0) }
        return Text("\(cs.filter { $0.d == 1 }.count)/\(cs.count) \(model.m("set", "sets")) · \(max(0, Int((model.an - s.acik.st) / 60_000))) \(model.m("dk", "min"))")      // "12:30" saat sanılıyordu
    }
    private func saat(_ ms: Double) -> String {
        Date(timeIntervalSince1970: ms / 1000).formatted(date: .omitted, time: .shortened)
    }

    /// Önceki antrenman telefona geçmediyse görünür
    private var bekliyor: some View {
        Label(model.m.bekliyor(model.c.bekleyenSet), systemImage: "iphone").labelStyle(DugmeYazisi(ara: 4))
            .font(.system(size: o.bilgi - 0.5, weight: .medium)).foregroundStyle(Renk.soluk).lineLimit(1).minimumScaleFactor(0.75)
    }
    @ViewBuilder private func altta(_ plan: SaatPlan) -> some View {
        let m = model.m, esneme = !model.c.rutinler.isEmpty
        HStack(spacing: 6) {
            if plan.days.count > 1 {
                Button { model.git(.gunler) } label: { altDugme(m("Başka gün", esneme ? "Other day" : "Another day"), ok: !esneme, renk: Color.white) }
                    .buttonStyle(SaatSatir(zemin: Renk.koyu, kose: 22))
            }
            if esneme {
                Button { model.git(.rutinler) } label: { altDugme(m("Esneme", "Stretch"), ok: plan.days.count < 2, renk: AykStyle.hex(0xB98AFF)) }
                    .buttonStyle(SaatSatir(zemin: AykStyle.hex(0x22153A), kose: 22))
            }
        }
    }
    private func altDugme(_ ad: String, ok: Bool, renk: Color) -> some View {
        HStack(spacing: 5) {
            Text(ad).font(.system(size: o.bilgi + 0.5, weight: .semibold)).lineLimit(1).minimumScaleFactor(0.75)
            if ok { Image(systemName: "chevron.right").font(.system(size: 11, weight: .semibold)) }
        }
        .foregroundStyle(kisik ? Renk.kisikSilik : renk)
        .padding(.horizontal, 5)
        .frame(maxWidth: .infinity)
        .frame(height: 44)
    }

    private func govde(etiket: String, gun: SaatGun, alt: Text, dugme: String, plan: SaatPlan) -> some View {
        let bekleyen = !model.c.durum.kuyruk.isEmpty
        return ViewThatFits(in: .vertical) {
            govde(etiket, gun, alt, dugme, plan, bekleyenAltta: bekleyen, bekleyenIcte: false)
            govde(etiket, gun, alt, dugme, plan, bekleyenAltta: false, bekleyenIcte: bekleyen)      // küçük saatte hareket sayısının yerine geçer
        }
    }
    private func govde(_ etiket: String, _ gun: SaatGun, _ alt: Text, _ dugme: String, _ plan: SaatPlan, bekleyenAltta: Bool, bekleyenIcte: Bool) -> some View {
        VStack(alignment: .leading, spacing: 0) {
            Spacer(minLength: 0)
            VStack(alignment: .leading, spacing: 5) {
                Text(etiket).font(.system(size: o.bilgi)).foregroundStyle(Renk.soluk).lineLimit(1).minimumScaleFactor(0.8).padding(.bottom, 2)      // "Ü"nün noktaları değmesin
                BuyukYazi(metin: model.m.buyuk(gun.dn), boy: o.kucuk ? 32 : 40).foregroundStyle(kisik ? Renk.kisikYazi : Color.white)
                if bekleyenIcte { bekliyor } else {
                    alt.font(.system(size: o.bilgi).monospacedDigit()).foregroundStyle(kisik ? Renk.kisikSilik : Renk.acik).lineLimit(1).minimumScaleFactor(0.8)
                }
            }
            .padding(.horizontal, o.ic)
            Spacer(minLength: 6)
            Button { model.antrenmanBaslat(gun.id) } label: { Label(dugme, systemImage: "play.fill").labelStyle(DugmeYazisi()) }
                .buttonStyle(SaatDugme())
            VStack(spacing: 4) {
                if bekleyenAltta { bekliyor }
                altta(plan)
            }
            .frame(maxWidth: .infinity)
            .padding(.top, 6)
        }
    }
}

struct GunlerEkrani: View {
    @ObservedObject var model: SaatModel
    @Environment(\.olcu) private var o
    var body: some View {
        let plan = model.c.durum.plan
        Kalip(baslik: model.m("Başka gün", "Another day"), ok: true, geri: { model.git(.akis) }, geriAdi: model.m("Geri", "Back")) {
            ScrollView {
                VStack(spacing: 5) {
                    ForEach(plan?.days ?? [], id: \.id) { g in
                        Button { model.secilenGun = g.id; model.git(.akis) } label: {
                            Satir(ad: g.dn, sag: "~\(SaatYazi.tahmin(g)) \(model.m("dk", "min"))", secili: false, soluk: false, tik: false)
                        }
                        .buttonStyle(SaatSatir(zemin: Renk.satir, cerceve: g.id == model.c.siradakiGun?.id))
                    }
                }
                .padding(.top, 44 - o.ust > 0 ? 44 - o.ust : 6)
                .padding(.horizontal, o.kenar)
                .padding(.bottom, o.alt + 8)
            }
        }
    }
}

struct Satir: View {
    let ad: String
    let sag: String
    let secili: Bool
    let soluk: Bool
    let tik: Bool
    var ok = false              // sağda "›": dokununca açılır
    @Environment(\.olcu) private var o
    @Environment(\.isLuminanceReduced) private var kisik
    var body: some View {
        HStack(spacing: 7) {
            Text(ad).font(.system(size: o.ad - 1.5, weight: .semibold)).foregroundStyle(soluk || kisik ? Renk.soluk : Color.white)
                .lineLimit(2).multilineTextAlignment(.leading).minimumScaleFactor(0.85)
            Spacer(minLength: 0)
            if tik { Image(systemName: "checkmark").font(.system(size: 13, weight: .bold)).foregroundStyle(Renk.vurgu) } else {
                if !sag.isEmpty { Text(sag).font(.system(size: o.bilgi, weight: .semibold).monospacedDigit()).foregroundStyle(secili ? Renk.vurgu : Renk.soluk).fixedSize() }
                if ok { Image(systemName: "chevron.right").font(.system(size: 12, weight: .semibold)).foregroundStyle(Renk.silik) }
            }
        }
        .padding(.horizontal, 11)
        .padding(.vertical, 5)
        .frame(maxWidth: .infinity, minHeight: 44)
        .accessibilityElement(children: .combine)
    }
}

// MARK: Hareketler

struct ListeEkrani: View {
    @ObservedObject var model: SaatModel
    @Environment(\.olcu) private var o

    var body: some View {
        let m = model.m, satirlar = model.satirlar()
        Kalip(baslik: m("Hareketler", "Exercises"), geri: { model.git(.akis) }, geriAdi: m("Kapat", "Close")) {
            ScrollViewReader { okuyucu in
                ScrollView {
                    VStack(spacing: 5) {
                        ForEach(satirlar) { s in
                            Button {
                                if s.simdi { model.git(.akis) } else if s.bitti { model.git(.setler(s.id)) } else { model.hareketeGec(s.id) }
                            } label: { Satir(ad: s.ad, sag: s.sayi, secili: s.simdi, soluk: s.bitti, tik: s.bitti) }
                                .buttonStyle(SaatSatir(zemin: s.simdi ? Renk.panel : Renk.satir, cerceve: s.simdi))
                                .id(s.id)
                        }
                        if let h = model.buHareket { buHarekette(h) }
                        Button { model.git(.bitir) } label: { Text(m("Bitir", "Finish")) }.buttonStyle(SaatDugme(tur: .beyaz)).padding(.top, 3)
                    }
                    .padding(.top, 44 - o.ust > 0 ? 44 - o.ust : 6)
                    .padding(.horizontal, o.kenar)
                    .padding(.bottom, o.alt)
                }
                .onAppear {
                    guard let i = satirlar.firstIndex(where: { $0.simdi }), i > 1 else { return }
                    okuyucu.scrollTo(satirlar[i - 1].id, anchor: .top)
                }
            }
        }
        .simultaneousGesture(DragGesture(minimumDistance: 24).onEnded { d in
            if d.translation.width < -44, abs(d.translation.width) > abs(d.translation.height) * 1.6 { model.git(.akis) }
        })
    }

    @ViewBuilder private func buHarekette(_ h: SaatHareket) -> some View {
        let m = model.m, cs = SaatSira.calisma(h), kare = model.setKaresi()
        HStack(spacing: 4) {
            Text(h.ad).lineLimit(1)
            Text("\(cs.filter { $0.d == 1 }.count)/\(cs.count)").monospacedDigit().contentTransition(.numericText()).fixedSize()
        }
        .font(.system(size: o.bilgi)).foregroundStyle(Renk.soluk)
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(.horizontal, o.ic).padding(.top, 9)
        let yapilan = h.sets.filter { $0.d == 1 }
        if yapilan.count > 1 {
            YaptinSatiri(etiket: m("Yaptıkların", "Your sets"), deger: String(yapilan.count)) { model.git(.setler(h.x)) }      // eski setler de düzeltilebilsin
        } else if let s = yapilan.first {
            YaptinSatiri(etiket: m("Yaptın", "Done"), deger: model.yazi.set(h, s)) { model.git(.deger(s.s, .tekrar)) }
        } else if let y = model.yaptin {
            YaptinSatiri(etiket: m("Yaptın", "Done"), deger: y.yazi) { model.git(.deger(y.set, .tekrar)) }
        }
        HStack(spacing: 5) {
            Button { model.setEkle(h.x, isinma: false) } label: { Label("Set", systemImage: "plus").labelStyle(DugmeYazisi(ara: 4)) }
                .buttonStyle(SaatDugme(tur: .koyu, yari: true)).accessibilityLabel(m("Set ekle", "Add set"))
            if h.kd == "weight" {
                Button { model.setEkle(h.x, isinma: true) } label: { Label(m("Isınma", "Warm-up"), systemImage: "plus").labelStyle(DugmeYazisi(ara: 4)) }
                    .buttonStyle(SaatDugme(tur: .koyu, yari: true)).accessibilityLabel(m("Isınma seti ekle", "Add warm-up set"))
            }
        }
        if let k = kare {
            if k.isinma {
                Button { model.isinmayiGec() } label: { Text(m("Isınmayı geç", "Skip warm-up")) }.buttonStyle(SaatDugme(tur: .koyu))
            } else {
                Button { model.setiAtla() } label: { Text(m("Seti atla", "Skip set")) }.buttonStyle(SaatDugme(tur: .koyu))
            }
        }
    }
}

/// Bir hareketin yapılmış setleri: dokununca düzeltilir; "+ Set" bir set daha ekler ve sırayı ona geçirir
struct SetlerEkrani: View {
    @ObservedObject var model: SaatModel
    let hareket: String
    @Environment(\.olcu) private var o
    var body: some View {
        let h = model.c.hareketler().first { $0.x == hareket }
        Kalip(baslik: model.m("Yaptıkların", "Your sets"), ok: true, geri: { model.git(.liste) }, geriAdi: model.m("Hareketler", "Exercises")) {
            ScrollView {
                VStack(alignment: .leading, spacing: 5) {
                    if let h {
                        Text(h.ad).font(.system(size: o.ad, weight: .semibold)).lineLimit(2).padding(.horizontal, o.ic).padding(.bottom, 2)
                        ForEach(h.sets.filter { $0.d == 1 }, id: \.s) { s in
                            Button { model.git(.deger(s.s, .tekrar)) } label: {
                                Satir(ad: model.yazi.set(h, s), sag: SaatSira.isinma(h, s) ? model.m("Isınma", "Warm-up") : "", secili: false, soluk: false, tik: false, ok: true)
                            }
                            .buttonStyle(SaatSatir(zemin: Renk.satir))
                        }
                        Button { model.setEkleVeGec(h.x) } label: { Label("Set", systemImage: "plus").labelStyle(DugmeYazisi(ara: 4)) }
                            .buttonStyle(SaatDugme(tur: .koyu)).accessibilityLabel(model.m("Set ekle", "Add set")).padding(.top, 2)
                    }
                }
                .padding(.top, 44 - o.ust > 0 ? 44 - o.ust : 6)
                .padding(.horizontal, o.kenar)
                .padding(.bottom, o.alt + 8)
            }
        }
    }
}

// MARK: Değer değiştirme

/// İki sayı yan yana, dokunulan değişir. Dönen teker yalnız sayıya dokununca çalışır, 5 sn dokunulmazsa kilitlenir.
struct DegerEkrani: View {
    @ObservedObject var model: SaatModel
    let set: String
    let alan: SaatModel.Alan

    @State private var secili: SaatModel.Alan = .kilo
    @State private var kg: Double = 0
    @State private var tekrar: Double = 0
    @State private var sure: Double = 0
    @State private var kurulu = false
    @State private var degisen: Set<Int> = []           // 0 kilo · 1 tekrar · 2 süre: yalnız değişen yazılır
    @State private var tekerAcik = true
    @State private var teker: Double = 0
    @State private var tekerSon: Double = 0
    @State private var kilitle: Task<Void, Never>?
    @FocusState private var odak: Bool
    @Environment(\.olcu) private var o

    var body: some View {
        let m = model.m
        if let b = model.c.bul(set) {
            let h = b.h, yapildi = b.s.d == 1
            Kalip(baslik: yapildi ? m("Düzelt", "Edit") : secili == .tekrar ? m("Tekrar", "Reps") : secili == .sure ? m("Süre", "Time") : m("Kilo", "Weight"),
                  ok: true, geri: { model.git(.akis) }, geriAdi: m("Vazgeç", "Cancel"), arkada: true) {
                VStack(spacing: 6) {
                    Spacer(minLength: 0)
                    HStack(spacing: 6) {
                        if h.kd == "weight" {
                            kutu(.kilo, model.yazi.kilo(h, kg), h.bw == 1 && kg <= 0 ? nil : model.yazi.birim, m("Kilo", "Weight")).frame(maxWidth: .infinity)
                            kutu(.tekrar, model.yazi.sayi(tekrar), nil, m("Tekrar", "Reps")).frame(width: o.genis * 0.36)
                        } else {
                            kutu(.sure, model.yazi.sayi(sure), h.kd == "cardio" ? m("dk", "min") : m("sn", "sec"), m("Süre", "Time")).frame(maxWidth: .infinity)
                        }
                    }
                    .focusable()
                    .focused($odak)
                    .digitalCrownRotation($teker, from: -100_000, through: 100_000, by: 1, sensitivity: .low, isContinuous: false, isHapticFeedbackEnabled: tekerAcik)
                    .onChange(of: teker) { _, yeni in
                        let fark = Int((yeni - tekerSon).rounded())
                        guard fark != 0 else { return }
                        tekerSon += Double(fark)
                        if tekerAcik { adim(h, fark, ince: true); tekeriAc() }
                    }
                    Spacer(minLength: 0)
                    HStack(spacing: 6) {
                        Button { adim(h, -1, ince: false); sayDokunus() } label: { Image(systemName: "minus").font(.system(size: 20, weight: .bold)) }
                            .buttonStyle(SaatDugme(tur: .koyu)).accessibilityLabel(m("Azalt", "Decrease"))
                        Button { adim(h, 1, ince: false); sayDokunus() } label: { Image(systemName: "plus").font(.system(size: 20, weight: .bold)) }
                            .buttonStyle(SaatDugme(tur: .koyu)).accessibilityLabel(m("Artır", "Increase"))
                    }
                    .buttonRepeatBehavior(.enabled)
                    HStack(spacing: 6) {
                        if yapildi {
                            Button { model.geriAl(set) } label: { Text(m("Geri al", "Undo")) }.buttonStyle(SaatDugme(tur: .koyu, yari: true))
                        }
                        Button { model.degerYaz(set, yazilacak(h)) } label: { Text(m("Tamam", "Done")) }.buttonStyle(SaatDugme(yari: yapildi))
                    }
                }
                .padding(.horizontal, o.kenar)
                .padding(.bottom, o.alt)
            }
            .onAppear { kur(b.h, b.s) }
            .onDisappear { kilitle?.cancel() }
        } else {
            Color.black.onAppear { model.git(.akis) }        // set bu arada telefonda silindi
        }
    }

    private func kur(_ h: SaatHareket, _ s: SaatSet) {
        guard !kurulu else { return }
        kurulu = true
        secili = h.kd == "weight" ? (alan == .sure ? .kilo : alan) : .sure
        kg = s.kg ?? 0
        tekrar = s.reps ?? 0
        sure = h.kd == "cardio" ? ((s.min ?? 0) * 10).rounded() / 10 : s.sec ?? 0
        odak = true
        tekeriAc()
    }
    private func tekeriAc() {
        withAnimation(Canli.soluk) { tekerAcik = true }
        kilitle?.cancel()
        kilitle = Task {
            try? await Task.sleep(for: .seconds(5))
            guard !Task.isCancelled else { return }
            withAnimation(Canli.soluk) { tekerAcik = false }
        }
    }
    /// − / + tekeri açmaz; açıksa süresini uzatır
    private func sayDokunus() { if tekerAcik { tekeriAc() } }

    private func adim(_ h: SaatHareket, _ fark: Int, ince: Bool) {
        withAnimation(Canli.rakam) {
            switch secili {
            case .kilo:
                for _ in 0..<min(20, abs(fark)) { kg = model.yazi.adim(h, kg: kg, yon: fark > 0 ? 1 : -1, ince: ince) }
                degisen.insert(0)
            case .tekrar:
                tekrar = min(9999, max(1, tekrar + Double(fark)))
                degisen.insert(1)
            case .sure:
                let a: Double = h.kd == "cardio" || ince ? 1 : 5
                sure = min(h.kd == "cardio" ? 1000 : 36000, max(1, sure + Double(fark) * a))
                degisen.insert(2)
            }
        }
    }
    private func yazilacak(_ h: SaatHareket) -> SaatDeger {
        var d = SaatDeger()
        if degisen.contains(0) { d.kg = kg }
        if degisen.contains(1) { d.reps = tekrar }
        if degisen.contains(2) { if h.kd == "cardio" { d.min = sure } else { d.sec = sure } }
        return d
    }

    private func kutu(_ a: SaatModel.Alan, _ metin: String, _ birim: String?, _ ad: String) -> some View {
        let boy: CGFloat = o.kucuk ? 34 : 42
        return Button {
            secili = a
            odak = true
            tekeriAc()
        } label: {
            // Sığmayan sayı birimiyle birlikte küçülür, "kg" aşağı kaymaz
            ViewThatFits(in: .horizontal) {
                kutuYazisi(metin, birim, boy)
                kutuYazisi(metin, birim, boy * 0.9)
                kutuYazisi(metin, birim, boy * 0.8)
                kutuYazisi(metin, birim, boy * 0.7)
                kutuYazisi(metin, birim, boy * 0.6)
            }
            .foregroundStyle(Color.white)
            .padding(.horizontal, 7)
            .frame(maxWidth: .infinity)
            .frame(height: o.kucuk ? 46 : 56)
        }
        .buttonStyle(SaatSatir(zemin: secili == a ? Renk.panel : Renk.satir, cerceve: secili == a && tekerAcik, kose: 16))
        .accessibilityLabel("\(ad) \(metin) \(birim ?? "")")
        .accessibilityAddTraits(secili == a ? .isSelected : [])
    }
    private func kutuYazisi(_ metin: String, _ birim: String?, _ boy: CGFloat) -> some View {
        HStack(spacing: 2) {
            BuyukYazi(metin: metin, boy: boy).fixedSize().contentTransition(.numericText())
            if let birim { Text(birim).font(AykStyle.display(boy * 0.46)).foregroundStyle(Renk.acik).fixedSize().padding(.top, boy * 0.265) }
        }
    }
}

// MARK: Bitirme ve özet

struct BitirEkrani: View {
    @ObservedObject var model: SaatModel
    @Environment(\.olcu) private var o
    var body: some View {
        let m = model.m, s = model.c.sayim()
        Kalip(baslik: m("Bitir", "Finish")) {
            VStack(spacing: 6) {
                Spacer(minLength: 0)
                ViewThatFits(in: .vertical) {
                    soru(altyazi: true)
                    soru(altyazi: false)
                }
                .layoutPriority(1)          // boşluklar yeri paylaşmasın, yoksa alt yazı sığdığı hâlde düşer
                Spacer(minLength: 0)
                if s.yapilan > 0 {
                    Button { model.bitir() } label: { Text(m("Kaydet", "Save")) }.buttonStyle(SaatDugme())
                    Button { model.git(.akis) } label: { Text(m("Devam et", "Keep going")) }.buttonStyle(SaatDugme(tur: .koyu))
                } else {
                    // sırada set kalmadıysa (hepsi atlandı) listeye: oradan harekete dokununca setleri geri açılır
                    Button { model.git(model.c.siradaki() == nil ? .liste : .akis) } label: { Text(m("Devam et", "Keep going")) }.buttonStyle(SaatDugme())
                    Button { model.birak() } label: { Text(m("Antrenmandan çık", "Leave workout")) }.buttonStyle(SaatDugme(tur: .koyu))
                }
            }
            .padding(.horizontal, o.kenar)
            .padding(.bottom, o.alt)
        }
    }
    private func soru(altyazi: Bool) -> some View {
        let m = model.m, s = model.c.sayim()
        return VStack(alignment: .leading, spacing: 5) {
            if model.unutuldu { Text(m("Antrenman sürüyor mu?", "Still working out?")).font(.system(size: o.bilgi)).foregroundStyle(Renk.soluk) }
            Text(s.yapilan > 0 ? m.kaydedilsinMi(s.yapilan) : isinmaVar ? m("Yalnız ısınma yaptın", "Only warm-ups done") : m("Henüz set yapmadın", "No sets done yet"))
                .font(.system(size: o.ad + (o.kucuk ? 1 : 3), weight: .semibold)).lineLimit(1).minimumScaleFactor(0.7)      // "mi?" tek başına alt satıra düşmesin
            if altyazi {
                Text(s.yapilan > 0 ? m.yapildi(s.yapilan, s.toplam) : m("Kaydedilecek çalışma seti yok.", "There are no working sets to save."))
                    .font(.system(size: o.bilgi)).foregroundStyle(Renk.soluk).lineLimit(2).fixedSize(horizontal: false, vertical: true)
            }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(.horizontal, o.ic)
    }
    private var isinmaVar: Bool { model.c.hareketler().contains { $0.sets.contains { $0.d == 1 } } }
}

/// Antrenman ilk başladığında bir kez, Apple'ın izin penceresinden önce. Vazgeçme düğmesi yok (App Review 5.1.1): izin o pencerede reddedilir. Ayar sonra telefonda değişir (Profil → Veri ve yedekleme)
struct SaglikSorusu: View {
    @ObservedObject var model: SaatModel
    @Environment(\.olcu) private var o
    var body: some View {
        let m = model.m
        Kalip(baslik: m("Apple Sağlık", "Apple Health")) {
            VStack(spacing: 6) {
                Spacer(minLength: 0)
                ViewThatFits(in: .vertical) {
                    soru(altyazi: true)
                    soru(altyazi: false)
                }
                .layoutPriority(1)          // boşluklar yeri paylaşmasın, yoksa alt yazı sığdığı hâlde düşer
                Spacer(minLength: 0)
                Button { model.saglikDevam() } label: { Text(m("Devam", "Continue")) }.buttonStyle(SaatDugme())
            }
            .padding(.horizontal, o.kenar)
            .padding(.bottom, o.alt)
        }
    }
    private func soru(altyazi: Bool) -> some View {
        let m = model.m
        return VStack(alignment: .leading, spacing: 5) {
            Text(m("İzin verirsen antrenmanların Apple Sağlık'a yazılır ve nabzın görünür.", "If you allow it, workouts are saved to Apple Health and your heart rate is shown."))
                .font(.system(size: o.ad, weight: .semibold)).lineLimit(5).fixedSize(horizontal: false, vertical: true)
            if altyazi {
                Text(m("Sonra telefondan kapatabilirsin.", "You can turn this off later on iPhone."))
                    .font(.system(size: o.bilgi)).foregroundStyle(Renk.soluk).lineLimit(2).fixedSize(horizontal: false, vertical: true)
            }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(.horizontal, o.ic)
    }
}

struct OzetEkrani: View {
    @ObservedObject var model: SaatModel
    let kare: OzetKare
    @State private var say = false
    @Environment(\.olcu) private var o
    @Environment(\.sakin) private var sakin
    @Environment(\.isLuminanceReduced) private var kisik

    var body: some View {
        let m = model.m
        Kalip(baslik: m("Özet", "Summary"), ok: !kare.kaydedildi, geri: kare.kaydedildi ? nil : { model.git(.liste) }, geriAdi: m("Hareketler", "Exercises")) {
            VStack(spacing: 0) {
                ViewThatFits(in: .vertical) {
                    icerik(gun: true, rekor: 2)
                    icerik(gun: true, rekor: 1)
                    icerik(gun: false, rekor: 1)
                    icerik(gun: false, rekor: 1, kisa: true)
                    icerik(gun: false, rekor: 0)
                }
                .frame(maxHeight: .infinity)
                if kare.kaydedildi {
                    if let r = kare.esneme {
                        HStack(spacing: 6) {
                            Button { model.ozetiKapat() } label: { Text(m("Tamam", "Done")) }.buttonStyle(SaatDugme(tur: .koyu, yari: true)).frame(width: o.genis * 0.36)
                            Button { model.ozettenEsneme(r) } label: { Text(m("Esneme · \(r.dk) dk", o.kucuk ? "Stretch \(r.dk) min" : "Stretch · \(r.dk) min")) }.buttonStyle(SaatDugme(yari: true)).environment(\.palet, .esneme)
                        }
                    } else {
                        Button { model.ozetiKapat() } label: { Text(m("Tamam", "Done")) }.buttonStyle(SaatDugme(tur: .koyu))
                    }
                } else {
                    Button { model.bitir() } label: { Text(m("Kaydet", "Save")) }.buttonStyle(SaatDugme())
                }
            }
            .padding(.horizontal, o.kenar)
            .padding(.bottom, o.alt)
        }
        .onAppear { say = true }
    }

    private func icerik(gun: Bool, rekor: Int, kisa: Bool = false) -> some View {
        VStack(alignment: .leading, spacing: 0) {
            Spacer(minLength: 2)
            if gun { Text(kare.gun).font(.system(size: o.ad, weight: .semibold)).lineLimit(1).minimumScaleFactor(0.8).padding(.horizontal, o.ic).padding(.bottom, 6) }
            ViewThatFits(in: .horizontal) {
                sayilar(1)
                sayilar(0.87)
                sayilar(0.75)
                sayilar(0.62)
            }
            .padding(.horizontal, o.ic)
            Spacer(minLength: 5)
            if rekor > 0, !kare.rekor.isEmpty {
                VStack(spacing: 4) {
                    ForEach(Array(kare.rekor.prefix(rekor).enumerated()), id: \.offset) { i, r in
                        RekorSatiri(ad: r.ad, deger: i == rekor - 1 && kare.rekor.count > rekor ? "\(r.deger)  +\(kare.rekor.count - rekor)" : r.deger, kisa: kisa, en: model.m.en)
                    }
                }
                Spacer(minLength: 5)
            }
            if kare.kaydedildi { durum }
            Spacer(minLength: kare.kaydedildi ? 5 : 2)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }

    private func sayilar(_ oran: CGFloat) -> some View {
        let b: CGFloat = (o.kucuk ? 30 : 36) * oran
        return HStack(alignment: .top, spacing: 0) {
            sayi(Double(kare.set), model.m("set", "sets"), 0, b, ek: kare.set < kare.toplam ? "/\(kare.toplam)" : "") { model.yazi.sayi($0.rounded()) }
            Spacer(minLength: 15)
            sayi(Double(kare.dakika), model.m("dk", "min"), 1, b) { model.yazi.sayi($0.rounded()) }
            if kare.tonaj > 0 {
                Spacer(minLength: 15)
                sayi(kare.tonaj, kare.birim, 2, b) { model.yazi.binlik($0) }
            } else if kare.kardiyo > 0 {
                Spacer(minLength: 15)
                sayi(kare.kardiyo, model.m("dk kardiyo", "min cardio"), 2, b) { model.yazi.sayi($0.rounded()) }
            }
        }
    }
    private func sayi(_ v: Double, _ ad: String, _ sira: Int, _ b: CGFloat, ek: String = "", _ yaz: @escaping (Double) -> String) -> some View {
        return VStack(alignment: .leading, spacing: 3) {
            HStack(alignment: .bottom, spacing: 1) {
                BuyukYazi(metin: yaz(v), boy: b).hidden()        // yer baştan son değere göre ayrılır, sayarken hiçbir şey kaymaz
                    .overlay(alignment: .leading) {
                        SayanYazi(deger: say || sakin ? v : 0, boy: b, yaz: yaz)
                            .animation(sakin ? nil : .easeOut(duration: 0.45).delay(0.3 + Double(sira) * 0.13), value: say)
                    }
                if !ek.isEmpty { BuyukYazi(metin: ek, boy: b * 0.6).foregroundStyle(Renk.silik) }
            }
            .foregroundStyle(kisik ? Renk.kisikYazi : Color.white)
            Text(ad).font(.system(size: o.bilgi)).foregroundStyle(Renk.soluk).lineLimit(1)
        }
        .fixedSize()
        .accessibilityElement(children: .ignore)
        .accessibilityLabel("\(yaz(v))\(ek) \(ad)")
    }

    private var durum: some View {
        let gecti = model.c.durum.kuyruk.isEmpty
        return Label(kare.telefonda ? model.m("Telefonda kaydedildi", "Saved on iPhone") : gecti ? model.m("Telefona geçti", "Sent to iPhone") : model.m.bekliyor(model.c.bekleyenSet),
                     systemImage: gecti || kare.telefonda ? "checkmark" : "iphone")
            .labelStyle(DugmeYazisi(ara: 5))
            .font(.system(size: o.bilgi, weight: .semibold))
            .foregroundStyle(kisik ? Renk.kisikSilik : gecti || kare.telefonda ? Renk.vurgu : Color.white)
            .lineLimit(1).minimumScaleFactor(0.75)
            .frame(maxWidth: .infinity)
    }
}

/// Yeni rekor; yıldız bir kez belirir
struct RekorSatiri: View {
    let ad: String
    let deger: String
    let kisa: Bool
    let en: Bool
    @State private var belirdi = false
    @Environment(\.olcu) private var o
    @Environment(\.sakin) private var sakin
    @Environment(\.isLuminanceReduced) private var kisik
    var body: some View {
        HStack(spacing: 7) {
            Image(systemName: "star").font(.system(size: 14, weight: .semibold)).foregroundStyle(kisik ? Renk.vurguKisik : Renk.vurgu)
                .scaleEffect(belirdi || sakin ? 1 : 0.3).opacity(belirdi || sakin ? 1 : 0).rotationEffect(.degrees(belirdi || sakin ? 0 : -30))
            // Değer ("102,5 × 12") ne bölünür ne kesilir. Üç satıra yer yoksa (kisa) ad kısalır.
            Group {
                if kisa {
                    VStack(alignment: .leading, spacing: 1) {
                        Text(ad).lineLimit(1).minimumScaleFactor(0.8)
                        Text(deger).lineLimit(1).fixedSize()
                    }
                } else {
                    Text("\(ad) \(deger.replacingOccurrences(of: " ", with: "\u{00A0}"))").multilineTextAlignment(.leading).fixedSize(horizontal: false, vertical: true)
                }
            }
            .font(.system(size: o.bilgi, weight: .semibold))
            Spacer(minLength: 0)
        }
        .padding(.horizontal, 10)
        .padding(.vertical, 5)
        .frame(maxWidth: .infinity, minHeight: 34)
        .background {
            let s = RoundedRectangle(cornerRadius: 13, style: .continuous)
            if kisik { s.strokeBorder(Renk.kisikCizgi, lineWidth: 1) } else { s.fill(Renk.kart) }
        }
        .accessibilityElement(children: .combine)
        .accessibilityLabel(en ? "New record: \(ad) \(deger)" : "Yeni rekor: \(ad) \(deger)")
        .onAppear { withAnimation(.spring(duration: 0.42, bounce: 0.4).delay(1.0)) { belirdi = true } }
    }
}
