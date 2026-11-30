# Revision 2 requirement registry

The [bible](PHYSICS_BIBLE_V2.md) remains normative. The JSON registry is a machine-readable index, initialized from [Batch A triage](PHYSICS_V2_BATCH_A_TRIAGE.md), not an independent audit.

Run from a clean checkout:

```sh
python tools/check_physics_registry.py
python -m unittest discover -s tools -p test_physics_registry.py -v
python tools/check_physics_registry.py --release --target-revision <audited-source-commit-sha>
```

Normal validation checks registry structure, exact requirement/evidence wording, complete unique IDs, existing candidate files and line pointers, and evidence prerequisites. Release mode is deliberately blocked until the scope and every requirement are approved or verified. A PASS from normal mode does **not** mean the physics works.

Candidate paths are leads, not verified implementation traces. Observations are initial source-level findings; trace entries require exact file/line ranges and review. Every verified requirement needs an owner, applicable scope, unique fixture IDs, and reviewed passing JSON evidence tied to the audited source revision. Evidence records include fixture_id, revision, result, reviewer, artifact (repository-relative path), and sha256; artifact JSON repeats fixture_id, revision and result. The checker validates consistency and integrity, not authenticity or scientific validity. Review remains mandatory. Exclusions require reviewer, rationale, date and decision_ref. Record scope approval before release.

The independent registry workflow performs documentation checks only and does not publish packages. Existing Android CI is unchanged and may still run/publish on pushes to main. No solver or UI files changed.

Initial state: 113 IDs indexed, 87 PARTIAL, 10 MISSING, 16 NOT_AUDITED, zero VERIFIED; all applicability decisions pending. No exact equation-level audit or independent runtime verification is claimed.
