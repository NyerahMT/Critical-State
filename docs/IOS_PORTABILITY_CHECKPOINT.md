# iOS portability checkpoint — ARC-08 (2026-12-01)

Baseline: 3a8491bb37286c1b8ccee57914c8ab62cdde2e5e. Continue work on `feature/ios-portability` from its latest verified head; inspect open sessions and branch head before writing. The Android main branch is deliberately unchanged to avoid publishing an unrelated APK.

This isolated, test-only C++17/SwiftPM probe exercises C ABI interoperability, signed synthetic transfers, rejection of nonfinite/negative states, and atomic output behavior. It is not a second plant solver, not a production solver port, and does not establish scientific or iOS validation. No normative requirement status changes.

## Verified execution

`swift test --package-path spikes/ios-portability` with Swift 6.2.1 on x86_64 Linux: four XCTest methods passed, zero failures. The four tested source blobs were checked against local Git object hashes before committing. An iOS 15 minimum platform declaration is provisional for this spike; no Apple SDK or device was available.

## Remaining roadmap

- [x] C++ C ABI + SwiftPM host interoperability probe.
- [ ] Actual arm64 iOS simulator/device build and XCTest execution.
- [ ] Kotlin Multiplatform reuse probe and comparison against C++/Swift approach.
- [ ] Decide canonical portable core architecture in reviewed ADR; do not duplicate solver.
- [ ] Resolve property-service portability, supported gameplay domain and scope approval.
- [ ] Implement and independently verify remaining Bible V2 requirements, then visuals and distribution readiness.

Registry baseline: 0/113 verified, 87 partial, 10 missing, 16 not audited; scope pending. No defensible project completion percentage. Next objective: compare reuse options and validate the native toolchain. The prior Kotlin implementation remains intact.
