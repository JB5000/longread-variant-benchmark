import unittest

from longread_benchmark.metrics import count_matches, metrics_by_type, summarize


class TestCountMatches(unittest.TestCase):
    def test_perfect_match(self):
        variants = {("chr1", 100, "SNP"), ("chr1", 200, "INDEL")}
        m = count_matches(variants, variants)
        self.assertEqual((m["tp"], m["fp"], m["fn"]), (2, 0, 0))
        self.assertEqual((m["precision"], m["recall"], m["f1"]), (1.0, 1.0, 1.0))

    def test_missed_and_extra(self):
        calls = {("chr1", 100, "SNP"), ("chr1", 999, "SNP")}
        truth = {("chr1", 100, "SNP"), ("chr1", 200, "SNP")}
        m = count_matches(calls, truth)
        self.assertEqual((m["tp"], m["fp"], m["fn"]), (1, 1, 1))
        self.assertAlmostEqual(m["precision"], 0.5)
        self.assertAlmostEqual(m["recall"], 0.5)

    def test_empty_sets_are_zero_not_division_error(self):
        m = count_matches(set(), set())
        self.assertEqual((m["precision"], m["recall"], m["f1"]), (0.0, 0.0, 0.0))


class TestByType(unittest.TestCase):
    def test_types_are_scored_separately(self):
        calls = {"SNP": {("chr1", 100)}, "SV": {("chr1", 500)}}
        truth = {"SNP": {("chr1", 100)}, "SV": {("chr1", 600)}}
        out = metrics_by_type(calls, truth)
        self.assertEqual(out["SNP"]["recall"], 1.0)
        self.assertEqual(out["SV"]["tp"], 0)
        self.assertEqual(out["SV"]["fn"], 1)

    def test_summarize_counts(self):
        calls = {"SNP": {("chr1", 100)}}
        truth = {"SNP": {("chr1", 100)}, "INDEL": {("chr1", 300)}}
        s = summarize(calls, truth)
        self.assertEqual(s["n_calls"], 1)
        self.assertEqual(s["n_truth"], 2)
        self.assertAlmostEqual(s["overall"]["recall"], 0.5)


if __name__ == "__main__":
    unittest.main()
