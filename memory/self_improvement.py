"""
Self-Improvement Module
Learns from interactions and improves responses over time
"""

import sqlite3
import logging
import json
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path

logger = logging.getLogger(__name__)


class SelfImprovement:
    """
    Tracks command patterns, success rates, and user feedback
    to improve assistant performance over time.
    """
    
    def __init__(self, db_path: str = "memory/learning.db"):
        """Initialize self-improvement system"""
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_database()
        logger.info(f"Self-improvement system initialized at {db_path}")
    
    def _init_database(self):
        """Create database tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Command patterns table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS command_patterns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                command_text TEXT NOT NULL,
                intent TEXT,
                tool_used TEXT,
                success BOOLEAN,
                execution_time REAL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # User feedback table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                command_id INTEGER,
                feedback_type TEXT,
                feedback_text TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (command_id) REFERENCES command_patterns(id)
            )
        ''')
        
        # Learning insights table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS learning_insights (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                insight_type TEXT,
                insight_data TEXT,
                confidence REAL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Common mistakes table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS common_mistakes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                mistake_pattern TEXT,
                correction TEXT,
                frequency INTEGER DEFAULT 1,
                last_seen DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def log_command(
        self,
        command_text: str,
        intent: Optional[str] = None,
        tool_used: Optional[str] = None,
        success: bool = True,
        execution_time: float = 0.0
    ) -> int:
        """
        Log a command execution.
        
        Returns:
            Command ID
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO command_patterns 
            (command_text, intent, tool_used, success, execution_time)
            VALUES (?, ?, ?, ?, ?)
        ''', (command_text, intent, tool_used, success, execution_time))
        
        command_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return command_id
    
    def log_feedback(
        self,
        command_id: int,
        feedback_type: str,
        feedback_text: Optional[str] = None
    ):
        """
        Log user feedback for a command.
        
        Args:
            command_id: ID of the command
            feedback_type: Type of feedback ('positive', 'negative', 'correction')
            feedback_text: Optional feedback text
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO user_feedback (command_id, feedback_type, feedback_text)
            VALUES (?, ?, ?)
        ''', (command_id, feedback_type, feedback_text))
        
        conn.commit()
        conn.close()
    
    def log_mistake(self, mistake_pattern: str, correction: str):
        """
        Log a common mistake and its correction.
        
        Args:
            mistake_pattern: The mistake pattern
            correction: The correct approach
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Check if mistake already exists
        cursor.execute('''
            SELECT id, frequency FROM common_mistakes 
            WHERE mistake_pattern = ?
        ''', (mistake_pattern,))
        
        result = cursor.fetchone()
        
        if result:
            # Update frequency
            cursor.execute('''
                UPDATE common_mistakes 
                SET frequency = frequency + 1, 
                    last_seen = CURRENT_TIMESTAMP,
                    correction = ?
                WHERE id = ?
            ''', (correction, result[0]))
        else:
            # Insert new mistake
            cursor.execute('''
                INSERT INTO common_mistakes (mistake_pattern, correction)
                VALUES (?, ?)
            ''', (mistake_pattern, correction))
        
        conn.commit()
        conn.close()
    
    def get_command_success_rate(self, tool_name: Optional[str] = None) -> float:
        """
        Get success rate for commands.
        
        Args:
            tool_name: Optional tool name to filter by
            
        Returns:
            Success rate as percentage
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if tool_name:
            cursor.execute('''
                SELECT 
                    SUM(CASE WHEN success THEN 1 ELSE 0 END) * 100.0 / COUNT(*) as success_rate
                FROM command_patterns
                WHERE tool_used = ?
            ''', (tool_name,))
        else:
            cursor.execute('''
                SELECT 
                    SUM(CASE WHEN success THEN 1 ELSE 0 END) * 100.0 / COUNT(*) as success_rate
                FROM command_patterns
            ''')
        
        result = cursor.fetchone()
        conn.close()
        
        return result[0] if result and result[0] else 0.0
    
    def get_most_used_tools(self, limit: int = 10) -> List[Dict]:
        """
        Get most frequently used tools.
        
        Returns:
            List of tools with usage counts
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT tool_used, COUNT(*) as usage_count,
                   SUM(CASE WHEN success THEN 1 ELSE 0 END) * 100.0 / COUNT(*) as success_rate
            FROM command_patterns
            WHERE tool_used IS NOT NULL
            GROUP BY tool_used
            ORDER BY usage_count DESC
            LIMIT ?
        ''', (limit,))
        
        results = cursor.fetchall()
        conn.close()
        
        return [
            {
                'tool': row[0],
                'usage_count': row[1],
                'success_rate': row[2]
            }
            for row in results
        ]
    
    def get_common_mistakes(self, limit: int = 10) -> List[Dict]:
        """
        Get most common mistakes.
        
        Returns:
            List of mistakes with corrections
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT mistake_pattern, correction, frequency, last_seen
            FROM common_mistakes
            ORDER BY frequency DESC
            LIMIT ?
        ''', (limit,))
        
        results = cursor.fetchall()
        conn.close()
        
        return [
            {
                'pattern': row[0],
                'correction': row[1],
                'frequency': row[2],
                'last_seen': row[3]
            }
            for row in results
        ]
    
    def generate_insights(self) -> Dict:
        """
        Generate learning insights from collected data.
        
        Returns:
            Dictionary of insights
        """
        insights = {
            'overall_success_rate': self.get_command_success_rate(),
            'most_used_tools': self.get_most_used_tools(5),
            'common_mistakes': self.get_common_mistakes(5),
            'total_commands': self._get_total_commands(),
            'generated_at': datetime.now().isoformat()
        }
        
        # Store insights
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO learning_insights (insight_type, insight_data, confidence)
            VALUES (?, ?, ?)
        ''', ('performance_summary', json.dumps(insights), 1.0))
        
        conn.commit()
        conn.close()
        
        return insights
    
    def _get_total_commands(self) -> int:
        """Get total number of commands executed"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM command_patterns')
        result = cursor.fetchone()
        conn.close()
        
        return result[0] if result else 0
    
    def get_improvement_suggestions(self) -> List[str]:
        """
        Get suggestions for improvement based on learning data.
        
        Returns:
            List of suggestions
        """
        suggestions = []
        
        # Check success rates
        success_rate = self.get_command_success_rate()
        if success_rate < 80:
            suggestions.append(
                f"Overall success rate is {success_rate:.1f}%. "
                "Consider reviewing failed commands and improving error handling."
            )
        
        # Check for common mistakes
        mistakes = self.get_common_mistakes(3)
        if mistakes:
            suggestions.append(
                f"Found {len(mistakes)} common mistake patterns. "
                "Review and implement corrections."
            )
        
        # Check tool performance
        tools = self.get_most_used_tools(5)
        for tool in tools:
            if tool['success_rate'] < 70:
                suggestions.append(
                    f"Tool '{tool['tool']}' has low success rate ({tool['success_rate']:.1f}%). "
                    "Consider improving its implementation."
                )
        
        return suggestions
    
    def close(self):
        """Cleanup resources"""
        pass  # SQLite connections are closed after each operation
