"""Compile and run inert native record fixtures; never run a native entry."""
from pathlib import Path
import shutil
import unittest

from tests.native_fixture import compile_fixture, fixture_executable, run_fixture

ROOT = Path(__file__).resolve().parents[1]
COMPILER = shutil.which('gcc-13') or shutil.which('gcc') or shutil.which('cc')


@unittest.skipUnless(COMPILER, 'C compiler unavailable')
class NativeRecordTests(unittest.TestCase):
    def check_fixture(self, name):
        executable = fixture_executable(self.enterContext, 'rnr-record-fixture-')
        result = compile_fixture(COMPILER, [
            str(ROOT/'tests/native'/name),
            str(ROOT/'automation/native/runtime_stage0_records.c')
        ], executable, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        result = run_fixture(executable, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_existing_inert_installation_task_output_contracts(self):
        self.check_fixture('test_runtime_stage0_records.c')

    def test_project_bound_installation_envelope_and_legacy_reuse(self):
        self.check_fixture('test_runtime_stage0_installation_v2.c')
