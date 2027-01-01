"""Thin CLI shared by coding hosts; preparation never dispatches."""

import json
from pathlib import Path

from . import consultation
from .command_environment import annotate, selected_configurations
from .features import read_text
from .review_contract import parse_json


def add_commands(sub):
    for name in ('source-review', 'roundtable'):
        parser = sub.add_parser(name, help='Bounded model consultation over frozen selected source files')
        verbs = parser.add_subparsers(dest='consultation_action', required=True)
        check = verbs.add_parser('check', help='Check configuration and local seats; no model calls')
        check.add_argument('--config', type=Path, required=True)
        prepare = verbs.add_parser('prepare', help='Freeze scope and return the contract; no provider calls')
        prepare.add_argument('--project', type=Path, required=True)
        prepare.add_argument('--path', action='append', required=True)
        prepare.add_argument('--config', type=Path, required=True)
        prepare.add_argument('--run-dir', type=Path, required=True)
        prepare.add_argument('--format', choices=('json', 'markdown'), default='json',
                             help='Presentation only; JSON remains the default')
        run = verbs.add_parser('run', help='Dispatch or resume only the exact accepted contract')
        run.add_argument('run_dir', type=Path)
        run.add_argument('--accept', required=True)
        run.add_argument('--allow-external', action='store_true')
        run.add_argument('--allow-native', action='store_true')
        run.add_argument('--allow-api-spend', action='store_true',
                         help='Authorize explicit API-funded calls for this execution only')
        run.add_argument('--max-operations', type=int)
        status = verbs.add_parser('status', help='Inspect retained evidence without dispatch')
        status.add_argument('run_dir', type=Path)
        status.add_argument('--format', choices=('json', 'markdown'), default='json',
                            help='Presentation only; never dispatches')
        evidence = verbs.add_parser('evidence', help='Inspect claims beside numbered frozen source context')
        evidence.add_argument('run_dir', type=Path)
        evidence.add_argument('--format', choices=('json', 'markdown'), default='json',
                              help='Presentation of retained frozen evidence only')
        reconcile = verbs.add_parser('reconcile', help='Explicitly reopen a saved refused turn; never dispatch')
        reconcile.add_argument('run_dir', type=Path)
        reconcile.add_argument('--checkpoint', required=True)
        reconcile.add_argument('--round', dest='round_number', type=int, required=True)
        reconcile.add_argument('--participant', required=True)
        reconcile.add_argument('--retry-refused', action='store_true', required=True)
        assess = verbs.add_parser('assess-citation', help='Record an advisory host decision; never dispatch')
        assess.add_argument('run_dir', type=Path)
        assess.add_argument('--checkpoint', required=True)
        assess.add_argument('--decisions', type=Path,
                            help='JSON list of {round, participant, citation, decision, note}; '
                                 'all are recorded or none. Replaces the single-decision options')
        assess.add_argument('--round', dest='round_number', type=int)
        assess.add_argument('--participant')
        assess.add_argument('--citation', type=int, help='Zero-based evidence index')
        assess.add_argument('--decision', choices=('supported', 'rejected', 'uncertain'))
        assess.add_argument('--note')
        abandon = verbs.add_parser('abandon', help='Stop continuation while retaining uncertain effects')
        abandon.add_argument('run_dir', type=Path)
        abandon.add_argument('--checkpoint', required=True)


def execute(args):
    assessment_saved = False
    current = None
    seats = []
    try:
        if args.consultation_action == 'check':
            from .consultation_preflight import preflight
            config = parse_json(read_text(args.config, 131072))
            consultation.configuration(config, args.command)
            seats = list(config['participants'].values())
            participants = preflight(config)
            print(json.dumps(annotate({'schema_version': 1, 'operation': args.command, 'status': 'checked',
                              'participants': participants, 'authority': 'inspection_only',
                              'model_calls': 0}, seats), indent=2, allow_nan=False))
            return 2 if any(seat['state'] in ('not_signed_in', 'missing_binary')
                            or ('funding' in seat and seat['funding']['state'] != 'matched')
                            for seat in participants.values()) else 0
        elif args.consultation_action == 'prepare':
            config = parse_json(read_text(args.config, 131072))
            result = consultation.prepare(args.command, args.project, args.path, config, args.run_dir)
            seats = selected_configurations(result)
        else:
            current = consultation.load(args.run_dir)
            if current['operation'] != args.command:
                raise ValueError('Command does not match the saved consultation')
            seats = selected_configurations(current)
            if args.consultation_action == 'run':
                result = consultation.run(args.run_dir, args.accept, allow_external=args.allow_external,
                                          allow_native=args.allow_native, allow_api_spend=args.allow_api_spend,
                                          max_operations=args.max_operations)
            elif args.consultation_action == 'abandon':
                result = consultation.abandon(args.run_dir, args.checkpoint)
            elif args.consultation_action == 'reconcile':
                result = consultation.reconcile(args.run_dir, args.checkpoint, args.round_number,
                                               args.participant, retry_refused=args.retry_refused)
            elif args.consultation_action == 'evidence':
                if args.format == 'markdown':
                    from .consultation_output import evidence_view
                    result = evidence_view(current)
                else:
                    result = consultation.inspect_evidence(args.run_dir)
            elif args.consultation_action == 'assess-citation':
                single = (args.round_number, args.participant, args.citation, args.decision, args.note)
                if args.decisions is not None:
                    if any(value is not None for value in single):
                        raise ValueError('Use --decisions or the single-decision options, not both')
                    decisions = parse_json(read_text(args.decisions, 524288), 524288)
                    result = consultation.assess_citations(args.run_dir, args.checkpoint, decisions)
                elif any(value is None for value in single):
                    raise ValueError('A single decision needs --round, --participant, --citation, '
                                     '--decision and --note')
                else:
                    result = consultation.assess_citation(args.run_dir, args.checkpoint, *single)
                assessment_saved = True
            else:
                result = consultation.answer_view(current)
                if result['status'] == 'running':
                    result = {**result, 'status': 'unresolved', 'persisted_status': 'running'}
    except Exception as exc:
        result = {'schema_version': 1, 'operation': args.command, 'status': 'refused',
                  'error': {'type': type(exc).__name__, 'detail': str(exc)}}
    result = annotate(result, seats)
    if getattr(args, 'format', 'json') == 'markdown':
        from .consultation_output import markdown
        print(markdown(result, view=args.consultation_action, retained=current), end='')
    else:
        print(json.dumps(result, indent=2, allow_nan=False))
    return 0 if assessment_saved or result['status'] in ('prepared', 'paused', 'completed', 'cancelled') else 2
