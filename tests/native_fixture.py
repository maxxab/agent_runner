"""Build and run disposable native test fixtures."""
from pathlib import Path
import subprocess
import tempfile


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
