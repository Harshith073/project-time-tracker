#!/bin/bash

# TimeTracker Demo Script
# This script demonstrates the main features of TimeTracker

echo "=================================================="
echo "  TimeTracker - Demo Walkthrough"
echo "=================================================="
echo ""

# Clean up any existing demo database
if [ -f "timetracker.db" ]; then
    echo "Cleaning up existing database..."
    rm timetracker.db
    echo ""
fi

# 1. Add projects
echo "1. Creating projects..."
python main.py projects add "Demo Project" --description "A demonstration project"
python main.py projects add "Client Work" --description "Client deliverables"
echo ""

# 2. List projects
echo "2. Listing all projects..."
python main.py projects list
echo ""

# 3. List categories
echo "3. Available categories..."
python main.py categories list
echo ""

# 4. Start and stop a timer
echo "4. Simulating work session #1..."
echo "   Starting timer for 'Implement feature A'..."
python main.py start "Implement feature A" --project "Demo Project" --category Development
sleep 3
echo "   Stopping timer..."
python main.py stop
echo ""

# 5. Another work session
echo "5. Simulating work session #2..."
echo "   Starting timer for 'Write documentation'..."
python main.py start "Write documentation" --project "Demo Project" --category Documentation
sleep 2
echo "   Pausing timer..."
python main.py pause
sleep 1
echo "   Resuming timer..."
python main.py resume
sleep 2
echo "   Stopping timer..."
python main.py stop
echo ""

# 6. More sessions
echo "6. Adding more work sessions..."
python main.py start "Client meeting" --project "Client Work" --category Meeting
sleep 2
python main.py stop

python main.py start "Write unit tests" --project "Demo Project" --category Testing
sleep 3
python main.py stop

python main.py start "Code review" --project "Client Work" --category Development
sleep 2
python main.py stop
echo ""

# 7. List entries
echo "7. Listing all time entries..."
python main.py list
echo ""

# 8. Show daily summary
echo "8. Daily summary..."
python main.py summary today
echo ""

# 9. Generate charts
echo "9. Generating visualizations..."
python main.py summary today --chart
python main.py visualize --days 1
echo ""

# 10. Export data
echo "10. Exporting data..."
python main.py export csv --output demo_report.csv --days 1
python main.py export json --output demo_data.json --days 1
echo ""

# 11. Project report
echo "11. Project-specific report..."
python main.py report project --project "Demo Project" --chart
echo ""

echo "=================================================="
echo "  Demo Complete!"
echo "=================================================="
echo ""
echo "Generated files:"
ls -lh *.png *.csv *.json 2>/dev/null
echo ""
echo "Database: timetracker.db"
echo ""
echo "Try exploring more features with: python main.py --help"
