"""Install the invoking runner release and its packaged Codex skill."""
from email.parser import BytesParser
from importlib import metadata, resources, util
from hashlib import sha256
from pathlib import Path
import os
import shutil
import subprocess
import tempfile
import venv
import zipfile

from .config import _git


DISTRIBUTION = "maxxab-agent-runner"
SKILL = "skills/agent-runner/SKILL.md"


def _directory(path):
    if path.is_symlink() or (path.exists() and not path.is_dir()):
        raise ValueError(f"Expected a directory without a symlink at {path}")


def _check_skill(path, content):
    for directory in reversed(path.parents[:-1]):
        _directory(directory)
    if path.is_symlink() or (path.exists() and
                             (not path.is_file() or path.read_bytes() != content)):
        raise ValueError(f"Existing skill conflicts at {path}")


def _publish_skill(path, content):
    _check_skill(path, content)
    if path.exists():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as temporary:
        candidate = Path(temporary) / path.name
        candidate.write_bytes(content)
        try:
            os.link(candidate, path)
        except FileExistsError:
            _check_skill(path, content)


def _wheel_requirement(wheel, version):
    if wheel.is_symlink() or not wheel.is_file() or wheel.suffix != ".whl":
        raise ValueError(f"Expected a reviewed local wheel at {wheel}")
    try:
        with zipfile.ZipFile(wheel) as archive:
            names = [name for name in archive.namelist() if name.endswith(".dist-info/METADATA")]
            if len(names) != 1:
                raise ValueError(f"Expected one distribution in {wheel}")
            message = BytesParser().parsebytes(archive.read(names[0]))
    except zipfile.BadZipFile as error:
        raise ValueError(f"Invalid wheel at {wheel}") from error
    if message["Name"] != DISTRIBUTION or message["Version"] != version:
        raise ValueError(f"Wheel at {wheel} must contain {DISTRIBUTION}=={version}")
    return str(wheel.resolve(strict=True))


def _check_environment(environment):
    _directory(environment.parent)
    _directory(environment)
    if not environment.exists():
        return
    config = environment / "pyvenv.cfg"
    scripts = environment / "bin"
    _directory(scripts)
    python = scripts / "python"
    if config.is_symlink() or not config.is_file() or not python.is_file():
        raise ValueError(f"Existing path is not a Python environment at {environment}")
    site = Path(subprocess.check_output(
        [python, "-I", "-S", "-c",
         "import sys, sysconfig; "
         "assert sys.version_info >= (3, 12); "
         "print(sysconfig.get_path('purelib', 'venv', vars={'base': sys.argv[1]}))",
         str(environment)], text=True, timeout=10).strip())
    if not site.is_relative_to(environment):
        raise ValueError(f"Unexpected Python package directory at {site}")
    for directory in reversed((site, *site.parents)):
        if directory.is_relative_to(environment):
            _directory(directory)
    installed = [dist for dist in metadata.distributions(path=[str(site)])
                 if dist.metadata["Name"] == DISTRIBUTION]
    owned = set()
    if len(installed) > 1:
        raise ValueError(f"Multiple runner distributions at {site}")
    if installed:
        owned = {Path(installed[0].locate_file(file)).resolve() for file in installed[0].files or ()}
    reserved = [scripts / "agent-runner", site / "automation", site / "tools"]
    reserved.extend(site.glob("maxxab_agent_runner-*.dist-info"))
    for root in reserved:
        for path in (root, *root.rglob("*")):
            if path.is_symlink():
                raise ValueError(f"Existing path conflicts at {path}")
            if path.suffix == ".pyc" and path.parent.name == "__pycache__":
                if Path(util.source_from_cache(str(path))) in owned:
                    continue
            if path.exists() and not path.is_dir() and path not in owned:
                raise ValueError(f"Existing path conflicts at {path}")


def install(project, wheel=None):
    project = project.resolve(strict=True)
    root = os.fsdecode(_git(project, "rev-parse", "--show-toplevel").rstrip(b"\n"))
    if Path(root) != project:
        raise ValueError(f"--project must point to the Git root at {root}")

    if _git(project, "ls-files", "-z", "--", ".agent-runner/venv"):
        raise ValueError("The project tracks files under .agent-runner/venv")

    version = metadata.version(DISTRIBUTION)
    requirement = _wheel_requirement(wheel, version) if wheel else f"{DISTRIBUTION}=={version}"
    content = resources.files("automation").joinpath(SKILL).read_bytes()
    skill = Path.home() / ".agents" / "skills" / "agent-runner" / "SKILL.md"
    environment = project / ".agent-runner" / "venv"
    _check_skill(skill, content)
    _check_environment(environment)
    uv = shutil.which("uv")
    if not uv:
        raise ValueError("uv is required for setup")

    if not environment.exists():
        environment.parent.mkdir(exist_ok=True)
        environment.mkdir()
        try:
            venv.EnvBuilder(with_pip=False, symlinks=True).create(environment)
        except BaseException as error:
            try:
                shutil.rmtree(environment)
            except OSError as cleanup_error:
                error.add_note(f"Could not remove incomplete environment: {cleanup_error}")
            raise
    python = environment / "bin" / "python"
    cli = environment / "bin" / "agent-runner"
    command = [uv, "--no-config", "--no-python-downloads", "pip", "install",
               "--python", python, "--no-deps", "--only-binary", ":all:"]
    if wheel:
        command += ["--offline", "--no-index", "--reinstall-package", DISTRIBUTION]
    subprocess.run([*command, requirement], check=True)
    subprocess.run([python, "-I", "-B", "-c",
                    "from importlib.metadata import version; from importlib.resources import files; "
                    "from hashlib import sha256; from pathlib import Path; "
                    "import automation, tools, sys; "
                    "assert version(sys.argv[1]) == sys.argv[2]; "
                    "assert Path(sys.prefix) == Path(sys.argv[3]); "
                    "assert all(Path(module.__file__).resolve().is_relative_to(sys.prefix) "
                    "for module in (automation, tools)); "
                    "assert sha256(files(automation).joinpath(sys.argv[4]).read_bytes()).hexdigest() == sys.argv[5]",
                    DISTRIBUTION, version, environment, SKILL, sha256(content).hexdigest()], check=True, timeout=30)
    subprocess.run([python, "-I", "-B", cli, "--help"], stdout=subprocess.DEVNULL,
                   check=True, timeout=30)
    _publish_skill(skill, content)
    print(f"Runner executable: {cli}")
    print(f"Codex skill: {skill}")
    print(f"Next, review and commit the project configuration at {environment.parent / 'automation.json'}.")
