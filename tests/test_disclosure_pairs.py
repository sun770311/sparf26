"""Offline checks of structure scoring and CSV preservation."""
import csv
import tempfile
import unittest
from pathlib import Path

from disclosure_receipts import score_disclosure_pairs as scorer


class ReceiptScoringTests(unittest.TestCase):
    def test_structure_masking(self):
        self.assertEqual(scorer.structure_similarity('Recorded but not shared.', 'Recorded and no shared.'), 1)
        self.assertLess(scorer.structure_similarity('Recorded only.', 'Sent to three peers.'), 1)

    def test_csv_round_trip(self):
        with tempfile.TemporaryDirectory() as directory:
            source, output = [Path(directory) / name for name in ('in.csv', 'out.csv')]
            fields = ['id', 'recorded_receipt', 'shared_receipt', 'validation_status', 'sts_similarity_r', 'notes']
            row = dict(zip(fields, ['A1', 'Not shared.', 'Shared.', 'reviewed', '0.75', 'Custom, note']))
            with source.open('w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=fields)
                writer.writeheader()
                writer.writerow(row)
            before = source.read_bytes()
            scorer.main(['--input', str(source), '--output', str(output), '--metrics', 'structure'])
            with output.open() as f:
                actual = next(csv.DictReader(f))
            for key, value in row.items():
                self.assertEqual(actual[key], value)
            self.assertEqual(source.read_bytes(), before)
            self.assertNotIn('nli_entailment_r', actual)
            self.assertNotIn('nli_entailment_s', actual)

    def test_duplicate_ids_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'bad.csv'
            source.write_text('id,recorded_receipt,shared_receipt\nA1,r,s\nA1,r,s\n')
            with self.assertRaisesRegex(ValueError, 'Duplicate ID'):
                scorer.load_receipts(source)



if __name__ == '__main__':
    unittest.main()
