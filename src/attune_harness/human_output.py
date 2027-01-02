"""Readable output on request: ``--format markdown`` on the task verbs (first-run journey R5).

JSON stays the default and the contract: every verb still builds its one
envelope, and ``--format markdown`` only changes how that envelope is printed.
It prints the Markdown the envelope already carries (``presentation.markdown``
or ``markdown``), or, where a state has none, its status, summary, error and
next action as text, then where the record is saved and what to do next. The
exit code is always the one the JSON path returns.
"""

import contextlib
import html
import io
import json
import re
import sys

from .assessment_text import display_text, markdown_text
from .command_environment import notice_texts

VERBS = ('plan', 'build', 'review', 'fix', 'test', 'resume')


def add_format(parser):
    parser.add_argument('--format', choices=('json', 'markdown'), default='json',
                        help='Output format; markdown prints the envelope for people, with the same exit code')


def _literal(value):
    return str(value).replace('\n', ' ').strip()


def _record_code(value):
    path = _literal(value)
    # A fence longer than any backtick run keeps the complete path literal.
    fence = '`' * (1 + max(map(len, re.findall(r'`+', path)), default=0))
    return f'{fence} {path} {fence}'


def _cancellation_reason(envelope):
    if envelope.get('task_profile') != 'assessment-intake-v1' or envelope.get('status') != 'cancelled':
        return None
    execution = envelope.get('execution') or {}
    recovery = execution.get('recovery') or {}
    cancellation = recovery.get('cancellation') or {}
    reason = cancellation.get('reason')
    return reason if isinstance(reason, str) else None


def markdown(envelope: dict, *, opened_record=None, record_code_spans=True) -> str:
    """One envelope as Markdown. It never prints nothing, and it never invents an outcome."""
    report = _report(envelope, opened_record, record_code_spans)
    if reason := _cancellation_reason(envelope):
        prose = markdown_text(reason, technical=False)
        report += f'\n**Cancellation reason**\n\n<span style="white-space:pre-wrap">{prose}</span>\n'
    return report


def _report(envelope, opened_record, record_code_spans):
    presentation = envelope.get('presentation') if isinstance(envelope.get('presentation'), dict) else {}
    text = presentation.get('markdown') or envelope.get('markdown')
    lines = [text.rstrip()] if isinstance(text, str) and text.strip() else []
    if not lines:
        title = envelope.get('task_profile') or envelope.get('operation') or 'attune-harness'
        lines = [f'## {_literal(title)}', '', f'**Status:** {_literal(envelope.get("status", "unknown"))}']
        request = envelope.get('request')
        if (envelope.get('task_profile') == 'assessment-intake-v1' and envelope.get('status') == 'draft'
                and isinstance(request, dict) and isinstance(request.get('revision'), int)):
            lines += ['', f'**Saved revision:** {request["revision"]}']
        if envelope.get('status') == 'draft' and isinstance(request, dict) and request.get('repair'):
            scope = request['repair']['scope']
            lines += ['', '**Allowed repair files**', '', '    ' + json.dumps(scope['allowed'], ensure_ascii=False),
                      '', '**Probe command (argument array)**', '', '    ' + json.dumps(scope['probe']['argv'], ensure_ascii=False),
                      '', '**Probe executable SHA-256**', '', '    ' + scope['executable_sha256']]
        if envelope.get('summary'):
            lines += ['', _literal(envelope['summary'])]
        result = presentation.get('current_result') or envelope.get('current_result')
        if isinstance(result, dict) and result.get('outcome'):
            lines += ['', f'**Outcome:** {_literal(result["outcome"])}: {_literal(result.get("detail", ""))}']
    if (envelope.get('operation') == 'review' and envelope.get('status') == 'unresolved'
            and envelope.get('persisted_status') == 'running' and envelope.get('inspection_note')):
        lines += ['', _literal(envelope['inspection_note'])]
    error = envelope.get('error')
    for notice in notice_texts(envelope):
        lines += ['', notice]
    if isinstance(error, dict) and error.get('detail'):
        lines += ['', f'**Refused ({_literal(error.get("type", "error"))}):** {_literal(error["detail"])}']
    from .funding_output import summaries, lines as funding_lines
    funding = funding_lines(envelope.get('funding') or summaries(envelope))
    if funding:
        lines += ['', '**Funding and usage:**', '', *[_literal(line) for line in funding]]
    record = envelope.get('record_path') or envelope.get('task_directory')
    record_text = _record_code if opened_record is not None and record_code_spans else _literal
    if opened_record is not None and str(opened_record) != str(record):
        lines += ['', f'**Opened record:** {record_text(opened_record)}']
        if record:
            lines += ['', f'**Historical record path:** {record_text(record)}']
    elif record:
        lines += ['', f'**Saved record:** {record_text(record)}']
    if envelope.get('next_action'):
        lines += ['', f'**Next:** {_literal(envelope["next_action"])}']
    return '\n'.join(lines) + '\n'


def document(envelope: dict, *, opened_record=None) -> str:
    """The same text as a self-contained HTML page, for ``status --format html`` on any task."""
    from .task_view import _document
    report = _report(envelope, opened_record, record_code_spans=False)
    body = f'<pre>{html.escape(report)}</pre>'
    if reason := _cancellation_reason(envelope):
        body += '<h2>Cancellation reason</h2>'
        body += f'<p class="cancellation-reason">{html.escape(display_text(reason))}</p>'
    return _document(body, title='Task status')


def run(dispatch) -> int:
    """Run a verb with its JSON captured, then print that envelope as Markdown."""
    buffer = io.StringIO()
    try:
        with contextlib.redirect_stdout(buffer):
            code = dispatch()
    except SystemExit:
        # A refusal that exits (as argparse's did) still printed its envelope: show it, then exit.
        _emit(buffer.getvalue())
        raise
    return _emit(buffer.getvalue(), code)


def _emit(captured, code=None):
    try:
        envelope = json.loads(captured)
    except ValueError:
        # Not one envelope: pass it through untouched rather than hide it.
        sys.stdout.write(captured)
        return code
    sys.stdout.write(markdown(envelope) if isinstance(envelope, dict) else captured)
    return code
