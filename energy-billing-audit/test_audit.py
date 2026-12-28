import unittest
from audit import audit, simulate


class BillingTests(unittest.TestCase):
    def check_bill(self, usage, amount, copies=1):
        readings = [] if usage is None else [('A', 'Jan', usage)]
        invoices = [(str(i), 'A', 'Jan', amount) for i in range(copies)]
        return audit([('A', 'Basic', 900, 34)], readings, invoices)

    def test_exact_cent(self):
        for diff in (-1, 0, 1):
            row = self.check_bill(149, 5966 + diff)[0]
            self.assertEqual(row['delta'], diff)
            self.assertEqual(row['reason'], {-1:'Zu niedrig', 0:'OK', 1:'Zu hoch'}[diff])

    def test_zero_consumption_still_pays_base(self):
        self.assertEqual(self.check_bill(0, 900)[0]['reason'], 'OK')

    def test_missing_and_negative(self):
        for usage, reason in [(None, 'Messwert fehlt'), (-1, 'Messwert negativ')]:
            row = self.check_bill(usage, 9999)[0]
            self.assertEqual(row['reason'], reason)
            self.assertIsNone(row['delta'])

    def test_duplicates_excluded(self):
        rows = self.check_bill(149, 8000, 2)
        self.assertEqual([r['reason'] for r in rows], ['Doppelbeleg'] * 2)
        self.assertTrue(all(r['delta'] is None for r in rows))

    def test_unknown_contract(self):
        row = audit([], [], [('1', 'A', 'Jan', 500)])[0]
        self.assertEqual(row['reason'], 'Vertrag fehlt')
        self.assertIsNone(row['delta'])

    def test_month_boundary(self):
        rows = audit([('A','Base',100,20)], [('A','Jan',1),('A','Feb',2)],
                     [('1','A','Jan',120),('2','A','Feb',140)])
        self.assertEqual([r['delta'] for r in rows], [0,0])

    def test_every_invoice_accounted_for(self):
        data = simulate()
        rows = audit(*data)
        self.assertCountEqual([r['id'] for r in rows], [i[0] for i in data[2]])
