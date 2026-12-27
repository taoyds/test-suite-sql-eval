import os
import sqlite3
import tempfile
import unittest
from itertools import product

from exec_eval import eval_exec_match


class ExecutionMatchTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db = os.path.join(directory.name, 'test.sqlite')
        connection = sqlite3.connect(self.db)
        connection.execute('CREATE TABLE items (id INTEGER)')
        connection.close()

    def score(self, prediction, plug_value, keep_distinct):
        return eval_exec_match(
            self.db, prediction, 'SELECT id FROM items',
            plug_value, keep_distinct, progress_bar_for_each_datapoint=False
        )

    def test_no_statement_is_not_an_empty_result(self):
        for sql, plug, keep in product(
            ['-- no answer', '/* no answer */', ';', ';;', '; /* skipped */', '   '],
            [False, True], [False, True]
        ):
            with self.subTest(sql=sql, plug=plug, keep=keep):
                self.assertEqual(self.score(sql, plug, keep), 0)

    def test_queries_with_empty_results_still_match(self):
        for sql, plug, keep in product(
            ['/* answer */ SELECT id FROM items', 'SELECT DISTINCT id FROM items'],
            [False, True], [False, True]
        ):
            with self.subTest(sql=sql, plug=plug, keep=keep):
                self.assertEqual(self.score(sql, plug, keep), 1)
