"""Check a JSON array for duplicate IDs, missing fields and stale totals."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path


def check(rows, key, required=(), group=None, totals=None):
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise ValueError('Expected an array of JSON objects')
    if totals is not None and (not group or not isinstance(totals, dict)
                               or any(type(n) is not int or n < 0 for n in totals.values())):
        raise ValueError('Totals require a group field and a map of nonnegative integer counts')
    fields = list(dict.fromkeys([key, *required] + ([group] if group else [])))
    missing = []
    positions = defaultdict(list)
    counts = Counter()
    for i, row in enumerate(rows, 1):
        absent = [f for f in fields if row.get(f) is None or
                  (isinstance(row[f], str) and not row[f].strip())]
        if absent:
            missing.append({'row': i, 'fields': absent})
        if key not in absent:
            if type(row[key]) not in (int, str):
                raise ValueError(f'Row {i} needs a string or integer ID')
            positions[row[key]].append(i)
        if group and group not in absent:
            if not isinstance(row[group], str):
                raise ValueError(f'Row {i} needs a string group')
            counts[row[group]] += 1
    duplicates = [{'id': k, 'rows': v} for k, v in positions.items() if len(v) > 1]
    drift = {}
    if totals is not None:
        for k in sorted(counts.keys() | totals.keys()):
            if totals.get(k, 0) != counts[k]:
                drift[k] = {'declared': totals.get(k, 0), 'observed': counts[k]}
    return {'rows': len(rows), 'missing': missing, 'duplicates': duplicates,
            'counts': dict(counts), 'mismatches': drift}


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('file', type=Path)
    cli.add_argument('--id', required=True)
    cli.add_argument('--require', nargs='+', default=[])
    cli.add_argument('--group')
    cli.add_argument('--totals', type=Path)
    args = cli.parse_args()
    try:
        expected = json.loads(args.totals.read_text(encoding='utf-8')) if args.totals else None
        if args.totals and expected is None:
            raise ValueError('Expected an object of totals')
        report = check(json.loads(args.file.read_text(encoding='utf-8')),
                       args.id, args.require, args.group, expected)
    except (ValueError, OSError) as error:
        cli.error(str(error))
    print(json.dumps(report, indent=2, ensure_ascii=False))
    raise SystemExit(int(any(report[k] for k in ('missing', 'duplicates', 'mismatches'))))
