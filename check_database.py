#!/usr/bin/env python3
"""
Database utility script to check and verify raw_data records
"""

import os
from database_utils import DatabaseManager


def main():
    """Main function to check database records"""

    # Set up database connection using environment variables
    database_url = os.getenv(
        'DATABASE_URL', 'mysql+pymysql://postuser:postpass@localhost:3306/postdb')

    print(f"🔗 Connecting to database: {database_url}")

    try:
        # Initialize database manager
        db_manager = DatabaseManager(database_url)

        # List recent raw data records
        print("\n📋 Recent Raw Data Records:")
        print("=" * 80)

        recent_records = db_manager.list_recent_raw_data(limit=10)

        if not recent_records:
            print("❌ No records found in the database.")
            print("💡 Try running a CLI analysis first to generate some data.")
            return

        for record in recent_records:
            print(f"ID: {record['id']}")
            print(f"Ticker: {record['ticker_symbol']}")
            print(f"Source: {record['source']}")
            print(f"Created: {record['created_at']}")
            print(f"Content Preview: {record['content_preview'][:100]}...")
            print("-" * 80)

        # Ask user if they want to see full content of a specific record
        if recent_records:
            print("\n🔍 To view full content of a specific record, enter the ID:")
            try:
                record_id = input(
                    "Enter record ID (or press Enter to skip): ").strip()
                if record_id:
                    record_id = int(record_id)
                    full_record = db_manager.get_raw_data(record_id)
                    if full_record:
                        print(f"\n📄 Full Content for Record ID {record_id}:")
                        print("=" * 80)
                        print(full_record['content'])
                    else:
                        print(f"❌ Record with ID {record_id} not found.")
            except ValueError:
                print("❌ Invalid ID format. Please enter a number.")
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")

    except Exception as e:
        print(f"❌ Error connecting to database: {e}")
        print("\n🔧 Troubleshooting tips:")
        print("1. Make sure your MySQL Docker container is running")
        print("2. Check that the DATABASE_URL environment variable is set correctly")
        print("3. Verify the database credentials are correct")
        print("4. Ensure the database 'postdb' exists")


if __name__ == "__main__":
    main()
