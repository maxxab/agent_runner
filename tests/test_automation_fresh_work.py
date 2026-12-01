"""Stateless review and execution against disposable source and fake children."""
import importlib
import json
import os
from pathlib import Path
import sys
import subprocess
import unittest
from unittest.mock import patch

from tests import test_automation_config as config_fixtures
from tests.test_automation_fresh_github import issue, BASE
from automation.github import Response


class FreshWorkTests(unittest.TestCase):
    def test_index_fingerprint_keeps_non_utf8_paths_reviewable(self):
        captured = self.review()
        self.assertNotIn('index', captured.local)
        self.assertRegex(captured.local['index_sha256'], r'^[a-f0-9]{64}$')
        path = os.fsencode(self.repo) + b'/filename-\xff'
        with open(path, 'wb') as stream:
            stream.write(b'trial file')
        self.fixture.git('add', '--all')
        updated = self.review()
        self.assertNotEqual(updated.local['index_sha256'], captured.local['index_sha256'])
        self.assertIn(r'filename-\udcff', self.module().render(updated))

    def setUp(self):
        self.fixture=config_fixtures.ConfigTests('test_reads_approved_commit_not_working_tree_configuration')
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.repo=self.fixture.repo
        self.fixture.git('remote','add','origin','https://github.com/example/project.git')
        self.checks=self.fixture.private/'checks.json'
        self.checks.write_text(json.dumps(dict(schema_version=1,codex_timeout_seconds=3,
            check_timeout_seconds=3,checks={'unit':[sys.executable,'-c','pass']})))
        self.codex=self.fixture.private/'codex'
        self.marker=self.fixture.private/'invocations'
        self.args=self.fixture.private/'argv.json'
        self.codex.write_text(f'''#!{sys.executable}
import os,sys,json
from pathlib import Path
assert 'GH_TOKEN' not in os.environ and 'GITHUB_TOKEN' not in os.environ
if '--help' in sys.argv:
 print('--ephemeral --disable'); sys.exit(0)
if 'features' in sys.argv:
 print('memories stable false\\nexternal_agent_memory_import stable false');sys.exit(0)
Path({str(self.marker)!r}).open('a').write('x')
Path({str(self.args)!r}).write_text(json.dumps(sys.argv[1:]))
text=sys.stdin.read()
assert 'Acceptance: update docs' in text and 'Current decision' in text
assert 'Do not use or write' in text
''')
        self.codex.chmod(0o700)
        self.path_patch=patch.dict(os.environ,PATH=str(self.fixture.private)+os.pathsep+os.environ['PATH'])
        self.path_patch.start();self.addCleanup(self.path_patch.stop)
        self.context_value=dict(body='Current decision',id=20,user={'login':'owner'},updated_at='2026-12-01T00:00:01Z')
        self.values={BASE+'/1':issue(),BASE+'/1/comments?per_page=100&page=1':[self.context_value],
                     BASE+'/1/dependencies/blocked_by?per_page=100&page=1':[]}
        self.get=lambda path:Response(200,json.dumps(self.values[path]).encode(),{})

    def test_inherited_tokens_stay_out_of_codex_probes_and_work(self):
        with patch.dict(os.environ, {'GH_TOKEN': 'fixture-token', 'GITHUB_TOKEN': 'fixture-other-token'}):
            result = self.execute(self.review())
        self.assertEqual(result['status'], 'completed')

    def module(self):
        self.assertTrue(Path('automation/fresh_work.py').exists(),'fresh work flow missing')
        return importlib.import_module('automation.fresh_work')

    def review(self,paths=()):
        with patch('automation.fresh_work.socket.gethostname',return_value='test-host'):
            return self.module().review(self.repo,self.checks,1,self.get,related_paths=paths)

    def execute(self,captured):
        with patch('automation.fresh_work.socket.gethostname',return_value='test-host'):
            with open(os.devnull,'wb') as output:
                return self.module().execute(captured,self.get,output_fd=output.fileno())

    def test_fresh_head_ignores_old_private_enrollment(self):
        self.module()
        from automation.config import load_current_context
        self.fixture.git('commit','--allow-empty','-qm','New source')
        current=load_current_context(self.repo,host_id='test-host')
        self.assertNotEqual(current.base_revision,self.fixture.revision)
        self.assertEqual(current.approvals,())
        self.assertEqual(current.accepted_dependencies,())

    def test_one_ephemeral_child_and_no_new_workflow_state(self):
        mod=self.module()
        captured=self.review()
        before=set(self.fixture.base.rglob('*'))
        with patch('automation.supervised_state.open_project',side_effect=AssertionError('legacy state access')):
            result=self.execute(captured)
        self.assertEqual(result['status'],'completed')
        self.assertTrue(result['review_required'])
        self.assertEqual(self.marker.read_text(),'x')
        argv=json.loads(self.args.read_text())
        self.assertIn('--ephemeral',argv)
        self.assertIn('memories',argv)
        self.assertIn('external_agent_memory_import',argv)
        self.assertNotIn('resume',argv)
        added=set(self.fixture.base.rglob('*'))-before
        self.assertEqual(added,{self.marker,self.args})

    def test_comment_change_refuses_launch(self):
        captured=self.review()
        self.context_value['body']='Changed after approval'
        with self.assertRaisesRegex(ValueError,'changed'):
            self.execute(captured)
        self.assertFalse(self.marker.exists())

    def test_local_change_and_changed_checks_refuse_launch(self):
        captured=self.review()
        (self.repo/'new.txt').write_text('Unreviewed')
        with self.assertRaises(ValueError):self.execute(captured)
        (self.repo/'new.txt').unlink()
        self.checks.write_text('{}')
        with self.assertRaises(ValueError):self.execute(captured)
        self.assertFalse(self.marker.exists())

    def test_review_does_not_refresh_git_index_on_disk(self):
        index = self.repo / '.git/index'
        before = index.read_bytes()
        # Change the stat cache inputs without changing the file's contents.
        os.utime(self.repo / 'docs/prd.md', ns=(1700000000000000000, 1700000000000000000))
        captured = self.review()
        self.assertFalse(captured.local['status'])
        self.assertTrue(index.read_bytes() == before, 'review rewrote the Git index')

    def test_dirty_review_reports_current_changes_but_cannot_execute(self):
        (self.repo/'docs/prd.md').write_text('Current unfinished changes')
        (self.repo/'new.txt').write_text('Untracked')
        captured=self.review()
        self.assertIn('Current unfinished changes',captured.local['diff'])
        self.assertIn('new.txt',captured.local['status'])
        with self.assertRaisesRegex(ValueError,'clean'):
            self.execute(captured)

    def test_history_starts_at_head_and_includes_at_most_five_commits(self):
        for n in range(7):self.fixture.git('commit','--allow-empty','-qm',f'Work on #1 step {n}')
        self.fixture.git('commit','--allow-empty','-qm','Unrelated #12')
        captured=self.review()
        self.assertEqual(len(captured.history),5)
        self.assertEqual(captured.history[0]['commit'], captured.context.base_revision)
        self.assertIn('Unrelated #12', captured.history[0]['patch'])
        self.assertTrue(all('Work on #1' in row['patch'] for row in captured.history[1:]))

    def test_linked_document_and_unsafe_path(self):
        self.values[BASE+'/1']['body']='Acceptance: update docs [Plan](docs/prd.md) [external](https://example.invalid/plan)'
        captured=self.review()
        self.assertEqual(captured.documents['docs/prd.md'],'Requirements fixture')
        self.assertIn('https://example.invalid/plan',captured.unresolved_links)
        with self.assertRaises(ValueError):self.review(('../outside',))

    def test_autolinks_and_reference_plans_are_read_or_reported(self):
        (self.repo/'docs/linked.md').write_text('Important current plan')
        self.fixture.git('add','docs/linked.md');self.fixture.git('commit','-qm','Linked plan')
        head = self.review().context.base_revision
        for body in [f'<https://github.com/example/project/blob/{head}/docs/linked.md>',
                     '[plan][design]\n\n[design]: docs/linked.md']:
            with self.subTest(body=body):
                self.values[BASE+'/1']['body']=body
                captured=self.review()
                self.assertEqual(captured.documents.get('docs/linked.md'),'Important current plan')
        branch_link = 'https://github.com/example/project/blob/main/docs/linked.md'
        self.values[BASE+'/1']['body'] = f'<{branch_link}>'
        captured = self.review()
        self.assertNotIn('docs/linked.md', captured.documents)
        self.assertIn(branch_link, captured.unresolved_links)
        self.values[BASE+'/1']['body']='<https://example.invalid/required-plan>'
        self.assertIn('https://example.invalid/required-plan',self.review().unresolved_links)

    def test_link_review_does_not_crawl_entire_readme_and_nested_docs(self):
        (self.repo/'README.md').write_text('\n'.join(f'[reference](doc-{n}.md)' for n in range(60)))
        (self.repo/'docs/linked.md').write_text('See [nested](nested.md)')
        self.fixture.git('add','README.md','docs/linked.md')
        self.fixture.git('commit','-qm','Document links')
        self.values[BASE+'/1']['body'] = 'See [instructions](docs/linked.md)'
        captured = self.review()
        self.assertIn('README.md', captured.documents)
        self.assertIn('docs/linked.md', captured.documents)
        self.assertNotIn('docs/nested.md', captured.unresolved_links)

    def test_open_or_unknown_dependencies_refuse_launch(self):
        self.values[BASE+'/1/dependencies/blocked_by?per_page=100&page=1']=[issue(2)]
        with self.assertRaisesRegex(ValueError,'dependenc'):self.execute(self.review())
        def denied(path):
            if 'blocked_by' in path:return Response(403,b'{}',{})
            return self.get(path)
        with patch('automation.fresh_work.socket.gethostname',return_value='test-host'):
            captured=self.module().review(self.repo,self.checks,1,denied)
            with self.assertRaises(ValueError):
                with open(os.devnull,'wb') as output:self.module().execute(captured,denied,output_fd=output.fileno())
        self.assertFalse(self.marker.exists())

    def test_live_lock_creates_no_file_and_releases(self):
        mod=self.module()
        before=set(self.fixture.base.rglob('*'))
        with mod.live_lock('example/project'):
            with self.assertRaisesRegex(ValueError,'active'):
                with mod.live_lock('example/project'):pass
        with mod.live_lock('example/project'):pass
        self.assertEqual(before,set(self.fixture.base.rglob('*')))

    def test_change_at_final_launch_recheck_refuses(self):
        captured=self.review()
        count=0
        original=self.get
        def get(path):
            nonlocal count
            if path==BASE+'/1':
                count+=1
                if count==2:self.values[path]['body']='Changed immediately before launch'
            return original(path)
        self.get=get
        with self.assertRaisesRegex(ValueError,'changed'):self.execute(captured)
        self.assertFalse(self.marker.exists())

    def test_local_change_during_last_remote_refresh_refuses(self):
        captured=self.review()
        count=0
        original=self.get
        def get(path):
            nonlocal count
            if path==BASE+'/1':
                count+=1
                if count==2:(self.repo/'unreviewed.txt').write_text('changed during remote refresh')
            return original(path)
        self.get=get
        with self.assertRaisesRegex(ValueError,'changed'):self.execute(captured)
        self.assertFalse(self.marker.exists())

    def test_check_failure_stops_later_checks_and_preserves_requested_settings(self):
        self.fixture.config['required_checks']=['first','second']
        (self.repo/'.agent-runner/automation.json').write_text(json.dumps(self.fixture.config))
        self.fixture.git('add','.agent-runner/automation.json')
        self.fixture.git('commit','-qm','Current check declarations')
        later=self.fixture.private/'later-check'
        self.checks.write_text(json.dumps(dict(schema_version=1,codex_timeout_seconds=3,
            check_timeout_seconds=3,codex_model='requested-model',codex_reasoning_effort='medium',
            checks={'first':[sys.executable,'-c','raise SystemExit(7)'],
                    'second':[sys.executable,'-c',f'open({str(later)!r},"w").write("bad")']})))
        result=self.execute(self.review())
        self.assertEqual(result['status'],'failed')
        self.assertEqual(result['checks'],[('first',7)])
        self.assertFalse(later.exists())
        argv=json.loads(self.args.read_text())
        self.assertIn('requested-model',argv)
        self.assertIn('model_reasoning_effort="medium"',argv)

    def test_final_git_timeout_after_launch_reports_unknown(self):
        captured = self.review()
        mod = self.module()
        observe = mod._local

        def lose_final_observation(*args):
            if self.marker.exists():
                raise subprocess.TimeoutExpired(['git', 'status'], 10)
            return observe(*args)

        with patch.object(mod, '_local', side_effect=lose_final_observation):
            result = self.execute(captured)
        self.assertTrue(result['started'])
        self.assertEqual(result['status'], 'unknown')
        self.assertEqual(result['checks'], [('unit', 0)])

    def test_unexpected_head_change_after_launch_reports_unknown(self):
        captured = self.review()
        mod = self.module()
        observe = mod._local

        def changed_head(*args):
            final = observe(*args)
            if self.marker.exists():
                final['head'] = 'unexpected-head'
            return final

        with patch.object(mod, '_local', side_effect=changed_head):
            result = self.execute(captured)
        self.assertEqual(result['status'], 'unknown')
        self.assertIn('HEAD', result['final']['error'])

    def test_timeout_has_no_saved_gate_or_check_execution(self):
        self.codex.write_text(self.codex.read_text()+'\nimport time; time.sleep(10)\n')
        data=json.loads(self.checks.read_text());data['codex_timeout_seconds']=1
        self.checks.write_text(json.dumps(data))
        captured=self.review()
        before=set(self.fixture.base.rglob('*'))
        result=self.execute(captured)
        self.assertEqual(result['status'],'unknown')
        self.assertEqual(result['checks'],[])
        self.assertEqual(set(self.fixture.base.rglob('*'))-before,{self.marker,self.args})

    def test_explicit_untracked_text_is_reviewed_without_following_symlinks(self):
        (self.repo/'new.txt').write_text('Current untracked text')
        captured=self.review(('new.txt',))
        self.assertEqual(captured.documents['new.txt'],'Current untracked text')
        (self.repo/'outside').symlink_to(self.fixture.private,target_is_directory=True)
        (self.fixture.private/'secret.txt').write_text('Must not read')
        captured=self.review(('outside/secret.txt',))
        self.assertNotIn('outside/secret.txt',captured.documents)
        self.assertIn('outside/secret.txt',captured.unresolved_links)

    def test_unsupported_cli_flags_refuse_before_task(self):
        self.codex.write_text(f'#!{sys.executable}\nprint("old help")\n')
        with self.assertRaisesRegex(ValueError,'ephemeral'):self.review()
        self.assertFalse(self.marker.exists())
