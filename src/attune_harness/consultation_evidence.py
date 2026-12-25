"""Inspect frozen citation support; host assessments remain advisory."""

import copy

from .review_contract import bounded_text, canonical


def saved_answers(record):
    """Use current completed turns only, in the order of the accepted contract."""
    events = {event['operation_key']: event for event in record['events']}
    config = record['contract']['configuration']
    answers = []
    for number in range(config['rounds']):
        for name in config['participants']:
            event = events.get(f'{number}:{name}')
            if event is None or event['state'] != 'completed':
                continue
            result = event.get('result')
            if not isinstance(result, dict) or 'round' in result or 'participant' in result:
                raise ValueError('Invalid saved consultation result')
            answers.append({'round': number, 'participant': name, **copy.deepcopy(result)})
    return answers


def answer_view(record):
    """Project a validated journal without changing its stored checkpoint."""
    if 'events' not in record:  # Standalone presentation of retained answers.
        return record
    if not isinstance(record.get('answers'), list):
        raise ValueError('Invalid saved consultation answers')
    answers = saved_answers(record)
    # A checkpoint may lack any subset of the replies. Never substitute a
    # different verdict or attach a host assessment to a conflicting citation.
    remaining = {canonical(turn) for turn in answers}
    for turn in record['answers']:
        key = canonical(turn)
        if key not in remaining:
            raise ValueError('Saved consultation answers conflict with completed events')
        remaining.remove(key)
    if remaining or answers != record['answers']:
        return {**record, 'answers': answers, 'answers_recovered': True}
    return record


def lines(text):
    """Editor lines follow LF/CRLF; other Unicode separators are content."""
    parts = text.split('\n')
    if len(parts) > 1 and not parts[-1]:
        parts.pop()
    terminated = text.count('\n')
    return [line[:-1] if i < terminated and line.endswith('\r') else line
            for i, line in enumerate(parts)]


def numbered_sources(snapshot):
    return {path: [{'line': i, 'text': text} for i, text in enumerate(lines(item['text']), 1)]
            for path, item in snapshot['files'].items()}


def claims(record):
    """Read only retained answers/source; never reopen the checkout or dispatch."""
    source = numbered_sources(record['contract']['snapshot'])
    results = []
    for turn in answer_view(record)['answers']:
        if not turn.get('answer'):
            continue
        for index, citation in enumerate(turn['answer']['evidence']):
            key = {'round': turn['round'], 'participant': turn['participant'], 'citation': index}
            row = {**key, **citation, 'source': source[citation['path']][max(0, citation['line'] - 2):citation['line'] + 1],
                   'support': 'unchecked', 'assessments': []}
            row['assessments'] = [item for item in record.get('citation_assessments', [])
                                  if all(item.get(k) == v for k, v in key.items())]
            if row['assessments']:
                row['support'] = row['assessments'][-1]['decision']
            results.append(row)
    return results


def assessment(record, round_number, participant, citation, decision, note):
    if type(round_number) is not int or type(citation) is not int:
        raise ValueError('Citation selectors must be integers')
    key = {'round': round_number, 'participant': participant, 'citation': citation}
    if not any(all(row[k] == v for k, v in key.items()) for row in claims(record)):
        raise ValueError('Unknown saved citation')
    if decision not in ('supported', 'rejected', 'uncertain'):
        raise ValueError('Unsupported citation decision')
    bounded_text(note, 'host citation assessment', 2048)
    if len(record.get('citation_assessments', [])) >= 128:
        raise ValueError('Citation assessment bound reached')
    return {**key, 'decision': decision, 'note': note,
            'snapshot_digest': record['contract']['snapshot']['digest'],
            'prior_checkpoint': record['checkpoint_digest'], 'authority': 'advisory_host_assessment'}
