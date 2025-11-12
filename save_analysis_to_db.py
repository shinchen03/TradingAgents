#!/usr/bin/env python3
"""
Script to save trading analysis results to the X posting database
This script reads the latest analysis result and saves it to the raw_data table
"""

import os
import sys
import json
from datetime import datetime
from database_utils import DatabaseManager

def get_latest_analysis_result(ticker_symbol):
    """Get the latest analysis result for a ticker symbol"""
    
    # Map ticker symbols to match the analysis results
    ticker_map = {
        'SPY': 'SPY',
        'BTC-USD': 'BTC-USD', 
        'EWJ': 'EWJ'  # This is what the analysis actually uses for NIKKEI
    }
    
    analysis_ticker = ticker_map.get(ticker_symbol, ticker_symbol)
    
    # Look for the latest result file in the results directory
    results_dir = '/home/ec2-user/TradingAgents/results'
    
    # Find the most recent directory for today
    today = datetime.now().strftime('%Y-%m-%d')
    
    # Look for analysis results in various possible locations
    possible_paths = [
        f'{results_dir}/{today}',
        f'{results_dir}',
        f'{results_dir}/{analysis_ticker}',
        f'{results_dir}/{today}/{analysis_ticker}'
    ]
    
    latest_file = None
    latest_time = 0
    
    for base_path in possible_paths:
        if not os.path.exists(base_path):
            continue
            
        # Look for files that might contain the analysis results
        for root, dirs, files in os.walk(base_path):
            for file in files:
                if (analysis_ticker.lower() in file.lower() or 
                    'report' in file.lower() or 
                    'analysis' in file.lower()) and file.endswith('.txt'):
                    
                    file_path = os.path.join(root, file)
                    file_time = os.path.getmtime(file_path)
                    
                    if file_time > latest_time:
                        latest_time = file_time
                        latest_file = file_path
    
    if latest_file:
        print(f"Found latest analysis file: {latest_file}")
        with open(latest_file, 'r', encoding='utf-8') as f:
            return f.read()
    
    # Fallback: try to get from the main log file
    log_file = '/home/ec2-user/TradingAgents/cron_analysis.log'
    if os.path.exists(log_file):
        print(f"Trying to extract from log file: {log_file}")
        with open(log_file, 'r', encoding='utf-8') as f:
            log_content = f.read()
            
        # Extract the most recent analysis for this ticker
        lines = log_content.split('\n')
        analysis_content = []
        in_analysis = False
        
        # Look for analysis content in reverse (most recent first)
        for line in reversed(lines):
            if f'analysis for {analysis_ticker}' in line and 'completed' in line:
                in_analysis = True
                continue
            elif in_analysis and f'Starting deep analysis for {analysis_ticker}' in line:
                break
            elif in_analysis:
                analysis_content.append(line)
        
        if analysis_content:
            # Reverse to get correct order and join
            result = '\n'.join(reversed(analysis_content))
            if len(result.strip()) > 100:  # Make sure we have substantial content
                return result
    
    return None

def main():
    if len(sys.argv) != 2:
        print("Usage: python save_analysis_to_db.py <TICKER_SYMBOL>")
        print("Example: python save_analysis_to_db.py SPY")
        sys.exit(1)
    
    ticker_symbol = sys.argv[1].upper()
    
    print(f"Looking for latest analysis results for {ticker_symbol}...")
    
    # Get the latest analysis result
    analysis_content = get_latest_analysis_result(ticker_symbol)
    
    if not analysis_content:
        print(f"❌ No analysis results found for {ticker_symbol}")
        sys.exit(1)
    
    print(f"✅ Found analysis content ({len(analysis_content)} characters)")
    
    # Save to database
    try:
        db_manager = DatabaseManager()
        record_id = db_manager.save_raw_data(
            content=analysis_content,
            ticker_symbol=ticker_symbol,
            source="trade_analytics_agent"
        )
        
        print(f"✅ Successfully saved analysis to database with ID: {record_id}")
        print(f"   Ticker: {ticker_symbol}")
        print(f"   Content length: {len(analysis_content)} characters")
        print(f"   This will be processed by the X posting system in the next cron run")
        
    except Exception as e:
        print(f"❌ Error saving to database: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()








