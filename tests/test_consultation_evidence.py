"""Primary-source inspection does not mistake citation location for support."""
# qualify: platform

import copy

import pytest

from attune_harness.consultation_evidence import assessment, claims, lines
from attune_harness.command_environment import NOTICE
from test_openai_funding import api  # Offline transport fixture with synthetic credentials.


def record():
    return {'checkpoint_digest': 'before', 'contract': {'snapshot': {'digest': 'snapshot',
            'files': {'x.py': {'text': 'first\r\nactual assignment\r\nthird\r\n'}}}},
            'answers': [{'round': 0, 'participant': 'critic', 'answer': {'evidence': [
                {'path': 'x.py', 'line': 2, 'detail': 'False claim: this line proves total isolation'}]}}]}


def test_false_in_range_claim_is_unchecked_and_can_be_rejected_without_rewriting_answer():
    value = record()
    original = copy.deepcopy(value['answers'])
    row = claims(value)[0]
    assert row['support'] == 'unchecked'
    assert row['source'] == [{'line': 1, 'text': 'first'}, {'line': 2, 'text': 'actual assignment'},
                             {'line': 3, 'text': 'third'}]
    decision = assessment(value, 0, 'critic', 0, 'rejected', 'The frozen line does not support isolation')
    value['citation_assessments'] = [decision]
    assert claims(value)[0]['support'] == 'rejected'
    assert value['answers'] == original and decision['authority'] == 'advisory_host_assessment'
    assert decision['prior_checkpoint'] == 'before' and decision['snapshot_digest'] == 'snapshot'


@pytest.mark.parametrize('text,expected', [('', ['']), ('a\n', ['a']), ('a\r\nb', ['a', 'b']),
                                         ('a\vb\u2028c', ['a\vb\u2028c']), ('a\r', ['a\r'])])
def test_editor_line_numbering_preserves_control_content(text, expected):
    assert lines(text) == expected


@pytest.mark.parametrize('args', [(True, 'critic', 0, 'supported'), (0, 'unknown', 0, 'supported'),
                                 (0, 'critic', True, 'supported'), (0, 'critic', 1, 'supported'),
                                 (0, 'critic', 0, 'approve')])
def test_invalid_host_selector_or_decision_refuses(args):
    with pytest.raises(ValueError):
        assessment(record(), *args, 'Host note')


def test_real_saved_cli_inspection_and_rejection_never_dispatch_or_rewrite_model(tmp_path, capsys):
    import json
    import sys
    from attune_harness import consultation as c
    from attune_harness.cli import main

    root = tmp_path / 'source'
    root.mkdir()
    (root / 'x.py').write_bytes(b'first\r\nactual assignment\r\nthird\r\n')
    script, calls = tmp_path / 'seat.py', tmp_path / 'calls'
    script.write_text('import hashlib,json,pathlib,sys\n'
                      'raw=sys.stdin.read()\n'
                      f'with pathlib.Path({str(calls)!r}).open("ab") as calls: calls.write(b"called\\n")\n'
                      f'answer={record()["answers"][0]["answer"]!r}\n'
                      'answer.update(verdict="recommend",summary="Inspect the claim")\n'
                      'print(json.dumps({"version":1,"request_digest":hashlib.sha256(raw.encode()).hexdigest(),'
                      '"text":json.dumps(answer)}))\n', encoding='utf-8')
    cfg = {'schema_version': 1, 'question': 'Inspect', 'author': {'provider': 'codex', 'model': 'gpt-6'},
           'participants': {'critic': {'adapter': 'command', 'identity': {'provider': 'fixture', 'model': 'fixture'},
                                      'timeout': 3, 'command': [sys.executable, str(script)]}}, 'rounds': 1}
    directory = tmp_path / 'run'
    prepared = c.prepare('source-review', root, ['x.py'], cfg, directory)
    completed = c.run(directory, prepared['contract_digest'], allow_external=True)
    completed = c.load(directory)  # Compare the persisted JSON forms, including argv arrays.
    original_answers, original_events = copy.deepcopy(completed['answers']), copy.deepcopy(completed['events'])
    (root / 'x.py').write_bytes(b'changed checkout')
    before = (directory / 'record.json').read_bytes()
    assert main(['source-review', 'evidence', str(directory)]) == 0
    view = json.loads(capsys.readouterr().out)
    assert view['claims'][0]['source'][1]['text'] == 'actual assignment'
    assert view['claims'][0]['support'] == 'unchecked'
    assert (directory / 'record.json').read_bytes() == before
    common = ['source-review', 'assess-citation', str(directory), '--round', '0', '--participant', 'critic',
              '--citation', '0', '--decision', 'rejected', '--note', 'This line does not prove isolation']
    assert main([*common, '--checkpoint', 'stale']) == 2
    capsys.readouterr()
    assert (directory / 'record.json').read_bytes() == before
    assert main([*common, '--checkpoint', completed['checkpoint_digest']]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result['answers'] == original_answers and result['events'] == original_events
    assert c.inspect_evidence(directory)['claims'][0]['support'] == 'rejected'
    with pytest.raises(ValueError, match='Terminal'):
        c.run(directory, prepared['contract_digest'], allow_external=True)
    assert calls.read_bytes() == b'called\n'


def test_assessment_bound_and_writer_lease_refuse(tmp_path):
    from attune_harness import consultation as c
    from attune_harness.review_store import RunStore

    root = tmp_path / 'source'
    root.mkdir()
    (root / 'x.py').write_text('x=1\n')
    cfg = {'schema_version': 1, 'question': 'Inspect', 'author': {'provider': 'codex', 'model': 'gpt-6'},
           'participants': {'critic': {'adapter': 'command', 'identity': {'provider': 'fixture', 'model': 'fixture'},
                                      'timeout': 3, 'command': ['unused']}}, 'rounds': 1}
    directory = tmp_path / 'run'
    prepared = c.prepare('source-review', root, ['x.py'], cfg, directory)
    with RunStore(directory, existing=True).lease():
        with pytest.raises(OSError, match='busy'):
            c.assess_citation(directory, prepared['checkpoint_digest'], 0, 'critic', 0, 'rejected', 'No support')
    value = record()
    value['citation_assessments'] = [{}] * 128
    with pytest.raises(ValueError, match='bound'):
        assessment(value, 0, 'critic', 0, 'rejected', 'No support')


@pytest.mark.parametrize('status', ['partial', 'unresolved', 'paused', 'cancelled', 'completed'])
def test_cli_assessment_success_preserves_owner_outcome_and_refused_retry(tmp_path, capsys, status):
    import json
    from attune_harness import consultation as c
    from attune_harness.cli import main
    from attune_harness.review_store import RunStore
    from test_consultation import prepared, completed

    _, directory, initial = prepared(tmp_path, 'roundtable')
    calls = []
    def dispatcher(config, turn, *args):
        calls.append(turn['participant'])
        if (turn['round'], turn['participant']) == (0, 'critic'):
            if status == 'unresolved':
                raise KeyboardInterrupt
            if status in ('partial', 'cancelled'):
                return {'status': 'failed' if status == 'partial' else status, 'answer': None, 'identity': {},
                        'error': {'effects': 'unknown'}, 'process': None}
        result = completed()
        result['answer']['evidence'] = [{'path': 'x.py', 'line': 1, 'detail': 'Assignment'}]
        return result
    if status == 'unresolved':
        with pytest.raises(KeyboardInterrupt):
            c.run(directory, initial['contract_digest'], allow_external=True, dispatcher=dispatcher)
    else:
        c.run(directory, initial['contract_digest'], allow_external=True, dispatcher=dispatcher,
              max_operations=1 if status == 'paused' else None)
    before = c.load(directory)
    assert before['status'] == status
    dispatch_count = len(calls)
    first = before['answers'][0]
    common = ['roundtable', 'assess-citation', str(directory), '--round', str(first['round']),
              '--participant', first['participant'], '--citation', '0', '--decision', 'supported',
              '--note', 'The assignment is present', '--checkpoint', before['checkpoint_digest']]
    saved_bytes = (directory / 'record.json').read_bytes()
    for option, invalid in [('--participant', 'unknown'), ('--citation', '1'), ('--note', '')]:
        refused = common.copy()
        refused[refused.index(option) + 1] = invalid
        assert main(refused) == 2
        assert json.loads(capsys.readouterr().out)['status'] == 'refused'
        assert (directory / 'record.json').read_bytes() == saved_bytes
    with RunStore(directory, existing=True).lease():
        assert main(common) == 2
        assert json.loads(capsys.readouterr().out)['status'] == 'refused'
        assert (directory / 'record.json').read_bytes() == saved_bytes
    assert main(common) == 0
    emitted = json.loads(capsys.readouterr().out)
    after = c.load(directory)
    assert emitted == {**after, 'deprecations': [NOTICE]}
    assert 'deprecations' not in after
    assert after['status'] == status
    assert after['answers'] == before['answers'] and after['events'] == before['events']
    assert after['checkpoint_digest'] != before['checkpoint_digest']
    assert len(after['citation_assessments']) == 1
    assert c.inspect_evidence(directory)['claims'][0]['support'] == 'supported'
    # Status/evidence still report the underlying failed/unresolved owner at exit 2.
    for action in ('status', 'evidence'):
        assert main(['roundtable', action, str(directory)]) == (2 if status in ('partial', 'unresolved') else 0)
        assert json.loads(capsys.readouterr().out)['status'] == status
    persisted = (directory / 'record.json').read_bytes()
    assert main(common) == 2
    retry = json.loads(capsys.readouterr().out)
    assert retry['status'] == 'refused' and 'Stale citation assessment checkpoint' in retry['error']['detail']
    assert (directory / 'record.json').read_bytes() == persisted
    assert len(calls) == dispatch_count


def test_assessed_answer_survives_cancellation_during_saved_replay(tmp_path, monkeypatch):
    from threading import Event
    from attune_harness import consultation as c
    from test_consultation import prepared, completed

    _, directory, initial = prepared(tmp_path, 'roundtable')
    calls = []
    def dispatch(*args):
        calls.append(1)
        result = completed()
        result['answer']['evidence'] = [{'path': 'x.py', 'line': 1, 'detail': 'Claim'}]
        return result
    paused = c.run(directory, initial['contract_digest'], allow_external=True,
                   max_operations=2, dispatcher=dispatch)
    second = paused['answers'][1]
    assessed = c.assess_citation(directory, paused['checkpoint_digest'], second['round'],
                                second['participant'], 0, 'rejected', 'No support')
    saved_answers, saved_events = copy.deepcopy(assessed['answers']), copy.deepcopy(assessed['events'])
    cancel = Event()
    original = c.RecoveryCursor.begin
    def replay_then_cancel(self, *args, **kwargs):
        result = original(self, *args, **kwargs)
        cancel.set()
        return result
    monkeypatch.setattr(c.RecoveryCursor, 'begin', replay_then_cancel)
    c.run(directory, initial['contract_digest'], allow_external=True, cancel=cancel, dispatcher=dispatch)
    retained = c.load(directory)
    assert retained['status'] == 'cancelled'
    assert retained['answers'] == saved_answers and retained['events'] == saved_events
    assert retained['citation_assessments'] == assessed['citation_assessments']
    assert c.inspect_evidence(directory)['claims'][1]['support'] == 'rejected'
    assert len(calls) == 2


def assessed_roundtable(tmp_path):
    from attune_harness import consultation as c
    from test_consultation import prepared, completed

    _, directory, initial = prepared(tmp_path, 'roundtable')
    def dispatcher(*args):
        result = completed()
        result['answer']['evidence'] = [{'path': 'x.py', 'line': 1, 'detail': 'Assignment'}]
        return result
    c.run(directory, initial['contract_digest'], allow_external=True, dispatcher=dispatcher)
    return directory, c.load(directory)


def batch(record, decision='rejected'):
    return [{'round': a['round'], 'participant': a['participant'], 'citation': 0, 'decision': decision,
             'note': f'Checked {a["participant"]}'} for a in record['answers']]


def test_batch_assessment_appends_all_against_one_checkpoint(tmp_path, capsys):
    import json
    from attune_harness import consultation as c
    from attune_harness.cli import main

    directory, before = assessed_roundtable(tmp_path)
    decisions = batch(before)
    assert len(decisions) == len(before['answers']) == 4  # two seats, two rounds
    path = tmp_path / 'decisions.json'
    path.write_text(json.dumps(decisions), encoding='utf-8')
    assert main(['roundtable', 'assess-citation', str(directory), '--checkpoint', before['checkpoint_digest'],
                 '--decisions', str(path)]) == 0
    capsys.readouterr()
    after = c.load(directory)  # The saved batch passes owner validation.
    assert after['answers'] == before['answers'] and after['events'] == before['events']
    assert [(i['participant'], i['decision']) for i in after['citation_assessments']] == \
        [(d['participant'], 'rejected') for d in decisions]
    assert {i['prior_checkpoint'] for i in after['citation_assessments']} == {before['checkpoint_digest']}
    assert {row['support'] for row in c.inspect_evidence(directory)['claims']} == {'rejected'}
    # One advance: the pre-batch checkpoint is now stale for a second batch.
    assert main(['roundtable', 'assess-citation', str(directory), '--checkpoint', before['checkpoint_digest'],
                 '--decisions', str(path)]) == 2
    assert 'Stale' in json.loads(capsys.readouterr().out)['error']['detail']


@pytest.mark.parametrize('mutate,message', [
    (lambda d: d[1].update(participant='unknown'), 'Citation decision 1: Unknown saved citation'),
    (lambda d: d.append(dict(d[0])), 'Citation decision 4: Duplicate citation selector'),
    (lambda d: d[0].update(extra=True), 'Citation decision 0: Expected fields'),
    (lambda d: d[1].update(note=''), 'Citation decision 1:'),
    (lambda d: d[0].update(round=True), 'Citation decision 0: Citation selectors must be integers'),
    (lambda d: d.clear(), 'non-empty list'),
])
def test_one_invalid_entry_refuses_the_whole_batch(tmp_path, capsys, mutate, message):
    import json
    from attune_harness.cli import main

    directory, before = assessed_roundtable(tmp_path)
    decisions = batch(before)
    mutate(decisions)
    path = tmp_path / 'decisions.json'
    path.write_text(json.dumps(decisions), encoding='utf-8')
    saved = (directory / 'record.json').read_bytes()
    assert main(['roundtable', 'assess-citation', str(directory), '--checkpoint', before['checkpoint_digest'],
                 '--decisions', str(path)]) == 2
    refused = json.loads(capsys.readouterr().out)
    assert refused['status'] == 'refused' and message in refused['error']['detail']
    assert (directory / 'record.json').read_bytes() == saved


def test_batch_counts_toward_the_assessment_bound(tmp_path):
    from attune_harness import consultation as c

    directory, record = assessed_roundtable(tmp_path)
    first = batch(record)[0]
    for _ in range(127):
        record = c.assess_citations(directory, record['checkpoint_digest'], [first])
    saved = (directory / 'record.json').read_bytes()
    with pytest.raises(ValueError, match='bound'):
        c.assess_citations(directory, record['checkpoint_digest'], batch(record))
    assert (directory / 'record.json').read_bytes() == saved
    assert len(c.assess_citations(directory, record['checkpoint_digest'], [first])['citation_assessments']) == 128


@pytest.mark.parametrize('extra,message', [(['--note', 'Also single'], 'not both'), ([], 'needs --round')])
def test_cli_single_and_batch_options_are_exclusive(tmp_path, capsys, extra, message):
    import json
    from attune_harness.cli import main

    directory, before = assessed_roundtable(tmp_path)
    path = tmp_path / 'decisions.json'
    path.write_text(json.dumps(batch(before)), encoding='utf-8')
    args = ['roundtable', 'assess-citation', str(directory), '--checkpoint', before['checkpoint_digest']]
    args += ['--decisions', str(path), *extra] if extra else ['--participant', 'x']
    saved = (directory / 'record.json').read_bytes()
    assert main(args) == 2
    assert message in json.loads(capsys.readouterr().out)['error']['detail']
    assert (directory / 'record.json').read_bytes() == saved


def test_recovered_assessments_keep_their_round_and_participant(tmp_path, monkeypatch):
    from attune_harness import consultation as c
    from attune_harness.review_store import RunStore
    from test_consultation import prepared, objection, last_reply_checkpoint

    _, directory, initial = prepared(tmp_path, 'roundtable')
    last_reply_checkpoint(directory, initial, monkeypatch, objection)
    interrupted = c.load(directory)
    assessed = c.assess_citation(directory, interrupted['checkpoint_digest'], 1, 'critic',
                                 0, 'rejected', 'Counterexample')
    # A legacy record may already contain assessments alongside a stale summary.
    store = RunStore(directory, existing=True)
    with store.lease():
        store.save({**assessed, 'answers': assessed['answers'][:1]})
    before = (directory / 'record.json').read_bytes()
    rows = c.inspect_evidence(directory)['claims']
    assert [(r['round'], r['participant'], r['support']) for r in rows] == [
        (0, 'reviewer', 'unchecked'), (0, 'critic', 'unchecked'),
        (1, 'reviewer', 'unchecked'), (1, 'critic', 'rejected')]
    assert rows[-1]['assessments'] == assessed['citation_assessments']
    assert (directory / 'record.json').read_bytes() == before
    resumed = c.run(directory, initial['contract_digest'], allow_external=True,
                    dispatcher=lambda *args: pytest.fail('unexpected dispatch'))
    assert resumed['citation_assessments'] == assessed['citation_assessments']
    assert c.inspect_evidence(directory)['claims'] == rows


def test_recovery_uses_only_the_current_retry_and_keeps_configured_order(tmp_path, monkeypatch):
    from attune_harness import consultation as c
    from test_consultation import last_reply_checkpoint, objection
    from test_consultation_partial import stopped

    directory, initial, partial, _ = stopped(tmp_path)
    reopened = c.reconcile(directory, partial['checkpoint_digest'], 0, 'reviewer', retry_refused=True)
    assert [a['participant'] for a in c.answer_view(reopened)['answers']] == ['critic']
    _, final = last_reply_checkpoint(directory, initial, monkeypatch, objection)
    interrupted = c.load(directory)
    assert interrupted['events'][0]['attempts'] == 2
    assert interrupted['recovery']['reconciliations'][0]['previous']['result']['status'] == 'failed'
    assert [a['participant'] for a in interrupted['answers']] == ['critic']
    assert [a['participant'] for a in c.answer_view(interrupted)['answers']] == ['reviewer', 'critic']
    assert [r['participant'] for r in c.inspect_evidence(directory)['claims']] == ['reviewer']
    assert c.run(directory, initial['contract_digest'], allow_external=True,
                 dispatcher=lambda *args: pytest.fail('unexpected retry')) == final


@pytest.mark.parametrize('change', ['duplicate', 'wrong_round', 'assignment', 'request', 'citation'])
def test_recovery_rejects_inconsistent_saved_turns_before_display(tmp_path, change):
    from attune_harness import consultation as c
    from attune_harness.review_store import RunStore
    from test_consultation import prepared, objection

    _, directory, initial = prepared(tmp_path)
    record = c.run(directory, initial['contract_digest'], allow_external=True, dispatcher=objection)
    event = record['events'][0]
    if change == 'duplicate':
        record['answers'] *= 2
    elif change == 'wrong_round':
        record['answers'][0]['round'] = False
    else:
        record['answers'] = []
        if change == 'assignment':
            event['result']['participant'] = 'another-seat'
        elif change == 'request':
            event['request_digest'] = '0' * 64
        else:
            event['result']['answer']['evidence'][0]['line'] = 123
    store = RunStore(directory, existing=True)
    with store.lease():
        store.save(record)
    before = (directory / 'record.json').read_bytes()
    with pytest.raises(ValueError):
        c.inspect_evidence(directory)
    assert (directory / 'record.json').read_bytes() == before


def test_funded_reply_recovery_preserves_usage_without_another_call(tmp_path, api, monkeypatch):
    from attune_harness import consultation as c
    from attune_harness.review_contract import canonical
    from test_consultation import last_reply_checkpoint
    from test_openai_funding import KEY_NAME, prepare

    directory, initial = prepare(tmp_path)
    _, done = last_reply_checkpoint(directory, initial, monkeypatch, c.dispatch, allow_api_spend=True)
    assert len(api.calls) == 1
    assert done['events'][0]['funding']['dispatch_outcome'] == 'completed'
    assert done['answers'][0]['identity']['usage']['state'] == 'reported'

    def unexpected(*args, **kwargs):
        pytest.fail('Recovery attempted another funded admission')

    monkeypatch.delenv(KEY_NAME)
    monkeypatch.setattr('attune_harness.participant_funding.admit', unexpected)
    assert len(c.inspect_evidence(directory)['claims']) == 1
    restored = c.run(directory, initial['contract_digest'], allow_external=True, allow_api_spend=True)
    assert len(api.calls) == 1
    assert canonical(restored) == canonical(done)
