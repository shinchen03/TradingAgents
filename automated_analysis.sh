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

# Log function
log_message() {
    echo "$(date '+%Y-%m-%d %H:%M:%S JST') - $1" >> /home/ec2-user/TradingAgents/cron_analysis.log
}

# Function to run analysis with error handling
run_analysis() {
    local ticker="$1"
    local analysis_time="$2"
    
    log_message "Starting deep analysis for $ticker at $analysis_time"
    
    # Run the analysis command with full python path
    /home/ec2-user/miniconda3/bin/python -m cli.main run \
        --ticker-symbol "$ticker" \
        --analytics-date today \
        --analytics-team all \
        --research-depth deep \
        --llm-provider openai \
        --deep-thinker gpt-4o \
        --shallow-thinker gpt-4o-mini \
        --debug \
        --online-tools \
        --max-debate-rounds 5 \
        --max-risk-discuss-rounds 5 \
        >> /home/ec2-user/TradingAgents/cron_analysis.log 2>&1
    
    if [ $? -eq 0 ]; then
        log_message "Successfully completed analysis for $ticker"
    else
        log_message "ERROR: Analysis failed for $ticker"
    fi
}

# Check which analysis to run based on the argument
case "$1" in
    "SPY")
        run_analysis "SPY" "08:00 JST Morning Analysis"
        ;;
    "BTC-USD")
        run_analysis "BTC-USD" "12:00 JST Midday Analysis"
        ;;
    "NIKKEI")
        # Using Nikkei 225 ETF as proxy for Japanese stock market
        run_analysis "EWJ" "16:00 JST Afternoon Analysis"
        ;;
    *)
        log_message "ERROR: Invalid argument. Use SPY, BTC-USD, or NIKKEI"
        exit 1
        ;;
esac

log_message "Analysis script completed for $1"
