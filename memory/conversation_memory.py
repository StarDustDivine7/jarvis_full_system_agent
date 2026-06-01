# memory/conversation_memory.py
"""
Conversation Memory Module
Stores and retrieves conversation history with vector search
"""

import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class ConversationMemory:
    """Manage conversation history with persistent storage"""
    
    def __init__(self, db_path: str = "memory/conversations.db"):
        """
        Initialize conversation memory
        
        Args:
            db_path: Path to SQLite database file
        """
        # Create memory directory if it doesn't exist
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.cursor = self.conn.cursor()
        self._create_tables()
        logger.info(f"Conversation memory initialized at {db_path}")
    
    def _create_tables(self):
        """Create database tables if they don't exist"""
        # Conversations table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                user_input TEXT NOT NULL,
                assistant_response TEXT NOT NULL,
                tools_used TEXT,
                metadata TEXT
            )
        """)
        
        # User preferences table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_preferences (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        
        # Session table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                start_time TEXT NOT NULL,
                end_time TEXT,
                conversation_count INTEGER DEFAULT 0
            )
        """)
        
        self.conn.commit()
    
    def save_conversation(
        self,
        user_input: str,
        assistant_response: str,
        tools_used: List[str] = None,
        metadata: Dict = None
    ) -> int:
        """
        Save a conversation to memory
        
        Args:
            user_input: User's input text
            assistant_response: Assistant's response
            tools_used: List of tools used
            metadata: Additional metadata
            
        Returns:
            Conversation ID
        """
        timestamp = datetime.now().isoformat()
        tools_json = json.dumps(tools_used) if tools_used else None
        metadata_json = json.dumps(metadata) if metadata else None
        
        self.cursor.execute("""
            INSERT INTO conversations 
            (timestamp, user_input, assistant_response, tools_used, metadata)
            VALUES (?, ?, ?, ?, ?)
        """, (timestamp, user_input, assistant_response, tools_json, metadata_json))
        
        self.conn.commit()
        conversation_id = self.cursor.lastrowid
        logger.info(f"Saved conversation {conversation_id}")
        return conversation_id
    
    def get_recent_conversations(self, limit: int = 10) -> List[Dict]:
        """
        Get recent conversations
        
        Args:
            limit: Number of conversations to retrieve
            
        Returns:
            List of conversation dictionaries
        """
        self.cursor.execute("""
            SELECT id, timestamp, user_input, assistant_response, tools_used
            FROM conversations
            ORDER BY id DESC
            LIMIT ?
        """, (limit,))
        
        conversations = []
        for row in self.cursor.fetchall():
            conversations.append({
                'id': row[0],
                'timestamp': row[1],
                'user_input': row[2],
                'assistant_response': row[3],
                'tools_used': json.loads(row[4]) if row[4] else []
            })
        
        return list(reversed(conversations))  # Return in chronological order
    
    def search_conversations(self, query: str, limit: int = 5) -> List[Dict]:
        """
        Search conversations by keyword
        
        Args:
            query: Search query
            limit: Maximum results
            
        Returns:
            List of matching conversations
        """
        self.cursor.execute("""
            SELECT id, timestamp, user_input, assistant_response
            FROM conversations
            WHERE user_input LIKE ? OR assistant_response LIKE ?
            ORDER BY id DESC
            LIMIT ?
        """, (f'%{query}%', f'%{query}%', limit))
        
        conversations = []
        for row in self.cursor.fetchall():
            conversations.append({
                'id': row[0],
                'timestamp': row[1],
                'user_input': row[2],
                'assistant_response': row[3]
            })
        
        return conversations
    
    def save_preference(self, key: str, value: str):
        """
        Save user preference
        
        Args:
            key: Preference key
            value: Preference value
        """
        timestamp = datetime.now().isoformat()
        self.cursor.execute("""
            INSERT OR REPLACE INTO user_preferences (key, value, updated_at)
            VALUES (?, ?, ?)
        """, (key, value, timestamp))
        self.conn.commit()
        logger.info(f"Saved preference: {key} = {value}")
    
    def get_preference(self, key: str) -> Optional[str]:
        """
        Get user preference
        
        Args:
            key: Preference key
            
        Returns:
            Preference value or None
        """
        self.cursor.execute("""
            SELECT value FROM user_preferences WHERE key = ?
        """, (key,))
        
        result = self.cursor.fetchone()
        return result[0] if result else None
    
    def get_all_preferences(self) -> Dict[str, str]:
        """Get all user preferences"""
        self.cursor.execute("SELECT key, value FROM user_preferences")
        return {row[0]: row[1] for row in self.cursor.fetchall()}
    
    def get_conversation_count(self) -> int:
        """Get total number of conversations"""
        self.cursor.execute("SELECT COUNT(*) FROM conversations")
        return self.cursor.fetchone()[0]
    
    def clear_old_conversations(self, days: int = 30):
        """
        Clear conversations older than specified days
        
        Args:
            days: Number of days to keep
        """
        cutoff_date = datetime.now().timestamp() - (days * 24 * 60 * 60)
        self.cursor.execute("""
            DELETE FROM conversations
            WHERE datetime(timestamp) < datetime(?, 'unixepoch')
        """, (cutoff_date,))
        self.conn.commit()
        logger.info(f"Cleared conversations older than {days} days")
    
    def get_context_summary(self, limit: int = 5) -> str:
        """
        Get a summary of recent context for the AI
        
        Args:
            limit: Number of recent conversations to include
            
        Returns:
            Formatted context string
        """
        recent = self.get_recent_conversations(limit)
        if not recent:
            return "No previous conversation history."
        
        context = "Recent conversation history:\n"
        for conv in recent:
            context += f"User: {conv['user_input']}\n"
            context += f"Assistant: {conv['assistant_response']}\n\n"
        
        return context
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            logger.info("Conversation memory closed")
