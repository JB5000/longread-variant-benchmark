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


class WhitespaceTests(unittest.TestCase):
    def test_fields_and_region_filter_are_stripped(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(
                tmp,
                "chrom\tpos\ttype\tregion\n"
                " chr1 \t 10 \t snv \t core \n"
                "chr1\t20\tindel\tdifficult\n",
            )
            self.assertEqual(
                read_variant_tsv(path),
                {"SNV": {("chr1", 10)}, "INDEL": {("chr1", 20)}},
            )
            self.assertEqual(
                read_variant_tsv(path, region="core"),
                {"SNV": {("chr1", 10)}},
            )


class EmptyAndCrlfTests(unittest.TestCase):
    def test_completely_empty_file_is_a_missing_columns_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "")
            with self.assertRaises(ValueError) as ctx:
                read_variant_tsv(path)
            self.assertIn("missing required column", str(ctx.exception))

    def test_crlf_line_endings_read_fine(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "variants.tsv"
            path.write_bytes(b"chrom\tpos\ttype\r\nchr1\t10\tSNV\r\nchr1\t20\tindel\r\n")
            self.assertEqual(
                read_variant_tsv(path),
                {"SNV": {("chr1", 10)}, "INDEL": {("chr1", 20)}},
            )


class RowToleranceTests(unittest.TestCase):
    def test_whitespace_only_row_is_skipped(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "chrom\tpos\ttype\nchr1\t10\tSNV\n\t\t\nchr1\t20\tINDEL\n")
            self.assertEqual(
                read_variant_tsv(path),
                {"SNV": {("chr1", 10)}, "INDEL": {("chr1", 20)}},
            )

    def test_extra_fields_in_a_row_are_tolerated(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "chrom\tpos\ttype\nchr1\t10\tSNV\tEXTRA\tMORE\n")
            self.assertEqual(read_variant_tsv(path), {"SNV": {("chr1", 10)}})


if __name__ == "__main__":
    unittest.main()
