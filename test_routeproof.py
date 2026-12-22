import json
from pathlib import Path
import tempfile
import unittest
from routeproof import audit


class AuditTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.file = self.root / 'data/passport-requirements/XX.json'
        self.file.parent.mkdir(parents=True)
        self.data = {'passport': {'code': 'XX'}, 'routes': [
            {'to': {'code': 'YY'}, 'visa': {'policy': 'eta'}}],
            'summary': {'total': 1, 'evisa': 1}}

    def scan(self, pulls=()):
        self.file.write_text(json.dumps(self.data))
        return audit(self.root, 'XX', 'YY', pulls)

    def test_counts_and_missing_source(self):
        row = self.scan()
        self.assertEqual(row['summary_drift'], {'evisa': [1, 0], 'eta': [0, 1]})
        self.assertIsNone(row['source'])
        self.data['summary'] = {'total': 1, 'eta': 1}
        self.assertFalse(self.scan()['summary_drift'])

    def test_review_shared_and_truncated_files(self):
        pulls = [{'number': i, 'title': 'test', 'files': {'nodes': [{'path': path}], 'totalCount': count}}
                 for i, path, count in [(1, 'README', 1), (2, 'data/passport-requirements/XX.json', 1),
                                        (3, 'README', 101)]]
        self.assertEqual([p['number'] for p in self.scan(pulls)['review_same_file']], [2, 3])

    def test_ambiguous_or_missing_route(self):
        self.data['routes'] *= 2
        with self.assertRaises(ValueError):
            self.scan()
        self.data['routes'].clear()
        with self.assertRaises(ValueError):
            self.scan()
