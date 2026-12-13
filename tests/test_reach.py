from pathlib import Path
import unittest

from support import PROBE, WorkspaceTestCase, make_files, run_cli
from reach import find_reach, kind_of


class ReachTests(WorkspaceTestCase):
    def test_lines_are_sorted_into_what_sets_checks_and_defines_the_value(self):
        self.assertEqual(kind_of("Creator.java", "this.status = Status.INACTIVE;", "INACTIVE"), "sets")
        self.assertEqual(kind_of("Admin.java", "facade.updateStatus(id, Status.INACTIVE);", "INACTIVE"), "sets")
        self.assertEqual(kind_of("Repo.java", "ids = repo.findIdsByStatus(Status.INACTIVE);", "INACTIVE"), "checks")
        self.assertEqual(kind_of("Svc.java", "if (c.getStatus() == Status.INACTIVE) {", "INACTIVE"), "checks")
        self.assertEqual(kind_of("Status.java", "INACTIVE,", "INACTIVE"), "defines")
        self.assertEqual(kind_of("application.yml", "  window: 24", "window"), "defines")
        self.assertEqual(kind_of("Category.java", '@Column(name = "window_hours")', "window_hours"), "defines")
        self.assertEqual(kind_of("Log.java", 'log.info("INACTIVE now")', "INACTIVE"), "mentions")
        self.assertEqual(kind_of("Batch.java", "if (retryCount != null) {", "retryCount"), "mentions")
        self.assertEqual(kind_of("a.vue", "form.retry = batch.retryCount ?? 0", "retryCount"), "mentions")
        self.assertEqual(kind_of("Repo.java", "@Query(\"select c from C c where c.status <> 'ACTIVE'\")", "ACTIVE"), "checks")
        self.assertEqual(kind_of("Svc.java", "for (S s : S.values()) if (s == ACTIVE)", "ACTIVE"), "checks")

    def test_rows_are_grouped_by_module_and_a_value_nothing_checks_is_marked(self):
        root = self.root / "project"
        make_files(root, ["back/api/pom.xml", "back/core/pom.xml"], b"<project/>")
        files = [("back/core/src/Creator.java", ["this.status = Status.INACTIVE;", "x = Status.INACTIVE_OLD;"]),
                 ("back/api/src/Admin.java", ["repo.countByStatus(Status.INACTIVE);"]),
                 ("web/pages/a.vue", ["store.updateStatus(id, 'INACTIVE')"]),
                 ("back/core/src/test/CreatorTest.java", ["assert Status.INACTIVE"]),
                 ("docs/notes.md", ["INACTIVE"])]
        report = find_reach(files, ["INACTIVE"], root=root)
        self.assertEqual([(group["area"], group["counts"]) for group in report["areas"]],
                         [("back/core", {"sets": 1}), ("back/api", {"checks": 1}), ("web", {"sets": 1})])
        self.assertEqual((report["checked_in"], report["test_lines"], "never_checked" in report), (["back/api"], 1, False))
        self.assertTrue(find_reach(files[:1], ["INACTIVE"])["never_checked"])

    def test_the_command_reads_the_project(self):
        make_files(self.root, ["src/Svc.java"], b"class Svc {\n  // INACTIVE in a comment\n  if (s == State.INACTIVE) {}\n}\n")
        code, report, error = run_cli(PROBE, "--root", str(self.root), "reach", "INACTIVE")
        self.assertEqual(code, 0, error)
        row, = report["areas"][0]["rows"]
        self.assertEqual((row["path"], row["line"], row["kind"]), ("src/Svc.java", 3, "checks"))
        self.assertIsInstance(report["coverage"]["files_read"], int)


if __name__ == "__main__":
    unittest.main()
