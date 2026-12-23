import AppIntents
import Foundation

// v98: Siri, Kısayollar ve Denetim Merkezi eylemleri. HER İKİ hedefte derlenir (Denetim Merkezi düğmesi uzantıda çizilir).
// Metinler Localizable.strings'te (en + tr); telefonun diline göre çıkar.

// Su ekle: uygulama açılmaz. Ekleme ortak alana yazılır, uygulama açılınca kendi gününe işlenir.
@available(iOS 16.0, *)
struct AykWaterIntent: AppIntent {
    static var title: LocalizedStringResource = "Add water"
    static var description = IntentDescription("Adds 250 ml of water to today.")
    static var openAppWhenRun: Bool = false

    init() {}

    func perform() async throws -> some IntentResult & ProvidesDialog {
        guard AykShared.addWater() else { throw AykIntentError.unavailable }
        return .result(dialog: "Added 250 ml of water.")
    }
}

@available(iOS 16.0, *)
enum AykIntentError: Error, CustomLocalizedStringResourceConvertible {
    case unavailable
    var localizedStringResource: LocalizedStringResource { "Couldn't add water. Open AYK+ and try again." }
}

// Antrenmanı başlat: uygulamayı açar (simge kısayoluyla aynı yol)
@available(iOS 16.0, *)
struct AykStartWorkoutIntent: AppIntent {
    static var title: LocalizedStringResource = "Start workout"
    static var description = IntentDescription("Opens AYK+ and starts your next workout.")
    static var openAppWhenRun: Bool = true

    init() {}

    @MainActor
    func perform() async throws -> some IntentResult {
        #if !AYK_EXTENSION
        AykEntryPlugin.receive(type: "workout")
        #endif
        return .result()
    }
}

// Denetim Merkezi'nden uygulama açan düğme: Apple, OpenIntent ister ve türün iki hedefte de olmasını şart koşar
@available(iOS 18.0, *)
enum AykOpenTarget: String, AppEnum {
    case workout
    static var typeDisplayRepresentation: TypeDisplayRepresentation = "AYK+"
    static var caseDisplayRepresentations: [AykOpenTarget: DisplayRepresentation] = [.workout: "Workout"]
}

@available(iOS 18.0, *)
struct AykOpenWorkoutIntent: OpenIntent {
    static var title: LocalizedStringResource = "Start workout"
    static var isDiscoverable: Bool = false

    @Parameter(title: "Target")
    var target: AykOpenTarget

    init() { target = .workout }

    @MainActor
    func perform() async throws -> some IntentResult {
        #if !AYK_EXTENSION
        AykEntryPlugin.receive(type: "workout")
        #endif
        return .result()
    }
}
