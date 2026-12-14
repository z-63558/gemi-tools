import tempfile
import unittest
from pathlib import Path

from duplicate_finder import find_duplicates


class FindDuplicatesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rel, data):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def test_finds_identical_content_in_subfolders(self):
        a = self.write("a.txt", b"hello naiwa")
        b = self.write("sub/b.txt", b"hello naiwa")
        self.write("c.txt", b"different!")
        groups = find_duplicates(self.root)
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0]["paths"], sorted([str(a), str(b)]))
        self.assertEqual(groups[0]["size"], len(b"hello naiwa"))

    def test_same_size_different_content_is_not_duplicate(self):
        self.write("a.txt", b"aaaa")
        self.write("b.txt", b"bbbb")
        self.assertEqual(find_duplicates(self.root), [])

    def test_min_size_skips_small_files(self):
        self.write("a.txt", b"x")
        self.write("b.txt", b"x")
        self.assertEqual(find_duplicates(self.root, min_size=2), [])

    def test_empty_folder(self):
        self.assertEqual(find_duplicates(self.root), [])


if __name__ == "__main__":
    unittest.main()
