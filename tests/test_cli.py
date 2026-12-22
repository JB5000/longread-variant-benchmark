import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class TestCli(unittest.TestCase):
    def run_cli(self, calls_text, truth_text):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__("shutil").rmtree(tmp, ignore_errors=True))
        (tmp / "calls.tsv").write_text(calls_text)
        (tmp / "truth.tsv").write_text(truth_text)
        env = dict(os.environ)
        src = str(Path(__file__).resolve().parents[1] / "src")
        env["PYTHONPATH"] = src + os.pathsep + env.get("PYTHONPATH", "")
        return subprocess.run(
            [sys.executable, "-m", "longread_benchmark",
             "--calls", str(tmp / "calls.tsv"), "--truth", str(tmp / "truth.tsv")],
            capture_output=True, text=True, env=env, timeout=30,
        )

    def test_end_to_end_json_summary(self):
        calls = "chrom\tpos\ttype\nchr1\t100\tSNP\nchr1\t200\tSNP\n"
        truth = "chrom\tpos\ttype\nchr1\t100\tSNP\nchr1\t300\tSNP\n"
        res = self.run_cli(calls, truth)
        self.assertEqual(res.returncode, 0, res.stderr)
        out = json.loads(res.stdout)
        self.assertEqual(out["overall"]["tp"], 1)
        self.assertEqual(out["overall"]["fp"], 1)
        self.assertEqual(out["overall"]["fn"], 1)
        self.assertEqual(out["by_type"]["SNP"]["recall"], 0.5)

    def test_bad_input_exits_nonzero_with_error(self):
        res = self.run_cli("chrom\tpos\nchr1\t100\n", "chrom\tpos\ttype\nchr1\t100\tSNP\n")
        self.assertEqual(res.returncode, 2)
        self.assertIn("missing required column", res.stderr)


    def test_region_filter_and_details(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__("shutil").rmtree(tmp, ignore_errors=True))
        (tmp / "calls.tsv").write_text(
            "chrom\tpos\ttype\tregion\nchr1\t100\tSNP\tcore\nchr1\t200\tSNP\tdifficult\n"
        )
        (tmp / "truth.tsv").write_text(
            "chrom\tpos\ttype\tregion\nchr1\t100\tSNP\tcore\nchr1\t300\tSNP\tcore\n"
        )
        env = dict(os.environ)
        src = str(Path(__file__).resolve().parents[1] / "src")
        env["PYTHONPATH"] = src + os.pathsep + env.get("PYTHONPATH", "")
        res = subprocess.run(
            [sys.executable, "-m", "longread_benchmark",
             "--calls", str(tmp / "calls.tsv"), "--truth", str(tmp / "truth.tsv"),
             "--region", "core", "--details"],
            capture_output=True, text=True, env=env, timeout=30,
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        out = json.loads(res.stdout)
        self.assertEqual(out["n_calls"], 1)
        self.assertEqual(out["false_positives"], [])
        self.assertEqual(out["missed"], [["chr1", 300, "SNP"]])


def _run_module(args):
    env = dict(os.environ)
    src = str(Path(__file__).resolve().parents[1] / "src")
    env["PYTHONPATH"] = src + os.pathsep + env.get("PYTHONPATH", "")
    return subprocess.run(
        [sys.executable, "-m", "longread_benchmark", *args],
        capture_output=True, text=True, env=env, timeout=30,
    )


class TestCliArgs(unittest.TestCase):
    def test_help_lists_all_flags(self):
        res = _run_module(["--help"])
        self.assertEqual(res.returncode, 0, res.stderr)
        for flag in ("--calls", "--truth", "--region", "--details"):
            self.assertIn(flag, res.stdout)

    def test_missing_truth_argument_exits_two(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__("shutil").rmtree(tmp, ignore_errors=True))
        (tmp / "calls.tsv").write_text("chrom\tpos\ttype\nchr1\t100\tSNP\n")
        res = _run_module(["--calls", str(tmp / "calls.tsv")])
        self.assertEqual(res.returncode, 2)
        self.assertIn("--truth", res.stderr)


class TestCliDetailsEmptyAndMissingFile(unittest.TestCase):
    def test_details_on_perfect_match_are_empty_lists(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__("shutil").rmtree(tmp, ignore_errors=True))
        text = "chrom\tpos\ttype\nchr1\t100\tSNP\nchr1\t200\tINDEL\n"
        (tmp / "calls.tsv").write_text(text)
        (tmp / "truth.tsv").write_text(text)
        res = _run_module([
            "--calls", str(tmp / "calls.tsv"),
            "--truth", str(tmp / "truth.tsv"),
            "--details",
        ])
        self.assertEqual(res.returncode, 0, res.stderr)
        out = json.loads(res.stdout)
        self.assertEqual(out["false_positives"], [])
        self.assertEqual(out["missed"], [])

    def test_missing_calls_file_exits_two_with_error(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__("shutil").rmtree(tmp, ignore_errors=True))
        (tmp / "truth.tsv").write_text("chrom\tpos\ttype\nchr1\t100\tSNP\n")
        res = _run_module([
            "--calls", str(tmp / "nao_existe.tsv"),
            "--truth", str(tmp / "truth.tsv"),
        ])
        self.assertEqual(res.returncode, 2)
        self.assertTrue(res.stderr.startswith("error:"), res.stderr)


if __name__ == "__main__":
    unittest.main()
