"""Accepted task text stays bound across later state writes."""
# qualify: platform
import json
import pytest
from attune_harness import spec_state as state_module
from attune_harness.spec_state import SpecState, load_state, save_state
from test_spec_tasks import FULL


def receipt(task_id='1'):
    return {'task_id': task_id, 'test_evidence': {'fixture': 'state-writer-only'}}


def test_progress_save_preserves_first_acceptance_and_binds_next(tmp_path):
    plan = tmp_path / 'plan.md'
    plan.write_text(FULL + FULL.replace('id="1"', 'id="2"'))
    first = SpecState(str(plan), completed=['1'], task_receipts=[receipt()])
    save_state(first)
    original = first.task_content_digests['1']
    second = SpecState(str(plan), completed=['1', '2'], task_receipts=[receipt(), receipt('2')])
    save_state(second)
    assert second.task_content_digests['1'] == original
    assert set(second.task_content_digests) == {'1', '2'}
    before = plan.read_bytes()
    second.task_receipts[0]['test_evidence'] = {'fixture': 'replacement'}
    with pytest.raises(ValueError, match='receipt changed'):
        save_state(second)
    assert plan.read_bytes() == before


@pytest.mark.parametrize('prior', ['{"schema_version":2,"completed":false}', '{broken json}'])
def test_unreadable_history_cannot_be_restamped(tmp_path, prior):
    plan = tmp_path / 'plan.md'
    plan.write_text(FULL + '\n<!-- spec-state: ' + prior + ' -->\n')
    before = plan.read_bytes()
    with pytest.raises(ValueError, match='unreadable prior'):
        save_state(SpecState(str(plan)))
    assert plan.read_bytes() == before
    state = SpecState(str(plan), completed=['1'], task_receipts=[receipt()])
    with pytest.raises(ValueError, match='unreadable prior'):
        save_state(state)
    assert plan.read_bytes() == before and state.task_content_digests == {}


def test_duplicate_task_cannot_acquire_binding(tmp_path):
    plan = tmp_path / 'plan.md'
    plan.write_text(FULL + FULL)
    with pytest.raises(ValueError, match='unique task'):
        save_state(SpecState(str(plan), completed=['1'], task_receipts=[receipt()]))
    assert load_state(str(plan)) is None


def test_caller_cannot_override_binding_or_mint_it_on_failed_write(tmp_path, monkeypatch):
    plan = tmp_path / 'plan.md'
    plan.write_text(FULL)
    state = SpecState(str(plan), completed=['1'], task_receipts=[receipt()],
                      task_content_digests={'1': '0' * 64})
    with pytest.raises(ValueError, match='conflicts'):
        save_state(state)
    state.task_content_digests = {}
    def fail(*args):
        raise OSError('fixture disk failure')
    monkeypatch.setattr(state_module, '_atomic_write_text', fail)
    with pytest.raises(OSError, match='disk failure'):
        save_state(state)
    assert state.task_content_digests == {} and load_state(str(plan)) is None


@pytest.mark.parametrize('bindings', [[], {'1': False}, {'1':'short'}, {'2':'0'*64}])
def test_invalid_saved_content_bindings_refused(tmp_path, bindings):
    plan = tmp_path / 'plan.md'
    plan.write_text(FULL + '\n<!-- spec-state: ' + json.dumps({
        'schema_version':2, 'completed':['1'], 'task_content_digests':bindings}) + ' -->\n')
    with pytest.raises(ValueError, match='task_content_digests'):
        load_state(str(plan))


@pytest.mark.parametrize('bound', [True, False])
def test_drop_then_readd_cannot_rebind_old_evidence(tmp_path, bound):
    plan = tmp_path / 'plan.md'
    plan.write_text(FULL)
    state = SpecState(str(plan), completed=['1'], task_receipts=[receipt()] if bound else [])
    save_state(state)
    plan.write_text(plan.read_text().replace('Add user authentication', 'Unrelated task'))
    before = plan.read_bytes()
    with pytest.raises(ValueError, match='Cannot remove completed task acceptance'):
        save_state(SpecState(str(plan), completed=[], task_receipts=[]))
    assert plan.read_bytes() == before
    if bound:
        with pytest.raises(ValueError, match='content changed'):
            save_state(SpecState(str(plan), completed=['1'], task_receipts=[receipt()]))
    else:
        save_state(SpecState(str(plan), completed=['1'], task_receipts=[receipt()]))
    assert load_state(str(plan)).task_content_digests == state.task_content_digests


def test_summary_uses_current_bound_text_and_preserves_legacy_completion(tmp_path, capsys):
    from attune_harness.cli import main

    plan = tmp_path / 'plan.md'
    plan.write_text(FULL + FULL.replace('id="1"', 'id="2"'))
    save_state(SpecState(str(plan), completed=['1', '2'], task_receipts=[receipt()]))
    original = plan.read_bytes()
    changed = original.replace(b'Add user authentication', b'Change user authentication', 1)
    assert changed != original
    for content, marker, progress in [(changed, 'stale', '1/2'), (original, 'done', '2/2')]:
        plan.write_bytes(content)
        assert main(['spec', 'present', 'tasks', '--plan', str(plan)]) == 0
        rows = capsys.readouterr().out
        assert f'| {marker} | 1 |' in rows and '| done | 2 |' in rows
        assert main(['spec', 'present', 'progress', '--plan', str(plan)]) == 0
        assert progress in capsys.readouterr().out
        assert plan.read_bytes() == content


@pytest.mark.parametrize("bound", [False, True])
def test_duplicate_completed_id_cannot_complete_two_rows(tmp_path, capsys, bound):
    from attune_harness.cli import main

    plan = tmp_path / "plan.md"
    plan.write_text(FULL)
    save_state(SpecState(str(plan), completed=["1"], task_receipts=[receipt()] if bound else []))
    plan.write_text(FULL + plan.read_text())
    before = plan.read_bytes()
    assert main(["spec", "present", "progress", "--plan", str(plan)]) == 0
    assert "0/2" in capsys.readouterr().out
    assert main(["spec", "present", "tasks", "--plan", str(plan)]) == 0
    assert capsys.readouterr().out.count("| stale | 1 |") == 2
    assert plan.read_bytes() == before
