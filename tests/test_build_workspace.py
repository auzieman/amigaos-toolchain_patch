import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from build_workspace import point, started


class WorkspaceNavigation(unittest.TestCase):
    def test_queue_promotes_without_moving_history(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            old, new = base/'work/old', base/'work/new'
            old.mkdir(parents=True)
            new.mkdir()
            point(base, 'current', old)
            point(base, 'queued', new)
            started(base, new)
            self.assertEqual((base/'current').resolve(), new)
            self.assertFalse((base/'queued').is_symlink())
            self.assertTrue(old.is_dir())

    def test_refuses_real_directory_and_external_target(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            (base/'current').mkdir()
            with self.assertRaises(ValueError):
                point(base, 'current', base/'work/run')
            with self.assertRaises(ValueError):
                point(base, 'queued', base/'elsewhere')


if __name__ == '__main__':
    unittest.main()
