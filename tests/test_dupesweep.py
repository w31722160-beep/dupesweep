import tempfile
import unittest
from pathlib import Path

from dupesweep.core import find_duplicates


class FindDuplicatesTests(unittest.TestCase):
    def test_finds_duplicates_and_keeps_unique_files_separate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.txt").write_bytes(b"same content")
            (root / "b.txt").write_bytes(b"same content")
            (root / "unique.txt").write_bytes(b"different")

            groups = find_duplicates([root])

            self.assertEqual(len(groups), 1)
            self.assertEqual(len(groups[0].paths), 2)

    def test_min_size_excludes_small_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.txt").write_text("x")
            (root / "b.txt").write_text("x")

            groups = find_duplicates([root], min_size=2)

            self.assertEqual(groups, [])

    def test_excludes_named_directory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            excluded = root / "cache"
            excluded.mkdir()
            (root / "a.txt").write_text("same")
            (excluded / "b.txt").write_text("same")

            groups = find_duplicates([root], excluded_names={"cache"})

            self.assertEqual(groups, [])


if __name__ == "__main__":
    unittest.main()
