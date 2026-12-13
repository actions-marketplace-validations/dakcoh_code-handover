"""`check --strict` must not pass when it could not look at what it was pointed at."""

import json
import subprocess
import sys
import unittest

from support import PROBE, WRITER, WorkspaceTestCase, run_cli
from build_web_orders_handover import build
import handover

CANCEL = "details/flows/cancel.md"


class StrictCheckTests(WorkspaceTestCase):
    def setUp(self):
        super().setUp()
        self.source, self.out = build(self.root / "build")

    def check(self, output=None, root=None, *flags):
        return run_cli(WRITER, "--output", str(output or self.out), "check", "--root", str(root or self.source),
                       "--strict", *flags)

    def record(self, note):
        return self.out / note.rsplit("/", 1)[0] / ".code-handover" / (note.rsplit("/", 1)[-1] + ".json")

    def test_a_clean_handover_passes(self):
        code, report, _ = self.check()
        self.assertEqual((code, report["strict_failures"], report["unchanged_claims"]), (0, [], 4))

    def test_a_wrong_docs_folder_fails_instead_of_checking_nothing(self):
        code, report, _ = self.check(self.out.parent / "typo")
        self.assertEqual(code, 1)
        self.assertEqual(report["note_issues"], {"index.md": "missing"})
        self.assertIn("no tracked claims were checked; check --output and --root", report["strict_failures"])

    def test_a_wrong_source_root_fails_instead_of_skipping_every_note(self):
        code, report, _ = self.check(None, self.source.parent)
        self.assertEqual(code, 1)
        self.assertEqual(report["note_issues"][CANCEL], "different_source_root")
        self.assertIn(f"{CANCEL}: different_source_root", report["strict_failures"])

    def test_without_strict_the_same_problems_are_reported_but_do_not_fail(self):
        code, report, _ = run_cli(WRITER, "--output", str(self.out.parent / "typo"), "check", "--root",
                                  str(self.source))
        self.assertEqual((code, report["note_issues"]), (0, {"index.md": "missing"}))
        self.assertNotIn("strict_failures", report)

    def test_hand_edited_notes_keep_their_claims_checked(self):
        for note in ("index.md", CANCEL):
            path = self.out / note
            path.write_text(path.read_text(encoding="utf-8") + "\n사람이 고친 문장\n", encoding="utf-8")
        code, report, _ = self.check()
        self.assertEqual((code, report["unchanged_claims"]), (0, 4))
        self.assertEqual(report["note_issues"], {"index.md": "edited", CANCEL: "edited"})
        controller = self.source / "mvc/OrderController.java"
        controller.write_text(controller.read_text(encoding="utf-8").replace(
            "if (service.cancel(id))", "if (!service.cancel(id))"), encoding="utf-8")
        code, report, _ = self.check()
        self.assertEqual(code, 1)
        self.assertEqual([item["claim"] for item in report["review"]], ["실패하면 409"])

    def test_a_record_with_a_merge_conflict_is_named_and_fails_strict(self):
        self.record(CANCEL).write_text("<<<<<<< HEAD\n{}\n", encoding="utf-8")
        code, report, _ = self.check()
        self.assertEqual(code, 1)
        self.assertEqual(report["note_issues"][CANCEL], "invalid_record")
        self.assertIn("Unreadable evidence record", report["record_errors"][CANCEL])
        self.assertIn("cancel.md.json", report["record_errors"][CANCEL])

    def test_a_record_of_the_wrong_shape_is_refused_not_crashed_on(self):
        path = self.record(CANCEL)
        records = json.loads(path.read_text(encoding="utf-8"))
        for record in records.values():
            for spans in record["claims"].values():
                spans[0]["line"] = "15"
        path.write_text(json.dumps(records), encoding="utf-8")
        code, report, _ = self.check()
        self.assertEqual((code, report["note_issues"][CANCEL]), (1, "invalid_record"))

    def test_github_format_explains_a_check_that_saw_nothing(self):
        done = subprocess.run([sys.executable, "-B", str(WRITER), "--output", str(self.out.parent / "typo"), "check",
                               "--root", str(self.source), "--strict", "--format", "github"], capture_output=True)
        lines = done.stdout.decode("utf-8").splitlines()
        self.assertEqual(done.returncode, 1)
        self.assertIn("::error::No tracked handover claims were checked; check the docs and root inputs.", lines)
        self.assertTrue([line for line in lines if line.startswith("::warning file=")
                         and "Handover note index.md was not checked: missing" in line])

    def test_lines_that_only_moved_are_a_notice_and_do_not_fail(self):
        for path in self.source.rglob("*.*"):
            if path.suffix in {".java", ".jsx", ".mjs"}:
                path.write_text("// added above\n" + path.read_text(encoding="utf-8"), encoding="utf-8")
        code, report, _ = self.check()
        self.assertEqual((code, report["strict_failures"], report["unchanged_claims"], report["review"]),
                         (0, [], 0, []))
        self.assertEqual(len(report["moved"]), 4)
        done = subprocess.run([sys.executable, "-B", str(WRITER), "--output", str(self.out), "check", "--root",
                               str(self.source), "--strict", "--format", "github"], capture_output=True)
        lines = [line for line in done.stdout.decode("utf-8").splitlines() if line.startswith("::")]
        self.assertEqual(done.returncode, 0)
        self.assertEqual(len(lines), 2)
        self.assertIn("mvc/OrderController.java:15 is now line 16", lines[0])
        # The other files of the cited folders changed too, and no note cites them.
        self.assertIn("Files beside cited ones changed and no note cites them: jpa/Order.java (changed)", lines[1])
        self.assertTrue(all(line.startswith("::notice file=") for line in lines))

    def test_a_moved_citation_is_renumbered_only_when_its_file_is_certain(self):
        moves = [("a/Foo.java", 37, 40)]
        self.assertEqual(handover.renumber("`Foo.java:37-39`", moves, {"a/Foo.java"}), ("`Foo.java:40-42`", 1))
        self.assertEqual(handover.renumber("`Foo.java:37`", moves, {"a/Foo.java", "b/Foo.java"}), ("`Foo.java:37`", 0))
        self.assertEqual(handover.renumber("`a/…/Foo.java:37`", [("a/x/Foo.java", 37, 40)], {"a/x/Foo.java"})[1], 1)
        self.assertIn("\\!\\[x\\](u)", handover.summary_markdown({"review": [{"note": "n", "claim": "![x](u)", "evidence": []}],
                                                               "moved": [], "note_issues": {}}))

    def test_the_summary_counts_first_and_escapes_text_from_the_notes(self):
        summary = handover.summary_markdown({
            "review": [{"note": "a.md", "claim": "x | y\n<b>", "evidence": [{"path": "A.java", "line": 3, "status": "changed"}]}],
            "moved": [], "changed_elsewhere": [], "uncited_changes": [{"path": "B.java", "status": "added"}],
            "note_issues": {"c.md": "missing"}})
        self.assertIn("| Statements to reread | 1 |", summary)
        self.assertIn("| a.md | x \\| y &lt;b> | A.java:3 (changed) |", summary)
        self.assertIn("| B.java | added |", summary)
        self.assertIn("- c.md: missing", summary)
        self.assertIn("refresh --root", summary)
        path = self.root / "summary.md"
        done = subprocess.run([sys.executable, "-B", str(WRITER), "--output", str(self.out), "check", "--root",
                               str(self.source), "--summary", str(path)], capture_output=True)
        self.assertEqual(done.returncode, 0)
        self.assertTrue(path.read_text(encoding="utf-8").startswith("## Handover drift"))

    def test_a_real_change_still_fails_when_other_lines_only_moved(self):
        for name, old in (("mvc/OrderController.java", "service.cancel(id)"), ("jpa/JpaCancellation.java", None)):
            path = self.source / name
            text = path.read_text(encoding="utf-8")
            path.write_text("// added above\n" + (text.replace(old, "!" + old) if old else text), encoding="utf-8")
        code, report, _ = self.check()
        self.assertEqual((code, [item["claim"] for item in report["review"]]), (1, ["실패하면 409"]))
        self.assertEqual([item["claim"] for item in report["moved"]], ["JPA 구현이 이벤트를 발행한다"])

    def test_evidence_records_are_not_searched_as_source(self):
        code, report, _ = run_cli(PROBE, "--root", str(self.source), "search", "sha256", ".")
        self.assertEqual((code, report["matches"]), (0, []))
        self.assertFalse([name for name in report["coverage"]["files_read"] if ".code-handover" in name])


if __name__ == "__main__":
    unittest.main()
