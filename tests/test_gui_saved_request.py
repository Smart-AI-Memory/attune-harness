# qualify: platform
"""Read-only saved intent, freshness, and reproducible tutorial preparation."""
import json
from pathlib import Path
import runpy
from threading import Thread

import pytest
from attune_harness import gui
from attune_harness.task_contract import read_task
from test_gui import request
from test_gui_decisions import call, open_form, submission
from test_work_contract import work
from test_test_change import create, project  # noqa: F401


def prepare(tmp_path):
    example = Path(__file__).parents[1] / 'examples/browser-intake/prepare.py'
    record = runpy.run_path(str(example))['prepare'](tmp_path / 'training')
    return Path(record['record_path']).parent


def inspect(server):
    code, _, raw = request(server, '/workspace')
    assert code == 200
    return json.loads(raw)['tasks'][0]


def test_draft_save_accept_restart_inspection_has_no_write_or_dispatch(tmp_path):
    path = prepare(tmp_path)
    with gui.CompanionServer([path], edit=True) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            before = (path / 'record.json').read_bytes()
            saved = inspect(server)['saved_request']
            assert saved['intent']['goal'] is None and saved['intent']['scope'] == ['source.py']
            assert saved['fresh'] and not saved['accepted']
            assert (path / 'record.json').read_bytes() == before
            assert not (path / 'decision.json').exists() and not server.decisions.live
            form = open_form(server)
            assert call(server, '/decision/submit', submission(form, {'answers': {
                'answer_0': 'Group saved work by the decision it needs'}}))[0] == 200
            assert inspect(server)['saved_request']['intent']['goal'] == 'Group saved work by the decision it needs'
            form = open_form(server)
            assert len(form['display']['definition']['fields']) == 1
            assert call(server, '/decision/submit', submission(form, {'answers': {
                'answer_0': 'Each saved task shows its next decision'}}))[0] == 200
            form = open_form(server)
            assert call(server, '/decision/submit', submission(form, {'action': 'approve_task', 'confirmed': True}))[0] == 200
            before = (path / 'record.json').read_bytes()
            decision = (path / 'decision.json').read_bytes()
            saved = inspect(server)['saved_request']
            assert saved['accepted'] and saved['fresh']
            assert saved['revision'] == read_task(path)['request']['revision']
            assert saved['checkpoint'] == read_task(path)['checkpoint_digest']
            assert saved['intent']['acceptance'] == ['Each saved task shows its next decision']
            assert (path / 'record.json').read_bytes() == before
            assert (path / 'decision.json').read_bytes() == decision
            assert not server.decisions.live and server.builds is None
        finally:
            server.shutdown()
            thread.join(timeout=2)
    with gui.CompanionServer([path]) as reopened:
        assert reopened.decisions.inspect()[0]['saved_request'] == saved
        assert not reopened.decisions.live
    assert (path / 'record.json').read_bytes() == before
    assert not {'planning', 'build'} & read_task(path).keys()


def test_accepted_snapshot_is_retained_but_staleness_is_visible(tmp_path):
    path = prepare(tmp_path)
    from attune_harness.work_accept import WorkAcceptance
    import asyncio
    from attune_harness.work_runtime import answer_planning
    answer_planning(path, {'schema_version': 1, 'checkpoint_digest': read_task(path)['checkpoint_digest'],
                          'answers': {'answer_0': 'Sample goal', 'answer_1': 'Sample success'}})
    bridge = WorkAcceptance(path)
    async def accept():
        await bridge.open()
        await bridge.collect({**bridge.decision['display']['response_template'], 'action': 'approve_task', 'confirmed': True})
    asyncio.run(accept())
    before = (path / 'record.json').read_bytes()
    (tmp_path / 'training/project/source.py').write_text('changed input', encoding='utf-8')
    with gui.CompanionServer([path]) as server:
        item = server.decisions.inspect()[0]
        assert not item['saved_request']['fresh'] and item['saved_request']['freshness_note']
        assert item['saved_request']['accepted'] and item['saved_request']['intent']['goal'] == 'Sample goal'
        assert item['heading'] == 'Accepted intent — inputs changed'
        assert 'historical' in item['note'] and not item['available']
        assert not server.decisions.live
    assert (path / 'record.json').read_bytes() == before


def test_training_preparation_refuses_existing_directory(tmp_path):
    path = prepare(tmp_path)
    before = (path / 'record.json').read_bytes()
    example = Path(__file__).parents[1] / 'examples/browser-intake/prepare.py'
    with pytest.raises(FileExistsError):
        runpy.run_path(str(example))['prepare'](tmp_path / 'training')
    assert (path / 'record.json').read_bytes() == before


def test_automatic_open_preserves_another_live_form_and_never_accepts(tmp_path):
    path = prepare(tmp_path)
    with gui.CompanionServer([path], edit=True) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            item = inspect(server)
            payload = {k: item[k] for k in ('task', 'checkpoint')} | {'replace': False}
            before = (path / 'record.json').read_bytes()
            status, first = call(server, '/decision/open', payload)
            assert status == 200
            retained = (path / 'decision.json').read_bytes()
            status, refusal = call(server, '/decision/open', payload)
            assert status == 409
            assert refusal == (
                'A form is already open for this task. Reopening replaces it. '
                'Inspect saved state and reopen; do not replay a submission.'
            )
            assert (path / 'decision.json').read_bytes() == retained
            assert (path / 'record.json').read_bytes() == before
            assert server.decisions.live[item['task']][0] == first['decision']
            assert call(server, '/decision/submit', submission(first, {'answers': {
                'answer_0': 'My Capitalized goal\nwith a second line'}}))[0] == 200
            item = inspect(server)
            assert item['saved_request']['intent']['goal'] == 'My Capitalized goal\nwith a second line'
            payload = {k: item[k] for k in ('task', 'checkpoint')} | {'replace': False}
            status, remaining = call(server, '/decision/open', payload)
            assert status == 200 and len(remaining['display']['definition']['fields']) == 1
            assert 'observable result' in remaining['display']['definition']['fields'][0]['text']
            assert read_task(path)['acceptance'] is None
            assert not {'planning', 'build'} & read_task(path).keys()
            assert server.builds is None
        finally:
            server.shutdown()
            thread.join(timeout=2)


@pytest.mark.parametrize('replace', [None, 0, 1, 'false', [], {}])
def test_automatic_open_requires_boolean_replacement(tmp_path, replace):
    path = prepare(tmp_path)
    with gui.CompanionServer([path], edit=True) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            item = inspect(server)
            payload = {k: item[k] for k in ('task', 'checkpoint')} | {'replace': replace}
            assert call(server, '/decision/open', payload)[0] == 409
            assert not server.decisions.live
            assert not (path / 'decision.json').exists()
        finally:
            server.shutdown()
            thread.join(timeout=2)


def test_partial_save_reload_restores_only_current_same_view_collector(tmp_path):
    path = prepare(tmp_path)
    view = 'view-' + 'a' * 32
    with gui.CompanionServer([path], edit=True) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            item = inspect(server)
            payload = {k: item[k] for k in ('task', 'checkpoint')} | {'replace': False, 'view': view}
            code, initial = call(server, '/decision/open', payload)
            assert code == 200
            goal = 'My Capitalized goal\nwith a second line'
            assert call(server, '/decision/submit', submission(initial, {'answers': {'answer_0': goal}}))[0] == 200
            item = inspect(server)
            payload.update(checkpoint=item['checkpoint'])
            code, remaining = call(server, '/decision/open', payload)
            assert code == 200
            recovery = {k: remaining[k] for k in ('task', 'checkpoint', 'decision')} | {'view': view}
            before = (path / 'record.json').read_bytes()
            decision = (path / 'decision.json').read_bytes()
            for _ in range(2):
                code, restored = call(server, '/decision/restore', recovery)
                assert code == 200 and restored == remaining
            fields = restored['display']['definition']['fields']
            assert len(fields) == 1 and 'observable result' in fields[0]['text']
            assert restored['summary']['intent']['goal'] == goal
            assert restored['summary']['intent']['acceptance'] == []
            assert 'response_template' not in restored['display']
            assert (path / 'record.json').read_bytes() == before
            assert (path / 'decision.json').read_bytes() == decision
            assert server.decisions.live[item['task']][0] == remaining['decision']
            assert call(server, '/decision/restore', recovery | {'view': 'view-' + 'b' * 32})[0] == 409
            assert call(server, '/decision/restore', recovery, token=False)[0] == 403
            assert call(server, '/decision/restore', recovery, headers={'Origin': 'https://foreign.example'})[0] == 403
            assert (path / 'record.json').read_bytes() == before
            assert (path / 'decision.json').read_bytes() == decision
            assert read_task(path)['acceptance'] is None and server.builds is None
            assert not {'planning', 'build'} & read_task(path).keys()
            # A refused restoration does not consume the genuine view's response.
            assert call(server, '/decision/submit', submission(restored, {'answers': {'answer_0': 'The result is observable'}}))[0] == 200
            assert call(server, '/decision/restore', recovery)[0] == 409
        finally:
            server.shutdown()
            thread.join(timeout=2)


def test_draft_effects_drift_keeps_every_saved_request_readable(work, tmp_path):
    from test_work_build import prepare as prepare_effects
    prepare_effects(work, accept=False)
    path = work[2]['directory']
    other = prepare(tmp_path)
    before = (path / 'record.json').read_bytes()
    other_before = (other / 'record.json').read_bytes()
    (work[0] / 'unrelated.txt').write_text('Changed frozen input', encoding='utf-8')
    with gui.CompanionServer([path, other]) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            code, _, raw = request(server, '/workspace')
            assert code == 200
            stale, fresh = json.loads(raw)['tasks']
            assert stale['status'] == 'draft' and not stale['available']
            assert not stale['saved_request']['fresh']
            assert 'reconcile' in stale['saved_request']['freshness_note']
            assert stale['saved_request']['intent']['goal'] == 'Export every finding'
            assert fresh['saved_request']['fresh'] and fresh['available']
            assert not server.decisions.live
        finally:
            server.shutdown()
            thread.join(timeout=2)
    assert (path / 'record.json').read_bytes() == before
    assert (other / 'record.json').read_bytes() == other_before


def test_moved_second_task_recovers_only_after_restoring_original_directory(tmp_path):
    first = prepare(tmp_path / 'first')
    second = prepare(tmp_path / 'second')
    before = [(path / 'record.json').read_bytes() for path in (first, second)]
    with gui.CompanionServer([first, second], edit=True) as server:
        original = server.decisions.inspect()
        moved = second.rename(tmp_path / 'moved')
        available, missing = server.decisions.inspect()
        assert available == original[0]
        assert not missing['available'] and missing['task'] == original[1]['task']
        assert 'Restore the original task directory' in missing['note']
        assert 'Refresh forms' in missing['note']
        with pytest.raises(ValueError, match='Restore the original task directory'):
            server.decisions.open(missing['task'], original[1]['checkpoint'])
        assert not server.decisions.live and not second.exists()
        moved.rename(second)
        assert server.decisions.inspect() == original
    assert [(path / 'record.json').read_bytes() for path in (first, second)] == before


def test_mixed_forms_identify_the_unsupported_directory_without_exposing_it(project, tmp_path):
    feature = prepare(tmp_path)
    other, _ = create(project, tmp_path)
    before = [(path / 'record.json').read_bytes() for path in (feature, other)]
    with gui.CompanionServer([feature, other], edit=True) as server:
        first, second = server.decisions.inspect()
        assert first['available'] and not second['available']
        assert second['label'] == 'Task 2 in the launch command'
        assert 'attune-harness status' in second['note']
        assert str(other) not in json.dumps(second)
        with pytest.raises(ValueError, match='Only feature-work drafts'):
            server.decisions.open(second['task'], second['checkpoint'])
        assert not server.decisions.live
    assert [(path / 'record.json').read_bytes() for path in (feature, other)] == before
