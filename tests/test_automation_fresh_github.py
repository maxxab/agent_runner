"""Fresh GitHub evidence: never infer readiness from missing or partial reads."""
import importlib
import json
import os
from pathlib import Path
import tempfile
import subprocess
import sys
import unittest
from unittest.mock import patch

from automation.github import Response

REPO = 'example/project'
BASE = '/repos/example/project/issues'


def issue(number=1, **changes):
    item = dict(number=number, repository_url='https://api.github.com/repos/example/project',
                title=f'Issue {number}', body='Acceptance: update docs', state='open',
                labels=[{'name': 'ready'}], comments=1, updated_at='2026-12-01T00:00:00Z',
                created_at='2026-11-30T00:00:00Z', closed_at=None, state_reason=None)
    item.update(changes)
    return item


class FreshGitHubTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ, {'GH_TOKEN': 'fixture-inherited-token'}))

    def test_loads_default_token_only_for_gh(self):
        mod = self.module()
        with tempfile.TemporaryDirectory() as home, patch.dict(os.environ, {}, clear=True):
            shared = Path(home) / 'development-standards'
            shared.mkdir()
            (shared / '.env.local').write_text('UNRELATED_SECRET=do-not-load\nexport GH_TOKEN="fixture-token"\n')
            with patch.object(Path, 'home', return_value=Path(home)), \
                 patch('shutil.which', return_value='/fixture/gh'), \
                 patch.object(mod, 'command_output', return_value=(b'HTTP/2 200 OK\n\n[]', 0)) as command:
                mod.GitHub(REPO).get(BASE+'?state=open&per_page=100&page=1')
            self.assertEqual(command.call_args.kwargs['env']['GH_TOKEN'], 'fixture-token')
            self.assertNotIn('UNRELATED_SECRET', command.call_args.kwargs['env'])
            self.assertNotIn('GH_TOKEN', os.environ)

    def test_missing_authentication_explains_both_owner_options(self):
        mod = self.module()
        with tempfile.TemporaryDirectory() as home, patch.dict(os.environ, {}, clear=True), \
             patch.object(Path, 'home', return_value=Path(home)), \
             patch('shutil.which', return_value='/fixture/gh'), \
             patch.object(mod, 'command_output', return_value=(b'', 4)):
            with self.assertRaisesRegex(ValueError, 'gh auth login --hostname github.com --web --skip-ssh-key') as error:
                mod.GitHub(REPO).get(BASE+'?state=open&per_page=100&page=1')
        self.assertIn('--github-env-file', str(error.exception))

    def test_missing_shared_file_allows_stored_authentication(self):
        mod = self.module()
        with tempfile.TemporaryDirectory() as home, patch.dict(os.environ, {}, clear=True), \
             patch.object(Path, 'home', return_value=Path(home)), \
             patch('shutil.which', return_value='/fixture/gh'), \
             patch.object(mod, 'command_output', return_value=(b'HTTP/2 200 OK\n\n[]', 0)) as command:
            result = mod.GitHub(REPO).get(BASE+'?state=open&per_page=100&page=1')
        self.assertEqual(result.status, 200)
        self.assertNotIn('GH_TOKEN', command.call_args.kwargs['env'])

    def test_rejected_token_reports_options_without_response_details(self):
        mod = self.module()
        with patch('shutil.which', return_value='/fixture/gh'), \
             patch.object(mod, 'command_output', return_value=(b'HTTP/2 401 Unauthorized\n\nsecret-body', 1)):
            with self.assertRaisesRegex(ValueError, '--github-env-file') as error:
                mod.GitHub(REPO).get(BASE+'?state=open&per_page=100&page=1')
        self.assertNotIn('secret-body', str(error.exception))

    def test_owner_file_overrides_inherited_token(self):
        mod = self.module()
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / 'owner.env'
            path.write_text("GH_TOKEN='fixture-owner-token' # owner supplied\n")
            with patch('shutil.which', return_value='/fixture/gh'), \
                 patch.object(mod, 'command_output', return_value=(b'HTTP/2 200 OK\n\n[]', 0)) as command:
                mod.GitHub(REPO, env_file=path).get(BASE+'?state=open&per_page=100&page=1')
            self.assertEqual(command.call_args.kwargs['env']['GH_TOKEN'], 'fixture-owner-token')
            self.assertEqual(os.environ['GH_TOKEN'], 'fixture-inherited-token')
            path.write_text('GH_TOKEN=$(unsafe-secret-text)\n')
            with self.assertRaises(ValueError) as error:
                mod.GitHub(REPO, env_file=path)
            self.assertNotIn('unsafe-secret-text', str(error.exception))

    def module(self):
        self.assertTrue(Path('automation/fresh_github.py').exists(), 'fresh GitHub reader missing')
        return importlib.import_module('automation.fresh_github')

    def reader(self, values):
        def get(path):
            value = values[path]
            if isinstance(value, Response):
                return value
            return Response(200, json.dumps(value).encode(), {})
        return get

    def test_lists_all_open_issues_without_priority_selection(self):
        mod = self.module()
        values = {BASE+'?state=open&per_page=100&page=1': [issue(3), issue(1, labels=[{'name':'high'}, {'name':'normal'}]), issue(2, pull_request={})],
                  BASE+'/1/dependencies/blocked_by?per_page=100&page=1': [],
                  BASE+'/3/dependencies/blocked_by?per_page=100&page=1': Response(403,b'{}',{})}
        rows = mod.list_issues(REPO, self.reader(values), ('high','normal'), ('ready',))
        self.assertEqual([r['number'] for r in rows], [1,3])
        self.assertEqual(rows[0]['priority'], 'ambiguous')
        self.assertEqual(rows[1]['priority'], 'unknown')
        self.assertEqual(rows[1]['dependency_status'], 'not_checked')
        self.assertIn('readiness_label_missing', rows[0]['blockers'])

    def test_large_issue_list_uses_only_listing_pages(self):
        first = BASE + '?state=open&per_page=100&page=1'
        second = BASE + '?state=open&per_page=100&page=2'
        values = {
            first: Response(200, json.dumps([issue(n) for n in range(1, 101)]).encode(),
                            {'link': f'<https://api.github.com{second}>; rel="next"'}),
            second: [issue(n) for n in range(101, 151)],
        }
        rows = self.module().list_issues(REPO, self.reader(values))
        self.assertEqual(len(rows), 150)
        self.assertEqual(rows[-1]['dependency_status'], 'not_checked')

    def test_follows_github_cursor_on_selected_named_repository(self):
        first = BASE + '?state=open&per_page=100&page=1'
        second = BASE + '?state=open&per_page=100&page=2&after=abc%3D'
        link = ('<https://api.github.com/repositories/42/issues'
                '?state=open&per_page=100&page=2&after=abc%3D>; rel="next"')
        values = {first: Response(200, json.dumps([issue(1)]).encode(), {'link': link}),
                  second: [issue(2)]}
        rows = self.module().list_issues(REPO, self.reader(values))
        self.assertEqual([r['number'] for r in rows], [1, 2])

    def test_selected_context_reads_current_comments_and_dependencies(self):
        mod=self.module()
        get=self.reader({BASE+'/1':issue(), BASE+'/1/comments?per_page=100&page=1':[
            {'id':20,'body':'Current decision','user':{'login':'owner'},'updated_at':'2026-12-01T00:00:01Z'}],
            BASE+'/1/dependencies/blocked_by?per_page=100&page=1':[issue(2,state='closed',state_reason='completed')]})
        value=mod.issue_context(REPO,1,get)
        self.assertEqual(value['comments'][0]['body'],'Current decision')
        self.assertEqual(value['dependencies'][0]['number'],2)
        self.assertEqual(value['issue']['number'],1)

    def test_invalid_comment_author_fails_as_a_review_error(self):
        values = {BASE+'/1': issue(),
                  BASE+'/1/comments?per_page=100&page=1': [
                      {'id': 20, 'body': 'Comment', 'user': 'invalid shape'}]}
        with self.assertRaisesRegex(ValueError, 'comment author'):
            self.module().issue_context(REPO, 1, self.reader(values))

    def test_incomplete_advertised_comment_count_refuses(self):
        mod=self.module()
        values={BASE+'/1':issue(comments=2),
                BASE+'/1/comments?per_page=100&page=1':[
                    {'id':20,'body':'Only one','user':{'login':'owner'},'updated_at':'2026-12-01T00:00:01Z'}],
                BASE+'/1/dependencies/blocked_by?per_page=100&page=1':[]}
        with self.assertRaisesRegex(ValueError,'comment'):
            mod.issue_context(REPO,1,self.reader(values))

    def test_closed_selected_issue_and_duplicate_pages_refuse(self):
        mod=self.module()
        with self.assertRaises(ValueError):
            mod.issue_context(REPO,1,self.reader({BASE+'/1':issue(state='closed')}))
        first=BASE+'?state=open&per_page=100&page=1'
        next_path=BASE+'?state=open&per_page=100&page=2'
        values={first:Response(200,json.dumps([issue()]).encode(),{'link':f'<https://api.github.com{next_path}>; rel="next"'}),next_path:[issue()]}
        with self.assertRaises(ValueError):
            mod.list_issues(REPO,self.reader(values),(),())

    def test_page_limit_is_not_a_complete_list(self):
        mod=self.module()
        def get(path):
            page=int(path.rsplit('=',1)[1])
            return Response(200,b'[]',{'Link':f'<https://api.github.com{BASE}?state=open&per_page=100&page={page+1}>; rel="next"'})
        with self.assertRaises(ValueError):
            mod.list_issues(REPO,get,(),())

    def test_real_subprocess_transport_uses_fixed_get_and_no_disk_output(self):
        mod=self.module()
        with tempfile.TemporaryDirectory() as temp:
            executable=Path(temp)/'gh'
            executable.write_text('#!/usr/bin/python3\nimport sys\nassert sys.argv[1:7] == ["api","--hostname","github.com","--method","GET","--include"]\nassert "--cache" not in sys.argv\nprint("HTTP/2.0 200 OK\\r\\nContent-Type: application/json\\r\\n\\r\\n[]",end="")\n')
            executable.chmod(0o700)
            with patch('shutil.which',return_value=str(executable)):
                client=mod.GitHub(REPO)
            with patch('automation.fresh_github.time.monotonic', return_value=10**12):
                result=client.get(BASE+'?state=open&per_page=100&page=1')
            self.assertEqual(result.status,200)
            self.assertEqual(json.loads(result.body),[])
            self.assertEqual(sorted(p.name for p in Path(temp).iterdir()),['gh'])
            for path in ['/repos/foreign/project/issues', BASE+'/1/comments?per_page=100&page=1&token=bad', 'https://evil.test/']:
                with self.subTest(path=path),self.assertRaises(ValueError):
                    client.get(path)

    def test_noncompleted_and_foreign_dependencies_are_shown_as_blockers(self):
        mod=self.module()
        values={BASE+'?state=open&per_page=100&page=1':[issue()],
                BASE+'/1/dependencies/blocked_by?per_page=100&page=1':[
                    issue(2,state='closed',state_reason='not_planned'),
                    issue(3,state='closed',state_reason='completed',repository_url='https://api.github.com/repos/other/project')]}
        deps = mod._dependencies(REPO, 1, self.reader(values))
        blockers = mod.dependency_blockers(REPO, deps)
        self.assertIn('dependency_not_completed:example/project#2', blockers)
        self.assertIn('dependency_outside_scope:other/project#3', blockers)

    def test_reaped_child_is_not_signalled_after_wait_interrupt(self):
        mod=self.module()
        original=subprocess.Popen
        class InterruptAfterWait(original):
            interrupted=False
            def wait(self,*args,**kwargs):
                value=super().wait(*args,**kwargs)
                if not self.interrupted:
                    self.interrupted=True
                    raise KeyboardInterrupt()
                return value
        with patch('automation.fresh_github.subprocess.Popen',InterruptAfterWait), \
             patch('automation.fresh_github.os.killpg',side_effect=AssertionError('signal after reap')):
            with self.assertRaises(KeyboardInterrupt):
                mod.command_output([sys.executable,'-c','pass'])

    def test_transport_bounds_output_and_suppresses_stderr(self):
        mod=self.module()
        with tempfile.TemporaryDirectory() as temp:
            executable=Path(temp)/'gh'
            executable.write_text('#!/usr/bin/python3\nimport os\nos.write(2,b"secret")\nos.write(1,b"x"*1100000)\n')
            executable.chmod(0o700)
            with patch('shutil.which',return_value=str(executable)):
                client=mod.GitHub(REPO)
            with self.assertRaises(ValueError) as error:
                client.get(BASE+'/1')
            self.assertNotIn('secret',str(error.exception))
