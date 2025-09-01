#!/usr/bin/env python3
"""
Script to check database table structure and diagnose column issues
"""

import os
import pymysql


def check_database_structure():
    """Check the actual database table structure"""

    # Get database connection details from environment
    database_url = os.getenv(
        'DATABASE_URL', 'mysql+pymysql://postuser:postpass@localhost:3306/postdb')

    # Parse connection details
    if database_url.startswith('mysql+pymysql://'):
        url = database_url.replace('mysql+pymysql://', '')

        if '@' in url:
            auth_part, rest = url.split('@', 1)
            if ':' in auth_part:
                user, password = auth_part.split(':', 1)
            else:
                user = auth_part
                password = ''

            if '/' in rest:
                host_port, database = rest.split('/', 1)
                if ':' in host_port:
                    host, port = host_port.split(':', 1)
                    port = int(port)
                else:
                    host = host_port
                    port = 3306
            else:
                host = rest
                port = 3306
                database = 'postdb'
        else:
            host = 'localhost'
            port = 3306
            user = 'postuser'
            password = 'postpass'
            database = 'postdb'

    try:
        # Connect to database
        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database,
            charset='utf8mb4'
        )

        with conn.cursor() as cursor:
            # Check if raw_data table exists
            cursor.execute("SHOW TABLES LIKE 'raw_data'")
            if not cursor.fetchone():
                print("❌ raw_data table does not exist!")
                return

            # Get table structure
            print("📋 Raw Data Table Structure:")
            print("=" * 50)
            cursor.execute("DESCRIBE raw_data")
            columns = cursor.fetchall()

            for column in columns:
                print(
                    f"Column: {column[0]}, Type: {column[1]}, Null: {column[2]}, Key: {column[3]}, Default: {column[4]}, Extra: {column[5]}")

            # Check if there are any records
            cursor.execute("SELECT COUNT(*) FROM raw_data")
            count = cursor.fetchone()[0]
            print(f"\n📊 Total records in raw_data table: {count}")

            if count > 0:
                print("\n📄 Sample records:")
                cursor.execute("SELECT * FROM raw_data LIMIT 3")
                records = cursor.fetchall()
                for i, record in enumerate(records, 1):
                    print(f"Record {i}: {record}")

            # Check for any similar column names
            cursor.execute("SHOW COLUMNS FROM raw_data")
            column_names = [col[0] for col in cursor.fetchall()]
            print(f"\n🔍 Available column names: {column_names}")

            # Check if ticker_symbol column exists (case insensitive)
            ticker_columns = [
                col for col in column_names if 'ticker' in col.lower()]
            if ticker_columns:
                print(f"✅ Found ticker-related columns: {ticker_columns}")
            else:
                print("❌ No ticker-related columns found")

        conn.close()

    except Exception as e:
        print(f"❌ Error connecting to database: {e}")
        print("\n🔧 Troubleshooting tips:")
        print("1. Make sure your MySQL Docker container is running")
        print("2. Check that the DATABASE_URL environment variable is set correctly")
        print("3. Verify the database credentials are correct")
        print("4. Ensure the database 'postdb' exists")


if __name__ == "__main__":
    check_database_structure()
