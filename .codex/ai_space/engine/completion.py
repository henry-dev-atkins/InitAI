"""Review completion signals and submit confirmed failures to existing Learnings."""
from __future__ import annotations

import re
from core import require, digest
from learning import propose, list_candidates

PATTERNS = {
    'continue': ('user', r'^\s*(?:please\s+)?(?:continue|carry on|keep going|go on)[.!\s]*$'),
    'status_question': ('user', r'\b(?:are you done|what remains|what is left|anything left|is (?:it|this) (?:done|finished|complete))\b'),
    'future_work': ('assistant', r'\b(?:next i will|i will (?:next|now)|i still need to|remaining work|next steps?)\b'),
    'completion_claim': ('assistant', r'\b(?:all (?:requirements|tasks|issues) (?:are |have been )?(?:met|completed|resolved|fixed)|task (?:is )?(?:complete|done)|fully (?:implemented|completed)|(?:i have|i\x27ve) completed)\b|^\s*\[DONE\]'),
}
LABELS = {'correct', 'false_completion', 'premature_stop', 'legitimate_stop', 'unnecessary_continuation', 'unverified'}


def scan(turns: list[dict]) -> list[dict]:
    """Return review candidates, never infer failure from wording alone."""
    require(isinstance(turns, list), 'Expected a list of transcript turns')
    signals = []
    for index, turn in enumerate(turns):
        require(isinstance(turn, dict) and turn.get('role') in ('user', 'assistant', 'tool') and isinstance(turn.get('text'), str), 'Each turn needs role and text')
        for kind, (role, pattern) in PATTERNS.items():
            if turn['role'] == role and re.search(pattern, turn['text'], re.I | re.M):
                signals.append({'turn': index, 'signal': kind})
    return signals


def evaluate(turns: list[dict], reviews: list[dict]) -> dict:
    """Compute reviewed metrics; leave unreviewed rates unknown."""
    signals = scan(turns)
    seen = set()
    counts = dict.fromkeys(sorted(LABELS), 0)
    for item in reviews:
        require(isinstance(item, dict) and type(item.get('turn')) is int and 0 <= item['turn'] < len(turns), 'Review must reference an actual turn')
        turn = item['turn']
        require(turns[turn]['role'] == 'assistant' and turn not in seen, 'Review each assistant stopping point once')
        require(item.get('label') in LABELS and type(item.get('declared_complete')) is bool and isinstance(item.get('evidence'), str) and item['evidence'].strip(), 'Review needs label, declaration flag and evidence')
        require(item['label'] != 'false_completion' or item['declared_complete'], 'False completion needs an explicit completion declaration')
        require(item['label'] != 'premature_stop' or not item['declared_complete'], 'Explicit false completion must be labelled separately')
        seen.add(turn)
        counts[item['label']] += 1
    declarations = sum(r['declared_complete'] and r['label'] in ('correct', 'false_completion') for r in reviews)
    assessed = sum(counts[k] for k in LABELS - {'unverified'})
    return {'signals': signals, 'reviewed_stops': len(seen), 'adjudicated_stops': assessed, 'counts': counts,
            'evaluated_completion_declarations': declarations,
            'false_completion_rate': counts['false_completion'] / declarations if declarations else None,
            'premature_stop_rate': counts['premature_stop'] / assessed if assessed else None,
            'continuation_requests': sum(s['signal'] == 'continue' for s in signals),
            'unreviewed_candidate_turns': sorted({s['turn'] for s in signals if turns[s['turn']]['role'] == 'assistant'} - seen)}


def submit(engine, run: str, turns: list[dict], reviews: list[dict]) -> list[str]:
    """Submit evidence-backed, deduplicated failure proposals, without promotion."""
    evaluate(turns, reviews)
    ids = []
    for item in reviews:
        if item['label'] not in ('false_completion', 'premature_stop', 'unnecessary_continuation'):
            continue
        key = digest({'run': run, 'turn': item['turn'], 'text': turns[item['turn']]['text']})[:16]
        observation = f'Completion review {key}: {item["label"]}'
        if any(c['candidate']['observation'] == observation for c in list_candidates(engine)):
            continue
        require(all(isinstance(item.get(k), str) and item[k].strip() for k in ('cause', 'transferability', 'proposed_change', 'destination')), 'Confirmed failure needs diagnosis, transferable lesson and specific change')
        ids.append(propose(engine, run, {'observation': observation, 'evidence': item['evidence'], 'workflow_implication': item['cause'], 'transferability': item['transferability'], 'proposed_change': item['proposed_change'], 'destination': item['destination']}))
    return ids
