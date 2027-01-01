"""The cold-start journey: every task verb from a fresh install (first-run journey, R6).

Each case starts in an empty temporary directory, with no participant
registry and no ``ATTUNE_*`` variable but the two that switch off usage pings
and version checks, and runs the installed ``attune-harness`` console script
the way a new user would. In the platform jobs that is the wheel installed into
the runner's fresh environment; in the full suite it is the editable install.

Journeys documented with a ``<!-- journey: NAME -->`` tag run exactly as the
documentation writes them (``scripts/doc_journeys.py``), each case
substituting the documented placeholders with its own paths. A journey the spec requires that does not
work yet is a strict ``xfail`` naming the task that fixes it, raising
``AssertionError`` only: when that task lands the case passes, the strict
``xfail`` fails, and the task removes the mark. A crash of any other kind is
never absorbed as an expected failure. See
``docs/specs/first-run-journey/tasks.md``.
"""
# qualify: platform

import ast
import base64
import hashlib
import importlib.util
import json
import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import test_work_build as build_cases
import test_work_contract as work_contracts

from attune_harness.review_store import PersistenceError, RunStore
from attune_harness.task_contract import read_task

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'scripts' / f'{name}.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


doc_journeys = _load('doc_journeys')
CLI = _load('check_installed').console_script(Path(sys.executable))
POSIX_ONLY = pytest.mark.skipif(os.name != 'posix', reason='the test verb qualifies the POSIX execution profile only')


def pending(task, reason):
    """A journey the spec requires that does not work yet; ``task`` fixes it."""
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=f'{task}: {reason}')


def environment():
    """The caller's environment without Attune settings, telemetry kept off."""
    env = {key: value for key, value in os.environ.items() if not key.startswith('ATTUNE_')}
    env.update(ATTUNE_USAGE_PING='0', ATTUNE_VERSION_CHECK='0', PYTHONIOENCODING='utf-8')
    return env


def harness(args, cwd, *, stdout_file=None):
    """Run the installed console script; return the exit code, the envelope (or None) and the raw output."""
    # An empty pipe, never the runner's stdin: Windows reports an inherited console, and even
    # NUL, as a terminal, which would start review's interactive intake prompts.
    result = subprocess.run([str(CLI), *args], cwd=cwd, env=environment(), capture_output=True,
                            input='', text=True, encoding='utf-8', timeout=120)
    if stdout_file is not None:
        stdout_file.write_text(result.stdout, encoding='utf-8')
    try:
        envelope = json.loads(result.stdout)
    except ValueError:
        envelope = None
    return result.returncode, envelope, result.stdout + result.stderr


def split(command):
    """Tokenize the fixed documented commands; this does not emulate PowerShell."""
    if os.name == 'posix':
        return shlex.split(command)
    return [token[1:-1] if len(token) > 1 and token[0] == token[-1] == '"' else token
            for token in shlex.split(command, posix=False)]


def git_repository(root):
    """A small committed project, then an uncommitted change to ``calc.py`` and ``src/example.py``."""
    root.mkdir()
    (root / 'tests').mkdir()
    (root / 'src').mkdir()
    (root / 'calc.py').write_text('def add(a, b):\n    return a + b\n', encoding='utf-8')
    (root / 'src' / 'example.py').write_text('VALUE = 1\n', encoding='utf-8')
    (root / 'tests' / 'test_calc.py').write_text('from calc import add\n\n\ndef test_add():\n    assert add(2, 2) == 4\n',
                                                 encoding='utf-8')
    hooks = root.parent / 'no-hooks'
    hooks.mkdir(exist_ok=True)
    git = ['git', '-C', str(root), '-c', 'commit.gpgsign=false', '-c', f'core.hooksPath={hooks}',
           '-c', 'user.name=Journey', '-c', 'user.email=journey@example.invalid']
    subprocess.run(['git', 'init', '-q', str(root)], check=True, capture_output=True)
    subprocess.run([*git, 'add', '.'], check=True, capture_output=True)
    subprocess.run([*git, 'commit', '-qm', 'baseline'], check=True, capture_output=True)
    (root / 'calc.py').write_text('def add(a, b):\n    return b + a\n', encoding='utf-8')
    (root / 'src' / 'example.py').write_text('VALUE = 2\n', encoding='utf-8')
    return root


@pytest.fixture
def home(tmp_path):
    """An empty working directory; the task store refuses to traverse macOS's symlinked temporary root."""
    directory = tmp_path.resolve() / 'home'
    directory.mkdir()
    return directory


def test_documented_journeys_are_tagged():
    """The tags this test runs exist; losing one would silently drop its journey."""
    assert {'checks-and-receipts', 'test-this-change', 'review-bundled-example', 'init',
            'first-run', 'plan-starter', 'fix-starter', 'pause-return-inspect',
            'pause-return-note', 'pause-return-report', 'pause-return-no-note'} <= set(doc_journeys.journeys())


@pytest.fixture
def return_work(tmp_path, monkeypatch):
    """Reuse the feature-work owner without native or provider dispatch."""
    return work_contracts.work.__wrapped__(tmp_path.resolve(), monkeypatch)


def return_paths(work):
    base = work[0].parent
    return {'/path/outside/repo/work': str(work[2]['directory']),
            '/path/outside/repo/pause-note.json': str(base / 'pause-note.json'),
            '/path/outside/repo/return-to-work.html': str(base / 'return-to-work.html')}


def run_report(table, cwd):
    """Execute the documented wrapper, with this interpreter's installed CLI."""
    (code,) = doc_journeys.commands(doc_journeys.journeys()['pause-return-report'])
    env = environment()
    env['PATH'] = str(CLI.parent) + os.pathsep + env.get('PATH', '')
    return subprocess.run([sys.executable, '-c', doc_journeys.substitute(code, table)],
                          cwd=cwd, env=env, capture_output=True, text=True,
                          encoding='utf-8', timeout=120)


@pytest.mark.parametrize('base', [r'C:\Users\reader\Saved work', r'D:\a\_temp\return-work'])
def test_documented_report_preserves_windows_path_literals(base):
    """The printed wrapper must preserve native paths before calling the CLI."""
    placeholders = ('/path/outside/repo/work', '/path/outside/repo/pause-note.json',
                    '/path/outside/repo/return-to-work.html')
    values = [base + '\\' + name for name in ('work', 'pause-note.json', 'return-to-work.html')]
    table = dict(zip(placeholders, values))
    (code,) = doc_journeys.commands(doc_journeys.journeys()['pause-return-report'])
    wrapper = ast.parse(doc_journeys.substitute(code, table))
    observed = {node.targets[0].id: ast.literal_eval(node.value.args[0])
                for node in wrapper.body if isinstance(node, ast.Assign)
                and isinstance(node.value, ast.Call)
                and isinstance(node.value.func, ast.Name) and node.value.func.id == 'Path'}
    assert observed == dict(zip(('task', 'note', 'report'), values))


@pytest.mark.parametrize('state', ['current', 'historical', 'stale', 'unresolved'])
def test_documented_pause_return_report_uses_current_owner_guidance(return_work, monkeypatch, state):
    work = return_work
    if state in ('current', 'stale', 'unresolved'):
        monkeypatch.setattr(build_cases.Worker, 'seen', [])
        monkeypatch.setattr(build_cases.Worker, 'mutation', None)
        case = build_cases.prepare(work)
    if state == 'unresolved':
        save = RunStore.save

        def lose_reply(store, record):
            events = record.get('build', {}).get('events', [])
            if events and events[-1]['kind'] == 'participant_turn' and events[-1]['state'] == 'completed':
                raise PersistenceError('retained started dispatch, reply not saved')
            return save(store, record)

        with monkeypatch.context() as patch:
            patch.setattr(RunStore, 'save', lose_reply)
            with pytest.raises(PersistenceError):
                build_cases.execute(case)
    elif state in ('current', 'stale'):
        build_cases.execute(case, max_operations=1)
    else:
        work_contracts.make(work)
    table = return_paths(work)
    journeys = doc_journeys.journeys()
    (inspect,) = doc_journeys.commands(journeys['pause-return-inspect'])
    code, status, output = harness(split(doc_journeys.substitute(inspect, table))[1:], work[0].parent)
    assert code == 0, output
    assert read_task(work[2]['directory'])['task_profile'] == 'feature-work-v1'
    assert 'task_profile' not in status
    template = json.loads(journeys['pause-return-note']['body'])
    template.update(task_id=status['task_id'], revision=status['revision'])
    note = Path(table['/path/outside/repo/pause-note.json'])
    note.write_text(json.dumps(template), encoding='utf-8')
    if state == 'historical':
        work_contracts.correction(work, intent={'goal': 'Review the current export with support'})
    elif state == 'stale':
        (work[0] / 'source.py').write_text('changed after captured input\n', encoding='utf-8')
    record = work[2]['directory'] / 'record.json'
    before = {p: p.read_bytes() for p in (record, note)}
    result = run_report(table, work[0].parent)
    assert result.returncode == 0, result.stdout + result.stderr
    rendered = Path(table['/path/outside/repo/return-to-work.html']).read_text(encoding='utf-8')
    assert '<!doctype html>' in rendered and 'Return to work' in rendered
    assert 'Your reply to the assistant' in rendered and 'Reported outside Harness' in rendered
    assert template['task_id'] in rendered
    if state == 'current':
        assert status['status'] == 'paused'
        assert template['next_step']['action'] in rendered
    else:
        assert template['next_step']['action'] not in rendered
        assert 'suggestion is withheld' in rendered
    if state == 'historical':
        assert 'Baseline: revision 1; current revision 2' in rendered
    elif state == 'stale':
        assert 'Resolve the mismatch' in rendered
    elif state == 'unresolved':
        assert status['status'] == 'unresolved'
        assert 'do not blindly retry' in rendered
    assert {p: p.read_bytes() for p in before} == before


def test_documented_pause_return_without_note_discloses_missing_context(return_work):
    work_contracts.make(return_work)
    table = return_paths(return_work)
    (command,) = doc_journeys.commands(doc_journeys.journeys()['pause-return-no-note'])
    record = return_work[2]['directory'] / 'record.json'
    before = record.read_bytes()
    code, _, rendered = harness(split(doc_journeys.substitute(command, table))[1:], return_work[0].parent)
    assert code == 0, rendered
    assert 'No stopping point was supplied' in rendered
    assert 'No comparison baseline was supplied' in rendered
    assert record.read_bytes() == before


def test_documented_pause_return_refusal_preserves_previous_report(return_work):
    record = work_contracts.make(return_work)
    table = return_paths(return_work)
    template = json.loads(doc_journeys.journeys()['pause-return-note']['body'])
    template.update(task_id='another-task', revision=record['request']['revision'])
    note = Path(table['/path/outside/repo/pause-note.json'])
    note.write_text(json.dumps(template), encoding='utf-8')
    report = Path(table['/path/outside/repo/return-to-work.html'])
    report.write_bytes(b'previous report; explicitly historical')
    saved = return_work[2]['directory'] / 'record.json'
    before = {p: p.read_bytes() for p in (note, report, saved)}
    result = run_report(table, return_work[0].parent)
    assert result.returncode != 0 and 'CalledProcessError' in result.stderr
    assert {p: p.read_bytes() for p in before} == before


def test_demo(home):
    result = subprocess.run([sys.executable, '-m', 'attune_harness'], cwd=home, env=environment(),
                            capture_output=True, text=True, encoding='utf-8', timeout=60)
    assert result.returncode == 0, result.stdout + result.stderr
    assert json.loads(result.stdout)['status'] == 'verified'


def test_documented_checks_and_receipts(home):
    (code,) = doc_journeys.commands(doc_journeys.journeys()['checks-and-receipts'])
    result = subprocess.run([sys.executable, '-c', code], cwd=home, env=environment(),
                            capture_output=True, text=True, encoding='utf-8', timeout=60)
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout.strip() == 'verified'


@pytest.fixture
def tested_change(home):
    """The documented test journey's first two commands, run as written: preview, then accept."""
    repo = git_repository(home / 'changed project')  # the documented scope, src/example.py, is one of its changes
    task = home / 'saved test task'
    table = {'/path/to/repo': str(repo), '/path/to/venv/bin/python': sys.executable,
             '/path/outside/repo/test-task': str(task)}
    preview, accept, *rest = doc_journeys.commands(doc_journeys.journeys()['test-this-change'])
    code, envelope, output = harness(shlex.split(doc_journeys.substitute(preview, table))[1:], home)
    assert (code, envelope and envelope['status']) == (1, 'draft'), output
    table['<preview-checkpoint>'] = envelope['checkpoint_digest']
    code, envelope, output = harness(shlex.split(doc_journeys.substitute(accept, table))[1:], home)
    assert code == 0 and envelope['status'] == 'completed', output
    assert envelope['presentation']['current_result']['outcome'] == 'passed', output
    return task, table, rest


@POSIX_ONLY
def test_documented_test_this_change(home, tested_change):
    """Preview, accept, status and resume, as the CLI guide writes them."""
    task, table, (status, resume) = tested_change
    code, envelope, output = harness(shlex.split(doc_journeys.substitute(status, table))[1:], home)
    assert code == 0 and envelope['status'] == 'completed', output
    code, envelope, output = harness(shlex.split(doc_journeys.substitute(resume, table))[1:], home)
    assert code == 0 and envelope['status'] == 'completed', output


def test_documented_review_bundled_example(home):
    """The CLI guide's bundled review example, run as written from a copy of ``examples/``."""
    shutil.copytree(ROOT / 'examples', home / 'examples')
    change, review = doc_journeys.commands(doc_journeys.journeys()['review-bundled-example'])
    assert change == 'cd examples/local-workflow'
    table = {'/path/outside/repo/review-task': str(home / 'review-task')}
    code, envelope, output = harness(split(doc_journeys.substitute(review, table))[1:],
                                     home / 'examples' / 'local-workflow')
    assert code == 0 and envelope['status'] == 'completed', output


# First-run journey T3: a registry from init, and refusals that name it.

@pytest.mark.parametrize('project_name', ['', "project space's $literal` café ‘’‚‛"])
@pytest.mark.parametrize('engine', ['powershell.exe', 'pwsh.exe'] if os.name == 'nt' else ['posix'])
def test_init_writes_a_working_registry(home, project_name, engine):
    """``init`` writes the registry, and its next action runs exactly as printed."""
    if project_name:
        home = home / project_name
        home.mkdir()
    (home / 'guide.md').write_text('# Guide\n\nThe answer is 42.\n', encoding='utf-8')
    code, envelope, output = harness(['init', '--profile', 'demo'], home)
    assert code == 0 and envelope['status'] == 'created', output
    assert json.loads((home / 'participants.json').read_text(encoding='utf-8'))['schema_version'] == 1
    command = envelope['next_action'].split(': ', 1)[1]
    if os.name == 'nt':
        env = environment()
        env['PATH'] = str(CLI.parent) + os.pathsep + env.get('PATH', '')
        powershell = (Path(os.environ['SystemRoot']) / 'System32/WindowsPowerShell/v1.0/powershell.exe'
                      if engine == 'powershell.exe' else shutil.which(engine))
        if powershell is None:
            pytest.skip('PowerShell 7 is not installed or is not on PATH')
        script = ('[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false)\n'
                  + command + '\nexit $LASTEXITCODE\n')
        encoded = base64.b64encode(script.encode('utf-16-le')).decode('ascii')
        result = subprocess.run([str(powershell), '-NoLogo', '-NoProfile', '-NonInteractive',
                                 '-ExecutionPolicy', 'Bypass', '-EncodedCommand', encoded],
                                cwd=home, env=env, capture_output=True, input='',
                                text=True, encoding='utf-8', timeout=120)
        code, output = result.returncode, result.stdout + result.stderr
        intake = json.loads(result.stdout)
    else:
        code, intake, output = harness(split(command)[1:], home)
    assert code == 1 and intake['status'] == 'draft', output
    assert intake['operation'] == 'task-intake' and intake['markdown'].startswith('## Evidence assessment'), output


def test_review_without_a_registry_names_init(home):
    (home / 'guide.md').write_text('# Guide\n\nThe answer is 42.\n', encoding='utf-8')
    code, envelope, output = harness(['review', '--goal', 'Check the guide', '--document', 'guide.md',
                                      '--task-dir', str(home.parent / 'review-task')], home)
    assert code == 2 and envelope, output
    assert 'attune-harness init' in (envelope.get('next_action') or ''), output


def test_plan_without_a_registry_names_init(home):
    (home / 'request.json').write_text(json.dumps({'intent': {'goal': 'Add a subtract function'}}), encoding='utf-8')
    code, envelope, output = harness(['plan', '--task-dir', str(home.parent / 'plan-task'),
                                      '--request', 'request.json', '--project', '.'], home)
    assert code == 2 and envelope, output
    assert 'attune-harness init' in (envelope.get('next_action') or ''), output


@pytest.mark.parametrize('command', ['plan', 'review'])
def test_malformed_registry_names_the_input(home, command):
    config = home / 'practice participants.json'
    broken_json = b'{"schema_version": 1, "participants":'
    config.write_bytes(broken_json)
    task = home.parent / 'malformed-registry-task'
    if command == 'plan':
        request = home / 'request.json'
        request.write_text(json.dumps({'intent': {'goal': 'Repair addition'}}), encoding='utf-8')
        args = ['--request', str(request), '--project', '.']
    else:
        (home / 'guide.md').write_text('# Guide\n', encoding='utf-8')
        args = ['--goal', 'Check the guide', '--document', 'guide.md']

    code, envelope, output = harness(
        [command, *args, '--task-dir', str(task), '--config', str(config)], home
    )

    assert code == 2 and envelope['error']['type'] == 'JSONDecodeError', output
    assert str(config.resolve()) in envelope['error']['detail'], output
    assert 'line 1 column' in envelope['error']['detail'], output
    assert config.read_bytes() == broken_json
    assert not task.exists()


@pytest.mark.parametrize('command', ['plan', 'review'])
def test_invalid_registry_schema_names_the_input(home, command):
    config = home / 'réglages participants.json'
    invalid_schema = b'{"schema_version": "1", "participants": {}}'
    config.write_bytes(invalid_schema)
    task = home.parent / 'invalid-registry-task'
    if command == 'plan':
        request = home / 'request.json'
        request.write_text(json.dumps({'intent': {'goal': 'Repair addition'}}), encoding='utf-8')
        args = ['--request', str(request), '--project', '.']
    else:
        (home / 'guide.md').write_text('# Guide\n', encoding='utf-8')
        args = ['--goal', 'Check the guide', '--document', 'guide.md']

    code, envelope, output = harness(
        [command, *args, '--task-dir', str(task), '--config', str(config)], home
    )

    assert code == 2 and envelope['error']['type'] == 'ValueError', output
    detail = envelope['error']['detail']
    assert str(config.resolve()) in detail, output
    assert 'Requires integer schema_version 1' in detail, output
    assert config.read_bytes() == invalid_schema
    assert not task.exists()


# First-run journey T4: a path refusal says how the path was read.

def test_path_refusal_explains_resolution(home):
    project = home / 'project'
    project.mkdir()
    (project / 'guide.md').write_text('# Guide\n', encoding='utf-8')
    (home / 'context.json').write_text(json.dumps({'schema_version': 1, 'project_root': 'project'}), encoding='utf-8')
    (home / 'participants.json').write_text((ROOT / 'examples' / 'review' / 'participants.json').read_text(encoding='utf-8'),
                                            encoding='utf-8')
    code, envelope, output = harness(['review', '--goal', 'Check the guide', '--project', 'project',
                                      '--document', 'guide.md', '--context', 'context.json', '--corpus', '.',
                                      '--query', 'guide', '--criteria', 'Identify unsupported claims',
                                      '--assessor', 'sample-lead', '--task-dir', str(home / 'review-task'),
                                      '--accept'], home)
    assert code == 2 and envelope, output
    detail = envelope['error']['detail']
    assert '--project' in detail and str(project) in detail, detail
    assert "context 'context.json' resolves against --project" in detail, detail
    assert 'working directory' in detail, detail


# First-run journey T5: readable output on request.

@POSIX_ONLY
def test_status_markdown_for_a_test_task(home, tested_change):
    task, _, _ = tested_change
    code, _, output = harness(['status', str(task), '--format', 'markdown'], home)
    assert code == 0 and output.startswith('## Test this change'), output


@POSIX_ONLY
def test_test_verb_prints_markdown_on_request(home):
    repo = git_repository(home / 'repo')
    code, _, output = harness(['test', '--project', str(repo), '--scope', 'calc.py', '--interpreter', sys.executable,
                               '--task-dir', str(home / 'test-task'), '--format', 'markdown'], home)
    assert code == 1 and output.startswith('## Test this change'), output


# First-run journey T6: one refusal shape.

def test_fix_with_only_a_goal_returns_an_envelope(home):
    code, envelope, output = harness(['fix', '--goal', 'Make add handle strings',
                                      '--task-dir', str(home.parent / 'fix-task')], home)
    assert code == 2 and envelope, output
    assert envelope['status'] == 'failed' and envelope.get('next_action'), output


# First-run journey T7: the README's five minutes and the guide's init, as written.

@POSIX_ONLY
def test_documented_first_run(home):
    """The README's first five minutes: init, a test preview in Markdown, and the review intake."""
    repo = git_repository(home / 'your-project')
    change, init, test, review = doc_journeys.commands(doc_journeys.journeys()['first-run'])
    assert change == 'cd your-project'
    code, envelope, output = harness(split(init)[1:], repo)
    assert code == 0 and envelope['status'] == 'created', output
    args = split(test)[1:]
    args[args.index('.venv/bin/python')] = sys.executable
    code, _, output = harness(args, repo)
    assert code == 1 and output.startswith('## Test this change'), output
    code, envelope, output = harness(split(review)[1:], repo)
    assert code == 1 and envelope['status'] == 'draft', output


def test_documented_init(home):
    first, second = doc_journeys.commands(doc_journeys.journeys()['init'])
    code, envelope, output = harness(split(first)[1:], home)
    assert code == 0 and envelope['profile'] == 'demo', output
    other = home / 'repo'
    other.mkdir()
    code, envelope, output = harness(split(doc_journeys.substitute(second, {'/path/to/repo': str(other)}))[1:], home)
    assert code == 0 and envelope['profile'] == 'claude' and envelope['requires']['allow_native'], output


# Starter files (docs/specs/starter-files): plan and fix from commands alone (R5).

def failing_repository(root):
    """A committed project whose one test fails: ``add`` subtracts. The starter worker repairs it."""
    root.mkdir()
    (root / 'tests').mkdir()
    (root / 'calc.py').write_text('def add(a, b):\n    return a - b\n', encoding='utf-8')
    (root / 'tests' / 'test_calc.py').write_text('from calc import add\n\n\ndef test_add():\n    assert add(2, 2) == 4\n',
                                                 encoding='utf-8')
    hooks = root.parent / 'no-hooks'
    hooks.mkdir(exist_ok=True)
    git = ['git', '-C', str(root), '-c', 'commit.gpgsign=false', '-c', f'core.hooksPath={hooks}',
           '-c', 'user.name=Journey', '-c', 'user.email=journey@example.invalid']
    subprocess.run(['git', 'init', '-q', str(root)], check=True, capture_output=True)
    subprocess.run([*git, 'add', '.'], check=True, capture_output=True)
    subprocess.run([*git, 'commit', '-qm', 'baseline'], check=True, capture_output=True)
    return root


def starter_table(home, repo):
    """The starter journeys' placeholders; ``~/harness-tasks`` stays inside this case's directory."""
    return {'/path/to/repo': str(repo), '/path/to/venv/bin/python': sys.executable,
            '/path/to/examples/starter/participants.json': str(ROOT / 'examples' / 'starter' / 'participants.json'),
            '~/harness-tasks': str(home / 'harness-tasks')}


def test_the_starter_registry_carries_the_readable_worker():
    """participants.json runs worker.py's text inline; the readable copy must be what runs (R3)."""
    starter = ROOT / 'examples' / 'starter'
    registry = json.loads((starter / 'participants.json').read_text(encoding='utf-8'))
    code = (starter / 'worker.py').read_text(encoding='utf-8')
    assert sorted(registry['participants']) == ['lead', 'reviewer']
    for item in registry['participants'].values():
        assert item['adapter'] == 'command' and item['command'][:3] == ['python', '-c', code]
        assert item['command'][3:] == ['calc.py', 'a - b', 'a + b']


@pytest.mark.parametrize('preview_source', ['cli-guide', 'host-skill', 'host-skill-spaces'])
def test_documented_plan_starter(home, preview_source):
    """Both documented previews must build from the first draft after one acceptance."""
    spaced = preview_source == 'host-skill-spaces'
    repo = failing_repository(home / ('calculator project' if spaced else 'repo'))
    original_source = (repo / 'calc.py').read_bytes()
    protected_test = repo / 'tests' / 'test_calc.py'
    original_test = protected_test.read_bytes()
    table = starter_table(home, repo)
    journeys = doc_journeys.journeys()
    init, preview, accept, build, status = doc_journeys.commands(journeys['plan-starter'])
    registry = ROOT / 'examples' / 'starter' / 'participants.json'
    if preview_source in ('host-skill', 'host-skill-spaces'):
        init, preview = doc_journeys.commands(journeys['skill-calculator-preview'])
        bundled = ROOT / '.agents/skills/attune-harness/assets/calculator/participants.json'
        assert bundled.read_bytes() == registry.read_bytes()
        registry = bundled
        if spaced:
            registry = home / 'tutorial participants.json'
            registry.write_bytes(bundled.read_bytes())
        table['/path/to/attune-harness-skill/assets/calculator/participants.json'] = str(registry)
    code, envelope, output = harness(split(doc_journeys.substitute(init, table))[1:], home)
    assert code == 0 and envelope and envelope['status'] == 'created', output
    request = home / 'harness-tasks' / 'starter-plan.work.json'
    assert request.is_file() and str(request) in envelope['files'], output
    code, envelope, output = harness(split(doc_journeys.substitute(preview, table))[1:], home)
    assert code == 0 and envelope and envelope['status'] == 'draft', output
    assert not envelope['questions']['missing'], output
    assert envelope['revision'] == 1 and not envelope['execution_evidence']['runs']
    record = read_task(Path(envelope['task_directory']))
    assert record['request']['config']['path'] == str(registry.resolve())
    assert record['acceptance'] is None
    assert (repo / 'calc.py').read_bytes() == original_source
    assert protected_test.read_bytes() == original_test
    table['<preview-checkpoint>'] = envelope['checkpoint_digest']
    code, envelope, output = harness(split(doc_journeys.substitute(accept, table))[1:], home)
    assert code == 0 and envelope and envelope['status'] == 'accepted', output
    code, envelope, output = harness(split(doc_journeys.substitute(build, table))[1:], home)
    assert code == 0 and envelope and envelope['status'] == 'completed', output
    code, envelope, output = harness(split(doc_journeys.substitute(status, table))[1:], home)
    assert code == 0 and envelope and envelope['status'] == 'completed', output
    assert envelope['revision'] == 1
    assert (repo / 'calc.py').read_text(encoding='utf-8') == 'def add(a, b):\n    return a + b\n'
    assert protected_test.read_bytes() == original_test


@POSIX_ONLY
def test_documented_fix_starter(home):
    """init --for fix, then fix from the failing test to a passing probe, as the CLI guide writes them."""
    repo = failing_repository(home / 'repo')
    table = starter_table(home, repo)
    init, repair = doc_journeys.commands(doc_journeys.journeys()['fix-starter'])
    code, envelope, output = harness(split(doc_journeys.substitute(init, table))[1:], home)
    assert code == 0 and envelope and envelope['status'] == 'created', output
    assert (repo / 'probe.json').is_file() and str(repo / 'probe.json') in envelope['files'], output
    code, envelope, output = harness(split(doc_journeys.substitute(repair, table))[1:], home)
    assert code == 0 and envelope and envelope['status'] == 'completed', output
    assert (repo / 'calc.py').read_text(encoding='utf-8') == 'def add(a, b):\n    return a + b\n'


@POSIX_ONLY
def test_documented_first_repair_preview_pause_resume(home):
    """Current bound approval, unchanged oracle, stopped repair and completed replay."""
    project, task = home / 'project', home / 'repair-task'
    variables = {'FIRST_REPAIR_ROOT': str(home), 'FIRST_REPAIR_PROJECT': str(project),
                 'FIRST_REPAIR_TASK': str(task), 'FIRST_REPAIR_RELEASE': str(ROOT),
                 'FIRST_REPAIR_PYTHON': sys.executable}
    table = {'$' + name: value for name, value in variables.items()}
    journeys = doc_journeys.journeys()

    def documented_python(name):
        (code,) = doc_journeys.commands(journeys[name])
        path = home / {'first-repair-prepare': 'prepare.py',
                       'first-repair-response': 'accept-response.py'}[name]
        path.write_text(code, encoding='utf-8')
        result = subprocess.run([sys.executable, str(path)], cwd=home,
                                env={**environment(), **variables}, capture_output=True,
                                text=True, encoding='utf-8', timeout=60)
        assert result.returncode == 0, result.stdout + result.stderr

    def documented_cli(command, exit_code, status, *, redirected=False):
        argv = split(doc_journeys.substitute(command, table))
        if redirected:
            assert argv[-4:] == ['<', '/dev/null', '>', str(home / 'preview.json')]
            argv = argv[:-4]
        assert argv[0] == 'attune-harness'
        code, envelope, output = harness(argv[1:], home,
            stdout_file=home / 'preview.json' if redirected else None)
        assert code == exit_code and envelope and envelope['status'] == status, output
        return envelope

    documented_python('first-repair-prepare')
    source = (project / 'calc.py').read_bytes()
    oracle = project / 'tests/test_calc.py'
    oracle_hash = hashlib.sha256(oracle.read_bytes()).hexdigest()
    init, preview = doc_journeys.commands(journeys['first-repair-preview'])
    documented_cli(init, 0, 'created')
    draft = documented_cli(preview, 1, 'draft', redirected=True)
    assert draft['submission']['accepted'] is False
    frozen_scope = json.dumps(draft['repair_contract']['scope'], sort_keys=True,
                              separators=(',', ':'), ensure_ascii=True, allow_nan=False)
    scope_digest = hashlib.sha256(frozen_scope.encode('utf-8')).hexdigest()
    assert (project / 'calc.py').read_bytes() == source
    documented_python('first-repair-response')
    accept, status = doc_journeys.commands(journeys['first-repair-continue'])
    paused = documented_cli(accept, 1, 'paused')
    documented_cli(status, 0, 'paused')
    (before_event,) = paused['execution']['events']
    assert before_event['operation_key'] == 'probe:before'
    assert before_event['state'] == 'completed' and before_event['result']['passed'] is False
    assert before_event['result']['plan_digest'] == scope_digest
    assert (project / 'calc.py').read_bytes() == source
    assert hashlib.sha256(oracle.read_bytes()).hexdigest() == oracle_hash

    resume, inspect, replay = doc_journeys.commands(journeys['first-repair-result'])
    completed = documented_cli(resume, 0, 'completed')
    inspected = documented_cli(inspect, 0, 'completed')
    repeated = documented_cli(replay, 0, 'completed')
    execution = completed['execution']
    assert execution['before_probe']['passed'] is False
    assert execution['after_probe']['passed'] is True
    assert execution['before_probe']['plan_digest'] == execution['after_probe']['plan_digest'] == scope_digest
    assert (project / 'calc.py').read_text(encoding='utf-8') == 'def add(a, b):\n    return a + b\n'
    assert hashlib.sha256(oracle.read_bytes()).hexdigest() == oracle_hash
    assert execution['integration']['acceptance_status'] == 'verified_within_probe_scope'
    assert execution['integration']['semantic_verification'] is False
    events = execution['events']
    assert len(events) == 5 and all(event['attempts'] == 1 for event in events)
    assert inspected['execution']['events'] == repeated['execution']['events'] == events

