import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SKILL = Path(__file__).resolve().parents[1] / "skills" / "hun-engineering-loop"
STAMP = SKILL / "scripts" / "input_stamp.py"


class InputStampTests(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name)
        self.source = self.root / "format_id.py"
        self.source.write_text("return str(value)\n", encoding="utf-8")
        self.fixture = self.root / "sample data.txt"
        self.fixture.write_bytes(b"0\x00\xff")
        self.inputs = [self.source.name, self.fixture.name]

    def run_stamp(self, *args, code=0):
        result = subprocess.run(
            [sys.executable, "-B", str(STAMP), *args],
            cwd=self.root,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(result.returncode, code, result.stderr)
        self.assertNotIn(str(self.root), result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result.stdout.strip()

    def test_order_duplicates_and_unrelated_work_do_not_invalidate_inputs(self):
        stamp = self.run_stamp(*self.inputs)
        self.assertTrue(stamp)
        (self.root / "notes.md").write_text("unrelated", encoding="utf-8")
        self.run_stamp("--expect", stamp, self.fixture.name, "./format_id.py", self.source.name)
        self.assertEqual(self.run_stamp(*self.inputs), stamp)
        self.assertEqual(set(self.root.iterdir()), {self.source, self.fixture, self.root / "notes.md"})

    def test_same_size_edit_with_restored_mtime_invalidates_only_dependent_checks(self):
        combined = self.run_stamp(*self.inputs)
        separate = self.run_stamp(self.fixture.name)
        before = self.source.stat()
        self.source.write_text("return int(value)\n", encoding="utf-8")
        os.utime(self.source, ns=(before.st_atime_ns, before.st_mtime_ns))
        self.assertEqual(before.st_size, self.source.stat().st_size)
        self.run_stamp("--expect", combined, *self.inputs, code=1)
        self.run_stamp("--expect", separate, self.fixture.name)

    def test_equal_bytes_under_a_different_name_change_the_stamp(self):
        stamp = self.run_stamp(*self.inputs)
        moved = self.fixture.rename(self.root / "renamed")
        self.run_stamp("--expect", stamp, self.source.name, moved.name, code=1)

    def test_changed_fixture_and_removed_input_cannot_reuse_the_result(self):
        stamp = self.run_stamp(*self.inputs)
        self.fixture.write_bytes(b"0\x00\xfe")
        self.run_stamp("--expect", stamp, *self.inputs, code=1)
        self.run_stamp("--expect", stamp, self.source.name, code=1)
        self.fixture.unlink()
        self.assertEqual(self.run_stamp("--expect", stamp, *self.inputs, code=2), "")

    @unittest.skipUnless(os.name == "posix", "POSIX executable bits")
    def test_executable_bit_affects_a_script_check(self):
        stamp = self.run_stamp(*self.inputs)
        self.source.chmod(self.source.stat().st_mode | 0o100)
        self.run_stamp("--expect", stamp, *self.inputs, code=1)

    @unittest.skipUnless(os.name == "posix", "POSIX symlinks")
    def test_file_and_parent_symlinks_are_not_followed(self):
        (self.root / "alias").symlink_to(self.fixture)
        (self.root / "indirect").symlink_to(self.root, target_is_directory=True)
        for name in ("alias", "indirect/format_id.py"):
            with self.subTest(name=name):
                self.assertEqual(self.run_stamp(name, code=2), "")

    def test_unknown_or_incomplete_inputs_never_produce_a_stamp(self):
        for args in [
            (), (".",), ("absent",), (str(self.source),),
            ("../" + self.root.name + "/format_id.py",),
            ("--expect", "broken", *self.inputs),
        ]:
            with self.subTest(args=args):
                self.assertEqual(self.run_stamp(*args, code=2), "")


if __name__ == "__main__":
    unittest.main()
