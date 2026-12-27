import XCTest
@testable import AykSaatCekirdek

// Saatte rehberli esneme (v100): süre, taraf, tekrar, geç kalma, telefona giden işlem.
final class EsnemeTests: XCTestCase {
    let t0: Double = 1_773_068_400_000
    func h(_ i: String, sn: Double? = nil, tekrar: Double? = nil, set: Int = 1, taraf: Int = 1) -> SaatEsnemeHareketi { SaatEsnemeHareketi(i: i, ex: "Hareket " + i, l: nil, sec: sn, reps: tekrar, sets: set, sides: taraf) }
    func rutin(_ hr: [SaatEsnemeHareketi]) -> SaatRutin { SaatRutin(id: "mr_a", ad: "Rutinim", dk: 5, og: nil, hr: hr) }
    func cekirdek(_ hr: [SaatEsnemeHareketi], hafta: SaatEsnemeHafta? = nil) -> SaatCekirdek {
        var p = SaatPlan(ep: "ep1", at: t0 - 1000)
        p.days = [SaatGun(id: "d1", dn: "Gün", ex: [SaatHareket(x: "a", ex: "Squat", kd: "weight", sets: [SaatSet(s: "a1")])])]
        p.mob = [rutin(hr)]
        p.mh = hafta
        var c = SaatCekirdek(SaatDurum(w: "saat1"))
        _ = c.planGeldi(p, an: t0 - 500)
        _ = c.esnemeBaslat(p.mob![0], an: t0)
        return c
    }
    func ilerle(_ c: inout SaatCekirdek, _ sn: Double) -> [SaatYapilacak] { let an = t0 + sn * 1000; return c.esnemeYap(an: an) { $0.ilerle(an: an) } }

    func testSureliIkiTaraf() {
        var c = cekirdek([h("i1", sn: 30, set: 2, taraf: 2), h("i2", tekrar: 10)])
        XCTAssertEqual(c.durum.esneme?.evre, .hazirlik)
        XCTAssertEqual(ilerle(&c, 4.9), [], "zamanı gelmeden hiçbir şey değişmez")
        XCTAssertEqual(ilerle(&c, 5), [.kaydet, .titret(.basla)])
        XCTAssertEqual(c.durum.esneme?.taraf, .sag)
        XCTAssertEqual(ilerle(&c, 35), [.kaydet, .titret(.taraf)])
        XCTAssertEqual(c.durum.esneme?.evre, .gecis)
        XCTAssertEqual(c.durum.esneme?.gecilecekTaraf, .sol)
        XCTAssertEqual(ilerle(&c, 40), [.kaydet, .titret(.basla)])
        XCTAssertEqual(c.durum.esneme?.taraf, .sol)
        XCTAssertEqual(c.durum.esneme?.setNo, 1)
        for sn in [70.0, 75, 105, 110] { _ = ilerle(&c, sn) }
        XCTAssertEqual(c.durum.esneme?.setNo, 2)
        XCTAssertEqual(c.durum.kuyruk.count, 0, "bitmeyen hareket yazılmaz")
        XCTAssertEqual(ilerle(&c, 140), [.kaydet, .titret(.tamam), .gonder])
        XCTAssertEqual(c.durum.kuyruk.map { [$0.k, $0.s ?? "", $0.x ?? "", $0.ex ?? ""] }, [["mob", "i1", "mr_a", "Hareket i1"]])
        XCTAssertEqual(c.durum.kuyruk[0].at, t0 + 140_000)
        XCTAssertEqual(c.durum.esneme?.evre, .tekrar)
    }
    func testTekrarliVeBitis() {
        var c = cekirdek([h("i1", tekrar: 10, set: 2)], hafta: SaatEsnemeHafta(n: 2, sr: 3, bu: 0, son: t0 + 3_600_000))
        XCTAssertEqual(c.esnemeYap(an: t0 + 500) { $0.bitti(an: self.t0 + 500) }, [], "başlatma dokunuşu Bitti sayılmaz")
        XCTAssertEqual(ilerle(&c, 600), [], "tekrarlı hareket kendiliğinden bitmez")
        XCTAssertEqual(c.esnemeYap(an: t0 + 60_000) { $0.bitti(an: self.t0 + 60_000) }, [.kaydet, .titret(.dugme)])
        XCTAssertEqual(c.esnemeYap(an: t0 + 60_300) { $0.bitti(an: self.t0 + 60_300) }, [], "çift basış")
        let son = c.esnemeYap(an: t0 + 120_000) { $0.bitti(an: self.t0 + 120_000) }
        XCTAssertEqual(son, [.kaydet, .titret(.tamam), .gonder, .esnemeBitti(SaatEsnemeOzeti(ad: "Rutinim", hareket: 1, dakika: 2, hepsi: true, hafta: 3, seri: 4))])
        XCTAssertNil(c.durum.esneme)
    }
    func testAtlaVeOnceki() {
        var c = cekirdek([h("i1", sn: 30), h("i2", sn: 30), h("i3", tekrar: 5)])
        _ = c.esnemeYap(an: t0 + 8000) { $0.atla(an: self.t0 + 8000) }
        XCTAssertEqual(c.durum.esneme?.sira, 1)
        XCTAssertEqual(c.durum.kuyruk.count, 0, "atlanan hareket yapılmış sayılmaz")
        _ = c.esnemeYap(an: t0 + 9000) { $0.onceki(an: self.t0 + 9000) }
        XCTAssertEqual(c.durum.esneme?.sira, 0)
        for i in 1...3 { let an = t0 + 9000 + Double(i) * 1000; _ = c.esnemeYap(an: an) { $0.atla(an: an) } }
        XCTAssertNil(c.durum.esneme)
        XCTAssertEqual(c.durum.kuyruk.count, 0)
    }
    func testHemenUzatDuraklat() {
        var c = cekirdek([h("i1", sn: 30)])
        XCTAssertEqual(c.esnemeYap(an: t0 + 2000) { $0.hemen(an: self.t0 + 2000) }, [.kaydet, .titret(.basla)])
        XCTAssertEqual(c.durum.esneme?.bitis, t0 + 32_000)
        _ = c.esnemeYap(an: t0 + 12_000) { $0.uzat(an: self.t0 + 12_000) }
        XCTAssertEqual(c.durum.esneme?.bitis, t0 + 47_000)
        _ = c.esnemeYap(an: t0 + 17_000) { $0.duraklat(an: self.t0 + 17_000) }
        XCTAssertEqual(ilerle(&c, 300), [], "duraklatılınca süre akmaz")
        _ = c.esnemeYap(an: t0 + 400_000) { $0.surdur(an: self.t0 + 400_000) }
        XCTAssertEqual(c.durum.esneme?.bitis, t0 + 430_000)
        XCTAssertEqual(c.durum.esneme?.evre, .calis)
    }
    /// Uygulama 20 dakika durduysa yalnız süren bölüm biter; kalan hareketler "yapıldı" olmaz
    func testGecKalma() {
        var c = cekirdek([h("i1", sn: 30), h("i2", sn: 30), h("i3", sn: 30)])
        _ = ilerle(&c, 5)
        XCTAssertEqual(ilerle(&c, 1200), [.kaydet, .gonder], "geç kalan titreşim verilmez")
        XCTAssertEqual(c.durum.kuyruk.map { $0.at }, [t0 + 35_000], "hareket gerçekten bittiği anda yazılır")
        XCTAssertEqual(c.durum.esneme?.sira, 1)
        XCTAssertEqual(c.durum.esneme?.evre, .hazirlik)
        XCTAssertEqual(c.durum.esneme?.bitis, t0 + 1_205_000)
    }
    func testUnutulan() {
        var c = cekirdek([h("i1", tekrar: 10)])
        XCTAssertEqual(c.durum.esneme?.unutuldu(an: t0 + 20 * 60_000), false)
        XCTAssertEqual(c.durum.esneme?.unutuldu(an: t0 + 31 * 60_000), true)
        XCTAssertEqual(c.esnemeKapatSessiz(), [.kaydet])
        XCTAssertNil(c.durum.esneme)
        // son turdayken unutulan süreli hareket yine yazılır
        var d = cekirdek([h("i1", sn: 30)])
        _ = ilerle(&d, 5)
        XCTAssertEqual(d.durum.esneme?.unutuldu(an: t0 + 40 * 60_000), true)
        _ = ilerle(&d, 40 * 60)
        XCTAssertEqual(d.durum.kuyruk.map { $0.at }, [t0 + 35_000])
    }
    func testTelefonSifirlandi() {
        var c = cekirdek([h("i1", tekrar: 10)])
        _ = c.planGeldi(SaatPlan(ep: "ep2", at: t0 + 5000), an: t0 + 5000)
        XCTAssertNil(c.durum.esneme)
    }
    func testAntrenmanlaBirlikteOlmaz() {
        var c = cekirdek([h("i1", tekrar: 10)])
        XCTAssertEqual(c.basla("d1", an: t0 + 1000), [])
        _ = c.esnemeBitir(an: t0 + 2000)
        XCTAssertNotEqual(c.basla("d1", an: t0 + 3000), [])
        XCTAssertEqual(c.esnemeBaslat(c.rutinler[0], an: t0 + 4000), [])
    }
    func testKayitVeEskiBicim() throws {
        var c = cekirdek([h("i1", sn: 30, taraf: 2)])
        _ = ilerle(&c, 5)
        let geri = try JSONDecoder().decode(SaatDurum.self, from: JSONEncoder().encode(c.durum))
        XCTAssertEqual(geri, c.durum, "uygulama kapanıp açılınca esneme kaldığı yerden sürer")
        // 1.2'nin kaydı ve planı: esneme alanı yok, okunur
        let eski = try JSONDecoder().decode(SaatDurum.self, from: Data(#"{"w":"saat1","n":7,"kuyruk":[],"biten":["a"],"plan":{"v":1,"ep":"e","at":1,"ack":[],"done":[],"days":[{"id":"d","dn":"G","ex":[]}]}}"#.utf8))
        XCTAssertNil(eski.esneme)
        XCTAssertEqual(SaatCekirdek(eski).rutinler, [])
        XCTAssertEqual(eski.n, 7)
        let yeni = SaatPlan.oku(Data(#"{"v":1,"ep":"e","at":1,"ack":[],"done":[],"days":[],"mob":[{"id":"","ad":"Esneme önerisi","dk":8,"og":1,"hr":[{"i":"","ex":"Couch Stretch","sec":30,"sets":2,"sides":2},{"i":"","ex":"90/90 Hip Switch","reps":10,"sets":2,"sides":1}]}],"mh":{"n":1,"sr":1,"bu":1,"son":5}}"#.utf8))
        XCTAssertEqual(yeni?.mob?.first?.hr.map { $0.turSayisi }, [4, 2])
        XCTAssertEqual(yeni?.mh?.bu, 1)
    }
}
