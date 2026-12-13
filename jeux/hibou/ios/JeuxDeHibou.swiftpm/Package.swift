// swift-tools-version: 5.8

// Projet « App Playground » : s'ouvre avec Swift Playgrounds (iPad, Mac) ou Xcode (Mac).
// Ne pas modifier à la main dans Swift Playgrounds : l'application gère ce fichier.

import PackageDescription
import AppleProductTypes

let package = Package(
    name: "Jeux de Hibou",
    platforms: [
        .iOS("16.0")
    ],
    products: [
        .iOSApplication(
            name: "Jeux de Hibou",
            targets: ["AppModule"],
            bundleIdentifier: "fr.hibou.jeux",
            teamIdentifier: "",
            displayVersion: "1.1",
            bundleVersion: "2",
            appIcon: .asset("AppIcon"),
            accentColor: .presetColor(.orange),
            supportedDeviceFamilies: [
                .pad,
                .phone
            ],
            supportedInterfaceOrientations: [
                .portrait,
                .landscapeRight,
                .landscapeLeft,
                .portraitUpsideDown(.when(deviceFamilies: [.pad]))
            ]
        )
    ],
    targets: [
        .executableTarget(
            name: "AppModule",
            path: ".",
            resources: [
                .copy("Web")
            ]
        )
    ]
)
