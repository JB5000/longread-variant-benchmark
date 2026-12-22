import unittest

from longread_benchmark.metrics import _prf, count_matches, metrics_by_type, summarize


class PrfEdgeTests(unittest.TestCase):
    def test_zero_denominators_are_zero_not_division_errors(self) -> None:
        self.assertEqual(
            _prf(0, 3, 0),
            {"tp": 0, "fp": 3, "fn": 0, "precision": 0.0, "recall": 0.0, "f1": 0.0},
        )
        only_missed = _prf(0, 0, 5)
        self.assertEqual(only_missed["precision"], 0.0)
        self.assertEqual(only_missed["recall"], 0.0)
        self.assertEqual(only_missed["f1"], 0.0)

    def test_count_matches_disjoint_sets(self) -> None:
        result = count_matches({("chr1", 10)}, {("chr1", 20)})
        self.assertEqual((result["tp"], result["fp"], result["fn"]), (0, 1, 1))


class TypeUnionTests(unittest.TestCase):
    def test_type_only_in_calls_and_only_in_truth(self) -> None:
        calls = {"SNV": {("chr1", 10)}, "INDEL": {("chr1", 30)}}
        truth = {"SNV": {("chr1", 10)}, "SV": {("chr2", 99)}}

        result = metrics_by_type(calls, truth)

        self.assertEqual(sorted(result), ["INDEL", "SNV", "SV"])
        self.assertEqual(result["INDEL"]["fp"], 1)
        self.assertEqual(result["INDEL"]["precision"], 0.0)
        self.assertEqual(result["SV"]["fn"], 1)
        self.assertEqual(result["SV"]["recall"], 0.0)

    def test_summarize_flattens_types_for_overall_counts(self) -> None:
        calls = {"SNV": {("chr1", 10)}, "INDEL": {("chr1", 10)}}
        truth = {"SNV": {("chr1", 10)}}

        summary = summarize(calls, truth)

        # Overall identity is (chrom, pos) only, so the same variant
        # listed under two types counts once overall.
        self.assertEqual(summary["n_calls"], 1)
        self.assertEqual(summary["n_truth"], 1)
        self.assertEqual(summary["overall"]["tp"], 1)
        self.assertEqual(summary["by_type"]["INDEL"]["fp"], 1)


class EmptySummarizeTests(unittest.TestCase):
    def test_summarize_of_empty_inputs_is_all_zero(self) -> None:
        summary = summarize({}, {})
        self.assertEqual(summary["n_calls"], 0)
        self.assertEqual(summary["n_truth"], 0)
        self.assertEqual(summary["by_type"], {})
        self.assertEqual(
            summary["overall"],
            {"tp": 0, "fp": 0, "fn": 0, "precision": 0.0, "recall": 0.0, "f1": 0.0},
        )
        self.assertEqual(metrics_by_type({}, {}), {})


if __name__ == "__main__":
    unittest.main()
