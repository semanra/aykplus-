import XCTest
@testable import AykSaatCekirdek

// Saatin kuralları (docs/PLAN-watch.md §3–4). Codemagic'te `swift test` ile çalışır.
final class CekirdekTests: XCTestCase {
    let t0: Double = 1_773_068_400_000      // 9 Mart 2026 18.00

    func set(_ id: String, _ kg: Double = 80, _ reps: Double = 8, tp: String? = nil) -> SaatSet { var s = SaatSet(s: id); s.kg = kg; s.reps = reps; s.tp = tp; return s }
    func plan(at: Double? = nil, _ degistir: (inout SaatPlan) -> Void = { _ in }) -> SaatPlan {
        var p = SaatPlan(ep: "ep1", at: at ?? t0 - 60_000)
        p.days = [
            SaatGun(id: "d1", dn: "Üst Vücut A", ex: [
                SaatHareket(x: "bench", ex: "Bench Press", kd: "weight", rest: 90, sets: [set("b0", 40, 10, tp: "w"), set("b1"), set("b2"), set("b3")]),
                SaatHareket(x: "row", ex: "Cable Row", kd: "weight", rest: 75, sets: [set("r1", 55, 10), set("r2", 55, 10)])]),
            SaatGun(id: "d2", dn: "Alt Vücut", ex: [SaatHareket(x: "squat", ex: "Squat", kd: "weight", rest: 120, sets: [set("s1", 100, 5)])])]
        degistir(&p)
        return p
    }
    func yeni() -> SaatCekirdek {
        var c = SaatCekirdek(SaatDurum(w: "saat1"))
        _ = c.planGeldi(plan(), an: t0 - 1000)
        _ = c.basla("d1", an: t0)
        return c
    }
    func yapilan(_ c: SaatCekirdek) -> [String] { c.hareketler().flatMap { $0.sets }.filter { $0.d == 1 }.map { $0.s } }

    func testOrneklerJSIleAyni() throws {
        struct Ornek: Decodable { var ex: [SaatHareket]; var next: SaatSira.Yer?; var rest: Double; var set: SaatSira.Yer }
        let url = try XCTUnwrap(Bundle.module.url(forResource: "ornekler", withExtension: "json"))
        let hepsi = try JSONDecoder().decode([Ornek].self, from: Data(contentsOf: url))
        XCTAssertGreaterThan(hepsi.count, 200)
        for (i, o) in hepsi.enumerated() {
            XCTAssertEqual(SaatSira.siradaki(o.ex), o.next, "örnek \(i): sıradaki set")
            XCTAssertEqual(SaatSira.dinlenme(o.ex, o.set), o.rest, "örnek \(i): dinlenme")
        }
    }
    func testTamamla() {
        var c = yeni()
        let y = c.tamamla(an: t0 + 10_000)
        XCTAssertEqual(y, [.kaydet, .titret(.tamam), .gonder, .dinlenme(bitis: t0 + 70_000)])   // ısınmada en çok 60 sn
        XCTAssertEqual(c.tamamla(an: t0 + 12_000), [], "ilk 3 saniyede ikinci basış sayılmaz")
        _ = c.tamamla(an: t0 + 80_000)
        XCTAssertEqual(yapilan(c), ["b0", "b1"])
        XCTAssertEqual(c.durum.kuyruk.map { $0.k }, ["start", "set", "set"])
        XCTAssertEqual(c.durum.kuyruk.map { $0.n }, [1, 2, 3])
        XCTAssertEqual(c.durum.kuyruk[2].vt, t0 - 60_000, "dokunulmayan değerin anı, görülen planın anıdır")
        XCTAssertEqual(c.sayim().yapilan, 1)
        XCTAssertEqual(c.sayim().toplam, 5)
    }
    func testGecGelenPlanSetiGeriAlmaz() {
        var c = yeni()
        _ = c.tamamla(an: t0 + 10_000)
        _ = c.planGeldi(plan(at: t0 + 11_000), an: t0 + 12_000)       // telefon henüz işlememiş
        XCTAssertEqual(yapilan(c), ["b0"])
        XCTAssertEqual(c.durum.kuyruk.count, 2)
        _ = c.planGeldi(plan(at: t0 + 13_000) { $0.ack = [.init(w: "saat1", n: 2)] }, an: t0 + 14_000)
        XCTAssertEqual(c.durum.kuyruk.count, 0, "yalnız telefon kayda geçirince silinir")
        XCTAssertEqual(yapilan(c), ["b0"], "telefonda başka gün sürüyorsa plan ✓ taşımaz; saat kendi yaptığını bilir")
    }
    func testBaskaSaatinOnayiSilmez() {
        var c = yeni()
        _ = c.planGeldi(plan(at: t0 + 1) { $0.ack = [.init(w: "saat2", n: 99)] }, an: t0 + 2)
        XCTAssertEqual(c.durum.kuyruk.count, 1)
    }
    func testTelefondaGeriAlinanSet() {
        var c = yeni()
        _ = c.tamamla(an: t0 + 10_000)
        let sid = c.durum.oturum?.sid ?? ""
        _ = c.planGeldi(plan(at: t0 + 40_000) { p in
            p.ack = [.init(w: "saat1", n: 2)]; p.open = .init(sid: sid, day: "d1", st: self.t0)
            p.days[0].ex[0].sets[0].at = self.t0 + 30_000                 // telefonda ✓ kaldırıldı
            p.days[0].ex[1].sets[0].d = 1; p.days[0].ex[1].sets[0].at = self.t0 + 35_000
        }, an: t0 + 41_000)
        XCTAssertEqual(yapilan(c), ["r1"], "yeni olan işaret geçerlidir, telefonda yapılan set saatte görünür")
    }
    func testBaskaAntrenmaninIsaretiSayilmaz() {
        var c = SaatCekirdek(SaatDurum(w: "saat1"))
        _ = c.planGeldi(plan { p in p.open = .init(sid: "eski", day: "d1", st: self.t0 - 86_400_000); p.days[0].ex[0].sets[1].d = 1 }, an: t0)
        _ = c.basla("d1", an: t0)
        XCTAssertNotEqual(c.durum.oturum?.sid, "eski")
        XCTAssertEqual(yapilan(c), [])
    }
    func testTelefondaBaslayaniSurdur() {
        var c = SaatCekirdek(SaatDurum(w: "saat1"))
        _ = c.planGeldi(plan { p in p.open = .init(sid: "tel", day: "d1", st: self.t0 - 600_000, ends: self.t0 + 30_000); p.days[0].ex[0].sets[0].d = 1; p.days[0].ex[0].sets[0].at = self.t0 - 60_000 }, an: t0)
        XCTAssertEqual(c.basla("d1", an: t0), [.kaydet, .dinlenme(bitis: t0 + 30_000)])
        XCTAssertEqual(c.durum.oturum?.sid, "tel")
        XCTAssertEqual(c.siradaki(), .init(e: 0, s: 1))
        XCTAssertTrue(c.durum.kuyruk.isEmpty)
    }
    func testKiloTasinirVeEskiKiloGider() {
        var c = yeni()
        _ = c.degistir("b1", SaatDeger(kg: 82.5), an: t0 + 5000)
        XCTAssertEqual(c.hareketler()[0].sets.map { $0.kg ?? 0 }, [40, 82.5, 82.5, 82.5])
        XCTAssertEqual(c.durum.kuyruk.last?.ok, 80)
        XCTAssertNil(c.durum.kuyruk.last?.d, "değer değiştirmek ✓ koymaz")
        XCTAssertEqual(c.degistir("b1", SaatDeger(kg: 82.5), an: t0 + 6000), [], "aynı değer işlem üretmez")
        _ = c.degistir("b2", SaatDeger(kg: 0), an: t0 + 7000)
        XCTAssertEqual(c.durum.kuyruk.last?.z, 1, "bilerek 0")
    }
    func testDuzeltmeSayaciBozmaz() {
        var c = yeni()
        _ = c.tamamla(an: t0 + 10_000)
        let bitis = c.durum.oturum?.bitis
        _ = c.degistir("b0", SaatDeger(reps: 9), an: t0 + 20_000)
        XCTAssertEqual(c.durum.oturum?.bitis, bitis)
        XCTAssertNil(c.durum.kuyruk.last?.ends)
        XCTAssertEqual(c.geriAl("b0", an: t0 + 21_000), [.kaydet, .titret(.dugme), .gonder, .dinlenme(bitis: 0)])
        XCTAssertEqual(yapilan(c), [])
        XCTAssertEqual(c.hareketler()[0].sets[0].reps, 9)
    }
    func testAletDoluVeAtla() {
        var c = yeni()
        _ = c.gec("row")
        _ = c.tamamla(an: t0 + 10_000); _ = c.tamamla(an: t0 + 100_000)
        XCTAssertEqual(yapilan(c), ["r1", "r2"])
        XCTAssertEqual(c.siradaki(), .init(e: 0, s: 0), "seçilen hareket bitince programa dönülür")
        _ = c.atla("b0", an: t0 + 101_000)
        XCTAssertEqual(c.siradaki(), .init(e: 0, s: 1))
        XCTAssertEqual(yapilan(c), ["r1", "r2"], "atlanan set yapılmış sayılmaz")
        _ = c.gec("bench")
        XCTAssertEqual(c.siradaki(), .init(e: 0, s: 0), "listeden dönülünce atlanan set yeniden açılır")
    }
    func testSetEkle() {
        var c = yeni()
        _ = c.setEkle("bench", isinma: true, an: t0 + 1000); _ = c.setEkle("bench", isinma: false, an: t0 + 2000)
        XCTAssertEqual(c.hareketler()[0].sets.map { $0.tp ?? "" }, ["w", "w", "", "", "", ""])
        let yeniSet = c.hareketler()[0].sets[5]
        XCTAssertEqual(yeniSet.kg, 80)
        _ = c.planGeldi(plan(at: t0 + 3000) { $0.days[0].ex[0].sets.append(yeniSet) }, an: t0 + 4000)
        XCTAssertEqual(c.hareketler()[0].sets.filter { $0.s == yeniSet.s }.count, 1, "telefon ekleyince çift görünmez")
    }
    func testBitir() {
        var c = yeni()
        _ = c.tamamla(an: t0 + 10_000)
        XCTAssertEqual(c.bitir(an: t0 + 11_000), [], "yalnız ısınma kaydedilmez")
        _ = c.tamamla(an: t0 + 80_000)
        _ = c.zorluk("b1", 3, an: t0 + 81_000)
        _ = c.bitir(an: t0 + 90_000)
        let f = c.durum.kuyruk.last
        XCTAssertEqual(f?.k, "finish")
        XCTAssertEqual(f?.list?.map { $0.s }, ["b0", "b1"])
        XCTAssertEqual(f?.list?.last?.e, 3)
        XCTAssertNil(c.durum.oturum)
        XCTAssertEqual(c.bekleyenSet, 2)
        let once = c.durum.n
        _ = c.basla("d2", an: t0 + 200_000)                              // telefonsuz ikinci antrenman
        XCTAssertEqual(c.durum.kuyruk.last?.n, once + 1)
        XCTAssertNotEqual(c.durum.kuyruk.last?.sid, f?.sid)
    }
    func testTelefondaKaydedildi() {
        var c = yeni()
        _ = c.tamamla(an: t0 + 10_000)
        let sid = c.durum.oturum?.sid ?? ""
        XCTAssertEqual(c.planGeldi(plan(at: t0 + 20_000) { $0.done = [["x"], ["tel", sid]] }, an: t0 + 21_000), [.kaydet, .dinlenme(bitis: 0), .telefondaBitti])
        XCTAssertNil(c.durum.oturum)
    }
    func testBirlesme() {
        var c = yeni()
        let sid = c.durum.oturum?.sid ?? ""
        _ = c.planGeldi(plan(at: t0 + 20_000) { $0.ack = [.init(w: "saat1", n: 1)]; $0.open = .init(sid: "tel", al: [sid], day: "d1", st: self.t0 - 30_000) }, an: t0 + 21_000)
        XCTAssertEqual(c.durum.oturum?.sid, "tel")
        XCTAssertEqual(c.durum.oturum?.st, t0 - 30_000)
    }
    func testDinlenme() {
        var c = yeni()
        _ = c.tamamla(an: t0 + 10_000)
        XCTAssertEqual(c.dinlenmeUzat(an: t0 + 20_000).last, .dinlenme(bitis: t0 + 85_000))
        _ = c.dinlenmeAtla(an: t0 + 21_000)
        XCTAssertEqual(c.tamamla(an: t0 + 21_500), [], "Atla'dan sonra 1 sn")
        XCTAssertFalse(c.tamamla(an: t0 + 22_100).isEmpty)
    }
    func testBirakipDonunceGeriAlinanSetUnutulmaz() {
        var c = yeni()
        _ = c.tamamla(an: t0 + 10_000)
        _ = c.geriAl("b0", an: t0 + 20_000)
        _ = c.tamamla(an: t0 + 30_000)
        let sid = c.durum.oturum?.sid ?? ""
        _ = c.geriAl("b0", an: t0 + 40_000)
        _ = c.birak(an: t0 + 50_000)
        // telefon yalnız ilk iki işlemi görmüş: planda set hâlâ yapılmış duruyor
        _ = c.planGeldi(plan(at: t0 + 60_000) { p in
            p.open = .init(sid: "tel1", al: [sid], day: "d1", st: self.t0 - 5000)
            p.days[0].ex[0].sets[0].d = 1; p.days[0].ex[0].sets[0].at = self.t0 + 10_000
        }, an: t0 + 61_000)
        _ = c.basla("d1", an: t0 + 70_000)
        XCTAssertEqual(c.durum.oturum?.sid, "tel1")
        XCTAssertEqual(yapilan(c), [], "saatte geri alınan set yeniden yapılmış görünmez")
        XCTAssertNil(c.durum.birakilan)
        // telefonda kaydedildiyse aynı güne dönmek yeni antrenmandır
        _ = c.birak(an: t0 + 80_000)
        _ = c.planGeldi(plan(at: t0 + 90_000) { $0.done = [["tel1", sid]] }, an: t0 + 91_000)
        _ = c.basla("d1", an: t0 + 100_000)
        XCTAssertFalse(["tel1", sid].contains(c.durum.oturum?.sid ?? ""))
    }
    func testTelefondakiBaskaAntrenmaninDegeriKarismaz() {
        var c = yeni()
        _ = c.tamamla(an: t0 + 10_000)
        _ = c.tamamla(an: t0 + 80_000)                                   // b1, 80 kg
        _ = c.planGeldi(plan(at: t0 + 90_000) { p in                     // telefonda aynı gün başka antrenman sürüyor, orada 95 kg yazılmış
            p.open = .init(sid: "baska", day: "d1", st: self.t0 - 9 * 3_600_000)
            p.days[0].ex[0].sets[1].kg = 95; p.days[0].ex[0].sets[1].vt = self.t0 + 85_000; p.days[0].ex[0].sets[1].d = 1; p.days[0].ex[0].sets[1].at = self.t0 + 85_000
        }, an: t0 + 91_000)
        _ = c.bitir(an: t0 + 100_000)
        let b1 = c.durum.kuyruk.last?.list?.first { $0.s == "b1" }
        XCTAssertEqual(b1?.kg, 80, "saatte yapılan kilo değişmez")
        XCTAssertEqual(b1?.at, t0 + 80_000)
        XCTAssertEqual(b1?.vt, t0 - 60_000, "değerin anı, görülen planın anıdır")
    }
    func testDepo() throws {
        let k = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        defer { try? FileManager.default.removeItem(at: k) }
        let depo = SaatDepo(klasor: k)
        XCTAssertEqual(try depo.oku().kaynak, .yeni)
        var c = yeni()
        try depo.yaz(c.durum)
        _ = c.tamamla(an: t0 + 10_000)
        try depo.yaz(c.durum)
        XCTAssertEqual(try depo.oku().durum, c.durum)
        try Data("bozuk".utf8).write(to: k.appendingPathComponent("saat.json"))
        let r = try depo.oku()
        XCTAssertEqual(r.kaynak, .yedek)
        XCTAssertNotEqual(r.durum.w, "saat1", "yedeğe dönen saat yeni kimlik alır")
        XCTAssertTrue(FileManager.default.fileExists(atPath: k.appendingPathComponent("saat-bozuk.json").path), "bozuk dosya silinmez")
    }
    func testOkunamayanDosyayaDokunulmaz() throws {
        let k = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        defer { try? FileManager.default.removeItem(at: k) }
        let asil = k.appendingPathComponent("saat.json")
        try FileManager.default.createDirectory(at: asil, withIntermediateDirectories: true)   // klasör dosya gibi okunamaz
        XCTAssertThrowsError(try SaatDepo(klasor: k).oku())
        XCTAssertTrue(FileManager.default.fileExists(atPath: asil.path))
        XCTAssertFalse(FileManager.default.fileExists(atPath: k.appendingPathComponent("saat-bozuk.json").path))
    }
    func testTasinanKiloTelefondakiniEzmez() {
        var c = yeni()
        let sid = c.durum.oturum?.sid ?? ""
        _ = c.degistir("b1", SaatDeger(kg: 82.5), an: t0 + 60_000)
        _ = c.planGeldi(plan(at: t0 + 70_000) { p in
            p.open = .init(sid: sid, day: "d1", st: self.t0)
            p.days[0].ex[0].sets[2].kg = 90; p.days[0].ex[0].sets[2].vt = self.t0 + 30_000
        }, an: t0 + 70_000)
        XCTAssertEqual(c.hareketler()[0].sets.first { $0.s == "b2" }?.kg, 90)
        XCTAssertEqual(c.hareketler()[0].sets.first { $0.s == "b3" }?.kg, 82.5, "telefonda dokunulmayan sete taşınır")
    }
    func testGeriAlmaYalnizGorduguIsaretiKaldirir() {
        var c = yeni()
        let sid = c.durum.oturum?.sid ?? ""
        _ = c.tamamla(an: t0 + 10_000)
        XCTAssertEqual(c.geriAl("b0", an: t0 + 90_000).last, .dinlenme(bitis: 0))
        XCTAssertEqual(c.durum.kuyruk.last?.ma, t0 + 10_000)
        XCTAssertEqual(c.hareketler()[0].sets[0].d, 0)
        // telefonda, saatin görmediği anda (geri almadan önce) yeniden işaretlenmiş
        _ = c.planGeldi(plan(at: t0 + 100_000) { p in
            p.open = .init(sid: sid, day: "d1", st: self.t0)
            p.days[0].ex[0].sets[0].d = 1; p.days[0].ex[0].sets[0].at = self.t0 + 50_000
        }, an: t0 + 100_000)
        XCTAssertEqual(c.hareketler()[0].sets[0].d, 1)
    }
    func testGecikenEskiPlanYeniyiEzmez() {
        var c = yeni()
        var a = plan(), b = plan()
        a.at = t0 + 5000; a.lang = "en"
        b.at = t0 + 4000
        _ = c.planGeldi(a, an: t0 + 6000)
        _ = c.planGeldi(b, an: t0 + 7000)
        XCTAssertEqual(c.durum.plan?.lang, "en")
        b.at = t0 - 86_400_000
        _ = c.planGeldi(b, an: t0 + 8000)
        XCTAssertEqual(c.durum.plan?.at, t0 - 86_400_000, "telefonun saati geri alındıysa plan kabul edilir")
    }
    func testZarfVePlanOkuma() throws {
        var c = yeni()
        _ = c.tamamla(an: t0 + 10_000)
        let z = try XCTUnwrap(SaatZarf(c.durum))
        XCTAssertEqual(z.first, 1)
        let j = try XCTUnwrap(JSONSerialization.jsonObject(with: JSONEncoder().encode(z)) as? [String: Any])
        let op = try XCTUnwrap((j["ops"] as? [[String: Any]])?.last)
        XCTAssertEqual(op["s"] as? String, "b0")
        XCTAssertNil(op["ok"], "boş alan gönderilmez")
        XCTAssertNil(SaatPlan.oku(Data("{\"v\":1}".utf8)))
        XCTAssertNil(SaatPlan.oku(Data("{\"v\":9,\"ep\":\"a\",\"at\":1,\"ack\":[],\"done\":[],\"days\":[]}".utf8)), "daha yeni biçim okunmaz")
    }
}
