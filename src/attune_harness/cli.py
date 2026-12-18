"""Local feature CLI. JSON reports are distinct from model completion claims."""

import argparse
import json
from pathlib import Path

from .features import FeatureUnavailable, output_path, print_json_report, report, write_report


def build_parser() -> argparse.ArgumentParser:
    """The command line's parser with every verb registered.

    ``main`` parses with it; ``cli_surface`` reads it as data, the verbs,
    subcommands, positionals and options the compatibility list pins (4.1).
    """
    parser = argparse.ArgumentParser(prog='attune-harness')
    sub = parser.add_subparsers(dest='command')
    from .consultation_cli import add_commands as add_consultation
    add_consultation(sub)
    from .review_cli import add_commands
    add_commands(sub)
    from .task_cli import add_controls, add_fix
    add_controls(sub)
    add_fix(sub)
    from .work_cli import add_commands as add_work
    add_work(sub)
    from .test_cli import add_command as add_test
    add_test(sub)
    from .improvement_cli import add_command as add_improvement
    add_improvement(sub)
    from .extension_cli import add_commands as add_extensions
    add_extensions(sub)
    from .voyage_cli import add_commands as add_voyage
    add_voyage(sub)
    from .memory_cli import add_commands as add_memory
    add_memory(sub)
    from .funding_cli import add_commands as add_funding
    add_funding(sub)
    for name, description in (
        ('triage-check', 'Suggest a bounded response to a trusted check event; never dispatch'),
        ('repair-economics', 'Account for all repair attempts and quality before cost ranking'),
    ):
        operation = sub.add_parser(name, help=description)
        operation.add_argument('input', type=Path)
    github = sub.add_parser('github-checks', help='Read a complete GitHub REST check-run export without dispatch')
    github.add_argument('input', type=Path)
    github.add_argument('--repository', required=True)
    github.add_argument('--revision', required=True)
    mcp = sub.add_parser('mcp-serve', help='Serve accepted retrieval grants over local MCP stdio')
    mcp.add_argument('--request', type=Path)
    mcp.add_argument('--config', type=Path, help='Review participant registry; omit for coding retrieval tasks')
    mcp.add_argument('--participant')
    mcp.add_argument('--session-dir', type=Path)
    mcp.add_argument('--workspace', action='store_true', help='Serve the local Spec workspace profile')
    mcp.add_argument('--project', type=Path, help='Workspace project; defaults to the launcher working directory')
    mcp.add_argument('--state-dir', type=Path, help='Fresh workspace session directory; defaults to a private temporary path')
    mcp.add_argument('--allow-provider', action='store_true', help='Authorize accepted Voyage retrieval uploads/calls')
    inspect_mcp = sub.add_parser('mcp-inspect', help='Inspect local MCP call receipts without dispatching')
    inspect_mcp.add_argument('session_dir', type=Path)
    verify = sub.add_parser('verify', help='Verify supported Markdown claims against declared context')
    verify.add_argument('document', type=Path)
    verify.add_argument('--context', type=Path, required=True, help='Trusted attune-verify context manifest')
    verify.add_argument('--output', type=Path, help='Save a JSON report in an existing directory')
    retrieve = sub.add_parser('retrieve', help='Retrieve local Markdown evidence or query an accepted retrieval task')
    retrieve.add_argument('query')
    retrieval_input = retrieve.add_mutually_exclusive_group(required=True)
    retrieval_input.add_argument('--corpus', type=Path)
    retrieval_input.add_argument('--request', type=Path, help='Accepted coding retrieval-task JSON')
    retrieve.add_argument('--participant', default='coding-agent')
    retrieve.add_argument('--session-dir', type=Path)
    retrieve.add_argument('--allow-provider', action='store_true')
    retrieve.add_argument('--k', type=int, default=3)
    retrieve.add_argument('--output', type=Path, help='Save a JSON report in an existing directory')
    from .spec_cli import add_command as add_spec
    add_spec(sub)
    from .init_cli import add_command as add_init
    add_init(sub)
    from .cli_help import configure_help
    configure_help(parser, sub)
    return parser


def main(argv: list[str] | None = None) -> int:
    import sys
    invocation = sys.argv[1:] if argv is None else argv
    if invocation[:1] == ['memory']:
        from .memory_cli import main as memory_main
        return memory_main(invocation[1:])
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command in ('source-review', 'roundtable'):
        from .consultation_cli import execute as execute_consultation
        return execute_consultation(args)
    from .human_output import VERBS, run
    if args.command in VERBS and args.format == 'markdown':
        from .task_cli import interactive_intake
        if (args.command in ('review', 'fix') and not args.accept
                and args.task_response is None and (args.command == 'fix' or args.goal is not None)
                and interactive_intake()):
            parser.error('--format markdown cannot show the interactive intake prompts; '
                         'pass --accept or answer with --task-response')
        return run(lambda: dispatch(args, parser))
    return dispatch(args, parser)


def dispatch(args, parser) -> int:
    """Run the parsed verb; ``main`` decides how its envelope is printed."""
    import sys
    from .review_cli import execute
    from .task_cli import execute_control
    if args.command == 'funding':
        from .funding_cli import execute as execute_funding
        return execute_funding(args)
    if args.command == 'spec':
        from .spec_cli import execute as execute_spec
        return execute_spec(args)
    if args.command == 'init':
        from .init_cli import execute as execute_init
        return execute_init(args)
    if args.command in ('plan', 'build'):
        from .work_cli import execute as execute_work
        return execute_work(args)
    if args.command == 'test':
        from .test_cli import execute as execute_test
        return execute_test(args)
    if args.command == 'improve':
        from .improvement_cli import execute as execute_improvement
        return execute_improvement(args)
    if args.command == 'fix':
        from .task_cli import validate_fix, execute_intake
        validate_fix(args, parser)
        return execute_intake(args)
    if args.command in ('status', 'resume', 'reconcile-task', 'transfer-task', 'cancel-task'):
        return execute_control(args)
    if args.command == 'review':
        from .task_cli import validate_mode, execute_intake
        if validate_mode(args, parser):
            return execute_intake(args)
    if args.command in ('code-config', 'index', 'retrieval-task'):
        from .voyage_cli import execute as execute_voyage
        return execute_voyage(args)
    if args.command == 'github-checks':
        from .features import read_text
        from .review_contract import parse_json
        from .github_checks import check_suggestions
        try:
            result = check_suggestions(parse_json(read_text(args.input, 1_048_576), 1_048_576),
                                       repository=args.repository, revision=args.revision)
        except Exception as exc:
            print(json.dumps({'schema_version':1,'status':'failed','error':{'type':type(exc).__name__,'detail':str(exc)}}))
            return 2
        print(json.dumps({**result, 'status': 'completed'}, indent=2, allow_nan=False))
        return 0
    if args.command in ('triage-check', 'repair-economics'):
        from .features import read_text
        from .review_contract import parse_json, fields
        from .operations import triage, repair_economics
        try:
            value = parse_json(read_text(args.input, 1_048_576), 1_048_576)
            if args.command == 'triage-check':
                fields(value, ('event', 'handled_keys', 'max_attempts'))
                result = triage(value['event'], handled_keys=value['handled_keys'], max_attempts=value['max_attempts'])
            else:
                result = repair_economics(value)
        except Exception as exc:
            print(json.dumps({'schema_version': 1, 'status': 'failed', 'error': {'type': type(exc).__name__, 'detail': str(exc)}}))
            return 2
        print(json.dumps({**result, 'status': 'completed'}, indent=2, allow_nan=False))
        return 0
    if args.command == 'mcp-inspect':
        from .mcp_server import inspect_session
        try:
            result = inspect_session(args.session_dir)
        except Exception as exc:
            result = report('mcp-inspect', 'failed', error={'type': type(exc).__name__, 'detail': str(exc)})
        print_json_report(result)
        return 0 if result['status'] == 'completed' else 2
    if args.command == 'mcp-serve':
        import asyncio
        import sys
        from .features import neighbor_conflict
        from .mcp_server import serve
        notice = neighbor_conflict()
        if notice:
            print(notice, file=sys.stderr)
        try:
            if args.workspace:
                if any((args.request, args.config, args.participant is not None, args.session_dir, args.allow_provider)):
                    raise ValueError('Workspace mode cannot use retrieval profile arguments')
                from .workspace_mcp import serve as serve_workspace
                import tempfile
                import uuid
                directory = args.state_dir or Path(tempfile.gettempdir()) / ('attune-workspace-' + uuid.uuid4().hex)
                asyncio.run(serve_workspace(args.project or Path.cwd(), directory))
            else:
                if args.project or args.state_dir:
                    raise ValueError('--project and --state-dir require --workspace')
                if not all((args.request, args.participant, args.session_dir)):
                    raise ValueError('Retrieval mode requires --request, --participant and --session-dir')
                asyncio.run(serve(args.request, args.config, args.participant, args.session_dir,
                                  allow_provider=args.allow_provider))
        except Exception as exc:
            # stdout is exclusively the MCP protocol stream.
            print(f'{type(exc).__name__}: {exc}', file=sys.stderr)
            return 2
        return 0
    if args.command == 'extension':
        from .extension_cli import execute as execute_extension
        return execute_extension(args)
    if args.command in ('review-form', 'review', 'inspect-review', 'resume-review', 'reconcile-review', 'transfer-review', 'cancel-review'):
        return execute(args)
    if args.command is None:
        from .__main__ import main as demo
        demo()
        return 0
    protected = ((args.document, args.context) if args.command == 'verify' else
                 (args.request,) if args.request else ())
    try:
        if args.output:
            output_path(args.output, protected)
    except (OSError, ValueError) as exc:
        print(json.dumps(report(args.command, 'failed', error={'type': type(exc).__name__, 'detail': str(exc)})))
        return 2
    try:
        if args.command == 'verify':
            from .verification import verify_document
            result = verify_document(args.document, args.context)
        else:
            if args.request:
                if args.session_dir is None:
                    raise ValueError('Coding retrieval requires --session-dir for durable call receipts')
                from .mcp_server import RetrievalSession
                scope = RetrievalSession(args.request, None, args.participant, args.session_dir,
                                         allow_provider=args.allow_provider)
                with scope.store.lease():
                    scope.save()
                    try:
                        result = scope.invoke('harness.retrieve', {'query': args.query, 'k': args.k})
                    except BaseException:
                        scope.finish(interrupted=True)
                        raise
                    scope.finish()
            else:
                if args.allow_provider or args.session_dir:
                    raise ValueError('Provider/session options require an accepted retrieval task')
                from .retrieval import retrieve_sources
                result = retrieve_sources(args.query, args.corpus, k=args.k)
    except FeatureUnavailable as exc:
        result = report(args.command, 'unavailable', error={'type': type(exc).__name__, 'detail': str(exc)})
    except Exception as exc:
        result = report(args.command, 'failed', error={'type': type(exc).__name__, 'detail': str(exc)})
    try:
        if args.output:
            write_report(args.output, result, protected)
    except (OSError, ValueError, TypeError) as exc:
        result = report(args.command, 'failed', error={'type': type(exc).__name__, 'detail': f'Report write failed: {exc}'})
    print_json_report(result)
    if result['status'] in ('verified', 'retrieved'):
        return 0
    return 1 if result['status'] in ('refuted', 'unknown', 'no_results') else 2
