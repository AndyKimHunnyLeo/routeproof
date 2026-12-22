"""Audit candidate routes in a Diaspora AI checkout without changing it."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re


def audit(root, origin, destination, pulls):
    if not all(re.fullmatch('[A-Z]{2}', code) for code in (origin, destination)):
        raise ValueError('Expected two-letter uppercase country codes')
    path = f'data/passport-requirements/{origin}.json'
    data = json.loads((root / path).read_text(encoding='utf-8'))
    if data['passport']['code'] != origin:
        raise ValueError(f'Passport mismatch in {path}')
    routes = data['routes']
    matches = [r for r in routes if r['to']['code'] == destination]
    if len(matches) != 1:
        raise ValueError(f'{origin}/{destination}: found {len(matches)} routes')
    route = matches[0]
    counts = Counter(r['visa']['policy'] for r in routes)
    counts['total'] = len(routes)
    summary = data['summary']
    drift = {k: [summary.get(k, 0), counts[k]] for k in sorted(counts.keys() | summary.keys())
             if counts[k] != summary.get(k, 0)}
    review = []
    for p in pulls:
        files = p['files']
        incomplete = len(files['nodes']) != files['totalCount']
        if incomplete or any(f['path'] == path for f in files['nodes']):
            review.append({'number': p['number'], 'title': p['title'], 'incomplete': incomplete})
    return {'route': f'{origin}/{destination}', 'visa': route['visa'],
            'source': route.get('source'), 'summary_drift': drift,
            'review_same_file': review}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('checkout', type=Path)
    parser.add_argument('destination')
    parser.add_argument('origins', nargs='+')
    parser.add_argument('--pulls', type=Path, help='Optional GitHub PR snapshot as JSON Lines')
    args = parser.parse_args()
    pulls = [json.loads(line) for line in args.pulls.read_text().splitlines()] if args.pulls else []
    print(json.dumps([audit(args.checkout, origin, args.destination, pulls)
                      for origin in args.origins], indent=2, ensure_ascii=False))
