import unittest
from pathlib import Path


class TestPackaging(unittest.TestCase):
    def test_pyproject_declares_package_and_console_script(self):
        text = (Path(__file__).resolve().parents[1] / "pyproject.toml").read_text()
        self.assertIn('name = "longread-variant-benchmark"', text)
        self.assertIn("longread-benchmark = \"longread_benchmark.__main__:main\"", text)
        self.assertIn('where = ["src"]', text)


if __name__ == "__main__":
    unittest.main()
