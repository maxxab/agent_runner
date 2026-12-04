"""Exact policy DATA decoder; no file reader, grant or native entry execution."""
from pathlib import Path
import shutil
import unittest

from tests.native_fixture import compile_fixture, fixture_executable, run_fixture, undefined_symbols

ROOT = Path(__file__).resolve().parents[1]
COMPILER = shutil.which('gcc-13') or shutil.which('gcc')


@unittest.skipUnless(COMPILER, 'GCC unavailable')
class NativePolicyTests(unittest.TestCase):
    def test_exact_policy_structure_bounds_and_failure_clearing(self):
        executable = fixture_executable(self.enterContext, 'rnr-policy-')
        built = compile_fixture(COMPILER, [
            str(ROOT/'tests/native/test_runtime_stage0_policy.c'),
            str(ROOT/'automation/native/runtime_stage0_records.c')
        ], executable, text=True, timeout=30)
        self.assertEqual(built.returncode, 0, built.stderr)
        imported = undefined_symbols(executable)
        allowed = {'_ITM_deregisterTMCloneTable', '_ITM_registerTMCloneTable',
            '__assert_fail', '__cxa_finalize', '__gmon_start__', '__libc_start_main',
            '__memcpy_chk', '__memset_chk', '__stack_chk_fail', 'memcmp', 'memcpy', 'memmove',
            'memset', 'strcmp', 'strlen'}
        self.assertFalse(imported - allowed, imported - allowed)
        checked = run_fixture(executable, text=True, timeout=15)
        self.assertEqual(checked.returncode, 0, checked.stderr)
