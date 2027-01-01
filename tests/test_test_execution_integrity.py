"""# qualify: platform — pytest evidence cannot override runtime or producer identity."""

import json
from pathlib import Path
from threading import Event

import pytest

from attune_harness import test_change, test_execution
from attune_harness._pytest_imports import ImportObserver
from attune_harness.review_store import RunStore
from attune_harness.task_contract import read_task
from attune_harness.task_policies import execute_task, inspect_task
from test_connected_journey import complete, journey, linked  # noqa: F401
from test_test_change import accept, outcome, project, put  # noqa: F401


@pytest.mark.parametrize("body", ["import json", "from importlib import import_module\nimport_module('json')"])
def test_import_origin_early_project_import(tmp_path, body):
    # A captured module can run while pytest itself is still loading.
    observer = ImportObserver(tmp_path, [])
    code = compile(body, str(tmp_path / "platform.py"), "exec")

    def startup():
        exec(code, {})
        observer.pytest_addoption(None)
        return 0

    assert observer.run(startup) == 0
    report = {"module_origins": {"json": str(Path(json.__file__).resolve())}}
    observer.annotate(report)
    assert report["startup_only"] == []


@pytest.mark.parametrize("mode", ["dynamic", "export", "plugin", "restored"])
def test_import_origin_transient_modules(tmp_path, monkeypatch, mode):
    import sys
    from types import ModuleType

    copied = tmp_path / "inputs"
    copied.mkdir()
    key = "origin_history.child"
    package, child = ModuleType("origin_history"), ModuleType(key)
    package.child = child
    monkeypatch.setitem(sys.modules, "origin_history", package)
    monkeypatch.setitem(sys.modules, key, child)
    external = str((tmp_path / "site" / "child.py").resolve())
    captured = str((copied / "origin_history" / "child.py").resolve())
    child.__file__ = external
    observer = ImportObserver(copied, [])
    observer.pytest_addoption(None)
    body = "from origin_history import child"
    if mode == "dynamic":
        body = "import importlib\nchild = importlib.import_module('origin_history.child')"
    if mode == "export":
        # The package can still export the object after its cache entry is gone.
        del sys.modules[key]
    if mode == "restored":
        local = ModuleType(key)
        local.__file__ = captured
        package.child = sys.modules[key] = local
    path = (tmp_path if mode == "plugin" else copied) / "probe.py"
    code = compile(body, str(path), "exec")

    def run():
        exec(code, {"__name__": "probe"})
        sys.modules.pop(key, None)
        if mode == "plugin":
            observer.activate("probe")
        if mode == "restored":
            sys.modules[key] = child
        else:
            # Reusing a name or changing __file__ must not rewrite an earlier observation.
            child.__file__ = captured
        return 0

    assert observer.run(run) == 0
    report = {"module_origins": {key: external} if mode == "restored" else {}}
    observer.annotate(report)
    assert report["earlier_origins"][key] == [captured if mode == "restored" else external]
    assert report["startup_only"] == ([key] if mode == "restored" else [])


def test_import_origin_distinct_exports_survive_replacement(tmp_path):
    from types import ModuleType

    package = ModuleType("origin_history")
    package.before = ModuleType("origin_history.child")
    package.after = ModuleType("origin_history.child")
    package.before.__file__ = str(tmp_path / "first.py")
    package.after.__file__ = str(tmp_path / "second.py")
    origins = ImportObserver.imports(package.__name__, package, ("before", "after"))
    assert {path.name for key, path in origins if key == "origin_history.child"} == {"first.py", "second.py"}


def test_import_origin_callback_preserves_each_layer():
    from functools import partial

    def wrapped():
        pass

    def outer():
        pass

    # A cycle must terminate without losing either Python implementation.
    outer.__wrapped__ = wrapped
    wrapped.__wrapped__ = outer
    observer = ImportObserver(Path.cwd(), [])
    observer.callback(partial(outer))
    assert observer.callbacks == {outer.__code__, wrapped.__code__}


def count_dispatches(monkeypatch, after=None):
    original = test_execution.process.invoke
    calls = []

    def invoke(*args, **kwargs):
        calls.append(args[0])
        result = original(*args, **kwargs)
        if after is not None:
            after()
        return result

    monkeypatch.setattr(test_execution.process, 'invoke', invoke)
    return calls


@pytest.mark.parametrize(('body', 'expected', 'returncode'), [
    ('def test_interrupt():\n    raise KeyboardInterrupt()\n', 'interrupted', 2),
    ('import pytest\ndef test_stop():\n    pytest.exit("stop fixture", returncode=3)\n', 'blocked', 3),
])
def test_real_pytest_interrupt_is_retained_without_redispatch(project, tmp_path, monkeypatch, body, expected, returncode):
    put(project, 'tests/test_logic.py', body)
    directory = accept(project, tmp_path)
    calls = count_dispatches(monkeypatch)
    result = execute_task(directory)
    observed = result['execution']['result']
    assert outcome(result) == expected
    assert observed['process']['returncode'] == returncode
    assert observed['pytest']['session_started'] is True
    assert observed['pytest']['passed'] == 0
    before = (directory / 'record.json').read_bytes()
    assert outcome(execute_task(directory)) == expected
    assert len(calls) == 1
    assert (directory / 'record.json').read_bytes() == before


def test_cancel_before_start_cannot_claim_execution_or_retry(project, tmp_path, monkeypatch):
    directory = accept(project, tmp_path)
    cancel = Event()
    cancel.set()
    calls = count_dispatches(monkeypatch)
    result = test_change.execute_test_task(directory, cancel=cancel)
    saved = result['execution']['result']
    assert outcome(result) == 'interrupted'
    assert saved['process']['failure'] == 'cancelled_before_start'
    assert saved['pytest'] is None
    assert not (directory / 'pytest.json').exists()
    before = (directory / 'record.json').read_bytes()
    cancel.clear()
    assert outcome(execute_task(directory)) == 'interrupted'
    assert len(calls) == 1 and (directory / 'record.json').read_bytes() == before


@pytest.mark.parametrize(('damage', 'detail'), [
    ('mode', 'Invalid pytest mode'),
    ('structure', 'Invalid pytest evidence structure'),
    ('calls', 'Inconsistent test call evidence'),
    ('selection', 'outside the selected test files'),
    ('missing_roots', 'Invalid pytest import observations'),
    ('unknown_preload', 'Invalid pytest import observations'),
    ('session', 'does not establish this process execution'),
    ('exit', 'does not establish this process execution'),
    ('symlink', 'Invalid pytest evidence artifact'),
])
def test_successful_process_requires_valid_execution_local_observation(project, tmp_path, monkeypatch, damage, detail):
    if damage == 'symlink':
        import os

        target, link = tmp_path / 'link-target', tmp_path / 'link-capability'
        target.write_bytes(b'owned fixture')
        try:
            link.symlink_to(target)
        except OSError as error:
            if os.name == 'nt' and getattr(error, 'winerror', None) == 1314:
                pytest.skip('This host cannot create the symlink evidence fixture (WinError 1314)')
            raise
    directory = accept(project, tmp_path)

    def corrupt():
        path = directory / 'pytest.json'
        value = json.loads(path.read_text())
        assert value['passed'] == 1
        if damage == 'mode':
            value['collect_only'] = 0
        elif damage == 'structure':
            value['collected'] = [123]
        elif damage == 'calls':
            value['calls'] = 0
        elif damage == 'selection':
            value['collected'] = ['tests/foreign.py::test_pass']
        elif damage == 'missing_roots':
            del value['import_roots']
        elif damage == 'unknown_preload':
            value['startup_only'].append('not_a_reported_module')
        elif damage == 'session':
            value['session_started'] = False
        elif damage == 'exit':
            value['exit_code'] = 1
        elif damage == 'symlink':
            retained = directory / 'original-pytest.json'
            path.rename(retained)
            path.symlink_to(retained)
            return
        path.write_text(json.dumps(value), encoding='utf-8')

    calls = count_dispatches(monkeypatch, corrupt)
    result = execute_task(directory)
    saved = result['execution']['result']
    assert saved['process']['returncode'] == 0
    assert outcome(result) == 'blocked' and detail in saved['detail']
    before = (directory / 'record.json').read_bytes()
    assert outcome(inspect_task(directory)) == 'blocked'
    assert outcome(execute_task(directory)) == 'blocked'
    assert len(calls) == 1
    assert (directory / 'record.json').read_bytes() == before
    assert (project / 'src/demo/logic.py').read_text().endswith('    return 42\n')


@pytest.mark.parametrize('changed', ['source', 'observer', 'import_observer'])
def test_input_drift_after_successful_child_blocks_current_and_reused_success(project, tmp_path, monkeypatch, changed):
    worker = tmp_path / 'observer.py'
    worker.write_bytes(test_execution.WORKER.read_bytes())
    monkeypatch.setattr(test_execution, 'WORKER', worker)
    monkeypatch.setattr(test_change, 'WORKER', worker)
    target = project / 'src/demo/logic.py' if changed == 'source' else worker
    if changed == 'import_observer':
        target = tmp_path / 'imports.py'
        target.write_bytes(test_execution.IMPORT_OBSERVER.read_bytes())
        monkeypatch.setattr(test_execution, 'IMPORT_OBSERVER', target)
        monkeypatch.setattr(test_change, 'IMPORT_OBSERVER', target)
    directory = accept(project, tmp_path)

    def drift():
        target.write_bytes(target.read_bytes() + b'\n# changed after child completed\n')

    calls = count_dispatches(monkeypatch, drift)
    result = execute_task(directory)
    event_result = result['execution']['events'][0]['result']
    assert event_result['process']['returncode'] == 0
    assert event_result['pytest']['passed'] == 1
    assert event_result['outcome'] == 'blocked'
    assert ('Original source' if changed == 'source' else 'observer changed') in event_result['detail']
    assert outcome(result) == 'blocked'
    before = (directory / 'record.json').read_bytes()
    with pytest.raises(ValueError, match='Stale'):
        execute_task(directory)
    assert len(calls) == 1 and (directory / 'record.json').read_bytes() == before


@pytest.mark.parametrize(('field', 'value'), [
    ('task_id', 'foreign-producer'),
    ('probe_digest', '0' * 64),
    ('scope', ['probe.py']),
])
def test_edited_handoff_binding_cannot_authorize_test_dispatch(journey, capsys, field, value):
    producer = complete(journey, capsys)
    draft = linked(journey)
    directory = Path(draft['record_path']).parent
    if field == 'scope':
        draft['request']['selection']['scope'] = value
    else:
        draft['request']['source_task'][field] = value
    RunStore(directory, existing=True).save(draft)
    edited = read_task(directory)
    before = (directory / 'record.json').read_bytes()
    producer_before = (producer / 'record.json').read_bytes()
    calls_before = (journey[0] / 'calls.jsonl').read_bytes()
    with pytest.raises(ValueError, match='Stale or overridden repair handoff'):
        test_change.accept_test_task(directory, edited['checkpoint_digest'])
    assert (directory / 'record.json').read_bytes() == before
    assert (producer / 'record.json').read_bytes() == producer_before
    assert (journey[0] / 'calls.jsonl').read_bytes() == calls_before
    assert not (directory / 'inputs').exists()
    assert (journey[1] / 'unrelated.txt').read_text() == "Preserve this user's dirty work.\n"


def test_interpreter_drift_is_detected_without_modifying_installed_python(project, tmp_path, monkeypatch):
    import os
    import shutil
    import sys

    # A disposable interpreter uses the existing environment's libraries read-only.
    environment = tmp_path / 'python-environment'
    if os.name == 'nt':
        import venv

        venv.EnvBuilder(with_pip=False, symlinks=False).create(environment)
        executable = environment / 'Scripts/python.exe'
        packages = environment / 'Lib/site-packages'
        (packages / 'test-libraries.pth').write_text(
            'import sys; sys.path.append(' + ascii(str(Path(pytest.__file__).parent.parent)) + ')\n',
            encoding='ascii',
        )
    else:
        (environment / 'bin').mkdir(parents=True)
        executable = environment / 'bin/python'
        shutil.copy2(Path(sys.executable).resolve(), executable)
        (environment / 'pyvenv.cfg').write_text(
            f'home = {Path(sys._base_executable).resolve().parent}\n'
            'include-system-site-packages = true\n', encoding='utf-8'
        )
        # Keep the existing libraries, including standalone macOS libpython.
        (environment / 'lib').mkdir()
        for entry in (Path(sys.prefix) / 'lib').iterdir():
            (environment / 'lib' / entry.name).symlink_to(entry)
        for library in (Path(sys.base_prefix) / 'lib').glob('libpython*'):
            if not (environment / 'lib' / library.name).exists():
                (environment / 'lib' / library.name).symlink_to(library)
    directory = tmp_path / 'task'
    draft = test_change.create_test_task(project, directory, scope=['src/demo/logic.py'],
                                        interpreter=str(executable))
    test_change.accept_test_task(directory, draft['checkpoint_digest'])

    def drift():
        with executable.open('ab') as stream:
            stream.write(b'changed after completed child')

    calls = count_dispatches(monkeypatch, drift)
    result = execute_task(directory)
    observed = result['execution']['events'][0]['result']
    assert observed['process']['returncode'] == 0
    assert observed['pytest']['passed'] == 1
    assert observed['outcome'] == 'blocked'
    assert observed['detail'] == 'Interpreter changed during execution'
    before = (directory / 'record.json').read_bytes()
    with pytest.raises(ValueError, match='Stale interpreter/observer identity'):
        execute_task(directory)
    assert len(calls) == 1 and (directory / 'record.json').read_bytes() == before


@pytest.mark.parametrize('paused', [False, True])
def test_import_origin_rechecked_before_saved_pass_is_used(project, tmp_path, monkeypatch, capsys, paused):
    import sys
    from attune_harness.cli import main
    from attune_harness.spec_handoff import bind_test_evidence

    source = 'legacy_pkg/logic.py'
    put(project, source, 'value = 42\n')
    put(project, 'tests/test_logic.py', 'from legacy_pkg.logic import value\ndef test_pass(): assert value == 42\n')
    directory = tmp_path / 'legacy'
    draft = test_change.create_test_task(project, directory, scope=[source], interpreter=sys.executable)
    # A genuine v1 request runs the original worker without the import observer.
    del draft['request']['runner']['import_observer_sha256']
    store = RunStore(directory, existing=True)
    with store.lease():
        store.save(draft)
    test_change.accept_test_task(directory, draft['checkpoint_digest'])
    calls = count_dispatches(monkeypatch)
    execute_task(directory, max_operations=1 if paused else None)
    # Model a v1 pass, including the original observer binding and its journal copy.
    task = read_task(directory)
    run = task['execution']
    assert task['status'] == ('paused' if paused else 'completed')
    result = run['events'][0]['result']
    assert result['outcome'] == 'passed'
    path = directory / 'pytest.json'
    report = json.loads(path.read_bytes())
    assert 'startup_only' not in report
    report['module_origins']['legacy_pkg.logic'] = str(tmp_path / 'site-packages/legacy_pkg/logic.py')
    path.write_text(json.dumps(report), encoding='utf-8')
    metadata = next(item for item in result['artifacts'] if item['path'] == 'pytest.json')
    metadata.update(bytes=path.stat().st_size, sha256=test_execution.file_hash(path))
    if not paused:
        run['result'] = result
    store = RunStore(directory, existing=True)
    with store.lease():
        store.save(task)
    before = [(directory / name).read_bytes() for name in ('record.json', 'pytest.json')]
    for action, code in [('status', 0), ('resume', 2)]:
        assert main([action, str(directory)]) == code
        shown = json.loads(capsys.readouterr().out)
        current = shown['presentation']['current_result']
        assert current['outcome'] == 'blocked'
        assert current['historical_result_retained'] is True and source in current['detail']
    if not paused:
        with pytest.raises(ValueError, match='outside captured inputs'):
            bind_test_evidence(directory)
    assert len(calls) == 1
    assert [(directory / name).read_bytes() for name in ('record.json', 'pytest.json')] == before


@pytest.mark.parametrize(('source', 'name', 'rival', 'location', 'expected'), [
    ('pkg/logic.py', 'pkg.logic', None, 'installed', 'blocked'),
    ('lib/pkg/logic.py', 'pkg.logic', None, 'installed', 'blocked'),
    ('lib/pkg/logic.py', 'pkg.logic', None, 'removed', 'blocked'),
    ('lib/pkg/logic.py', 'pkg.logic', None, 'replaced', 'blocked'),
    ('lib/pkg/logic.py', 'pkg.logic', None, 'restored', '1 matched'),
    ('lib/pkg/logic.py', 'pkg.logic', None, 'earlier_alias', 'blocked'),
    ('lib/pkg/logic.py', 'pkg.logic', None, 'missing_history', 'blocked'),
    ('lib/pkg/logic.py', 'pkg.logic', None, 'relative_history', 'blocked'),
    ('lib/pkg/logic.py', 'pkg.logic', 'pkg/logic.py', 'rival', '1 ambiguous'),
    ('conftest.py', 'conftest', 'tests/conftest.py', 'rival', '1 ambiguous'),
    ('src/pkg/logic.py', 'pkg.logic', None, 'installed', 'blocked'),
    ('pkg/__init__.py', 'pkg', None, 'installed', 'blocked'),
    ('src/pkg/__init__.py', 'pkg', None, 'captured', '1 matched'),
    ('pkg/nested/logic.py', 'pkg.nested.logic', 'other/logic.py', 'captured', '1 matched'),
    ('logic.py', 'logic', None, 'captured', '1 matched'),
    ('pkg/logic.py', 'pkg.logic', None, 'absent', '1 not observed'),
    ('pkg/logic.py', 'pkg.logic', 'src/pkg/logic.py', 'rival', '1 ambiguous'),
    ('src/pkg.py', 'pkg', 'pkg/__init__.py', 'rival', '1 ambiguous'),
    ('pkg.logic.py', 'pkg.logic', None, 'installed', '1 ambiguous'),
    ('pkg/logic.py', 'pkg.logic', None, 'relative', 'blocked'),
    ('src/pkg/logic.py', 'src.pkg.logic', None, 'installed', 'blocked'),
    ('src/pkg/logic.py', 'src.pkg.logic', None, 'captured', '1 matched'),
    ('src/pkg/__init__.py', 'src.pkg', None, 'installed', 'blocked'),
    ('src/pkg/logic.py', 'pkg.logic', None, 'deleted', 'blocked'),
    ('pkg/logic.py', 'pkg.logic', None, 'deleted', 'blocked'),
    ('src/pkg/logic.py', 'pkg.logic', 'pkg/logic.py', 'installed', 'blocked'),
])
def test_import_origin_same_passing_counts(tmp_path, source, name, rival, location, expected):
    from attune_harness.review_contract import digest

    copied = tmp_path / 'inputs'
    files = {source: None if location == 'deleted' else {}}
    if rival:
        files[rival] = {}
    request = {
        'snapshot': {'files': files}, 'runner': {'interpreter': str(tmp_path / 'python')},
        'selection': {'changed_files': [source], 'selected': ['tests/test_logic.py']},
        'task_id': 'example',
    }
    origins = {}
    if location == 'captured':
        origins[name] = str(copied / 'subdir' / '..' / source)
    elif location == 'rival':
        origins[name] = str(copied / rival)
    elif location in ('installed', 'deleted'):
        origins[name] = str(tmp_path / 'site-packages' / source)
    elif location == 'relative':
        origins[name] = source
    report = {
        'token': digest(request), 'cwd': str(copied), 'manifest': digest(request['snapshot']),
        'operation': 'example:pytest:1', 'interpreter': request['runner']['interpreter'],
        'collected': ['tests/test_logic.py::test_ok'], 'exit_code': 0, 'calls': 1, 'passed': 1,
        'failed': 0, 'skipped': 0, 'setup_errors': 0, 'collection_errors': 0,
        'deselected': 0, 'collect_only': False, 'session_started': True,
    }
    if source.startswith('lib/') or source == 'conftest.py':
        request['runner']['import_observer_sha256'] = test_execution.file_hash(test_execution.IMPORT_OBSERVER)
        report.update(token=digest(request), import_roots=['lib', 'tests'], startup_only=[], earlier_origins={})
    if location in ('removed', 'replaced'):
        report['earlier_origins'][name] = [str(tmp_path / 'site-packages' / source)]
        if location == 'replaced':
            origins[name] = str(copied / source)
    elif location == 'restored':
        origins[name] = str(tmp_path / 'startup.py')
        report['startup_only'] = [name]
        report['earlier_origins'][name] = [str(copied / source)]
    elif location == 'earlier_alias':
        request['snapshot']['root'] = str(tmp_path / 'checkout')
        report.update(token=digest(request), manifest=digest(request['snapshot']))
        report['earlier_origins']['alias'] = [str(tmp_path / 'checkout' / source)]
    elif location == 'missing_history':
        del report['earlier_origins']
    elif location == 'relative_history':
        report['earlier_origins'][name] = [source]
    data = {**report, 'module_origins': origins}
    artifact = test_execution.artifact(tmp_path, 'pytest.json', json.dumps(data).encode())
    result = {'artifacts': [artifact], 'pytest': report, 'process': {'argv': [], 'returncode': 0}}
    path = tmp_path / 'pytest.json'
    if expected == 'blocked':
        reason = 'outside captured inputs'
        if location in ('relative', 'relative_history'):
            reason = 'Invalid module origin'
        elif location == 'missing_history':
            reason = 'Invalid pytest import observations'
        with pytest.raises(ValueError, match=reason):
            test_execution.observe(path, request, copied)
        with pytest.raises(ValueError, match=reason):
            test_execution.verify_saved_pass(tmp_path, request, result)
    else:
        assert test_execution.observe(path, request, copied) == data
        assert expected in test_execution.verify_saved_pass(tmp_path, request, result)


def test_import_origin_requires_the_bound_observer_on_resume(project, tmp_path, monkeypatch):
    directory = accept(project, tmp_path)
    calls = count_dispatches(monkeypatch)
    assert outcome(execute_task(directory)) == 'passed'
    checkpoint = directory / 'record.json'
    before = checkpoint.read_bytes()
    path = directory / 'pytest.json'
    original = path.read_bytes()
    for data in (original.replace(b'"passed": 1', b'"passed": 2'), None):
        if data is None:
            path.unlink()
        else:
            assert len(data) == len(original) and data != original
            path.write_bytes(data)
        for inspect in (inspect_task, execute_task):
            assert outcome(inspect(directory)) == 'blocked'
            assert checkpoint.read_bytes() == before
    path.write_bytes(original)
    task = read_task(directory)
    result = task['execution']['events'][0]['result']
    task['execution']['result'] = result
    observer = next(a for a in result['artifacts'] if a['path'] == 'pytest.json')
    for damage in ('missing_hash', 'missing_metadata'):
        if damage == 'missing_hash':
            del observer['sha256']
        else:
            result['artifacts'].remove(observer)
        store = RunStore(directory, existing=True)
        with store.lease():
            store.save(task)
        before = checkpoint.read_bytes()
        assert outcome(inspect_task(directory)) == outcome(execute_task(directory)) == 'blocked'
        assert len(calls) == 1 and checkpoint.read_bytes() == before
