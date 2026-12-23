import SwiftUI
import WidgetKit
import AppIntents

// v98: Denetim Merkezi (ve kilit ekranı / Eylem düğmesi) denetimleri, iOS 18+.
@available(iOS 18.0, *)
struct AykWaterControl: ControlWidget {
    var body: some ControlWidgetConfiguration {
        StaticControlConfiguration(kind: "com.aykplus.app.su") {
            ControlWidgetButton(action: AykWaterIntent()) {
                Label("Add water", systemImage: "drop.fill")
            }
        }
        .displayName("Add water")
        .description("Adds 250 ml of water to today.")
    }
}

@available(iOS 18.0, *)
struct AykWorkoutControl: ControlWidget {
    var body: some ControlWidgetConfiguration {
        StaticControlConfiguration(kind: "com.aykplus.app.antrenman") {
            ControlWidgetButton(action: AykOpenWorkoutIntent()) {
                Label("Start workout", systemImage: "dumbbell.fill")
            }
        }
        .displayName("Start workout")
        .description("Opens AYK+ and starts your next workout.")
    }
}
