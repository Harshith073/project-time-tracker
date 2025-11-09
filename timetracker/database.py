"""
Database module for TimeTracker.
Handles SQLite database operations and schema management.
"""

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any


class Database:
    """Manages SQLite database operations for time tracking."""

    def __init__(self, db_path: str = "timetracker.db"):
        """Initialize database connection."""
        self.db_path = db_path
        self.conn: Optional[sqlite3.Connection] = None
        self.cursor: Optional[sqlite3.Cursor] = None

    def connect(self):
        """Establish database connection."""
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()

    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()

    def init_db(self):
        """Initialize database schema."""
        self.connect()

        # Create projects table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active INTEGER DEFAULT 1
            )
        """)

        # Create categories table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                color TEXT DEFAULT '#3498db',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Create time_entries table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS time_entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER,
                category_id INTEGER,
                task_description TEXT NOT NULL,
                start_time TIMESTAMP NOT NULL,
                end_time TIMESTAMP,
                duration INTEGER,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (project_id) REFERENCES projects(id),
                FOREIGN KEY (category_id) REFERENCES categories(id)
            )
        """)

        # Create active_timer table (for tracking current running timer)
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS active_timer (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                entry_id INTEGER,
                is_running INTEGER DEFAULT 0,
                paused_at TIMESTAMP,
                total_paused_duration INTEGER DEFAULT 0,
                FOREIGN KEY (entry_id) REFERENCES time_entries(id)
            )
        """)

        # Create indexes for better performance
        self.cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_time_entries_start_time
            ON time_entries(start_time)
        """)

        self.cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_time_entries_project
            ON time_entries(project_id)
        """)

        self.conn.commit()

        # Insert default categories if none exist
        self.cursor.execute("SELECT COUNT(*) FROM categories")
        if self.cursor.fetchone()[0] == 0:
            default_categories = [
                ("Development", "#3498db"),
                ("Meeting", "#e74c3c"),
                ("Planning", "#9b59b6"),
                ("Testing", "#2ecc71"),
                ("Documentation", "#f39c12"),
                ("Research", "#1abc9c"),
                ("Break", "#95a5a6"),
                ("Other", "#34495e")
            ]
            self.cursor.executemany(
                "INSERT INTO categories (name, color) VALUES (?, ?)",
                default_categories
            )
            self.conn.commit()

    # Project operations
    def add_project(self, name: str, description: str = "") -> int:
        """Add a new project."""
        self.cursor.execute(
            "INSERT INTO projects (name, description) VALUES (?, ?)",
            (name, description)
        )
        self.conn.commit()
        return self.cursor.lastrowid

    def get_projects(self, active_only: bool = True) -> List[Dict[str, Any]]:
        """Get all projects."""
        query = "SELECT * FROM projects"
        if active_only:
            query += " WHERE is_active = 1"
        query += " ORDER BY created_at DESC"

        self.cursor.execute(query)
        return [dict(row) for row in self.cursor.fetchall()]

    def get_project(self, project_id: int) -> Optional[Dict[str, Any]]:
        """Get a specific project by ID."""
        self.cursor.execute("SELECT * FROM projects WHERE id = ?", (project_id,))
        row = self.cursor.fetchone()
        return dict(row) if row else None

    def get_project_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        """Get a specific project by name."""
        self.cursor.execute("SELECT * FROM projects WHERE name = ?", (name,))
        row = self.cursor.fetchone()
        return dict(row) if row else None

    # Category operations
    def add_category(self, name: str, color: str = "#3498db") -> int:
        """Add a new category."""
        self.cursor.execute(
            "INSERT INTO categories (name, color) VALUES (?, ?)",
            (name, color)
        )
        self.conn.commit()
        return self.cursor.lastrowid

    def get_categories(self) -> List[Dict[str, Any]]:
        """Get all categories."""
        self.cursor.execute("SELECT * FROM categories ORDER BY name")
        return [dict(row) for row in self.cursor.fetchall()]

    def get_category(self, category_id: int) -> Optional[Dict[str, Any]]:
        """Get a specific category by ID."""
        self.cursor.execute("SELECT * FROM categories WHERE id = ?", (category_id,))
        row = self.cursor.fetchone()
        return dict(row) if row else None

    def get_category_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        """Get a specific category by name."""
        self.cursor.execute("SELECT * FROM categories WHERE name = ?", (name,))
        row = self.cursor.fetchone()
        return dict(row) if row else None

    # Time entry operations
    def start_entry(self, task_description: str, project_id: Optional[int] = None,
                    category_id: Optional[int] = None, notes: str = "") -> int:
        """Start a new time entry."""
        start_time = datetime.now().isoformat()

        self.cursor.execute("""
            INSERT INTO time_entries
            (project_id, category_id, task_description, start_time, notes)
            VALUES (?, ?, ?, ?, ?)
        """, (project_id, category_id, task_description, start_time, notes))

        entry_id = self.cursor.lastrowid

        # Update active_timer
        self.cursor.execute("""
            INSERT OR REPLACE INTO active_timer (id, entry_id, is_running, total_paused_duration)
            VALUES (1, ?, 1, 0)
        """, (entry_id,))

        self.conn.commit()
        return entry_id

    def stop_entry(self, entry_id: int) -> bool:
        """Stop a time entry."""
        end_time = datetime.now().isoformat()

        # Get the entry
        self.cursor.execute(
            "SELECT start_time FROM time_entries WHERE id = ?",
            (entry_id,)
        )
        row = self.cursor.fetchone()
        if not row:
            return False

        start_time = datetime.fromisoformat(row['start_time'])
        end_time_dt = datetime.fromisoformat(end_time)

        # Get total paused duration
        self.cursor.execute(
            "SELECT total_paused_duration FROM active_timer WHERE entry_id = ?",
            (entry_id,)
        )
        timer_row = self.cursor.fetchone()
        paused_duration = timer_row['total_paused_duration'] if timer_row else 0

        # Calculate duration in seconds
        duration = int((end_time_dt - start_time).total_seconds()) - paused_duration

        # Update the entry
        self.cursor.execute("""
            UPDATE time_entries
            SET end_time = ?, duration = ?
            WHERE id = ?
        """, (end_time, duration, entry_id))

        # Clear active timer
        self.cursor.execute("DELETE FROM active_timer WHERE entry_id = ?", (entry_id,))

        self.conn.commit()
        return True

    def pause_entry(self, entry_id: int) -> bool:
        """Pause a running time entry."""
        paused_at = datetime.now().isoformat()

        self.cursor.execute("""
            UPDATE active_timer
            SET is_running = 0, paused_at = ?
            WHERE entry_id = ? AND is_running = 1
        """, (paused_at, entry_id))

        self.conn.commit()
        return self.cursor.rowcount > 0

    def resume_entry(self, entry_id: int) -> bool:
        """Resume a paused time entry."""
        # Get paused_at time
        self.cursor.execute(
            "SELECT paused_at, total_paused_duration FROM active_timer WHERE entry_id = ?",
            (entry_id,)
        )
        row = self.cursor.fetchone()
        if not row or not row['paused_at']:
            return False

        paused_at = datetime.fromisoformat(row['paused_at'])
        current_paused = row['total_paused_duration']

        # Calculate pause duration
        pause_duration = int((datetime.now() - paused_at).total_seconds())
        total_paused = current_paused + pause_duration

        # Resume timer
        self.cursor.execute("""
            UPDATE active_timer
            SET is_running = 1, paused_at = NULL, total_paused_duration = ?
            WHERE entry_id = ?
        """, (total_paused, entry_id))

        self.conn.commit()
        return True

    def get_active_entry(self) -> Optional[Dict[str, Any]]:
        """Get the currently active time entry."""
        self.cursor.execute("""
            SELECT e.*, t.is_running, t.paused_at, t.total_paused_duration,
                   p.name as project_name, c.name as category_name
            FROM active_timer t
            JOIN time_entries e ON t.entry_id = e.id
            LEFT JOIN projects p ON e.project_id = p.id
            LEFT JOIN categories c ON e.category_id = c.id
            WHERE t.id = 1
        """)
        row = self.cursor.fetchone()
        return dict(row) if row else None

    def get_entries(self, start_date: Optional[str] = None,
                    end_date: Optional[str] = None,
                    project_id: Optional[int] = None,
                    category_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """Get time entries with optional filters."""
        query = """
            SELECT e.*, p.name as project_name, c.name as category_name, c.color
            FROM time_entries e
            LEFT JOIN projects p ON e.project_id = p.id
            LEFT JOIN categories c ON e.category_id = c.id
            WHERE e.end_time IS NOT NULL
        """
        params = []

        if start_date:
            query += " AND e.start_time >= ?"
            params.append(start_date)

        if end_date:
            query += " AND e.start_time <= ?"
            params.append(end_date)

        if project_id:
            query += " AND e.project_id = ?"
            params.append(project_id)

        if category_id:
            query += " AND e.category_id = ?"
            params.append(category_id)

        query += " ORDER BY e.start_time DESC"

        self.cursor.execute(query, params)
        return [dict(row) for row in self.cursor.fetchall()]

    def delete_entry(self, entry_id: int) -> bool:
        """Delete a time entry."""
        self.cursor.execute("DELETE FROM time_entries WHERE id = ?", (entry_id,))
        self.conn.commit()
        return self.cursor.rowcount > 0
