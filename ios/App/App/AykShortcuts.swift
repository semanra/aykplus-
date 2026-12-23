import AppIntents

// v98: Siri'ye söylenebilecek hazır cümleler; kurulumdan sonra Kısayollar'da kendiliğinden görünür (kullanıcı bir şey kurmaz).
// Türkçe cümleler tr.lproj/AppShortcuts.strings'te. Siri uygulama adını Info.plist INAlternativeAppNames'ten de tanır ("AYK Plus").
@available(iOS 16.4, *)
struct AykShortcuts: AppShortcutsProvider {
    static var appShortcuts: [AppShortcut] {
        AppShortcut(
            intent: AykWaterIntent(),
            phrases: ["Add water in \(.applicationName)", "Log water in \(.applicationName)", "Add water to \(.applicationName)"],
            shortTitle: "Add water",
            systemImageName: "drop.fill"
        )
        AppShortcut(
            intent: AykStartWorkoutIntent(),
            phrases: ["Start workout in \(.applicationName)", "Start my workout with \(.applicationName)"],
            shortTitle: "Start workout",
            systemImageName: "dumbbell.fill"
        )
    }
}
