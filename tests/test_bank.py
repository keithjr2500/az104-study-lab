"""Dependency-free tests for the AZ-104 study question bank."""
import collections
import json
import sqlite3
import unittest
from pathlib import Path

BANK = Path(__file__).resolve().parents[1] / 'questions.json'


class QuestionBankTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.questions = json.loads(BANK.read_text(encoding='utf-8'))

    def test_question_count(self):
        self.assertEqual(len(self.questions), 42)

    def test_unique_ids_and_valid_answer_choices(self):
        ids = [q['id'] for q in self.questions]
        self.assertEqual(len(ids), len(set(ids)))
        for item in self.questions:
            self.assertEqual(set(item['options']), set('ABCD'))
            self.assertIn(item['answer'], item['options'])
            self.assertTrue(item['explanation'])
            self.assertGreater(len(item['prompt']), 30)

    def test_five_exam_domains(self):
        counts = collections.Counter(q['domain'] for q in self.questions)
        self.assertEqual(len(counts), 5)
        self.assertTrue(all(n >= 8 for n in counts.values()))

    def test_answer_distribution(self):
        counts = collections.Counter(q['answer'] for q in self.questions)
        self.assertEqual(set(counts), set('ABCD'))
        self.assertLess(max(counts.values()) - min(counts.values()), 6)

    def test_sqlite_question_storage(self):
        con = sqlite3.connect(':memory:')
        con.execute('''CREATE TABLE questions (
          id INTEGER PRIMARY KEY, domain TEXT NOT NULL, topic TEXT NOT NULL,
          prompt TEXT NOT NULL, difficulty TEXT NOT NULL,
          options TEXT NOT NULL, answer TEXT NOT NULL, explanation TEXT NOT NULL)''')
        for q in self.questions:
            con.execute('''INSERT INTO questions VALUES
                (:id,:domain,:topic,:prompt,:difficulty,:options,:answer,:explanation)''',
                {**q, 'options': json.dumps(q['options'])})
        self.assertEqual(con.execute('SELECT COUNT(*) FROM questions').fetchone()[0], 42)
        self.assertEqual(con.execute('SELECT COUNT(*) FROM questions WHERE domain=?',
                                     ('Compute',)).fetchone()[0], 10)
        con.close()


if __name__ == '__main__':
    unittest.main()
