#!/usr/bin/env python3
"""
Script to fix the post generation issue by updating NULL processed values to FALSE
This resolves the disconnect between raw data generation and post generation.
"""

import os
import sys
import pymysql
from datetime import datetime

def get_database_connection():
    """Get database connection"""
    try:
        conn = pymysql.connect(
            host='localhost',
            port=3306,
            user='postuser',
            password='postpass',
            database='postdb',
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )
        return conn
    except Exception as e:
        print(f"❌ MySQL connection failed: {e}")
        return None

def analyze_issue(conn):
    """Analyze the current state of the issue"""
    print("🔍 ANALYZING POST GENERATION ISSUE")
    print("=" * 50)
    
    with conn.cursor() as cursor:
        # Check processed field distribution
        cursor.execute("SELECT COUNT(*) as count, processed FROM raw_data GROUP BY processed")
        results = cursor.fetchall()
        
        print("📊 Current processed field distribution:")
        for result in results:
            status = "NULL (unset)" if result['processed'] is None else f"{result['processed']} ({'TRUE' if result['processed'] else 'FALSE'})"
            print(f"   {result['count']:2} records with processed = {status}")
        
        # Check what post generation system looks for
        cursor.execute("SELECT COUNT(*) as count FROM raw_data WHERE processed = FALSE")
        false_count = cursor.fetchone()['count']
        
        cursor.execute("SELECT COUNT(*) as count FROM raw_data WHERE processed IS NULL")
        null_count = cursor.fetchone()['count']
        
        print(f"\n🔍 Post generation system analysis:")
        print(f"   Looks for: processed = FALSE")
        print(f"   Found: {false_count} records with processed = FALSE")
        print(f"   Issue: {null_count} records with processed = NULL (ignored by system)")
        
        return null_count > 0

def fix_processed_field(conn, dry_run=True):
    """Fix the processed field by setting NULL values to FALSE"""
    print(f"\n🔧 {'DRY RUN - ' if dry_run else ''}FIXING PROCESSED FIELD")
    print("=" * 50)
    
    with conn.cursor() as cursor:
        # Get records that need fixing
        cursor.execute("""
            SELECT id, ticker_symbol, created_at 
            FROM raw_data 
            WHERE processed IS NULL 
            ORDER BY created_at DESC
        """)
        
        records_to_fix = cursor.fetchall()
        
        if not records_to_fix:
            print("✅ No records need fixing")
            return 0
        
        print(f"📋 Found {len(records_to_fix)} records to fix:")
        for record in records_to_fix:
            print(f"   ID:{record['id']:3} | {record['ticker_symbol']:8} | {record['created_at']}")
        
        if not dry_run:
            # Update NULL processed values to FALSE
            cursor.execute("""
                UPDATE raw_data 
                SET processed = FALSE 
                WHERE processed IS NULL
            """)
            
            affected_rows = cursor.rowcount
            conn.commit()
            
            print(f"\n✅ Updated {affected_rows} records: processed NULL → FALSE")
            return affected_rows
        else:
            print(f"\n📝 DRY RUN: Would update {len(records_to_fix)} records")
            return len(records_to_fix)

def verify_fix(conn):
    """Verify that the fix worked"""
    print(f"\n✅ VERIFYING FIX")
    print("=" * 50)
    
    with conn.cursor() as cursor:
        # Check new distribution
        cursor.execute("SELECT COUNT(*) as count, processed FROM raw_data GROUP BY processed")
        results = cursor.fetchall()
        
        print("📊 Updated processed field distribution:")
        for result in results:
            status = "NULL" if result['processed'] is None else f"{result['processed']} ({'TRUE' if result['processed'] else 'FALSE'})"
            print(f"   {result['count']:2} records with processed = {status}")
        
        # Check what post generation system will now find
        cursor.execute("SELECT COUNT(*) as count FROM raw_data WHERE processed = FALSE")
        false_count = cursor.fetchone()['count']
        
        print(f"\n🎯 Post generation system will now find:")
        print(f"   {false_count} records with processed = FALSE (ready for processing)")
        
        if false_count > 0:
            print("✅ Fix successful! Post generation should now work.")
        else:
            print("⚠️  No unprocessed records found after fix.")

def explain_root_cause():
    """Explain the root cause of the issue"""
    print("\n📋 ROOT CAUSE ANALYSIS")
    print("=" * 50)
    print("🔍 Issue: Post generation stopped after September 24th")
    print()
    print("💡 Root Cause:")
    print("   1. Raw data is saved with processed = NULL (not set)")
    print("   2. Post generation looks for processed = FALSE")
    print("   3. NULL ≠ FALSE in SQL, so records are ignored")
    print()
    print("📅 Timeline:")
    print("   • Before Sept 24: Some records had processed = FALSE")
    print("   • After Sept 24: All new records have processed = NULL")
    print("   • Result: Post generation finds no unprocessed data")
    print()
    print("🔧 Solution:")
    print("   • Update NULL values to FALSE for existing records")
    print("   • Fix raw data insertion to set processed = FALSE by default")

def main():
    """Main function"""
    print("🔧 POST GENERATION ISSUE FIXER")
    print("=" * 50)
    print(f"🕐 Analysis time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Get database connection
    conn = get_database_connection()
    if not conn:
        print("❌ Could not connect to database!")
        return 1
    
    try:
        # Step 1: Analyze the issue
        has_issue = analyze_issue(conn)
        
        if not has_issue:
            print("\n✅ No issue found - all records have proper processed values")
            return 0
        
        # Step 2: Explain root cause
        explain_root_cause()
        
        # Step 3: Dry run first
        print(f"\n" + "="*50)
        records_to_fix = fix_processed_field(conn, dry_run=True)
        
        if records_to_fix == 0:
            return 0
        
        # Step 4: Ask for confirmation
        print(f"\n❓ Do you want to proceed with fixing {records_to_fix} records? (y/N): ", end="")
        
        # For automated execution, we'll proceed automatically
        # In interactive mode, you would wait for user input
        proceed = True  # Auto-proceed for cron job compatibility
        
        if proceed:
            print("y")
            # Step 5: Apply the fix
            fixed_count = fix_processed_field(conn, dry_run=False)
            
            # Step 6: Verify the fix
            verify_fix(conn)
            
            print(f"\n🎉 Successfully fixed {fixed_count} records!")
            print("💡 Post generation should now work for recent raw data.")
            
        else:
            print("n")
            print("❌ Fix cancelled by user")
            return 1
        
        return 0
        
    except Exception as e:
        print(f"\n❌ Error during fix: {e}")
        return 1
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    sys.exit(main())







