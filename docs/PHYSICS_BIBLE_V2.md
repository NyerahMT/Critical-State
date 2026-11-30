# Critical State — Physics Bible

**Revision:** 2.0 • 2026-11-30  
**Status:** Controlled implementation baseline; verification and owner approval pending  
**Target:** Native, offline iOS simulation game with a portable, headless physics engine  
**Scope:** Fictional reduced-order commercial thermal power plant with a PWR-inspired heat source; ordinary operation and bounded, fictional component disturbances. Not a real facility model, operator-training system, plant-design tool, regulatory safety analysis, or accident analysis.

## 0. Authority and definition of done

This document supersedes the August 2026 Physics & Engineering Model Bible and Mathematical Models and Physical Basis as the **release requirements**. Their derivations remain background references; where they conflict, this revision controls. The existing [0.5 fidelity lock](FIDELITY_LOCK_0_5.md) is historical evidence, not proof of conformance to this revision.

**Design rule: simplify components, never fake causality.**

"Complete physics" means every mandatory requirement below is implemented and independently verified within the declared game envelope. It does not mean reproducing every phenomenon in a commercial reactor. Do not use the simulation for real-world decisions. Do not add proprietary parameters, actual operating procedures, facility-specific protection settings, or safety-grade accident models. The simulated plant must be fictional and use public or synthetic parameters appropriate to its stated abstraction.

Normative language: SHALL = release requirement; SHOULD = justified recommendation; MAY = optional. Every mandatory requirement has a stable ID. Changing a requirement, its applicability or acceptance limit requires a reviewed document change, not a silent test relaxation.

Release status is not implied by the existence of a requirement. Initial evidence state is **NOT AUDITED** except explicitly identified historical evidence. No percentage in this document represents implemented code.

## 1. Architecture and causal contract

```text
versioned fictional plant definition / commands / external boundaries
                         |
                         v
property services <-> physical component states <-> conservative connections
                         |
              numerical clock / integrator
                         |
       +-----------------+-------------------+
       |                 |                   |
  observations     diagnostics / ledger   snapshot / replay
       |                 |                   |
 future iOS UI      headless test CLI       test fixtures
```

Energy travels through source, solid thermal storage, coolant, heat exchangers, secondary fluid, turbine shaft, generator, cooling sink and external electrical boundary. The control layer alters actuator commands; it must not assign physical outputs. The UI receives immutable observations and sends timestamped commands. Real-time and accelerated simulation consume the same model and clock.

| ID | Mandatory requirement | Evidence |
|---|---|---|
| ARC-01 | Headless core has no UI, rendering, wall-clock, network or platform lifecycle dependency. | Headless build and deterministic run |
| ARC-02 | One canonical implementation per physical responsibility; legacy or alternate implementations are explicitly test-only. | Source inventory and dependency graph |
| ARC-03 | Typed boundary contract separates commands, true state, measurements, derived outputs, and model-validity diagnostics. | API and integration test |
| ARC-04 | Each component declares owned state, ports, units, equations, parameters, validity domain, initialization and tests. | Model registry and review |
| ARC-05 | Simulation time is controlled by the engine; command ordering and event handling are reproducible. | Replay test |
| ARC-06 | No hidden direct mappings between player commands and physical outputs; all energy and material sources and sinks are accounted for. | Trace audit and mutation tests |
| ARC-07 | Save/restore includes all physical and controller history, time, random state and model version; incompatible snapshots fail explicitly. | Round-trip/restart tests |
| ARC-08 | Existing Kotlin code is audited before choosing reuse, Kotlin Multiplatform, or a portable C/C++ core. One authoritative solver across targets. | Architecture decision record (ADR), portability spike |

## 2. Physical and mathematical conventions

Use SI internally: seconds, kilograms, meters, pascals absolute, kelvin, joules, watts, radians, kg/s. Explicit conversions at the UI/data boundary. Absolute and gauge pressure, Celsius and kelvin, mass and volume flow, power and energy, specific and extensive quantities are not interchangeable.

For ordinary fixed control volumes, conservation basis:

$$
\frac{dm}{dt}=\sum_j \dot m_j+\dot m_{external}
$$

$$
\frac{dU}{dt}=\sum_j \dot m_j h_{up,j}+\dot Q-\dot W_s+\dot E_{external}
$$

Here $U=mu$ is internal energy, signed flows are positive into the component, $h_{up}$ is the donor-side specific enthalpy, heat is positive into the volume and shaft work is positive out. Moving boundaries, kinetic/elevation energy and rotational storage require consistent treatment if included. Do not count boundary flow work twice. For a connection between A and B the integrated mass and energy transfers must be equal and opposite; directional selection must remain consistent at zero and reverse flow.

Solid thermal storage: $dE_s/dt=\sum \dot Q_{in}-\sum \dot Q_{out}$, with $E_s(T)$ and temperature-dependent heat capacity where justified. A thermal conductance exchanges $\dot Q=G(T_a-T_b)$, $G\ge0$, with equal and opposite accounting. Mechanical storage: $E_{rot}=J\omega^2/2$; shaft power is torque times angular speed. The source module's generated and stored energy terms must be separated to avoid double counting delayed release.

| ID | Mandatory requirement | Evidence |
|---|---|---|
| BAS-01 | All state fields and parameters have units, sign, meaning and valid range; use double precision by default. | Schema lint and dimensional review |
| BAS-02 | Every internal mass, energy and work exchange uses a shared signed transfer or algebraically identical paired terms. | Closed-component and coupled ledger tests |
| BAS-03 | Flow reversal selects donor properties; near-zero flow is well-defined and does not create a discontinuity or divide-by-zero. | Zero/reverse-flow test fixtures |
| BAS-04 | Document excluded storage/work terms and bound their significance for intended game use; no untracked compensating source. | Energy-boundary review |
| BAS-05 | Positive physical inventories and admissible thermodynamic states are preserved; no silent clamping, NaN replacement, state reset, or negative mass. | Invariant and invalid-state tests |
| BAS-06 | Distinguish mathematical domain, component-model domain, and supported gameplay envelope; errors report which was exceeded. | Domain policy and negative tests |

## 3. Property service (PRP)

Public baseline: IAPWS-IF97 for ordinary water/steam, supplemented by IAPWS viscosity and conductivity formulations [R1–R3]. Select and pin an implementation (CoolProp IF97 is a candidate [R4]); verify actual supported input pairs, transport ranges and license. No assumption that a library provides every inverse flash directly.

Required state contract: pressure, temperature, density, specific volume, internal energy, enthalpy, entropy, phase classification, and applicable heat capacities and transport properties. Quality is defined only for a physical two-phase mixture; do not display a fake quality for single-phase states. Specific enthalpy and internal energy obey $h=u+pv$. In a saturated equilibrium mixture, $v=(1-x)v_f+xv_g$ and $u=(1-x)u_f+xu_g$; total stored mass and energy are independent conserved quantities. This is an equilibrium approximation, not a two-fluid model.

| ID | Mandatory requirement | Evidence |
|---|---|---|
| PRP-01 | Validated property wrapper for pressure/temperature, pressure/enthalpy, and the inverse state pairs actually used by the engine. | Published property checks and round trips |
| PRP-02 | Supported compressed-liquid, equilibrium-mixture and superheated-vapor states are classified correctly. Handle singular/unsupported boundary states explicitly; no saturation clipping. | Phase and boundary matrix |
| PRP-03 | Fixed-volume storage closure uses consistent mass, energy and geometric volume; property recovery either converges within tolerance or rejects the trial step. | State reconstruction tests |
| PRP-04 | Viscosity and thermal conductivity follow documented applicable public formulations; phase-dependent quantities are not invented or extended outside range. | Transport reference checks |
| PRP-05 | Property errors are structured, include attempted input pair and domain; no silent extrapolation or fallback to arbitrary constants. | Invalid-input tests |
| PRP-06 | Caching, interpolation or lookup tables, if used, preserve declared error limits and phase classification; optimized and reference paths agree. | Grid and boundary comparisons |
| PRP-07 | Pin library revision, property reference version, licensing, precision, and platform build settings. | Dependency manifest |

## 4. Source and solid thermal model (SRC / THM)

The fictional source uses the existing reduced-order delayed-state heat-generation architecture; the original mathematical background defines its point-model state structure. Keep the model generic, use fictional coefficients and reference fixtures, and do not infer real plant behavior, operating guidance or spatial-core capability from it. This section governs correctness of simulation bookkeeping and abstraction, not facility-specific kinetics or safety analysis.

The source model shall separate instantaneous generation, delayed stored-energy release, feedback state and actuator state. Equilibrium must satisfy the entire source-state residual, including any additive source. An isolated homogeneous reference fixture and an additive-source equilibrium fixture are different cases; do not claim both are stationary using incompatible assumptions. Thermal nodes receive the generated energy through explicitly documented partitions.

| ID | Mandatory requirement | Evidence |
|---|---|---|
| SRC-01 | Preserve the existing abstract prompt/delayed source states and finite actuator response; no direct command-to-power mapping. | State/equation/code trace and analytic synthetic fixtures |
| SRC-02 | Source initialization solves all equilibrium residuals consistently; source-free and source-present cases are verified separately. | Equilibrium fixtures |
| SRC-03 | Distinguish feedback mechanisms and their validity ranges; avoid overlapping temperature/density contributions or inconsistent reference states. | Feedback dependency and sign review |
| SRC-04 | Existing slow history/poison states and delayed heat groups have explicit units, initial histories and numerical test evidence. | Synthetic equilibrium and history tests |
| SRC-05 | Delayed energy storage and release are reconciled with source energy accounting; no double-counting. | Source energy ledger |
| SRC-06 | Reduced source shape and peak-factor outputs carry explicit approximation labels; no claim of spatial flux, resolved hot channels or predictive safety margins. | Output semantics review |
| SRC-07 | Long-term depletion/burnup is not a v1 requirement; if exposed, label it a fictional campaign state rather than a validated physical prediction. | Scope check |
| THM-01 | Represent solid and coolant thermal storage separately, including the existing fuel/cladding abstraction. | Isolated calorimetry fixture |
| THM-02 | Document geometric and material assumptions; thermal resistance, heat capacity and conductance are finite and nonnegative in the intended domain. | Parameter and dimensional checks |
| THM-03 | Each axial segment accounts for its local heat input, stored energy and transport consistently; spatial resolution is configurable/tested where practical. | Segment ledger and refinement |
| THM-04 | Heat-transfer correlations carry geometry, phase, flow regime and applicable ranges; use a clearly labeled reduced model where appropriate. | Correlation record and reference checks |
| THM-05 | Derived thermal indicators use the property service and actual modeled states; unavailable indicators are omitted or marked unavailable. | Derived-output tests |

## 5. Primary fluid circuit and machinery (HYD / PMP / VLV)

The game uses a reduced hydraulic network, not a full multi-dimensional or two-fluid system code. Each loop's stored fluid and signed transport must have an identifiable state and conservation boundary. A representative momentum abstraction is inertance times signed flow derivative equal to driving pressure minus resistive and elevation contributions. All pressure terms must use one sign convention. Resistance dissipates, never spontaneously creates mechanical energy.

| ID | Mandatory requirement | Evidence |
|---|---|---|
| HYD-01 | Retain separate loop flow states; document inventory ownership, mixing volumes, transport and the network closure. | Topology/port inventory |
| HYD-02 | Friction and minor losses oppose signed flow and use consistent properties; handle zero and reverse flow without singularity. | Passive pipe fixtures |
| HYD-03 | Gravitational/elevation terms and density variation are consistent with the declared abstraction; no hidden circulation command. | Generic thermosiphon fixture |
| HYD-04 | Mixing and split junctions conserve mass and energy; transport delay/storage is not double-counted. | Network conservation fixture |
| HYD-05 | Pressure, temperature, inventory and flow states are mutually consistent; any reduced pressure/inventory approximation is explicit and tested. | Closure audit |
| PMP-01 | Pump head and mechanical power are driven by a bounded generic characteristic and rotor state, not a fixed flow assignment. | Generic pump/loop operating-point test |
| PMP-02 | Rotor inertia, drive torque, drag and electrical demand are accounted for consistently; zero speed and unsupported reverse regimes are explicit. | Rotor-energy and boundary tests |
| PMP-03 | Generic off-design validity limits are declared; detailed cavitation or reverse-quadrant performance is excluded unless independently justified. | Domain test |
| VLV-01 | Liquid restrictions use signed pressure-flow behavior, finite travel/rate limits and appropriate fluid properties. | Valve characteristic fixture |
| VLV-02 | Vapor restrictions use an applicable compressible formulation or documented bounded approximation, not incompressible liquid behavior. | Generic gas restriction fixture |
| VLV-03 | Leakage, stiction and saturation are explicit modeled effects, with separate actuator command and actual state. | Actuator hysteresis/limit fixture |

## 6. Pressurizer-inspired inventory vessel and steam generation (VES / SG)

All storage vessels use documented mass/energy/volume closure. Current 0.5 saturation-only closure is **not** a sufficient general operating-envelope guarantee. Establish the intended game state domain first. Either implement a compatible state formulation within that domain or explicitly exclude unsupported states from gameplay; a numerical envelope fault is not a physical accident or game failure. Avoid plant-specific protection or emergency-procedure modeling.

| ID | Mandatory requirement | Evidence |
|---|---|---|
| VES-01 | Inventory vessel owns mass, internal energy and geometry; pressure and phase inventory are recovered consistently. | Property reconstruction fixture |
| VES-02 | All heat and signed mass transfers, including any leak/drain permitted by the abstract model, carry energy consistently. | Open-vessel ledger |
| VES-03 | Level represents the documented geometry/phase abstraction; measurement dynamics are separate. | Level/state comparison |
| VES-04 | Inventory exchange with the primary network is conservative; a reduced inventory budget is acceptable only when labeled, bounded and verified. | Coupled budget test |
| VES-05 | Do not assume equilibrium closure captures non-equilibrium behavior; any additional domain support is a documented design decision, not hidden extrapolation. | Domain matrix |
| SG-01 | Independent heat exchanger channels retain primary storage and tube-wall thermal inertia. | Isolated heat exchanger test |
| SG-02 | Secondary inventory has conservative mass/energy balances with feed, vapor export and any modeled drains. | Secondary ledger |
| SG-03 | Vapor production emerges from energy/state evolution rather than an imposed heat-to-flow percentage. | Heat/flow perturbation fixture |
| SG-04 | Separate geometric inventory, mixture-level approximation and measured level; validate shrink/swell claims against applicable generic data or qualify as qualitative. | Level response review |
| SG-05 | Outlet moisture, separation and blowdown assumptions are explicit; do not claim multi-zone/two-fluid fidelity if the actual model is lumped. | State and scope review |
| SG-06 | Component heat transfer degrades via physical parameter changes, not direct efficiency or power-score adjustments. | Conductance mutation test |

## 7. Steam path, shaft, electrical boundary and cooling (STM / TUR / EL / CND / FW)

Steam system storage and flow connect thermal power to mechanical and electrical power. Use generic power-cycle models rather than real station operating procedures. For a turbine, the fluid enthalpy decrease, shaft work, and losses must reconcile. For the shaft, mechanical input minus electrical load and losses changes stored rotational energy. Electrical export cannot exceed accounted mechanical input plus storage release. Generic condenser heat rejection is a transfer to an explicit environmental sink.

| ID | Mandatory requirement | Evidence |
|---|---|---|
| STM-01 | Main steam header owns inventory and energy; branches exchange consistent mass and enthalpy. | Header ledger |
| STM-02 | Admission, bypass or isolation components, if present, have documented bounded flow and actuator laws. | Generic valve-network tests |
| TUR-01 | Expansion model uses thermodynamically consistent inlet/outlet states and bounded efficiency; document valid pressure/flow domain. | Independent generic expansion fixture |
| TUR-02 | Stages, moisture/reheat simplifications and extraction streams are explicit; each modeled stream appears in the mass/energy ledger. | Stage topology and ledger |
| TUR-03 | Shaft inertia, mechanical losses and torque/power relationship are consistent, including near-zero speed. | Shaft acceleration/energy fixture |
| EL-01 | Generator conversion, breaker state and grid abstraction are separate from turbine heat conversion. | Generic electrical boundary test |
| EL-02 | Grid coupling does not create energy or imply detailed electromagnetic/transmission modeling; any synchronization behavior is fictional and documented. | Energy and state-transition fixtures |
| EL-03 | Gross, auxiliary and net power are derived from the same ledger; cumulative electrical energy integrates actual net export. | Accounting test |
| CND-01 | Condenser inventory, heat rejection and phase-state recovery are physically and numerically consistent in the supported envelope. | Generic condensing-volume fixture |
| CND-02 | Cooling boundary temperature/flow and heat transfer determine sink behavior; any non-condensable contribution is explicitly modeled or excluded. | Cooling-boundary sensitivity fixture |
| CND-03 | Condensate/hotwell inventory is not counted twice in combined storage or transfers; pressure floor cannot silently create/destroy energy. | Boundary and conservation tests |
| FW-01 | Feedwater inventory, pump/valve flow, energy and any modeled heating are conservative across components. | Closed secondary-cycle fixture |
| FW-02 | Extraction heating and return flows, where modeled, reconcile turbine and feedwater energy; no free heat. | Extraction ledger |

## 8. Controls, observation, condition and economics

These features operate on the same physical model. No gameplay feature changes a physical law without an explicit model revision. Fictional protection logic may constrain the game; it is not representative of plant safety systems or operating guidance.

| ID | Mandatory requirement | Evidence |
|---|---|---|
| CTL-01 | Actuator dynamics and control laws run on simulation time; integrators, saturation, rate limits, anti-windup and mode transitions are explicit. | Generic step and saturation fixtures |
| CTL-02 | Automatic and manual modes have deterministic transfer semantics; controller state is persisted. | Mode/replay tests |
| CTL-03 | Separate controller target, command, actual actuator state and process response; controllers cannot directly set physical outputs. | Causal interface review |
| INS-01 | Measurements derive from true state through explicitly defined dynamic response, units, bounds and optional reproducible noise/bias. | Sensor step and seed tests |
| INS-02 | UI and control consumers receive the appropriate measurement channel; diagnostics use true state. Missing/invalid measurements are not fabricated. | Routing and fault tests |
| INS-03 | Indicator/gauge animation is presentation only; physical measurement dynamics remain inside the engine. | API and replay tests |
| INS-04 | Generic interlocks, delay, voting and latching if present are deterministic and clearly fictional; no actual station settings or procedures. | State-machine fixtures |
| DEG-01 | Degradation, if part of v1 gameplay, changes bounded modeled properties (e.g. conductance, resistance, mechanical loss). | Monotonic parameter effect fixture |
| DEG-02 | Wear, repair and stochastic events have explicit units/time basis and seeded replay; uncalibrated lifetime predictions are not presented as engineering facts. | Replay and parameter tests |
| ECO-01 | Economic ledger consumes integrated net energy and versioned fictional prices/costs. Finance or scoring cannot feed back as undocumented physical coefficients. | Accounting fixtures |
| ECO-02 | Economic and maintenance modules are separable from physics acceptance; omitted gameplay systems are explicitly recorded, not counted as missing thermodynamics. | Dependency review |

## 9. Numerical solution and state lifecycle (NUM)

A single render-driven explicit step is not acceptable. Stiff and slow states must use suitable integration methods. A reference integrator (e.g. a suitable SUNDIALS method [R8]) is an independent numerical oracle, not automatic validation of the physical model. Use absolute plus relative tolerances; relative-only error is meaningless near zero.

For comparisons define:

$$
e_i=\frac{|y_i-y_i^{ref}|}{a_i+r_i\max(|y_i^{ref}|,s_i)}
$$

where $a_i$ has the units of $y_i$, $r_i$ is dimensionless, and $s_i$ is a documented physical scale. Pass requires $e_i\le1$ for each mandatory observable, or a separately documented metric justified before testing. Do not choose the scales after seeing failures.

For a discrete conservation ledger, integrate transfers with the same accepted-step quadrature used by the solver; cumulative residual is stored change minus net integrated boundary transfers. Report signed residual, max absolute residual, normalized residual and cumulative absolute per-step residual so cancellation cannot hide errors. Exclude explicitly modeled sinks only by adding them to the ledger, not by subtracting unexplained drift.

| ID | Mandatory requirement | Evidence |
|---|---|---|
| NUM-01 | Separate simulation clock, internal solver steps, controller sampling, logging and presentation cadence. | Clock tests |
| NUM-02 | Each state group has justified integrator, error scale and valid step range; stiff-state handling verified against an independent solver on synthetic fixtures. | Method record and reference comparisons |
| NUM-03 | Coupling error is measured; one-pass splitting is accepted only when refinement demonstrates adequate accuracy. | Coupling refinement results |
| NUM-04 | Consistent initialization solves coupled residuals; initialization failure is explicit. No post-init target forcing. | Initialization fixtures |
| NUM-05 | Accepted states meet finite-value and physical invariants; rejected steps roll back all state, events, controller integrals and random advances. | Fault-injection tests |
| NUM-06 | Boundary discontinuities and discrete events have deterministic ordering and documented localization accuracy. | Event-time tests |
| NUM-07 | Time acceleration changes the amount of simulated time advanced, not physical law or accepted accuracy. | 1x/10x/60x same-time comparison |
| NUM-08 | No unreported numerical corrections; diagnostic records identify invalid state, module, time, attempted input and correction/rejection. | Diagnostic tests |
| NUM-09 | Repeated identical runs on a fixed build produce identical event sequences and state outputs; cross-platform floating-point parity is tolerance-based. | Replay/parity artifacts |
| NUM-10 | Checkpoint/restart reproduces continuation including delayed history, controls, ledger and external boundary schedule. | Split-run equivalence |
| NUM-11 | All long runs report step counts, rejected steps, error metrics, invalid-property calls, and ledger residuals; logs are machine-readable. | CI artifact schema |

## 10. Reference definition and parameter provenance (DAT)

Use a fictional parameterized configuration, not a digital twin. Public benchmark references inform model classes and orders of magnitude only where applicable. BEAVRS is a reactor-physics benchmark, not an integrated power-plant transient validation dataset [R9]. Do not transfer credibility from one subsystem to an unrelated one.

Every consequential parameter record shall contain:

```yaml
id: example.component.conductance
value: null                # unresolved values may not pass a release gate
unit: W/K
classification: estimated  # reference_defined | benchmark_derived | calibrated | estimated | synthetic
source_id: null
source_revision: null
source_locator: null
reference_condition: null
valid_range: null
uncertainty_or_limitation: null
calibration_dataset: null
independent_validation_dataset: null
owner: null
```

| ID | Mandatory requirement | Evidence |
|---|---|---|
| DAT-01 | Versioned data definition is separate from governing code; every nontrivial parameter is traceable and unit-tagged. | Manifest coverage check |
| DAT-02 | Synthetic, estimated and calibrated values are explicitly labeled; no claim of real facility equivalence. | Provenance lint |
| DAT-03 | Record each model's supported domain and limitations; unsupported commands/states are handled explicitly at the game boundary. | Envelope manifest and domain tests |
| DAT-04 | Calibration and independent evaluation use separate datasets/fixtures where practical; disclose when not possible. | Evidence registry |
| DAT-05 | Physical uncertainty, parameter uncertainty, numerical error and reference uncertainty are reported separately. | Uncertainty review |
| DAT-06 | Influential parameter sensitivities are examined for generic fixtures and documented; no false precision. | Sensitivity report |
| DAT-07 | Source references are pinned with exact edition/section/test data and licensing before adoption; public availability does not imply validation. | Source manifest |

## 11. Verification and acceptance contract (VER)

The following numbers are **proposed internal software quality gates**, not nuclear industry tolerances or real equipment performance limits. They define numerical fidelity relative to synthetic fixtures/reference solvers, not real plant accuracy. Freeze the fixture set, physical scales, per-observable tolerances and validity envelopes before running the release suite. Tighten when evidence supports it; any relaxation requires documented approval and re-review.

| Gate | Proposed minimum acceptance |
|---|---|
| Requirements coverage | 100% of applicable mandatory IDs have code/definition pointers and passing evidence. Zero unapproved exclusions. |
| Property checks | All applicable published reference check points match the documented source precision or library reference tolerance; inverse round trips use a predeclared per-property budget. |
| Synthetic analytic fixtures | Normalized error <= 1 using default r = 1e-4 and a = 1e-8 times a documented nonzero characteristic scale, unless the fixture prospectively specifies a justified different budget. |
| Independent solver fixtures | Default r = 1e-3 and a = 1e-7 times characteristic scale; reference solver error budget at least ten times tighter than production comparison where practical. |
| Coupled refinement | Compare nominal, half and quarter internal step sizes or successively tighter adaptive tolerances; default r = 5e-3 and a = 1e-6 times characteristic scale for declared continuous observables. Require agreement of the finest pair; event comparisons have a separate predeclared time budget. |
| Closed-system ledger | For isolated conservative fixtures, cumulative absolute residual / declared transferred-or-stored scale <= 1e-6; also record signed residual and a fixture-specific absolute bound. |
| Whole-system ledger | For integrated game fixtures, cumulative absolute residual / declared boundary-throughput-or-storage scale <= 1e-3; also require fixture-specific absolute bound and separate component ledgers. Scale must be fixed in advance, not inflated by unrelated energy throughput. |
| Numerical validity | Zero NaN/Inf, unreported corrections, accepted invalid-property states, or accepted invariant failures in supported fixtures. Expected rejection tests must report the correct error. |
| Determinism | Same-build replay: exact state/event match with fixed configuration and seed. Cross-platform: normalized parity error <= 1 with default r = 1e-6, a = 1e-8 times characteristic scale; separate event ordering check. |
| Acceleration equivalence | 1x, 10x and 60x agree at equal simulated times within the cross-platform parity budget on identical command scripts; zero hidden step-policy changes. |
| Persistence | Save/restore continuation agrees with uninterrupted same-build run; no missing histories or ledger discontinuities. |
| Endurance | At least one 24 simulated-hour nominal fictional run with no accepted invalid states; include bounded variations, separate long-duration economic/condition tests if included. |
| Performance | Headless iOS device test sustains >=1 simulated second per wall second for baseline, with margin and thermal/memory measurements; 10x/60x are separate feature gates, not assumed guaranteed. |
| Release evidence | All mandatory tests pass from a clean checkout on CI, report exact commit/config/dependency versions, and retain machine-readable artifacts. |

Numbers above are defaults, not a substitute for per-fixture validation. A legitimate absolute tolerance is essential near zero; uncertainty in physical data must not be disguised as numerical error. A passing synthetic fixture is verification, not empirical validation.

| ID | Mandatory requirement | Evidence |
|---|---|---|
| VER-01 | Build a machine-readable requirement registry with status, owner, source pointer, test IDs, evidence and approved disposition. | Registry lint |
| VER-02 | Each component has unit, boundary, conservation and invalid-input cases as applicable. | Test inventory |
| VER-03 | Test independent reference calculations and solver refinement, not only regression against previous outputs. | Oracle evidence |
| VER-04 | Whole-system fixture suite covers nominal hold, bounded fictional load/cooling changes, component isolation/recovery within supported domain, restart/replay and extended runtime. | Integration artifacts |
| VER-05 | External physical comparison is scoped to the actual component/model and data applicability; qualitative evidence is labeled qualitative. | Validation report |
| VER-06 | Explicit per-scenario inputs, duration, expected outputs, tolerances, scales and validity policy are committed before evidence generation. | Fixture manifests |
| VER-07 | Expected-failure tests assert structured rejection; unsupported scenarios cannot be counted as physically validated. | Negative test results |
| VER-08 | Tests assert conservation, physical invariants, domain limits and event sequencing throughout trajectories, not only final values. | Time-series report |
| VER-09 | CI fails on any mandatory failure, missing evidence or skipped mandatory test; known issues stay open. | CI policy |
| VER-10 | Independent reviewer or separate verification pass reconciles equations, code, test oracle and evidence before physics lock. | Review record |

### Required fixture families

| Fixture family | Modules | Observable evidence |
|---|---|---|
| Official thermophysical reference states / inverse round trips | PRP | Reference errors, phase, domain and inverse consistency |
| Abstract source analytic/synthetic histories | SRC | State residuals, reference trajectory error, energy ledger |
| Isolated solid thermal mass / two-node exchange | THM | Analytic temperature and total stored energy |
| Passive pipes / junctions / generic pump loop | HYD, PMP, VLV | Flow direction, pressure relation, ledger, shaft energy |
| Generic sealed and open storage vessels | VES | Mass/energy/volume closure and explicit domain behavior |
| Generic counterflow exchanger and boiling inventory | SG | Heat balance, storage, outlet states and level semantics |
| Generic steam header / expansion / rotating shaft | STM, TUR | Flow accounting, fluid/shaft energy and event ordering |
| Fictional generator/load and cooling sink | EL, CND, FW | Electrical export, heat rejection, return inventory |
| Controller saturation and sensor response | CTL, INS | Step response, command bounds, time/replay consistency |
| Parameter changes and accounting | DEG, ECO | Physical effect and integrated energy/accounting |
| Integrated fictional power-cycle trajectories | All applicable | Whole-system conservation, convergence, domain, replay |
| Headless/mobile parity and endurance | ARC, NUM, IOS | Identical scenario/version, parity errors, timing and memory |

### Status vocabulary and progress

Allowed states: NOT_AUDITED, MISSING, PARTIAL, IMPLEMENTED_UNVERIFIED, VERIFIED, FAILED, APPROVED_NOT_APPLICABLE. A requirement is VERIFIED only when all applicable checks pass on the target revision. APPROVED_NOT_APPLICABLE requires a written rationale and owner approval; it is not a loophole for failed tests.

Report three different numbers: audit coverage = audited applicable IDs / applicable IDs; implementation coverage = implemented applicable IDs / applicable IDs; verified coverage = verified applicable IDs / applicable IDs. Do not average these into a misleading overall project percentage. Show denominator, commit SHA and evidence date. A release requires verified coverage = 100%, zero failures and zero unresolved applicability decisions.

## 12. Native iOS gate (IOS)

iOS is the intended product platform, not a reason to rewrite validated physics arbitrarily. SwiftUI is a reasonable presentation choice; Apple/Swift supports mixed Swift/C++ projects [R10], but the language and packaging decision remains open until a spike verifies the existing engine's portability.

| ID | Mandatory requirement | Evidence |
|---|---|---|
| IOS-01 | Portable solver builds for headless CI and native arm64 iOS from the same canonical physics sources or a tested shared compiled module. | Reproducible build artifacts |
| IOS-02 | Minimal nonvisual iOS harness runs the same fixture definitions and exports diagnostics without network access. | Device run |
| IOS-03 | Validate simulator/device parity, precision, serialization, event timing and threading; simulation never depends on UI frame rate. | Parity and concurrency tests |
| IOS-04 | Measure baseline real-time factor, memory footprint, CPU usage and sustained thermal behavior on named physical hardware; set supported-device policy from evidence. | Device performance report |
| IOS-05 | Lifecycle pause/resume, interrupt and save behavior maintain coherent simulation time and state. | Lifecycle tests |
| IOS-06 | Build and signing instructions, dependency licenses and release artifact policy are documented. App Store approval is not a physics completion gate. | Release checklist |

Visual development is blocked until sections 1–11 are verified for the declared v1 scope and the headless core is reproducible. A minimal nonvisual mobile harness is permitted earlier solely for portability/performance discovery. The iOS presentation may then be developed without changing physics laws. Final product release additionally requires IOS gates and separate UI/gameplay acceptance.

## 13. Explicit exclusions and scope control

Excluded from v1: real-facility replication, actual operating procedures, detailed safety/protection settings, predictive accident or severe-accident simulation, spatial core transport/depletion, validated CHF/DNBR, full two-fluid multi-dimensional thermal hydraulics, mechanistic radiation/material damage, detailed cavitation/reverse-quadrant maps without applicable evidence, detailed electromagnetic grid simulation, proprietary equipment curves, and claims of real-world component lifetime. No fictitious outputs may be presented as validated versions of excluded models.

Optional higher-fidelity features from the original bible (detailed burnup, advanced boiling models, detailed fatigue, severe abnormal-physics modules) are not mandatory and require a new scope decision. The game may model bounded generic component changes only within explicitly supported domains. A model-validity failure is not a simulated physical failure.

## 14. Reconciliation with legacy specifications

| Original Physics Bible chapters | Revision 2 home | Disposition |
|---|---|---|
| 1–2 | BAS, PRP | Retain units/properties; strengthen inverse closure and domain policy |
| 3–11 | SRC | Preserve existing reduced-order abstraction; correct equilibrium assumptions and source/energy bookkeeping; defer detailed burnup |
| 12–14 | THM | Retain thermal storage and indicators; no unvalidated safety-margin output |
| 15–21 | HYD, PMP | Retain loop dynamics, generic pump characteristics; explicit boundaries and off-design limits |
| 22–24 | VES, SG | Retain conservative storage/heat transfer; require domain and level semantics |
| 25–28 | VLV, STM, TUR | Retain restriction/expansion/shaft physics; explicit stream and energy accounting |
| 29–32 | EL, CND, FW | Retain electrical boundary and cooling/feedwater storage; separate gross/net and losses |
| 33–35 | CTL, INS | Retain control and measurement dynamics; fictional interlocks only |
| 36–38 | DEG, ECO | Separate gameplay abstractions from validated physical models |
| 39 | Section 13 | Exclude detailed accident modules; no plant-specific scenarios |
| 40–42 | NUM, ARC | Strengthen numerical error, state lifecycle and reproducibility |
| 43–46 | VER, DAT, Section 13 | Replace milestone optimism with measurable gates and applicability review |
| 47–49 | References, development plan | Preserve source provenance and causal principle |

The expanded August Model Theory's sections on units/conservation, properties, source states, solid thermal behavior, primary network, valves, heat exchangers, power cycle, controls, instrumentation, degradation, numerical methods, parameter records, traceability and V&V map to the same respective IDs. Historical formula/parameter choices are not automatically normative; code audit must explicitly adopt, replace, or exclude them with justification.

## 15. Existing evidence and known open findings

From the 0.5 fidelity-lock report, not independently rerun in this revision:

- Nominal design hold and accelerated holds are documented; existing source, primary and secondary systems are substantially developed.
- Saturation-only vessel closures report out-of-envelope states on some trajectories. Gap: PRP-02/03, VES-05, CND-01, DAT-03.
- The reduced inventory budget explicitly is not a surge-line momentum model. Gap: VES-04 requires traceability/verification, not necessarily replacement.
- A one-step coupling lag is acknowledged. Gap: NUM-03 requires independent convergence evidence, not an automatic rewrite.
- Estimated peak-factor indicator is correctly distinguished from a resolved hot channel. SRC-06 is consistent with this direction but still requires code/test evidence.
- The historical report lists signed mass/energy residuals. BAS-02/04 and VER require per-component and non-cancelling ledger evidence.
- Current language and runtime are Kotlin-oriented. ARC-08 and IOS-01 require a portability assessment before choosing a migration path.

Do not mark these requirements VERIFIED on the strength of documentation alone. Unknown current source coverage and independent executable test results are explicit blockers to declaring a physics lock.

## 16. Implementation batches and change control

| Batch | Deliverable | Exit gate |
|---|---|---|
| A | Audit current code against every ID; model inventory, parameter inventory, scope/envelope decisions, frozen fixture manifest | 100% audit coverage; all unknowns assigned |
| B | Property, connection and ledger foundations | BAS/PRP fixtures pass |
| C | Existing source/solid model completeness within fictional scope | SRC/THM fixtures pass |
| D | Hydraulic network, machines, restrictions, vessel and heat exchangers | HYD/PMP/VLV/VES/SG fixtures pass |
| E | Steam/power/cooling/feedwater chain | STM/TUR/EL/CND/FW fixtures pass |
| F | Controls, measurement and applicable condition/economic modules | CTL/INS/DEG/ECO fixtures pass |
| G | Independent numerical and integrated verification | ARC/DAT/NUM/VER verified; 100% applicable physics IDs verified |
| H | Native iOS harness, architecture selection and device evidence | IOS verified; baseline offline real time demonstrated |
| I | Presentation and gameplay | Separate product acceptance; no unreviewed physics changes |

For each change record: requirement IDs, source/equation revision, parameter changes, model validity changes, tests and before/after evidence. Preserve old regression fixtures; do not tune against the held-out reference. No change to numerical thresholds, model envelope, or fidelity claims without explicit change record.

## 17. Reference register

These sources are a public engineering basis for the stated model classes and verification process, not proof of Critical State implementation or real-plant predictive validity. Specific equation/fixture source locators must be recorded during Batch A. Links checked 2026-11-30.

- R1 — IAPWS R7-97(2012), Industrial Formulation 1997 for ordinary water and steam: https://iapws.org/technical-guidance/release/IF97-Rev
- R2 — IAPWS R12-08, ordinary-water viscosity: https://iapws.org/technical-guidance/release/viscosity
- R3 — IAPWS R15-11, ordinary-water thermal conductivity: https://iapws.org/technical-guidance/release/ThCond
- R4 — CoolProp IF97 backend documentation: https://coolprop.org/fluid_properties/IF97.html (candidate library; pin actual dependency version before use).
- R5 — Modelica Standard Library 4.0.0, fluid connector/stream semantics: https://doc.modelica.org/Modelica%204.0.0/Resources/helpWSM/Modelica/Modelica.Fluid.UsersGuide.ComponentDefinition.FluidConnectors.html
- R6 — ThermoPower, dynamic thermal power plant models: https://build.openmodelica.org/Documentation/ThermoPower.html (independent architecture/reference candidate; check specific model revision).
- R7 — U.S. DOE Fundamentals Handbook, Thermodynamics, Heat Transfer and Fluid Flow, DOE-HDBK-1012/1-92: https://www.energy.gov/ehss/articles/doe-hdbk-10121-92 (general physical principles).
- R8 — SUNDIALS CVODE 7.5.0, error control and solver usage: https://sundials.readthedocs.io/en/v7.5.0/cvode/Usage/index.html
- R9 — MIT BEAVRS benchmark repository: https://github.com/mit-crpg/BEAVRS (scope distinction only; not a complete plant validation source).
- R10 — Swift C++ interoperability: https://www.swift.org/documentation/cxx-interop/ (candidate integration route).
- R11 — NASA-STD-7009B, Standard for Models and Simulations: https://standards.nasa.gov/standard/nasa/nasa-std-7009 (credibility framework adapted to software game; no compliance claim).
- R12 — NASA-HDBK-7009, modeling and simulation implementation guide: https://standards.nasa.gov/standard/NASA/NASA-HDBK-7009
- H1 — NYERAH Reactor Simulator — Physics & Engineering Model Bible, August 2026, original project archive.
- H2 — NYERAH Reactor Simulator — Mathematical Models and Physical Basis, Rev 0.1, 27 August 2026, original project archive.
- H3 — Critical State 0.5.0 Fidelity Lock: [historical project report](FIDELITY_LOCK_0_5.md).

## 18. Approval and unresolved decisions

This is the proposed controlled baseline, not a certification or completed source audit. Owner review is needed for the exact v1 game envelope, inclusion of optional gameplay condition/economic features, acceptance tolerances and supported iOS device policy. The numerical gates above are proposed project decisions, not externally mandated limits. Batch A must produce exact equation-to-code mappings and fixture manifests; the governing reference choices and parameter sources must be confirmed before implementation acceptance. The original documents remain archived; this revision deliberately does not carry forward their optional real-plant-specific extensions.

**Physics lock cannot be claimed until the evidence says it is complete.**
