#!/bin/bash

# Automated Trading Analysis Script
# This script runs deep analysis for different assets at scheduled times

# Set environment variables and activate conda
export PATH="/home/ec2-user/miniconda3/bin:/usr/local/bin:/usr/bin:/bin:$PATH"
export PYTHONPATH="/home/ec2-user/TradingAgents:$PYTHONPATH"

# Initialize conda
source /home/ec2-user/miniconda3/etc/profile.d/conda.sh

# Change to the TradingAgents directory
cd /home/ec2-user/TradingAgents

# Enhanced logging function with debug information
log_message() {
    local level="$1"
    local message="$2"
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S JST')
    echo "[$timestamp] [$level] $message" >> /home/ec2-user/TradingAgents/cron_analysis.log
    
    # Also log to debug logs if debug mode is enabled
    if [ "$DEBUG_MODE" = "true" ]; then
        echo "[$timestamp] [DEBUG] $message" >> /home/ec2-user/TradingAgents/debug_logs/automated_analysis_debug.log
    fi
}

# Debug logging function
debug_log() {
    if [ "$DEBUG_MODE" = "true" ]; then
        log_message "DEBUG" "$1"
    fi
}

# Set debug mode (can be overridden by environment variable)
DEBUG_MODE="${DEBUG_MODE:-false}"

# Create debug log directory if it doesn't exist
mkdir -p /home/ec2-user/TradingAgents/debug_logs

# Function to run analysis with error handling
run_analysis() {
    local ticker="$1"
    local analysis_time="$2"
    
    debug_log "Starting run_analysis function for ticker: $ticker"
    log_message "INFO" "Starting deep analysis for $ticker at $analysis_time"
    
    # Check if Python environment is available
    debug_log "Checking Python environment"
    if ! command -v /home/ec2-user/miniconda3/bin/python &> /dev/null; then
        log_message "ERROR" "Python environment not found at /home/ec2-user/miniconda3/bin/python"
        return 1
    fi
    
    # Check if TradingAgents directory exists
    debug_log "Checking TradingAgents directory"
    if [ ! -d "/home/ec2-user/TradingAgents" ]; then
        log_message "ERROR" "TradingAgents directory not found"
        return 1
    fi
    
    # Create results directory for this ticker
    debug_log "Creating results directory for $ticker"
    mkdir -p "/home/ec2-user/TradingAgents/results/$ticker"
    
    # Log system information for debugging
    debug_log "System information:"
    debug_log "  - Current user: $(whoami)"
    debug_log "  - Current directory: $(pwd)"
    debug_log "  - Python version: $(/home/ec2-user/miniconda3/bin/python --version)"
    debug_log "  - Available disk space: $(df -h /home/ec2-user/TradingAgents | tail -1)"
    
    # Run the analysis command with full python path
    debug_log "Executing analysis command for $ticker"
    log_message "INFO" "Executing analysis command for $ticker"
    
    local start_time=$(date +%s)
    /home/ec2-user/miniconda3/bin/python -m cli.main run \
        --ticker-symbol "$ticker" \
        --analytics-date today \
        --analytics-team all \
        --research-depth deep \
        --llm-provider openai \
        --deep-thinker gpt-5-2025-08-07 \
        --shallow-thinker gpt-5-mini-2025-08-07 \
        --debug \
        --online-tools \
        --max-debate-rounds 5 \
        --max-risk-discuss-rounds 5 \
        >> /home/ec2-user/TradingAgents/cron_analysis.log 2>&1
    
    local exit_code=$?
    local end_time=$(date +%s)
    local duration=$((end_time - start_time))
    
    debug_log "Analysis command completed with exit code: $exit_code, duration: ${duration}s"
    
    if [ $exit_code -eq 0 ]; then
        log_message "SUCCESS" "Successfully completed analysis for $ticker (duration: ${duration}s)"
        
        # Save analysis results to the X posting database
        debug_log "Saving analysis results to database"
        log_message "INFO" "Saving analysis results to X posting database..."
        
        local db_start_time=$(date +%s)
        /home/ec2-user/miniconda3/bin/python /home/ec2-user/TradingAgents/save_analysis_to_db.py "$ticker" >> /home/ec2-user/TradingAgents/cron_analysis.log 2>&1
        local db_exit_code=$?
        local db_end_time=$(date +%s)
        local db_duration=$((db_end_time - db_start_time))
        
        debug_log "Database save completed with exit code: $db_exit_code, duration: ${db_duration}s"
        
        if [ $db_exit_code -eq 0 ]; then
            log_message "SUCCESS" "Successfully saved analysis results to database for X posting (duration: ${db_duration}s)"
        else
            log_message "WARNING" "Failed to save analysis results to database (exit code: $db_exit_code)"
        fi
    else
        log_message "ERROR" "Analysis failed for $ticker (exit code: $exit_code, duration: ${duration}s)"
        
        # Log additional debugging information
        debug_log "Analysis failed. Checking for common issues:"
        debug_log "  - Checking if results directory exists: $(ls -la /home/ec2-user/TradingAgents/results/ 2>/dev/null || echo 'Directory not found')"
        debug_log "  - Checking recent log entries:"
        tail -10 /home/ec2-user/TradingAgents/cron_analysis.log | while read line; do
            debug_log "    $line"
        done
    fi
}

# Main execution with enhanced debugging
debug_log "Starting automated analysis script"
debug_log "Script arguments: $@"
debug_log "Debug mode: $DEBUG_MODE"

# Log system status
debug_log "System status check:"
debug_log "  - Current time: $(date)"
debug_log "  - System load: $(uptime)"
debug_log "  - Memory usage: $(free -h | grep Mem)"
debug_log "  - Disk usage: $(df -h /home/ec2-user/TradingAgents | tail -1)"

# Check which analysis to run based on the argument
debug_log "Processing argument: $1"
case "$1" in
    "SPY")
        debug_log "Running SPY analysis"
        run_analysis "SPY" "08:00 JST Morning Analysis"
        ;;
    "BTC-USD")
        debug_log "Running BTC-USD analysis"
        run_analysis "BTC-USD" "12:00 JST Midday Analysis"
        ;;
    "NIKKEI")
        debug_log "Running NIKKEI analysis (using EWJ as proxy)"
        # Using Nikkei 225 ETF as proxy for Japanese stock market
        run_analysis "EWJ" "16:00 JST Afternoon Analysis"
        ;;
    *)
        log_message "ERROR" "Invalid argument. Use SPY, BTC-USD, or NIKKEI"
        debug_log "Invalid argument provided: $1"
        exit 1
        ;;
esac

debug_log "Analysis script execution completed for $1"
log_message "INFO" "Analysis script completed for $1"

# Log final system status
debug_log "Final system status:"
debug_log "  - Completion time: $(date)"
debug_log "  - Final memory usage: $(free -h | grep Mem)"
debug_log "  - Final disk usage: $(df -h /home/ec2-user/TradingAgents | tail -1)"
