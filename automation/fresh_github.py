"""Fresh, bounded GitHub GETs using the operator's existing gh authentication.

No tokens, snapshots, task history or response logs are written by this module.
"""
import os
from pathlib import Path
import re
import selectors
import shutil
import signal
import stat
import subprocess
import time

from .contracts import integer, load_json, repository, string
from .github import Response, _pages, _key


_AUTH_HELP = (
    'GitHub authentication is unavailable or was rejected. Ask the project owner for '
    'an environment file containing GH_TOKEN (--github-env-file PATH), or sign in '
    'on Ubuntu with gh auth login --hostname github.com --web --skip-ssh-key.'
)


class _AuthenticationError(ValueError):
    pass


def _file_token(path):
    """Read a single literal assignment without sourcing the environment file."""
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
        with os.fdopen(fd, 'rb') as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise ValueError
            raw = stream.read(131073)
        if len(raw) > 131072:
            raise ValueError
        values = []
        for line in raw.decode('utf-8-sig').splitlines():
            assignment = re.match(r'^\s*(?:export\s+)?GH_TOKEN\s*=(.*)$', line)
            if not assignment:
                continue
            value = assignment[1].strip()
            if not value or value.startswith('#'):
                values.append('')
                continue
            literal = re.fullmatch(r"""(['"]?)([A-Za-z0-9_-]{0,1024})\1(?:[ \t]+#.*)?""", value)
            if literal is None:
                raise ValueError
            values.append(literal[2])
        if len(values) > 1:
            raise ValueError
        return (values[0] or None) if values else None
    except FileNotFoundError:
        return None
    except (OSError, ValueError):
        raise _AuthenticationError('Could not read a single literal GH_TOKEN from the environment file. '
                                   + _AUTH_HELP) from None


def command_output(argv, *, env=None, timeout=10, limit=1048576):
    """Read bounded stdout in memory; discard stderr, never use a shell or file."""
    process = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                               stderr=subprocess.DEVNULL, env=env, start_new_session=True)
    output = bytearray()
    deadline = time.monotonic() + timeout
    try:
        with selectors.DefaultSelector() as selector:
            selector.register(process.stdout, selectors.EVENT_READ)
            while selector.get_map():
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise ValueError('command exceeded its time limit')
                for key, _ in selector.select(min(remaining, 0.2)):
                    chunk = os.read(key.fd, min(65536, limit + 1 - len(output)))
                    if not chunk:
                        selector.unregister(key.fileobj)
                    else:
                        output.extend(chunk)
                        if len(output) > limit:
                            raise ValueError('command output exceeds review limit')
        code = process.wait(timeout=max(0.001, deadline-time.monotonic()))
        return bytes(output), code
    except BaseException:
        # This process group is still owned and unreaped here. No containment claim.
        if process.returncode is None:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        process.wait()
        raise
    finally:
        process.stdout.close()


class GitHub:
    def __init__(self, selected_repository, *, env_file=None):
        self.repository = repository(selected_repository)
        self.executable = shutil.which('gh')
        if not self.executable:
            raise ValueError('GitHub CLI is unavailable on this host')
        self.env = dict(os.environ)
        self.env.pop('GH_DEBUG', None)
        self.env.update(GH_PROMPT_DISABLED='1', GH_PAGER='cat', GH_NO_UPDATE_NOTIFIER='1')
        if env_file is not None:
            token = _file_token(env_file)
            if token is None:
                raise _AuthenticationError('The specified environment file has no GH_TOKEN. ' + _AUTH_HELP)
            self.env['GH_TOKEN'] = token
        elif not (self.env.get('GH_TOKEN') or self.env.get('GITHUB_TOKEN')):
            token = _file_token(Path.home() / 'development-standards' / '.env.local')
            if token is not None:
                self.env['GH_TOKEN'] = token
        self.remaining_seconds = 120
        self.requests = 0

    def get(self, path):
        prefix = '/repos/' + self.repository + '/issues'
        tail = path[len(prefix):] if isinstance(path, str) and path.startswith(prefix) else None
        if tail is None or not re.fullmatch(
                r'(?:\?state=open&per_page=100&page=[1-9][0-9]?(?:&after=(?:[A-Za-z0-9_-]|%2B|%2F|%3D){1,1024})?|/[1-9][0-9]{0,9}'
                r'(?:/(?:comments|dependencies/blocked_by)\?per_page=100&page=[1-9][0-9]?)?)', tail):
            raise ValueError('GitHub route is outside the selected read-only scope')
        self.requests += 1
        remaining = self.remaining_seconds
        if self.requests > 128 or remaining <= 0:
            raise ValueError('GitHub review request budget exhausted; start a fresh review')
        started = time.monotonic()
        try:
            raw, code = command_output(
                [self.executable, 'api', '--hostname', 'github.com', '--method', 'GET', '--include',
                 '-H', 'Accept: application/vnd.github+json', path], env=self.env, timeout=min(10,remaining))
            if code == 4:
                raise _AuthenticationError(_AUTH_HELP)
            header, body = re.split(b'\r?\n\r?\n', raw, maxsplit=1)
            lines = header.decode('ascii').splitlines()
            match = re.fullmatch(r'HTTP/[0-9.]+ ([0-9]{3})(?: .*)?', lines[0])
            if not match:
                raise ValueError('invalid HTTP status')
            status = int(match[1])
            if status == 401:
                raise _AuthenticationError(_AUTH_HELP)
            if code and status < 400:
                raise ValueError('GitHub CLI failed')
            headers = {}
            for line in lines[1:]:
                name, value = line.split(':', 1)
                name = name.strip().lower()
                if name in headers:
                    raise ValueError('duplicate header')
                # Only pagination is used; never expose cookies or auth headers.
                if name == 'link':
                    headers[name] = value.strip()
            return Response(status, body, headers)
        except _AuthenticationError:
            raise
        except (OSError, ValueError, IndexError, subprocess.SubprocessError):
            raise ValueError('GitHub GET failed or exceeded its review limits; no cached fallback') from None
        finally:
            # Charge network/process work, never the owner's time reading a prompt.
            self.remaining_seconds -= max(0, time.monotonic() - started)


def _issue(item, repo):
    if not isinstance(item, dict) or _key(item).split('#',1)[0].lower() != repo.lower():
        raise ValueError('issue repository differs from selected repository')
    number = integer(item.get('number'), 2147483647)
    title = string(item.get('title'))
    body = '' if item.get('body') is None else item['body']
    if not isinstance(body, str) or len(body.encode('utf-8')) > 131072:
        raise ValueError('issue text exceeds review limit')
    if item.get('state') not in ('open','closed'):
        raise ValueError('invalid issue state')
    labels = item.get('labels')
    if not isinstance(labels, list) or len(labels)>1000:
        raise ValueError('invalid issue labels')
    names = [string(value.get('name')) for value in labels if isinstance(value,dict)]
    if len(names)!=len(labels):
        raise ValueError('invalid issue label')
    title.encode('utf-8')
    return dict(repository=repo, number=number, title=title, body=body,
                state=item['state'], state_reason=item.get('state_reason'),
                updated_at=item.get('updated_at'), closed_at=item.get('closed_at'), labels=names)


def _dependencies(repo, number, get):
    path = f'/repos/{repo}/issues/{number}/dependencies/blocked_by?per_page=100'
    unavailable = False
    def read(route):
        nonlocal unavailable
        response = get(route)
        if response.status in (403,404,410):
            unavailable = True
        return response
    try:
        raw = _pages(path, read, github_links=True)
    except ValueError:
        if unavailable:
            return None
        raise
    values = []
    seen = set()
    for item in raw:
        key = _key(item)
        if key in seen:
            raise ValueError('duplicate dependency')
        seen.add(key)
        dep_repo = key.split('#',1)[0]
        values.append(_issue(item, dep_repo))
    return values


def dependency_blockers(repo, dependencies):
    if dependencies is None:
        return ['dependencies_unknown']
    blockers = []
    for dependency in dependencies:
        key = f"{dependency['repository']}#{dependency['number']}"
        if dependency['repository'].lower() != repo.lower():
            blockers.append('dependency_outside_scope:' + key)
        if dependency['state'] != 'closed' or dependency['state_reason'] != 'completed':
            blockers.append('dependency_not_completed:' + key)
    return blockers


def priority_candidate(repo, rows, priorities, get):
    ranks = {label: rank for rank, label in enumerate(priorities)}
    candidates = [row for row in rows if not row['blockers'] and len(row['priority_labels']) == 1]
    candidates.sort(key=lambda row: (ranks[row['priority_labels'][0]], row['number']))
    for row in candidates:
        if not dependency_blockers(repo, _dependencies(repo, row['number'], get)):
            return row
    return None


def list_issues(repo, get, priorities=(), readiness_labels=()):
    repo = repository(repo)
    raw = _pages(f'/repos/{repo}/issues?state=open&per_page=100', get, github_links=True)
    rows, seen = [], set()
    for item in raw:
        if 'pull_request' in item:
            continue
        value = _issue(item, repo)
        if value['state'] != 'open' or value['number'] in seen:
            raise ValueError('closed or duplicate issue in open listing; refresh required')
        seen.add(value['number'])
        matches = [label for label in priorities if label in value['labels']]
        blockers = []
        if not set(readiness_labels).issubset(value['labels']):
            blockers.append('readiness_label_missing')
        rows.append(dict(number=value['number'],title=value['title'],
                         priority=matches[0] if len(matches)==1 else 'ambiguous' if matches else 'unknown',
                         priority_labels=matches, priority_source='configured issue labels; Projects priority unknown',
                         labels=value['labels'], blockers=blockers, dependency_status='not_checked'))
    return sorted(rows,key=lambda row:row['number'])


def issue_context(repo, number, get):
    repo = repository(repo)
    number = integer(number,2147483647)
    base = f'/repos/{repo}/issues/{number}'
    response = get(base)
    if response.status != 200:
        raise ValueError('selected issue is unavailable')
    raw = load_json(response.body,max_bytes=1048576)
    selected = _issue(raw,repo)
    if selected['number']!=number or selected['state']!='open' or 'pull_request' in raw:
        raise ValueError('selected issue is not the current open issue')
    comments = _pages(base+'/comments?per_page=100', get, github_links=True)
    advertised = raw.get('comments')
    if type(advertised) is not int or advertised < 0 or advertised != len(comments):
        raise ValueError('selected issue comment evidence is incomplete or changed; refresh required')
    normalized, seen = [],set()
    for comment in comments:
        identity = integer(comment.get('id'), 2**63-1)
        body = comment.get('body')
        if identity in seen or not isinstance(body,str) or len(body.encode('utf-8'))>131072:
            raise ValueError('invalid, duplicate or oversized issue comment')
        seen.add(identity)
        user = comment.get('user')
        if not isinstance(user, dict):
            raise ValueError('invalid or unavailable issue comment author')
        normalized.append(dict(id=identity,body=body,author=string(user.get('login')),
                               updated_at=comment.get('updated_at')))
    return dict(issue=selected, comments=normalized, dependencies=_dependencies(repo,number,get))
