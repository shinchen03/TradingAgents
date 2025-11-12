#!/usr/bin/env python3
"""
Script to delete the test record from the database.
"""

import sys
import os
from pathlib import Path

# Add the project root to Python path
sys.path.insert(0, str(Path(__file__).parent))

from database_utils import DatabaseManager

def delete_test_record():
    """Delete the test record (ID=41) from the database."""
    try:
        db = DatabaseManager()
        
        # Get the database connection details
        print(f"Connecting to database: {db.mysql_database}")
        
        # Try to delete using raw SQL
        # We'll use the existing connection method from DatabaseManager
        import pymysql
        
        conn = pymysql.connect(
            host=db.mysql_host,
            port=db.mysql_port,
            user=db.mysql_user,
            password=db.mysql_password,
            database=db.mysql_database
        )
        
        cursor = conn.cursor()
        
        # First, check if the record exists
        cursor.execute('SELECT id, created_at FROM raw_data WHERE id = %s', (41,))
        result = cursor.fetchone()
        
        if result:
            print(f"Found test record: ID={result[0]}, Created={result[1]}")
            
            # Delete the record
            cursor.execute('DELETE FROM raw_data WHERE id = %s', (41,))
            conn.commit()
            
            if cursor.rowcount > 0:
                print("✅ Test record (ID=41) successfully deleted")
            else:
                print("❌ Failed to delete test record")
        else:
            print("❌ Test record (ID=41) not found")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"Error deleting test record: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = delete_test_record()
    sys.exit(0 if success else 1)





