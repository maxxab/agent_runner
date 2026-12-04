"""The installation check must run with its assertions enabled."""
from pathlib import Path
import subprocess
import sys
import unittest


class InstallationCheckTests(unittest.TestCase):
    def test_optimized_python_refuses_to_run(self):
        script = Path(__file__).resolve().parents[1] / 'scripts/check_installation.py'
        result = subprocess.run([sys.executable, '-O', script], capture_output=True,
                                text=True, timeout=10)
        self.assertEqual(result.returncode, 1)
        self.assertIn('requires Python assertions', result.stderr)
