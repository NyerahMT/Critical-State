// swift-tools-version: 5.9
import PackageDescription
let package = Package(
    name: "CriticalStatePortabilityProbe",
    platforms: [.iOS(.v15)],
    products: [.library(name: "PortableProbe", targets: ["PortableProbe"])],
    targets: [
        .target(name: "PortableProbe", publicHeadersPath: "include"),
        .testTarget(name: "PortableProbeTests", dependencies: ["PortableProbe"])
    ],
    cxxLanguageStandard: .cxx17
)
