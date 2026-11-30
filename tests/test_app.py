import json
import tempfile
import unittest
from pathlib import Path
from app import create_app


class QuizTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.app = create_app({'TESTING': True, 'DATABASE': str(Path(self.temp.name) / 'test.sqlite3')})
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp.cleanup()

    def test_health(self):
        self.assertEqual(self.client.get('/api/health').json['status'], 'ok')

    def test_five_domains(self):
        domains = self.client.get('/api/domains').json
        self.assertEqual(len(domains), 5)
        self.assertEqual(sum(item['count'] for item in domains), 42)

    def test_questions_hide_answer(self):
        response = self.client.get('/api/questions?limit=10')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json), 10)
        self.assertNotIn('answer', response.json[0])
        self.assertNotIn('explanation', response.json[0])

    def test_domain_filter(self):
        rows = self.client.get('/api/questions?domain=Compute&limit=100').json
        self.assertGreater(len(rows), 5)
        self.assertTrue(all(item['domain'] == 'Compute' for item in rows))

    def test_correct_and_wrong_answers(self):
        right = self.client.post('/api/grade', json={'question_id': 1, 'answer': 'A'})
        self.assertTrue(right.json['correct'])
        self.assertEqual(right.json['correct_answer'], 'A')
        wrong = self.client.post('/api/grade', json={'question_id': 1, 'answer': 'B'})
        self.assertFalse(wrong.json['correct'])
        self.assertTrue(wrong.json['explanation'])

    def test_reject_invalid_inputs(self):
        self.assertEqual(self.client.get('/api/questions?limit=0').status_code, 400)
        self.assertEqual(self.client.get('/api/questions?domain=Nope').status_code, 400)
        self.assertEqual(self.client.post('/api/grade', json={'question_id': 1, 'answer': 'X'}).status_code, 400)
        self.assertEqual(self.client.post('/api/grade', json={'question_id': 999999, 'answer': 'A'}).status_code, 404)

    def test_home(self):
        self.assertIn(b'AZ-104 Study Lab', self.client.get('/').data)

    def test_question_bank_answers(self):
        data = json.loads((Path(__file__).parents[1] / 'questions.json').read_text(encoding='utf-8'))
        self.assertEqual(len({x['id'] for x in data}), len(data))
        for item in data:
            self.assertEqual(set(item['options']), set('ABCD'))
            self.assertIn(item['answer'], item['options'])
            self.assertTrue(item['explanation'])


if __name__ == '__main__':
    unittest.main()
