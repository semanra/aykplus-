import UIKit
import Capacitor

class SceneDelegate: UIResponder, UIWindowSceneDelegate {
    var window: UIWindow?

    func scene(_ scene: UIScene, willConnectTo session: UISceneSession, options connectionOptions: UIScene.ConnectionOptions) {
        guard let windowScene = scene as? UIWindowScene else { return }

        window = UIWindow(windowScene: windowScene)
        window?.rootViewController = AykBridgeViewController()   // v87: kendi eklentilerimiz (iCloud)
        window?.makeKeyAndVisible()

        // v97: uygulama kapalıyken seçilen simge kısayolu (açıkken performActionFor gelir, ikisi birden gelmez)
        if let item = connectionOptions.shortcutItem { AykEntryPlugin.receive(item) }
        for context in connectionOptions.urlContexts { AykEntryPlugin.receive(url: context.url) }   // kapalıyken dokunulan program dosyası

        SceneDelegateProxy.shared.scene(scene, willConnectTo: session, options: connectionOptions)
    }

    func windowScene(_ windowScene: UIWindowScene, performActionFor shortcutItem: UIApplicationShortcutItem, completionHandler: @escaping (Bool) -> Void) {
        completionHandler(AykEntryPlugin.receive(shortcutItem))
    }

    // v98: Denetim Merkezi'nden su eklenince uygulama açık olabilir; öne dönünce bekleyenler işlenir
    func sceneDidBecomeActive(_ scene: UIScene) {
        AykEntryPlugin.poke()
    }

    func scene(_ scene: UIScene, openURLContexts URLContexts: Set<UIOpenURLContext>) {
        let rest = URLContexts.filter { !AykEntryPlugin.receive(url: $0.url) }   // v97: arkadaştan gelen program dosyası
        if !rest.isEmpty { SceneDelegateProxy.shared.scene(scene, openURLContexts: rest) }
    }

    func scene(_ scene: UIScene, continue userActivity: NSUserActivity) {
        SceneDelegateProxy.shared.scene(scene, continue: userActivity)
    }
}
