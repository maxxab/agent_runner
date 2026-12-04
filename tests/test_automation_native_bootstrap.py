"""Original-child negative bootstrap; only substituted kernel boundaries execute."""
from pathlib import Path
import os
import shutil
import subprocess
import time
import unittest

from tests.native_fixture import compile_fixture, fixture_executable, run_fixture

ROOT = Path(__file__).resolve().parents[1]
CC = shutil.which('gcc-13') or shutil.which('gcc')


@unittest.skipUnless(CC, 'GCC required')
class BootstrapTests(unittest.TestCase):
    def test_original_child_negative_guard(self):
        binary = fixture_executable(self.enterContext, 'rnr-bootstrap-',
            directory=os.environ.get('RNR_NATIVE_TEST_OUTPUT_DIR'))
        built = compile_fixture(CC, [
            str(ROOT/'tests/native/test_runtime_stage0_bootstrap.c')
        ], binary, text=True, timeout=30)
        self.assertEqual(built.returncode, 0, built.stderr)
        started = time.monotonic()
        try:
            imported = subprocess.run(['readelf', '--wide', '--syms', str(binary)], capture_output=True, text=True, timeout=10)
        except subprocess.TimeoutExpired as exc:
            exc.add_note(f'readelf elapsed: {time.monotonic() - started:.3f} seconds')
            try:
                version = subprocess.run(['readelf', '--version'], capture_output=True,
                                         text=True, errors='replace', timeout=1, check=True)
                version_line = next(iter(version.stdout.splitlines()), 'unavailable')
            except (OSError, subprocess.SubprocessError):
                version_line = 'unavailable'
            exc.add_note(f'readelf version: {version_line}')
            try:
                exc.add_note(f'fixture size: {binary.stat().st_size} bytes')
            except OSError:
                exc.add_note('fixture size: unavailable')
            for resource in ('cpu', 'io'):
                try:
                    pressure = Path('/proc/pressure', resource).read_text().strip()
                except OSError:
                    pressure = 'unavailable'
                exc.add_note(f'{resource} pressure:\n{pressure}')
            raise
        self.assertEqual(imported.returncode, 0, imported.stderr)
        symbols = set()
        for line in imported.stdout.splitlines():
            fields = line.split()
            if len(fields) >= 8 and fields[0].endswith(':') and fields[6] == 'UND':
                symbols.add(fields[7].split('@', 1)[0])
        self.assertTrue(symbols, 'readelf reported no named undefined symbols')
        allowed = {'_ITM_deregisterTMCloneTable', '_ITM_registerTMCloneTable', '__assert_fail',
                   '__cxa_finalize', '__errno_location', '__gmon_start__', '__libc_start_main',
                   '__stack_chk_fail', '__snprintf_chk', '__memcpy_chk', 'memcmp', 'memcpy',
                   'memset', 'snprintf', 'strlen', 'strcmp'}
        self.assertFalse(symbols - allowed, f'unmocked imports: {sorted(symbols - allowed)}')
        checked = run_fixture(binary, text=True, timeout=20)
        self.assertEqual(checked.returncode, 0, checked.stderr)
