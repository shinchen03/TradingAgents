#!/usr/bin/env python3
"""
Comprehensive script to check if data is being stored in the database every day.
This script analyzes database records, cron job status, and provides insights
about daily data collection patterns.
"""

import os
import sys
import pymysql
from datetime import datetime, timedelta
from collections import defaultdict
import subprocess

def get_database_connection():
    """Get database connection using the same logic as DatabaseManager"""
    try:
        # Try MySQL connection first
        conn = pymysql.connect(
            host='localhost',
            port=3306,
            user='postuser',
            password='postpass',
            database='postdb',
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )
        return conn, 'mysql'
    except Exception as e:
        print(f"⚠️  MySQL connection failed: {e}")
        print("📝 Note: Make sure the MySQL Docker container is running")
        return None, None

def analyze_daily_data_patterns(conn):
    """Analyze daily data storage patterns"""
    print("\n📊 DAILY DATA STORAGE ANALYSIS")
    print("=" * 60)
    
    with conn.cursor() as cursor:
        # Get total record count
        cursor.execute("SELECT COUNT(*) as total FROM raw_data")
        total_records = cursor.fetchone()['total']
        print(f"📈 Total records in database: {total_records}")
        
        if total_records == 0:
            print("❌ No data found in database!")
            return
        
        # Get date range of data
        cursor.execute("""
            SELECT 
                DATE(MIN(created_at)) as earliest_date,
                DATE(MAX(created_at)) as latest_date,
                COUNT(DISTINCT DATE(created_at)) as unique_days
            FROM raw_data
        """)
        date_info = cursor.fetchone()
        
        print(f"📅 Data date range: {date_info['earliest_date']} to {date_info['latest_date']}")
        print(f"📊 Number of unique days with data: {date_info['unique_days']}")
        
        # Calculate expected weekdays (excluding weekends)
        earliest = datetime.strptime(str(date_info['earliest_date']), '%Y-%m-%d')
        latest = datetime.strptime(str(date_info['latest_date']), '%Y-%m-%d')
        
        expected_weekdays = 0
        current_date = earliest
        while current_date <= latest:
            if current_date.weekday() < 5:  # Monday=0, Friday=4
                expected_weekdays += 1
            current_date += timedelta(days=1)
        
        print(f"📋 Expected weekdays in range: {expected_weekdays}")
        coverage_percentage = (date_info['unique_days'] / expected_weekdays * 100) if expected_weekdays > 0 else 0
        print(f"📊 Data coverage: {coverage_percentage:.1f}% of weekdays")
        
        # Daily breakdown by ticker
        print(f"\n📈 DAILY BREAKDOWN BY TICKER")
        print("-" * 40)
        
        cursor.execute("""
            SELECT 
                ticker_symbol,
                DATE(created_at) as analysis_date,
                COUNT(*) as record_count,
                MIN(created_at) as first_analysis,
                MAX(created_at) as last_analysis
            FROM raw_data 
            GROUP BY ticker_symbol, DATE(created_at)
            ORDER BY analysis_date DESC, ticker_symbol
            LIMIT 20
        """)
        
        daily_records = cursor.fetchall()
        
        for record in daily_records:
            print(f"📊 {record['analysis_date']} | {record['ticker_symbol']:8} | "
                  f"{record['record_count']:2} records | "
                  f"First: {record['first_analysis'].strftime('%H:%M')} | "
                  f"Last: {record['last_analysis'].strftime('%H:%M')}")
        
        # Missing days analysis
        print(f"\n🔍 MISSING DAYS ANALYSIS")
        print("-" * 40)
        
        cursor.execute("""
            SELECT DISTINCT DATE(created_at) as analysis_date
            FROM raw_data 
            ORDER BY analysis_date DESC
        """)
        
        existing_dates = {row['analysis_date'] for row in cursor.fetchall()}
        
        # Check last 14 weekdays for missing data
        missing_days = []
        current_date = datetime.now().date()
        
        for i in range(14):
            check_date = current_date - timedelta(days=i)
            if check_date.weekday() < 5:  # Weekday
                if check_date not in existing_dates:
                    missing_days.append(check_date)
        
        if missing_days:
            print("❌ Missing data for these recent weekdays:")
            for missing_date in sorted(missing_days, reverse=True):
                day_name = missing_date.strftime('%A')
                print(f"   📅 {missing_date} ({day_name})")
        else:
            print("✅ No missing weekdays in the last 14 days")
        
        # Ticker-specific analysis
        print(f"\n📊 TICKER-SPECIFIC ANALYSIS")
        print("-" * 40)
        
        cursor.execute("""
            SELECT 
                ticker_symbol,
                COUNT(*) as total_records,
                COUNT(DISTINCT DATE(created_at)) as unique_days,
                MIN(created_at) as first_record,
                MAX(created_at) as last_record
            FROM raw_data 
            GROUP BY ticker_symbol
            ORDER BY total_records DESC
        """)
        
        ticker_stats = cursor.fetchall()
        
        for ticker in ticker_stats:
            print(f"📈 {ticker['ticker_symbol']:8} | "
                  f"{ticker['total_records']:3} records | "
                  f"{ticker['unique_days']:2} days | "
                  f"Latest: {ticker['last_record'].strftime('%Y-%m-%d %H:%M')}")

def check_cron_status():
    """Check cron job status and recent logs"""
    print("\n⏰ CRON JOB STATUS")
    print("=" * 60)
    
    try:
        # Check if cron service is running
        result = subprocess.run(['systemctl', 'is-active', 'crond'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Cron service is running")
        else:
            print("❌ Cron service is not running")
    except Exception as e:
        print(f"⚠️  Could not check cron service status: {e}")
    
    try:
        # Check current crontab
        result = subprocess.run(['crontab', '-l'], capture_output=True, text=True)
        if result.returncode == 0 and result.stdout.strip():
            print("\n📋 Current crontab entries:")
            for line in result.stdout.strip().split('\n'):
                if not line.startswith('#') and line.strip():
                    print(f"   {line}")
        else:
            print("❌ No crontab entries found")
    except Exception as e:
        print(f"⚠️  Could not check crontab: {e}")
    
    # Check recent analysis logs
    log_file = "/home/ec2-user/TradingAgents/cron_analysis.log"
    if os.path.exists(log_file):
        print(f"\n📄 Recent analysis log entries:")
        try:
            with open(log_file, 'r') as f:
                lines = f.readlines()
                # Show last 10 lines
                for line in lines[-10:]:
                    print(f"   {line.strip()}")
        except Exception as e:
            print(f"⚠️  Could not read log file: {e}")
    else:
        print("❌ No analysis log file found")

def check_scheduled_times():
    """Check if analyses are running at expected times"""
    print("\n⏰ SCHEDULED ANALYSIS TIMES")
    print("=" * 60)
    
    expected_schedule = {
        'SPY': '08:00 JST (Weekdays)',
        'BTC-USD': '12:00 JST (Weekdays)', 
        'EWJ': '16:00 JST (Weekdays)'  # NIKKEI proxy
    }
    
    print("📅 Expected schedule:")
    for ticker, schedule in expected_schedule.items():
        print(f"   📊 {ticker:8} - {schedule}")
    
    # Current time info
    now = datetime.now()
    print(f"\n🕐 Current time: {now.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"📅 Current day: {now.strftime('%A')}")
    
    if now.weekday() < 5:
        print("✅ Today is a weekday - analyses should run")
    else:
        print("📅 Today is a weekend - no analyses scheduled")

def provide_recommendations(conn):
    """Provide recommendations based on analysis"""
    print("\n💡 RECOMMENDATIONS")
    print("=" * 60)
    
    with conn.cursor() as cursor:
        # Check recent activity (last 3 days)
        cursor.execute("""
            SELECT COUNT(*) as recent_count
            FROM raw_data 
            WHERE created_at >= DATE_SUB(NOW(), INTERVAL 3 DAY)
        """)
        recent_count = cursor.fetchone()['recent_count']
        
        if recent_count == 0:
            print("🚨 CRITICAL: No data in the last 3 days!")
            print("   📋 Actions to take:")
            print("   1. Check if MySQL Docker container is running")
            print("   2. Verify cron jobs are active: 'crontab -l'")
            print("   3. Check analysis logs for errors")
            print("   4. Test manual analysis: 'python -m cli.main run --ticker-symbol SPY'")
        elif recent_count < 3:
            print("⚠️  WARNING: Limited recent activity")
            print("   📋 Consider checking cron job execution")
        else:
            print("✅ Recent activity looks good")
        
        # Check for ticker diversity
        cursor.execute("""
            SELECT COUNT(DISTINCT ticker_symbol) as ticker_count
            FROM raw_data 
            WHERE created_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)
        """)
        ticker_diversity = cursor.fetchone()['ticker_count']
        
        if ticker_diversity < 2:
            print("⚠️  WARNING: Limited ticker diversity in recent data")
            print("   📋 Expected tickers: SPY, BTC-USD, EWJ")
        
        print("\n🔧 Maintenance commands:")
        print("   📊 Check database: python check_daily_data_storage.py")
        print("   📋 Check cron status: ./check_cron_status.sh")
        print("   🔄 Manual analysis: python -m cli.main run --ticker-symbol SPY")
        print("   📄 View logs: tail -f cron_analysis.log")

def main():
    """Main function"""
    print("🔍 TRADING AGENTS - DAILY DATA STORAGE CHECKER")
    print("=" * 60)
    print(f"🕐 Analysis time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Get database connection
    conn, db_type = get_database_connection()
    
    if not conn:
        print("\n❌ Could not connect to database!")
        print("💡 Make sure MySQL Docker container is running:")
        print("   docker ps | grep mysql")
        print("   docker start sm_mysql  # if not running")
        return 1
    
    try:
        print(f"✅ Connected to {db_type.upper()} database")
        
        # Run all analyses
        analyze_daily_data_patterns(conn)
        check_cron_status()
        check_scheduled_times()
        provide_recommendations(conn)
        
        print(f"\n✅ Analysis complete!")
        return 0
        
    except Exception as e:
        print(f"\n❌ Error during analysis: {e}")
        return 1
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    sys.exit(main())








