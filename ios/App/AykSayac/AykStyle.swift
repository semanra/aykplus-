import SwiftUI
import UIKit
import CoreText

// v98: kilit ekranı kartı ile widget'ın ortak renkleri ve yazı tipi. Renkler src/markup.html'deki değişkenlerle aynı.
enum AykStyle {
    static func hex(_ v: UInt32) -> Color {
        Color(red: Double((v >> 16) & 255) / 255, green: Double((v >> 8) & 255) / 255, blue: Double(v & 255) / 255)
    }
    static let accent = hex(0x1FD1C1)      // --t-acc
    static let onAccent = hex(0x00201D)    // --t-on-acc
    static let elev = hex(0x26262A)        // --t-elev2
    static let muted = hex(0xA1A1AA)       // --t-muted

    // Uygulamanın eğik sayı yazı tipi (scripts/ios/yazi_tipi.mjs). İki parça: Latin + Türkçe harfler.
    // Yazı tipi yüklenemezse iOS kendi yazı tipini kullanır, kart bozulmaz.
    static func display(_ size: CGFloat) -> Font {
        let extra = UIFontDescriptor(fontAttributes: [.name: "AYKDisplay-Ext"])
        let main = UIFontDescriptor(fontAttributes: [.name: "AYKDisplay-Num", .cascadeList: [extra]])
        return Font(UIFont(descriptor: main, size: size) as CTFont)
    }
}
