"""Validate release tags and the public source archive."""
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import tomllib
import zipfile


def check_tag(tag):
    project = tomllib.loads(Path('pyproject.toml').read_text())['project']
    version = project['version']
    if (project['name'] != 'maxxab-agent-runner'
            or not re.fullmatch(r'(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)(?:rc[1-9]\d*)?', version)
            or tag != f'v{version}'):
        raise SystemExit(f'Release tag {tag!r} does not match package metadata')


def check_archives(sdist, wheel, rebuilt):
    tracked = set(subprocess.check_output(['git', 'ls-files'], text=True).splitlines())
    root = sdist.name.removesuffix('.tar.gz')
    expected = {'.gitignore', 'pyproject.toml', 'README.md', 'LICENSE', 'NOTICE.md', 'CHANGELOG.md'}
    runtime = {path for path in tracked if path.startswith(('automation/', 'tools/'))}
    expected |= runtime | {'PKG-INFO'}
    with tarfile.open(sdist, 'r:gz') as archive:
        found = set()
        for member in archive:
            relative = Path(member.name).relative_to(root)
            if member.isdir() and '..' not in relative.parts:
                continue
            name = relative.as_posix()
            if not member.isfile() or name in found or name not in expected:
                raise SystemExit(f'Unexpected source archive member: {member.name}')
            found.add(name)
        if found != expected:
            raise SystemExit(f'Missing source archive members: {sorted(expected - found)}')
    with zipfile.ZipFile(wheel) as original, zipfile.ZipFile(rebuilt) as from_source:
        metadata = f'{root}.dist-info/'
        installed = {name for name in original.namelist() if not name.startswith(metadata)}
        if installed != runtime:
            raise SystemExit(f'Unexpected wheel content: {sorted(installed ^ runtime)}')
        # Compare the archive members, including metadata and licenses. ZIP container
        # bytes can differ without changing the installed files.
        if (sorted(original.namelist()) != sorted(from_source.namelist())
                or any(original.read(name) != from_source.read(name) for name in original.namelist())):
            raise SystemExit('The rebuilt wheel differs from the release wheel')


if __name__ == '__main__':
    match sys.argv[1:]:
        case ['tag', tag]:
            check_tag(tag)
        case ['archives', sdist, wheel, rebuilt]:
            check_archives(Path(sdist), Path(wheel), Path(rebuilt))
        case _:
            raise SystemExit('Usage: check_release.py tag TAG | archives SDIST WHEEL REBUILT_WHEEL')
