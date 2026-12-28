"""Checkpoint size limits apply to the UTF-8 bytes published on disk."""
# qualify: platform

import json

import pytest

from attune_harness import review_store
from attune_harness.review_store import PersistenceError, RunStore, checkpoint_digest, read_record


LIMIT = 8 * 1024 * 1024


def _encoded(record):
    return (json.dumps(record, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def _sized_record(size):
    # Many short lines expose Windows newline expansion. Reserve the digest
    # width and fill the remaining byte budget with single-byte characters.
    record = {'schema_version': 1, 'recovery': {}, 'lines': ['\u00e9'] * 9098, 'padding': ''}
    overhead = len(_encoded({**record, 'checkpoint_digest': '0' * 64}))
    record['padding'] = 'x' * (size - overhead)
    return record


@pytest.mark.parametrize('size', [LIMIT - 1000, LIMIT - 1, LIMIT])
def test_save_publishes_the_checked_bytes(tmp_path, size):
    store = RunStore(tmp_path / 'run')
    record = _sized_record(size)
    with store.lease():
        store.save(record)

    assert read_record(store.directory) == record
    assert store.path.stat().st_size == size
    assert store.path.read_bytes() == _encoded(record)


def test_one_byte_over_limit_preserves_checkpoint(tmp_path):
    store = RunStore(tmp_path / 'run')
    previous = {'schema_version': 1, 'recovery': {}}
    with store.lease():
        store.save(previous)
        before = store.path.read_bytes()
        record = _sized_record(LIMIT + 1)

        with pytest.raises(PersistenceError, match='exceeds 8 MiB'):
            store.save(record)

    assert len(_encoded(record)) == LIMIT + 1
    assert store.path.read_bytes() == before
    assert read_record(store.directory) == previous
    assert {p.name for p in store.directory.iterdir()} == {'record.json', '.writer.lock'}


def test_read_legacy_crlf_checkpoint(tmp_path):
    store = RunStore(tmp_path / 'run')
    record = {'schema_version': 1, 'recovery': {}, 'note': 'caf\u00e9'}
    record['checkpoint_digest'] = checkpoint_digest(record)
    store.path.write_bytes(_encoded(record).replace(b'\n', b'\r\n'))

    assert read_record(store.directory) == record


@pytest.mark.parametrize('operation', ['write', 'flush', 'fsync', 'replace'])
def test_failed_publication_keeps_previous_bytes(tmp_path, monkeypatch, operation):
    store = RunStore(tmp_path / 'run')
    previous = {'schema_version': 1, 'recovery': {}}
    with store.lease():
        store.save(previous)
        before = store.path.read_bytes()

        def fail(*args):
            raise OSError('injected failure')

        if operation in ('write', 'flush'):
            create = review_store.tempfile.NamedTemporaryFile

            def failing_stream(*args, **kwargs):
                stream = create(*args, **kwargs)
                setattr(stream, operation, fail)
                return stream

            monkeypatch.setattr(review_store.tempfile, 'NamedTemporaryFile', failing_stream)
        else:
            monkeypatch.setattr(review_store.os, operation, fail)

        with pytest.raises(PersistenceError, match='injected failure'):
            store.save({**previous, 'note': 'updated'})

    assert store.path.read_bytes() == before
    assert read_record(store.directory) == previous
    assert {p.name for p in store.directory.iterdir()} == {'record.json', '.writer.lock'}
