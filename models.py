import json
from database import get_db

def save_test_result(user_id, result_data):
    conn = get_db()
    cursor = conn.cursor()
    
    emotions = result_data.get('emotions', {})
    links = result_data.get('links', {})
    
    cursor.execute('''
        INSERT INTO test_results 
        (user_id, url, score, load_time, total_links, working_links, 
         broken_links, broken_links_list, technologies, trust_score, 
         excitement_score, professionalism_score)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        user_id,
        result_data.get('url'),
        result_data.get('score'),
        result_data.get('load_time'),
        links.get('total', 0),
        links.get('working', 0),
        links.get('broken', 0),
        json.dumps(links.get('broken_list', [])),
        json.dumps(result_data.get('technologies', [])),
        emotions.get('trust_score', 0),
        emotions.get('excitement_score', 0),
        emotions.get('professionalism_score', 0)
    ))
    
    test_result_id = cursor.lastrowid
    
    # Also save to history
    cursor.execute('''
        INSERT INTO test_history (user_id, test_result_id, url, score)
        VALUES (?, ?, ?, ?)
    ''', (user_id, test_result_id, result_data.get('url'), result_data.get('score')))
    
    conn.commit()
    conn.close()
    return test_result_id

def save_ai_suggestion(test_result_id, url, score, broken_count, suggestion):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO ai_suggestions (test_result_id, url, score, broken_count, suggestion)
        VALUES (?, ?, ?, ?, ?)
    ''', (test_result_id, url, score, broken_count, suggestion))
    conn.commit()
    conn.close()

def get_user_history(user_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT 
            th.id,
            th.url,
            th.score,
            th.tested_at,
            tr.load_time,
            tr.total_links,
            tr.working_links,
            tr.broken_links,
            tr.technologies,
            tr.id as tr_id,
            (SELECT suggestion
            FROM ai_suggestions 
             WHERE test_result_id = tr.id 
             ORDER BY id DESC LIMIT 1) as suggestion
        FROM test_history th
        LEFT JOIN test_results tr ON th.test_result_id = tr.id
        WHERE th.user_id = ?
        ORDER BY th.tested_at DESC
        LIMIT 50
    ''', (user_id,))

    rows = cursor.fetchall()
    conn.close()

    history = []
    for row in rows:
        history.append({
            'url': row['url'],
            'score': row['score'],
            'tested_at': row['tested_at'],
            'load_time': row['load_time'],
            'links': {
                'total': row['total_links'],
                'working': row['working_links'],
                'broken': row['broken_links'],
            },
            'technologies': json.loads(row['technologies'] or '[]'),
            'ai_suggestion': row['suggestion']
        })

    return history

def get_test_detail(test_result_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM test_results WHERE id = ?', (test_result_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None