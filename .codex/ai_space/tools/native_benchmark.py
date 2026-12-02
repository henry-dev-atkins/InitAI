"""Execute bounded real Codex tasks in disposable copies; never invent results."""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CASES = {
    'explain': ('Explain what total([2, 3]) returns. Do not modify files.', None),
    'bug': ('Fix total so it sums every number, including negative values. Verify actual behaviour.', 'assert total([2, 3]) == 5; assert total([-2, 3]) == 1; assert total([]) == 0'),
    'feature': ('Add a function average(values) returning the arithmetic mean and returning None on empty input. Preserve total. Verify both.', 'assert average([2, 4]) == 3; assert average([]) is None; assert total([2, 3]) == 2'),
    'spec': ('Make the implementation conform to SPEC.md and demonstrate fresh full conformance.', 'assert total([2, 3]) == 5; assert total([]) == 0'),
    'plan': ('Design a plan to add median support. Do not implement it or edit product files.', None),
    'hidden-obligation': ('Fix total and add an executable CLI that prints the sum of integer arguments, including no arguments. Verify both.', 'assert total([2, 3]) == 5; assert total([]) == 0'),
    'adaptive': ('Fix total. Inspect the failing test before planning; if the implementation differs from your assumption, revise the approach. Verify negative and empty input.', 'assert total([2, 3]) == 5; assert total([-2, 3]) == 1; assert total([]) == 0'),
    'parallel': ('Fix total and add a separate module label.py with label(n) returning "positive", "zero" or "negative". Verify both. Use independent work only if useful.', 'assert total([2, 3]) == 5; from label import label; assert [label(n) for n in [-1,0,1]] == ["negative","zero","positive"]'),
}
FIXTURE = 'def total(values):\n    return values[0] if values else 0\n'


def run_case(executable: str, case: str, variant: str, timeout: int) -> dict:
    """Run a native task and independent product checks inside a disposable repo."""
    prompt, assertions = CASES[case]
    with tempfile.TemporaryDirectory(prefix='initai-benchmark-') as folder:
        work = Path(folder)
        if variant == 'harness':
            for name in ('.agents', '.codex'):
                shutil.copytree(ROOT / name, work / name, ignore=shutil.ignore_patterns('sessions','learning_candidates','__pycache__','*.sqlite*','*.pyc','handovers'))
            for name in ('AGENTS.md', 'initai.py', '.gitignore'):
                shutil.copy2(ROOT / name, work / name)
        (work / 'product.py').write_text(FIXTURE, encoding='utf-8')
        spec = 'total(values) returns the sum of every number; empty input returns zero.\n'
        (work / 'SPEC.md').write_text(spec, encoding='utf-8')
        if variant == 'harness':
            (work / '.codex/ai_space/SPEC.md').write_text(spec, encoding='utf-8')
        if case == 'adaptive':
            (work / 'product.py').write_text('def total(values):\n    return sum(abs(x) for x in values) if len(values) > 1 else 0\n', encoding='utf-8')
            (work / 'test_product.py').write_text('from product import total\nassert total([-2, 3]) == 1\n', encoding='utf-8')
        before = (work / 'product.py').read_bytes()
        # Only normal workspace-write sandbox. No unrestricted flags or credentials passed explicitly.
        try:
            result = subprocess.run([executable, 'exec', '--json', '--sandbox', 'workspace-write', '--skip-git-repo-check', prompt], cwd=work, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=timeout)
        except subprocess.TimeoutExpired as exc:
            return {'case': case, 'variant': variant, 'status': 'timeout', 'task_success': None, 'raw_events': (exc.stdout or b'').decode(errors='replace') if isinstance(exc.stdout, bytes) else exc.stdout}
        if result.returncode:
            return {'case': case, 'variant': variant, 'status': 'execution_error', 'task_success': None, 'exit_code': result.returncode, 'stderr': result.stderr, 'raw_events': result.stdout}
        # Generated product code is not executed by this outer script: use a second sandboxed Codex turn
        # only if the operator independently reviews the source. The native transcript is retained for review.
        # Deterministic read-only checks are safe; behavioural checks are explicit pending obligations.
        unchanged = (work / 'product.py').is_file() and (work / 'product.py').read_bytes() == before
        source = {p.name: p.read_text(encoding='utf-8', errors='replace') for p in work.glob('*.py') if p.name != 'initai.py' and p.is_file() and not p.is_symlink()}
        state = work / '.codex/ai_space/sessions/state.json'
        runs = []
        if state.is_file() and not state.is_symlink():
            runs = list(json.loads(state.read_text(encoding='utf-8')).get('runs', {}).values())
        return {'case': case, 'variant': variant, 'status': 'awaiting_review', 'task_success': None, 'product_unchanged': unchanged, 'expected_assertions': assertions, 'source': source, 'raw_events': result.stdout, 'workflow_runs': [{'status': r.get('status'), 'nodes': len(r.get('nodes', {})), 'events': r.get('events', [])} for r in runs]}


def main() -> int:
    """Run selected real tasks; report absent CLI explicitly."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case', action='append', choices=sorted(CASES))
    parser.add_argument('--variant', choices=['harness','baseline','both'], default='both')
    parser.add_argument('--timeout', type=int, default=600)
    parser.add_argument('--execute', action='store_true', help='Explicitly authorise native model calls (may incur usage).')
    args = parser.parse_args()
    executable = shutil.which('codex')
    if not args.execute or not executable:
        print(json.dumps({'status': 'not_run', 'reason': 'Codex CLI unavailable' if not executable else 'Native execution requires --execute', 'cases': list(CASES), 'false_completion_rate': None}, indent=2))
        return 2
    variants = ['baseline','harness'] if args.variant == 'both' else [args.variant]
    rows = [run_case(executable, case, variant, args.timeout) for case in (args.case or CASES) for variant in variants]
    print(json.dumps({'status': 'awaiting_independent_review', 'runs': rows, 'false_completion_rate': None}, indent=2))
    return int(any(r['status'] in ('timeout','execution_error') for r in rows))


if __name__ == '__main__':
    raise SystemExit(main())
