"""AZ-104 Study Lab: small Flask + SQLite quiz backend.

Independent learning project. Questions are original educational examples, not exam dumps.
"""
import json
import os
import random
import sqlite3
from pathlib import Path

from flask import Flask, jsonify, render_template, request

ROOT = Path(__file__).resolve().parent
DOMAINS = (
    'Identity and governance', 'Storage', 'Compute', 'Networking',
    'Monitoring and backup',
)


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(
        DATABASE=str(ROOT / 'data' / 'az104.sqlite3'),
        QUESTION_FILE=str(ROOT / 'questions.json'),
    )
    if test_config:
        app.config.update(test_config)

    def database():
        conn = sqlite3.connect(app.config['DATABASE'])
        conn.row_factory = sqlite3.Row
        return conn

    def initialize():
        Path(app.config['DATABASE']).parent.mkdir(parents=True, exist_ok=True)
        with database() as conn:
            conn.execute("""CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY, domain TEXT NOT NULL, topic TEXT NOT NULL,
                prompt TEXT NOT NULL, difficulty TEXT NOT NULL,
                options TEXT NOT NULL, answer TEXT NOT NULL,
                explanation TEXT NOT NULL
            )""")
            # Synchronize original question bank while preserving no user data in DB.
            with open(app.config['QUESTION_FILE'], encoding='utf-8') as f:
                records = json.load(f)
            for item in records:
                conn.execute("""INSERT INTO questions
                  (id, domain, topic, prompt, difficulty, options, answer, explanation)
                  VALUES (:id, :domain, :topic, :prompt, :difficulty, :options, :answer, :explanation)
                  ON CONFLICT(id) DO UPDATE SET
                    domain=excluded.domain, topic=excluded.topic,
                    prompt=excluded.prompt, difficulty=excluded.difficulty,
                    options=excluded.options, answer=excluded.answer,
                    explanation=excluded.explanation""",
                    {**item, 'options': json.dumps(item['options'], ensure_ascii=False)})
            # Remove bank items no longer in source (no user scores stored in DB).
            if records:
                conn.execute('DELETE FROM questions WHERE id NOT IN (' + ','.join('?' * len(records)) + ')',
                             [item['id'] for item in records])

    initialize()

    @app.get('/')
    def index():
        return render_template('index.html')

    @app.get('/api/health')
    def health():
        return jsonify(status='ok')

    @app.get('/api/domains')
    def domains():
        with database() as conn:
            rows = conn.execute('SELECT domain, COUNT(*) AS count FROM questions GROUP BY domain').fetchall()
        return jsonify([{**dict(row)} for row in rows])

    @app.get('/api/questions')
    def questions():
        domain = request.args.get('domain', 'all')
        if domain != 'all' and domain not in DOMAINS:
            return jsonify(error='Unknown exam domain'), 400
        try:
            limit = int(request.args.get('limit', '10'))
        except ValueError:
            return jsonify(error='Limit must be a number'), 400
        if not 1 <= limit <= 100:
            return jsonify(error='Limit must be between 1 and 100'), 400
        sql = 'SELECT id, domain, topic, prompt, difficulty, options FROM questions'
        params = []
        if domain != 'all':
            sql += ' WHERE domain = ?'
            params.append(domain)
        with database() as conn:
            rows = conn.execute(sql, params).fetchall()
        data = [{**dict(row), 'options': json.loads(row['options'])} for row in rows]
        if request.args.get('shuffle') == '1':
            random.shuffle(data)
        return jsonify(data[:limit])

    @app.post('/api/grade')
    def grade():
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify(error='A JSON object is required'), 400
        raw_id, answer = payload.get('question_id'), payload.get('answer')
        if type(raw_id) is not int or raw_id < 1:
            return jsonify(error='Valid integer question_id required'), 400
        if not isinstance(answer, str) or answer.upper() not in ('A', 'B', 'C', 'D'):
            return jsonify(error='Answer must be A, B, C, or D'), 400
        with database() as conn:
            row = conn.execute('SELECT answer, explanation FROM questions WHERE id = ?', (raw_id,)).fetchone()
        if row is None:
            return jsonify(error='Question not found'), 404
        return jsonify(correct=answer.upper() == row['answer'],
                       correct_answer=row['answer'], explanation=row['explanation'])

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(host='127.0.0.1', port=int(os.getenv('PORT', '5000')), debug=False)
