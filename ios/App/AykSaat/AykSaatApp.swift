import SwiftUI
import WatchKit
import WatchConnectivity

// AYK+ Apple Watch uygulaması (App Store 1.2, docs/PLAN-watch.md). Kurallar AykSaatCekirdek'te, ekranla kural arası SaatModel'de.
@main
struct AykSaatApp: App {
    @WKApplicationDelegateAdaptor(SaatDelege.self) private var delege
    var body: some Scene {
        WindowGroup { KokEkran(model: .ortak) }
    }
}

@MainActor
final class SaatDelege: NSObject, WKApplicationDelegate {
    func applicationDidFinishLaunching() {
        #if targetEnvironment(simulator)
        if SaatOrnek.istenen != nil { return }      // ekran görüntüsü: telefona bağlanma
        #endif
        SaatModel.ortak.basla()
    }
    /// Antrenman sırasında çöktüyse sistem uygulamayı yeniden açar
    func handleActiveWorkoutRecovery() { SaatModel.ortak.saglikKurtar() }
    /// Uygulama kapalıyken telefondan plan gelince sistem kısa süre uyandırır
    func handle(_ backgroundTasks: Set<WKRefreshBackgroundTask>) {
        for t in backgroundTasks {
            guard t is WKWatchConnectivityRefreshBackgroundTask else { t.setTaskCompletedWithSnapshot(false); continue }
            // paket bağlantı açılınca gelir ve hemen diske yazılır; kısa bir pay yeter
            DispatchQueue.main.asyncAfter(deadline: .now() + 4) { t.setTaskCompletedWithSnapshot(false) }
        }
    }
}

struct KokEkran: View {
    @ObservedObject var model: SaatModel
    @Environment(\.scenePhase) private var evre
    @Environment(\.accessibilityReduceMotion) private var azalt
    @Environment(\.isLuminanceReduced) private var kisik

    private var kisikMi: Bool {
        #if targetEnvironment(simulator)
        if SaatOrnek.istenen?.hasPrefix("kisik") == true { return true }
        #endif
        return kisik
    }

    @ViewBuilder private var kok: some View {
        #if targetEnvironment(simulator)
        if SaatOrnek.istenen?.hasPrefix("kadran") == true { KadranOrnegi(model: model) } else { Ekranlar(model: model) }
        #else
        Ekranlar(model: model)
        #endif
    }

    var body: some View {
        GeometryReader { g in
            let i = g.safeAreaInsets
            let o = Olcu(en: g.size.width + i.leading + i.trailing, boy: g.size.height + i.top + i.bottom, guvenliUst: i.top)
            kok
                .environment(\.olcu, o)
                .environment(\.sakin, azalt || kisikMi)
                .environment(\.isLuminanceReduced, kisikMi)
                .environment(\.locale, Locale(identifier: model.m.en ? "en" : "tr"))
                .frame(width: o.en, height: o.boy)
                .ignoresSafeArea()
        }
        .background(Color.black)
        .onAppear {
            model.sakin = azalt || kisikMi
            #if targetEnvironment(simulator)
            if let e = SaatOrnek.istenen { SaatOrnek.yukle(e, model) }
            #endif
        }
        .onChange(of: azalt || kisik) { _, yeni in model.sakin = yeni }
        .onChange(of: evre) { _, yeni in if yeni == .active { model.tazele() } }
    }
}

/// Hangi ekranın açık olduğuna yalnız burası karar verir
struct Ekranlar: View {
    @ObservedObject var model: SaatModel
    @Environment(\.sakin) private var sakin

    private func gecis(_ kenar: Edge) -> AnyTransition {
        sakin ? .opacity : .asymmetric(insertion: .move(edge: kenar), removal: .opacity)
    }
    private var belir: AnyTransition { sakin ? .opacity : .asymmetric(insertion: .scale(scale: 0.94).combined(with: .opacity), removal: .opacity) }

    var body: some View {
        ZStack {
            Color.black
            if !model.hazir {
                KilitliEkran(m: model.m)
            } else if model.c.durum.oturum == nil {
                disarida
            } else if model.saglikSorusu {
                SaglikSorusu(model: model).transition(gecis(.bottom))
            } else {
                antrenman
            }
            if model.diskHatasi { DiskUyarisi(model: model).transition(.opacity) }
        }
    }
    @ViewBuilder private var disarida: some View {
        if let e = model.c.durum.esneme {
            EsnemeEkrani(model: model, e: e).transition(belir)
        } else if let k = model.esnemeOzeti {
            EsnemeOzetEkrani(model: model, kare: k).transition(gecis(.bottom))
        } else if let o = model.ozet {
            OzetEkrani(model: model, kare: o).transition(gecis(.bottom))
        } else if model.c.durum.plan == nil || model.c.durum.plan?.days.isEmpty == true {
            PlansizEkran(m: model.m).transition(.opacity)
        } else if model.yer == .gunler {
            GunlerEkrani(model: model).transition(gecis(.trailing))
        } else if model.yer == .rutinler {
            RutinlerEkrani(model: model).transition(gecis(.trailing))
        } else {
            AnaEkran(model: model).transition(gecis(.leading))
        }
    }
    @ViewBuilder private var antrenman: some View {
        switch model.yer {
        case .liste: ListeEkrani(model: model).transition(gecis(.leading))
        case .setler(let x): SetlerEkrani(model: model, hareket: x).transition(gecis(.trailing))
        case .deger(let s, let alan): DegerEkrani(model: model, set: s, alan: alan).id(s).transition(gecis(.trailing))
        case .bitir: BitirEkrani(model: model).transition(gecis(.trailing))
        case .akis, .gunler, .rutinler: akis
        }
    }
    @ViewBuilder private var akis: some View {
        // Tamamla'dan sonra aynı set karesi 0,4 sn daha durur (✓ çizilir, çizgi dolar): iki hâl AYNI görünüm olmalı, yoksa çizim oynamaz
        let set = model.gecis ?? (model.dinleniyor || model.c.sayac != nil ? nil : model.setKaresi())
        if let k = set {
            SetEkrani(model: model, kare: k).id(k.set).transition(gecis(.bottom))
        } else if model.dinleniyor {
            DinlenmeEkrani(model: model).transition(belir)
        } else if let s = model.c.sayac, let k = model.setKaresi() {
            SayacEkrani(model: model, kare: k, bas: s.bas).transition(belir)
        } else if let o = model.ozetKaresi(kaydedildi: false), o.set > 0 {
            OzetEkrani(model: model, kare: o).transition(gecis(.bottom))
        } else {
            BitirEkrani(model: model).transition(gecis(.bottom))        // bütün setler atlandı: kaydedilecek bir şey yok
        }
    }
}
