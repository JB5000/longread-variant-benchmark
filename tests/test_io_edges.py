import tempfile
import unittest
from pathlib import Path

from longread_benchmark.io import read_variant_tsv


def write(tmp: str, text: str) -> Path:
    path = Path(tmp) / "variants.tsv"
    path.write_text(text, encoding="utf-8")
    return path


class ReadVariantTsvEdgeTests(unittest.TestCase):
    def test_blank_lines_and_extra_columns_are_tolerated(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(
                tmp,
                "chrom\tpos\ttype\tnote\n"
                "chr1\t10\tSNV\tfirst\n"
                "\n"
                "chr1\t20\tindel\tsecond\n",
            )
            self.assertEqual(
                read_variant_tsv(path),
                {"SNV": {("chr1", 10)}, "INDEL": {("chr1", 20)}},
            )

    def test_duplicate_rows_collapse_in_the_set(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "chrom\tpos\ttype\nchr1\t10\tSNV\nchr1\t10\tSNV\n")
            self.assertEqual(read_variant_tsv(path), {"SNV": {("chr1", 10)}})

    def test_header_only_file_reads_empty(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "chrom\tpos\ttype\n")
            self.assertEqual(read_variant_tsv(path), {})

    def test_partial_row_is_an_error_with_line_number(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "chrom\tpos\ttype\nchr1\t10\tSNV\nchr1\t\tSNV\n")
            with self.assertRaises(ValueError) as ctx:
                read_variant_tsv(path)
            self.assertIn(":3:", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
