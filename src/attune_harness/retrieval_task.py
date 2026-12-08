"""Accepted coding-agent retrieval intake without a synthetic review document."""

from pathlib import Path

from .features import read_text
from .recovery import snapshot_sources
from .review_contract import bounded_text, digest, fields, parse_json, versioned
from .voyage_index import load_selection, selection
from .voyage_sources import identifier


def task_template(cfg, generation, objective, participant='coding-agent', max_calls=8, *, corpus=None):
    bounded_text(objective, 'objective')
    identifier(participant, 'participant')
    if type(max_calls) is not int or not 1 <= max_calls <= 8:
        raise ValueError('max_calls must be an integer in 1..8')
    if corpus is not None:
        if cfg is not None or generation is not None:
            raise ValueError('A local corpus cannot select a Voyage config or generation')
        root = Path(corpus).resolve()
        source = {'local_corpus': {'root': str(root), 'snapshot_sha256': digest(snapshot_sources(root))}}
    else:
        if cfg is None or generation is None:
            raise ValueError('Voyage retrieval requires both --config and --generation')
        source = {'retrieval': selection(cfg, generation)}
    return {'schema_version': 1, 'kind': 'retrieval-task', 'accepted': False, 'objective': objective, **source,
            'participants': {participant: {'tools': ['retrieve'], 'max_tool_calls': max_calls}}}


def prepare_task(path):
    value = parse_json(read_text(path, 131072))
    local = isinstance(value, dict) and 'local_corpus' in value
    source = 'local_corpus' if local else 'retrieval'
    fields(value, ('schema_version', 'kind', 'accepted', 'objective', source, 'participants'))
    versioned(value)
    if value['kind'] != 'retrieval-task' or value['accepted'] is not True:
        raise ValueError('Coding retrieval task must be explicitly accepted')
    bounded_text(value['objective'], 'objective')
    roster = value['participants']
    if not isinstance(roster, dict) or not 1 <= len(roster) <= 16:
        raise ValueError('Select 1..16 coding-agent principals')
    for name, item in roster.items():
        identifier(name, 'participant')
        fields(item, ('tools', 'max_tool_calls'))
        if item['tools'] != ['retrieve'] or type(item['max_tool_calls']) is not int or not 1 <= item['max_tool_calls'] <= 8:
            raise ValueError('Coding retrieval requires a retrieve grant and 1..8 calls')
    prepared = {'accepted': {'submission': value}, 'registry': {'schema_version': 1, 'participants': roster},
                'requirement_revision': digest(value), 'originals': {}, 'paths': {}}
    if local:
        selected = value['local_corpus']
        fields(selected, ('root', 'snapshot_sha256'))
        bounded_text(selected['root'], 'corpus root')
        root = Path(selected['root']).resolve()
        if str(root) != selected['root']:
            raise ValueError('Local corpus requires its canonical absolute path')
        snapshot = snapshot_sources(root)
        if digest(snapshot) != selected['snapshot_sha256']:
            raise ValueError('Accepted corpus changed; prepare and accept a new task')
        prepared['source_snapshot'] = snapshot
        prepared['paths']['corpus'] = root
    else:
        selected = load_selection(value['retrieval'])
        prepared['registry']['retrieval'] = selected
        prepared['retrieval'] = selected
        prepared['source_snapshot'] = {'generation': selected['generation']}
    return prepared


def safe_stage_continuation(directory):
    """A durable completed paid stage may replay; unknown dispatch may not."""
    from .review_store import read_record
    from .voyage_provider import PaidStageUnresolved
    stages = directory / 'stages'
    if not (stages / 'record.json').is_file():
        raise PaidStageUnresolved('Provider stage ledger is missing; automatic continuation refused')
    ledger = read_record(stages)
    for identity in ledger['stages']:
        path = stages / identity
        if (path.is_symlink() or not (path / 'record.json').is_file() or
                read_record(path)['status'] not in ('completed', 'prepared')):
            raise PaidStageUnresolved('Provider stage has unknown billing; automatic continuation refused')
