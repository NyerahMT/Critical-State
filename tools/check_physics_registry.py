#!/usr/bin/env python3
"""Validate the specification registry. Structural checks are not physical validation."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = "docs/physics_requirements_v2.json"
SPEC = "docs/PHYSICS_BIBLE_V2.md"
ROW = re.compile(r"^\| ([A-Z]+-\d{2}) \| (.+?) \| (.+?) \|$", re.M)
SHA = re.compile(r"[0-9a-f]{40}")
DIGEST = re.compile(r"[0-9a-f]{64}")
STATES = {"NOT_AUDITED", "MISSING", "PARTIAL", "IMPLEMENTED_UNVERIFIED",
          "VERIFIED", "FAILED", "APPROVED_NOT_APPLICABLE"}

def unique_object(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError(f"duplicate JSON key: {key}")
        out[key] = value
    return out

def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)

def nonblank(x):
    return isinstance(x, str) and bool(x.strip())

def local_file(root, path):
    if not nonblank(path):
        return None
    p = (root / path).resolve()
    if Path(path).is_absolute() or not p.is_relative_to(root.resolve()) or not p.is_file():
        return None
    return p

def validate(root, data, specification, release=False, target_revision=None):
    errors = []
    rows = ROW.findall(specification)
    spec = {i: (r, e) for i, r, e in rows}
    if not rows or len(rows) != len(spec):
        errors.append("specification has no requirements or duplicate IDs")
    if data.get("schema_version") != 1 or data.get("specification") != SPEC:
        errors.append("unsupported registry schema or specification")
    if not SHA.fullmatch(str(data.get("source_baseline", ""))):
        errors.append("invalid source baseline")
    entries = data.get("requirements")
    if not isinstance(entries, list):
        return errors + ["requirements must be a list"], {}
    seen = set()
    counts = Counter()
    for row in entries:
        if not isinstance(row, dict):
            errors.append("requirement is not an object")
            continue
        i = row.get("id")
        def fail(msg):
            errors.append(f"{i}: {msg}")
        if not isinstance(i, str):
            fail("invalid ID")
            continue
        if i in seen:
            fail("duplicate ID")
        seen.add(i)
        if spec.get(i) != (row.get("requirement"), row.get("required_evidence")):
            fail("requirement text or evidence contract differs from bible")
        status = row.get("status")
        app = row.get("applicability")
        if not isinstance(status, str) or status not in STATES:
            fail("unknown status")
            continue
        counts[status] += 1
        if app not in ("PENDING", "APPLICABLE", "NOT_APPLICABLE"):
            fail("invalid applicability")
        for key in ("candidate_paths", "observations", "trace", "fixtures", "evidence"):
            if not isinstance(row.get(key), list):
                fail(f"{key} must be a list")
        if any(not isinstance(row.get(k), list) for k in
               ("candidate_paths", "observations", "trace", "fixtures", "evidence")):
            continue
        for p in row["candidate_paths"]:
            if local_file(root, p) is None:
                fail(f"missing or unsafe candidate path: {p}")
        for p in row["observations"] + row["trace"]:
            if not isinstance(p, dict):
                fail("invalid source pointer")
                continue
            f = local_file(root, p.get("path"))
            start, end = p.get("start_line"), p.get("end_line")
            if f is None or type(start) is not int or type(end) is not int or not 1 <= start <= end:
                fail(f"invalid source pointer: {p}")
            elif end > len(f.read_text(encoding="utf-8").splitlines()):
                fail(f"source pointer extends beyond file: {p}")
        approval = row.get("approval")
        if status == "APPROVED_NOT_APPLICABLE":
            if app != "NOT_APPLICABLE" or not isinstance(approval, dict) or not all(
                nonblank(approval.get(k)) for k in ("reviewer", "rationale", "date", "decision_ref")
            ):
                fail("exclusion lacks explicit approval")
        elif app == "NOT_APPLICABLE":
            fail("not-applicable status requires approved exclusion")
        if status in ("IMPLEMENTED_UNVERIFIED", "VERIFIED") and not row["trace"]:
            fail("implementation claim lacks exact source trace")
        if status == "VERIFIED":
            if app != "APPLICABLE" or not nonblank(row.get("owner")):
                fail("verification requires an owner and approved applicability")
            fixtures = row["fixtures"]
            if not fixtures or not all(nonblank(x) for x in fixtures) or len(set(fixtures)) != len(fixtures):
                fail("verified requirement needs unique fixture IDs")
                fixtures = []
            passing = set()
            for ev in row["evidence"]:
                if not isinstance(ev, dict):
                    fail("invalid evidence entry")
                    continue
                p = local_file(root, ev.get("artifact"))
                sha = str(ev.get("sha256", ""))
                if p is None or not DIGEST.fullmatch(sha) or hashlib.sha256(p.read_bytes()).hexdigest() != sha:
                    fail("evidence artifact missing or digest mismatch")
                    continue
                if ev.get("result") != "PASS" or not SHA.fullmatch(str(ev.get("revision", ""))) or not nonblank(ev.get("reviewer")):
                    fail("evidence lacks passing result, revision, or reviewer")
                    continue
                try:
                    report = load_json(p)
                except (ValueError, OSError):
                    fail("evidence artifact is not valid JSON")
                    continue
                if not isinstance(report, dict) or any(report.get(k) != ev.get(k) for k in ("fixture_id", "revision", "result")):
                    fail("evidence report disagrees with registry")
                    continue
                if not nonblank(ev.get("fixture_id")) or ev["fixture_id"] not in fixtures:
                    fail("evidence fixture not registered")
                    continue
                if release and ev.get("revision") != target_revision:
                    fail("stale evidence for release revision")
                    continue
                passing.add(ev["fixture_id"])
            if set(fixtures) - passing:
                fail("not all registered fixtures have passing evidence")
        if release and status not in ("VERIFIED", "APPROVED_NOT_APPLICABLE"):
            fail("release requires verified or explicitly excluded requirement")
    missing = sorted(set(spec) - seen)
    extra = sorted(seen - set(spec))
    if missing or extra:
        errors.append(f"ID coverage mismatch: missing={missing}, extra={extra}")
    if release:
        scope = data.get("scope_approval")
        if not isinstance(scope, dict) or not all(nonblank(scope.get(k)) for k in ("reviewer", "date", "decision_ref")):
            errors.append("release requires recorded scope approval")
        if not SHA.fullmatch(str(target_revision or "")):
            errors.append("release requires explicit target revision SHA")
    return errors, dict(sorted(counts.items()))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", action="store_true", help="reject all incomplete requirements")
    parser.add_argument("--target-revision", help="audited source commit SHA for release evidence")
    args = parser.parse_args()
    try:
        data = load_json(ROOT / REGISTRY)
        errors, counts = validate(ROOT, data, (ROOT / SPEC).read_text(encoding="utf-8"),
                                  args.release, args.target_revision)
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        errors, counts = [str(exc)], {}
    print(json.dumps({"mode": "release" if args.release else "registry",
                      "counts": counts, "errors": errors,
                      "result": "FAIL" if errors else "PASS"}, indent=2))
    return 1 if errors else 0

if __name__ == "__main__":
    sys.exit(main())
