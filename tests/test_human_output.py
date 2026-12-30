"""``--format markdown`` on the task verbs and ``status`` for every task (first-run journey T5, R5).

JSON stays the default. Markdown is the same envelope printed for people, and
its exit code is the one the JSON path returns: the parity cases below run each
verb both ways on one fixture.
"""
# qualify: platform

import html
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

from attune_harness.cli import main
from attune_harness.human_output import VERBS, markdown

NATIVE_TEST = pytest.mark.skipif(os.name not in ('posix', 'nt'), reason='Testing requires a native execution profile')


def both(capsys, argv):
    """Run ``argv`` as JSON and as Markdown; return (json code, envelope, markdown code, text)."""
    code = main(argv)
    envelope = json.loads(capsys.readouterr().out)
    rendered = main([*argv, '--format', 'markdown'])
    return code, envelope, rendered, capsys.readouterr().out


def repository(root):
    root.mkdir()
    (root / 'tests').mkdir()
    (root / 'calc.py').write_text('def add(a, b):\n    return a + b\n', encoding='utf-8')
    (root / 'tests' / 'test_calc.py').write_text('from calc import add\n\n\ndef test_add():\n    assert add(1, 1) == 2\n',
                                                 encoding='utf-8')
    git = ['git', '-C', str(root), '-c', 'commit.gpgsign=false', '-c', 'user.name=t', '-c', 'user.email=t@example.invalid']
    subprocess.run(['git', 'init', '-q', str(root)], check=True)
    subprocess.run([*git, 'add', '.'], check=True)
    subprocess.run([*git, 'commit', '-qm', 'base'], check=True)
    (root / 'calc.py').write_text('def add(a, b):\n    return b + a\n', encoding='utf-8')
    return root


def test_every_task_verb_takes_the_option_with_json_as_default():
    from attune_harness.cli import build_parser
    parser = build_parser()
    commands = parser._subparsers._group_actions[0].choices
    for verb in VERBS:
        option = next(a for a in commands[verb]._actions if '--format' in a.option_strings)
        assert option.default == 'json' and tuple(option.choices) == ('json', 'markdown'), verb


def test_markdown_prefers_the_envelopes_own_text():
    text = markdown({'status': 'draft', 'presentation': {'markdown': '## Test this change\n\nbody\n'},
                     'record_path': '/tmp/r.json'})
    assert text == '## Test this change\n\nbody\n\n**Saved record:** /tmp/r.json\n'


def test_markdown_without_text_renders_status_error_and_next_action():
    text = markdown({'status': 'failed', 'operation': 'task-intake',
                     'error': {'type': 'ValueError', 'detail': 'No participant registry'},
                     'next_action': 'Run init'})
    assert text.splitlines() == ['## task-intake', '', '**Status:** failed', '',
                                 '**Refused (ValueError):** No participant registry', '', '**Next:** Run init']


def test_saved_repair_draft_shows_frozen_scope_in_markdown(tmp_path, capsys):
    from attune_harness.task_contract import create_repair_task

    checkout = tmp_path / 'checkout'
    checkout.mkdir()
    (checkout / '.git').mkdir()
    (checkout / 'source.py').write_text('value = 1\n', encoding='utf-8')
    (checkout / 'probe.py').write_text('raise AssertionError\n', encoding='utf-8')
    registry = tmp_path / 'participants.json'
    registry.write_text(json.dumps({'schema_version': 1, 'participants': {
        'worker': {'adapter': 'deterministic', 'tools': [], 'max_turns': 1, 'max_tool_calls': 0}
    }}), encoding='utf-8')
    environment = {'PYTHONDONTWRITEBYTECODE': '1', 'PYTHONNOUSERSITE': '1'}
    if os.name == 'nt':
        environment['SystemRoot'] = os.environ['SystemRoot']
    probe = {'argv': [sys.executable, 'probe.py', 'one argument'], 'cwd': '.', 'timeout': 10,
             'max_output_bytes': 4096, 'environment': environment, 'oracle_paths': ['probe.py']}
    directory = tmp_path / 'draft'
    draft = create_repair_task(tmp_path, registry, goal='Correct the value', checkout=checkout,
                               allowed=['source.py'], probe=probe, worker='worker', review='none',
                               criteria='Pass the frozen probe', directory=directory)
    before = (directory / 'record.json').read_bytes()
    assert main(['status', str(directory), '--format', 'markdown']) == 0
    text = capsys.readouterr().out
    assert '**Allowed repair files**\n\n    ["source.py"]' in text
    assert '**Probe command (argument array)**\n\n    ' + json.dumps(probe['argv'], ensure_ascii=False) in text
    assert '**Probe executable SHA-256**\n\n    ' + draft['request']['repair']['scope']['executable_sha256'] in text
    assert (directory / 'record.json').read_bytes() == before


def test_legacy_review_status_names_the_record_it_opened(tmp_path, capsys, monkeypatch):
    from attune_harness.review_store import checkpoint_digest

    tmp_path = tmp_path.resolve()
    fixture = Path(__file__).parent / 'fixtures/compat-1.0/files/review-completed/record.json'
    legacy = json.loads(fixture.read_bytes())
    opened_dir = tmp_path / 'copied `review`'
    opened_dir.mkdir()
    opened = opened_dir / 'record.json'
    historical_dir = tmp_path / 'historical location'
    historical_dir.mkdir()
    historical = historical_dir / 'record.json'
    legacy['record_path'] = str(historical)
    other = dict(legacy, run_id='different-review')
    other['checkpoint_digest'] = checkpoint_digest(other)
    historical.write_text(json.dumps(other), encoding='utf-8')
    legacy['checkpoint_digest'] = checkpoint_digest(legacy)
    opened.write_text(json.dumps(legacy), encoding='utf-8')
    frozen = opened.read_bytes(), historical.read_bytes()

    monkeypatch.chdir(tmp_path)
    argv = ['status', opened_dir.name]
    assert main(argv) == 0
    assert json.loads(capsys.readouterr().out) == legacy
    for output_format in ('markdown', 'html'):
        assert main([*argv, '--format', output_format]) == 0
        rendered = html.unescape(capsys.readouterr().out)
        expected_opened = f'`` {opened} ``' if output_format == 'markdown' else str(opened)
        expected_historical = f'` {historical} `' if output_format == 'markdown' else str(historical)
        assert f'**Opened record:** {expected_opened}' in rendered
        assert f'**Historical record path:** {expected_historical}' in rendered
        assert '**Saved record:**' not in rendered
    assert (opened.read_bytes(), historical.read_bytes()) == frozen


def test_plan_refusal_keeps_its_exit_code(tmp_path, capsys):
    (tmp_path / 'request.json').write_text('{}', encoding='utf-8')
    code, envelope, rendered, text = both(capsys, ['plan', '--task-dir', str(tmp_path / 'task'),
                                                   '--request', str(tmp_path / 'request.json')])
    assert code == rendered == 2 and envelope['status'] == 'failed'
    assert '**Refused (ValueError):**' in text and '**Next:**' in text and not text.lstrip().startswith('{')


def test_review_refusal_keeps_its_exit_code(tmp_path, capsys, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys.stdin, 'isatty', lambda: False)
    code, envelope, rendered, text = both(capsys, ['review', '--goal', 'Check', '--task-dir', str(tmp_path / 't')])
    assert code == rendered == 2 and 'attune-harness init' in text


def test_build_refusal_keeps_its_exit_code(tmp_path, capsys):
    code, envelope, rendered, text = both(capsys, ['build', str(tmp_path / 'absent')])
    assert code == rendered == 2 and envelope['status'] == 'failed' and '**Refused' in text


@NATIVE_TEST
def test_test_preview_accept_and_status_in_markdown(tmp_path, capsys):
    repo = repository(tmp_path / 'repo')
    base = ['test', '--project', str(repo), '--scope', 'calc.py', '--interpreter', sys.executable]
    if os.name == 'nt':
        # Cold pytest startup alone can exceed the default minute on Windows.
        base.extend(['--timeout', '300'])
    code = main([*base, '--task-dir', str(tmp_path / 'json-task')])
    envelope = json.loads(capsys.readouterr().out)
    rendered = main([*base, '--task-dir', str(tmp_path / 'md-task'), '--format', 'markdown'])
    text = capsys.readouterr().out
    assert code == 1 and envelope['status'] == 'draft', envelope
    assert rendered == 1, text
    assert text.startswith('## Test this change') and '**Saved record:**' in text
    checkpoint = json.loads((tmp_path / 'md-task' / 'record.json').read_text(encoding='utf-8'))['checkpoint_digest']
    assert main(['test', '--task-dir', str(tmp_path / 'md-task'), '--checkpoint', checkpoint, '--accept',
                 '--format', 'markdown']) == 0
    assert 'passed' in capsys.readouterr().out
    for fmt in ('markdown', 'html'):
        assert main(['status', str(tmp_path / 'md-task'), '--format', fmt]) == 0
        out = capsys.readouterr().out
        assert ('## Test this change' in out) if fmt == 'markdown' else out.startswith('<!doctype html>')
    assert main(['resume', str(tmp_path / 'md-task'), '--format', 'markdown']) == 0
    assert capsys.readouterr().out.startswith('## Test this change')
    # JSON status is unchanged by any of this.
    assert main(['status', str(tmp_path / 'md-task')]) == 0
    assert json.loads(capsys.readouterr().out)['status'] == 'completed'


@NATIVE_TEST
@pytest.mark.parametrize('fmt', ['markdown', 'html'])
def test_a_continuation_note_stays_feature_work_only(tmp_path, capsys, fmt):
    repo = repository(tmp_path / 'repo')
    main(['test', '--project', str(repo), '--scope', 'calc.py', '--interpreter', sys.executable,
          '--task-dir', str(tmp_path / 'task')])
    capsys.readouterr()
    (tmp_path / 'note.json').write_text('{}', encoding='utf-8')
    args = ['status', str(tmp_path / 'task'), '--format', fmt]
    assert main([*args, '--continuation', str(tmp_path / 'note.json')]) == 2
    failure = json.loads(capsys.readouterr().out)
    assert failure['status'] == 'failed'
    assert failure['error']['type'] == 'ValueError'
    assert 'feature-work-v1' in failure['error']['detail']
    assert 'without --continuation' in failure['next_action']
    assert 'record.json' not in failure['next_action']
    assert main(args) == 0
    assert 'Test this change' in capsys.readouterr().out


@NATIVE_TEST
@pytest.mark.parametrize('fmt', ['markdown', 'html'])
def test_saved_test_opens_alone_after_collection_refusal(tmp_path, capsys, fmt):
    repo = repository(tmp_path / 'repo')
    task = tmp_path / 'task'
    assert main(['test', '--project', str(repo), '--scope', 'calc.py', '--interpreter', sys.executable,
                 '--task-dir', str(task)]) == 1
    capsys.readouterr()
    before = (task / 'record.json').read_bytes()
    single = ['status', str(task), '--format', fmt]
    assert main([*single, '--include-task', str(tmp_path / 'other')]) == 2
    refusal = json.loads(capsys.readouterr().out)
    assert refusal['error']['type'] == 'ValueError'
    assert 'Saved Tasks' in refusal['error']['detail']
    assert 'Omit every --include-task' in refusal['next_action']
    assert 'omit --continuation' in refusal['next_action']
    assert main(single) == 0
    assert 'Test this change' in capsys.readouterr().out
    assert (task / 'record.json').read_bytes() == before


def test_interactive_intake_is_refused_in_markdown(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr('attune_harness.task_cli.interactive_intake', lambda: True)
    with pytest.raises(SystemExit) as error:
        main(['review', '--goal', 'Check', '--format', 'markdown'])
    assert error.value.code == 2 and 'interactive intake prompts' in capsys.readouterr().err


@pytest.mark.parametrize('output_format', ['json', 'markdown'])
def test_review_with_redirected_output_returns_unaccepted_draft(tmp_path, capsys, monkeypatch, output_format):
    # A launcher can inherit terminal input while collecting the draft from stdout.
    monkeypatch.chdir(tmp_path)
    assert main(['init', '--profile', 'demo']) == 0
    capsys.readouterr()
    monkeypatch.setattr(sys.stdin, 'isatty', lambda: True)
    directory = tmp_path / 'draft'
    code = main(['review', '--goal', 'Check the guide', '--task-dir', str(directory),
                 '--intake-only', '--format', output_format])
    output = capsys.readouterr().out
    assert code == 1
    if output_format == 'json':
        envelope = json.loads(output)
        assert envelope['status'] == 'draft' and envelope['submission']['accepted'] is False
    else:
        assert '**Saved record:**' in output
    record = json.loads((directory / 'record.json').read_text(encoding='utf-8'))
    assert record['status'] == 'draft' and record['events'] == []


@pytest.mark.skipif(os.name != 'nt', reason='requires real Windows console and NUL handles')
def test_windows_console_and_nul_intake(tmp_path, capsys, monkeypatch):
    from pathlib import Path
    import attune_harness

    monkeypatch.chdir(tmp_path)
    assert main(['init', '--profile', 'demo']) == 0
    capsys.readouterr()
    # Give the child its own console even on a headless CI runner. Keep stderr
    # available to pytest and never read from a person's keyboard.
    script = """
import os, sys
from attune_harness.cli import main
from attune_harness.task_cli import interactive_intake

with open('CONIN$') as keyboard, os.fdopen(os.open('CONOUT$', os.O_RDWR), 'w') as screen:
    sys.stdin, sys.stdout = keyboard, screen
    assert interactive_intake()
    with open(os.devnull, 'w') as sink:
        sys.stdout = sink
        assert not interactive_intake()
    sys.stdout = screen
    with open(os.devnull) as empty:
        sys.stdin = empty
        assert main(['review', '--goal', 'Check guide', '--intake-only', '--task-dir', 'draft']) == 1
    sys.stdin, sys.stdout = sys.__stdin__, sys.__stdout__
"""
    # Exercise the same source or installed wheel that this pytest run imported.
    env = dict(os.environ, PYTHONPATH=str(Path(attune_harness.__file__).resolve().parents[1]))
    result = subprocess.run([sys.executable, '-c', script], env=env,
                            stdin=subprocess.DEVNULL, capture_output=True, timeout=30,
                            creationflags=subprocess.CREATE_NEW_CONSOLE)
    assert result.returncode == 0, result.stderr
    record = json.loads((tmp_path / 'draft' / 'record.json').read_text(encoding='utf-8'))
    assert record['status'] == 'draft' and record['events'] == []


def test_cancelled_assessment_exports_the_saved_reason_as_literal_prose():
    from attune_harness.human_output import document
    from test_assessment_view import page

    reason = ('\n    Stop <here> & keep evidence  \n# Second line\n\n'
              '\t**Keep** `this` [link](https://example.invalid)\\ \n'
              '<img src=x onerror=alert(1)> &lt;Café 雪&gt;\n\n')
    envelope = {
        'task_profile': 'assessment-intake-v1',
        'status': 'cancelled',
        'execution': {'recovery': {'cancellation': {'reason': reason}}},
    }
    parsed = page(markdown(envelope), 'markdown')
    assert 'Cancellation reason' in ''.join(parsed.text)
    assert parsed.blocks.count(reason) == 1
    assert not any(tag in ('code', 'pre', 'a', 'img') for tag, _ in parsed.tags)
    report = document(envelope)
    assert '</pre><h2>Cancellation reason</h2>' in report
    assert f'<p class="cancellation-reason">{html.escape(reason)}</p>' in report
    assert '.cancellation-reason{white-space:pre-wrap}' in report
    assert page(report, 'html').blocks.count(reason) == 1
    for export in (markdown, document):
        assert 'Cancellation reason' not in export(dict(envelope, status='paused'))
        assert 'Cancellation reason' not in export(dict(envelope, execution=None))
        assert 'Cancellation reason' not in export(dict(envelope, execution={'recovery': None}))
