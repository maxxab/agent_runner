"""G1 retained original kernel view; only audited syscall substitutes execute."""
from pathlib import Path
import os
import shutil
import unittest

from tests.native_fixture import compile_fixture, fixture_executable, run_fixture, undefined_symbols

ROOT = Path(__file__).resolve().parents[1]
CC = shutil.which('gcc-13') or shutil.which('gcc')


@unittest.skipUnless(CC, 'GCC required')
class ProjectViewTests(unittest.TestCase):
    def test_retained_original_peers_choose_only_their_project(self):
        binary = fixture_executable(self.enterContext, 'rnr-project-view-',
            directory=os.environ.get('RNR_NATIVE_TEST_OUTPUT_DIR'))
        built = compile_fixture(CC, [
            str(ROOT/'tests/native/test_runtime_stage0_project_view.c')
        ], binary, text=True, timeout=30)
        self.assertEqual(built.returncode, 0, built.stderr)
        symbols = undefined_symbols(binary)
        allowed = {'_ITM_deregisterTMCloneTable', '_ITM_registerTMCloneTable', '__assert_fail',
                   '__cxa_finalize', '__errno_location', '__gmon_start__', '__libc_start_main',
                   '__stack_chk_fail', '__snprintf_chk', '__memcpy_chk', 'memcmp', 'memcpy',
                   'memset', 'memchr', 'snprintf', 'strlen', 'strcmp', 'strchr'}
        self.assertFalse(symbols - allowed, f'unmocked imports: {sorted(symbols - allowed)}')
        checked = run_fixture(binary, text=True, timeout=30)
        self.assertEqual(checked.returncode, 0, checked.stderr)
