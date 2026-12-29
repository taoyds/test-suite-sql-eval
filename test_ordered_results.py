import sqlite3
import unittest

from exec_eval import result_eq


class OrderedResultTests(unittest.TestCase):
    def test_numeric_affinity_and_projection_order(self):
        db = sqlite3.connect(":memory:")
        try:
            gold = db.execute("SELECT 1, 10 UNION ALL SELECT 2, 20 ORDER BY 1").fetchall()
            pred = db.execute("SELECT 10, 1.0 UNION ALL SELECT 20, 2.0 ORDER BY 2").fetchall()
        finally:
            db.close()
        self.assertTrue(result_eq(gold, pred, order_matters=True))
        self.assertFalse(result_eq(gold, pred[::-1], order_matters=True))
        self.assertTrue(result_eq(gold, pred[::-1], order_matters=False))

    def test_column_mapping_must_be_the_same_for_every_row(self):
        gold = [(1, None), (2, 3)]
        self.assertTrue(result_eq(gold, [(None, 1), (3, 2)], True))
        self.assertFalse(result_eq(gold, [(None, 1), (2, 3)], True))

    def test_repeated_columns_are_counted(self):
        gold = [(1, 1, 2), (3, 3, 4)]
        self.assertTrue(result_eq(gold, [(2, 1, 1), (4, 3, 3)], True))
        self.assertFalse(result_eq(gold, [(2, 2, 1), (4, 4, 3)], True))
