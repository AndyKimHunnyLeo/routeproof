import unittest
from check_rows import check


class RowsTest(unittest.TestCase):
    def test_identifiers_and_falsey_values(self):
        rows = [{'id': 0, 'flag': False}, {'id': '0', 'flag': 0}, {'id': 0, 'flag': ' '}]
        report = check(rows, 'id', ['flag'])
        self.assertEqual(report['duplicates'], [{'id': 0, 'rows': [1, 3]}])
        self.assertEqual(report['missing'], [{'fields': ['flag'], 'row': 3}])

    def test_missing_and_unexpected_categories(self):
        report = check([{'id': 1, 'status': 'A'}, {'status': None}], 'id',
                       group='status', totals={'B': 1})
        self.assertEqual(report['missing'], [{'row': 2, 'fields': ['id', 'status']}])
        self.assertEqual(report['mismatches'], {'B': {'declared': 1, 'observed': 0},
                                                'A': {'declared': 0, 'observed': 1}})

    def test_bad_data(self):
        for value in [None, [2], [{'id': True}], [{'id': []}]]:
            with self.assertRaises(ValueError):
                check(value, 'id')
        with self.assertRaises(ValueError):
            check([], 'id', group='status', totals={'A': False})
