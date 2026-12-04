"""Check a local wheel in opted-in disposable consumers, never run native artifacts."""
from pathlib import Path
import hashlib
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import tomllib
from typing import NamedTuple
import venv
import zipfile


class Consumer(NamedTuple):
    project: Path
    enrollment: Path
    python: Path
    cli: Path
    configuration: bytes


def check_archive(wheel):
    with zipfile.ZipFile(wheel) as archive:
        names = archive.namelist()
        assert 'automation/control_runtime_root_entry.py' in names
        assert 'automation/fresh_github.py' in names and 'automation/fresh_work.py' in names
        assert 'tools/runner_idle_notifications.py' in names
        assert 'automation/skills/agent-runner/SKILL.md' in names
        licenses = {name.split('/licenses/', 1)[1] for name in names if '.dist-info/licenses/' in name}
        assert licenses == {'LICENSE', 'NOTICE.md', 'automation/native/libmd/COPYING'}, licenses
        native = [n for n in names if n.startswith('automation/native/')]
        assert len(native) == 24, native
        assert all('automation/native/libmd/'+name in native for name in ('sha2.c','sha2.h','local-link.h','config.h','COPYING'))
        assert not any(n.endswith(('.so', '.o', '.pyc')) for n in names)
        assert not any('/.env' in n or '/state/' in n for n in names)


def check_chat_workflow(run, project, private, python, cli, env):
    runner = project / '.agent-runner'
    fake_issue = dict(number=1, title='Verify installed chat workflow',
                      body='Create and verify a short qualification note.',
                      repository_url='https://api.github.com/repos/fixture/project1',
                      state='open', comments=0, labels=[{'name': 'ready'}, {'name': 'high'}])
    gh = private / 'gh'
    github_env = private / 'github.env'
    github_env.write_text('GH_TOKEN=fixture-file-token\n')
    github_env.chmod(0o600)
    gh.write_text(f'''#!{python}
import json, os, sys
assert os.environ.get('GH_TOKEN') == 'fixture-file-token'
assert sys.argv[1:7] == ['api', '--hostname', 'github.com', '--method', 'GET', '--include']
path = sys.argv[-1]
base = '/repos/fixture/project1/issues'
issue = {fake_issue!r}
responses = {{
    base + '?state=open&per_page=100&page=1': [issue],
    base + '/1': issue,
    base + '/1/comments?per_page=100&page=1': [],
    base + '/1/dependencies/blocked_by?per_page=100&page=1': [],
}}
print('HTTP/2.0 200 OK\\n\\n' + json.dumps(responses[path]), end='')
''')
    codex = private / 'codex'
    codex.write_text(f'''#!{python}
import os, sys
from pathlib import Path
assert 'GH_TOKEN' not in os.environ and 'GITHUB_TOKEN' not in os.environ
if '--help' in sys.argv:
    print('--ephemeral --disable')
elif 'features' in sys.argv:
    print('memories stable false\\nexternal_agent_memory_import stable false')
else:
    assert '--ephemeral' in sys.argv and 'external_agent_memory_import' in sys.argv
    assert sys.argv[sys.argv.index('--model') + 1] == 'invoking-chat-model'
    prompt = sys.stdin.read()
    assert 'Create and verify a short qualification note.' in prompt
    assert 'Derive and run appropriate local checks' in prompt
    note = Path('docs/verified.md')
    assert not note.exists()
    note.write_text('Installed chat fixture\\n')
    assert note.read_text().splitlines() == ['Installed chat fixture']
    print('- Check note contents: passed')
''')
    for executable in (gh, codex):
        executable.chmod(0o700)
    chat_env = dict(env, PATH=str(private) + os.pathsep + env['PATH'],
                    GH_TOKEN='fixture-inherited-token', GITHUB_TOKEN='fixture-other-token')
    before = set(runner.iterdir())
    auth = ['--github-env-file', github_env]
    listed = run([cli, 'issues', '--project', project, '--from-chat', *auth], environment=chat_env)
    assert '"status": "listed"' in listed and '"number": 1' in listed
    assert not (project / 'docs/verified.md').exists()
    output = run([cli, 'work', '--project', project, '--from-chat', '--priority',
                  '--chat-model', 'invoking-chat-model', *auth], environment=chat_env)
    assert '"status": "agent_finished"' in output and '- Check note contents: passed' in output
    assert '"model": "invoking-chat-model"' in output
    assert (project / 'docs/verified.md').is_file() and set(runner.iterdir()) == before


def check_consumer(run, root, env, uv, wheel, distribution, version, index):
    project = root / f'project{index}'
    project.mkdir()
    private = root / f'operator{index}'
    private.mkdir(mode=0o700)
    runner = project / '.agent-runner'
    runner.mkdir()
    environment = runner / 'venv'
    venv.EnvBuilder(with_pip=False).create(environment)
    python = environment / 'bin/python'
    cli = environment / 'bin/agent-runner'
    run([uv, 'pip', 'install', '--python', python, '--no-deps', wheel])
    # Identical second install must remain safe and usable.
    run([uv, 'pip', 'install', '--python', python, '--no-deps', wheel])
    run([python, '-I', '-c', '''import automation, tools, importlib.metadata, pathlib, sys
assert importlib.metadata.version(sys.argv[1]) == sys.argv[2]
for module in (automation, tools):
 p=pathlib.Path(module.__file__).resolve()
 assert "site-packages" in p.parts and ".agent-runner" in p.parts, p
import automation.control_runtime_operational, automation.fresh_work, automation.fresh_github
import tools.runner_idle_notifications
''', distribution, version])
    run([cli, '--help'])
    for command in ('issues', 'work'):
        run([cli, command, '--help'])
    run([python, '-I', '-m', 'automation', '--help'])
    run(['git', 'init', '-q', '--initial-branch=main', project])
    (project / '.gitignore').write_text('.agent-runner/venv/\n.agent-runner/logs/\n.agent-runner/state/\n')
    (project / 'docs').mkdir()
    (project / 'docs/prd.md').write_text('Disposable installation fixture only.\n')
    config = dict(schema_version=1, repository=f'fixture/project{index}',
                  target_branch='main', runner_host=socket.gethostname(),
                  approvers=['maintainer'], documents=['docs/prd.md'], required_checks=['unit'],
                  selection=dict(labels=['ready'], priorities=['high','normal'],max_candidates=1))
    raw = (json.dumps(config) + '\n').encode()
    (runner / 'automation.json').write_bytes(raw)
    run(['git','add','.gitignore','.agent-runner/automation.json','docs/prd.md'],cwd=project)
    run(['git','-c','core.hooksPath=/dev/null','-c','user.name=Disposable Consumer',
         '-c','user.email=consumer@example.invalid','commit','-qm','test: configure disposable consumer'],cwd=project)
    run(['git', 'remote', 'add', 'origin', f'https://github.com/fixture/project{index}.git'], cwd=project)
    revision = run(['git','rev-parse','HEAD'],cwd=project).strip()
    record = dict(schema_version=1,repository=config['repository'],base_revision=revision,
                  config_sha256=hashlib.sha256(raw).hexdigest(),runner_host=socket.gethostname(),
                  approvals=[],accepted_dependencies=[])
    enrollment = private / 'enrollment.json'
    enrollment.write_text(json.dumps(record))
    enrollment.chmod(0o600)
    command = [cli,'doctor','--project',project,'--enrollment',enrollment]
    report = json.loads(run(command))
    assert report['configuration_valid'] is True
    assert report['execution_enabled'] is False and report['runtime']['status']=='unavailable'
    # The optional terminal workflow rejects piped input.
    run([cli,'issues','--project',project],expected=2)
    run([cli,'work','--project',project,'--checks',private/'not-read.json'],expected=2)
    run([cli,'supervised-init','--project',project,'--enrollment',enrollment],expected=2)
    if index == 1:
        check_chat_workflow(run, project, private, python, cli, env)
    invalid = private / 'invalid.json'
    invalid.write_text('{"schema_version":true}')
    invalid.chmod(0o600)
    run([cli,'doctor','--project',project,'--enrollment',invalid],expected=2)
    # A pinned but invalid committed configuration also fails closed.
    invalid_raw = dict(config, selection=dict(config['selection'], max_candidates=0))
    bad_bytes = json.dumps(invalid_raw).encode()
    (runner / 'automation.json').write_bytes(bad_bytes)
    run(['git','add','.agent-runner/automation.json'],cwd=project)
    run(['git','-c','core.hooksPath=/dev/null','-c','user.name=Disposable Consumer',
         '-c','user.email=consumer@example.invalid','commit','-qm','test: pin invalid disposable configuration'],cwd=project)
    invalid_record = dict(record, base_revision=run(['git','rev-parse','HEAD'],cwd=project).strip(),
                          config_sha256=hashlib.sha256(bad_bytes).hexdigest())
    invalid.write_text(json.dumps(invalid_record))
    run([cli,'doctor','--project',project,'--enrollment',invalid],expected=2)
    (runner / 'automation.json').write_bytes(raw)
    run(['git','add','.agent-runner/automation.json'],cwd=project)
    run(['git','-c','core.hooksPath=/dev/null','-c','user.name=Disposable Consumer',
         '-c','user.email=consumer@example.invalid','commit','-qm','test: restore valid disposable configuration'],cwd=project)
    # Unsupported startup leaves no service/state; advisory diagnostics still work.
    run([cli,'run','--project',project,'--enrollment',enrollment],expected=2)
    assert not (runner / 'state').exists()
    assert json.loads(run(command))['configuration_valid']
    # Reinstall/update mechanics from the reviewed local wheel; no new version claimed.
    run([uv,'pip','install','--python',python,'--no-deps','--reinstall-package', distribution,wheel])
    assert json.loads(run(command))['configuration_valid']
    return Consumer(project, enrollment, python, cli, raw)


def build_native(run, root, python):
    # Build from ONLY installed packaged native resources; artifacts are NEVER RUN.
    compiler = shutil.which('gcc-13') or shutil.which('gcc')
    if compiler is None:
        raise RuntimeError('GCC is required for installed native closure verification')
    installed = Path(run([python,'-I','-c',
                          'import automation; print(automation.__path__[0])']).strip()) / 'native'
    common = ['runtime_stage0_launch.c','runtime_stage0_clock.c','runtime_stage0_admission.c']
    for private, files in ((False,['runtime_stage0_validate_main.c']+common),
                           (True,['runtime_stage0_qualification_main.c','runtime_stage0_preparer.c','runtime_stage0_records.c','runtime_stage0_persistence.c','runtime_stage0_bootstrap.c','runtime_stage0_project_view.c']+common)):
        command = [compiler,'-std=c11','-Wall','-Wextra','-Werror','-O2']
        if private: command += ['-DRNR_STAGE0_PRIVATE_QUALIFICATION=1','-I',installed/'libmd']
        sources = [installed/name for name in files]
        if private: sources.append(installed/'libmd/sha2.c')
        run(command + sources + ['-o',root/('private' if private else 'validate')])
    run([compiler,'-std=c11','-Wall','-Wextra','-Werror','-O2',installed/'runtime_guardian.c','-o',root/'guardian'])


def check_setup(run, root, uv, wheel, env, version):
    home = root / 'setup-home'
    home.mkdir()
    cache = home / 'uv-cache'
    no_work = root / 'no-work'
    no_work.mkdir()
    marker = no_work / 'unexpected-call'
    for name in ('codex', 'gh'):
        executable = no_work / name
        executable.write_text(f'#!/bin/sh\ntouch "{marker}"\nexit 1\n')
        executable.chmod(0o700)
    setup_env = dict(env, HOME=str(home), UV_CACHE_DIR=str(cache),
                     PATH=str(no_work) + os.pathsep + env['PATH'])
    command = [uv, '--no-config', '--no-managed-python', '--offline', 'tool', 'run',
               '--python', sys.executable, '--from', wheel, 'agent-runner', 'setup',
               '--project', '.', '--wheel', wheel]
    skill = home / '.agents/skills/agent-runner/SKILL.md'
    with zipfile.ZipFile(wheel) as archive:
        bundled = archive.read('automation/skills/agent-runner/SKILL.md')
    environments = []
    for index in range(2):
        project = root / f'standalone{index}'
        project.mkdir()
        run(['git', 'init', '-q'], cwd=project, environment=setup_env)
        before = run(['git', 'status', '--porcelain', '--untracked-files=no'],
                     cwd=project, environment=setup_env)
        output = run(command, cwd=project, environment=setup_env)
        environment = project / '.agent-runner/venv'
        environments.append(environment)
        assert str(environment / 'bin/agent-runner') in output and str(skill) in output
        assert set((project / '.agent-runner').iterdir()) == {environment}
        assert run(['git', 'status', '--porcelain', '--untracked-files=no'],
                   cwd=project, environment=setup_env) == before
        installed = run([environment / 'bin/python', '-I', '-c',
                         'from importlib.metadata import version; '
                         'print(version("maxxab-agent-runner"))'], environment=setup_env)
        assert installed.strip() == version
        assert skill.read_bytes() == bundled and not skill.is_symlink()
        if index == 0:
            skill_identity = skill.stat().st_ino
            run(command, cwd=project, environment=setup_env)
        assert skill.stat().st_ino == skill_identity
    shutil.rmtree(environments[0])
    shutil.rmtree(cache)
    assert skill.stat().st_ino == skill_identity and skill.read_bytes() == bundled
    run([environments[1] / 'bin/agent-runner', '--help'], environment=setup_env)
    assert not marker.exists() and not (home / 'development-standards').exists()


def check_consumers(root, uv, wheel, distribution, version):
    env = {k: v for k, v in os.environ.items() if not k.startswith(('PYTHON', 'RUNNER_'))}
    env.update(GIT_CONFIG_GLOBAL='/dev/null', GIT_CONFIG_NOSYSTEM='1')

    def run(argv, *, cwd=root, expected=0, environment=None):
        result = subprocess.run([str(x) for x in argv], cwd=cwd, env=env if environment is None else environment,
                                capture_output=True, text=True, timeout=90)
        if result.returncode != expected:
            raise AssertionError((argv, result.returncode, result.stdout, result.stderr))
        return result.stdout

    check_setup(run, root, uv, wheel, env, version)
    first, second = (
        check_consumer(run, root, env, uv, wheel, distribution, version, index)
        for index in (1, 2)
    )
    for consumer, other in ((first, second), (second, first)):
        run([consumer.cli, 'doctor', '--project', consumer.project,
             '--enrollment', other.enrollment], expected=2)
        assert (consumer.project / '.agent-runner/automation.json').read_bytes() == consumer.configuration

    build_native(run, root, first.python)
    # Uninstall one project's package; other remains functional, owner config retained.
    run([uv, 'pip', 'uninstall', '--python', first.python, distribution])
    run([first.python, '-I', '-c',
         'import importlib.util; assert importlib.util.find_spec("automation") is None; assert importlib.util.find_spec("tools") is None'])
    assert first.enrollment.exists() and (first.project / '.agent-runner/automation.json').exists()
    assert json.loads(run([second.cli, 'doctor', '--project', second.project,
                           '--enrollment', second.enrollment]))['configuration_valid']


def main():
    wheel = Path(sys.argv[1]).resolve(strict=True)
    metadata = tomllib.loads((Path(__file__).resolve().parents[1] / 'pyproject.toml').read_text())['project']
    distribution, version = metadata['name'], metadata['version']
    uv = shutil.which('uv')
    if uv is None:
        raise RuntimeError('uv is required for this development check')
    check_archive(wheel)
    with tempfile.TemporaryDirectory(prefix='agent-runner-consumers-') as temporary:
        check_consumers(Path(temporary), uv, wheel, distribution, version)
    print(json.dumps(dict(status='PASS',wheel_sha256=hashlib.sha256(wheel.read_bytes()).hexdigest(),
                          consumers=2,native_builds=3,native_executed=False,
                          coverage=['standalone setup and durable user skill in two disposable Git roots',
                                    'isolated installed imports/resources','repeat install','invalid committed configuration and enrollment',
                                    'installed chat listing, credential isolation, model forwarding and fake child verification',
                                    'terminal noninteractive refusal and retired init refusal',
                                    'cross-project enrollment rejection','unsupported startup and advisory recovery',
                                    'same-version reviewed reinstall','uninstall retains config and other project'],
                          limitations=['No newer-version upgrade qualification','No supported service startup/stop',
                                       'No real workload or release qualification']),indent=2))


if __name__ == '__main__':
    main()
