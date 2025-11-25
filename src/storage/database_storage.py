import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict


class DatabaseStorage:
    def __init__(self, db_path: str = "conversations.db"):
        self.db_path = db_path
        self._init_database()
    
    def _init_database(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                title TEXT NOT NULL,
                messages_json TEXT NOT NULL,
                sentiment_label TEXT,
                sentiment_score REAL,
                sentiment_direction TEXT
            )
        """)
        
        conn.commit()
        conn.close()
    
    def save_conversation(
        self, 
        messages: List[Dict], 
        sentiment_result: Optional[Dict] = None
    ) -> int:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        timestamp = datetime.now().isoformat()
        title = datetime.now().strftime("Chat - %b %d, %I:%M %p")
        messages_json = json.dumps(messages)
        
        sentiment_label = None
        sentiment_score = None
        sentiment_direction = None
        
        if sentiment_result:
            sentiment_label = sentiment_result.get('label')
            sentiment_score = sentiment_result.get('score')
            sentiment_direction = sentiment_result.get('emotional_direction')
        
        cursor.execute("""
            INSERT INTO conversations 
            (timestamp, title, messages_json, sentiment_label, sentiment_score, sentiment_direction)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (timestamp, title, messages_json, sentiment_label, sentiment_score, sentiment_direction))
        
        conversation_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return conversation_id
    
    def get_all_conversations(self) -> List[Dict]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, timestamp, title, sentiment_label, sentiment_score, sentiment_direction
            FROM conversations
            ORDER BY timestamp DESC
        """)
        
        rows = cursor.fetchall()
        conn.close()
        
        conversations = []
        for row in rows:
            conversations.append({
                'id': row[0],
                'timestamp': row[1],
                'title': row[2],
                'sentiment_label': row[3],
                'sentiment_score': row[4],
                'sentiment_direction': row[5]
            })
        
        return conversations
    
    def get_conversation_by_id(self, conversation_id: int) -> Optional[Dict]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, timestamp, title, messages_json, sentiment_label, sentiment_score, sentiment_direction
            FROM conversations
            WHERE id = ?
        """, (conversation_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
        
        return {
            'id': row[0],
            'timestamp': row[1],
            'title': row[2],
            'messages': json.loads(row[3]),
            'sentiment': {
                'label': row[4],
                'score': row[5],
                'emotional_direction': row[6]
            } if row[4] else None
        }
    
    def delete_conversation(self, conversation_id: int) -> bool:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM conversations WHERE id = ?", (conversation_id,))
        
        deleted = cursor.rowcount > 0
        conn.commit()
        conn.close()
        
        return deleted
