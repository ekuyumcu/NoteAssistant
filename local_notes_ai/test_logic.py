import unittest
import os
import shutil
from notes_loader import NotesLoader

class TestNotesLoader(unittest.TestCase):
    def setUp(self):
        self.test_dir = "test_notes"
        os.makedirs(self.test_dir, exist_ok=True)
        with open(os.path.join(self.test_dir, "note1.txt"), "w") as f:
            f.write("This is a test note.")
        with open(os.path.join(self.test_dir, "note2.md"), "w") as f:
            f.write("This is a markdown note.")
        with open(os.path.join(self.test_dir, "other.pdf"), "w") as f:
            f.write("Not a note.")

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_scan_folder(self):
        files = NotesLoader.scan_folder(self.test_dir)
        self.assertEqual(len(files), 2)
        basenames = [os.path.basename(f) for f in files]
        self.assertIn("note1.txt", basenames)
        self.assertIn("note2.md", basenames)
        self.assertNotIn("other.pdf", basenames)

    def test_read_file(self):
        path = os.path.join(self.test_dir, "note1.txt")
        content = NotesLoader.read_file(path)
        self.assertEqual(content, "This is a test note.")

    def test_combine_notes(self):
        files = NotesLoader.scan_folder(self.test_dir)
        context = NotesLoader.combine_notes(files)
        self.assertIn("This is a test note.", context)
        self.assertIn("This is a markdown note.", context)

if __name__ == "__main__":
    unittest.main()
