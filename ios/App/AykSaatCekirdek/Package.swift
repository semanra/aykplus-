// swift-tools-version:5.9
// Saatin kural çekirdeği: ekran, titreşim ve ağ yoktur; Codemagic'te `swift test` ile denenir (Mac yok).
// Kaynak dosyalar Xcode projesinde ayrıca saat hedefine eklenir (paket olarak bağlanmaz).
import PackageDescription

let package = Package(
    name: "AykSaatCekirdek",
    platforms: [.watchOS("11.0"), .macOS(.v13)],
    targets: [
        .target(name: "AykSaatCekirdek"),
        .testTarget(name: "AykSaatCekirdekTests", dependencies: ["AykSaatCekirdek"], resources: [.copy("ornekler.json")])
    ]
)
