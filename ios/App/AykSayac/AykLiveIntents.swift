import AppIntents
import Foundation

// v98: kilit ekranı kartının ve adanın düğmeleri. Bu dosya HEM uygulamada HEM AykSayac uzantısında derlenir:
// uzantı düğmeyi çizmek için türü bilmek zorundadır, iş ise UYGULAMANIN içinde yapılır (LiveActivityIntent).
// Uzantıda AYK_EXTENSION tanımlıdır (project.pbxproj); orada perform() hiçbir şey yapmaz.
// Telefon kilitliyken iOS düğmeleri çalıştırmaz (önce yüz / parmak izi).

@available(iOS 17.0, *)
struct AykSetDoneIntent: LiveActivityIntent {
    static var title: LocalizedStringResource = "Complete set"
    static var isDiscoverable: Bool = false

    // Kartta görünen setin kimliği: istek yalnız o set için geçerlidir
    @Parameter(title: "Set")
    var step: String

    init() {}
    init(step: String) { self.step = step }

    func perform() async throws -> some IntentResult {
        #if !AYK_EXTENSION
        await AykLiveCore.shared.complete(step)
        #endif
        return .result()
    }
}

@available(iOS 17.0, *)
struct AykSetUndoIntent: LiveActivityIntent {
    static var title: LocalizedStringResource = "Undo"
    static var isDiscoverable: Bool = false

    @Parameter(title: "Set")
    var step: String

    init() {}
    init(step: String) { self.step = step }

    func perform() async throws -> some IntentResult {
        #if !AYK_EXTENSION
        await AykLiveCore.shared.undo(step)
        #endif
        return .result()
    }
}

@available(iOS 17.0, *)
struct AykRestPlusIntent: LiveActivityIntent {
    static var title: LocalizedStringResource = "Add 15 seconds"
    static var isDiscoverable: Bool = false

    init() {}

    func perform() async throws -> some IntentResult {
        #if !AYK_EXTENSION
        await AykLiveCore.shared.plus()
        #endif
        return .result()
    }
}

@available(iOS 17.0, *)
struct AykRestSkipIntent: LiveActivityIntent {
    static var title: LocalizedStringResource = "Skip rest"
    static var isDiscoverable: Bool = false

    init() {}

    func perform() async throws -> some IntentResult {
        #if !AYK_EXTENSION
        await AykLiveCore.shared.skip()
        #endif
        return .result()
    }
}
