"""Targeted source checks for setup preflight and retry."""
from contextlib import redirect_stdout
import io
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from automation import setup


class SetupTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.project = self.root / 'project'
        self.project.mkdir()
        subprocess.run(['git', 'init', '-q', self.project], check=True)
        self.skill = self.root / '.agents/skills/agent-runner/SKILL.md'
        self.venv = self.project / '.agent-runner/venv'
        home = patch('automation.setup.Path.home', return_value=self.root)
        home.start()
        self.addCleanup(home.stop)
        version = patch('automation.setup.metadata.version', return_value='1.2.3')
        version.start()
        self.addCleanup(version.stop)

    def test_conflicting_skill_and_symlink_are_preserved(self):
        self.skill.parent.mkdir(parents=True)
        self.skill.write_text('foreign')
        with self.assertRaisesRegex(ValueError, str(self.skill)):
            setup.install(self.project)
        self.assertEqual(self.skill.read_text(), 'foreign')
        self.skill.unlink()
        self.skill.symlink_to(self.root / 'missing')
        with self.assertRaisesRegex(ValueError, str(self.skill)):
            setup.install(self.project)
        self.assertTrue(self.skill.is_symlink())
        self.assertFalse(self.venv.exists())

    def test_foreign_environment_is_preserved(self):
        self.venv.mkdir(parents=True)
        foreign = self.venv / 'owner-file'
        foreign.write_text('preserve')
        with self.assertRaisesRegex(ValueError, str(self.venv)):
            setup.install(self.project)
        self.assertEqual(foreign.read_text(), 'preserve')
        self.assertFalse(self.skill.exists())

    def test_git_subdirectory_is_rejected(self):
        inside = self.project / 'inside'
        inside.mkdir()
        with self.assertRaisesRegex(ValueError, 'Git root'):
            setup.install(inside)

    def test_interrupted_environment_creation_can_be_retried(self):
        original_run = subprocess.run

        def interrupt(path):
            path.joinpath('pyvenv.cfg').write_text('partial environment')
            raise KeyboardInterrupt

        def stop_at_install(argv, **kwargs):
            if argv[0] == '/fixture/uv':
                raise subprocess.CalledProcessError(1, argv)
            return original_run(argv, **kwargs)

        with patch('automation.setup.shutil.which', return_value='/fixture/uv'):
            with patch('automation.setup.venv.EnvBuilder.create', side_effect=interrupt):
                with self.assertRaises(KeyboardInterrupt):
                    setup.install(self.project)
            self.assertFalse(self.venv.exists())
            self.assertFalse(self.skill.exists())
            with patch('automation.setup.subprocess.run', side_effect=stop_at_install):
                with self.assertRaises(subprocess.CalledProcessError):
                    setup.install(self.project)
            self.assertTrue(self.venv.joinpath('bin/python').is_file())

    def test_retry_reuses_environment_and_publishes_after_verification(self):
        original_run = subprocess.run

        def commands(argv, **kwargs):
            if argv[0] == '/fixture/uv':
                self.assertEqual(argv[-1], 'maxxab-agent-runner==1.2.3')
                self.assertTrue(self.venv.is_dir())
                if fail:
                    raise subprocess.CalledProcessError(1, argv)
                return None
            if argv[0] == self.venv / 'bin/python' and '-S' not in argv:
                return None
            return original_run(argv, **kwargs)

        with patch('automation.setup.shutil.which', return_value='/fixture/uv'), \
                patch('automation.setup.subprocess.run', side_effect=commands):
            fail = True
            with self.assertRaises(subprocess.CalledProcessError):
                setup.install(self.project)
            identity = self.venv.stat().st_ino
            self.assertFalse(self.skill.exists())
            fail = False
            with redirect_stdout(io.StringIO()):
                setup.install(self.project)
                skill_identity = self.skill.stat().st_ino
                setup.install(self.project)
            self.assertEqual(self.venv.stat().st_ino, identity)
            self.assertEqual(self.skill.stat().st_ino, skill_identity)
