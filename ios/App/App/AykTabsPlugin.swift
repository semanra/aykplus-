import Foundation
import UIKit
import Capacitor

// v98: cam alt menü. iOS 26+'da menü Apple'ın kendi camıyla (UIGlassEffect, WWDC25 "Build a UIKit app with the new design")
// çizilir, taklit değildir. Eski iOS'ta { ok: false } döner, uygulamanın HTML menüsü kalır.
// Neden UITabBar değil: tek başına duran UITabBar'ın arkasından içerik geçince bulanıklık oluşmadığı bildirilmiş
// (Apple forumu 791643); UITabBarController ise uygulamanın bütün ekran yapısını değiştirirdi.
// JS tarafı: src/app/60-cam-menu.js (window.Capacitor.Plugins.AykTabs)
//   show({ items: [{ key, title, icon, iconOn }], selected, tint, light }) -> { ok, height }   height: ekranın altından
//   hide()   bir pencere / klavye menünün üstüne gelince
//   "tab" olayı: { key }
@objc(AykTabsPlugin)
public class AykTabsPlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "AykTabsPlugin"
    public let jsName = "AykTabs"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "show", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "hide", returnType: CAPPluginReturnPromise)
    ]

    // Yalnız ana iş parçacığında kullanılır
    private var bar: AykGlassBar?

    @objc func show(_ call: CAPPluginCall) {
        guard #available(iOS 26.0, *) else { call.resolve(["ok": false]); return }
        let items = (call.getArray("items") ?? []).compactMap { AykGlassBar.Item($0) }
        let selected = call.getString("selected") ?? ""
        let tint = call.getString("tint") ?? ""
        let light = call.getBool("light") ?? false
        DispatchQueue.main.async { [weak self] in
            guard let self, let host = self.bridge?.viewController?.view, items.count >= 2 else { call.resolve(["ok": false]); return }
            let bar = self.bar ?? AykGlassBar(host: host) { [weak self] key in self?.notifyListeners("tab", data: ["key": key]) }
            self.bar = bar
            bar.update(items, selected: selected, tint: tint, light: light)
            let height = bar.place(in: host)
            call.resolve(["ok": height > 0, "height": Double(height)])
        }
    }

    @objc func hide(_ call: CAPPluginCall) {
        DispatchQueue.main.async { [weak self] in
            self?.bar?.setVisible(false)
            call.resolve()
        }
    }
}

// Ölçüler onaylanan tasarımdan: 62 pt yüksek, iki yanda 21 pt boşluk, seçili sekmenin altında açık renkli kapsül.
@MainActor
final class AykGlassBar: NSObject {
    struct Item: Equatable {
        let key: String
        let title: String
        let icon: String
        let iconOn: String
        init?(_ value: Any) {
            guard let o = value as? [String: Any], let key = o["key"] as? String, let title = o["title"] as? String else { return nil }
            self.key = key
            self.title = title
            icon = o["icon"] as? String ?? ""
            iconOn = o["iconOn"] as? String ?? ""
        }
    }

    private static let barHeight: CGFloat = 62
    private let glass = UIVisualEffectView(effect: nil)
    private let pill = UIView()
    private let row = UIStackView()
    private let onSelect: (String) -> Void
    private var bottom: NSLayoutConstraint?
    private var pillPlace: [NSLayoutConstraint] = []
    private var buttons: [AykTabButton] = []
    private var items: [Item] = []
    private var selected = ""
    private var visible = false

    init(host: UIView, onSelect: @escaping (String) -> Void) {
        self.onSelect = onSelect
        super.init()
        glass.isHidden = true
        glass.contentView.alpha = 0
        glass.addInteraction(UILargeContentViewerInteraction())   // büyük yazı kullanan basılı tutunca adı büyük görür
        row.distribution = .fillEqually
        pill.isUserInteractionEnabled = false
        pill.layer.cornerRadius = (Self.barHeight - 8) / 2
        pill.layer.cornerCurve = .continuous
        for view in [glass, pill, row] { view.translatesAutoresizingMaskIntoConstraints = false }
        host.addSubview(glass)
        glass.contentView.addSubview(pill)
        glass.contentView.addSubview(row)
        let low = glass.bottomAnchor.constraint(equalTo: host.bottomAnchor)
        let wide = glass.widthAnchor.constraint(equalTo: host.widthAnchor, constant: -42)
        wide.priority = .defaultHigh   // iPad'de en çok 480 pt
        bottom = low
        NSLayoutConstraint.activate([
            low, wide,
            glass.widthAnchor.constraint(lessThanOrEqualToConstant: 480),
            glass.centerXAnchor.constraint(equalTo: host.centerXAnchor),
            glass.heightAnchor.constraint(equalToConstant: Self.barHeight),
            row.leadingAnchor.constraint(equalTo: glass.contentView.leadingAnchor, constant: 4),
            row.trailingAnchor.constraint(equalTo: glass.contentView.trailingAnchor, constant: -4),
            row.topAnchor.constraint(equalTo: glass.contentView.topAnchor, constant: 4),
            row.bottomAnchor.constraint(equalTo: glass.contentView.bottomAnchor, constant: -4)
        ])
    }

    func update(_ fresh: [Item], selected key: String, tint: String, light: Bool) {
        if fresh != items {
            NSLayoutConstraint.deactivate(pillPlace)
            pillPlace = []
            buttons.forEach { $0.removeFromSuperview() }
            items = fresh
            selected = ""
            buttons = fresh.map { item in
                let button = AykTabButton(title: item.title, icon: Self.image(item.icon), iconOn: Self.image(item.iconOn))
                button.addAction(UIAction { [weak self] _ in self?.onSelect(item.key) }, for: .touchUpInside)
                row.addArrangedSubview(button)
                return button
            }
        }
        glass.overrideUserInterfaceStyle = light ? .light : .dark
        pill.backgroundColor = UIColor.label.withAlphaComponent(light ? 0.075 : 0.13)
        let color = Self.color(tint) ?? .label
        for (item, button) in zip(items, buttons) { button.set(on: item.key == key, tint: color) }
        guard key != selected, let index = items.firstIndex(where: { $0.key == key }) else { return }
        let slide = visible && !selected.isEmpty && !UIAccessibility.isReduceMotionEnabled
        selected = key
        let target = buttons[index]
        NSLayoutConstraint.deactivate(pillPlace)
        pillPlace = [
            pill.leadingAnchor.constraint(equalTo: target.leadingAnchor), pill.trailingAnchor.constraint(equalTo: target.trailingAnchor),
            pill.topAnchor.constraint(equalTo: target.topAnchor), pill.bottomAnchor.constraint(equalTo: target.bottomAnchor)
        ]
        NSLayoutConstraint.activate(pillPlace)
        guard slide else { return }
        UIView.animate(withDuration: 0.32, delay: 0, usingSpringWithDamping: 0.85, initialSpringVelocity: 0, options: .beginFromCurrentState) {
            self.glass.contentView.layoutIfNeeded()
        }
    }

    // Görünür yapar; camın üst kenarının ekranın altından yüksekliğini verir (0: çizilemedi)
    func place(in host: UIView) -> CGFloat {
        let gap = max(12, host.safeAreaInsets.bottom - 10)   // ana ekran çizgisinin hemen üstü
        bottom?.constant = -gap
        host.bringSubviewToFront(glass)
        host.layoutIfNeeded()
        guard glass.window != nil, glass.bounds.width > 200 else { return 0 }
        setVisible(true)
        return Self.barHeight + gap
    }

    // Cam saydamlıkla değil, efektin kendisiyle belirir / kaybolur (Apple'ın önerdiği yol)
    func setVisible(_ on: Bool) {
        guard on != visible else { return }
        visible = on
        glass.isUserInteractionEnabled = on
        if on { glass.isHidden = false }
        UIView.animate(withDuration: on ? 0.18 : 0.1, delay: 0, options: .beginFromCurrentState, animations: {
            self.glass.effect = on ? Self.effect() : nil
            self.glass.contentView.alpha = on ? 1 : 0
        }, completion: { _ in
            if !self.visible { self.glass.isHidden = true }
        })
    }

    private static func effect() -> UIVisualEffect? {
        guard #available(iOS 26.0, *) else { return nil }
        let effect = UIGlassEffect(style: .regular)
        effect.isInteractive = true
        return effect
    }

    private static func image(_ base64: String) -> UIImage? {
        guard let data = Data(base64Encoded: base64) else { return nil }
        return UIImage(data: data, scale: 3)?.withRenderingMode(.alwaysTemplate)
    }

    private static func color(_ hex: String) -> UIColor? {
        guard hex.count == 7, hex.hasPrefix("#"), let v = UInt32(hex.dropFirst(), radix: 16) else { return nil }
        return UIColor(red: CGFloat((v >> 16) & 255) / 255, green: CGFloat((v >> 8) & 255) / 255, blue: CGFloat(v & 255) / 255, alpha: 1)
    }
}

// Simge üstte, ad altta. Yazı boyutu sabittir (onaylanan tasarım); büyük yazı isteyen basılı tutar.
@MainActor
final class AykTabButton: UIControl {
    private let icon = UIImageView()
    private let label = UILabel()
    private let image: UIImage?
    private let imageOn: UIImage?

    init(title: String, icon image: UIImage?, iconOn: UIImage?) {
        self.image = image
        self.imageOn = iconOn
        super.init(frame: .zero)
        icon.contentMode = .center
        label.text = title
        label.textAlignment = .center
        label.adjustsFontSizeToFitWidth = true
        label.minimumScaleFactor = 0.8
        let column = UIStackView(arrangedSubviews: [icon, label])
        column.axis = .vertical
        column.spacing = 2
        column.isUserInteractionEnabled = false
        column.translatesAutoresizingMaskIntoConstraints = false
        addSubview(column)
        NSLayoutConstraint.activate([
            column.centerYAnchor.constraint(equalTo: centerYAnchor),
            column.leadingAnchor.constraint(equalTo: leadingAnchor, constant: 2),
            column.trailingAnchor.constraint(equalTo: trailingAnchor, constant: -2)
        ])
        isAccessibilityElement = true
        accessibilityLabel = title
        showsLargeContentViewer = true
        largeContentTitle = title
        largeContentImage = image
    }

    @available(*, unavailable)
    required init?(coder: NSCoder) { fatalError("kullanılmaz") }

    func set(on: Bool, tint: UIColor) {
        let color = on ? tint : UIColor.label.withAlphaComponent(0.84)
        icon.image = on ? imageOn : image
        icon.tintColor = color
        label.textColor = color
        label.font = .systemFont(ofSize: 11, weight: on ? .bold : .semibold)
        accessibilityTraits = on ? [.button, .selected] : .button
    }
}
