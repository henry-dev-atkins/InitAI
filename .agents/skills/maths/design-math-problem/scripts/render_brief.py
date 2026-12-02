"""Render a validated specification into a standalone research brief."""
import argparse
import json
from pathlib import Path
from validate_spec import validate


def render(spec: dict) -> str:
    """Preserve every field, including structured obligations and lineage."""
    validate(spec)
    sections = [f"# Research brief: {spec['problem_id']}", spec['formal_statement']]
    for key, value in spec.items():
        if key in ('problem_id', 'formal_statement'):
            continue
        sections += ['## ' + key.replace('_', ' ').title(), value if isinstance(value, str) else '```json\n' + json.dumps(value, ensure_ascii=False, indent=2) + '\n```']
    return '\n\n'.join(sections) + '\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('spec', type=Path)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    with args.out.open('x', encoding='utf-8') as output:
        output.write(render(json.loads(args.spec.read_text(encoding='utf-8'))))
