import tempfile
import unittest
from pathlib import Path

from longread_benchmark.io import read_variant_tsv


class TestReadVariantTsv(unittest.TestCase):
    def write(self, text):
        tmp = tempfile.NamedTemporaryFile("w", suffix=".tsv", delete=False)
        tmp.write(text)
        tmp.close()
        self.addCleanup(lambda: Path(tmp.name).unlink(missing_ok=True))
        return tmp.name

    def test_reads_by_type_and_normalises_case(self):
        path = self.write("chrom\tpos\ttype\tid\nchr1\t100\tsnp\ta\nchr1\t200\tINDEL\tb\n")
        out = read_variant_tsv(path)
        self.assertEqual(out["SNP"], {("chr1", 100)})
        self.assertEqual(out["INDEL"], {("chr1", 200)})

    def test_missing_column_is_an_error(self):
        path = self.write("chrom\tpos\nchr1\t100\n")
        with self.assertRaises(ValueError):
            read_variant_tsv(path)

    def test_non_integer_pos_is_an_error(self):
        path = self.write("chrom\tpos\ttype\nchr1\tabc\tSNP\n")
        with self.assertRaises(ValueError):
            read_variant_tsv(path)


class TestRegionFilter(unittest.TestCase):
    def write(self, text):
        tmp = tempfile.NamedTemporaryFile("w", suffix=".tsv", delete=False)
        tmp.write(text)
        tmp.close()
        self.addCleanup(lambda: Path(tmp.name).unlink(missing_ok=True))
        return tmp.name

    def test_region_filter_keeps_only_matching_rows(self):
        path = self.write(
            "chrom\tpos\ttype\tregion\n"
            "chr1\t100\tSNP\tcore\n"
            "chr1\t200\tSNP\tdifficult\n"
            "chr1\t300\tINDEL\tcore\n"
        )
        out = read_variant_tsv(path, region="core")
        self.assertEqual(out, {"SNP": {("chr1", 100)}, "INDEL": {("chr1", 300)}})

    def test_region_filter_without_region_column_is_an_error(self):
        path = self.write("chrom\tpos\ttype\nchr1\t100\tSNP\n")
        with self.assertRaises(ValueError):
            read_variant_tsv(path, region="core")


if __name__ == "__main__":
    unittest.main()
