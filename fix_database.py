#!/usr/bin/env python3
"""
Script to fix the database table structure by adding missing columns
"""

import os
import pymysql


def fix_database_structure():
    """Add missing columns to the raw_data table"""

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
            # Check current table structure
            cursor.execute("SHOW COLUMNS FROM raw_data")
            columns = [col[0] for col in cursor.fetchall()]

            print(f"Current columns: {columns}")

            # Add missing columns if they don't exist
            if 'ticker_symbol' not in columns:
                print("➕ Adding ticker_symbol column...")
                cursor.execute(
                    "ALTER TABLE raw_data ADD COLUMN ticker_symbol VARCHAR(10) NOT NULL DEFAULT 'SPY' AFTER source")
                print("✅ ticker_symbol column added successfully")

            # Verify the fix
            cursor.execute("SHOW COLUMNS FROM raw_data")
            new_columns = [col[0] for col in cursor.fetchall()]
            print(f"Updated columns: {new_columns}")

            conn.commit()
            print("✅ Database structure updated successfully!")

        conn.close()

    except Exception as e:
        print(f"❌ Error fixing database structure: {e}")


if __name__ == "__main__":
    fix_database_structure()
