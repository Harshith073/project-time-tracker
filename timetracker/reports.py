"""
Reports module for TimeTracker.
Generates summaries, statistics, and exports.
"""

import csv
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from collections import defaultdict
from .database import Database


class Reports:
    """Generates reports and statistics from time tracking data."""

    def __init__(self, db: Database):
        """Initialize reports with database connection."""
        self.db = db

    def daily_summary(self, date: Optional[datetime] = None) -> Dict[str, Any]:
        """
        Generate daily summary for a specific date.

        Args:
            date: Date for the summary (defaults to today)

        Returns:
            Dictionary containing daily summary data
        """
        if date is None:
            date = datetime.now()

        start_of_day = date.replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_day = date.replace(hour=23, minute=59, second=59, microsecond=999999)

        entries = self.db.get_entries(
            start_date=start_of_day.isoformat(),
            end_date=end_of_day.isoformat()
        )

        total_duration = sum(entry['duration'] for entry in entries if entry['duration'])

        # Group by project
        by_project = defaultdict(int)
        for entry in entries:
            if entry['duration']:
                project = entry.get('project_name') or 'No Project'
                by_project[project] += entry['duration']

        # Group by category
        by_category = defaultdict(int)
        for entry in entries:
            if entry['duration']:
                category = entry.get('category_name') or 'No Category'
                by_category[category] += entry['duration']

        return {
            'date': date.strftime('%Y-%m-%d'),
            'total_entries': len(entries),
            'total_duration': total_duration,
            'total_duration_formatted': self._format_duration(total_duration),
            'by_project': dict(by_project),
            'by_category': dict(by_category),
            'entries': entries
        }

    def weekly_summary(self, date: Optional[datetime] = None) -> Dict[str, Any]:
        """
        Generate weekly summary for the week containing the given date.

        Args:
            date: Date within the week (defaults to today)

        Returns:
            Dictionary containing weekly summary data
        """
        if date is None:
            date = datetime.now()

        # Get start of week (Monday)
        start_of_week = date - timedelta(days=date.weekday())
        start_of_week = start_of_week.replace(hour=0, minute=0, second=0, microsecond=0)

        # Get end of week (Sunday)
        end_of_week = start_of_week + timedelta(days=6, hours=23, minutes=59, seconds=59)

        entries = self.db.get_entries(
            start_date=start_of_week.isoformat(),
            end_date=end_of_week.isoformat()
        )

        total_duration = sum(entry['duration'] for entry in entries if entry['duration'])

        # Group by day
        by_day = defaultdict(int)
        for entry in entries:
            if entry['duration']:
                day = datetime.fromisoformat(entry['start_time']).strftime('%A')
                by_day[day] += entry['duration']

        # Group by project
        by_project = defaultdict(int)
        for entry in entries:
            if entry['duration']:
                project = entry.get('project_name') or 'No Project'
                by_project[project] += entry['duration']

        # Group by category
        by_category = defaultdict(int)
        for entry in entries:
            if entry['duration']:
                category = entry.get('category_name') or 'No Category'
                by_category[category] += entry['duration']

        return {
            'week_start': start_of_week.strftime('%Y-%m-%d'),
            'week_end': end_of_week.strftime('%Y-%m-%d'),
            'total_entries': len(entries),
            'total_duration': total_duration,
            'total_duration_formatted': self._format_duration(total_duration),
            'by_day': dict(by_day),
            'by_project': dict(by_project),
            'by_category': dict(by_category),
            'entries': entries
        }

    def monthly_summary(self, year: Optional[int] = None,
                        month: Optional[int] = None) -> Dict[str, Any]:
        """
        Generate monthly summary.

        Args:
            year: Year (defaults to current year)
            month: Month (defaults to current month)

        Returns:
            Dictionary containing monthly summary data
        """
        now = datetime.now()
        if year is None:
            year = now.year
        if month is None:
            month = now.month

        start_of_month = datetime(year, month, 1)

        # Get last day of month
        if month == 12:
            end_of_month = datetime(year + 1, 1, 1) - timedelta(seconds=1)
        else:
            end_of_month = datetime(year, month + 1, 1) - timedelta(seconds=1)

        entries = self.db.get_entries(
            start_date=start_of_month.isoformat(),
            end_date=end_of_month.isoformat()
        )

        total_duration = sum(entry['duration'] for entry in entries if entry['duration'])

        # Group by week
        by_week = defaultdict(int)
        for entry in entries:
            if entry['duration']:
                entry_date = datetime.fromisoformat(entry['start_time'])
                week_num = entry_date.isocalendar()[1]
                by_week[f"Week {week_num}"] += entry['duration']

        # Group by project
        by_project = defaultdict(int)
        for entry in entries:
            if entry['duration']:
                project = entry.get('project_name') or 'No Project'
                by_project[project] += entry['duration']

        # Group by category
        by_category = defaultdict(int)
        for entry in entries:
            if entry['duration']:
                category = entry.get('category_name') or 'No Category'
                by_category[category] += entry['duration']

        return {
            'month': start_of_month.strftime('%B %Y'),
            'total_entries': len(entries),
            'total_duration': total_duration,
            'total_duration_formatted': self._format_duration(total_duration),
            'by_week': dict(by_week),
            'by_project': dict(by_project),
            'by_category': dict(by_category),
            'entries': entries
        }

    def project_summary(self, project_name: str,
                        start_date: Optional[datetime] = None,
                        end_date: Optional[datetime] = None) -> Dict[str, Any]:
        """
        Generate summary for a specific project.

        Args:
            project_name: Name of the project
            start_date: Start date for filtering (optional)
            end_date: End date for filtering (optional)

        Returns:
            Dictionary containing project summary data
        """
        project = self.db.get_project_by_name(project_name)
        if not project:
            raise ValueError(f"Project '{project_name}' not found")

        start_date_str = start_date.isoformat() if start_date else None
        end_date_str = end_date.isoformat() if end_date else None

        entries = self.db.get_entries(
            project_id=project['id'],
            start_date=start_date_str,
            end_date=end_date_str
        )

        total_duration = sum(entry['duration'] for entry in entries if entry['duration'])

        # Group by category
        by_category = defaultdict(int)
        for entry in entries:
            if entry['duration']:
                category = entry.get('category_name') or 'No Category'
                by_category[category] += entry['duration']

        return {
            'project_name': project_name,
            'project_description': project.get('description', ''),
            'total_entries': len(entries),
            'total_duration': total_duration,
            'total_duration_formatted': self._format_duration(total_duration),
            'by_category': dict(by_category),
            'entries': entries
        }

    def export_csv(self, filename: str, entries: List[Dict[str, Any]]) -> str:
        """
        Export time entries to CSV file.

        Args:
            filename: Output filename
            entries: List of time entries to export

        Returns:
            Path to the exported file
        """
        if not filename.endswith('.csv'):
            filename += '.csv'

        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = [
                'id', 'task_description', 'project_name', 'category_name',
                'start_time', 'end_time', 'duration', 'duration_formatted', 'notes'
            ]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

            writer.writeheader()
            for entry in entries:
                row = {
                    'id': entry.get('id', ''),
                    'task_description': entry.get('task_description', ''),
                    'project_name': entry.get('project_name', ''),
                    'category_name': entry.get('category_name', ''),
                    'start_time': entry.get('start_time', ''),
                    'end_time': entry.get('end_time', ''),
                    'duration': entry.get('duration', ''),
                    'duration_formatted': entry.get('duration_formatted', ''),
                    'notes': entry.get('notes', '')
                }
                writer.writerow(row)

        return filename

    def export_json(self, filename: str, data: Dict[str, Any]) -> str:
        """
        Export data to JSON file.

        Args:
            filename: Output filename
            data: Data to export

        Returns:
            Path to the exported file
        """
        if not filename.endswith('.json'):
            filename += '.json'

        with open(filename, 'w', encoding='utf-8') as jsonfile:
            json.dump(data, jsonfile, indent=2, ensure_ascii=False)

        return filename

    @staticmethod
    def _format_duration(seconds: int) -> str:
        """Format duration in seconds to human-readable format."""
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
