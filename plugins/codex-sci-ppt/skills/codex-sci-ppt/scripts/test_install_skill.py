#!/usr/bin/env python3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from install_skill import install, verify


class InstallSkill(unittest.TestCase):
    def test_installed_skill_runs_outside_repository(self):
        source = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as td:
            work = Path(td)
            target = work / 'skills with spaces' / '竹材 skill'
            install(source, target)
            self.assertTrue(verify(target)['required_files_present'])
            out = work / 'output.pptx'
            subprocess.run([sys.executable, str(target / 'scripts/render_reference_scene.py'),
                            '--scene', str(target / 'examples/uva_chamber_scene.json'), '--output', str(out)],
                           cwd=work, check=True, capture_output=True)
            self.assertTrue(out.is_file())
            sentinel = target / 'local-note.txt'
            sentinel.write_text('keep until explicit update')
            with self.assertRaises(FileExistsError):
                install(source, target)
            self.assertTrue(sentinel.is_file())
            install(source, target, update=True)
            self.assertFalse(sentinel.exists())
            self.assertTrue(verify(target)['required_files_present'])


if __name__ == '__main__':
    unittest.main()
