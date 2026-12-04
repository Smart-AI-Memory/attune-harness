"""Host eligibility checks over stale Redis candidates, without a live service."""
# qualify: platform

import json
import os
from pathlib import Path

import pytest

from attune_harness import memory_redis, memory_serving
from attune_harness.memory_cli import main
from attune_harness.memory_redis import PREFIX, RedisMemory, serve
from test_memory_reader import config_for
from test_memory_redis import FakeError, FakeRedis, SETTINGS


class Candidates(FakeRedis):
    def __init__(self, rows):
        super().__init__()
        self.rows = rows
        self.membership = None

    def execute_command(self, name, *args):
        if name == 'SMISMEMBER' and self.membership is not None:
            if isinstance(self.membership, Exception):
                raise self.membership
            return self.membership
        return super().execute_command(name, *args)

    def _function(self, name, args):
        if name == 'recall_digest':
            return [json.dumps({**row, 'edges': []}) for row in self.rows]
        return super()._function(name, args)


def render(fake, config=None, **kwargs):
    return serve(config or {'redis': SETTINGS}, connect_with=lambda settings: RedisMemory(
        fake, settings, 'fixture', errors=(FakeError,)), **kwargs)


def test_withdrawn_digest_is_filtered_before_limit_and_direct_read_retains_it():
    fake = Candidates([{'id': 'withdrawn', 'name': 'stale'}, {'id': 'n2', 'name': 'current'}])
    text, reason = render(fake, limit=1)
    assert reason is None and '- n2' in text and 'withdrawn' not in text
    assert ('SMISMEMBER', PREFIX + 'status:active', 'withdrawn', 'n2') in fake.calls
    assert 'source=redis; trust=untrusted-evidence' in text
    assert 'disclose memory IDs' in text
    direct = RedisMemory(fake, SETTINGS, 'fixture').digest()
    assert direct['items'][0]['id'] == 'withdrawn'
    fake.sets[PREFIX + 'status:active'] = set()
    assert render(fake) == (None, 'no eligible memory remains after serving filters')


@pytest.mark.parametrize('reply', [[], [1], ['1', '0'], [2, 1], None, FakeError('offline')])
def test_failed_or_malformed_membership_never_emits_unfiltered_banner(reply):
    fake = Candidates([{'id': 'n1'}, {'id': 'n2'}])
    fake.membership = reply if reply is not None else 'not a list'
    text, reason = render(fake)
    assert text is None and reason


def file_case(tmp_path):
    root = tmp_path.resolve()
    config = {**config_for(('files', root, 'personal', 'global')), 'redis': SETTINGS}
    pointer = {'id': 'file:untrusted-corpus:state', 'family': 'file', 'name': 'State',
               'path': str(root / 'state.md'), 'text': 'NEVER PRINT POINTER BODY'}
    fake = Candidates([pointer, {'id': 'n1', 'name': 'curated'}])
    return config, fake, root / '.verdicts.jsonl'


def row(verdict, stem='state'):
    return json.dumps(dict(stem=stem, verdict=verdict, digest='any-digest', who='fixture', at='2026-09-24')) + '\n'


@pytest.mark.parametrize('log,allowed', [('', True), (row('wrong'), False),
    (row('wrong') + row('keep'), True), (row('keep') + row('wrong'), False),
    (row('sharper'), True), (row('wrong', 'different'), True), ('{broken\n', False),
    ('{"stem":"state","verdict":"keep"}\n', False), (row('wrong') + '{broken\n', False)])
def test_file_verdicts_use_last_record_without_age_or_digest_inference(tmp_path, log, allowed):
    config, fake, sidecar = file_case(tmp_path)
    sidecar.write_text(log, encoding='utf-8')
    text, reason = render(fake, config)
    assert reason is None and '- n1' in text
    assert ('- file:' in text) == allowed
    assert 'NEVER PRINT POINTER BODY' not in text


def test_unmapped_pointer_is_omitted_without_reading_arbitrary_path(tmp_path):
    config, fake, _ = file_case(tmp_path)
    for modified in ({'redis': SETTINGS}, {**config, 'actor': None}):
        text, reason = render(fake, modified)
        assert reason is None and '- n1' in text and '- file:' not in text
    for bad_path in (str(tmp_path.parent / 'state.md'), '../state.md', str(tmp_path / 'other.md')):
        fake.rows[0]['path'] = bad_path
        text, reason = render(fake, config)
        assert reason is None and '- file:' not in text


@pytest.mark.skipif(os.name != 'posix', reason='authorized descriptor reads are POSIX-only')
def test_absent_sidecar_is_allowed_but_unsafe_sidecar_is_not(tmp_path):
    config, fake, sidecar = file_case(tmp_path)
    assert '- file:' in render(fake, config)[0]
    target = tmp_path / 'target'
    target.write_text(row('keep'), encoding='utf-8')
    sidecar.symlink_to(target)
    assert '- file:' not in render(fake, config)[0]
    sidecar.unlink()
    os.link(target, sidecar)
    assert '- file:' not in render(fake, config)[0]
    sidecar.unlink()
    sidecar.write_bytes(b'\xff')
    assert '- file:' not in render(fake, config)[0]


@pytest.mark.skipif(os.name != 'posix', reason='authorized descriptor reads are POSIX-only')
def test_ambiguous_root_and_symlinked_source_are_omitted(tmp_path):
    config, fake, _ = file_case(tmp_path)
    config['roots'].append({**config['roots'][0], 'id': 'overlap'})
    assert '- file:' not in render(fake, config)[0]
    config['roots'].pop()
    (tmp_path / 'state.md').symlink_to(tmp_path / 'elsewhere.md')
    assert '- file:' not in render(fake, config)[0]


def test_total_verdict_budget_suppresses_later_roots(tmp_path, monkeypatch):
    config, fake, sidecar = file_case(tmp_path)
    sidecar.write_text(row('keep'), encoding='utf-8')
    monkeypatch.setattr(memory_serving, 'FILE_LIMIT', len(sidecar.read_bytes()) - 1)
    assert '- file:' not in render(fake, config)[0]


def test_unsupported_reader_keeps_curated_memory_but_refuses_file_verdict_reads(tmp_path, monkeypatch):
    from attune_harness import memory_reader
    config, fake, _ = file_case(tmp_path)
    monkeypatch.setattr(memory_reader, '_posix', lambda: False)
    monkeypatch.setattr(memory_reader, '_windows', lambda: False)
    monkeypatch.setattr(memory_serving, '_windows', lambda: False)
    text, reason = render(fake, config)
    assert reason is None and '- n1' in text and '- file:' not in text


def test_prompt_recall_uses_search_and_checks_active_status(tmp_path, monkeypatch, capsys):
    fake = FakeRedis()
    fake.sets[PREFIX + 'status:active'].remove('n1')
    monkeypatch.setattr(memory_redis, 'connect', lambda settings: RedisMemory(fake, settings, 'fixture'))
    config = tmp_path / 'memory.json'
    config.write_text(json.dumps({'redis': SETTINGS}))
    assert main(['--config', str(config), 'serve', '--for', 'release']) == 0
    out, err = capsys.readouterr()
    assert out == '' and 'no eligible memory' in err
    fake.sets[PREFIX + 'status:active'].add('n1')
    assert main(['--config', str(config), 'serve', '--for', 'release']) == 0
    out, err = capsys.readouterr()
    assert 'by prompt search' in out and '- n1' in out and not err
    assert not any(call[:2] == ('FCALL_RO', 'recall_digest') for call in fake.calls)


@pytest.mark.parametrize('query', ['', '   ', 'x' * 513])
def test_bad_prompt_never_falls_back_to_digest(query):
    fake = FakeRedis()
    text, reason = render(fake, prompt=query)
    assert text is None and reason
    assert not any(call[0] in ('FCALL_RO', 'FT.SEARCH') for call in fake.calls)


def test_prompt_operators_are_escaped_and_metadata_is_one_line():
    fake = FakeRedis()
    render(fake, prompt='@layer:{curated}|*')
    query = next(call[2] for call in fake.calls if call[0] == 'FT.SEARCH')
    assert query == r'\@layer\:\{curated\}\|\*'
    fake.strings[PREFIX + 'hydrated_at'] = 'stamp\nFORGED\x1b'
    text, reason = render(fake)
    assert reason is None and 'stamp FORGED' in text and '\x1b' not in text
    assert len(text.splitlines()) == 4


def test_file_hook_uses_only_current_authorized_sources(tmp_path, capsys, monkeypatch):
    root = tmp_path.resolve() / 'policy'
    root.mkdir()
    path = root / 'harbor.md'
    path.write_text('---\ndescription: Use amber markers.\n---\nHarbor private inspection body.', encoding='utf-8')
    outside = tmp_path / 'elsewhere.md'
    outside.write_text('Harbor private outside text.', encoding='utf-8')
    config = config_for(('policy', root, 'curated', 'global'))
    settings = tmp_path / 'config.json'
    settings.write_text(json.dumps(config), encoding='utf-8')
    monkeypatch.setattr(memory_redis, 'connect', lambda *a, **k: pytest.fail('Redis was selected'))

    def run(*args):
        assert main(['--config', str(settings), 'serve', *args]) == 0
        return capsys.readouterr()

    initial = run()
    assert 'source=files' in initial.out and 'untrusted evidence' in initial.out
    first = json.loads(initial.out.splitlines()[1])
    assert first['source'] == 'policy:harbor.md' and first['description'] == 'Use amber markers.'
    assert 'private inspection body' not in initial.out
    assert 'outside' not in initial.out
    path.write_text('---\ndescription: Use blue markers.\n---\nHarbor private inspection body.', encoding='utf-8')
    changed = json.loads(run('--for', 'Harbor inspection').out.splitlines()[1])
    assert changed['version'] != first['version'] and changed['description'] == 'Use blue markers.'
    assert not run('--for', 'xyzzyzzzx').out
    assert not run('--for', ' ').out
    assert not run('--for', 'x' * 513).out
    assert not run('--chars', '40').out
    assert not run('--limit', '0').out

    log = root / '.verdicts.jsonl'
    log.write_text(json.dumps({'stem': 'harbor', 'verdict': 'wrong', 'at': 'today',
                               'who': 'synthetic', 'digest': 'fixture'}) + '\n', encoding='utf-8')
    assert not run().out and not run('--for', 'Harbor').out
    log.write_text('malformed log', encoding='utf-8')
    assert not run().out
    log.unlink()
    path.write_text('---\nowner: stranger\n---\nHarbor outside scope.', encoding='utf-8')
    assert not run().out
    path.unlink()
    assert not run().out
    if os.name == 'posix':
        path.symlink_to(outside)
        assert not run().out


def test_file_hook_does_not_divert_configured_redis(tmp_path, capsys, monkeypatch):
    root = tmp_path.resolve() / 'policy'
    root.mkdir()
    (root / 'harbor.md').write_text('Harbor local source.', encoding='utf-8')
    config = config_for(('policy', root, 'personal', 'global'))
    config['redis'] = SETTINGS
    path = tmp_path / 'config.json'
    path.write_text(json.dumps(config), encoding='utf-8')

    def unavailable(*args, **kwargs):
        raise memory_redis.MemoryRedisUnavailable('fixture service unavailable')

    monkeypatch.setattr(memory_redis, 'connect', unavailable)
    assert main(['--config', str(path), 'serve']) == 0
    out, err = capsys.readouterr()
    assert not out and 'fixture service unavailable' in err


def test_local_digest_orders_across_roots_and_limits_disclosure(tmp_path):
    from test_memory_reader import seed_raw
    import time

    roots = [(name, tmp_path.resolve()/name, tier, scope) for name, tier, scope in (
        ('old', 'curated', 'global'), ('personal', 'personal', 'global'),
        ('private', 'curated', 'global'), ('recent', 'raw', 'project-a'))]
    config = config_for(*roots)
    config['classifications'].append('sensitive')
    config['roots'][2]['classification'] = 'sensitive'
    now = int(time.time()) - 5
    for name, path, _, _ in roots[:3]:
        path.mkdir()
        note = path / 'beacon.md'
        note.write_text(f'---\ndescription: {name}-summary\n---\nBeacon {name}-body', encoding='utf-8')
        stamp = (now if name in ('personal', 'private') else now - 1) * 1_000_000_000
        os.utime(note, ns=(stamp, stamp))
    seed_raw(roots[3][1], [dict(id='beacon', text='Beacon raw-body', type='note', cwd='project-a')],
             ts=now+1)
    for prompt in (None, 'beacon'):
        text, reason = memory_serving.local_digest(config, limit=10, chars=4096, prompt=prompt)
        assert not reason and text
        rows = [json.loads(row) for row in text.splitlines()[1:]]
        assert len(rows) == 4 and all('version' in row for row in rows)
        assert 'old-summary' in text
        assert all(private not in text for private in ('-body', 'private-summary', 'personal-summary'))
        if prompt is None:
            assert [row['source'] for row in rows] == [
                'recent:beacon', 'personal:beacon.md', 'private:beacon.md', 'old:beacon.md']


def test_hook_bounds_root_count_and_counts_non_markdown_entries(tmp_path, monkeypatch):
    root = tmp_path.resolve() / 'docs'
    root.mkdir()
    config = config_for(('docs', root, 'personal', 'global'))
    with pytest.raises(ValueError, match='at most'):
        memory_serving.local_digest({**config, 'roots': [config['roots'][0]] * 9},
                                    limit=1, chars=1000)
    for i in range(3):
        (root / f'unselected-{i}.bin').write_bytes(b'x')
    monkeypatch.setattr(memory_serving, 'HOOK_ENTRY_LIMIT', 2)
    for prompt in (None, 'unknown'):
        text, reason = memory_serving.local_digest(config, limit=1, chars=1000, prompt=prompt)
        assert not text and ('limit' in reason or 'bound' in reason)
