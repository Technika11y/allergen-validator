import os
import unittest

from allergen.sarif import artifact_uri, to_sarif

F = {"rule": "undeclared-allergen", "severity": "error", "message": "soy sauce contains wheat — not declared"}
INPUT = "dish.json"


class SarifTests(unittest.TestCase):
    def test_envelope(self):
        s = to_sarif([F], INPUT)
        self.assertEqual(s["version"], "2.1.0")
        self.assertEqual(s["runs"][0]["tool"]["driver"]["name"], "allergen-validator")

    def test_levels(self):
        fs = [dict(F, severity=x, rule=x) for x in ("error", "warn", "info")]
        self.assertEqual([r["level"] for r in to_sarif(fs, INPUT)["runs"][0]["results"]],
                         ["error", "warning", "note"])

    def test_rules_declared_once_and_artifact_is_the_input(self):
        s = to_sarif([F, F], INPUT)
        self.assertEqual(len(s["runs"][0]["tool"]["driver"]["rules"]), 1)
        loc = s["runs"][0]["results"][0]["locations"][0]["physicalLocation"]["artifactLocation"]
        self.assertEqual(loc, {"uri": INPUT, "uriBaseId": "%SRCROOT%"})

    def test_empty_findings_is_still_a_valid_run(self):
        self.assertEqual(to_sarif([], INPUT)["runs"][0]["results"], [])

    def test_deterministic(self):
        self.assertEqual(to_sarif([F], INPUT), to_sarif([dict(F)], INPUT))

    def test_the_dish_file_is_the_location(self):
        r = to_sarif([F], INPUT)["runs"][0]["results"][0]
        self.assertNotIn("logicalLocations", r["locations"][0])
        self.assertEqual(r["message"]["text"], F["message"])

    def test_distinct_findings_get_distinct_fingerprints(self):
        b = dict(F, message="peanut oil contains peanuts — not declared")
        rs = to_sarif([F, b], INPUT)["runs"][0]["results"]
        self.assertNotEqual(rs[0]["partialFingerprints"], rs[1]["partialFingerprints"])


class ArtifactUri(unittest.TestCase):
    def test_absolute_paths_never_leak(self):
        inside = os.path.join(os.getcwd(), "examples", "my file.json")
        self.assertEqual(artifact_uri(inside), "examples/my%20file.json")
        self.assertEqual(artifact_uri("/Users/someone/secret/inv.json"), "inv.json")
        self.assertFalse(artifact_uri("../../x.json").startswith(".."))

    def test_running_from_the_filesystem_root_never_leaks_the_path(self):
        here = os.getcwd()
        try:
            os.chdir("/")
            self.assertEqual(artifact_uri("/Users/someone/repo/inv.json"), "inv.json")
        finally:
            os.chdir(here)

    def test_github_workspace_is_the_base(self):
        from unittest import mock
        with mock.patch.dict(os.environ, {"GITHUB_WORKSPACE": "/work/repo"}):
            self.assertEqual(artifact_uri("/work/repo/data/inv.json"), "data/inv.json")


if __name__ == "__main__":
    unittest.main()
