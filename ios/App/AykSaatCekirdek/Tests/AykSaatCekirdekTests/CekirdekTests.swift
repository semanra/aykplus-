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
        _ = c.gec("row", an: t0 + 1000)
        _ = c.tamamla(an: t0 + 10_000); _ = c.tamamla(an: t0 + 100_000)
        XCTAssertEqual(yapilan(c), ["r1", "r2"])
        XCTAssertEqual(c.siradaki(), .init(e: 0, s: 0), "seçilen hareket bitince programa dönülür")
        _ = c.atla("b0", an: t0 + 101_000)
        XCTAssertEqual(c.siradaki(), .init(e: 0, s: 1))
        XCTAssertEqual(yapilan(c), ["r1", "r2"], "atlanan set yapılmış sayılmaz")
        _ = c.gec("bench", an: t0 + 102_000)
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
    func testIsinmaYariKilo() {
        var c = yeni()
        _ = c.setEkle("row", isinma: true, an: t0 + 1000)
        XCTAssertEqual(c.hareketler()[1].sets.map { $0.kg ?? -1 }, [27.5, 55, 55], "ilk ısınma çalışma kilosunun yarısı")
        XCTAssertEqual(c.durum.kuyruk.last?.kg, 27.5, "telefona da aynı kilo gider")
        let kg = SaatYazi(), lb = SaatYazi(en: true, lb: true)
        func h(_ k: Double, st: Double? = nil, lv: [Double]? = nil) -> SaatHareket { var x = SaatHareket(x: "h", ex: "H", kd: "weight", sets: [set("a", k)]); x.st = st; x.lv = lv; return x }
        XCTAssertEqual(kg.isinmaKilosu(h(82.5)), 40)
        XCTAssertEqual(kg.isinmaKilosu(h(14, st: 2)), 6)
        XCTAssertEqual(kg.isinmaKilosu(h(3)), 1.5, "adımdan küçükse tam yarısı")
        XCTAssertEqual(kg.isinmaKilosu(h(0)), 0, "vücut ağırlığı")
        XCTAssertEqual(kg.isinmaKilosu(h(55, lv: [20, 25, 30, 55])), 25)
        XCTAssertEqual(lb.goster(lb.isinmaKilosu(h(lb.kayit(225)))), 110)
    }
    func testBitmisHareketeSet() {
        var c = yeni(), an = t0
        _ = c.isinmayiGec("bench", an: an + 1000)
        for _ in 0..<3 { an += 100_000; _ = c.tamamla(an: an) }
        XCTAssertEqual(c.siradaki(), .init(e: 1, s: 0))
        _ = c.setEkle("bench", isinma: false, an: an + 5000); _ = c.gec("bench", an: an + 5000, atlananiAc: false)
        XCTAssertEqual(c.siradaki(), .init(e: 0, s: 4), "eklenen set hemen sıradadır, atlanan ısınma geri gelmez")
        XCTAssertGreaterThan(c.durum.oturum?.bitis ?? 0, an + 5000, "dinlenme sürer")
        an += 100_000; _ = c.tamamla(an: an)
        XCTAssertEqual(c.siradaki(), .init(e: 1, s: 0), "bitince programa dönülür")
    }
    func testDinlenirkenSonrakiKilo() {
        var c = yeni()
        _ = c.tamamla(an: t0 + 10_000); _ = c.tamamla(an: t0 + 80_000)
        let bitis = c.durum.oturum?.bitis
        XCTAssertEqual(c.degistir("b2", SaatDeger(kg: 85), an: t0 + 90_000), [.kaydet, .gonder])
        XCTAssertEqual(c.durum.oturum?.bitis, bitis, "sayaç sürer")
        XCTAssertEqual(c.hareketler()[0].sets.map { $0.kg ?? 0 }, [40, 80, 85, 85], "yapılan set değişmez")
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

    // MARK: Ekranların kullandıkları (6. adım)

    func testSureliSet() {
        var c = SaatCekirdek(SaatDurum(w: "saat1"))
        _ = c.planGeldi(plan { $0.days[0].ex = [SaatHareket(x: "plank", ex: "Plank", kd: "time", rest: 60, sets: [{ var s = SaatSet(s: "p1"); s.sec = 45; return s }(), { var s = SaatSet(s: "p2"); s.sec = 45; return s }()])] }, an: t0 - 1000)
        _ = c.basla("d1", an: t0)
        XCTAssertEqual(c.sayacBitir(an: t0 + 1000), [], "başlamadan bitmez")
        XCTAssertEqual(c.sayacBaslat(an: t0 + 1000), [.kaydet, .titret(.dugme), .dinlenme(bitis: 0)])
        XCTAssertEqual(c.sayac?.bas, t0 + 6000, "5 sn hazırlık")
        XCTAssertEqual(c.sayacBitir(an: t0 + 4000), [], "hazırlıkta bitmez")
        XCTAssertEqual(c.sayacBitir(an: t0 + 6500), [], "üst üste basma sayılmaz")
        _ = c.sayacBitir(an: t0 + 6000 + 47_400)
        XCTAssertEqual(c.hareketler()[0].sets[0].sec, 47)
        XCTAssertEqual(yapilan(c), ["p1"])
        XCTAssertNil(c.sayac)
        _ = c.sayacBaslat(an: t0 + 200_000)
        XCTAssertEqual(c.sayacBirak(), [.kaydet, .titret(.dugme)])
        XCTAssertEqual(yapilan(c), ["p1"], "vazgeçilen set yapılmış sayılmaz")
        _ = c.sayacBaslat(an: t0 + 300_000)
        let geri = try? JSONDecoder().decode(SaatDurum.self, from: JSONEncoder().encode(c.durum))
        XCTAssertEqual(geri?.oturum?.sayac?.bas, t0 + 305_000, "uygulama kapansa da sürer")
    }
    func testKardiyo() {
        var c = SaatCekirdek(SaatDurum(w: "saat1"))
        _ = c.planGeldi(plan { $0.days[0].ex = [SaatHareket(x: "kosu", ex: "Koşu Bandı", kd: "cardio", rest: 90, sets: [{ var s = SaatSet(s: "k1"); s.min = 20; return s }()])] }, an: t0 - 1000)
        _ = c.basla("d1", an: t0)
        _ = c.sayacBaslat(an: t0)
        XCTAssertEqual(c.sayacBitir(an: t0 + 2000), [])
        XCTAssertEqual(c.sayacBitir(an: t0 + 760_000).last, .dinlenme(bitis: 0))
        XCTAssertEqual(c.hareketler()[0].sets[0].min, 12.7)
        XCTAssertEqual(c.kardiyoDakikasi(), 12.7)
        XCTAssertEqual(c.dakika(an: t0 + 760_000), 760.0 / 60, accuracy: 0.001)
        XCTAssertEqual(c.dakika(an: t0 + 4 * 3_600_000), 760.0 / 60, accuracy: 0.001, "geç kaydedilen antrenmanın süresi şişmez")
    }
    func testSayacBaskaSeteGecmez() {
        var c = SaatCekirdek(SaatDurum(w: "saat1"))
        _ = c.planGeldi(plan { p in
            var a = SaatSet(s: "p1"); a.sec = 45
            p.days[0].ex.insert(SaatHareket(x: "plank", ex: "Plank", kd: "time", rest: 60, sets: [a]), at: 0)
        }, an: t0 - 1000)
        _ = c.basla("d1", an: t0)
        _ = c.sayacBaslat(an: t0)
        _ = c.gec("row", an: t0 + 25 * 60_000)
        XCTAssertEqual(c.durum.oturum?.sonAt, t0 + 25 * 60_000, "uzun süren sayaçtan geçmek de işlemdir")
        XCTAssertNil(c.sayac)
        XCTAssertEqual(c.sayacBitir(an: t0 + 60_000), [])
        XCTAssertEqual(yapilan(c), [])
    }
    func testOneri() {
        var c = SaatCekirdek(SaatDurum(w: "saat1"))
        _ = c.planGeldi(plan { $0.days[0].ex[0].sg = .init(kg: 82.5, reps: 8) }, an: t0 - 1000)
        _ = c.basla("d1", an: t0)
        XCTAssertNil(c.oneri(), "ısınmada sorulmaz")
        _ = c.tamamla(an: t0 + 10_000)
        XCTAssertEqual(c.oneri(), .init(kg: 82.5, reps: 8))
        _ = c.degistir("b1", SaatDeger(kg: 82.5, reps: 8), an: t0 + 20_000)
        XCTAssertNil(c.oneri(), "uygulanınca kalkar")
        XCTAssertEqual(c.hareketler()[0].sets.map { $0.kg }, [40, 82.5, 82.5, 82.5])
    }
    func testZorlukSorusu() {
        var c = yeni(), an = t0
        for i in 0..<4 {
            an += 100_000
            XCTAssertNil(c.zorlukSorusu(), "set \(i)")
            _ = c.tamamla(an: an)
        }
        XCTAssertEqual(c.zorlukSorusu(), "b3")
        _ = c.zorluk("b3", 3, an: an + 1000)
        XCTAssertNil(c.zorlukSorusu(), "cevaplanınca kalkar")
    }
    func testRekor() {
        var c = SaatCekirdek(SaatDurum(w: "saat1"))
        _ = c.planGeldi(plan { $0.days[0].ex[0].e1 = 80 * (1 + 8.0 / 30) }, an: t0 - 1000)
        _ = c.basla("d1", an: t0)
        _ = c.tamamla(an: t0 + 10_000)
        _ = c.tamamla(an: t0 + 100_000)
        XCTAssertEqual(c.rekorlar().count, 0, "eşit olan rekor değildir")
        _ = c.degistir("b2", SaatDeger(kg: 82.5), an: t0 + 110_000)
        _ = c.tamamla(an: t0 + 200_000)
        XCTAssertEqual(c.rekorlar().map { $0.s.s }, ["b2"])
        _ = c.degistir("b2", SaatDeger(kg: 70), an: t0 + 210_000)
        XCTAssertEqual(c.rekorlar().count, 0, "düzeltilince kalkar")
        XCTAssertEqual(SaatCekirdek.tekTekrar(100, 1), 100)
        XCTAssertEqual(SaatCekirdek.tekTekrar(0, 12), 0)
    }
    func testBitenDinlenmeTelefonunPlaniylaSilinmez() {
        var c = yeni()
        let sid = c.durum.oturum?.sid ?? ""
        _ = c.tamamla(an: t0 + 10_000)                                  // ısınma: 60 sn dinlenme, t0 + 70 sn'de biter
        func gelen(_ at: Double) -> SaatPlan {
            plan(at: at) { p in p.ack = [.init(w: "saat1", n: 9)]; p.open = .init(sid: sid, day: "d1", st: self.t0, ends: 0) }
        }
        _ = c.planGeldi(gelen(t0 + 100_000), an: t0 + 105_000)
        XCTAssertEqual(c.durum.oturum?.bitis, t0 + 70_000, "aşım sayacı buradan sayar")
        _ = c.tamamla(an: t0 + 110_000)
        XCTAssertGreaterThan(c.durum.oturum?.bitis ?? 0, t0 + 115_000)
        _ = c.planGeldi(gelen(t0 + 114_000), an: t0 + 115_000)
        XCTAssertGreaterThan(c.durum.oturum?.bitis ?? 0, t0 + 115_000, "gönderilmemiş set varken telefonun sözü geçmez")
        _ = c.planGeldi({ var p = gelen(t0 + 116_000); p.ack = [.init(w: "saat1", n: 99)]; return p }(), an: t0 + 117_000)
        XCTAssertEqual(c.durum.oturum?.bitis, 0, "süren dinlenme telefonda atlandıysa saatte de biter")
    }
    func testTitremeKimde() {
        var c = yeni()
        _ = c.tamamla(an: t0 + 60_000)
        XCTAssertNil(c.durum.kuyruk.last?.vb, "saat titreyemeyecekse telefon susmaz")
        XCTAssertEqual(c.haberEsitle(an: t0 + 61_000), [], "söz verilmediyse geri alınacak bir şey yok")
        c.titrer = true
        _ = c.dinlenmeUzat(an: t0 + 62_000)
        XCTAssertEqual(c.durum.kuyruk.last?.vb, 1)
        _ = c.dinlenmeAtla(an: t0 + 63_000)
        XCTAssertNil(c.durum.kuyruk.last?.vb, "biten dinlenmede söylenecek bir şey yok")
        XCTAssertEqual(c.haberEsitle(an: t0 + 64_000), [])
        _ = c.tamamla(an: t0 + 70_000)
        XCTAssertEqual(c.haberEsitle(an: t0 + 71_000), [], "set zaten söyledi")
        let son = c.durum.oturum?.sonAt
        c.titrer = false
        XCTAssertEqual(c.haberEsitle(an: t0 + 72_000), [.kaydet, .gonder], "titreyemeyecekse telefon devralır")
        XCTAssertEqual(c.durum.kuyruk.last?.d, 0)
        XCTAssertNil(c.durum.kuyruk.last?.vb)
        XCTAssertEqual(c.haberEsitle(an: t0 + 73_000), [], "bir kez söylenir")
        c.titrer = true
        XCTAssertEqual(c.haberEsitle(an: t0 + 75_000), [.kaydet, .gonder])
        XCTAssertEqual(c.durum.kuyruk.last?.k, "buzz")
        XCTAssertEqual(c.durum.kuyruk.last?.ends, c.durum.oturum?.bitis)
        XCTAssertEqual(c.durum.oturum?.sonAt, son, "kullanıcının işlemi sayılmaz")
    }
    func testKesilenOturumUnutulmaz() throws {
        var c = yeni()
        XCTAssertEqual(c.saglikKesildi(), [.kaydet])
        XCTAssertEqual(c.saglikKesildi(), [])
        let d = try JSONDecoder().decode(SaatDurum.self, from: JSONEncoder().encode(c.durum))
        XCTAssertEqual(d.oturum?.kesildi, true, "uygulama yeniden açılınca da başka uygulamanın antrenmanı kesilmez")
    }
    func testSiradakiGun() {
        var c = yeni()
        let gunler = c.durum.plan?.days.map { $0.id } ?? []
        XCTAssertGreaterThan(gunler.count, 1)
        XCTAssertEqual(c.siradakiGun?.id, c.durum.plan?.next ?? gunler.first)
        _ = c.tamamla(an: t0 + 10_000); _ = c.tamamla(an: t0 + 100_000)
        _ = c.bitir(an: t0 + 110_000)
        XCTAssertEqual(c.siradakiGun?.id, gunler[1], "biten gün telefon uzaktayken yeniden önerilmez")
        let n = c.durum.n
        _ = c.planGeldi(plan(at: t0 + 200_000) { p in p.ack = [.init(w: "saat1", n: n)]; p.next = gunler[0] }, an: t0 + 200_000)
        XCTAssertEqual(c.siradakiGun?.id, gunler[0], "kayıt ulaşınca telefonun sözü geçer")
    }
    func testSaglikAyari() {
        var c = yeni()
        XCTAssertNil(c.durum.saglik)
        XCTAssertEqual(c.izinBildir(false, an: t0 + 500), [], "sorulmadan izin bildirilmez")
        XCTAssertEqual(c.saglikSec(true, an: t0 + 1000), [.kaydet, .titret(.dugme), .gonder])
        let n = c.durum.n
        _ = c.planGeldi({ var p = plan(); p.at = t0 + 2000; p.hw = false; return p }(), an: t0 + 2000)
        XCTAssertEqual(c.durum.saglik, true, "cevap telefona ulaşmadan eski ayar geçmez")
        XCTAssertEqual(c.izinBildir(true, an: t0 + 2500), [], "izin açıksa söylenecek bir şey yok")
        XCTAssertEqual(c.izinBildir(false, an: t0 + 3000), [.kaydet, .gonder])
        XCTAssertEqual(c.izinBildir(false, an: t0 + 3500), [], "bir kez söylenir")
        XCTAssertEqual(c.durum.kuyruk.suffix(2).map { $0.iz }, [nil, 0])
        var b = c
        _ = b.planGeldi({ var p = plan(); p.at = t0 + 3600; p.hw = true; p.hp = 0; p.ack = [.init(w: "saat1", n: b.durum.n)]; return p }(), an: t0 + 3600)
        XCTAssertEqual(b.izinBildir(false, an: t0 + 3700), [], "telefon biliyor")
        XCTAssertEqual(b.izinBildir(true, an: t0 + 3800), [.kaydet, .gonder], "izin açılınca uyarı kalkar")
        _ = c.planGeldi({ var p = plan(); p.at = t0 + 4000; p.hw = false; p.ack = [.init(w: "saat1", n: n + 1)]; return p }(), an: t0 + 4000)
        XCTAssertEqual(c.durum.saglik, false, "sonra asıl ayar telefondakidir")
        _ = c.planGeldi({ var p = plan(); p.at = t0 + 5000; return p }(), an: t0 + 5000)
        XCTAssertNil(c.durum.saglik, "telefon hatırlamıyorsa (eski yedek) yeniden sorulur")
    }
    func testSaglikTuru() {
        func tur(_ hs: [(String, String?)]) -> String {
            var c = SaatCekirdek(SaatDurum(w: "saat1"))
            _ = c.planGeldi(plan { p in p.days[0].ex = hs.enumerated().map { i, h in var x = SaatHareket(x: "h\(i)", ex: "H\(i)", kd: h.0, sets: [self.set("k\(i)", 0, 10)]); x.tu = h.1; return x } }, an: t0 - 1000)
            _ = c.basla("d1", an: t0)
            return c.saglikTuru()
        }
        XCTAssertEqual(tur([("weight", nil), ("weight", "core")]), "strength")
        XCTAssertEqual(tur([("weight", "core"), ("time", "core")]), "core")
        XCTAssertEqual(tur([("weight", "core"), ("cardio", "run")]), "strength", "karışık gün kuvvettir")
        XCTAssertEqual(tur([("cardio", "run"), ("cardio", "run")]), "run")
        XCTAssertEqual(tur([("cardio", "run"), ("cardio", "row")]), "mixed")
        XCTAssertEqual(tur([("cardio", nil)]), "mixed")
    }
    func testBitisAni() {
        var c = yeni()
        XCTAssertNil(c.sonSet)
        _ = c.tamamla(an: t0 + 60_000)
        XCTAssertEqual(c.sonSet, t0 + 60_000)
        XCTAssertEqual(c.bitisAni(an: t0 + 120_000), t0 + 120_000)
        XCTAssertEqual(c.bitisAni(an: t0 + 60_000 + 21 * 60_000), t0 + 60_000, "çok geç bitirilen antrenman son sette biter")
    }
    func testIsinmayiGec() {
        var c = SaatCekirdek(SaatDurum(w: "saat1"))
        _ = c.planGeldi(plan { p in p.days[0].ex[0].sets.insert(self.set("b00", 20, 10, tp: "w"), at: 0) }, an: t0 - 1000)
        _ = c.basla("d1", an: t0)
        XCTAssertEqual(c.isinmayiGec("bench", an: t0 + 1000), [.kaydet, .titret(.dugme), .gonder])
        XCTAssertEqual(c.siradaki(), .init(e: 0, s: 2))
        XCTAssertEqual(c.durum.kuyruk.map { $0.k }, ["start", "skip", "skip"])
        XCTAssertEqual(c.isinmayiGec("bench", an: t0 + 2000), [])
    }
    func testPaketBolme() throws {
        var c = yeni(), an = t0
        for _ in 0..<30 { an += 1000; _ = c.setEkle("row", isinma: false, an: an) }
        let z = SaatZarf.parcalar(c.durum, boy: 2000)
        XCTAssertGreaterThan(z.count, 2)
        XCTAssertEqual(z.flatMap { $0.ops.map { $0.n } }, c.durum.kuyruk.map { $0.n }, "sıra bozulmaz, eksik kalmaz")
        XCTAssertTrue(z.allSatisfy { $0.first == 1 && $0.w == "saat1" }, "her parça kuyruğun başını söyler")
        XCTAssertEqual(SaatZarf.parcalar(c.durum).count, 1)
        XCTAssertEqual(SaatZarf.parcalar(SaatDurum(w: "x")).count, 0)
    }
    func testYazi() {
        let tr = SaatYazi(), en = SaatYazi(en: true, lb: true)
        XCTAssertEqual([82.5, 80, 1.25, 0.05, 102.5].map(tr.sayi), ["82,5", "80", "1,25", "0,05", "102,5"])
        XCTAssertEqual(SaatYazi(en: true).sayi(82.5), "82.5")
        XCTAssertEqual([0, 999, 6240, 12_480, 1_000_000].map(tr.binlik), ["0", "999", "6.240", "12.480", "1.000.000"])
        XCTAssertEqual(SaatYazi(en: true).binlik(6240), "6,240")
        XCTAssertEqual([0, 84, 760, 3725].map(SaatYazi.sure), ["0:00", "1:24", "12:40", "1:02:05"])
        for v in [45.0, 95, 135, 225, 2.5] { XCTAssertEqual(en.goster(en.kayit(v)), v, "lb gidiş dönüş") }
        var h = SaatHareket(x: "a", ex: "Pull Up", kd: "weight"); h.bw = 1
        XCTAssertEqual(tr.set(h, set("s", 0, 12)), "Vücut × 12")
        XCTAssertEqual(en.set(h, set("s", 0, 12)), "BW × 12")
        h.bw = nil
        XCTAssertEqual(tr.set(h, set("s", 0, 12)), "0 × 12")
    }
    func testAdim() {
        let tr = SaatYazi(), en = SaatYazi(en: true, lb: true)
        var h = SaatHareket(x: "a", ex: "Lat Pulldown", kd: "weight")
        XCTAssertEqual(tr.adim(h, kg: 80, yon: 1, ince: false), 82.5)
        XCTAssertEqual(tr.adim(h, kg: 81, yon: -1, ince: false), 78.5, "eklenir, yuvarlanmaz")
        XCTAssertEqual(tr.adim(h, kg: 80, yon: 1, ince: true), 80.5)
        XCTAssertEqual(tr.adim(h, kg: 1, yon: -1, ince: false), 0)
        XCTAssertEqual(en.goster(en.adim(h, kg: en.kayit(135), yon: 1, ince: false)), 140)
        h.lv = [40, 47, 54]
        XCTAssertEqual(tr.adim(h, kg: 47, yon: 1, ince: true), 54)
        XCTAssertEqual(tr.adim(h, kg: 45, yon: -1, ince: false), 40)
        XCTAssertEqual(tr.adim(h, kg: 54, yon: 1, ince: false), 56.5, "listenin dışında − / + adımı")
    }
    func testTahmin() {
        XCTAssertEqual(SaatYazi.tahmin(plan().days[0]), 10)       // 90 + 3×130 + 2×115 sn = 11,8 dk
        XCTAssertEqual(SaatYazi.tahmin(plan().days[1]), 5)
    }
}
