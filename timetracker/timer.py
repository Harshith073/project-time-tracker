"""
Timer module for TimeTracker.
Handles timer operations and time calculations.
"""

from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from .database import Database


class Timer:
    """Manages time tracking operations."""

    def __init__(self, db: Database):
        """Initialize timer with database connection."""
        self.db = db

    def start(self, task_description: str, project_name: Optional[str] = None,
              category_name: Optional[str] = None, notes: str = "") -> Dict[str, Any]:
        """
        Start a new timer.

        Args:
            task_description: Description of the task
            project_name: Name of the project (optional)
            category_name: Name of the category (optional)
            notes: Additional notes (optional)

        Returns:
            Dictionary containing entry information
        """
        # Check if there's already an active timer
        active = self.db.get_active_entry()
        if active:
            raise ValueError(
                f"Timer already running for task: '{active['task_description']}'. "
                "Please stop it first."
            )

        # Get project ID if project name provided
        project_id = None
        if project_name:
            project = self.db.get_project_by_name(project_name)
            if not project:
                raise ValueError(f"Project '{project_name}' not found")
            project_id = project['id']

        # Get category ID if category name provided
        category_id = None
        if category_name:
            category = self.db.get_category_by_name(category_name)
            if not category:
                raise ValueError(f"Category '{category_name}' not found")
            category_id = category['id']

        # Start the entry
        entry_id = self.db.start_entry(
            task_description=task_description,
            project_id=project_id,
            category_id=category_id,
            notes=notes
        )

        return {
            'id': entry_id,
            'task_description': task_description,
            'project_name': project_name,
            'category_name': category_name,
            'start_time': datetime.now().isoformat(),
            'status': 'running'
        }

    def stop(self) -> Dict[str, Any]:
        """
        Stop the currently running timer.

        Returns:
            Dictionary containing the completed entry information
        """
        active = self.db.get_active_entry()
        if not active:
            raise ValueError("No active timer to stop")

        entry_id = active['id']
        self.db.stop_entry(entry_id)

        # Calculate final duration
        start_time = datetime.fromisoformat(active['start_time'])
        duration = int((datetime.now() - start_time).total_seconds()) - active['total_paused_duration']

        return {
            'id': entry_id,
            'task_description': active['task_description'],
            'project_name': active.get('project_name'),
            'category_name': active.get('category_name'),
            'duration': duration,
            'duration_formatted': self._format_duration(duration),
            'status': 'stopped'
        }

    def pause(self) -> Dict[str, Any]:
        """
        Pause the currently running timer.

        Returns:
            Dictionary containing pause information
        """
        active = self.db.get_active_entry()
        if not active:
            raise ValueError("No active timer to pause")

        if not active['is_running']:
            raise ValueError("Timer is already paused")

        entry_id = active['id']
        self.db.pause_entry(entry_id)

        return {
            'id': entry_id,
            'task_description': active['task_description'],
            'status': 'paused'
        }

    def resume(self) -> Dict[str, Any]:
        """
        Resume a paused timer.

        Returns:
            Dictionary containing resume information
        """
        active = self.db.get_active_entry()
        if not active:
            raise ValueError("No timer to resume")

        if active['is_running']:
            raise ValueError("Timer is already running")

        entry_id = active['id']
        self.db.resume_entry(entry_id)

        return {
            'id': entry_id,
            'task_description': active['task_description'],
            'status': 'running'
        }

    def status(self) -> Optional[Dict[str, Any]]:
        """
        Get the status of the current timer.

        Returns:
            Dictionary containing current timer status or None if no active timer
        """
        active = self.db.get_active_entry()
        if not active:
            return None

        start_time = datetime.fromisoformat(active['start_time'])
        elapsed = int((datetime.now() - start_time).total_seconds()) - active['total_paused_duration']

        return {
            'id': active['id'],
            'task_description': active['task_description'],
            'project_name': active.get('project_name'),
            'category_name': active.get('category_name'),
            'start_time': active['start_time'],
            'elapsed': elapsed,
            'elapsed_formatted': self._format_duration(elapsed),
            'is_running': bool(active['is_running']),
            'status': 'running' if active['is_running'] else 'paused'
        }

    def get_entries(self, start_date: Optional[datetime] = None,
                    end_date: Optional[datetime] = None,
                    project_name: Optional[str] = None,
                    category_name: Optional[str] = None) -> list:
        """
        Get time entries with optional filters.

        Args:
            start_date: Filter entries from this date
            end_date: Filter entries until this date
            project_name: Filter by project name
            category_name: Filter by category name

        Returns:
            List of time entry dictionaries
        """
        project_id = None
        if project_name:
            project = self.db.get_project_by_name(project_name)
            if project:
                project_id = project['id']

        category_id = None
        if category_name:
            category = self.db.get_category_by_name(category_name)
            if category:
                category_id = category['id']

        start_date_str = start_date.isoformat() if start_date else None
        end_date_str = end_date.isoformat() if end_date else None

        entries = self.db.get_entries(
            start_date=start_date_str,
            end_date=end_date_str,
            project_id=project_id,
            category_id=category_id
        )

        # Add formatted duration to each entry
        for entry in entries:
            if entry['duration']:
                entry['duration_formatted'] = self._format_duration(entry['duration'])

        return entries

    @staticmethod
    def _format_duration(seconds: int) -> str:
        """
        Format duration in seconds to human-readable format.

        Args:
            seconds: Duration in seconds

        Returns:
            Formatted string (e.g., "2h 30m 15s")
        """
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60

        parts = []
        if hours > 0:
            parts.append(f"{hours}h")
        if minutes > 0:
            parts.append(f"{minutes}m")
        if secs > 0 or not parts:
            parts.append(f"{secs}s")

        return " ".join(parts)

    @staticmethod
    def parse_duration(duration_str: str) -> int:
        """
        Parse duration string to seconds.

        Args:
            duration_str: Duration string (e.g., "2h 30m", "1.5h", "90m")

        Returns:
            Duration in seconds
        """
        total_seconds = 0
        duration_str = duration_str.lower().strip()

        # Handle decimal hours (e.g., "1.5h")
        if 'h' in duration_str and '.' in duration_str:
            try:
                hours = float(duration_str.replace('h', '').strip())
                return int(hours * 3600)
            except ValueError:
                pass

        # Handle space-separated components (e.g., "2h 30m")
        parts = duration_str.split()
        for part in parts:
            if 'h' in part:
                hours = int(part.replace('h', ''))
                total_seconds += hours * 3600
            elif 'm' in part:
                minutes = int(part.replace('m', ''))
                total_seconds += minutes * 60
            elif 's' in part:
                seconds = int(part.replace('s', ''))
                total_seconds += seconds

        return total_seconds
