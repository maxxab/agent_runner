"""Public CLI selects fresh live evidence through real fake-gh subprocesses."""
import io
import json
import os
import sys
import unittest
from unittest.mock import patch

from automation import cli
from automation.fresh_github import GitHub
from automation.supervised_run import _invoke
from tests import test_automation_fresh_work as fixtures
from tests.test_automation_fresh_github import issue, BASE


class Terminal(io.StringIO):
    def isatty(self):return True


class FreshCliTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ, {'GH_TOKEN': 'fixture-token'}))
        self.fixture=fixtures.FreshWorkTests('test_one_ephemeral_child_and_no_new_workflow_state')
        self.fixture.setUp();self.addCleanup(self.fixture.doCleanups)
        self.source=self.fixture
        self.gh=self.source.fixture.private/'gh'
        self.write_gh()
        self.args=['work','--project',str(self.source.repo),'--checks',str(self.source.checks)]

    def write_gh(self, numbers=(1,), *, open_issues=None):
        values=dict(self.source.values)
        values[BASE+'?state=open&per_page=100&page=1']=([issue(n) for n in numbers] if open_issues is None else open_issues)
        for n in numbers:values[BASE+f'/{n}/dependencies/blocked_by?per_page=100&page=1']=[]
        self.gh.write_text(f'#!{sys.executable}\nimport sys,json\nvalues=json.loads({json.dumps(values)!r})\nbody=values[sys.argv[-1]]\nprint("HTTP/2.0 200 OK\\r\\n\\r\\n"+json.dumps(body),end="")\n')
        self.gh.chmod(0o700)

    def call(self,args=None,answer='APPROVE\n1\nNONE\nAPPROVE\nAPPROVE\n',terminal=True,output=None):
        incoming=Terminal(answer) if terminal else io.StringIO(answer)
        output,error=output if output is not None else Terminal(),Terminal()
        with patch('sys.stdin',incoming),patch('sys.stdout',output),patch('sys.stderr',error), \
             patch('automation.fresh_work.socket.gethostname',return_value='test-host'):
            try:code=cli.main(args or self.args)
            except SystemExit as exc:code=exc.code
        return code,output.getvalue(),error.getvalue()

    def test_public_end_to_end_uses_issue_and_separate_approvals(self):
        code,out,err=self.call()
        self.assertEqual(code,0,err)
        self.assertIn('"status": "completed"',out)
        self.assertIn('Current decision',out)
        self.assertEqual(self.source.marker.read_text(),'x')

    def test_chat_starts_ranked_issue_without_input_or_checks_file(self):
        ranked = issue(1, labels=[{'name': 'ready'}, {'name': 'high'}])
        self.source.values[BASE+'/1'] = ranked
        self.write_gh(open_issues=[ranked])
        self.source.checks.unlink()
        clients = []

        def github_client(repository, *, env_file):
            client = GitHub(repository, env_file=env_file)
            clients.append(client)
            return client

        with (
            patch('automation.fresh_work.GitHub', side_effect=github_client),
            patch('automation.supervised_run._invoke', wraps=_invoke) as invoke,
        ):
            code, out, err = self.call(
                self.args[:3]+['--from-chat', '--priority', '--chat-model', 'invoking-chat-model'],
                answer='', terminal=False)
        self.assertEqual(code, 0, err)
        # Listing, priority dependencies, review, and the two launch rechecks.
        self.assertEqual([client.requests for client in clients], [1, 1, 3, 6])
        invoke.assert_called_once()
        command = invoke.call_args.args[0]
        self.assertNotIn('GH_TOKEN', invoke.call_args.kwargs['environment'])
        self.assertEqual(command[command.index('--model') + 1], 'invoking-chat-model')
        self.assertNotIn('--config', command)
        prompt = invoke.call_args.kwargs['input_bytes'].decode()
        self.assertIn('Derive and run appropriate local checks', prompt)
        self.assertIn('Report each check and its observed result', prompt)
        self.assertIn('stop for critical uncertainty', prompt)
        self.assertIn('Report significant progress, decisions, blockers and test results as they occur.', prompt)
        self.assertIn('The parent chat handles issue updates. Do not write to GitHub.', prompt)
        self.assertIn('"status": "agent_finished"', out)
        self.assertNotIn('APPROVE', out)
        self.assertEqual(self.source.marker.read_text(), 'x')

    def test_chat_uses_named_issue_and_refuses_a_missing_issue(self):
        args = self.args[:3]+['--from-chat', '--chat-model', 'invoking-chat-model', '--issue']
        code, _, _ = self.call(args+['2'], answer='', terminal=False)
        self.assertEqual(code, 2)
        self.assertFalse(self.source.marker.exists())
        code, out, err = self.call(args+['1'], answer='', terminal=False)
        self.assertEqual(code, 0, err)
        self.assertIn('"verification": "agent_report"', out)

    def test_chat_refuses_label_change_between_listing_and_review(self):
        self.write_gh(open_issues=[issue(1, labels=[{'name': 'ready'}, {'name': 'high'}])])
        args = self.args[:3]+['--from-chat', '--issue', '1', '--chat-model', 'invoking-chat-model']
        with patch('automation.supervised_run._invoke') as invoke:
            code, _, err = self.call(args, answer='', terminal=False)
        self.assertEqual(code, 2, err)
        self.assertIn('project or issue labels changed during selection', err)
        invoke.assert_not_called()

    def test_chat_with_no_ranked_issue_stops_before_launch(self):
        code, out, err = self.call(
            self.args[:3]+['--from-chat', '--priority', '--chat-model', 'invoking-chat-model'],
            answer='', terminal=False)
        self.assertEqual(code, 2, err)
        self.assertIn('no eligible issue', out)
        self.assertFalse(self.source.marker.exists())

    def test_chat_lists_issues_without_selecting_and_requires_a_choice_for_work(self):
        code, out, err = self.call(['issues', *self.args[1:3], '--from-chat'], answer='', terminal=False)
        self.assertEqual(code, 0, err)
        self.assertIn('"status": "listed"', out)
        self.assertNotIn('requires current owner review', out)
        code, _, err = self.call(self.args[:3]+['--from-chat'], answer='', terminal=False)
        self.assertEqual(code, 2)
        self.assertIn('explicit --issue or --priority choice', err)
        self.assertFalse(self.source.marker.exists())

    def test_chat_requires_a_model_before_launch(self):
        args = self.args[:3]+['--from-chat', '--issue', '1']
        code, out, err = self.call(args, answer='', terminal=False)
        self.assertEqual(code, 2)
        self.assertEqual(out, '')
        self.assertIn('--chat-model or --model', err)
        self.assertFalse(self.source.marker.exists())
        code, out, err = self.call(args+['--model', 'invalid model'], answer='', terminal=False)
        self.assertEqual(code, 2)
        self.assertEqual(out, '')
        self.assertIn('invalid Codex model identifier', err)
        self.assertFalse(self.source.marker.exists())

    def test_owner_model_overrides_chat_model(self):
        args = self.args[:3]+['--from-chat', '--issue', '1',
                              '--chat-model', 'invoking-chat-model', '--model', 'owner-model']
        with patch('automation.supervised_run._invoke', wraps=_invoke) as invoke:
            code, out, err = self.call(args, answer='', terminal=False)
        self.assertEqual(code, 0, err)
        invoke.assert_called_once()
        command = invoke.call_args.args[0]
        self.assertEqual(command[command.index('--model') + 1], 'owner-model')
        self.assertIn('"model": "owner-model"', out)

    def test_rejected_model_is_not_retried_with_a_different_model(self):
        args = self.args[:3]+['--from-chat', '--issue', '1', '--model', 'requested-model']
        with patch('automation.supervised_run._invoke', return_value=(1, False, True)) as invoke:
            code, out, _ = self.call(args, answer='', terminal=False)
        self.assertEqual(code, 2)
        self.assertIn('"status": "failed"', out)
        self.assertIn('"model": "requested-model"', out)
        invoke.assert_called_once()

    def test_issue_selection_alone_and_declines_do_not_launch(self):
        for answer in ['NO\n','APPROVE\n1\n','APPROVE\n1\nNONE\nNO\n',
                       'APPROVE\n1\nNONE\nAPPROVE\nNO\n']:
            with self.subTest(answer=answer):
                code,_,_=self.call(answer=answer)
                self.assertNotEqual(code,0)
                self.assertFalse(self.source.marker.exists())

    def test_priority_uses_configured_order_and_requires_execution_approval(self):
        ready = {'name': 'ready'}
        high = {'name': 'high'}
        normal = {'name': 'normal'}
        self.source.values[BASE+'/4'] = issue(4, labels=[ready, high])
        self.source.values[BASE+'/4/comments?per_page=100&page=1'] = [self.source.context_value]
        self.write_gh((1, 2, 3, 4, 5), open_issues=[
            issue(1, labels=[ready, normal]),
            issue(2, labels=[high]),
            issue(3, labels=[ready, high, normal]),
            issue(4, labels=[ready, high]),
            issue(5, labels=[ready, high]),
        ])
        code, out, err = self.call(answer='APPROVE\npriority\nNONE\nAPPROVE\nNO\n')
        self.assertEqual(code, 2, err)
        self.assertIn('"selection": "priority"', out)
        self.assertIn('"issue": 4', out)
        self.assertIn('execute-selected-issue', out)
        self.assertFalse(self.source.marker.exists())

    def test_priority_without_a_ranked_eligible_issue_declines(self):
        code, out, err = self.call(answer='APPROVE\npriority\n')
        self.assertEqual(code, 2, err)
        self.assertIn('no eligible issue with a configured priority', out)
        self.assertFalse(self.source.marker.exists())

    def test_refresh_never_reuses_an_old_selection(self):
        code,_,err=self.call(answer='APPROVE\n1\nNONE\nAPPROVE\nNO\n')
        self.assertEqual(code,2,err)
        self.write_gh((2,))
        code,out,err=self.call(answer='APPROVE\n1\n')
        self.assertEqual(code,2,err)
        self.assertIn('Issue 2',out)
        self.assertFalse(self.source.marker.exists())

    def test_issues_lists_without_selecting_or_launching(self):
        code,out,err=self.call(['issues','--project',str(self.source.repo)],answer='APPROVE\n')
        self.assertEqual(code,0,err)
        self.assertIn('"priority": "unknown"',out)
        self.assertIn('"selected": null',out)
        self.assertFalse(self.source.marker.exists())

    def test_nonterminal_input_refuses_before_inspection(self):
        code,_,err=self.call(terminal=False)
        self.assertEqual(code,2)
        self.assertIn('terminal',err)
        self.assertFalse(self.source.marker.exists())

    def test_lost_final_report_after_launch_is_unknown(self):
        class LostReport(Terminal):
            armed=False
            def write(self,value):
                result=super().write(value)
                if '"mode": "stateless"' in value and '"status": "completed"' in value:
                    self.armed=True
                return result
            def flush(self):
                if self.armed:raise OSError('report delivery lost')
        code,_,err=self.call(output=LostReport())
        self.assertEqual(self.source.marker.read_text(),'x')
        self.assertEqual(code,3,err)
        self.assertIn('"status": "unknown"',err)

    def test_short_final_report_write_preserves_launch_uncertainty(self):
        class ShortReport(Terminal):
            def write(self, value):
                return super().write(value[:-1])

        for started, code, status in ((False, 2, 'error'), (True, 3, 'unknown')):
            with self.subTest(started=started):
                with patch('automation.fresh_work.work', return_value=({'started': started}, 0)):
                    result, _, error = self.call(output=ShortReport())
                self.assertEqual(result, code)
                self.assertEqual(json.loads(error)['status'], status)
                self.assertIn('incomplete terminal report', error)

    def test_retired_commands_cannot_create_state_or_execute(self):
        for command in ('supervised-init','supervised-run'):
            args=[command,'--project',str(self.source.repo),'--enrollment',str(self.source.fixture.enrollment_path)]
            if command.endswith('run'):args+=['--task',str(self.source.checks),'--checks',str(self.source.checks)]
            code,out,err=self.call(args)
            self.assertEqual(code,2)
            self.assertIn('retired',err)
            self.assertFalse(self.source.marker.exists())
