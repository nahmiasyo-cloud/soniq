// swift-tools-version: 5.9
import PackageDescription

// The Capacitor CLI names this package from the npm name "klivox-mic": KlivoxMic
let package = Package(
    name: "KlivoxMic",
    platforms: [.iOS(.v15)],
    products: [
        .library(name: "KlivoxMic", targets: ["KlivoxMicPlugin"])
    ],
    dependencies: [
        .package(url: "https://github.com/ionic-team/capacitor-swift-pm.git", from: "8.0.0")
    ],
    targets: [
        .target(
            name: "KlivoxMicPlugin",
            dependencies: [
                .product(name: "Capacitor", package: "capacitor-swift-pm"),
                .product(name: "Cordova", package: "capacitor-swift-pm")
            ],
            path: "ios/Sources/KlivoxMicPlugin")
    ]
)
