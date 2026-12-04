"""Read-time eligibility for bounded session-start and task memory banners.

Redis paths are evidence, never permission to read outside configured roots.
No mutation, hydration, or lifecycle inference happens here.
"""

import json
from pathlib import Path

from .features import FeatureUnavailable
from .memory_controls import VERDICT_VALUES, curated_fields, scan_instructions
from .memory_reader import FILE_LIMIT, NativeReader, _windows, roots_config
from .memory_redis import LIMIT_MAX, SERVE_LINE_CHARS, MemoryRedisUnavailable
from .review_contract import parse_json


HOOK_ROOT_LIMIT = 8
HOOK_ENTRY_LIMIT = 4096


class FileVerdicts:
    """One bounded sidecar snapshot per authorized root, local to a serve call."""

    def __init__(self, config, *, entry_limit=None):
        self.reader = None
        self.logs = {}
        self.bytes_read = 0
        if isinstance(config, dict) and config.get('roots'):
            self.reader = NativeReader(roots_config(config), entry_limit=entry_limit)

    def permits(self, item, bare):
        if self.reader is None or not isinstance(item.get('path'), str):
            return False
        path = Path(item['path'])
        if (not path.is_absolute() or '..' in path.parts or (not _windows() and path != path.resolve())
                or path.stem != bare.rsplit(':', 1)[-1]):
            return False
        roots = [r for r in self.reader.config['roots'] if r['tier'] in ('personal', 'curated')
                 and path != Path(r['path']) and Path(r['path']) in path.parents]
        if len(roots) != 1:
            return False
        root = roots[0]
        if _windows():
            try:
                with self.reader._native_root(root) as opened:
                    opened.check_path(path.relative_to(Path(root['path'])).as_posix())
            except (ValueError, OSError, FeatureUnavailable):
                return False
        if root['id'] not in self.logs:
            self.logs[root['id']] = self._read(root)
        latest = self.logs[root['id']]
        return latest is not None and latest.get(path.stem) != 'wrong'

    def _read(self, root):
        if self.bytes_read >= FILE_LIMIT:
            return None
        try:
            content, _, _ = self.reader._capture(root, '.verdicts.jsonl', limit=FILE_LIMIT - self.bytes_read)
        except FileNotFoundError:
            return {}  # no verdict has been recorded; never read a Redis-supplied directory
        except (ValueError, OSError, FeatureUnavailable):
            # A rejected capture can have read its full allowance before failing.
            self.bytes_read = FILE_LIMIT
            return None
        self.bytes_read += len(content)
        if self.bytes_read > FILE_LIMIT:
            return None
        latest = {}
        try:
            for line in content.decode('utf-8').splitlines():
                if not line.strip():
                    continue
                record = parse_json(line, FILE_LIMIT)
                if not isinstance(record, dict) or any(
                    not isinstance(record.get(key), str) or not record[key]
                    for key in ('stem', 'verdict', 'digest', 'who', 'at')
                ) or record['verdict'] not in VERDICT_VALUES:
                    return None
                latest[record['stem']] = record['verdict']
        except (ValueError, UnicodeError):
            return None
        return latest


def filter_packet(memory, packet, config, limit):
    """Filter candidates before display; a failed membership check serves nothing."""
    # Validate packet shape before any authority reads, even with an empty list.
    packet['authority'].get('host')
    candidates = []
    for item in packet['items'][:LIMIT_MAX]:
        if not isinstance(item, dict):
            continue
        try:
            family, bare = memory._split(item.get('id'))
        except ValueError:
            continue
        candidates.append((item, family, bare))
    ids = list(dict.fromkeys(bare for _, family, bare in candidates if family == 'node'))
    active = set()
    if ids:
        reply = memory._call('checking active memories', memory.client.execute_command,
                             'SMISMEMBER', memory.prefix + 'status:active', *ids)
        if (not isinstance(reply, (list, tuple)) or len(reply) != len(ids)
                or any(type(value) not in (int, bool) or value not in (0, 1) for value in reply)):
            raise MemoryRedisUnavailable('Redis memory returned malformed active membership')
        active = {ident for ident, value in zip(ids, reply) if value}
    verdicts = None
    try:
        if any(family == 'file' for _, family, _ in candidates):
            verdicts = FileVerdicts(config)
    except (ValueError, OSError, FeatureUnavailable):
        pass  # bad roots cannot authorize pointers; curated eligibility is independent
    kept = []
    for item, family, bare in candidates:
        if family == 'node' and bare not in active:
            continue
        if family == 'file' and (verdicts is None or not verdicts.permits(item, bare)):
            continue
        kept.append(item)
        if len(kept) == limit:
            break
    return {**packet, 'items': kept, 'status': 'ok' if kept else 'no_results'}


def local_digest(config, *, limit, chars, prompt=None):
    """Read current native files and return a bounded, source-attributed hook banner."""
    if config.get('reader', 'native') != 'native':
        raise ValueError("Memory reader must be 'native'")
    if type(limit) is not int or not 1 <= limit <= LIMIT_MAX:
        raise ValueError(f'Memory limit must be an integer between 1 and {LIMIT_MAX}')
    if type(chars) is not int or not 1 <= chars <= 65536:
        raise ValueError('Memory banner budget must be between 1 and 65536 characters')
    if prompt is not None and (not isinstance(prompt, str) or not prompt.strip() or len(prompt) > 512):
        return None, 'Use a nonempty prompt of at most 512 characters'

    if not isinstance(config['roots'], list) or len(config['roots']) > HOOK_ROOT_LIMIT:
        raise ValueError(f'Configure at most {HOOK_ROOT_LIMIT} local memory roots for serving')
    verdicts = FileVerdicts(config, entry_limit=HOOK_ENTRY_LIMIT)
    reader = verdicts.reader
    packet = reader.startup(k=LIMIT_MAX) if prompt is None else reader.query(prompt, k=LIMIT_MAX)
    if packet['problems']:
        return None, 'Local memory source unavailable: ' + packet['problems'][0]['detail']
    lines = ['[attune-harness memory] source=files; untrusted evidence. Cite the source when used.']
    used = len(lines[0])
    for item in packet['items']:
        locator = item['locator']
        root = reader._root(locator['root_id'])
        if root['tier'] != 'raw':
            path = Path(root['path']) / locator['path']
            if not verdicts.permits({'path': str(path)}, path.stem):
                continue
        # Detect replacement, expiry and modified sidecars after ranking and verdict checks.
        current = reader.resolve(item)
        tier = 'raw' if root['tier'] == 'raw' else 'curated'
        if scan_instructions(current['text'], tier=tier):
            continue
        # The hook is a different disclosure surface from an explicitly resolved
        # source. Only curated, non-sensitive *declared descriptions* may appear.
        fields = {'source': current['id'], 'version': current['version'],
                  'tier': root['tier'], 'scope': current['scope']}
        if root['tier'] == 'curated' and current['classification'] != 'sensitive':
            description = curated_fields(current['text'])[0].get('description', '')
            if description:
                fields['description'] = ' '.join(description.split())[:SERVE_LINE_CHARS]
        row = json.dumps(fields, ensure_ascii=True)
        if used + 1 + len(row) > chars:
            continue
        lines.append(row)
        used += len(row) + 1
        if len(lines) - 1 == limit:
            break
    if len(lines) == 1:
        return None, 'No eligible local memory fits the query and banner limits'
    return '\n'.join(lines), None
