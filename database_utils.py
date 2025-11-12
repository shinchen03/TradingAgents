import os
import pymysql
from datetime import datetime
import json
from typing import Optional


class DatabaseManager:
    """Database manager for storing raw trading agent data using MySQL"""

    def __init__(self, database_url=None):
        """Initialize database connection"""
        if database_url is None:
            # Check for MySQL connection first, then fallback to SQLite
            # Try to connect to MySQL server running in Docker container
            try:
                # Test MySQL connection
                test_conn = pymysql.connect(
                    host='localhost',
                    port=3306,
                    user='postuser',
                    password='postpass',
                    database='postdb',
                    charset='utf8mb4',
                    cursorclass=pymysql.cursors.DictCursor
                )
                test_conn.close()
                # If successful, use MySQL
                database_url = 'mysql+pymysql://postuser:postpass@localhost:3306/postdb'
                print("✅ Connected to MySQL database in Docker container")
            except Exception as e:
                # Fallback to SQLite
                database_url = os.getenv('DATABASE_URL', 'sqlite:///trading_agents.db')
                print(f"⚠️  MySQL connection failed, using SQLite fallback: {e}")

        self.database_url = database_url

        # Parse database URL to get connection details
        if database_url.startswith('mysql+pymysql://'):
            # MySQL connection
            self.db_type = 'mysql'
            self._parse_mysql_url(database_url)
        else:
            # SQLite connection (fallback)
            self.db_type = 'sqlite'
            self.database_path = database_url.replace('sqlite:///', '')

        # Create tables if they don't exist
        self._create_tables_if_not_exist()

    def _parse_mysql_url(self, url):
        """Parse MySQL connection URL"""
        # Remove mysql+pymysql:// prefix
        url = url.replace('mysql+pymysql://', '')

        # Split into user:pass@host:port/database
        if '@' in url:
            auth_part, rest = url.split('@', 1)
            if ':' in auth_part:
                self.mysql_user, self.mysql_password = auth_part.split(':', 1)
            else:
                self.mysql_user = auth_part
                self.mysql_password = ''

            if '/' in rest:
                host_port, self.mysql_database = rest.split('/', 1)
                if ':' in host_port:
                    self.mysql_host, self.mysql_port = host_port.split(':', 1)
                    self.mysql_port = int(self.mysql_port)
                else:
                    self.mysql_host = host_port
                    self.mysql_port = 3306
            else:
                self.mysql_host = rest
                self.mysql_port = 3306
                self.mysql_database = 'postdb'
        else:
            # Fallback to environment variables
            self.mysql_host = os.getenv('MYSQL_HOST', 'localhost')
            self.mysql_port = int(os.getenv('MYSQL_PORT', '3306'))
            self.mysql_user = os.getenv('MYSQL_USER', 'postuser')
            self.mysql_password = os.getenv('MYSQL_PASSWORD', 'postpass')
            self.mysql_database = os.getenv('MYSQL_DATABASE', 'postdb')

    def _get_mysql_connection(self):
        """Get MySQL connection"""
        return pymysql.connect(
            host=self.mysql_host,
            port=self.mysql_port,
            user=self.mysql_user,
            password=self.mysql_password,
            database=self.mysql_database,
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )

    def _create_tables_if_not_exist(self):
        """Create tables if they don't exist"""
        if self.db_type == 'mysql':
            self._create_mysql_tables()
        else:
            self._create_sqlite_tables()

    def _create_mysql_tables(self):
        """Create MySQL tables if they don't exist"""
        try:
            with self._get_mysql_connection() as conn:
                with conn.cursor() as cursor:
                    # Create raw_data table
                    cursor.execute("""
                        CREATE TABLE IF NOT EXISTS raw_data (
                            id INT AUTO_INCREMENT PRIMARY KEY,
                            content TEXT NOT NULL COMMENT 'Raw text content from trade analytics',
                            source VARCHAR(100) NOT NULL DEFAULT 'trade_analytics_agent',
                            ticker_symbol VARCHAR(10) NOT NULL DEFAULT 'SPY',
                            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                            processed BOOLEAN DEFAULT FALSE COMMENT 'Whether this data has been processed for post generation',
                            processed_at TIMESTAMP NULL
                        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                    """)

                    # Create indexes (MySQL doesn't support IF NOT EXISTS for indexes)
                    try:
                        cursor.execute(
                            "CREATE INDEX idx_raw_data_processed ON raw_data(processed)")
                    except Exception:
                        pass  # Index might already exist

                    try:
                        cursor.execute(
                            "CREATE INDEX idx_raw_data_created_at ON raw_data(created_at)")
                    except Exception:
                        pass  # Index might already exist

                    # Create generated_posts table
                    cursor.execute("""
                        CREATE TABLE IF NOT EXISTS generated_posts (
                            id INT AUTO_INCREMENT PRIMARY KEY,
                            raw_data_id INT NOT NULL,
                            content TEXT NOT NULL COMMENT 'Generated X post content',
                            scheduled_time TIMESTAMP NOT NULL COMMENT 'When this post should be published',
                            posted BOOLEAN DEFAULT FALSE COMMENT 'Whether this post has been posted to X',
                            posted_at TIMESTAMP NULL,
                            x_post_id VARCHAR(100) NULL COMMENT 'X API post ID after successful posting',
                            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                            FOREIGN KEY (raw_data_id) REFERENCES raw_data(id)
                        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                    """)

                    # Create indexes for generated_posts (MySQL doesn't support IF NOT EXISTS for indexes)
                    try:
                        cursor.execute(
                            "CREATE INDEX idx_generated_posts_posted ON generated_posts(posted)")
                    except Exception:
                        pass  # Index might already exist

                    try:
                        cursor.execute(
                            "CREATE INDEX idx_generated_posts_scheduled_time ON generated_posts(scheduled_time)")
                    except Exception:
                        pass  # Index might already exist

                    try:
                        cursor.execute(
                            "CREATE INDEX idx_generated_posts_raw_data_id ON generated_posts(raw_data_id)")
                    except Exception:
                        pass  # Index might already exist

                    conn.commit()
                    print(
                        f"✅ MySQL tables created successfully in database: {self.mysql_database}")

        except Exception as e:
            print(f"❌ Error creating MySQL tables: {e}")
            raise

    def _create_sqlite_tables(self):
        """Create SQLite tables if they don't exist (fallback)"""
        import sqlite3
        try:
            with sqlite3.connect(self.database_path) as conn:
                cursor = conn.cursor()

                # Create raw_data table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS raw_data (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        content TEXT NOT NULL,
                        source TEXT NOT NULL DEFAULT 'trade_analytics_agent',
                        ticker_symbol TEXT NOT NULL DEFAULT 'SPY',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        processed BOOLEAN DEFAULT FALSE,
                        processed_at TIMESTAMP NULL
                    )
                """)

                # Create indexes
                cursor.execute(
                    "CREATE INDEX IF NOT EXISTS idx_raw_data_processed ON raw_data(processed)")
                cursor.execute(
                    "CREATE INDEX IF NOT EXISTS idx_raw_data_created_at ON raw_data(created_at)")

                # Create generated_posts table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS generated_posts (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        raw_data_id INTEGER NOT NULL,
                        content TEXT NOT NULL,
                        scheduled_time TIMESTAMP NOT NULL,
                        posted BOOLEAN DEFAULT FALSE,
                        posted_at TIMESTAMP NULL,
                        x_post_id TEXT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (raw_data_id) REFERENCES raw_data(id)
                    )
                """)

                # Create indexes
                cursor.execute(
                    "CREATE INDEX IF NOT EXISTS idx_generated_posts_posted ON generated_posts(posted)")
                cursor.execute(
                    "CREATE INDEX IF NOT EXISTS idx_generated_posts_scheduled_time ON generated_posts(scheduled_time)")
                cursor.execute(
                    "CREATE INDEX IF NOT EXISTS idx_generated_posts_raw_data_id ON generated_posts(raw_data_id)")

                conn.commit()
                print(
                    f"✅ SQLite tables created successfully in: {self.database_path}")

        except Exception as e:
            print(f"❌ Error creating SQLite tables: {e}")
            raise

    def save_raw_data(self, content: str, ticker_symbol: str, source: str = "trade_analytics_agent") -> int:
        """Save raw data to database and return the record ID"""
        try:
            if self.db_type == 'mysql':
                return self._save_raw_data_mysql(content, ticker_symbol, source)
            else:
                return self._save_raw_data_sqlite(content, ticker_symbol, source)
        except Exception as e:
            print(f"❌ Error saving raw data: {e}")
            raise

    def _save_raw_data_mysql(self, content: str, ticker_symbol: str, source: str) -> int:
        """Save raw data to MySQL database using raw SQL queries"""
        with self._get_mysql_connection() as conn:
            with conn.cursor() as cursor:
                # Use raw SQL INSERT query - the table structure already has ticker_symbol column
                cursor.execute("""
                    INSERT INTO raw_data (content, ticker_symbol, source, created_at, processed)
                    VALUES (%s, %s, %s, NOW(), FALSE)
                """, (content, ticker_symbol, source))

                record_id = cursor.lastrowid
                conn.commit()
                print(f"✅ Raw data saved to MySQL with ID: {record_id}")
                return record_id

    def _save_raw_data_sqlite(self, content: str, ticker_symbol: str, source: str) -> int:
        """Save raw data to SQLite database (fallback)"""
        import sqlite3
        with sqlite3.connect(self.database_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO raw_data (content, ticker_symbol, source, created_at, processed)
                VALUES (?, ?, ?, datetime('now'), 0)
            """, (content, ticker_symbol, source))

            record_id = cursor.lastrowid
            conn.commit()
            print(f"✅ Raw data saved to SQLite with ID: {record_id}")
            return record_id

    def get_raw_data(self, record_id: int) -> Optional[dict]:
        """Get raw data by ID"""
        try:
            if self.db_type == 'mysql':
                return self._get_raw_data_mysql(record_id)
            else:
                return self._get_raw_data_sqlite(record_id)
        except Exception as e:
            print(f"❌ Error retrieving raw data: {e}")
            return None

    def _get_raw_data_mysql(self, record_id: int) -> Optional[dict]:
        """Get raw data from MySQL database"""
        with self._get_mysql_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT * FROM raw_data WHERE id = %s
                """, (record_id,))
                return cursor.fetchone()

    def _get_raw_data_sqlite(self, record_id: int) -> Optional[dict]:
        """Get raw data from SQLite database"""
        import sqlite3
        with sqlite3.connect(self.database_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM raw_data WHERE id = ?
            """, (record_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def list_recent_raw_data(self, limit: int = 10) -> list:
        """List recent raw data records"""
        try:
            if self.db_type == 'mysql':
                return self._list_recent_raw_data_mysql(limit)
            else:
                return self._list_recent_raw_data_sqlite(limit)
        except Exception as e:
            print(f"❌ Error listing raw data: {e}")
            return []

    def _list_recent_raw_data_mysql(self, limit: int) -> list:
        """List recent raw data from MySQL database"""
        with self._get_mysql_connection() as conn:
            with conn.cursor() as cursor:
                # Check if ticker_symbol column exists
                cursor.execute(
                    "SHOW COLUMNS FROM raw_data LIKE 'ticker_symbol'")
                has_ticker_column = cursor.fetchone() is not None

                if has_ticker_column:
                    cursor.execute("""
                        SELECT id, ticker_symbol, source, created_at, 
                               LEFT(content, 100) as content_preview
                        FROM raw_data 
                        ORDER BY created_at DESC 
                        LIMIT %s
                    """, (limit,))
                else:
                    cursor.execute("""
                        SELECT id, source, created_at, 
                               LEFT(content, 100) as content_preview
                        FROM raw_data 
                        ORDER BY created_at DESC 
                        LIMIT %s
                    """, (limit,))
                return cursor.fetchall()

    def _list_recent_raw_data_sqlite(self, limit: int) -> list:
        """List recent raw data from SQLite database"""
        import sqlite3
        with sqlite3.connect(self.database_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, ticker_symbol, source, created_at, 
                       substr(content, 1, 100) as content_preview
                FROM raw_data 
                ORDER BY created_at DESC 
                LIMIT ?
            """, (limit,))
            return [dict(row) for row in cursor.fetchall()]


def format_analysis_content(final_state: dict, ticker: str, analysis_date: str) -> str:
    """Format the analysis content for database storage"""
    content_parts = []

    # Add header
    content_parts.append(f"Trading Agents Analysis Report")
    content_parts.append(f"Ticker: {ticker}")
    content_parts.append(f"Analysis Date: {analysis_date}")
    content_parts.append(
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    content_parts.append("=" * 80)

    # Add analyst reports
    if final_state.get("market_report"):
        content_parts.append("\n## Market Analyst Report")
        content_parts.append(final_state["market_report"])

    if final_state.get("sentiment_report"):
        content_parts.append("\n## Social Media Analyst Report")
        content_parts.append(final_state["sentiment_report"])

    if final_state.get("news_report"):
        content_parts.append("\n## News Analyst Report")
        content_parts.append(final_state["news_report"])

    if final_state.get("fundamentals_report"):
        content_parts.append("\n## Fundamentals Analyst Report")
        content_parts.append(final_state["fundamentals_report"])

    # Add research team decision
    if final_state.get("investment_debate_state"):
        debate_state = final_state["investment_debate_state"]
        content_parts.append("\n## Research Team Decision")

        if debate_state.get("bull_history"):
            content_parts.append("\n### Bull Researcher:")
            content_parts.append(debate_state["bull_history"])

        if debate_state.get("bear_history"):
            content_parts.append("\n### Bear Researcher:")
            content_parts.append(debate_state["bear_history"])

        if debate_state.get("judge_decision"):
            content_parts.append("\n### Research Manager Decision:")
            content_parts.append(debate_state["judge_decision"])

    # Add trading team plan
    if final_state.get("trader_investment_plan"):
        content_parts.append("\n## Trading Team Plan")
        content_parts.append(final_state["trader_investment_plan"])

    # Add risk management decision
    if final_state.get("risk_debate_state"):
        risk_state = final_state["risk_debate_state"]
        content_parts.append("\n## Risk Management Team Decision")

        if risk_state.get("risky_history"):
            content_parts.append("\n### Aggressive Analyst:")
            content_parts.append(risk_state["risky_history"])

        if risk_state.get("safe_history"):
            content_parts.append("\n### Conservative Analyst:")
            content_parts.append(risk_state["safe_history"])

        if risk_state.get("neutral_history"):
            content_parts.append("\n### Neutral Analyst:")
            content_parts.append(risk_state["neutral_history"])

        if risk_state.get("judge_decision"):
            content_parts.append("\n### Portfolio Manager Decision:")
            content_parts.append(risk_state["judge_decision"])

    return "\n".join(content_parts)
