"""Report research-log coverage, not mathematical correctness."""
import argparse
import json
from pathlib import Path


def audit(spec: dict, events: list[dict]) -> dict:
    """Identify missing and invalid obligation records."""
    ids = {x['id'] for x in spec['obligations']}
    valid = {'idea','candidate','checked-lemma','externally-established','rejected','unresolved'}
    invalid = [i for i,e in enumerate(events) if e.get('obligation') not in ids or e.get('status') not in valid or not e.get('evidence')]
    covered = {e['obligation'] for i,e in enumerate(events) if i not in invalid}
    return {'events': len(events), 'unrecorded_obligations': sorted(ids-covered), 'invalid_events': invalid, 'mathematical_correctness': 'not_assessed'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('spec', type=Path)
    parser.add_argument('events', type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(json.loads(args.spec.read_text(encoding='utf-8')), [json.loads(line) for line in args.events.read_text(encoding='utf-8').splitlines() if line.strip()]), indent=2))
