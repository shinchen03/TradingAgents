#!/bin/bash

# Debug Log Viewer Wrapper Script
# This script provides easy access to the debug log viewer

# Set environment variables
export PATH="/home/ec2-user/miniconda3/bin:/usr/local/bin:/usr/bin:/bin:$PATH"
export PYTHONPATH="/home/ec2-user/TradingAgents:$PYTHONPATH"

# Change to the TradingAgents directory
cd /home/ec2-user/TradingAgents

# Function to show usage
show_usage() {
    echo "TradingAgents Debug Log Viewer"
    echo ""
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  -i, --interactive    Run in interactive mode (default)"
    echo "  -f, --file FILE      View specific log file"
    echo "  -n, --max-lines N    Maximum lines to load (default: 1000)"
    echo "  -l, --level LEVEL    Filter by log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)"
    echo "  -s, --search TERM    Search for specific term"
    echo "  -e, --errors         Show only errors and warnings"
    echo "  -p, --performance    Show only performance logs"
    echo "  -d, --decisions      Show only trading decisions"
    echo "  --stats              Show log statistics"
    echo "  -h, --help           Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0                           # Interactive mode"
    echo "  $0 -e                        # Show errors only"
    echo "  $0 -s 'SPY'                  # Search for SPY"
    echo "  $0 -l ERROR                  # Show only ERROR level logs"
    echo "  $0 -p                        # Show performance logs"
    echo "  $0 --stats                   # Show statistics"
}

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "Error: Python3 not found. Please ensure Python is installed."
    exit 1
fi

# Check if rich library is available
if ! python3 -c "import rich" 2>/dev/null; then
    echo "Error: rich library not found. Installing..."
    pip install rich
fi

# Parse arguments
if [ $# -eq 0 ]; then
    # No arguments, run in interactive mode
    python3 debug_log_viewer.py --interactive
else
    # Pass all arguments to the Python script
    python3 debug_log_viewer.py "$@"
fi





