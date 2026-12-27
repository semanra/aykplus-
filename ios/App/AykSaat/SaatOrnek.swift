#if targetEnvironment(simulator)
import SwiftUI
import WidgetKit

// Yalnız benzeticide derlenir: her ekranı ekran görüntüsü için hazır bir duruma getirir (scripts/ios/saat_goruntu.sh).
//   simctl launch … com.aykplus.app.watchkitapp -ekran dinlenme -dil tr
// Durumlar elle uydurulmaz; gerçek çekirdekle set yapılarak oluşturulur, yani görüntü aynı zamanda kuralların denemesidir.
@MainActor
enum SaatOrnek {
    nonisolated static var istenen: String? { deger("-ekran") }
    nonisolated private static func deger(_ ad: String) -> String? {
        let a = ProcessInfo.processInfo.arguments
        guard let i = a.firstIndex(of: ad), i + 1 < a.count else { return nil }
        return a[i + 1]
    }

    private static func set(_ id: String, _ kg: Double, _ tekrar: Double, tp: String? = nil, pv: String? = nil) -> SaatSet {
        var s = SaatSet(s: id)
        s.kg = kg; s.reps = tekrar; s.tp = tp; s.pv = pv
        return s
    }
    private static func agirlik(_ x: String, _ ad: String, _ kg: Double, _ tekrar: Double, n: Int, gl: String = "8–12", pv: String? = nil, rest: Double = 90) -> SaatHareket {
        var h = SaatHareket(x: x, ex: ad, kd: "weight", rest: rest, sets: (1...n).map { set("\(x)\($0)", kg, tekrar, pv: pv) })
        h.gl = gl
        return h
    }

    static func yukle(_ e: String, _ model: SaatModel) {
        let en = deger("-dil") == "en", an = model.an, v = en ? "." : ","
        var p = SaatPlan(ep: "ornek", at: an - 2_400_000)
        p.lang = en ? "en" : "tr"
        p.next = "ust"
        var bench = agirlik("bench", "Bench Press", 80, 8, n: 4, pv: "77\(v)5 × 9")
        var ohp = agirlik("ohp", "Shoulder Press", 40, 10, n: 3, pv: "40 × 9")
        ohp.rest = 75
        var plank = SaatHareket(x: "plank", ex: "Plank", kd: "time", rest: 60, sets: (1...3).map { var s = SaatSet(s: "plank\($0)"); s.sec = 45; s.pv = en ? "40 sec" : "40 sn"; return s })
        plank.l = "Plank"
        p.days = [
            SaatGun(id: "ust", dn: en ? "Upper Body A" : "Üst Vücut A", ex: [bench, agirlik("row", "Cable Row", 60, 10, n: 3), ohp, agirlik("lat", "Lat Pulldown", 55, 10, n: 3), agirlik("tri", "Triceps Pushdown", 30, 10, n: 3), plank]),
            SaatGun(id: "alt", dn: en ? "Lower Body" : "Alt Vücut", ex: [agirlik("sq", "Squat", 100, 5, n: 5, rest: 150)]),
            SaatGun(id: "kol", dn: en ? "Arms and Shoulders" : "Kol ve Omuz", ex: [agirlik("curl", "Biceps Curl", 14, 12, n: 4)])
        ]
        func esn(_ ex: String, sn: Double? = nil, tekrar: Double? = nil, set: Int = 2, taraf: Int = 2) -> SaatEsnemeHareketi { SaatEsnemeHareketi(i: ex, ex: ex, l: nil, sec: sn, reps: tekrar, sets: set, sides: taraf) }
        let uzunAd = e.hasSuffix("uzun")
        let hareketler = [esn("Pigeon Pose", sn: 30), esn(uzunAd ? "Upper Trap & Levator Scapulae Neck Stretch" : "Couch Stretch", sn: 45), esn(uzunAd ? "Towel/Band Shoulder Dislocates" : "90/90 Hip Switch", tekrar: 10, taraf: 1), esn("Cat Cow", tekrar: 12, set: 1, taraf: 1)]
        let oneri = SaatRutin(id: "", ad: en ? "Stretch suggestion" : "Esneme önerisi", dk: 8, og: 1, hr: hareketler)
        p.mob = [oneri, SaatRutin(id: "a", ad: en ? "My routine" : "Rutinim", dk: 12, og: nil, hr: hareketler + hareketler), SaatRutin(id: "b", ad: en ? "Morning" : "Sabah", dk: 6, og: nil, hr: hareketler), SaatRutin(id: "c", ad: en ? "Hips and lower back" : "Kalça ve bel", dk: 9, og: nil, hr: hareketler)]
        p.mh = SaatEsnemeHafta(n: 2, sr: 3, bu: 0, son: an + 3_600_000)
        for i in p.days.indices { p.days[i].es = oneri }
        var c = SaatCekirdek(SaatDurum(w: "ornek")), yer: SaatModel.Yer = .akis, ozetli = false
        func basla(_ once: Double = 1_450_000) { _ = c.planGeldi(p, an: an - once - 1000); _ = c.basla("ust", an: an - once) }
        /// n set yap; sonuncusu "son" ms önce
        func yap(_ n: Int, son: Double) { for i in 0..<n { _ = c.tamamla(an: an - son - Double(n - 1 - i) * 100_000) } }

        /// Rutinin n. hareketinde, bölümün başından "gecen" ms sonra
        func esneme(_ n: Int, bolum: Int, gecen: Double) {
            _ = c.planGeldi(p, an: an - 1_000_000)
            _ = c.esnemeBaslat(p.mob?[1] ?? oneri, an: an - 900_000)
            for _ in 0..<n { _ = c.esnemeYap(an: an - 800_000) { $0.atla(an: an - 800_000) } }
            guard let ilk = c.durum.esneme, ilk.bitis > 0 else { return }
            _ = c.esnemeYap(an: an) { s in s.bitis = an + 5000 - gecen; return [] }
            for _ in 0..<bolum { _ = c.esnemeYap(an: an) { s in s.bitis = an; return s.ilerle(an: an) } }
            if bolum > 0 { _ = c.esnemeYap(an: an) { s in s.bitis -= gecen; return [] } }
        }

        switch e {
        case "plansiz": break
        case "rutinler": _ = c.planGeldi(p, an: an); yer = .rutinler
        case "esneme", "esneme-uzun", "kisik-esneme": esneme(1, bolum: 1, gecen: 20_000)
        case "esneme-gecis", "esneme-gecis-uzun": esneme(1, bolum: 2, gecen: 0)
        case "esneme-hazirlik", "esneme-hazirlik-uzun": esneme(1, bolum: 0, gecen: 0)
        case "esneme-tekrar", "esneme-tekrar-uzun": esneme(2, bolum: 0, gecen: 0)
        case "esneme-dur": esneme(1, bolum: 1, gecen: 20_000); _ = c.esnemeYap(an: an) { $0.duraklat(an: an) }
        case "esneme-ozet": _ = c.planGeldi(p, an: an)
        case "ana": _ = c.planGeldi(p, an: an)
        case "ana-bekliyor":
            basla(); yap(4, son: 200_000); _ = c.bitir(an: an - 100_000)
        case "ana-telefonda":
            for i in 0..<4 { p.days[0].ex[0].sets[i].d = 1 }
            p.open = .init(sid: "telefon", day: "ust", st: an - 2_900_000)
            _ = c.planGeldi(p, an: an)
        case "gunler": _ = c.planGeldi(p, an: an); yer = .gunler
        case "ilk", "uzun-ilk":
            if e == "uzun-ilk" { bench = agirlik("bench", "Incline Dumbbell Bench Press", 102.5, 12, n: 4, pv: "102\(v)5 × 12") }
            bench.nt = en ? "seat 4" : "koltuk 4"
            bench.sg = .init(kg: e == "ilk" ? 82.5 : 105, reps: 8)
            p.days[0].ex[0] = bench
            basla(20_000)
        case "set", "kisik-set": basla(); yap(1, son: 400_000); _ = c.dinlenmeAtla(an: an - 300_000)
        case "asim", "uzun":
            if e == "uzun" { p.days[0].ex[0] = agirlik("bench", "Incline Dumbbell Bench Press", 102.5, 12, n: 4, pv: "102\(v)5 × 12") }
            basla(); yap(2, son: 125_000)
        case "vucut":
            p.days[0].ex[0] = agirlik("bench", "Pull Up", 0, 12, n: 3, pv: en ? "BW × 11" : "Vücut × 11"); p.days[0].ex[0].bw = 1
            basla(); yap(1, son: 400_000)
        case "isinma":
            p.days[0].ex[0].sets.insert(contentsOf: [set("w1", 40, 10, tp: "w"), set("w2", 60, 5, tp: "w")], at: 0)
            basla(100_000); yap(1, son: 80_000)
        case "superset":
            p.days[0].ex[0].ss = "a"; p.days[0].ex[1].ss = "a"
            basla(); yap(1, son: 5000)
        case "drop":
            p.days[0].ex[0] = agirlik("bench", "Triceps Pushdown", 30, 10, n: 3)
            p.days[0].ex[0].sets.append(set("dr", 22.5, 10, tp: "d"))
            basla(); yap(3, son: 5000)
        case "sureli", "hazirlik", "sayac":
            let sonuncu = p.days[0].ex.removeLast()
            p.days[0].ex.insert(sonuncu, at: 0)
            basla(2_300_000)
            if e == "hazirlik" { _ = c.sayacBaslat(an: an + 500) }
            if e == "sayac" { _ = c.sayacBaslat(an: an - 35_000) }
        case "kardiyo":
            var s = SaatSet(s: "kosu1"); s.min = 20
            p.days[0].ex.insert(SaatHareket(x: "kosu", ex: en ? "Treadmill" : "Koşu Bandı", kd: "cardio", sets: [s]), at: 0)
            basla(800_000); _ = c.sayacBaslat(an: an - 760_000)
        case "dinlenme", "kisik-dinlenme": basla(); yap(2, son: 5000)
        case "zorluk": basla(); yap(4, son: 5000)
        case "dinlenme-uzun":
            p.days[0].ex[0] = agirlik("bench", "Incline Dumbbell Bench Press", 102.5, 12, n: 4)
            p.days[0].ex[1] = agirlik("row", "Bulgarian Split Squat", 101.25, 12, n: 3)     // en uzun değer: iki ondalık
            basla(); yap(4, son: 5000); _ = c.zorluk("bench4", 2, an: an - 1000)
        case "kilo": basla(); yap(1, son: 400_000); yer = .deger("bench2", .kilo)
        case "duzelt":
            p.days[0].ex[0] = agirlik("bench", "Bench Press", 102.5, 12, n: 4)
            basla(); yap(2, son: 5000); yer = .deger("bench2", .tekrar)
        case "liste": basla(); yap(5, son: 400_000); yer = .liste
        case "liste-alt": p.days[0].ex = [bench]; basla(); yap(2, son: 400_000); yer = .liste        // "Bu harekette" bölümü kaydırmadan görünsün
        case "saglik": basla(2000)
        case "setler": p.days[0].ex[0] = agirlik("bench", "Bench Press", 80, 8, n: 2); basla(); yap(3, son: 400_000); yer = .setler("bench")
        case "bitir": basla(); yap(9, son: 200_000); yer = .bitir
        case "ozet", "ozet-bitti", "ozet-uzun":
            if e == "ozet-uzun" { p.days[0].ex[0] = agirlik("bench", "Incline Dumbbell Bench Press", 102.5, 12, n: 4) }
            p.days[0].ex[0].e1 = 90
            basla(3_120_000)
            if e == "ozet-uzun" { yap(12, son: 200_000); ozetli = true } else {
                p.days[0].ex.removeLast()
                _ = c.planGeldi({ var y = p; y.at = an - 2_300_000; return y }(), an: an - 2_300_000)
                yap(16, son: 60_000); ozetli = e == "ozet-bitti"
            }
        default: _ = c.planGeldi(p, an: an)
        }
        model.ornekYukle(c.durum, yer: yer, ozetli: ozetli)
        if e == "asim" { model.ornekBitti() }
        if e == "esneme-ozet" { model.ornekEsnemeOzeti(SaatEsnemeOzeti(ad: en ? "My routine" : "Rutinim", hareket: 8, dakika: 12, hepsi: true, hafta: 3, seri: 4)) }
        model.ornekSaglik(soru: e == "saglik", nabiz: ["dinlenme", "dinlenme-uzun", "zorluk", "kisik-dinlenme"].contains(e) ? 128 : e == "kardiyo" ? 142 : nil)
        // çekim betiği bu dosyayı bekler: açılış ekranı fotoğraflanmasın
        try? Data(e.utf8).write(to: FileManager.default.temporaryDirectory.appendingPathComponent("ornek-hazir"))
    }
}

/// Kadran kısayolunun biçimleri, kadrandaki yaklaşık ölçülerde: dikdörtgen (geniş ve alçak kadran), yuvarlak, köşe
struct KadranOrnegi: View {
    @ObservedObject var model: SaatModel
    @Environment(\.olcu) private var o
    var body: some View {
        let g = model.c.siradakiGun, uzun = SaatOrnek.istenen == "kadran-uzun"
        let b = SaatOrnek.istenen == "kadran-bos" ? nil : g.map { KadranBilgi(ad: uzun ? (model.m.en ? "Chest, Shoulders and Triceps" : "Göğüs, Omuz ve Arka Kol") : $0.dn, hareket: $0.ex.count, dk: SaatYazi.tahmin($0), en: model.m.en) }
        VStack(spacing: 6) {
            KadranGorunum(bilgi: b, aile: .accessoryRectangular).frame(width: o.en * 0.92, height: o.en * 0.42).border(Color.gray.opacity(0.4))
            KadranGorunum(bilgi: b, aile: .accessoryRectangular).frame(width: o.en * 0.92, height: o.en * 0.29).border(Color.gray.opacity(0.4))
            HStack(spacing: 20) {
                KadranGorunum(bilgi: b, aile: .accessoryCircular).frame(width: o.en * 0.26, height: o.en * 0.26).background(Renk.kart).clipShape(Circle())
                KadranGorunum(bilgi: b, aile: .accessoryCorner)
            }
        }
        .padding(.top, 16)
    }
}
#endif
