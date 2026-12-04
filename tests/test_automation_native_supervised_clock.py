"""Only fully syscall-mocked supervised clock fixtures may execute."""
from pathlib import Path
import platform
import os
import shutil
import unittest

from tests.native_fixture import compile_fixture, fixture_executable, run_fixture
ROOT = Path(__file__).resolve().parents[1]
COMPILER = shutil.which('gcc-13') or shutil.which('gcc') or shutil.which('cc')
SUPPORTED = platform.system() == 'Linux' and platform.machine() == 'x86_64'
@unittest.skipUnless(SUPPORTED and COMPILER, 'Linux x86_64 and C compiler required')
class SupervisedClockTests(unittest.TestCase):
    def test_mocked_supervised_clock(self):
        compiler = COMPILER
        self.assertIsNotNone(compiler)
        target = fixture_executable(self.enterContext, 'rnr-supervised-clock-', 'mocked-fixture',
            directory=os.environ.get('RNR_NATIVE_TEST_OUTPUT_DIR'))
        built = compile_fixture(compiler, [
            str(ROOT / 'tests/native/test_runtime_stage0_supervised_clock.c')
        ], target, timeout=30)
        self.assertEqual(built.returncode, 0, built.stderr.decode())
        checked = run_fixture(target, timeout=10)
        self.assertEqual(checked.returncode, 0, checked.stderr.decode())
