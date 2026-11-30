# Batch A — Revision 2.0 initial source triage

Audited baseline: `d6cb7361cf1ee66a38583de50389e54bd2d073dd` (2026-11-30). Scope: fictional game physics and generic software verification only. No real facility, operating procedures or safety-grade modeling.

This is a **source inventory and initial requirement disposition**, not a completed equation audit or a release verification. Source declaration/guard excerpts, test names/assertion inventory and build configuration were inspected at the pinned revision. PARTIAL means relevant code or evidence exists but the full requirement is not proven; MISSING means a required deliverable was absent from the inspected tree; NOT_AUDITED means there is insufficient specific evidence. No requirement is VERIFIED. The requirement denominator is provisional until scope approval.

## Inventory

- 14 Kotlin files under `app/src/main/java/com/nyerahworks/criticalstate/sim/`.
- 11 JUnit test files under `app/src/test/java/com/nyerahworks/criticalstate/`.
- Single Android application module, no independent JVM/native core module or iOS target.
- Android CI builds an APK and runs JUnit; last completed successful historical run [35020991431](https://github.com/NyerahMT/Critical-State/actions/runs/35020991431) was not against the new bible revision. Run [46362485274](https://github.com/NyerahMT/Critical-State/actions/runs/46362485274) was in progress when checked.
- The IF97 dependency is `com.hummeling:if97:2.0.0`, not a native C++ implementation.
- Full file and line-by-line governing-equation audit and independent execution remain open.

## Requirement status

- PARTIAL: 87
- MISSING: 10
- NOT_AUDITED: 16
- VERIFIED: 0
- APPROVED_NOT_APPLICABLE: 0
- Initial triage coverage: 113/113; detailed equation audit coverage is not yet measured.

## First confirmed software gaps

| Finding | Evidence | Required disposition |
|---|---|---|
| Portable-core dependency | `WaterProperties.kt:3` JVM IF97 import; `FixedVolumeThermo.kt:3` Java Locale; `SimulationRuntime.kt:3–7` Android runtime imports | Assess portable boundaries and dependency alternatives in ADR; do not rewrite before a portability spike. |
| Internal unit convention | `WaterProperties.kt:35–39` names pressure in MPa and energy in kJ/kg; `PlantState.kt` uses engineering-unit fields | Inventory dimensions and conversion boundaries before changing unit policy. |
| Invalid-state continuation | `FixedVolumeThermo.kt:61–63` continuation candidate; `Secondary.kt:184–186` fallback mass handling | Establish generic invalid-state policy, explicit failure/rejection tests and state transaction semantics before widening any domain. |
| Conservation reference | `LongTermModels.kt:245–255` first-step back-calculation; 261–269 aggregate signed residuals | Establish pre-step baseline and independent synthetic ledger tests; measure cumulative absolute residual, not just signed drift. |
| Partial provenance | `PlantConfig.kt:119–169` small existing provenance map | Inventory parameter declarations and metadata; classify unsupported claims. |
| No restart implementation found | `ReactorSimulator.kt:66,110,149` snapshot/reset/advance API; repository tree | Design generic versioned persistence contract and synthetic round-trip tests. |
| Test evidence limitations | `PhysicsVerificationTest.kt`, `Item5SaturationEnvelopeAcceptanceTest.kt`, `Item10FinalValidationTest.kt` | Existing regression and flagged-domain tests are not independent quantitative validation under v2. |
| CI release side effect | `.github/workflows/android.yml` publishes APK on push to main | Separate documentation and verification-only workflows from publication before future pipeline changes; do not change release policy without review. |

## Requirement registry (initial)

Paths without a directory refer to the simulation source directory or corresponding test directory above. Each row inherits a category-level evidence summary; exact symbol/line mappings and test IDs remain required in the next pass.

| ID | Status | Candidate source / test evidence |
|---|---|---|
| ARC-01 | PARTIAL | ReactorSimulator.kt; SimulationRuntime.kt; OperatorGlass.kt; PlantState.kt; settings.gradle.kts |
| ARC-02 | PARTIAL | ReactorSimulator.kt; SimulationRuntime.kt; OperatorGlass.kt; PlantState.kt; settings.gradle.kts |
| ARC-03 | PARTIAL | ReactorSimulator.kt; SimulationRuntime.kt; OperatorGlass.kt; PlantState.kt; settings.gradle.kts |
| ARC-04 | PARTIAL | ReactorSimulator.kt; SimulationRuntime.kt; OperatorGlass.kt; PlantState.kt; settings.gradle.kts |
| ARC-05 | PARTIAL | ReactorSimulator.kt; SimulationRuntime.kt; OperatorGlass.kt; PlantState.kt; settings.gradle.kts |
| ARC-06 | PARTIAL | ReactorSimulator.kt; SimulationRuntime.kt; OperatorGlass.kt; PlantState.kt; settings.gradle.kts |
| ARC-07 | MISSING | ReactorSimulator.kt; SimulationRuntime.kt; OperatorGlass.kt; PlantState.kt; settings.gradle.kts |
| ARC-08 | MISSING | ReactorSimulator.kt; SimulationRuntime.kt; OperatorGlass.kt; PlantState.kt; settings.gradle.kts |
| BAS-01 | PARTIAL | PlantState.kt; WaterProperties.kt; LongTermModels.kt; FixedVolumeThermo.kt; Secondary.kt |
| BAS-02 | PARTIAL | PlantState.kt; WaterProperties.kt; LongTermModels.kt; FixedVolumeThermo.kt; Secondary.kt |
| BAS-03 | NOT_AUDITED | PlantState.kt; WaterProperties.kt; LongTermModels.kt; FixedVolumeThermo.kt; Secondary.kt |
| BAS-04 | PARTIAL | PlantState.kt; WaterProperties.kt; LongTermModels.kt; FixedVolumeThermo.kt; Secondary.kt |
| BAS-05 | PARTIAL | PlantState.kt; WaterProperties.kt; LongTermModels.kt; FixedVolumeThermo.kt; Secondary.kt |
| BAS-06 | PARTIAL | PlantState.kt; WaterProperties.kt; LongTermModels.kt; FixedVolumeThermo.kt; Secondary.kt |
| PRP-01 | PARTIAL | WaterProperties.kt; FixedVolumeThermo.kt; app/build.gradle.kts; PhysicsVerificationTest.kt; Item5SaturationEnvelopeAcceptanceTest.kt |
| PRP-02 | PARTIAL | WaterProperties.kt; FixedVolumeThermo.kt; app/build.gradle.kts; PhysicsVerificationTest.kt; Item5SaturationEnvelopeAcceptanceTest.kt |
| PRP-03 | PARTIAL | WaterProperties.kt; FixedVolumeThermo.kt; app/build.gradle.kts; PhysicsVerificationTest.kt; Item5SaturationEnvelopeAcceptanceTest.kt |
| PRP-04 | PARTIAL | WaterProperties.kt; FixedVolumeThermo.kt; app/build.gradle.kts; PhysicsVerificationTest.kt; Item5SaturationEnvelopeAcceptanceTest.kt |
| PRP-05 | PARTIAL | WaterProperties.kt; FixedVolumeThermo.kt; app/build.gradle.kts; PhysicsVerificationTest.kt; Item5SaturationEnvelopeAcceptanceTest.kt |
| PRP-06 | PARTIAL | WaterProperties.kt; FixedVolumeThermo.kt; app/build.gradle.kts; PhysicsVerificationTest.kt; Item5SaturationEnvelopeAcceptanceTest.kt |
| PRP-07 | PARTIAL | WaterProperties.kt; FixedVolumeThermo.kt; app/build.gradle.kts; PhysicsVerificationTest.kt; Item5SaturationEnvelopeAcceptanceTest.kt |
| SRC-01 | PARTIAL | Neutronics.kt; DecayHeat.kt; ReactorSimulator.kt; PhysicsVerificationTest.kt; Item8PeakFactorFluxAcceptanceTest.kt; Item9DecayHeatAcceptanceTest.kt |
| SRC-02 | PARTIAL | Neutronics.kt; DecayHeat.kt; ReactorSimulator.kt; PhysicsVerificationTest.kt; Item8PeakFactorFluxAcceptanceTest.kt; Item9DecayHeatAcceptanceTest.kt |
| SRC-03 | PARTIAL | Neutronics.kt; DecayHeat.kt; ReactorSimulator.kt; PhysicsVerificationTest.kt; Item8PeakFactorFluxAcceptanceTest.kt; Item9DecayHeatAcceptanceTest.kt |
| SRC-04 | PARTIAL | Neutronics.kt; DecayHeat.kt; ReactorSimulator.kt; PhysicsVerificationTest.kt; Item8PeakFactorFluxAcceptanceTest.kt; Item9DecayHeatAcceptanceTest.kt |
| SRC-05 | PARTIAL | Neutronics.kt; DecayHeat.kt; ReactorSimulator.kt; PhysicsVerificationTest.kt; Item8PeakFactorFluxAcceptanceTest.kt; Item9DecayHeatAcceptanceTest.kt |
| SRC-06 | PARTIAL | Neutronics.kt; DecayHeat.kt; ReactorSimulator.kt; PhysicsVerificationTest.kt; Item8PeakFactorFluxAcceptanceTest.kt; Item9DecayHeatAcceptanceTest.kt |
| SRC-07 | NOT_AUDITED | Neutronics.kt; DecayHeat.kt; ReactorSimulator.kt; PhysicsVerificationTest.kt; Item8PeakFactorFluxAcceptanceTest.kt; Item9DecayHeatAcceptanceTest.kt |
| THM-01 | PARTIAL | CoreThermal.kt; PhysicsVerificationTest.kt; Item8PeakFactorFluxAcceptanceTest.kt |
| THM-02 | PARTIAL | CoreThermal.kt; PhysicsVerificationTest.kt; Item8PeakFactorFluxAcceptanceTest.kt |
| THM-03 | PARTIAL | CoreThermal.kt; PhysicsVerificationTest.kt; Item8PeakFactorFluxAcceptanceTest.kt |
| THM-04 | PARTIAL | CoreThermal.kt; PhysicsVerificationTest.kt; Item8PeakFactorFluxAcceptanceTest.kt |
| THM-05 | PARTIAL | CoreThermal.kt; PhysicsVerificationTest.kt; Item8PeakFactorFluxAcceptanceTest.kt |
| HYD-01 | PARTIAL | Hydraulics.kt; ReactorSimulator.kt; PhysicsVerificationTest.kt; ReactorSimulatorTest.kt |
| HYD-02 | NOT_AUDITED | Hydraulics.kt; ReactorSimulator.kt; PhysicsVerificationTest.kt; ReactorSimulatorTest.kt |
| HYD-03 | PARTIAL | Hydraulics.kt; ReactorSimulator.kt; PhysicsVerificationTest.kt; ReactorSimulatorTest.kt |
| HYD-04 | NOT_AUDITED | Hydraulics.kt; ReactorSimulator.kt; PhysicsVerificationTest.kt; ReactorSimulatorTest.kt |
| HYD-05 | PARTIAL | Hydraulics.kt; ReactorSimulator.kt; PhysicsVerificationTest.kt; ReactorSimulatorTest.kt |
| PMP-01 | PARTIAL | Hydraulics.kt; PhysicsVerificationTest.kt; ReactorSimulatorTest.kt |
| PMP-02 | PARTIAL | Hydraulics.kt; PhysicsVerificationTest.kt; ReactorSimulatorTest.kt |
| PMP-03 | PARTIAL | Hydraulics.kt; PhysicsVerificationTest.kt; ReactorSimulatorTest.kt |
| VLV-01 | PARTIAL | Secondary.kt; TurbineGenerator.kt; PressurizerModel.kt |
| VLV-02 | NOT_AUDITED | Secondary.kt; TurbineGenerator.kt; PressurizerModel.kt |
| VLV-03 | NOT_AUDITED | Secondary.kt; TurbineGenerator.kt; PressurizerModel.kt |
| VES-01 | PARTIAL | FixedVolumeThermo.kt; PressurizerModel.kt; Item4AcceptanceTest.kt; Item5SaturationEnvelopeAcceptanceTest.kt |
| VES-02 | NOT_AUDITED | FixedVolumeThermo.kt; PressurizerModel.kt; Item4AcceptanceTest.kt; Item5SaturationEnvelopeAcceptanceTest.kt |
| VES-03 | PARTIAL | FixedVolumeThermo.kt; PressurizerModel.kt; Item4AcceptanceTest.kt; Item5SaturationEnvelopeAcceptanceTest.kt |
| VES-04 | PARTIAL | FixedVolumeThermo.kt; PressurizerModel.kt; Item4AcceptanceTest.kt; Item5SaturationEnvelopeAcceptanceTest.kt |
| VES-05 | PARTIAL | FixedVolumeThermo.kt; PressurizerModel.kt; Item4AcceptanceTest.kt; Item5SaturationEnvelopeAcceptanceTest.kt |
| SG-01 | PARTIAL | Secondary.kt; Item2AcceptanceTest.kt; PhysicsVerificationTest.kt |
| SG-02 | PARTIAL | Secondary.kt; Item2AcceptanceTest.kt; PhysicsVerificationTest.kt |
| SG-03 | PARTIAL | Secondary.kt; Item2AcceptanceTest.kt; PhysicsVerificationTest.kt |
| SG-04 | PARTIAL | Secondary.kt; Item2AcceptanceTest.kt; PhysicsVerificationTest.kt |
| SG-05 | PARTIAL | Secondary.kt; Item2AcceptanceTest.kt; PhysicsVerificationTest.kt |
| SG-06 | PARTIAL | Secondary.kt; Item2AcceptanceTest.kt; PhysicsVerificationTest.kt |
| STM-01 | PARTIAL | Secondary.kt; TurbineGenerator.kt; Item6TurbineTripCouplingAcceptanceTest.kt |
| STM-02 | PARTIAL | Secondary.kt; TurbineGenerator.kt; Item6TurbineTripCouplingAcceptanceTest.kt |
| TUR-01 | PARTIAL | TurbineGenerator.kt; Item6TurbineTripCouplingAcceptanceTest.kt |
| TUR-02 | PARTIAL | TurbineGenerator.kt; Item6TurbineTripCouplingAcceptanceTest.kt |
| TUR-03 | PARTIAL | TurbineGenerator.kt; Item6TurbineTripCouplingAcceptanceTest.kt |
| EL-01 | PARTIAL | TurbineGenerator.kt; ReactorSimulator.kt; ReactorSimulatorTest.kt |
| EL-02 | PARTIAL | TurbineGenerator.kt; ReactorSimulator.kt; ReactorSimulatorTest.kt |
| EL-03 | PARTIAL | TurbineGenerator.kt; ReactorSimulator.kt; ReactorSimulatorTest.kt |
| CND-01 | PARTIAL | Secondary.kt; Item5SaturationEnvelopeAcceptanceTest.kt; Item10FinalValidationTest.kt |
| CND-02 | PARTIAL | Secondary.kt; Item5SaturationEnvelopeAcceptanceTest.kt; Item10FinalValidationTest.kt |
| CND-03 | PARTIAL | Secondary.kt; Item5SaturationEnvelopeAcceptanceTest.kt; Item10FinalValidationTest.kt |
| FW-01 | PARTIAL | TurbineGenerator.kt; ReactorSimulator.kt; Item2AcceptanceTest.kt |
| FW-02 | PARTIAL | TurbineGenerator.kt; ReactorSimulator.kt; Item2AcceptanceTest.kt |
| CTL-01 | PARTIAL | Secondary.kt; SimulationRuntime.kt; ReactorSimulator.kt; Item2AcceptanceTest.kt |
| CTL-02 | NOT_AUDITED | Secondary.kt; SimulationRuntime.kt; ReactorSimulator.kt; Item2AcceptanceTest.kt |
| CTL-03 | PARTIAL | Secondary.kt; SimulationRuntime.kt; ReactorSimulator.kt; Item2AcceptanceTest.kt |
| INS-01 | PARTIAL | InstrumentationProtection.kt; OperatorGlass.kt; Item7OperatorGlassAcceptanceTest.kt |
| INS-02 | PARTIAL | InstrumentationProtection.kt; OperatorGlass.kt; Item7OperatorGlassAcceptanceTest.kt |
| INS-03 | PARTIAL | InstrumentationProtection.kt; OperatorGlass.kt; Item7OperatorGlassAcceptanceTest.kt |
| INS-04 | PARTIAL | InstrumentationProtection.kt; OperatorGlass.kt; Item7OperatorGlassAcceptanceTest.kt |
| DEG-01 | PARTIAL | LongTermModels.kt; Hydraulics.kt; Secondary.kt |
| DEG-02 | PARTIAL | LongTermModels.kt; Hydraulics.kt; Secondary.kt |
| ECO-01 | PARTIAL | LongTermModels.kt; ReactorSimulator.kt |
| ECO-02 | PARTIAL | LongTermModels.kt; ReactorSimulator.kt |
| NUM-01 | PARTIAL | ReactorSimulator.kt; SimulationRuntime.kt; FixedVolumeThermo.kt; CoreThermal.kt; Secondary.kt; LongTermModels.kt; Item10FinalValidationTest.kt |
| NUM-02 | PARTIAL | ReactorSimulator.kt; SimulationRuntime.kt; FixedVolumeThermo.kt; CoreThermal.kt; Secondary.kt; LongTermModels.kt; Item10FinalValidationTest.kt |
| NUM-03 | PARTIAL | ReactorSimulator.kt; SimulationRuntime.kt; FixedVolumeThermo.kt; CoreThermal.kt; Secondary.kt; LongTermModels.kt; Item10FinalValidationTest.kt |
| NUM-04 | PARTIAL | ReactorSimulator.kt; SimulationRuntime.kt; FixedVolumeThermo.kt; CoreThermal.kt; Secondary.kt; LongTermModels.kt; Item10FinalValidationTest.kt |
| NUM-05 | PARTIAL | ReactorSimulator.kt; SimulationRuntime.kt; FixedVolumeThermo.kt; CoreThermal.kt; Secondary.kt; LongTermModels.kt; Item10FinalValidationTest.kt |
| NUM-06 | NOT_AUDITED | ReactorSimulator.kt; SimulationRuntime.kt; FixedVolumeThermo.kt; CoreThermal.kt; Secondary.kt; LongTermModels.kt; Item10FinalValidationTest.kt |
| NUM-07 | PARTIAL | ReactorSimulator.kt; SimulationRuntime.kt; FixedVolumeThermo.kt; CoreThermal.kt; Secondary.kt; LongTermModels.kt; Item10FinalValidationTest.kt |
| NUM-08 | PARTIAL | ReactorSimulator.kt; SimulationRuntime.kt; FixedVolumeThermo.kt; CoreThermal.kt; Secondary.kt; LongTermModels.kt; Item10FinalValidationTest.kt |
| NUM-09 | NOT_AUDITED | ReactorSimulator.kt; SimulationRuntime.kt; FixedVolumeThermo.kt; CoreThermal.kt; Secondary.kt; LongTermModels.kt; Item10FinalValidationTest.kt |
| NUM-10 | MISSING | ReactorSimulator.kt; SimulationRuntime.kt; FixedVolumeThermo.kt; CoreThermal.kt; Secondary.kt; LongTermModels.kt; Item10FinalValidationTest.kt |
| NUM-11 | PARTIAL | ReactorSimulator.kt; SimulationRuntime.kt; FixedVolumeThermo.kt; CoreThermal.kt; Secondary.kt; LongTermModels.kt; Item10FinalValidationTest.kt |
| DAT-01 | PARTIAL | PlantConfig.kt; docs/FIDELITY_LOCK_0_5.md; THIRD_PARTY_NOTICES.md |
| DAT-02 | PARTIAL | PlantConfig.kt; docs/FIDELITY_LOCK_0_5.md; THIRD_PARTY_NOTICES.md |
| DAT-03 | PARTIAL | PlantConfig.kt; docs/FIDELITY_LOCK_0_5.md; THIRD_PARTY_NOTICES.md |
| DAT-04 | NOT_AUDITED | PlantConfig.kt; docs/FIDELITY_LOCK_0_5.md; THIRD_PARTY_NOTICES.md |
| DAT-05 | NOT_AUDITED | PlantConfig.kt; docs/FIDELITY_LOCK_0_5.md; THIRD_PARTY_NOTICES.md |
| DAT-06 | NOT_AUDITED | PlantConfig.kt; docs/FIDELITY_LOCK_0_5.md; THIRD_PARTY_NOTICES.md |
| DAT-07 | PARTIAL | PlantConfig.kt; docs/FIDELITY_LOCK_0_5.md; THIRD_PARTY_NOTICES.md |
| VER-01 | MISSING | All 11 existing test files; .github/workflows/android.yml; docs/FIDELITY_LOCK_0_5.md |
| VER-02 | PARTIAL | All 11 existing test files; .github/workflows/android.yml; docs/FIDELITY_LOCK_0_5.md |
| VER-03 | PARTIAL | All 11 existing test files; .github/workflows/android.yml; docs/FIDELITY_LOCK_0_5.md |
| VER-04 | PARTIAL | All 11 existing test files; .github/workflows/android.yml; docs/FIDELITY_LOCK_0_5.md |
| VER-05 | NOT_AUDITED | All 11 existing test files; .github/workflows/android.yml; docs/FIDELITY_LOCK_0_5.md |
| VER-06 | NOT_AUDITED | All 11 existing test files; .github/workflows/android.yml; docs/FIDELITY_LOCK_0_5.md |
| VER-07 | PARTIAL | All 11 existing test files; .github/workflows/android.yml; docs/FIDELITY_LOCK_0_5.md |
| VER-08 | PARTIAL | All 11 existing test files; .github/workflows/android.yml; docs/FIDELITY_LOCK_0_5.md |
| VER-09 | PARTIAL | All 11 existing test files; .github/workflows/android.yml; docs/FIDELITY_LOCK_0_5.md |
| VER-10 | NOT_AUDITED | All 11 existing test files; .github/workflows/android.yml; docs/FIDELITY_LOCK_0_5.md |
| IOS-01 | MISSING | settings.gradle.kts; app/build.gradle.kts; .github/workflows/android.yml; SimulationRuntime.kt; WaterProperties.kt; FixedVolumeThermo.kt |
| IOS-02 | MISSING | settings.gradle.kts; app/build.gradle.kts; .github/workflows/android.yml; SimulationRuntime.kt; WaterProperties.kt; FixedVolumeThermo.kt |
| IOS-03 | MISSING | settings.gradle.kts; app/build.gradle.kts; .github/workflows/android.yml; SimulationRuntime.kt; WaterProperties.kt; FixedVolumeThermo.kt |
| IOS-04 | MISSING | settings.gradle.kts; app/build.gradle.kts; .github/workflows/android.yml; SimulationRuntime.kt; WaterProperties.kt; FixedVolumeThermo.kt |
| IOS-05 | MISSING | settings.gradle.kts; app/build.gradle.kts; .github/workflows/android.yml; SimulationRuntime.kt; WaterProperties.kt; FixedVolumeThermo.kt |
| IOS-06 | MISSING | settings.gradle.kts; app/build.gradle.kts; .github/workflows/android.yml; SimulationRuntime.kt; WaterProperties.kt; FixedVolumeThermo.kt |

## Category evidence limitations

- **ARC:** Core classes have no Android imports but JVM dependencies remain; Android runtime owns platform clock. No full restart serializer, portable module or portability ADR.
- **BAS:** Engineering-unit fields include MPa, MW and kJ/kg, rather than uniform base SI. Existing aggregate residuals and invalid-state continuation need separate contract review.
- **PRP:** Pinned JVM IF97 2.0.0 and exact-key caches exist; separate phase solvers and flagged continuation are not a complete validated property interface.
- **SRC:** Existing abstract source and history state classes and tests are present. Full equation and independent oracle verification remains open; campaign scope not approved.
- **THM:** Segmented thermal storage and derived indicators exist; isolated analytic fixtures, material validity and energy accounting need evidence.
- **HYD:** Separate loop dynamics and existing operating-point tests; signed-flow/junction contracts and full network closure not established.
- **PMP:** Characteristic and rotor-state implementation present; component energy/domain evidence incomplete.
- **VLV:** Actuator and flow behavior present in subsystem code; generic restriction validation and hysteresis scope remain unresolved.
- **VES:** Existing equilibrium closure, budget and diagnostics; declared saturation-only limits remain. Full transfer and envelope verification required.
- **SG:** Existing wall, inventory, feedwater and outlet model; independent generic reference validation and level abstraction review pending.
- **STM:** Header and turbine interfaces present; paired transfer and generic restriction evidence incomplete.
- **TUR:** Expansion/stages/shaft state present; independent fixture and stage/shaft ledger not established.
- **EL:** Generator/breaker and export state present; energy and fictional grid boundary review remains.
- **CND:** Condenser model exists but documented saturation envelope excursions are not a release-domain pass.
- **FW:** Feedwater and extraction models present; paired transfer and isolated closed-cycle evidence missing.
- **CTL:** Time-integrated feedwater control and command APIs exist; manual/auto transfer and controller persistence not demonstrated.
- **INS:** Dynamic sensors, routing and fictional interlock abstraction exist; independent response, validity and state-machine tests need review.
- **DEG:** Condition influences component parameters; scope, provenance and deterministic persistence evidence incomplete.
- **ECO:** Separate accounting class consumes net output; versioned configuration and integration tests still required.
- **NUM:** Bounded substeps and diagnostics exist; no transactional rollback or restart test established; independent solver, refinement, non-cancelling residual and event evidence incomplete.
- **DAT:** Some provenance records and historical envelope limits exist; complete parameter manifest, held-out data, uncertainty and sensitivity reports not established.
- **VER:** Existing JUnit and Android CI suite is historical evidence only. This audit adds a registry draft, but no full evidence schema, independent run or reviewed fixtures yet.
- **IOS:** No iOS target, harness, device evidence or lifecycle/signing instructions in repository inventory.

## Next work and acceptance

1. Freeze the fictional game envelope and approve applicable requirements before locking numerical thresholds.
2. Establish a machine-readable requirement registry and a checker that rejects duplicate/missing IDs and any unsupported VERIFIED disposition.
3. Review each generic subsystem's exact code, assumptions, unit boundaries, and test oracle; record symbol/line ranges against this pinned baseline.
4. Establish a headless build and minimal synthetic conservation/thermophysical reference fixtures independent of Android and any actual reactor-specific scenarios.
5. Select the portable core architecture after a minimal nonvisual build experiment. Do not begin visuals.
6. Record independent test results with revision, environment and fixture inputs. No physics completion claim until requirements are independently satisfied.

No physics code changed in this audit. The current step is a completed initial triage, not a completed Batch A. Existing features are not zeroed out; verified coverage under the new definition is currently unestablished.
