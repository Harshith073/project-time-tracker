# TimeTracker

A comprehensive time-tracking tool for developers and freelancers to log hours spent on various tasks and projects. Track your productivity, analyze your work patterns, and optimize your workflow with detailed reports and visualizations.

## Features

- **Timer Management**: Start, stop, pause, and resume timers for tasks
- **Project Organization**: Organize time entries by projects
- **Category Tagging**: Tag entries with categories (Development, Meeting, Testing, etc.)
- **Daily/Weekly/Monthly Summaries**: Get comprehensive time breakdowns
- **Data Visualization**: Beautiful charts showing productivity insights
- **Export Functionality**: Export data to CSV or JSON formats
- **Offline Storage**: All data stored locally in SQLite database
- **No Dependencies on Cloud**: Fully offline, privacy-focused solution
- **Detailed Reports**: Generate reports for billing and analysis

## Installation

### Requirements

- Python 3.7 or higher
- pip (Python package installer)

### Setup

1. Clone or download this repository:
```bash
git clone <repository-url>
cd project-time-tracker
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Make the script executable (optional, for Unix-like systems):
```bash
chmod +x main.py
```

## Usage

### Basic Commands

#### Start Tracking a Task

```bash
python main.py start "Fix bug #123" --project "My Project" --category Development
```

#### Stop the Current Timer

```bash
python main.py stop
```

#### Pause/Resume Timer

```bash
python main.py pause
python main.py resume
```

#### Check Timer Status

```bash
python main.py status
```

### Viewing Summaries

#### Daily Summary

```bash
# Text summary
python main.py summary today

# With chart
python main.py summary today --chart
```

#### Weekly Summary

```bash
# Text summary
python main.py summary week

# With chart
python main.py summary week --chart
```

#### Monthly Summary

```bash
# Text summary
python main.py summary month

# With chart
python main.py summary month --chart
```

### Project Management

#### List Projects

```bash
python main.py projects list
```

#### Add a Project

```bash
python main.py projects add "New Project" --description "Project description"
```

### Category Management

#### List Categories

```bash
python main.py categories list
```

#### Add a Category

```bash
python main.py categories add "Bug Fixing" --color "#e74c3c"
```

Default categories are automatically created:
- Development (#3498db)
- Meeting (#e74c3c)
- Planning (#9b59b6)
- Testing (#2ecc71)
- Documentation (#f39c12)
- Research (#1abc9c)
- Break (#95a5a6)
- Other (#34495e)

### Listing Entries

#### View Recent Entries

```bash
# Last 7 days
python main.py list

# Last 30 days
python main.py list --days 30

# Filter by project
python main.py list --project "My Project"

# Filter by category
python main.py list --category Development

# Limit results
python main.py list --limit 10
```

### Exporting Data

#### Export to CSV

```bash
# Last 30 days
python main.py export csv --output report.csv

# Last 90 days
python main.py export csv --output report.csv --days 90

# Filter by project
python main.py export csv --output report.csv --project "My Project"
```

#### Export to JSON

```bash
python main.py export json --output data.json --days 30
```

### Generating Reports

#### Project Report

```bash
# Basic project report
python main.py report project --project "My Project"

# With chart
python main.py report project --project "My Project" --chart

# With date range
python main.py report project --project "My Project" --start 2025-01-01 --end 2025-01-31
```

### Productivity Visualizations

```bash
# Create comprehensive productivity overview (last 30 days)
python main.py visualize

# Customize time period and output
python main.py visualize --days 90 --output my_productivity.png
```

### Deleting Entries

```bash
python main.py delete <entry_id>
```

## Example Workflow

Here's a typical daily workflow:

```bash
# Morning - Start work on a feature
python main.py start "Implement user authentication" --project "Web App" --category Development

# Check status
python main.py status

# Take a break
python main.py pause

# Resume work
python main.py resume

# Stop for lunch
python main.py stop

# Afternoon - Start a meeting
python main.py start "Sprint planning meeting" --project "Web App" --category Meeting

# After meeting
python main.py stop

# Continue development
python main.py start "Write unit tests" --project "Web App" --category Testing

# End of day
python main.py stop

# View today's summary
python main.py summary today --chart
```

## Data Storage

All data is stored locally in a SQLite database file named `timetracker.db` in the same directory as the script. This file contains:

- **projects**: All your projects
- **categories**: Task categories
- **time_entries**: Individual time tracking entries
- **active_timer**: Current running timer state

The database is created automatically on first run.

## Charts and Visualizations

TimeTracker generates beautiful, informative charts:

- **Daily Charts**: Pie charts showing time distribution by project and category
- **Weekly Charts**: Bar charts showing daily trends plus project/category breakdowns
- **Monthly Charts**: Weekly trends and comprehensive project analysis
- **Project Charts**: Detailed breakdown of time spent on specific projects
- **Productivity Overview**: Comprehensive multi-chart dashboard with trends and statistics

All charts are saved as high-resolution PNG files (300 DPI).

## Use Cases

### 1. Freelancers & Consultants
- Track billable hours per project
- Generate reports for client invoicing
- Analyze time spent on different types of work

### 2. Developers
- Monitor time spent on different features
- Track debugging vs development time
- Identify productivity patterns

### 3. Remote Workers
- Demonstrate work hours to employers
- Self-accountability for time management
- Identify distractions and optimize workflow

### 4. Project Managers
- Track team member contributions (individual use)
- Analyze project time allocations
- Better estimate future projects

## Tips for Effective Time Tracking

1. **Be Specific**: Use descriptive task names (e.g., "Fix login bug" vs "Bug fix")
2. **Use Projects**: Group related work for better insights
3. **Tag Appropriately**: Use categories consistently for accurate reports
4. **Review Regularly**: Check daily/weekly summaries to stay on track
5. **Export Often**: Keep backup exports of your data
6. **Visualize**: Use charts to identify patterns and optimize your workflow

## File Structure

```
project-time-tracker/
├── main.py                 # Entry point
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── timetracker/           # Main package
│   ├── __init__.py
│   ├── database.py        # SQLite database operations
│   ├── timer.py           # Timer functionality
│   ├── reports.py         # Report generation
│   ├── visualize.py       # Chart creation
│   └── cli.py             # Command-line interface
└── timetracker.db         # SQLite database (created on first run)
```

## Troubleshooting

### Database Issues

If you encounter database errors, you can reset the database:

```bash
rm timetracker.db
python main.py projects list  # This will recreate the database
```

### Chart Generation Issues

If charts fail to generate:
1. Ensure matplotlib is installed: `pip install matplotlib`
2. Check that you have write permissions in the current directory
3. For server environments, matplotlib uses the 'Agg' backend (non-interactive)

### Timer Already Running Error

If you get "Timer already running" but nothing shows in status:

```bash
# Check status
python main.py status

# If needed, you can stop the ghost timer by accessing the database directly
# or delete and recreate the database (see Database Issues above)
```

## Privacy & Security

- All data is stored locally on your machine
- No cloud services or external APIs used
- No telemetry or tracking
- Your data never leaves your computer
- Database file can be encrypted using OS-level encryption

## Contributing

This is a standalone tool designed for personal use. Feel free to modify and extend it for your needs.

## License

This project is open source and available for personal and commercial use.

## Future Enhancements

Potential features for future versions:

- [ ] Web-based dashboard
- [ ] Team collaboration features
- [ ] Integration with project management tools
- [ ] Mobile app companion
- [ ] Advanced analytics and AI-powered insights
- [ ] Pomodoro timer integration
- [ ] Automated backup to cloud (optional)
- [ ] Multiple currency support for billing
- [ ] Invoice generation

## Support

For issues, questions, or suggestions, please open an issue in the repository or refer to the built-in help:

```bash
python main.py --help
python main.py <command> --help
```

---

**Happy Tracking!** Track your time, optimize your workflow, and achieve more.
