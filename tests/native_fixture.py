"""Build and run disposable native test fixtures."""
from pathlib import Path
import subprocess
import tempfile
import time


def fixture_executable(enter_context, prefix, name='fixture', *, directory=None):
    temporary = enter_context(tempfile.TemporaryDirectory(prefix=prefix, dir=directory))
    return Path(temporary) / name


def compile_fixture(compiler, arguments, executable, *, timeout, text=False):
    return subprocess.run(
        [compiler, '-std=c11', '-Wall', '-Wextra', '-Werror', '-O2',
         *arguments, '-o', str(executable)],
        capture_output=True, timeout=timeout, text=text,
    )


def run_fixture(executable, *arguments, timeout, **kwargs):
    return subprocess.run(
        [str(executable), *arguments], capture_output=True, timeout=timeout, **kwargs,
    )


def undefined_symbols(binary):
    started = time.monotonic()
    try:
        imported = subprocess.run(['readelf', '--wide', '--syms', str(binary)],
                                  capture_output=True, text=True, check=True, timeout=10)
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
    symbols = set()
    for line in imported.stdout.splitlines():
        fields = line.split()
        if len(fields) >= 8 and fields[0].endswith(':') and fields[6] == 'UND':
            symbols.add(fields[7].split('@', 1)[0])
    if not symbols:
        raise ValueError('readelf reported no named undefined symbols')
    return symbols
