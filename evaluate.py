"""Offline, deterministic evaluation of recorded LLM responses."""
import argparse
import json
from pathlib import Path
from statistics import mean


def ratio(a, b):
    return a / b if b else None


def strict_json(text):
    def pairs(items):
        result = {}
        for k, v in items:
            if k in result:
                raise ValueError('duplicate key')
            result[k] = v
        return result
    def reject(value):
        raise ValueError('invalid JSON constant: ' + value)
    return json.loads(text, object_pairs_hook=pairs, parse_constant=reject)


def score(case, response):
    kind = case['kind']
    if kind == 'exact':
        return response.strip().casefold() == case['expected'].strip().casefold()
    if kind == 'json':
        try:
            actual = strict_json(response)
            # Canonical serialization distinguishes booleans from integers.
            return json.dumps(actual, sort_keys=True) == json.dumps(case['expected'], sort_keys=True)
        except (ValueError, TypeError):
            return False
    if kind == 'binary':
        label = response.strip().casefold()
        return label == case['expected']
    raise ValueError(f'Unknown kind: {kind}')


def evaluate(cases, submissions):
    index = {c['id']: c for c in cases}
    if len(index) != len(cases) or not cases:
        raise ValueError('Dataset must have unique IDs and be nonempty')
    seen = set()
    rows = []
    for sub in submissions:
        key = sub['id']
        if key in seen or key not in index:
            raise ValueError(f'Duplicate or unknown response: {key}')
        seen.add(key)
        c = index[key]
        text = sub['response']
        if not isinstance(text, str):
            raise ValueError('Response must be a string')
        row = {'id': key, 'kind': c['kind'], 'passed': score(c, text), 'response': text}
        if c['kind'] == 'binary':
            row.update(expected=c['expected'], predicted=text.strip().casefold())
        for field in ('latency_ms', 'input_tokens', 'output_tokens', 'cost_usd'):
            if field in sub:
                v = sub[field]
                if isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 <= v < float('inf'):
                    raise ValueError(f'Invalid telemetry: {field}')
                row[field] = v
        rows.append(row)
    binary = [r for r in rows if r['kind'] == 'binary']
    tp = sum(r['expected']=='yes' and r['predicted']=='yes' for r in binary)
    fp = sum(r['expected']=='no' and r['predicted']=='yes' for r in binary)
    fn = sum(r['expected']=='yes' and r['predicted']!='yes' for r in binary)
    invalid = sum(r['predicted'] not in ('yes','no') for r in binary)
    telemetry = {}
    for field in ('latency_ms','input_tokens','output_tokens','cost_usd'):
        values = [r[field] for r in rows if field in r]
        telemetry[field] = {'observations':len(values), 'mean':mean(values) if values else None, 'total':sum(values) if values else None}
    return {'coverage':len(rows)/len(cases), 'passed':sum(r['passed'] for r in rows), 'total_cases':len(cases), 'accuracy':sum(r['passed'] for r in rows)/len(cases), 'binary':{'tp':tp,'fp':fp,'fn':fn,'invalid':invalid,'precision':ratio(tp,tp+fp),'recall':ratio(tp,tp+fn),'f1':ratio(2*tp,2*tp+fp+fn)}, 'telemetry':telemetry,'missing':sorted(set(index)-seen),'rows':rows}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dataset', type=Path)
    p.add_argument('submissions', type=Path, nargs='+')
    p.add_argument('--output', type=Path)
    a = p.parse_args()
    cases = strict_json(a.dataset.read_text(encoding='utf-8'))
    report = {}
    for path in a.submissions:
        if path.stem in report:
            p.error('Submission filenames must have distinct stems')
        report[path.stem] = evaluate(cases, strict_json(path.read_text(encoding='utf-8')))
    result = json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False)
    if a.output:
        a.output.write_text(result+'\n', encoding='utf-8')
    print(result)

if __name__ == '__main__':
    main()
