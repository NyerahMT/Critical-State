import copy
import importlib.util
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("registry_checker", HERE / "check_physics_registry.py")
checker = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(checker)

class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.data = checker.load_json(checker.ROOT / checker.REGISTRY)
        self.spec = (checker.ROOT / checker.SPEC).read_text(encoding="utf-8")

    def check(self, data=None, release=False):
        return checker.validate(checker.ROOT, self.data if data is None else data,
                                self.spec, release, self.data["source_baseline"])

    def test_current_registry(self):
        errors, counts = self.check()
        self.assertEqual([], errors)
        self.assertEqual(len(checker.ROW.findall(self.spec)), sum(counts.values()))

    def test_missing_id(self):
        self.data["requirements"].pop()
        self.assertTrue(self.check()[0])

    def test_duplicate_id(self):
        self.data["requirements"].append(copy.deepcopy(self.data["requirements"][0]))
        self.assertTrue(self.check()[0])

    def test_changed_requirement(self):
        self.data["requirements"][0]["requirement"] = "incorrect"
        self.assertTrue(self.check()[0])

    def test_unsubstantiated_verified(self):
        row = self.data["requirements"][0]
        row.update(status="VERIFIED", applicability="APPLICABLE", owner="test")
        self.assertTrue(self.check()[0])

    def test_unapproved_exclusion(self):
        self.data["requirements"][0].update(status="APPROVED_NOT_APPLICABLE",
                                           applicability="NOT_APPLICABLE")
        self.assertTrue(self.check()[0])

    def test_unsafe_path(self):
        self.data["requirements"][0]["candidate_paths"].append("../outside")
        self.assertTrue(self.check()[0])

    def test_release_currently_blocked(self):
        self.assertTrue(self.check(release=True)[0])

if __name__ == "__main__":
    unittest.main()
