#!/usr/bin/env python3
"""
Comprehensive script to check if posts are being generated in the database every day
and verify their posting status. This analyzes the complete workflow from analysis
generation to post creation and posting.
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

def analyze_raw_data_generation(conn):
    """Analyze raw data generation patterns"""
    print("\n📊 RAW DATA GENERATION ANALYSIS")
    print("=" * 60)
    
    with conn.cursor() as cursor:
        # Get total raw data records
        cursor.execute("SELECT COUNT(*) as total FROM raw_data")
        total_raw = cursor.fetchone()['total']
        print(f"📈 Total raw data records: {total_raw}")
        
        if total_raw == 0:
            print("❌ No raw data found in database!")
            return False
        
        # Get recent raw data (last 7 days)
        cursor.execute("""
            SELECT 
                DATE(created_at) as analysis_date,
                ticker_symbol,
                COUNT(*) as record_count,
                MIN(created_at) as first_analysis,
                MAX(created_at) as last_analysis
            FROM raw_data 
            WHERE created_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)
            GROUP BY DATE(created_at), ticker_symbol
            ORDER BY analysis_date DESC, ticker_symbol
        """)
        
        recent_raw_data = cursor.fetchall()
        
        print(f"\n📅 Recent Raw Data Generation (Last 7 days):")
        print("-" * 50)
        
        if not recent_raw_data:
            print("❌ No raw data generated in the last 7 days!")
            return False
        
        for record in recent_raw_data:
            print(f"📊 {record['analysis_date']} | {record['ticker_symbol']:8} | "
                  f"{record['record_count']:2} records | "
                  f"First: {record['first_analysis'].strftime('%H:%M')} | "
                  f"Last: {record['last_analysis'].strftime('%H:%M')}")
        
        return True

def analyze_post_generation(conn):
    """Analyze generated posts table"""
    print("\n📝 GENERATED POSTS ANALYSIS")
    print("=" * 60)
    
    with conn.cursor() as cursor:
        # Check if generated_posts table exists
        cursor.execute("SHOW TABLES LIKE 'generated_posts'")
        if not cursor.fetchone():
            print("❌ generated_posts table does not exist!")
            print("💡 This means the post generation system is not set up")
            return False
        
        # Get total generated posts
        cursor.execute("SELECT COUNT(*) as total FROM generated_posts")
        total_posts = cursor.fetchone()['total']
        print(f"📝 Total generated posts: {total_posts}")
        
        if total_posts == 0:
            print("❌ No posts have been generated yet!")
            print("💡 Raw data exists but no posts have been created from it")
            return False
        
        # Get posting status breakdown
        cursor.execute("""
            SELECT 
                posted,
                COUNT(*) as count
            FROM generated_posts 
            GROUP BY posted
        """)
        
        status_breakdown = cursor.fetchall()
        
        print(f"\n📊 Posting Status Breakdown:")
        print("-" * 30)
        for status in status_breakdown:
            status_text = "✅ Posted" if status['posted'] else "⏳ Not Posted"
            print(f"{status_text}: {status['count']} posts")
        
        # Get recent posts (last 7 days)
        cursor.execute("""
            SELECT 
                gp.id,
                gp.raw_data_id,
                rd.ticker_symbol,
                DATE(gp.created_at) as post_date,
                gp.scheduled_time,
                gp.posted,
                gp.posted_at,
                gp.x_post_id,
                SUBSTRING(gp.content, 1, 100) as content_preview
            FROM generated_posts gp
            JOIN raw_data rd ON gp.raw_data_id = rd.id
            WHERE gp.created_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)
            ORDER BY gp.created_at DESC
            LIMIT 20
        """)
        
        recent_posts = cursor.fetchall()
        
        print(f"\n📄 Recent Generated Posts (Last 7 days):")
        print("-" * 80)
        
        if not recent_posts:
            print("❌ No posts generated in the last 7 days!")
            return False
        
        for post in recent_posts:
            status_icon = "✅" if post['posted'] else "⏳"
            posted_info = f"Posted: {post['posted_at'].strftime('%m-%d %H:%M')}" if post['posted_at'] else "Not posted"
            
            print(f"{status_icon} ID:{post['id']:3} | {post['ticker_symbol']:8} | "
                  f"{post['post_date']} | {posted_info}")
            print(f"   Preview: {post['content_preview']}...")
            print(f"   Scheduled: {post['scheduled_time'].strftime('%Y-%m-%d %H:%M')}")
            if post['x_post_id']:
                print(f"   X Post ID: {post['x_post_id']}")
            print("-" * 80)
        
        return True

def analyze_daily_post_patterns(conn):
    """Analyze daily post generation patterns"""
    print("\n📅 DAILY POST GENERATION PATTERNS")
    print("=" * 60)
    
    with conn.cursor() as cursor:
        # Check daily post generation for last 14 days
        cursor.execute("""
            SELECT 
                DATE(gp.created_at) as post_date,
                rd.ticker_symbol,
                COUNT(*) as posts_generated,
                SUM(CASE WHEN gp.posted = 1 THEN 1 ELSE 0 END) as posts_posted,
                MIN(gp.created_at) as first_post,
                MAX(gp.created_at) as last_post
            FROM generated_posts gp
            JOIN raw_data rd ON gp.raw_data_id = rd.id
            WHERE gp.created_at >= DATE_SUB(NOW(), INTERVAL 14 DAY)
            GROUP BY DATE(gp.created_at), rd.ticker_symbol
            ORDER BY post_date DESC, rd.ticker_symbol
        """)
        
        daily_patterns = cursor.fetchall()
        
        if not daily_patterns:
            print("❌ No daily post generation patterns found!")
            return
        
        print("📊 Daily Generation Summary:")
        print("-" * 60)
        
        for pattern in daily_patterns:
            posting_rate = (pattern['posts_posted'] / pattern['posts_generated'] * 100) if pattern['posts_generated'] > 0 else 0
            
            print(f"📅 {pattern['post_date']} | {pattern['ticker_symbol']:8} | "
                  f"Generated: {pattern['posts_generated']:2} | "
                  f"Posted: {pattern['posts_posted']:2} | "
                  f"Rate: {posting_rate:5.1f}%")

def check_post_generation_crons(conn):
    """Check for post generation cron jobs"""
    print("\n⏰ POST GENERATION CRON ANALYSIS")
    print("=" * 60)
    
    try:
        # Check current crontab for post generation jobs
        result = subprocess.run(['crontab', '-l'], capture_output=True, text=True)
        if result.returncode == 0:
            cron_lines = result.stdout.strip().split('\n')
            
            # Look for post generation related crons
            post_crons = []
            for line in cron_lines:
                if ('generate' in line.lower() and 'post' in line.lower()) or 'trade_agent_x_post' in line:
                    post_crons.append(line)
            
            if post_crons:
                print("✅ Found post generation cron jobs:")
                for cron in post_crons:
                    print(f"   📅 {cron}")
            else:
                print("❌ No post generation cron jobs found!")
                print("💡 This explains why no posts are being generated automatically")
        else:
            print("⚠️  Could not check crontab")
    except Exception as e:
        print(f"⚠️  Error checking cron jobs: {e}")

def analyze_workflow_gaps(conn):
    """Analyze gaps in the analysis -> post generation -> posting workflow"""
    print("\n🔍 WORKFLOW GAP ANALYSIS")
    print("=" * 60)
    
    with conn.cursor() as cursor:
        # Find raw data without corresponding generated posts
        cursor.execute("""
            SELECT 
                rd.id,
                rd.ticker_symbol,
                rd.created_at,
                rd.processed
            FROM raw_data rd
            LEFT JOIN generated_posts gp ON rd.id = gp.raw_data_id
            WHERE gp.id IS NULL
            AND rd.created_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)
            ORDER BY rd.created_at DESC
            LIMIT 10
        """)
        
        unprocessed_raw_data = cursor.fetchall()
        
        if unprocessed_raw_data:
            print("⚠️  Raw data without generated posts:")
            print("-" * 50)
            for data in unprocessed_raw_data:
                processed_status = "✅ Processed" if data['processed'] else "⏳ Unprocessed"
                print(f"📊 ID:{data['id']:3} | {data['ticker_symbol']:8} | "
                      f"{data['created_at'].strftime('%m-%d %H:%M')} | {processed_status}")
        else:
            print("✅ All recent raw data has corresponding generated posts")
        
        # Find generated posts that should have been posted but weren't
        cursor.execute("""
            SELECT 
                gp.id,
                rd.ticker_symbol,
                gp.scheduled_time,
                gp.created_at,
                gp.posted
            FROM generated_posts gp
            JOIN raw_data rd ON gp.raw_data_id = rd.id
            WHERE gp.posted = 0
            AND gp.scheduled_time < NOW()
            ORDER BY gp.scheduled_time DESC
            LIMIT 10
        """)
        
        overdue_posts = cursor.fetchall()
        
        if overdue_posts:
            print(f"\n⚠️  Overdue posts (should have been posted):")
            print("-" * 50)
            for post in overdue_posts:
                hours_overdue = (datetime.now() - post['scheduled_time']).total_seconds() / 3600
                print(f"📝 ID:{post['id']:3} | {post['ticker_symbol']:8} | "
                      f"Due: {post['scheduled_time'].strftime('%m-%d %H:%M')} | "
                      f"Overdue: {hours_overdue:.1f}h")
        else:
            print("\n✅ No overdue posts found")

def provide_post_recommendations(conn):
    """Provide recommendations for post generation issues"""
    print("\n💡 RECOMMENDATIONS")
    print("=" * 60)
    
    with conn.cursor() as cursor:
        # Check if we have recent raw data but no posts
        cursor.execute("""
            SELECT COUNT(*) as recent_raw_count
            FROM raw_data 
            WHERE created_at >= DATE_SUB(NOW(), INTERVAL 3 DAY)
        """)
        recent_raw_count = cursor.fetchone()['recent_raw_count']
        
        cursor.execute("""
            SELECT COUNT(*) as recent_post_count
            FROM generated_posts 
            WHERE created_at >= DATE_SUB(NOW(), INTERVAL 3 DAY)
        """)
        recent_post_count = cursor.fetchone()['recent_post_count']
        
        if recent_raw_count > 0 and recent_post_count == 0:
            print("🚨 CRITICAL: Raw data exists but no posts are being generated!")
            print("   📋 Actions to take:")
            print("   1. Check if post generation cron jobs are set up")
            print("   2. Verify the trade_agent_x_post system is running")
            print("   3. Check logs in /home/ec2-user/trade_agent_x_post/logs/")
            print("   4. Test manual post generation")
        elif recent_post_count > 0:
            # Check posting rate
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_recent,
                    SUM(CASE WHEN posted = 1 THEN 1 ELSE 0 END) as posted_recent
                FROM generated_posts 
                WHERE created_at >= DATE_SUB(NOW(), INTERVAL 3 DAY)
            """)
            posting_stats = cursor.fetchone()
            posting_rate = (posting_stats['posted_recent'] / posting_stats['total_recent'] * 100) if posting_stats['total_recent'] > 0 else 0
            
            if posting_rate < 50:
                print("⚠️  WARNING: Low posting rate - posts are generated but not being posted")
                print("   📋 Check X API credentials and posting system")
            else:
                print("✅ Post generation and posting appears to be working")
        
        print("\n🔧 Useful commands:")
        print("   📊 Check this analysis: python check_post_generation_status.py")
        print("   📄 Check post logs: tail -f /home/ec2-user/trade_agent_x_post/logs/generate_and_post.log")
        print("   🔄 Manual post generation: cd /home/ec2-user/trade_agent_x_post && python scripts/generate_and_post.py")
        print("   📋 Check cron jobs: crontab -l | grep -i post")

def main():
    """Main function"""
    print("🔍 TRADING AGENTS - POST GENERATION STATUS CHECKER")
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
        has_raw_data = analyze_raw_data_generation(conn)
        
        if has_raw_data:
            has_posts = analyze_post_generation(conn)
            
            if has_posts:
                analyze_daily_post_patterns(conn)
            
            analyze_workflow_gaps(conn)
        
        check_post_generation_crons(conn)
        provide_post_recommendations(conn)
        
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







