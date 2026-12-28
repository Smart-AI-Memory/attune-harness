"""Real SDK/stdio interop and the accepted retrieval scope. No model calls."""
import asyncio
import json
import sys
from pathlib import Path

import pytest

from attune_harness import mcp_server as module
from attune_harness.features import FeatureUnavailable
from attune_harness.review_store import REPLACE_RETRY_SECONDS, PersistenceError, read_record
from attune_harness.extensions import mutate
from test_review import case, change_config
from test_extensions import bundle, installed, extended

# How long a test waits for a durable receipt. The writer may spend up to
# REPLACE_RETRY_SECONDS (2.0 s) per save while a reader holds the record on
# Windows; after the 0.1.0 fix this test took 2.1 to 3.0 s across four
# Windows jobs and the sibling SDK test spends about 2.5 s on spawn plus
# real calls, so this is several contended saves, not a tight budget. Change
# it from junit timings, never pre-emptively: a longer wait would have made
# the 0.1.0 record-replace defect slower to notice, not easier to diagnose
# (O-42), and the child's boot script gives itself 15 s before 'fixture
# release missing', which would fail first. A miss reports how long it waited.
RECEIPT_DEADLINE_SECONDS = 5 * REPLACE_RETRY_SECONDS


@pytest.fixture
def mcp_case(extended):
    change_config(extended, lambda d: [p.update(tools=['evidence.search']) for p in d['participants'].values()])
    return extended


def make_scope(mcp_case):
    return module.RetrievalSession(mcp_case[0], mcp_case[1], 'alpha', mcp_case[2])


def test_scope_real_retrieval_and_bounded_budget(mcp_case):
    scope = make_scope(mcp_case)
    with scope.store.lease():
        scope.save()
        found = scope.invoke('harness.evidence.search', {'query': 'quartz policy', 'k': 3})
        absent = scope.invoke('harness.evidence.search', {'query': 'zzzznotfound', 'k': 3})
        assert found['status'] == 'retrieved' and found['sources']
        assert found['extension']['artifact_digest'] == scope.bindings['evidence']['artifact_digest']
        assert absent['status'] == 'no_results'
        with pytest.raises(PermissionError, match='budget'):
            scope.invoke('harness.evidence.search', {'query': 'quartz policy', 'k': 3})
        scope.finish()
    saved = read_record(mcp_case[2])
    assert saved['status'] == 'completed' and len(saved['events']) == 2
    assert all(e['state'] == 'completed' for e in saved['events'])


@pytest.mark.parametrize('tools', [['verify'], [], ['retrieve', 'verify']])
def test_unsupported_profile_grants_refused_before_store(case, tools):
    change_config(case, lambda d: d['participants']['alpha'].update(tools=tools))
    with pytest.raises(FeatureUnavailable, match='retrieval-only'):
        module.RetrievalSession(case[0], case[1], 'alpha', case[2])
    assert not case[2].exists()


@pytest.mark.parametrize('principal', ['missing', 'alpha'])
def test_unknown_or_zero_budget_principal_refused(case, principal):
    change_config(case, lambda d: d['participants']['alpha'].update(tools=['retrieve'], max_tool_calls=0))
    with pytest.raises(PermissionError):
        module.RetrievalSession(case[0], case[1], principal, case[2])
    assert not case[2].exists()


@pytest.mark.parametrize('name,args', [
    ('harness.verify', {}), ('harness.evidence.search', {'query': 'quartz', 'k': True}),
    ('harness.evidence.search', {'query': 'quartz', 'k': 3, 'corpus': '/tmp'}),
    ('harness.evidence.search', {'query': ' ', 'k': 3}),
])
def test_invalid_calls_never_dispatch(mcp_case, monkeypatch, name, args):
    scope = make_scope(mcp_case)
    monkeypatch.setattr(module, 'retrieve_sources', lambda *a, **k: pytest.fail('dispatched'))
    with pytest.raises((ValueError, PermissionError)):
        scope.invoke(name, args)
    assert not scope.record['events']


@pytest.mark.parametrize('action', ['disable', 'remove'])
def test_lifecycle_checked_per_call(mcp_case, installed, action):
    scope = make_scope(mcp_case)
    directory, state = installed
    mutate(directory, state['state_digest'], action)
    with pytest.raises(FeatureUnavailable):
        scope.invoke('harness.evidence.search', {'query': 'quartz', 'k': 3})
    assert not scope.record['events']


@pytest.mark.parametrize('file', ['guide.md', 'new.md'])
def test_changed_corpus_blocks_calls(mcp_case, file):
    scope = make_scope(mcp_case)
    (mcp_case[0].parent / 'project' / file).write_text('Changed source', encoding='utf-8')
    with pytest.raises(ValueError, match='changed'):
        scope.invoke('harness.evidence.search', {'query': 'quartz', 'k': 3})
    assert not scope.record['events']


def test_failed_feature_is_durable_and_consumes_budget(mcp_case, monkeypatch):
    scope = make_scope(mcp_case)
    def broken(*a, **k): raise RuntimeError('advertised but broken')
    monkeypatch.setattr(module, 'retrieve_sources', broken)
    with scope.store.lease():
        with pytest.raises(RuntimeError, match='broken'):
            scope.invoke('harness.evidence.search', {'query': 'quartz', 'k': 3})
        scope.finish()
    saved = read_record(mcp_case[2])
    assert saved['events'][0]['state'] == 'failed' and 'result' not in saved['events'][0]


def test_failed_persistence_stops_further_calls_and_writes(mcp_case, monkeypatch):
    scope = make_scope(mcp_case)
    writes = []
    def fail(_):
        writes.append(1)
        raise PersistenceError('disk unavailable')
    monkeypatch.setattr(scope.store, 'save', fail)
    for _ in range(2):
        with pytest.raises(PersistenceError):
            scope.invoke('harness.evidence.search', {'query': 'quartz', 'k': 3})
    scope.finish()
    assert len(writes) == 1


def test_interrupt_keeps_pending_work_unresolved(mcp_case, monkeypatch):
    scope = make_scope(mcp_case)
    def stop(*a, **k): raise KeyboardInterrupt()
    monkeypatch.setattr(module, 'retrieve_sources', stop)
    with scope.store.lease():
        with pytest.raises(KeyboardInterrupt):
            scope.invoke('harness.evidence.search', {'query': 'quartz', 'k': 3})
        scope.finish(interrupted=True)
    saved = read_record(mcp_case[2])
    assert saved['status'] == 'unresolved' and saved['events'][0]['state'] == 'pending'


def sdk_parameters(mcp_case, *, release=None):
    from mcp.client.stdio import StdioServerParameters
    source = str(Path(module.__file__).resolve().parent.parent)
    boot = f'import sys;sys.path.insert(0,{source!r});'
    if release is not None:
        boot += ('\nimport time\nfrom pathlib import Path\n'
                 'import attune_harness.mcp_server as m\nreal=m.retrieve_sources\n'
                 'def held_retrieve(*args, **kwargs):\n'
                 '    deadline=time.monotonic()+15\n'
                 f'    while not Path({str(release)!r}).exists():\n'
                 '        if time.monotonic() >= deadline: raise TimeoutError("fixture release missing")\n'
                 '        time.sleep(.01)\n'
                 '    time.sleep(1.25)\n'
                 '    return real(*args, **kwargs)\n'
                 'm.retrieve_sources=held_retrieve\n')
    boot += 'from attune_harness.cli import main;raise SystemExit(main(sys.argv[1:]))'
    return StdioServerParameters(command=sys.executable,args=['-c',boot,'mcp-serve','--request',str(mcp_case[0]),
           '--config',str(mcp_case[1]),'--participant','alpha','--session-dir',str(mcp_case[2])])


def test_sdk_stdio_discovery_schema_and_real_calls(mcp_case):
    pytest.importorskip('mcp')
    from mcp import ClientSession
    from mcp.client.stdio import stdio_client
    async def journey():
        async with stdio_client(sdk_parameters(mcp_case)) as (read, write):
            async with ClientSession(read, write, read_timeout_seconds=5) as client:
                init = await client.initialize()
                assert init.protocol_version == module.MCP_LEGACY_PROTOCOL and init.capabilities.tools
                assert not init.capabilities.tools.list_changed
                listing = await client.list_tools()
                assert [t.name for t in listing.tools] == ['harness.evidence.search']
                assert listing.tools[0].output_schema and listing.tools[0].annotations.read_only_hint
                for name, args in [('harness.missing', {}), ('harness.evidence.search', {'query':'quartz','k':True}),
                                   ('harness.evidence.search', {'query':'quartz','k':3,'corpus':'/tmp'})]:
                    assert (await client.call_tool(name,args)).is_error
                found = await client.call_tool('harness.evidence.search', {'query':'quartz policy','k':3})
                assert not found.is_error and found.structured_content['status'] == 'retrieved'
                assert json.loads(found.content[0].text) == found.structured_content
                assert (await client.call_tool('harness.evidence.search', {'query':'zzzzz','k':3})).structured_content['status'] == 'no_results'
                assert (await client.call_tool('harness.evidence.search', {'query':'quartz','k':3})).is_error
    asyncio.run(journey())
    saved = read_record(mcp_case[2])
    assert len(saved['events']) == 2 and all(e['state'] == 'completed' for e in saved['events'])


def test_sdk_cancellation_retains_started_call_receipt(mcp_case):
    pytest.importorskip('mcp')
    from mcp import ClientSession
    from mcp.client.stdio import stdio_client
    release = mcp_case[2].parent / 'release-retrieval'
    async def journey():
        def outcome(task):
            # A timeout alone hides why no receipt appeared; report what the call returned.
            if task is None or not task.done():
                return 'call still pending'
            if task.cancelled():
                return 'call cancelled'
            return repr(task.exception() or task.result())[:2000]

        async def observe(predicate, task=None):
            loop = asyncio.get_running_loop()
            started = loop.time()
            while True:
                saved = read_record(mcp_case[2])
                if predicate(saved['events']):
                    return saved
                waited = loop.time() - started
                assert waited < RECEIPT_DEADLINE_SECONDS, (
                    f'no receipt after {waited:.1f} s of {RECEIPT_DEADLINE_SECONDS:g} s',
                    outcome(task), saved)
                await asyncio.sleep(.02)

        async with stdio_client(sdk_parameters(mcp_case,release=release)) as (read,write):
            async with ClientSession(read,write) as client:
                await client.initialize()
                call = asyncio.create_task(client.call_tool('harness.evidence.search',
                    {'query':'quartz policy','k':3}))
                try:
                    # A timed request could be cancelled before any work started.
                    # Hold the child until its durable pending receipt is observed.
                    started = await observe(bool, call)
                    assert len(started['events']) == 1, started
                    assert started['events'][0]['state'] == 'pending', started
                    call.cancel()  # The SDK sends the protocol cancellation notification.
                    with pytest.raises(asyncio.CancelledError):
                        await call
                finally:
                    release.touch()
                    if not call.done():
                        call.cancel()
                        with pytest.raises(asyncio.CancelledError):
                            await call
                # Retrieval takes >1s after release, exceeding the old poll budget.
                saved = await observe(lambda events: events and events[0]['state'] != 'pending', call)
                assert len(saved['events']) == 1, saved
                assert saved['events'][0]['state'] == 'completed', saved
                assert saved['events'][0]['result']['status'] == 'retrieved'
    asyncio.run(journey())


def test_cli_missing_mcp_keeps_stdout_clean(mcp_case, monkeypatch, capsys):
    from attune_harness.cli import main
    def missing(*args): raise FeatureUnavailable('mcp is missing')
    monkeypatch.setattr(module,'require_feature',missing)
    assert main(['mcp-serve','--request',str(mcp_case[0]),'--config',str(mcp_case[1]),
                 '--participant','alpha','--session-dir',str(mcp_case[2])]) == 2
    output = capsys.readouterr()
    assert output.out == '' and 'missing' in output.err


def test_cli_inspection_does_not_reexecute_running_record(mcp_case, capsys):
    from attune_harness.cli import main
    scope = make_scope(mcp_case)
    with scope.store.lease():
        scope.save()
        assert main(['mcp-inspect',str(mcp_case[2])]) == 2
        result = json.loads(capsys.readouterr().out)
        assert result['status'] == 'unresolved' and result['persisted_status'] == 'running'
        assert read_record(mcp_case[2])['status'] == 'running'
        scope.finish()
    assert main(['mcp-inspect',str(mcp_case[2])]) == 0
    assert json.loads(capsys.readouterr().out)['status'] == 'completed'
    assert main(['mcp-inspect',str(mcp_case[2]/'missing')]) == 2
    assert json.loads(capsys.readouterr().out)['status'] == 'failed'


def test_current_protocol_discovery_and_call(mcp_case):
    pytest.importorskip('mcp')
    from mcp import Client
    async def journey():
        async with Client(sdk_parameters(mcp_case),mode=module.MCP_PROTOCOL,read_timeout_seconds=5) as client:
            assert client.protocol_version == module.MCP_PROTOCOL
            tools = await client.list_tools()
            assert tools.tools[0].name == 'harness.evidence.search'
            result = await client.call_tool('harness.evidence.search',{'query':'quartz policy','k':3})
            assert not result.is_error and result.structured_content['status'] == 'retrieved'
    asyncio.run(journey())


def test_wrong_result_shape_is_failed_receipt(mcp_case,monkeypatch):
    import jsonschema
    scope=make_scope(mcp_case)
    monkeypatch.setattr(module,'retrieve_sources',lambda *a,**k:{'status':'verified'})
    with scope.store.lease():
        with pytest.raises(jsonschema.ValidationError):
            scope.invoke('harness.evidence.search',{'query':'quartz policy','k':3})
    assert read_record(mcp_case[2])['events'][0]['state']=='failed'


def test_local_coding_task_over_stdio_without_provider(tmp_path):
    pytest.importorskip('mcp')
    from mcp import ClientSession
    from mcp.client.stdio import StdioServerParameters, stdio_client
    from attune_harness.retrieval_task import task_template

    corpus = tmp_path / 'corpus'
    corpus.mkdir()
    (corpus / 'policy.md').write_text('# Quartz storage policy\nKeep the original receipt.')
    request = tmp_path / 'task.json'
    task = task_template(None, None, 'Find the policy', max_calls=2, corpus=corpus)
    task['accepted'] = True
    request.write_text(json.dumps(task))
    directory = tmp_path / 'session'
    source = str(Path(module.__file__).resolve().parents[1])
    boot = f'import sys; sys.path.insert(0, {source!r}); from attune_harness.cli import main; sys.exit(main())'
    params = StdioServerParameters(command=sys.executable, args=[
        '-I', '-c', boot, 'mcp-serve', '--request', str(request),
        '--participant', 'coding-agent', '--session-dir', str(directory)])

    async def journey():
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write, read_timeout_seconds=5) as client:
                await client.initialize()
                tool, = (await client.list_tools()).tools
                assert tool.name == 'harness.retrieve' and tool.annotations.read_only_hint
                assert tool.annotations.open_world_hint is False
                invalid = await client.call_tool(tool.name, {'query': 'quartz', 'k': 1, 'corpus': str(tmp_path)})
                assert invalid.is_error
                answer = await client.call_tool(tool.name, {'query': 'quartz storage', 'k': 1})
                assert answer.structured_content['sources'][0]['path'] == 'policy.md'
                miss = await client.call_tool(tool.name, {'query': 'zzxxxxx', 'k': 1})
                assert miss.structured_content['status'] == 'no_results'
                exhausted = await client.call_tool(tool.name, {'query': 'quartz', 'k': 1})
                assert exhausted.is_error and 'budget exhausted' in exhausted.content[0].text

    asyncio.run(journey())
    events = read_record(directory)['events']
    assert len(events) == 2 and all(event['effect_class'] == 'read_only' for event in events)
