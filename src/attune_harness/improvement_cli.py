"""Inspect measured improvements and record a local human decision."""

import json
from pathlib import Path

from . import improvement


def add_command(sub):
    parser = sub.add_parser("improve", help="Review a proposed change against captured pytest evidence")
    ops = parser.add_subparsers(dest="improvement_step", required=True)
    propose = ops.add_parser("propose", help="Record a proposal and its failing baseline")
    propose.add_argument("--baseline", required=True, type=Path, help="Completed failing test task")
    propose.add_argument("--proposal", required=True, help="The improvement to evaluate")
    propose.add_argument("--change", required=True, action="append", help="Python implementation file to change")
    propose.add_argument("--previous", type=Path, help="Link to a decided cycle")
    assess = ops.add_parser("assess", help="Measure a candidate against the original protected checks")
    assess.add_argument("--candidate", type=Path, required=True, help="Completed candidate test task")
    decide = ops.add_parser("decide", help="Record the reviewer's decision and reason")
    decide.add_argument("--outcome", required=True, choices=("accept", "revise", "reject"))
    decide.add_argument("--reason", required=True)
    show = ops.add_parser("show", help="Reopen the proposal, measurements and decision")
    for command in (propose, assess, decide, show):
        command.add_argument("--cycle", type=Path, required=True, help="Local improvement record directory")
    for command in (assess, decide):
        command.add_argument("--checkpoint", required=True, help="Exact displayed cycle checkpoint")


def execute(args):
    try:
        if args.improvement_step == "propose":
            record = improvement.propose(args.cycle, args.baseline, args.change, args.proposal, args.previous)
        elif args.improvement_step == "assess":
            record = improvement.update(args.cycle, args.checkpoint, candidate=args.candidate)
        elif args.improvement_step == "decide":
            record = improvement.update(args.cycle, args.checkpoint, decision=args.outcome, reason=args.reason)
        else:
            record = improvement.inspect(args.cycle)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        detail = str(exc)
        if args.improvement_step == "show":
            detail += (
                '\nFor --cycle, use the original cycle folder shown in the top-level "directory" '
                'field from attune-harness improve propose. Keep the saved files unchanged.'
            )
        print(json.dumps({"schema_version": 1, "status": "failed", "detail": detail}))
        return 2
    print(json.dumps(record, indent=2, allow_nan=False))
    return 0
