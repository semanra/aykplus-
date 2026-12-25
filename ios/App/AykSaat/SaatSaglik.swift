import Foundation
import HealthKit
import os

// Apple Sağlık antrenman oturumu (docs/PLAN-watch.md §5). İki işi var: bilek aşağıdayken uygulamayı ayakta tutmak (titreşim zamanında gelsin)
// ve bitince Sağlık'a TEK antrenman yazmak. Setler buna bağlı değildir: oturum açılmasa, kesilse de antrenman sürer.
//  • Sağlık'a giden: tür, başlangıç, bitiş, saatin ölçtüğü nabız ve enerji, antrenmanın kimliği. Hareket adı, kilo, tekrar gitmez.
//  • Sağlık'tan gelen nabız yalnız ekranda görünür: AYK+ kaydına, telefona, günlüğe yazılmaz.
@MainActor
final class SaatSaglik: NSObject {
    enum Izin { case yok, sorulmadi, acik, kapali }

    var nabizGeldi: ((Int) -> Void)?
    /// Oturum açıldı, kesildi veya çökmeden sonra bulundu
    var durumDegisti: (() -> Void)?
    /// Oturum bizden habersiz kapanırsa (başka uygulama antrenman başlattı) sorulur: kaydedilecek çalışma seti var mı
    var kaydedilsin: () -> Bool = { false }

    private(set) var hazir = false          // çökmüş oturum arandı mı; aranmadan yenisi açılmaz
    private(set) var sid: String?           // süren oturumun antrenmanı
    var kesildi = false                     // oturum kesildi veya açılamadı; SaatModel antrenmanın kaydına yazınca sıfırlar

    private let depo: HKHealthStore? = HKHealthStore.isHealthDataAvailable() ? HKHealthStore() : nil
    private var oturum: HKWorkoutSession?
    private var kurucu: HKLiveWorkoutBuilder?
    private var sira: Task<Void, Never>?
    private var araniyor = false
    private let gunluk = Logger(subsystem: "com.aykplus.app.watchkitapp", category: "saglik")

    var calisiyor: Bool { oturum != nil }
    var izin: Izin {
        guard let depo else { return .yok }
        switch depo.authorizationStatus(for: HKObjectType.workoutType()) {
        case .sharingAuthorized: return .acik
        case .sharingDenied: return .kapali
        default: return .sorulmadi
        }
    }
    func izinIste() async {
        guard let depo else { return }
        do {
            try await depo.requestAuthorization(toShare: [HKObjectType.workoutType()], read: [HKQuantityType(.heartRate), HKQuantityType(.activeEnergyBurned)])
        } catch { gunluk.error("izin: \(error.localizedDescription, privacy: .public)") }
    }

    // MARK: Başlat, bitir

    func basla(sid: String, tur: String, an: Double) {
        guard let depo, hazir, oturum == nil, izin == .acik else { return }
        let ayar = HKWorkoutConfiguration()
        ayar.activityType = Self.tur(tur)
        // koşu, yürüyüş ve bisiklet dışarıda da olabilir: yanlış "İç mekân" yazılmaz
        ayar.locationType = ["run", "walk", "bike", "mixed"].contains(tur) ? .unknown : .indoor
        do {
            let o = try HKWorkoutSession(healthStore: depo, configuration: ayar), k = o.associatedWorkoutBuilder(), bas = Self.tarih(an)
            bagla(o, k, depo)
            self.sid = sid
            sirala { [weak self] in         // önceki antrenmanın kaydı bitmeden yenisi başlamaz
                guard self?.oturum === o else { return }
                o.startActivity(with: bas)
                do { try await k.beginCollection(at: bas) } catch { self?.koptu(o, bas, error); return }
                try? await k.addMetadata([HKMetadataKeyExternalUUID: sid])
            }
        } catch {
            kesildi = true
            gunluk.error("oturum açılamadı: \(error.localizedDescription, privacy: .public)")
        }
    }
    /// an: antrenmanın bitişi (unutulmuşsa son setin anı, yani geçmişte). kaydet = false: Sağlık'a hiçbir şey yazılmaz
    func bitir(an: Double, kaydet: Bool) {
        guard let o = oturum, let k = kurucu else { return }
        birak()
        kapat(o, k, Self.tarih(an), kaydet)
    }
    private func birak() { oturum = nil; kurucu = nil; sid = nil }

    private func kapat(_ o: HKWorkoutSession, _ k: HKLiveWorkoutBuilder, _ an: Date, _ kaydet: Bool) {
        sirala { [weak self] in
            // bir dakikadan kısası antrenman değildir (uzun aradan sonra açılıp tek set yapılan oturum)
            guard kaydet, let bas = k.startDate, an.timeIntervalSince(bas) >= 60 else {
                k.discardWorkout()
                o.end()
                return
            }
            // Apple'ın sırası: durdur → durduğunu bekle → toplamayı bitir → kaydet → oturumu kapat. Oturum en son kapanır, yoksa uygulama kayıttan önce donabilir
            if o.state == .running || o.state == .paused { o.stopActivity(with: an) }
            for _ in 0..<30 {
                if o.state == .stopped || o.state == .ended { break }
                try? await Task.sleep(for: .milliseconds(100))
            }
            do {
                do { try await k.endCollection(at: an) } catch { try await k.endCollection(at: Date()) }
                _ = try await k.finishWorkout()
            } catch { self?.gunluk.error("kaydedilemedi: \(error.localizedDescription, privacy: .public)") }
            o.end()
        }
    }
    /// Sağlık işlemleri birbirini beklemeden başlamaz
    private func sirala(_ isi: @escaping @MainActor () async -> Void) {
        let once = sira
        sira = Task { @MainActor in
            await once?.value
            await isi()
        }
    }

    // MARK: Kesilme ve çökme

    /// Uygulama açılınca bir kez: çökmüş uygulamanın oturumu sürüyorsa ona yeniden bağlanılır
    func kurtar() {
        guard !araniyor, oturum == nil else { return }
        guard let depo, izin == .acik else { hazir = true; durumDegisti?(); return }
        araniyor = true
        depo.recoverActiveWorkoutSession { @Sendable [weak self] o, _ in
            Task { @MainActor in self?.bulundu(o) }
        }
    }
    private func bulundu(_ o: HKWorkoutSession?) {
        araniyor = false
        hazir = true
        if let o, let depo, oturum == nil, o.state != .ended, o.state != .stopped {
            let k = o.associatedWorkoutBuilder()
            bagla(o, k, depo)
            sid = k.metadata[HKMetadataKeyExternalUUID] as? String
        }
        durumDegisti?()
    }
    private func bagla(_ o: HKWorkoutSession, _ k: HKLiveWorkoutBuilder, _ depo: HKHealthStore) {
        o.delegate = self
        k.delegate = self
        k.dataSource = HKLiveWorkoutDataSource(healthStore: depo, workoutConfiguration: o.workoutConfiguration)
        oturum = o
        kurucu = k
    }
    fileprivate func koptu(_ o: HKWorkoutSession, _ an: Date, _ hata: Error?) {
        guard o === oturum, let k = kurucu else { return }      // kendi kapattığımız oturum da buradan geçer, o çoktan bırakıldı
        if let hata { gunluk.error("oturum kesildi: \(hata.localizedDescription, privacy: .public)") }
        kesildi = true
        birak()
        kapat(o, k, an, kaydedilsin())
        durumDegisti?()
    }
    fileprivate func nabiz(_ k: HKLiveWorkoutBuilder, _ v: Int) { if k === kurucu { nabizGeldi?(v) } }

    private static func tarih(_ an: Double) -> Date { Date(timeIntervalSince1970: an / 1000) }
    /// Yüzme bilerek yok: Apple havuz boyunu ister, biz bilmiyoruz
    private static func tur(_ t: String) -> HKWorkoutActivityType {
        switch t {
        case "core": return .coreTraining
        case "run": return .running
        case "walk": return .walking
        case "bike": return .cycling
        case "row": return .rowing
        case "elliptical": return .elliptical
        case "stairs": return .stairClimbing
        case "rope": return .jumpRope
        case "mixed": return .mixedCardio
        default: return .traditionalStrengthTraining
        }
    }
}

// Sağlık bu işlevleri arka plan iş parçacığında çağırır
extension SaatSaglik: HKWorkoutSessionDelegate, HKLiveWorkoutBuilderDelegate {
    nonisolated func workoutSession(_ workoutSession: HKWorkoutSession, didChangeTo toState: HKWorkoutSessionState, from fromState: HKWorkoutSessionState, date: Date) {
        Task { @MainActor in
            switch toState {
            case .running: if workoutSession === self.oturum { self.durumDegisti?() }
            case .stopped, .ended: self.koptu(workoutSession, date, nil)
            default: break
            }
        }
    }
    nonisolated func workoutSession(_ workoutSession: HKWorkoutSession, didFailWithError error: Error) {
        Task { @MainActor in self.koptu(workoutSession, Date(), error) }
    }
    nonisolated func workoutBuilder(_ workoutBuilder: HKLiveWorkoutBuilder, didCollectDataOf collectedTypes: Set<HKSampleType>) {
        let tur = HKQuantityType(.heartRate)
        guard collectedTypes.contains(tur), let q = workoutBuilder.statistics(for: tur)?.mostRecentQuantity() else { return }
        let v = q.doubleValue(for: HKUnit.count().unitDivided(by: .minute()))
        guard v > 20, v < 260 else { return }
        Task { @MainActor in self.nabiz(workoutBuilder, Int(v.rounded())) }
    }
    nonisolated func workoutBuilderDidCollectEvent(_ workoutBuilder: HKLiveWorkoutBuilder) {}
}
