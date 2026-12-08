"""Offline planning and explicitly authorized index/retrieval commands."""

import json
import os
from pathlib import Path

from .features import report
from .review_contract import digest


def add_commands(sub):
    code = sub.add_parser('code-config', help='Prepare repository-first retrieval; documentation is optional')
    code.add_argument('--repo', type=Path, required=True)
    code.add_argument('--repo-id', default='app')
    code.add_argument('--index-dir', type=Path, required=True)
    code.add_argument('--include-docs', action='store_true')
    code.add_argument('--structured-path', action='append', default=[],
                      help='Explicit repo-relative schema/config file; repeat as needed')
    index = sub.add_parser('index', help='Plan, build, update or inspect a selected application index')
    commands = index.add_subparsers(dest='index_command', required=True)
    for name in ('plan', 'build', 'update', 'inspect'):
        command = commands.add_parser(name)
        command.add_argument('--config', type=Path, required=True)
        if name == 'inspect':
            command.add_argument('--generation', required=True)
        if name == 'update':
            command.add_argument('--base-generation', required=True)
        if name in ('build', 'update'):
            command.add_argument('--allow-provider', action='store_true', help='Authorize selected source uploads and bounded paid Voyage calls')
    task = sub.add_parser('retrieval-task', help='Prepare coding-agent retrieval intake; review and set accepted=true')
    source = task.add_mutually_exclusive_group(required=True)
    source.add_argument('--corpus', type=Path, help='Search local Markdown with the base installation')
    source.add_argument('--config', type=Path, help='Select an existing Voyage index')
    task.add_argument('--generation', help='Required with --config; identifies the accepted Voyage generation')
    task.add_argument('--objective', required=True)
    task.add_argument('--participant', default='coding-agent')
    task.add_argument('--max-calls', type=int, default=8)


def execute(args):
    from .voyage_sources import load_config
    from .voyage_index import index_plan, build_index, inspect_index
    cfg = None
    try:
        if args.command == 'code-config':
            from .voyage_sources import code_config
            result = code_config(args.repo, args.index_dir, repo_id=args.repo_id,
                                 include_docs=args.include_docs, structured_paths=args.structured_path)
            # The prepared config is the envelope and the input `index plan --config` reads
            # back; load_config refuses unknown keys, so no status is added here (D27.2 amended).
            print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
            return 0
        cfg = load_config(args.config) if args.config is not None else None
        if args.command == 'retrieval-task':
            from .retrieval_task import task_template
            result = task_template(cfg, args.generation, args.objective, args.participant, args.max_calls,
                                   corpus=args.corpus)
        elif args.index_command == 'plan':
            result = index_plan(cfg)
        elif args.index_command == 'inspect':
            result = inspect_index(cfg, args.generation)
        else:
            result = build_index(cfg, base_generation=getattr(args, 'base_generation', None), allow_provider=args.allow_provider)
    except Exception as exc:
        error = {'type': type(exc).__name__, 'detail': str(exc)}
        if (os.name == 'nt' and cfg is not None and args.command == 'index'
                and args.index_command in ('build', 'update')):
            if (isinstance(exc, OSError) and getattr(exc, 'winerror', None) == 206
                    and exc.filename and Path(exc.filename).is_relative_to(cfg['index_dir'])):
                error['hint'] = 'Choose a shorter writable index_dir for a new Voyage index.'
            elif (isinstance(exc, RuntimeError) and 'LanceError(IO): failed to persist temp file to ' in error['detail']
                    and '(os error 3)' in error['detail']):
                error['hint'] = (
                    'If the Windows index path is long, use a shorter writable index_dir for a new Voyage index. '
                    'Inspect the existing generation and its provider stage receipts before starting a new build.'
                )
        result = report(args.command, 'failed', error=error)
    print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
    return 2 if result.get('status') == 'failed' else 0
