import sqlite3
import json
from typing import List, Dict, Optional
from datetime import datetime


class DatabaseManager:
    def __init__(self, db_path: str = "color_analyzer.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS analysis_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                image_path TEXT,
                thumbnail_path TEXT,
                colors_json TEXT,
                harmony_score REAL,
                harmony_type TEXT,
                contrast_ratio REAL,
                wcag_aa_pass INTEGER,
                wcag_aaa_pass INTEGER,
                color_blind_safe INTEGER,
                suggestions_json TEXT,
                emotion_tags_json TEXT,
                hdr_metrics_json TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        conn.close()

    def save_analysis(self, data: Dict) -> int:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO analysis_history (
                image_path, thumbnail_path, colors_json, harmony_score,
                harmony_type, contrast_ratio, wcag_aa_pass, wcag_aaa_pass,
                color_blind_safe, suggestions_json, emotion_tags_json, hdr_metrics_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data.get('image_path'),
            data.get('thumbnail_path'),
            json.dumps(data.get('colors', [])),
            data.get('harmony_score'),
            data.get('harmony_type'),
            data.get('contrast_ratio'),
            int(data.get('wcag_aa_pass', False)),
            int(data.get('wcag_aaa_pass', False)),
            int(data.get('color_blind_safe', False)),
            json.dumps(data.get('suggestions', [])),
            json.dumps(data.get('emotion_tags', [])),
            json.dumps(data.get('hdr_metrics', {}))
        ))

        record_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return record_id

    def get_history(self, limit: int = 50) -> List[Dict]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id, image_path, thumbnail_path, colors_json, harmony_score,
                   harmony_type, contrast_ratio, wcag_aa_pass, wcag_aaa_pass,
                   color_blind_safe, suggestions_json, emotion_tags_json, hdr_metrics_json, created_at
            FROM analysis_history
            ORDER BY created_at DESC
            LIMIT ?
        ''', (limit,))

        rows = cursor.fetchall()
        conn.close()

        results = []
        for row in rows:
            results.append({
                'id': row[0],
                'image_path': row[1],
                'thumbnail_path': row[2],
                'colors': json.loads(row[3]) if row[3] else [],
                'harmony_score': row[4],
                'harmony_type': row[5],
                'contrast_ratio': row[6],
                'wcag_aa_pass': bool(row[7]),
                'wcag_aaa_pass': bool(row[8]),
                'color_blind_safe': bool(row[9]),
                'suggestions': json.loads(row[10]) if row[10] else [],
                'emotion_tags': json.loads(row[11]) if row[11] else [],
                'hdr_metrics': json.loads(row[12]) if row[12] else {},
                'created_at': row[13]
            })

        return results

    def delete_record(self, record_id: int) -> bool:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM analysis_history WHERE id = ?', (record_id,))
        deleted = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return deleted

    def clear_history(self) -> int:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM analysis_history')
        deleted = cursor.rowcount
        conn.commit()
        conn.close()
        return deleted
