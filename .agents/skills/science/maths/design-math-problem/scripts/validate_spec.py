"""Validate essential problem-spec structure and dependencies (not mathematical truth)."""
import argparse
import json
from pathlib import Path


def validate(spec: dict) -> None:
    """Reject missing fields, invalid references and cyclic dependencies."""
    schema = json.loads((Path(__file__).resolve().parents[1] / 'assets/problem-spec.schema.json').read_text())
    def check(condition: bool, message: str) -> None:
        if not condition:
            raise ValueError(message)
    check(isinstance(spec, dict) and set(schema['required']) <= set(spec), 'Missing required fields')
    for field, rule in schema['properties'].items():
        if field not in spec:
            continue
        value = spec[field]
        if rule.get('type') == 'array':
            check(isinstance(value, list), field + ' must be a list')
        elif rule.get('type') == 'string':
            check(isinstance(value, str) and bool(value.strip()), field + ' must be nonempty text')
        if 'enum' in rule:
            check(value in rule['enum'], 'Invalid mode')
        if 'required' in rule:
            check(isinstance(value, dict) and set(rule['required']) <= set(value), 'Missing lineage fields')
        if 'items' in rule and 'required' in rule['items']:
            for item in value:
                check(isinstance(item, dict) and set(rule['items']['required']) <= set(item), 'Invalid ' + field + ' entry')
    obligations = spec['obligations']
    ids = [item['id'] for item in obligations]
    check(bool(ids) and all(isinstance(x, str) and x.strip() for x in ids) and len(set(ids)) == len(ids), 'Obligations need unique IDs')
    pending = {item['id']: set(item['depends_on']) for item in obligations}
    check(all(deps <= set(ids) for deps in pending.values()), 'Unknown obligation dependency')
    done = set()
    while pending:
        ready = {key for key, deps in pending.items() if deps <= done}
        check(bool(ready), 'Cyclic obligation graph')
        done |= ready
        for key in ready:
            del pending[key]
    for item in spec['near_misses']:
        check(bool(item['obligations']) and set(item['obligations']) <= set(ids), 'Invalid near-miss links')
    earlier = set()
    for item in spec['quantifiers']:
        check(item['variable'] not in earlier and set(item['depends_on']) <= earlier and not (set(item['depends_on']) & set(item['forbidden_dependencies'])), 'Invalid quantifier dependency')
        earlier.add(item['variable'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('spec', type=Path)
    args = parser.parse_args()
    validate(json.loads(args.spec.read_text(encoding='utf-8')))
    print('Structural checks passed; mathematical correctness unverified.')
