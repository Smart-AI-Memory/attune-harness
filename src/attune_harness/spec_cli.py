"""Provider-free Spec intake and receipt-backed presentation."""
import json
import sys
from pathlib import Path
from .spec_intake import area_candidates, existing_spec_slugs, compose_spec_contract, build_spec_intake_form
from .spec_tasks import PLAN_LIMIT, parse_tasks
from .spec_state import _split, read_state
from .features import read_text
from .paths import validate_file_path
from .review_contract import digest
from . import spec_presenter as present


def add_command(sub):
    parser=sub.add_parser('spec',help='Prepare Spec intake and present existing task evidence')
    commands=parser.add_subparsers(dest='spec_command',required=True)
    intake=commands.add_parser('intake',help='Print an intake form or compose answers from stdin')
    intake.add_argument('--project',type=Path,default=Path.cwd())
    intake.add_argument('--compose',action='store_true')
    show=commands.add_parser('present',help='Read a plan and present its tasks or verified test evidence')
    show.add_argument('view',choices=['tasks','task','result','progress'])
    show.add_argument('--plan',type=Path,required=True)
    show.add_argument('--task')
    show.add_argument('--test-run',type=Path)


def execute(args):
    try:
        if args.spec_command=='intake':
            project=args.project.resolve(strict=True)
            if not project.is_dir(): raise ValueError('Project must be an existing directory')
            areas=area_candidates(project);taken=existing_spec_slugs(project)
            if args.compose:
                raw=sys.stdin.read(65537)
                if len(raw.encode('utf-8'))>65536: raise ValueError('Answers exceed 64 KiB')
                from .review_contract import parse_json
                answers=parse_json(raw,65536)
                if not isinstance(answers,dict): raise ValueError('Answers must be an object')
                if set(answers)-{'outcome','done_when','area','slug'}: raise ValueError('Unknown intake field')
                if any(not isinstance(v,str) for v in answers.values()): raise ValueError('Intake values must be strings')
                if any(not answers.get(k,'').strip() for k in ('outcome','done_when')): raise ValueError('Outcome and done_when are required')
                print(compose_spec_contract(answers,taken),end='')
            else:
                form=build_spec_intake_form(areas)
                print(json.dumps({'form':{'title':form.title,'description':form.description,
                    'fields':[{k:v for k,v in {'id':q.id,'text':q.text,'type':q.type.value,
                        'options':list(q.options),'default':q.default,'help_text':q.help_text,
                        'required':q.required}.items() if v is not None} for q in form.questions]},
                    'areas':areas,'taken_slugs':taken},indent=2))
        else:
            content = read_text(validate_file_path(str(args.plan)), PLAN_LIMIT)
            body, _ = _split(content, str(args.plan))
            tasks = parse_tasks(body)
            state = read_state(content, str(args.plan))
            if args.view in ('tasks','progress'):
                if args.task or args.test_run: raise ValueError('This view does not take --task or --test-run')
                if args.view == 'tasks':
                    table = present.present_tasks(tasks, state)
                    try:
                        print(table)
                    except UnicodeEncodeError:
                        # Markdown readers render numeric references as the original text.
                        encoding = sys.stdout.encoding
                        print(table.encode(encoding, 'xmlcharrefreplace').decode(encoding))
                else: print(present.format_progress_bar(present.task_statuses(tasks, state).count("done"),len(tasks)))
            else:
                if not args.task: raise ValueError('--task is required for task/result')
                matches = [t for t in tasks if t.task_id == args.task]
                if len(matches) != 1: raise ValueError('Task must occur exactly once in plan')
                task = matches[0]
                if args.view=='task':
                    if args.test_run: raise ValueError('--test-run is only valid with result')
                    detail = present.present_task_detail(task)
                    try:
                        print(detail)
                    except UnicodeEncodeError:
                        # CommonMark resolves numeric references to the original characters.
                        print(detail.encode(sys.stdout.encoding, 'xmlcharrefreplace').decode(sys.stdout.encoding))
                else:
                    if not args.test_run: raise ValueError('--test-run is required for result')
                    from .spec_handoff import bind_test_evidence
                    evidence=bind_test_evidence(args.test_run)
                    # Spec task IDs and testing-run IDs are distinct namespaces.
                    # Require the persisted acceptance to bind this exact evidence,
                    # including its source task ID, checkpoint and outcome.
                    from .spec_workspace import _accepted_receipt
                    if state is None or task.task_id not in state.completed:
                        raise ValueError('Result requires a completed Spec task with accepted evidence')
                    if state.task_content_digests.get(task.task_id) != digest(task.to_dict()):
                        raise ValueError('Current task content has no matching accepted binding; redo the task')
                    accepted = [_accepted_receipt(r) for r in state.task_receipts
                                if r.get('task_id') == task.task_id]
                    if len(accepted) != 1 or accepted[0].receipt.test_evidence != evidence:
                        raise ValueError('Testing evidence differs from the accepted Spec task binding')
                    print(present.present_task_result(task,evidence))
        return 0
    except (OSError,ValueError,TypeError,RecursionError) as exc:
        print(f'{type(exc).__name__}: {exc}',file=sys.stderr)
        return 2
