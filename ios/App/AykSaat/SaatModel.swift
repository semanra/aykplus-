import SwiftUI
import WatchKit
import WidgetKit

// Ekranla kural çekirdeği arasındaki tek yer. Kural burada YOKTUR (SaatCekirdek); burası sırayı korur:
// disk → ekran → titreşim → telefona gönderme. Diske yazılamayan işlem yapılmış sayılmaz.
@MainActor
final class SaatModel: ObservableObject {
    static let ortak = SaatModel()

    enum Alan: Equatable { case kilo, tekrar, sure }
    enum Yer: Equatable { case akis, liste, setler(String), deger(String, Alan), bitir, gunler, rutinler }

    @Published private(set) var c: SaatCekirdek
    @Published private(set) var hazir = false           // disk okundu mu (saat kilitliyken okunamaz)
    @Published var yer: Yer = .akis
    @Published private(set) var dinleniyor = false
    @Published private(set) var bittiYazisi = false     // dinlenme biter bitmez kısa süre "Dinlenme bitti"
    @Published private(set) var gecis: SetKare?         // Tamamla'dan hemen sonra: ✓ ve dolan çizgi görünürken eski set ekranı
    @Published private(set) var ozet: OzetKare?         // kaydedilen antrenmanın özeti
    @Published private(set) var esnemeOzeti: SaatEsnemeOzeti?
    @Published private(set) var diskHatasi = false
    @Published var secilenGun: String?
    @Published var sakin = false                        // Hareketi Azalt veya kısık ekran
    @Published private(set) var saglikSorusu = false    // izin penceresinden önceki Apple Sağlık açıklaması
    @Published private(set) var nabiz: Int?             // yalnız ekranda; hiçbir yere kaydedilmez

    private let depo: SaatDepo
    private let baglanti = SaatBaglanti()
    private let saglik = SaatSaglik()
    private let bildirim = SaatBildirim()
    private let uzatma = SaatUzatma()
    private var bagli = false                           // basla() çağrıldı; ekran görüntüsü örneklerinde Sağlık ve bildirim hiç çalışmaz
    private var nabizIsi: Task<Void, Never>?
    private var bosIsi: Task<Void, Never>?
    private var dinlenmeIsi: Task<Void, Never>?
    private var sayacIsi: Task<Void, Never>?
    private var esnemeIsi: Task<Void, Never>?
    private var yaziIsi: Task<Void, Never>?
    private var gecisIsi: Task<Void, Never>?
    private var sorulan: Double = -1                    // "Antrenman sürüyor mu?" bu son işlem için soruldu
    private var acilis: Double = 0                      // antrenmanın bu saatte açıldığı an (telefonda çok önce başlamış olabilir)
    private var koruma: Double = 0                      // ekran değişince düğmeler aynı yerde durur: çift basış yeni ekranın düğmesine gitmesin
    private func koru(_ ms: Double = 700) { koruma = an + ms }
    private var korumada: Bool { an < koruma }

    init(klasor: URL? = nil) {
        let kok = klasor ?? FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask).first ?? FileManager.default.temporaryDirectory
        depo = SaatDepo(klasor: kok.appendingPathComponent("AykSaat", isDirectory: true))
        c = SaatCekirdek(SaatDurum(w: ""))
        diskiOku()
    }

    var an: Double { Date().timeIntervalSince1970 * 1000 }
    var m: SaatMetin {
        if let d = c.durum.plan?.lang { return SaatMetin(en: d != "tr") }
        return SaatMetin(en: !(Locale.preferredLanguages.first ?? "en").hasPrefix("tr"))
    }
    var yazi: SaatYazi { SaatYazi(en: m.en, lb: c.durum.plan?.lb == true) }

    // MARK: Açılış

    private func diskiOku() {
        guard !hazir, let k = try? depo.oku() else { return }
        // ilk kurulumda ve yedekten dönülünce kimlik yenidir: diske yazılmadan kullanılmaz ve hiçbir şey gönderilmez
        if k.kaynak != .asil {
            do { try depo.yaz(k.durum) } catch { return }
        }
        c = SaatCekirdek(k.durum)
        hazir = true
    }
    func basla() {
        baglanti.planGeldi = { [weak self] p in self?.planGeldi(p) }
        baglanti.durumDegisti = { [weak self] in self?.telefonaGonder(yeniden: true) }
        baglanti.basla()
        saglik.nabizGeldi = { [weak self] v in self?.nabizYaz(v) }
        saglik.kaydedilsin = { [weak self] in (self?.c.sayim().yapilan ?? 0) > 0 }
        saglik.durumDegisti = { [weak self] in self?.habercilerDegisti() }
        bildirim.izinDegisti = { [weak self] in self?.habercilerDegisti() }
        bagli = true
        bildirim.basla()
        saglik.kurtar()
        tazele()
    }
    func saglikKurtar() { saglik.kurtar() }
    /// Uygulama ekrana gelince: süre arada bitmiş olabilir
    func tazele() {
        if !hazir {
            diskiOku()
            if hazir { baglanti.sonPlaniOku() }     // disk okunamazken gelen plan kaybolmasın
        }
        guard hazir else { return }
        dinlenmeKur()
        sayacKur()
        esnemeTazele()
        kadranYaz()
        telefonaGonder(yeniden: true)
        unutulduMu()
        if bagli { bildirim.izneBak(); izniSoyle() }
        saglikEsitle()
    }
    private func telefonaGonder(yeniden: Bool = false) { if hazir { baglanti.gonder(c.durum, yeniden: yeniden) } }

    private func planGeldi(_ p: SaatPlan) {
        diskiOku()
        let once = ozetKaresi(kaydedildi: true)
        yap(canli: Canli.soluk) { $0.planGeldi(p, an: self.an) }
        haberEsitle()       // dinlenme telefonda başlamış veya uzatılmış olabilir
        dinlenmeHaberi()    // sıradaki setin kilosu telefonda değişmiş olabilir
        if telefondaBitti {
            telefondaBitti = false
            ozet = once.map { var o = $0; o.telefonda = true; return o }
            yer = .akis
        }
    }
    private var telefondaBitti = false

    /// Antrenmandaki son hareketlilik; telefonda işaretlenen setler de sayılır
    private var sonIslem: Double {
        guard let o = c.durum.oturum else { return 0 }
        let isaret = c.hareketler().flatMap { $0.sets }.compactMap { $0.d == 1 ? $0.at : nil }.max() ?? 0
        return max(max(o.sonAt, o.st, o.bitis), max(isaret, acilis))
    }
    private static let unutma: Double = 20 * 60_000
    /// 20 dakikadır işlem yoksa bir kez sorulur; süren kardiyo ve süreli set sayılmaz
    private func unutulduMu() {
        guard c.durum.oturum != nil, c.sayac == nil else { return }
        let son = sonIslem
        guard an - son > Self.unutma, sorulan != son else { return }
        sorulan = son
        yer = .bitir
    }
    var unutuldu: Bool { c.durum.oturum != nil && sorulan == sonIslem }

    // MARK: İşlem yapma

    @discardableResult
    private func yap(canli: Animation? = nil, _ islem: (inout SaatCekirdek) -> [SaatYapilacak]) -> Bool {
        guard hazir else { return false }
        var yeni = c
        yeni.titrer = titrer
        let isler = islem(&yeni)
        guard !isler.isEmpty else { return false }
        if isler.contains(.kaydet) {
            do { try depo.yaz(yeni.durum) } catch {
                diskHatasi = true
                WKInterfaceDevice.current().play(.failure)
                return false
            }
            diskHatasi = false
        }
        let eskiSayac = c.sayac, onceki = c
        withAnimation(sakin ? Canli.soluk : canli ?? Canli.gecis) { c = yeni }
        if onceki.durum.oturum != nil, c.durum.oturum == nil {
            saglikSorusu = false
            saglik.bitir(an: onceki.bitisAni(an: an), kaydet: onceki.sayim().yapilan > 0)
        }
        if c.durum.esneme != onceki.durum.esneme { esnemeKur() }
        if c.sayac != eskiSayac { sayacKur() }      // biten, atlanan veya telefonda kapanan sayaç sonradan titremesin
        for i in isler {
            switch i {
            case .kaydet: break
            case .titret(let t): titret(t)
            case .gonder: telefonaGonder()
            case .dinlenme: dinlenmeKur(canli)
            case .telefondaBitti: telefondaBitti = true
            case .esnemeBitti(let o): withAnimation(sakin ? Canli.soluk : Canli.alttan) { esnemeOzeti = o }
            }
        }
        saglikEsitle()
        kadranYaz()
        return true
    }
    /// Kadran kısayolundaki sıradaki gün; yalnız değişince yeniden çizilir
    private func kadranYaz() {
        guard bagli, hazir else { return }
        let b = c.siradakiGun.map { KadranBilgi(ad: $0.dn, hareket: $0.ex.count, dk: SaatYazi.tahmin($0), en: m.en) }
        if KadranBilgi.yaz(b) { WidgetCenter.shared.reloadTimelines(ofKind: KadranBilgi.tur) }
    }
    private func titret(_ t: SaatTitresim) {
        let d = WKInterfaceDevice.current()
        switch t {
        case .tamam: d.play(.success)
        case .dugme: d.play(.click)
        case .siradaki: d.play(.directionUp)
        case .hata: d.play(.failure)
        case .taraf: d.play(.notification)
        case .basla: d.play(.start)
        }
    }
    func diskUyarisiniKapat() { diskHatasi = false }
    func git(_ y: Yer) { koru(); withAnimation(sakin ? Canli.soluk : Canli.gecis) { yer = y } }

    // MARK: Antrenman

    func antrenmanBaslat(_ gun: String) {
        guard !korumada else { return }
        acilis = an
        yap { $0.basla(gun, an: self.an) }
        haberEsitle()       // telefonda süren dinlenmeye katılmış olabilir
        saglikSor()
        koru()
        ozet = nil
        secilenGun = nil
        yer = .akis
    }
    /// Sıradaki seti tamamlar. Kayıt o anda yapılır; ✓ ve dolan çizgi görünsün diye yalnız EKRAN 0,4 sn sonra değişir.
    func tamamla() {
        let kare = setKaresi()
        guard !korumada, yap({ $0.tamamla(an: self.an) }) else { return }
        koru(1000)
        gecisGoster(kare)
    }
    private func gecisGoster(_ kare: SetKare?) {
        gecisIsi?.cancel()
        guard !sakin, var k = kare else { gecis = nil; return }
        k.bitti = true
        k.cizgi = k.cizgi.map { $0 == .simdi ? .yapildi : $0 }
        withAnimation(.easeOut(duration: 0.3)) { gecis = k }
        gecisIsi = Task { [weak self] in
            try? await Task.sleep(for: .milliseconds(420))
            guard !Task.isCancelled else { return }
            withAnimation(Canli.gecis) { self?.gecis = nil }
        }
    }
    func sayacBaslat() { if !korumada, yap({ $0.sayacBaslat(an: self.an) }) { koru(1000) } }
    func sayacBirak() { if !korumada, yap({ $0.sayacBirak() }) { koru(1000) } }
    func sayacBitir() { if !korumada, yap({ $0.sayacBitir(an: self.an) }) { koru(1000) } }
    func oneriyiUygula() {
        guard let o = c.oneri(), let y = c.siradaki() else { return }
        let s = c.hareketler()[y.e].sets[y.s].s
        if yap({ $0.degistir(s, SaatDeger(kg: o.kg, reps: o.reps), an: self.an) }) { titret(.dugme) }
    }
    func degerYaz(_ set: String, _ d: SaatDeger) {
        guard !korumada else { return }
        if yap({ $0.degistir(set, d, an: self.an) }) { titret(.dugme); dinlenmeHaberi() }
        git(.akis)
    }
    func geriAl(_ set: String) {
        guard !korumada else { return }
        yap { $0.geriAl(set, an: self.an) }
        git(.akis)
    }
    func dinlenmeUzat() { if !korumada { yap { $0.dinlenmeUzat(an: self.an) } } }
    func dinlenmeAtla() { if !korumada { yap(canli: Canli.alttan) { $0.dinlenmeAtla(an: self.an) } } }
    func zorluk(_ set: String, _ e: Int) {
        guard !korumada else { return }
        yap { $0.zorluk(set, e, an: self.an) }
        koru()          // seçenekler gidince altından başka düğmeler çıkar
    }
    func hareketeGec(_ x: String, atlananiAc: Bool = true) { yap { $0.gec(x, an: self.an, atlananiAc: atlananiAc) }; dinlenmeHaberi(); git(.akis) }
    func setEkle(_ x: String, isinma: Bool) { yap { $0.setEkle(x, isinma: isinma, an: self.an) }; dinlenmeHaberi() }
    /// "Yaptıkların" ekranından: bir set daha eklenir ve sıra ona geçer
    func setEkleVeGec(_ x: String) {
        guard !korumada, yap({ $0.setEkle(x, isinma: false, an: self.an) }) else { return }
        if let y = c.siradaki(), c.hareketler()[y.e].x == x { dinlenmeHaberi(); git(.akis) } else { hareketeGec(x, atlananiAc: false) }
    }
    func setiAtla() {
        guard let y = c.siradaki() else { return }
        let s = c.hareketler()[y.e].sets[y.s].s
        yap { $0.atla(s, an: self.an) }
        dinlenmeHaberi()
        git(.akis)
    }
    func isinmayiGec() {
        guard let y = c.siradaki() else { return }
        let x = c.hareketler()[y.e].x
        yap { $0.isinmayiGec(x, an: self.an) }
        dinlenmeHaberi()
        git(.akis)
    }
    func bitir() {
        let o = ozetKaresi(kaydedildi: true)
        guard !korumada, yap(canli: Canli.alttan, { $0.bitir(an: self.an) }) else { return }
        koru(1000)
        withAnimation(sakin ? Canli.soluk : Canli.alttan) { ozet = o; yer = .akis }
    }
    /// Set yapılmadan çıkma: yalnız saatin oturumu kapanır, hiçbir şey silinmez
    func birak() {
        guard !korumada else { return }
        yap { $0.birak(an: self.an) }
        git(.akis)
    }
    func ozetiKapat() { if !korumada { koru(); ozetiSil() } }
    private func ozetiSil() { withAnimation(sakin ? Canli.soluk : Canli.gecis) { ozet = nil } }

    // MARK: Esneme

    func esnemeBaslat(_ r: SaatRutin) {
        guard !korumada, yap({ $0.esnemeBaslat(r, an: self.an) }) else { return }
        koru()
        ozet = nil
        esnemeOzeti = nil
        yer = .akis
    }
    /// Kaydedilmiş antrenmanın özetinden: o günün kaslarına göre esneme
    func ozettenEsneme(_ r: SaatRutin) { esnemeBaslat(r) }
    private func esnemeYap(_ islem: @escaping (inout SaatEsneme, Double) -> [SaatEsneme.Olay]) {
        guard !korumada else { return }
        let simdi = an
        if yap(canli: Canli.alttan, { $0.esnemeYap(an: simdi) { islem(&$0, simdi) } }) { koru(500) }      // düğmeler ekran değişince aynı yerde durur
    }
    func esnemeBitti() { esnemeYap { $0.bitti(an: $1) } }
    func esnemeAtla() { esnemeYap { $0.atla(an: $1) } }
    func esnemeHemen() { esnemeYap { $0.hemen(an: $1) } }
    func esnemeUzat() { esnemeYap { $0.uzat(an: $1) } }
    func esnemeDuraklat() { esnemeYap { $0.duraklat(an: $1) } }
    func esnemeSurdur() { esnemeYap { $0.surdur(an: $1) } }
    func esnemeOnceki() { esnemeYap { $0.onceki(an: $1) } }
    func esnemeBitir() { if !korumada, yap({ $0.esnemeBitir(an: self.an) }) { koru() } }
    func esnemeOzetiKapat() { if !korumada { koru(); withAnimation(sakin ? Canli.soluk : Canli.gecis) { esnemeOzeti = nil } } }

    private func esnemeIlerle() {
        let simdi = an
        if yap(canli: Canli.alttan, { $0.esnemeYap(an: simdi) { $0.ilerle(an: simdi) } }) { koru(1000) } else { esnemeKur() }     // kendiliğinden geçişte düğmelerin anlamı değişir
    }
    /// Uygulama ekrana gelince: süre arada dolmuş olabilir
    private func esnemeTazele() {
        guard c.durum.esneme != nil else { return }
        let simdi = an, unutuldu = c.durum.esneme?.unutuldu(an: simdi) == true
        esnemeIlerle()      // önce süresi dolan hareket yazılır, sonra unutulan seans kapanır
        if unutuldu { yap { $0.esnemeKapatSessiz() } }
    }
    /// Süren bölümün sonuna kurulur; bilek aşağıdayken saymayı SaatUzatma ayakta tutar
    private func esnemeKur() {
        esnemeIsi?.cancel()
        let e = c.durum.esneme
        if bagli {      // "Bitti" beklerken ve duraklatılınca gerekmez (dokununca ekran zaten açıktır); son titreşim çalsın diye biraz geç kapanır
            if let e, !e.duruyor, e.bitis > 0 { uzatma.esitle(true) } else {
                Task { [weak self] in
                    try? await Task.sleep(for: .seconds(2))
                    guard let self else { return }
                    let s = self.c.durum.esneme
                    self.uzatma.esitle(s.map { !$0.duruyor && $0.bitis > 0 } ?? false)
                }
            }
        }
        guard let e, !e.duruyor, e.bitis > 0 else { return }
        let bekle = diskHatasi ? 5000 : Int64(max(0, e.bitis - an)) + 5     // disk doluyken aralıksız denenmez
        esnemeIsi = Task { [weak self] in
            try? await Task.sleep(for: .milliseconds(bekle))
            guard !Task.isCancelled else { return }
            self?.esnemeIlerle()
        }
    }

    // MARK: Apple Sağlık ve haber verme

    /// Bilek aşağıdayken de haber verebilecek miyiz? Hayırsa telefon kendi bildirimini kurar
    private var titrer: Bool { saglik.calisiyor || bildirim.izinli }

    /// Antrenman başlayınca: cevap yoksa bir kez sorulur. Antrenman o sırada çoktan başlamıştır, cevap beklemez.
    private func saglikSor() {
        guard bagli, c.durum.oturum != nil else { return }
        if saglik.izin == .yok || c.durum.saglik == false { bildirimIzni(); return }
        if c.durum.saglik == nil { saglikSorusu = true; return }
        izinAl()
    }
    func saglikDevam() {
        guard !korumada else { return }
        koru()
        yap { $0.saglikSec(true, an: self.an) }
        withAnimation(sakin ? Canli.soluk : Canli.gecis) { saglikSorusu = false }
        if bagli { izinAl() }
    }
    private func izinAl() {
        Task { [weak self] in
            guard let self else { return }
            if self.saglik.izin == .sorulmadi { await self.saglik.izinIste() }
            self.izniSoyle()
            if self.saglik.izin != .acik { self.bildirimIzni() }
            self.saglikEsitle()
        }
    }
    private func izniSoyle() {
        let i = saglik.izin
        if i == .acik || i == .kapali { yap { $0.izinBildir(i == .acik, an: self.an) } }
    }
    private var arkada: Bool { WKApplication.shared().applicationState == .background }
    private func bildirimIzni() { if bagli, !arkada { bildirim.izinIste() } }
    /// Dinlenmenin sonunu kim haber verecek: saatin durumu değiştiyse telefona söylenir
    private func haberEsitle() {
        guard bagli, saglik.hazir, bildirim.bilindi else { return }
        yap { $0.haberEsitle(an: self.an) }
    }
    /// Kesilen oturum antrenmanın kaydına yazılır: uygulama kapanıp açılsa da öteki uygulamanın antrenmanı yarıda kesilmez
    private func kesilmeyiYaz() {
        guard saglik.kesildi else { return }
        yap { $0.saglikKesildi() }
        if c.durum.oturum?.kesildi ?? true { saglik.kesildi = false }
    }
    /// Sağlık oturumu antrenmanı izler: 20 dk işlem yoksa son setin saatinde kapanır, sonraki işlemle yenisi açılır
    private func saglikEsitle() {
        bosIsi?.cancel()
        guard bagli, hazir, saglik.hazir else { return }
        guard let o = c.durum.oturum else {     // çökmeden sonra bulunan oturumun antrenmanı bu arada bitmiş
            if saglik.calisiyor { saglik.bitir(an: an, kaydet: saglik.sid.map { c.durum.biten.contains($0) } ?? false) }
            nabiz = nil
            saglik.kesildi = false
            return
        }
        let son = c.sayac.map { $0.bas + 3 * 3_600_000 } ?? sonIslem + Self.unutma      // açık unutulan kardiyo pili bitirmesin
        if saglik.calisiyor {
            if c.durum.saglik == false { saglik.bitir(an: an, kaydet: false) }
            else if an >= son { saglik.bitir(an: c.sonSet ?? an, kaydet: c.sayim().yapilan > 0) }
        } else if an < son, c.durum.saglik == true, !saglik.kesildi, o.kesildi != true, !arkada {      // arka planda oturum açılamaz, ekrana gelince açılır
            saglik.basla(sid: o.sid, tur: c.saglikTuru(), an: an)
            kesilmeyiYaz()
        }
        guard saglik.calisiyor else {
            nabiz = nil
            if c.durum.saglik == false || o.kesildi == true { bildirimIzni() }     // bilek aşağıdayken tek haber yolu artık bildirim
            return
        }
        let bekle = Int64(max(0, son - an)) + 1000
        bosIsi = Task { [weak self] in
            try? await Task.sleep(for: .milliseconds(bekle))
            guard !Task.isCancelled else { return }
            self?.unutulduMu()
            self?.saglikEsitle()
        }
    }
    /// Oturum açıldı / kesildi veya bildirim izni değişti: kurulu haberler yeni duruma göre yeniden kurulur
    private func habercilerDegisti() {
        guard hazir else { return }
        kesilmeyiYaz()
        saglikEsitle()
        haberEsitle()
        dinlenmeKur()
        sayacKur()
    }
    private func nabizYaz(_ v: Int) {
        nabiz = v
        nabizIsi?.cancel()
        nabizIsi = Task { [weak self] in        // ölçüm kesildiyse eski sayı ekranda kalmaz
            try? await Task.sleep(for: .seconds(30))
            guard !Task.isCancelled else { return }
            self?.nabiz = nil
        }
    }

    // MARK: Zamanlayıcılar


    private func dinlenmeKur(_ canli: Animation? = nil) {
        dinlenmeIsi?.cancel()
        let bitis = c.durum.oturum?.bitis ?? 0, bas = c.durum.oturum?.dinBas ?? 0
        let suruyor = bitis > an
        if suruyor { bittiYazisi = false }
        if dinleniyor != suruyor { withAnimation(sakin ? Canli.soluk : canli ?? Canli.gecis) { dinleniyor = suruyor } }
        guard suruyor else { if bagli { bildirim.iptal(.dinlenme) }; return }
        dinlenmeHaberi()
        let uzun = bitis - bas >= 59_000
        dinlenmeIsi = Task { [weak self] in
            guard let simdi = self?.an else { return }
            if uzun, bitis - simdi > 10_500 {       // 60 sn ve üstünde: son 10 saniyede bir hafif dokunuş
                try? await Task.sleep(for: .milliseconds(Int64(bitis - simdi - 10_000)))
                guard !Task.isCancelled else { return }
                self?.titret(.dugme)
            }
            guard let ara = self?.an else { return }
            if bitis > ara { try? await Task.sleep(for: .milliseconds(Int64(bitis - ara))) }
            guard !Task.isCancelled else { return }
            self?.dinlenmeBitti(bitis)
        }
    }
    /// Yedek haber: önce saat kendisi titreşir ve bunu iptal eder. Oturum yokken uygulama durmuş olabilir, beklenmez.
    /// Dinlenirken sıradaki set veya kilosu değişince yazısı da yenilenir.
    private func dinlenmeHaberi() {
        guard bagli, let bitis = c.durum.oturum?.bitis, bitis > an else { return }
        bildirim.kur(.dinlenme, an: bitis + (saglik.calisiyor ? 3000 : 1000), baslik: m("Dinlenme bitti", "Rest over"), govde: siradakiYazi.map { m("Sırada", "Next") + " " + $0 } ?? "")
    }
    private func dinlenmeBitti(_ bitis: Double) {
        if an - bitis < 2500 {      // uygulama durduysa geç titremez, haberi bildirim vermiştir
            WKInterfaceDevice.current().play(.notification)
            if bagli { bildirim.iptal(.dinlenme) }
        }
        bittiYazisi = true
        if yer == .akis { koru() }          // tam o anda "Atla"ya basan, gelen ekranda seti tamamlamasın
        withAnimation(sakin ? Canli.soluk : Canli.alttan) { dinleniyor = false }
        yaziIsi?.cancel()
        yaziIsi = Task { [weak self] in
            try? await Task.sleep(for: .seconds(4))
            guard !Task.isCancelled else { return }
            withAnimation(Canli.soluk) { self?.bittiYazisi = false }
        }
    }
    /// Süreli set: hazırlık bitince ve hedefe varınca birer titreşim. Kardiyoda yalnız hedefte.
    private func sayacKur() {
        sayacIsi?.cancel()
        guard let s = c.sayac, let b = c.bul(s.s) else { if bagli { bildirim.iptal(.sayac) }; return }
        let hedef = b.h.kd == "cardio" ? (b.s.min ?? 0) * 60_000 : (b.s.sec ?? 0) * 1000
        var anlar: [(Double, WKHapticType)] = []
        if b.h.kd == "time" { anlar.append((s.bas, .start)) }
        if hedef > 0 { anlar.append((s.bas + hedef, .notification)) }
        if bagli { bildirim.kur(.sayac, an: hedef > 0 ? s.bas + hedef + (saglik.calisiyor ? 3000 : 1000) : 0, baslik: m("Süre doldu", "Time's up"), govde: b.h.ad) }
        let sirali = anlar
        sayacIsi = Task { [weak self] in
            for (ne, tur) in sirali {
                guard let simdi = self?.an else { return }
                if ne <= simdi { continue }
                try? await Task.sleep(for: .milliseconds(Int64(ne - simdi)))
                guard !Task.isCancelled, let sonra = self?.an else { return }
                if sonra - ne >= 2500 { continue }
                WKInterfaceDevice.current().play(tur)
                if tur == .notification, self?.bagli == true { self?.bildirim.iptal(.sayac) }
            }
        }
    }
}

// MARK: Ekranların göstereceği hazır kareler

struct SetKare: Equatable {
    enum Ust: Equatable { case superset, drop }
    var set: String
    var hareket: String
    var ad: String
    var baslik: String
    var cizgi: [SetCizgisi.Hal]
    var ust: Ust?
    var not: String?
    var kilo: String?                   // yalnız ağırlık setinde
    var birim: String?                  // "Vücut" yazıyorsa yok
    var tekrar: String?
    var sure: String?                   // süreli set ve kardiyo: "45" / "20"
    var sureBirimi: String?
    var hedef: String?
    var gecen: String?
    var dene: String?
    var yaptin: String?                 // süperset ve drop sette: önceki setin kimliği
    var yaptinYazi: String?
    var isinma = false
    var bitti = false
}
struct SiradakiKare: Equatable {
    var set: String
    var yazi: String
    var etiket: String
    var ad: String?                     // yalnız başka harekete geçilirken
}
struct OzetKare: Equatable {
    struct Rekor: Equatable { var ad: String; var deger: String }
    var gun: String
    var set: Int
    var toplam: Int
    var dakika: Int
    var tonaj: Double                   // gösterim biriminde
    var birim: String
    var kardiyo: Double
    var rekor: [Rekor]
    var kaydedildi: Bool
    var telefonda = false
    var esneme: SaatRutin?              // o günün kaslarına göre öneri
}
struct SatirKare: Equatable, Identifiable {
    var id: String
    var ad: String
    var sayi: String
    var bitti: Bool
    var simdi: Bool
}

extension SaatModel {
    func setKaresi() -> SetKare? {
        guard let o = c.durum.oturum, let y = c.siradaki() else { return nil }
        let hs = c.hareketler(), h = hs[y.e], s = h.sets[y.s], yz = yazi
        let isinma = SaatSira.isinma(h, s)
        let grup = isinma ? h.sets.filter { SaatSira.isinma(h, $0) } : SaatSira.calisma(h)
        let sira = (grup.firstIndex { $0.s == s.s } ?? 0) + 1
        let baslik = isinma ? m("Isınma", "Warm-up") : h.kd == "cardio" && grup.count == 1 ? m("Kardiyo", "Cardio") : "Set"
        var k = SetKare(set: s.s, hareket: h.x, ad: h.ad, baslik: h.kd == "cardio" && grup.count == 1 ? baslik : "\(baslik) \(sira)/\(grup.count)",
                        cizgi: grup.map { $0.d == 1 ? .yapildi : $0.s == s.s ? .simdi : .bos })
        k.isinma = isinma
        if !h.sets.contains(where: { $0.d == 1 }) { k.not = h.nt }
        k.hedef = isinma ? nil : h.gl
        k.gecen = s.pv
        switch h.kd {
        case "time": k.sure = yz.sayi(s.sec ?? 0); k.sureBirimi = m("sn", "sec")
        case "cardio": k.sure = yz.sayi(((s.min ?? 0) * 10).rounded() / 10); k.sureBirimi = m("dk", "min")
        default:
            let kg = s.kg ?? 0
            k.kilo = yz.kilo(h, kg)
            k.birim = h.bw == 1 && kg <= 0 ? nil : yz.birim
            k.tekrar = yz.sayi(s.reps ?? 0)
            if let g = c.oneri() { k.dene = yz.sayi(yz.goster(g.kg)) }
        }
        // süperset: önceki set gruptaki başka hareketten; drop: aynı hareketin önceki seti
        if let son = o.son, let b = c.bul(son), b.s.d == 1 {
            let grupta = SaatSira.grup(hs, y.e).map { g in hs[g].contains { $0.x == b.h.x } } ?? false
            if s.tp == "d", b.h.x == h.x { k.ust = .drop } else if grupta, b.h.x != h.x { k.ust = .superset }
            if k.ust != nil { k.yaptin = son; k.yaptinYazi = yz.set(b.h, b.s) }
        }
        return k
    }
    /// Dinlenme ekranı: az önce yapılan ve sıradaki
    var yaptin: (set: String, yazi: String)? {
        guard let son = c.durum.oturum?.son, let b = c.bul(son), b.s.d == 1 else { return nil }
        return (son, yazi.set(b.h, b.s))
    }
    var siradakiKare: SiradakiKare? {
        guard let y = c.siradaki() else { return nil }
        let h = c.hareketler()[y.e], s = h.sets[y.s]
        var k = SiradakiKare(set: s.s, yazi: yazi.set(h, s), etiket: m("Sırada", "Next"))
        let b = c.durum.oturum?.son.flatMap { c.bul($0) }
        if b?.h.x != h.x {      // başka harekete geçiliyor (veya dinlenme telefonda başladı, son set bilinmiyor): adı ayrı satırda, kutuda kaçıncı set olduğu
            k.ad = h.ad
            let n = (SaatSira.calisma(h).firstIndex { $0.s == s.s } ?? 0) + 1
            k.etiket = SaatSira.isinma(h, s) ? m("Isınma", "Warm-up") : "Set \(n)"
        }
        return k
    }
    /// Bildirimde: "Cable Row · 60 × 10"
    private var siradakiYazi: String? { siradakiKare.map { k in k.ad.map { $0 + " · " + k.yazi } ?? k.yazi } }
    func satirlar() -> [SatirKare] {
        let hs = c.hareketler(), y = c.siradaki()
        return hs.indices.map { i in
            let cs = SaatSira.calisma(hs[i]), n = cs.filter { $0.d == 1 }.count
            return SatirKare(id: hs[i].x, ad: hs[i].ad, sayi: "\(n)/\(cs.count)", bitti: !cs.isEmpty && n == cs.count, simdi: y?.e == i)
        }
    }
    /// "Bu harekette" bölümü: sıradaki hareket, hepsi bittiyse son yapılan
    var buHareket: SaatHareket? {
        if let y = c.siradaki() { return c.hareketler()[y.e] }
        if let son = c.durum.oturum?.son, let b = c.bul(son) { return b.h }
        return c.hareketler().last
    }
    func ozetKaresi(kaydedildi: Bool) -> OzetKare? {
        guard let o = c.durum.oturum else { return nil }
        let s = c.sayim(), yz = yazi, t = c.tonaj(), sure = c.dakika(an: an)
        return OzetKare(gun: o.dn, set: s.yapilan, toplam: s.toplam, dakika: Int(sure.rounded()),
                        tonaj: yz.lb ? t / SaatYazi.lbKg : t, birim: yz.birim, kardiyo: c.kardiyoDakikasi().rounded(),
                        rekor: c.rekorlar().map { .init(ad: $0.h.ad, deger: yz.set($0.h, $0.s)) }, kaydedildi: kaydedildi,
                        esneme: c.durum.plan?.gun(o.gun)?.es.flatMap { $0.hr.isEmpty ? nil : $0 })
    }
}

#if targetEnvironment(simulator)
extension SaatModel {
    /// Yalnız benzetici: ekran görüntüsü için çekirdeği hazır bir duruma getirir (SaatOrnek)
    func ornekYukle(_ d: SaatDurum, yer y: Yer = .akis, ozetli: Bool = false) {
        c = SaatCekirdek(d)
        hazir = true
        acilis = an
        if ozetli { bitir() }
        yer = y
        dinlenmeKur()
        sayacKur()
        esnemeKur()
    }
    func ornekEsnemeOzeti(_ o: SaatEsnemeOzeti) { esnemeOzeti = o }
    func ornekBitti() { bittiYazisi = true }
    func ornekSaglik(soru: Bool, nabiz n: Int?) { saglikSorusu = soru; nabiz = n }
}
#endif
