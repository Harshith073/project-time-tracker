"""
Visualization module for TimeTracker.
Generates charts and visual representations of time tracking data.
"""

import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
from typing import Dict, List, Any
from collections import defaultdict


class Visualizer:
    """Creates charts and visualizations from time tracking data."""

    @staticmethod
    def _format_duration_hours(seconds: int) -> float:
        """Convert seconds to hours with 2 decimal places."""
        return round(seconds / 3600, 2)

    def create_daily_chart(self, summary: Dict[str, Any], filename: str = "daily_chart.png"):
        """
        Create a chart showing daily time distribution.

        Args:
            summary: Daily summary data
            filename: Output filename
        """
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        fig.suptitle(f"Daily Summary - {summary['date']}", fontsize=16, fontweight='bold')

        # Chart 1: Time by Project
        projects = summary['by_project']
        if projects:
            project_names = list(projects.keys())
            project_times = [self._format_duration_hours(t) for t in projects.values()]

            colors = plt.cm.Set3(range(len(projects)))
            ax1.pie(project_times, labels=project_names, autopct='%1.1f%%',
                   startangle=90, colors=colors)
            ax1.set_title('Time by Project', fontweight='bold')
        else:
            ax1.text(0.5, 0.5, 'No data', ha='center', va='center', fontsize=14)
            ax1.set_title('Time by Project', fontweight='bold')

        # Chart 2: Time by Category
        categories = summary['by_category']
        if categories:
            category_names = list(categories.keys())
            category_times = [self._format_duration_hours(t) for t in categories.values()]

            colors = plt.cm.Pastel1(range(len(categories)))
            ax2.pie(category_times, labels=category_names, autopct='%1.1f%%',
                   startangle=90, colors=colors)
            ax2.set_title('Time by Category', fontweight='bold')
        else:
            ax2.text(0.5, 0.5, 'No data', ha='center', va='center', fontsize=14)
            ax2.set_title('Time by Category', fontweight='bold')

        # Add total time text
        total = summary['total_duration_formatted']
        fig.text(0.5, 0.02, f"Total Time: {total}", ha='center', fontsize=12,
                fontweight='bold', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

        plt.tight_layout()
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        plt.close()

        return filename

    def create_weekly_chart(self, summary: Dict[str, Any], filename: str = "weekly_chart.png"):
        """
        Create a chart showing weekly time distribution.

        Args:
            summary: Weekly summary data
            filename: Output filename
        """
        fig = plt.figure(figsize=(16, 10))
        gs = fig.add_gridspec(2, 2, hspace=0.3, wspace=0.3)

        title = f"Weekly Summary - {summary['week_start']} to {summary['week_end']}"
        fig.suptitle(title, fontsize=16, fontweight='bold')

        # Chart 1: Time by Day (Bar chart)
        ax1 = fig.add_subplot(gs[0, :])
        days_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        by_day = summary['by_day']

        day_names = []
        day_times = []
        for day in days_order:
            if day in by_day:
                day_names.append(day)
                day_times.append(self._format_duration_hours(by_day[day]))

        if day_names:
            bars = ax1.bar(day_names, day_times, color=plt.cm.viridis(0.6))
            ax1.set_ylabel('Hours', fontweight='bold')
            ax1.set_title('Time by Day of Week', fontweight='bold')
            ax1.grid(axis='y', alpha=0.3)

            # Add value labels on bars
            for bar in bars:
                height = bar.get_height()
                ax1.text(bar.get_x() + bar.get_width()/2., height,
                        f'{height:.1f}h',
                        ha='center', va='bottom', fontsize=9)
        else:
            ax1.text(0.5, 0.5, 'No data', ha='center', va='center',
                    transform=ax1.transAxes, fontsize=14)
            ax1.set_title('Time by Day of Week', fontweight='bold')

        # Chart 2: Time by Project (Pie chart)
        ax2 = fig.add_subplot(gs[1, 0])
        projects = summary['by_project']
        if projects:
            project_names = list(projects.keys())
            project_times = [self._format_duration_hours(t) for t in projects.values()]

            colors = plt.cm.Set3(range(len(projects)))
            ax2.pie(project_times, labels=project_names, autopct='%1.1f%%',
                   startangle=90, colors=colors)
            ax2.set_title('Time by Project', fontweight='bold')
        else:
            ax2.text(0.5, 0.5, 'No data', ha='center', va='center', fontsize=14)
            ax2.set_title('Time by Project', fontweight='bold')

        # Chart 3: Time by Category (Pie chart)
        ax3 = fig.add_subplot(gs[1, 1])
        categories = summary['by_category']
        if categories:
            category_names = list(categories.keys())
            category_times = [self._format_duration_hours(t) for t in categories.values()]

            colors = plt.cm.Pastel1(range(len(categories)))
            ax3.pie(category_times, labels=category_names, autopct='%1.1f%%',
                   startangle=90, colors=colors)
            ax3.set_title('Time by Category', fontweight='bold')
        else:
            ax3.text(0.5, 0.5, 'No data', ha='center', va='center', fontsize=14)
            ax3.set_title('Time by Category', fontweight='bold')

        # Add total time text
        total = summary['total_duration_formatted']
        fig.text(0.5, 0.02, f"Total Time: {total} | Total Entries: {summary['total_entries']}",
                ha='center', fontsize=12, fontweight='bold',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

        plt.savefig(filename, dpi=300, bbox_inches='tight')
        plt.close()

        return filename

    def create_monthly_chart(self, summary: Dict[str, Any], filename: str = "monthly_chart.png"):
        """
        Create a chart showing monthly time distribution.

        Args:
            summary: Monthly summary data
            filename: Output filename
        """
        fig = plt.figure(figsize=(16, 10))
        gs = fig.add_gridspec(2, 2, hspace=0.3, wspace=0.3)

        fig.suptitle(f"Monthly Summary - {summary['month']}", fontsize=16, fontweight='bold')

        # Chart 1: Time by Week (Bar chart)
        ax1 = fig.add_subplot(gs[0, :])
        by_week = summary['by_week']

        if by_week:
            week_names = sorted(by_week.keys())
            week_times = [self._format_duration_hours(by_week[w]) for w in week_names]

            bars = ax1.bar(week_names, week_times, color=plt.cm.viridis(0.6))
            ax1.set_ylabel('Hours', fontweight='bold')
            ax1.set_title('Time by Week', fontweight='bold')
            ax1.grid(axis='y', alpha=0.3)

            # Add value labels on bars
            for bar in bars:
                height = bar.get_height()
                ax1.text(bar.get_x() + bar.get_width()/2., height,
                        f'{height:.1f}h',
                        ha='center', va='bottom', fontsize=9)
        else:
            ax1.text(0.5, 0.5, 'No data', ha='center', va='center',
                    transform=ax1.transAxes, fontsize=14)
            ax1.set_title('Time by Week', fontweight='bold')

        # Chart 2: Time by Project (Horizontal bar chart)
        ax2 = fig.add_subplot(gs[1, 0])
        projects = summary['by_project']
        if projects:
            # Sort by time (descending)
            sorted_projects = sorted(projects.items(), key=lambda x: x[1], reverse=True)
            project_names = [p[0] for p in sorted_projects]
            project_times = [self._format_duration_hours(p[1]) for p in sorted_projects]

            y_pos = range(len(project_names))
            bars = ax2.barh(y_pos, project_times, color=plt.cm.Set3(range(len(projects))))
            ax2.set_yticks(y_pos)
            ax2.set_yticklabels(project_names)
            ax2.set_xlabel('Hours', fontweight='bold')
            ax2.set_title('Time by Project', fontweight='bold')
            ax2.grid(axis='x', alpha=0.3)

            # Add value labels on bars
            for i, bar in enumerate(bars):
                width = bar.get_width()
                ax2.text(width, bar.get_y() + bar.get_height()/2.,
                        f' {width:.1f}h',
                        ha='left', va='center', fontsize=9)
        else:
            ax2.text(0.5, 0.5, 'No data', ha='center', va='center',
                    transform=ax2.transAxes, fontsize=14)
            ax2.set_title('Time by Project', fontweight='bold')

        # Chart 3: Time by Category (Pie chart)
        ax3 = fig.add_subplot(gs[1, 1])
        categories = summary['by_category']
        if categories:
            category_names = list(categories.keys())
            category_times = [self._format_duration_hours(t) for t in categories.values()]

            colors = plt.cm.Pastel1(range(len(categories)))
            ax3.pie(category_times, labels=category_names, autopct='%1.1f%%',
                   startangle=90, colors=colors)
            ax3.set_title('Time by Category', fontweight='bold')
        else:
            ax3.text(0.5, 0.5, 'No data', ha='center', va='center', fontsize=14)
            ax3.set_title('Time by Category', fontweight='bold')

        # Add total time text
        total = summary['total_duration_formatted']
        fig.text(0.5, 0.02, f"Total Time: {total} | Total Entries: {summary['total_entries']}",
                ha='center', fontsize=12, fontweight='bold',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

        plt.savefig(filename, dpi=300, bbox_inches='tight')
        plt.close()

        return filename

    def create_project_chart(self, summary: Dict[str, Any], filename: str = "project_chart.png"):
        """
        Create a chart showing project time distribution.

        Args:
            summary: Project summary data
            filename: Output filename
        """
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

        title = f"Project Summary - {summary['project_name']}"
        fig.suptitle(title, fontsize=16, fontweight='bold')

        # Chart 1: Time by Category (Pie chart)
        categories = summary['by_category']
        if categories:
            category_names = list(categories.keys())
            category_times = [self._format_duration_hours(t) for t in categories.values()]

            colors = plt.cm.Pastel1(range(len(categories)))
            ax1.pie(category_times, labels=category_names, autopct='%1.1f%%',
                   startangle=90, colors=colors)
            ax1.set_title('Time by Category', fontweight='bold')
        else:
            ax1.text(0.5, 0.5, 'No data', ha='center', va='center', fontsize=14)
            ax1.set_title('Time by Category', fontweight='bold')

        # Chart 2: Time by Category (Bar chart)
        if categories:
            sorted_categories = sorted(categories.items(), key=lambda x: x[1], reverse=True)
            cat_names = [c[0] for c in sorted_categories]
            cat_times = [self._format_duration_hours(c[1]) for c in sorted_categories]

            bars = ax2.bar(cat_names, cat_times, color=plt.cm.viridis(0.6))
            ax2.set_ylabel('Hours', fontweight='bold')
            ax2.set_title('Time Distribution', fontweight='bold')
            ax2.grid(axis='y', alpha=0.3)
            ax2.tick_params(axis='x', rotation=45)

            # Add value labels on bars
            for bar in bars:
                height = bar.get_height()
                ax2.text(bar.get_x() + bar.get_width()/2., height,
                        f'{height:.1f}h',
                        ha='center', va='bottom', fontsize=9)
        else:
            ax2.text(0.5, 0.5, 'No data', ha='center', va='center',
                    transform=ax2.transAxes, fontsize=14)
            ax2.set_title('Time Distribution', fontweight='bold')

        # Add total time text
        total = summary['total_duration_formatted']
        fig.text(0.5, 0.02, f"Total Time: {total} | Total Entries: {summary['total_entries']}",
                ha='center', fontsize=12, fontweight='bold',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

        plt.tight_layout()
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        plt.close()

        return filename

    def create_productivity_overview(self, entries: List[Dict[str, Any]],
                                     filename: str = "productivity_overview.png"):
        """
        Create a comprehensive productivity overview chart.

        Args:
            entries: List of time entries
            filename: Output filename
        """
        if not entries:
            # Create empty chart
            fig, ax = plt.subplots(figsize=(12, 8))
            ax.text(0.5, 0.5, 'No data available', ha='center', va='center',
                   fontsize=16, transform=ax.transAxes)
            plt.savefig(filename, dpi=300, bbox_inches='tight')
            plt.close()
            return filename

        fig = plt.figure(figsize=(16, 12))
        gs = fig.add_gridspec(3, 2, hspace=0.3, wspace=0.3)

        fig.suptitle('Productivity Overview', fontsize=18, fontweight='bold')

        # Chart 1: Daily trend (last 7 days)
        ax1 = fig.add_subplot(gs[0, :])
        daily_totals = defaultdict(int)

        for entry in entries:
            if entry['duration']:
                date = datetime.fromisoformat(entry['start_time']).date()
                daily_totals[date] += entry['duration']

        if daily_totals:
            dates = sorted(daily_totals.keys())[-7:]  # Last 7 days
            times = [self._format_duration_hours(daily_totals[d]) for d in dates]
            date_labels = [d.strftime('%m/%d') for d in dates]

            ax1.plot(date_labels, times, marker='o', linewidth=2,
                    markersize=8, color=plt.cm.viridis(0.6))
            ax1.fill_between(range(len(date_labels)), times, alpha=0.3,
                            color=plt.cm.viridis(0.6))
            ax1.set_ylabel('Hours', fontweight='bold')
            ax1.set_title('Daily Time Trend (Last 7 Days)', fontweight='bold')
            ax1.grid(True, alpha=0.3)

            # Add value labels
            for i, (label, time) in enumerate(zip(date_labels, times)):
                ax1.text(i, time, f'{time:.1f}h', ha='center', va='bottom', fontsize=9)
        else:
            ax1.text(0.5, 0.5, 'No data', ha='center', va='center',
                    transform=ax1.transAxes, fontsize=14)
            ax1.set_title('Daily Time Trend', fontweight='bold')

        # Chart 2: Top Projects
        ax2 = fig.add_subplot(gs[1, 0])
        project_totals = defaultdict(int)
        for entry in entries:
            if entry['duration']:
                project = entry.get('project_name') or 'No Project'
                project_totals[project] += entry['duration']

        if project_totals:
            sorted_projects = sorted(project_totals.items(), key=lambda x: x[1], reverse=True)[:5]
            project_names = [p[0] for p in sorted_projects]
            project_times = [self._format_duration_hours(p[1]) for p in sorted_projects]

            y_pos = range(len(project_names))
            bars = ax2.barh(y_pos, project_times, color=plt.cm.Set3(range(len(project_names))))
            ax2.set_yticks(y_pos)
            ax2.set_yticklabels(project_names)
            ax2.set_xlabel('Hours', fontweight='bold')
            ax2.set_title('Top 5 Projects', fontweight='bold')
            ax2.grid(axis='x', alpha=0.3)

            for i, bar in enumerate(bars):
                width = bar.get_width()
                ax2.text(width, bar.get_y() + bar.get_height()/2.,
                        f' {width:.1f}h', ha='left', va='center', fontsize=9)
        else:
            ax2.text(0.5, 0.5, 'No data', ha='center', va='center',
                    transform=ax2.transAxes, fontsize=14)
            ax2.set_title('Top 5 Projects', fontweight='bold')

        # Chart 3: Category Distribution
        ax3 = fig.add_subplot(gs[1, 1])
        category_totals = defaultdict(int)
        for entry in entries:
            if entry['duration']:
                category = entry.get('category_name') or 'No Category'
                category_totals[category] += entry['duration']

        if category_totals:
            category_names = list(category_totals.keys())
            category_times = [self._format_duration_hours(t) for t in category_totals.values()]

            colors = plt.cm.Pastel1(range(len(category_names)))
            ax3.pie(category_times, labels=category_names, autopct='%1.1f%%',
                   startangle=90, colors=colors)
            ax3.set_title('Time by Category', fontweight='bold')
        else:
            ax3.text(0.5, 0.5, 'No data', ha='center', va='center', fontsize=14)
            ax3.set_title('Time by Category', fontweight='bold')

        # Chart 4: Task count by project
        ax4 = fig.add_subplot(gs[2, 0])
        project_counts = defaultdict(int)
        for entry in entries:
            project = entry.get('project_name') or 'No Project'
            project_counts[project] += 1

        if project_counts:
            sorted_counts = sorted(project_counts.items(), key=lambda x: x[1], reverse=True)[:5]
            count_names = [p[0] for p in sorted_counts]
            count_values = [p[1] for p in sorted_counts]

            bars = ax4.bar(count_names, count_values, color=plt.cm.viridis(0.6))
            ax4.set_ylabel('Number of Tasks', fontweight='bold')
            ax4.set_title('Task Count by Project (Top 5)', fontweight='bold')
            ax4.grid(axis='y', alpha=0.3)
            ax4.tick_params(axis='x', rotation=45)

            for bar in bars:
                height = bar.get_height()
                ax4.text(bar.get_x() + bar.get_width()/2., height,
                        f'{int(height)}', ha='center', va='bottom', fontsize=9)
        else:
            ax4.text(0.5, 0.5, 'No data', ha='center', va='center',
                    transform=ax4.transAxes, fontsize=14)
            ax4.set_title('Task Count by Project', fontweight='bold')

        # Chart 5: Statistics summary
        ax5 = fig.add_subplot(gs[2, 1])
        ax5.axis('off')

        total_time = sum(e['duration'] for e in entries if e['duration'])
        total_entries = len(entries)
        unique_projects = len(set(e.get('project_name') for e in entries if e.get('project_name')))
        avg_task_duration = total_time / total_entries if total_entries > 0 else 0

        stats_text = f"""
        STATISTICS SUMMARY

        Total Time Tracked: {self._format_duration_hours(total_time):.2f} hours
        Total Tasks: {total_entries}
        Unique Projects: {unique_projects}
        Average Task Duration: {self._format_duration_hours(avg_task_duration):.2f} hours

        Most Productive Day: {max(daily_totals.items(), key=lambda x: x[1])[0].strftime('%A, %B %d') if daily_totals else 'N/A'}
        """

        ax5.text(0.1, 0.5, stats_text, fontsize=12, verticalalignment='center',
                fontfamily='monospace',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

        plt.savefig(filename, dpi=300, bbox_inches='tight')
        plt.close()

        return filename
