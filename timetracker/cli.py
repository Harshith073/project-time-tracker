"""
CLI module for TimeTracker.
Provides command-line interface for interacting with the time tracker.
"""

import sys
import argparse
from datetime import datetime, timedelta
from typing import Optional
from .database import Database
from .timer import Timer
from .reports import Reports
from .visualize import Visualizer


class CLI:
    """Command-line interface for TimeTracker."""

    def __init__(self):
        """Initialize CLI."""
        self.db = Database()
        self.db.init_db()
        self.db.connect()
        self.timer = Timer(self.db)
        self.reports = Reports(self.db)
        self.visualizer = Visualizer()

    def __del__(self):
        """Cleanup database connection."""
        if hasattr(self, 'db') and self.db:
            self.db.close()

    def run(self, args=None):
        """Run the CLI with provided arguments."""
        parser = argparse.ArgumentParser(
            description='TimeTracker - A comprehensive time tracking tool',
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Examples:
  # Start tracking a task
  timetracker start "Fix bug #123" --project "My Project" --category Development

  # Stop the current timer
  timetracker stop

  # Pause/resume the current timer
  timetracker pause
  timetracker resume

  # Check timer status
  timetracker status

  # View today's summary
  timetracker summary today

  # Generate weekly report with chart
  timetracker report week --chart

  # Export data to CSV
  timetracker export csv --output report.csv

  # List all projects
  timetracker projects list

  # Add a new project
  timetracker projects add "My New Project" --description "Project description"
            """
        )

        subparsers = parser.add_subparsers(dest='command', help='Available commands')

        # Start command
        start_parser = subparsers.add_parser('start', help='Start a new timer')
        start_parser.add_argument('description', help='Task description')
        start_parser.add_argument('-p', '--project', help='Project name')
        start_parser.add_argument('-c', '--category', help='Category name')
        start_parser.add_argument('-n', '--notes', default='', help='Additional notes')

        # Stop command
        subparsers.add_parser('stop', help='Stop the current timer')

        # Pause command
        subparsers.add_parser('pause', help='Pause the current timer')

        # Resume command
        subparsers.add_parser('resume', help='Resume the paused timer')

        # Status command
        subparsers.add_parser('status', help='Show current timer status')

        # Summary command
        summary_parser = subparsers.add_parser('summary', help='Show time summary')
        summary_parser.add_argument('period', choices=['today', 'week', 'month'],
                                   help='Summary period')
        summary_parser.add_argument('--chart', action='store_true',
                                   help='Generate a chart')

        # Report command
        report_parser = subparsers.add_parser('report', help='Generate detailed report')
        report_parser.add_argument('period', choices=['today', 'week', 'month', 'project'],
                                  help='Report period')
        report_parser.add_argument('-p', '--project', help='Project name (for project report)')
        report_parser.add_argument('--chart', action='store_true', help='Generate a chart')
        report_parser.add_argument('--start', help='Start date (YYYY-MM-DD)')
        report_parser.add_argument('--end', help='End date (YYYY-MM-DD)')

        # List command
        list_parser = subparsers.add_parser('list', help='List time entries')
        list_parser.add_argument('--days', type=int, default=7,
                                help='Number of days to show (default: 7)')
        list_parser.add_argument('-p', '--project', help='Filter by project')
        list_parser.add_argument('-c', '--category', help='Filter by category')
        list_parser.add_argument('--limit', type=int, help='Limit number of entries')

        # Export command
        export_parser = subparsers.add_parser('export', help='Export data')
        export_parser.add_argument('format', choices=['csv', 'json'],
                                  help='Export format')
        export_parser.add_argument('-o', '--output', required=True,
                                  help='Output filename')
        export_parser.add_argument('--days', type=int, default=30,
                                  help='Number of days to export (default: 30)')
        export_parser.add_argument('-p', '--project', help='Filter by project')

        # Projects command
        projects_parser = subparsers.add_parser('projects', help='Manage projects')
        projects_subparsers = projects_parser.add_subparsers(dest='subcommand')

        projects_list_parser = projects_subparsers.add_parser('list', help='List all projects')

        projects_add_parser = projects_subparsers.add_parser('add', help='Add a new project')
        projects_add_parser.add_argument('name', help='Project name')
        projects_add_parser.add_argument('-d', '--description', default='',
                                        help='Project description')

        # Categories command
        categories_parser = subparsers.add_parser('categories', help='Manage categories')
        categories_subparsers = categories_parser.add_subparsers(dest='subcommand')

        categories_subparsers.add_parser('list', help='List all categories')

        categories_add_parser = categories_subparsers.add_parser('add', help='Add a new category')
        categories_add_parser.add_argument('name', help='Category name')
        categories_add_parser.add_argument('-c', '--color', default='#3498db',
                                          help='Category color (hex code)')

        # Delete command
        delete_parser = subparsers.add_parser('delete', help='Delete a time entry')
        delete_parser.add_argument('entry_id', type=int, help='Entry ID to delete')

        # Visualize command
        viz_parser = subparsers.add_parser('visualize', help='Create productivity visualizations')
        viz_parser.add_argument('--days', type=int, default=30,
                               help='Number of days to analyze (default: 30)')
        viz_parser.add_argument('-o', '--output', default='productivity_overview.png',
                               help='Output filename')

        # Parse arguments
        if args is None:
            args = sys.argv[1:]

        if not args:
            parser.print_help()
            return 0

        parsed_args = parser.parse_args(args)

        # Route to appropriate handler
        try:
            if parsed_args.command == 'start':
                self.cmd_start(parsed_args)
            elif parsed_args.command == 'stop':
                self.cmd_stop()
            elif parsed_args.command == 'pause':
                self.cmd_pause()
            elif parsed_args.command == 'resume':
                self.cmd_resume()
            elif parsed_args.command == 'status':
                self.cmd_status()
            elif parsed_args.command == 'summary':
                self.cmd_summary(parsed_args)
            elif parsed_args.command == 'report':
                self.cmd_report(parsed_args)
            elif parsed_args.command == 'list':
                self.cmd_list(parsed_args)
            elif parsed_args.command == 'export':
                self.cmd_export(parsed_args)
            elif parsed_args.command == 'projects':
                self.cmd_projects(parsed_args)
            elif parsed_args.command == 'categories':
                self.cmd_categories(parsed_args)
            elif parsed_args.command == 'delete':
                self.cmd_delete(parsed_args)
            elif parsed_args.command == 'visualize':
                self.cmd_visualize(parsed_args)
            else:
                parser.print_help()
                return 1

            return 0

        except Exception as e:
            print(f"Error: {e}")
            return 1

    def cmd_start(self, args):
        """Handle start command."""
        result = self.timer.start(
            task_description=args.description,
            project_name=args.project,
            category_name=args.category,
            notes=args.notes
        )

        print(f"✓ Timer started for: {result['task_description']}")
        if result['project_name']:
            print(f"  Project: {result['project_name']}")
        if result['category_name']:
            print(f"  Category: {result['category_name']}")
        print(f"  Started at: {datetime.fromisoformat(result['start_time']).strftime('%H:%M:%S')}")

    def cmd_stop(self):
        """Handle stop command."""
        result = self.timer.stop()

        print(f"✓ Timer stopped for: {result['task_description']}")
        if result['project_name']:
            print(f"  Project: {result['project_name']}")
        if result['category_name']:
            print(f"  Category: {result['category_name']}")
        print(f"  Duration: {result['duration_formatted']}")

    def cmd_pause(self):
        """Handle pause command."""
        result = self.timer.pause()
        print(f"⏸ Timer paused for: {result['task_description']}")

    def cmd_resume(self):
        """Handle resume command."""
        result = self.timer.resume()
        print(f"▶ Timer resumed for: {result['task_description']}")

    def cmd_status(self):
        """Handle status command."""
        status = self.timer.status()

        if not status:
            print("No active timer")
            return

        print(f"{'▶' if status['is_running'] else '⏸'} Timer {status['status']}")
        print(f"  Task: {status['task_description']}")
        if status['project_name']:
            print(f"  Project: {status['project_name']}")
        if status['category_name']:
            print(f"  Category: {status['category_name']}")
        print(f"  Started: {datetime.fromisoformat(status['start_time']).strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"  Elapsed: {status['elapsed_formatted']}")

    def cmd_summary(self, args):
        """Handle summary command."""
        if args.period == 'today':
            summary = self.reports.daily_summary()
            self._print_daily_summary(summary)
            if args.chart:
                filename = self.visualizer.create_daily_chart(summary)
                print(f"\n✓ Chart saved to: {filename}")

        elif args.period == 'week':
            summary = self.reports.weekly_summary()
            self._print_weekly_summary(summary)
            if args.chart:
                filename = self.visualizer.create_weekly_chart(summary)
                print(f"\n✓ Chart saved to: {filename}")

        elif args.period == 'month':
            summary = self.reports.monthly_summary()
            self._print_monthly_summary(summary)
            if args.chart:
                filename = self.visualizer.create_monthly_chart(summary)
                print(f"\n✓ Chart saved to: {filename}")

    def cmd_report(self, args):
        """Handle report command."""
        if args.period == 'project':
            if not args.project:
                print("Error: --project required for project report")
                return

            start_date = datetime.fromisoformat(args.start) if args.start else None
            end_date = datetime.fromisoformat(args.end) if args.end else None

            summary = self.reports.project_summary(args.project, start_date, end_date)
            self._print_project_summary(summary)

            if args.chart:
                filename = self.visualizer.create_project_chart(summary)
                print(f"\n✓ Chart saved to: {filename}")
        else:
            # Reuse summary command
            self.cmd_summary(args)

    def cmd_list(self, args):
        """Handle list command."""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=args.days)

        entries = self.timer.get_entries(
            start_date=start_date,
            end_date=end_date,
            project_name=args.project,
            category_name=args.category
        )

        if args.limit:
            entries = entries[:args.limit]

        if not entries:
            print("No entries found")
            return

        print(f"\nTime Entries (last {args.days} days):")
        print("-" * 100)

        for entry in entries:
            start_time = datetime.fromisoformat(entry['start_time'])
            print(f"\n[{entry['id']}] {entry['task_description']}")
            print(f"    Date: {start_time.strftime('%Y-%m-%d %H:%M')}")
            print(f"    Duration: {entry.get('duration_formatted', 'N/A')}")

            if entry.get('project_name'):
                print(f"    Project: {entry['project_name']}")
            if entry.get('category_name'):
                print(f"    Category: {entry['category_name']}")
            if entry.get('notes'):
                print(f"    Notes: {entry['notes']}")

        print(f"\nTotal entries: {len(entries)}")
        total_duration = sum(e['duration'] for e in entries if e['duration'])
        print(f"Total time: {self._format_duration(total_duration)}")

    def cmd_export(self, args):
        """Handle export command."""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=args.days)

        entries = self.timer.get_entries(
            start_date=start_date,
            end_date=end_date,
            project_name=args.project
        )

        if not entries:
            print("No entries to export")
            return

        if args.format == 'csv':
            filename = self.reports.export_csv(args.output, entries)
            print(f"✓ Exported {len(entries)} entries to: {filename}")

        elif args.format == 'json':
            data = {
                'export_date': datetime.now().isoformat(),
                'period_start': start_date.isoformat(),
                'period_end': end_date.isoformat(),
                'total_entries': len(entries),
                'entries': entries
            }
            filename = self.reports.export_json(args.output, data)
            print(f"✓ Exported {len(entries)} entries to: {filename}")

    def cmd_projects(self, args):
        """Handle projects command."""
        if args.subcommand == 'list':
            projects = self.db.get_projects()

            if not projects:
                print("No projects found")
                return

            print("\nProjects:")
            print("-" * 80)
            for project in projects:
                print(f"\n[{project['id']}] {project['name']}")
                if project.get('description'):
                    print(f"    {project['description']}")
                created = datetime.fromisoformat(project['created_at'])
                print(f"    Created: {created.strftime('%Y-%m-%d')}")

        elif args.subcommand == 'add':
            project_id = self.db.add_project(args.name, args.description)
            print(f"✓ Project '{args.name}' added successfully (ID: {project_id})")

    def cmd_categories(self, args):
        """Handle categories command."""
        if args.subcommand == 'list':
            categories = self.db.get_categories()

            if not categories:
                print("No categories found")
                return

            print("\nCategories:")
            print("-" * 80)
            for category in categories:
                print(f"[{category['id']}] {category['name']} ({category['color']})")

        elif args.subcommand == 'add':
            category_id = self.db.add_category(args.name, args.color)
            print(f"✓ Category '{args.name}' added successfully (ID: {category_id})")

    def cmd_delete(self, args):
        """Handle delete command."""
        if self.db.delete_entry(args.entry_id):
            print(f"✓ Entry {args.entry_id} deleted successfully")
        else:
            print(f"Error: Entry {args.entry_id} not found")

    def cmd_visualize(self, args):
        """Handle visualize command."""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=args.days)

        entries = self.timer.get_entries(start_date=start_date, end_date=end_date)

        if not entries:
            print("No entries found for visualization")
            return

        filename = self.visualizer.create_productivity_overview(entries, args.output)
        print(f"✓ Productivity overview saved to: {filename}")
        print(f"  Analyzed {len(entries)} entries from the last {args.days} days")

    def _print_daily_summary(self, summary):
        """Print daily summary."""
        print(f"\n=== Daily Summary - {summary['date']} ===")
        print(f"Total Time: {summary['total_duration_formatted']}")
        print(f"Total Entries: {summary['total_entries']}")

        if summary['by_project']:
            print("\nBy Project:")
            for project, duration in sorted(summary['by_project'].items(),
                                          key=lambda x: x[1], reverse=True):
                print(f"  {project}: {self._format_duration(duration)}")

        if summary['by_category']:
            print("\nBy Category:")
            for category, duration in sorted(summary['by_category'].items(),
                                           key=lambda x: x[1], reverse=True):
                print(f"  {category}: {self._format_duration(duration)}")

    def _print_weekly_summary(self, summary):
        """Print weekly summary."""
        print(f"\n=== Weekly Summary ===")
        print(f"Week: {summary['week_start']} to {summary['week_end']}")
        print(f"Total Time: {summary['total_duration_formatted']}")
        print(f"Total Entries: {summary['total_entries']}")

        if summary['by_day']:
            print("\nBy Day:")
            days_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday',
                         'Friday', 'Saturday', 'Sunday']
            for day in days_order:
                if day in summary['by_day']:
                    print(f"  {day}: {self._format_duration(summary['by_day'][day])}")

        if summary['by_project']:
            print("\nBy Project:")
            for project, duration in sorted(summary['by_project'].items(),
                                          key=lambda x: x[1], reverse=True):
                print(f"  {project}: {self._format_duration(duration)}")

    def _print_monthly_summary(self, summary):
        """Print monthly summary."""
        print(f"\n=== Monthly Summary - {summary['month']} ===")
        print(f"Total Time: {summary['total_duration_formatted']}")
        print(f"Total Entries: {summary['total_entries']}")

        if summary['by_project']:
            print("\nBy Project:")
            for project, duration in sorted(summary['by_project'].items(),
                                          key=lambda x: x[1], reverse=True):
                print(f"  {project}: {self._format_duration(duration)}")

        if summary['by_category']:
            print("\nBy Category:")
            for category, duration in sorted(summary['by_category'].items(),
                                           key=lambda x: x[1], reverse=True):
                print(f"  {category}: {self._format_duration(duration)}")

    def _print_project_summary(self, summary):
        """Print project summary."""
        print(f"\n=== Project Summary: {summary['project_name']} ===")
        if summary.get('project_description'):
            print(f"Description: {summary['project_description']}")
        print(f"Total Time: {summary['total_duration_formatted']}")
        print(f"Total Entries: {summary['total_entries']}")

        if summary['by_category']:
            print("\nBy Category:")
            for category, duration in sorted(summary['by_category'].items(),
                                           key=lambda x: x[1], reverse=True):
                print(f"  {category}: {self._format_duration(duration)}")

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


def main():
    """Main entry point for CLI."""
    cli = CLI()
    sys.exit(cli.run())
